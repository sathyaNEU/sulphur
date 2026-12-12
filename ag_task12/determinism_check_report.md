# Determinism Audit Report: ag_task12 (Laurentian Commercial Factoring Inc.)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B, plus Gates A to E), 2026-12-12; `prompt.txt` `8127843ee89cb0735560e394386a1146`, `target.zip` `be6eb85e7ea6b42e63be8ea96b66b0cd`, `submission.md` `0af30148bbff59063ebacb715f24ff3f`; workspace `/tmp/holistic-ag_task12-determinism-dbbl0g8r` (13 input files; strict isolation observed).

## Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block edits only in `submission.md`; prompt and input pack require zero changes)
- **correctness**: `correct` on all 15 deciding and asked figures (the buyout call, all 9 asked option figures, all 3 Net Economic Contributions, and the hurdle margin reproduce from the shipped data; 1 minor 0.001M rounding discrepancy on the runner-up lead and 5 secondary reproducibility/wording defects in `submission.md` Step-by-Step and Alternatives Box routed to `FIX_NOW`)
- **figures_checked**: `52` (`15` deciding/asked figures + `37` supporting Step-by-Step, diagnostic, valid-route, and wrong-approach claims)
- **mismatches**: `0` on deciding/asked figures (`1` presentation rounding diff `3.840` full-precision vs `3.839` rounded-difference on `CORE_DISC - XBDR_EXPT`; `5` secondary Step-by-Step / Alternatives Box reproducibility defects documented below under Fix)
- **decision_reproduces**: `yes` (Acquire Core Invoice Discounting; reject XBDR_EXPT, INDL_CONF, and Pass)
- **determinism**: `pinned`
- **unpinned_forks**: `none (0)`
- **giveaways**: `none (0)`

---

## Step 0: Pre-flight

1. **Answer present**: Pass. Final Recommendation, Answers to Supplementary Questions, Step-by-Step Solution (labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes and 2 tempting wrong approaches) are all present with concrete computed values.
2. **Inputs belong to this task**: Pass. All 13 shipped files belong to Laurentian Commercial Factoring Inc.'s FY2027/28 buyout evaluation (`CORE_DISC`, `XBDR_EXPT`, `INDL_CONF`; operating year 1 July 2027 to 30 June 2028; historical archive closed 30 April 2027, Q1 2027 for settled credit losses; Term Sheet `LCF-IC-2027-05` dated 14 May 2027).
3. **Giveaways and Gate B vocabulary check**: Pass. Zero input files contain the recommendation, golden projections, solver scripts, or deliverable copies. A substring scan across all 13 files (including XLSX XML and PDF text) returned one coincidental hit: `3.594` appears as the March 2025 `corra_overnight_pct` rate (`3.594%`) in `boc_corra_cad_yield_curve_2021_2027.csv`, an explicitly excluded macro context table (Term Sheet Section 1.2). Every distinctive term in Final Recommendation (`Core Invoice Discounting`, `Cross-Border Export Factoring`, `Industrial Supply-Chain Confirming`, `Pass`, `Laurentian Commercial Factoring`, `deployable`, `carrying`, `first-loss`, `stop-loss`) appears multiple times across `Laurentian_FY28_Buyout_Term_Sheet.pdf`, `buyout_pro_forma_summary_fy28.xlsx`, and `ic_sourcing_thread_may2027.txt`.

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Completeness and Independent Derivation of All 15 Deciding and Asked Figures

All asked quantities have explicit values in CAD millions across Final Recommendation, Supplementary Questions, and Step-by-Step. Independent derivation from the 13 shipped files (after standardizing mixed Canadian dates, currency prefixes, whitespace, and exact duplicate keys) matches every deciding figure:

| # | Deciding / Asked Figure | Derived Value (Code) | Author Value | Status |
|---|---|---|---|---|
| 1 | Buyout call | Acquire `Core Invoice Discounting` | Acquire `Core Invoice Discounting` | Agree |
| 2 | Step 1 Deployable Fee Revenue: `CORE_DISC` | `40.284118` (LP) / `40.284094` (IRLS) -> `40.284` | `40.284` (band `39.08-41.49`) | Agree |
| 3 | Step 1 Deployable Fee Revenue: `XBDR_EXPT` | `49.712409` (LP) / `49.712334` (IRLS) -> `49.712` | `49.712` (band `48.22-51.20`) | Agree |
| 4 | Step 1 Deployable Fee Revenue: `INDL_CONF` | `65.192130` (LP) / `65.192080` (IRLS) -> `65.192` | `65.192` (band `63.24-67.15`) | Agree |
| 5 | Step 2 Carrying Charge: `CORE_DISC` | `6.988105` -> `6.988` | `6.988` (band `6.78-7.20`) | Agree |
| 6 | Step 2 Carrying Charge: `XBDR_EXPT` | `17.673095` -> `17.673` | `17.673` (band `17.14-18.20`) | Agree |
| 7 | Step 2 Carrying Charge: `INDL_CONF` | `33.767413` -> `33.767` | `33.767` (band `32.75-34.78`) | Agree |
| 8 | Step 3 Retained Stop-Loss ECL: `CORE_DISC` | `21.251867` -> `21.252` | `21.252` (band `20.61-21.89`) | Agree |
| 9 | Step 3 Retained Stop-Loss ECL: `XBDR_EXPT` | `23.634768` -> `23.635` | `23.635` (band `22.93-24.34`) | Agree |
| 10 | Step 3 Retained Stop-Loss ECL: `INDL_CONF` | `24.031166` -> `24.031` | `24.031` (band `23.31-24.75`) | Agree |
| 11 | Net Economic Contribution: `CORE_DISC` | `8.644146` (LP) / `8.644122` (IRLS) -> `8.644` | `8.644` | Agree |
| 12 | Net Economic Contribution: `XBDR_EXPT` | `4.804545` (LP) -> `4.805` (IRLS `4.804471` -> `4.804`) | `4.805` | Agree (exact LP) |
| 13 | Net Economic Contribution: `INDL_CONF` | `3.593551` (LP) / `3.593501` (IRLS) -> `3.594` | `3.594` | Agree |
| 14 | Clearance above Pass hurdle (`5.00M`) | `3.644146` -> `3.644` | `3.644` | Agree |
| 15 | Lead over runner-up `XBDR_EXPT` | `3.839601` -> `3.840` (rounded diff `8.644 - 4.805 = 3.839`) | `3.839` | Minor rounding note (`0.001M`) |

All 9 asked figures match identically across Final Recommendation, Supplementary Questions, and Step-by-Step. Fixed acquisition amortizations (`3.40`, `3.60`, `3.80` CAD M), fee rates (`16.8%`, `18.4%`, `17.8%`), carry rates (`7.2%`, `7.8%`, `7.5%`), insured exposures (`475.0M`), tranche sizes (`120`, `180`, `160`), and stop-loss deductible (`5.90%`) match identically across Term Sheet Table 1, `buyout_pro_forma_summary_fy28.xlsx`, and the three FY28 CSV schedules. Daily fee accruals in `facility_daily_balances.csv` cross-check to `0.16801`, `0.18400`, and `0.17800` at 250 banking days/year.

### A.2 Internal Consistency, Valid Routes, Wrong Approaches, and Step-by-Step Claims

Every supporting claim in Step-by-Step, Combine, and the Alternatives Box was recomputed in code:

- **Exact reproductions (32 of 37 supporting claims)**:
  - Record counts and reconciliations: `27,000` unique facility-days (`18` facilities x `1,500` banking days through `2027-04-30`), `2,541` active LCs (`2,474` SETTLED + `67` ISSUED) after excluding `379` `CANCELLED_PRE_ISSUE`; `1,728` program-months (`24` programs x `72` months) reconciled to `36,120` unique daily batches with max diff `2.84e-14` (`CAD 0.000000M`); `33,120` unique SETTLED obligor-quarters across `7,200` pool-quarters (`2,400` per sector, `v in {2,3,4,6,8}`, `25` quarters `2021Q1-2027Q1`) after excluding `270` `VOID_REVERSED`.
  - Fitted parameters: Step 1 QR `tau = 0.97` `(0.9728, 0.3346)`, `(0.9806, 1.4570)`, `(0.9759, 1.2889)`; Step 1 CORE_DISC OLS slope `+0.1759` (`+0.176`); Step 1 pooled QR `tau = 0.97` `phi = 0.3249` (top-Q median-LC P97 ceiling MAE `0.1969` vs sector `0.0308`); Step 2 `(c0, c1) = (1.8480, 9.02)`, `(1.3523, 23.00)`, `(2.3766, 12.77)`; Step 2 linear sum-ratio DSO (`11.979 / 14.377 / 16.738`); Step 2 program-FE DSO/throughput (`ead ~ v_21 + contractual_dso_days + C(program_id)`: `11.806 / 14.361 / 16.727`); Step 2 OOR MAE on 6 migrated programs (`2.36%` sector lot+float, `24.45%` DSO ratio, `65.07%` pure 1-lot); Step 3 ANOVA `(mu, tau, se) = (0.05757, 0.03421, 0.06103)`, `(0.05951, 0.02289, 0.10539)`, `(0.06045, 0.02197, 0.09915)`; Step 3 obligor plug-in (`16.425 / 12.599 / 13.060`) and i.i.d. CLT (`26.437 / 26.627 / 26.838`); Step 3 held-out `v = 8` SD MAE (`0.00255` sector, `0.00645` CLT, `0.01826` unrescaled pool, `0.00323` pooled global); Step 3 ANOVA F-stats (`2.445 p=1.3e-191`, `1.217 p=4.3e-10`, `1.226 p=9.9e-11`), Levene median-centered `F = 333.03 (p = 6.4e-144)`, Bartlett `chi2 = 3442.5`, mixed-effects LRT `chi2(4) = 2803.1`, nested pool-variance scaling ANOVA `F(4, 7194) = 5.9528 (p = 0.000089)`.
  - Valid Routes 1, 3, 4, and 6 reproduce to the third decimal place: VR1 QR `tau = 0.95` (`40.147 / 49.449 / 64.900`, net `8.507`), VR3 WLS `1/V^2` no-intercept (`6.995 / 17.678 / 33.813`, net `8.637`), VR4 Huber RLM with intercept (`6.973 / 17.658 / 33.943`, net `8.659`), VR6 ANOVA + Lognormal (`21.615 / 23.780 / 24.169`, net `8.281`). All 4 stay inside bands and preserve `Core Invoice Discounting`.
  - All 6 single-step and pair-of-steps loss scenarios in Combine point 2 and both Wrong Approaches in the Alternatives Box reproduce exactly once the unstated `alpha = 0.965` Step 1 shortcut baseline is applied, and all 6 `+/-10%` parameter perturbations (`phi`, `c0`, `tau`) preserve `Core Invoice Discounting` (minimum `CORE_DISC` net `8.051M` vs max runner-up `7.231M`).
- **Secondary prose/box reproducibility discrepancies (`FIX_NOW` on `submission.md` only, 5 items)**:
  1. **Unstated `alpha = 0.965` in Step 1 hurried routes**: Step-by-Step Step 1 point 2, Combine point 2, and Alternatives Box Wrong Approaches 1 and 2 report `phi = 0.0` (`43.684 / 63.327 / 78.439`, MAE `0.2998`) and `phi = 1.0` (`30.981 / 56.148 / 69.701`, MAE `0.1234`, Rigorous route `INDL_CONF 22.335M vs CORE_DISC -10.662M`). Those exact figures require an unstated baseline intercept `alpha = 0.965` that appears nowhere in the prompt, inputs, or `submission.md`. Under literal `alpha = 1.0`, `phi = 0.0` yields `43.736 / 63.327 / 78.439` (MAE `0.3348`) and `phi = 1.0` yields `32.592 / 58.635 / 72.772` (MAE `0.1351`; Rigorous route `INDL_CONF 25.407M vs CORE_DISC -9.051M`). Neither changes the golden Step 1 figures or any call flip, but Rule 3 and Rule 6 require stating `alpha = 0.965` or updating to `alpha = 1.0`.
  2. **Alternatives Box Valid Route 2 (`16-bin P97 OLS frontier`) figures do not reproduce under standard 16-bin P97 OLS**: The box reports `40.245 / 49.317 / 64.785` (CORE_DISC net `8.605M`). Across 30+ standard 16-bin P97 OLS variants (quantile bins or equal-width bins, `x` = bin mean, bin median, or bin midpoint, OLS or WLS), `CORE_DISC` ranges `40.220-40.303`, `XBDR_EXPT` ranges `50.084-50.366`, and `INDL_CONF` ranges `65.418-65.829` (e.g., standard 16-quantile-bin mean-`x` P97 OLS gives `40.303 / 50.176 / 65.622`, CORE_DISC net `8.663M`, still strictly inside the Step 1 bands and calling `Core Invoice Discounting`). Values near `40.245 / 49.317 / 64.785` appear only when `x` is restricted to upper-tail observations (`y >= P93-P95`) within each bin (`40.243-40.248 / 49.276-49.349 / 64.736-64.810`). Update Valid Route 2 to standard 16-quantile-bin P97 OLS (`40.303 / 50.176 / 65.622`, net `8.663M`) or state the exact custom bin-`x` rule.
  3. **Step 2 Step-by-Step `r(EAD, V)` omits the steady-program qualifier**: The reported means `0.939, 0.963, 0.944` hold across the **18 steady-cadence (non-migrated) programs** (`0.9391, 0.9626, 0.9443`); across all 24 programs (including the 6 ERP-migrated programs), mean within-program `r(EAD, V)` is `0.807, 0.878, 0.807`.
  4. **Step 2 Step-by-Step pooled OOR MAE mixes splits**: On the consistent 1,512-row pre-shift/steady training split that reproduces `2.36%`, `24.45%`, and `65.07%` on the 216 post-shift rows, pooled `(c0, c1)` gives **`12.08%`** (5.1x), not `12.91%` (`12.91%` is the in-sample error of pooled `(c0, c1)` trained on all 1,728 rows).
  5. **Minor precision and formula transparency items**: (a) Valid Route 5 (`iterative REML + Gamma`) lists `21.392 / 23.654 / 24.209` (net `8.504`); exact profile REML yields `21.390 / 23.656 / 24.253` (net `8.506`; fixed-point REML holding `se^2 = MSW` yields `21.381 / 23.656 / 24.219`; all squarely inside Step 3 bands); (b) Combine point 1 states runner-up lead `3.839M` (difference of rounded figures `8.644 - 4.805`), whereas full floating-point precision under exact LP QR gives `3.839601` (`3.840M`); (c) Combine point 3 leaves the composite error formula (`Step1_MAE + Step2_OOR_MAE + 10 * Step3_v8_SD_MAE`) unstated and cites seed `20270514` without noting that the canonical pipeline is closed-form/deterministic.

---

## Part B: Determinism

### B.1 Committed Answer and B.2 Deciding Steps

- **Committed answer**: Acquire **Core Invoice Discounting** (`CORE_DISC` net `CAD 8.644M` vs `XBDR_EXPT` `CAD 4.805M`, `INDL_CONF` `CAD 3.594M`, and Pass hurdle `CAD 5.00M`), supported by the 9 asked Step 1, Step 2, and Step 3 option figures and their `+/-3%` bands.
- **Deciding steps**: All three independent estimation steps are jointly deciding:
  - Step 1 separates `CORE_DISC` from `XBDR_EXPT` via sector-specific effective LC carve-out frontiers (`phi = 0.335` vs `1.457` vs `1.289`) vs raw headroom (`phi = 0`) or uniform 1-to-1 LC subtraction (`phi = 1`).
  - Step 2 separates `CORE_DISC` from `INDL_CONF` via sector lot-cycle plus float EAD scaling (`lanes * mean_lot_size` + `daily_throughput`) vs DSO/throughput-only scaling.
  - Step 3 separates `CORE_DISC` from `Pass` via change-of-support tranche block variance decomposition `sqrt(tau^2 + se^2 / m)` vs i.i.d. CLT (`Var / m`) or unrescaled obligor plug-in.

### B.3 & B.4 Fork List (26 Forks Run in Code) and Strongest Rivals

Bands checked: Step 1 `CORE_DISC [39.08, 41.49]`, `XBDR_EXPT [48.22, 51.20]`, `INDL_CONF [63.24, 67.15]`; Step 2 `[6.78, 7.20]`, `[17.14, 18.20]`, `[32.75, 34.78]`; Step 3 `[20.61, 21.89]`, `[22.93, 24.34]`, `[23.31, 24.75]`. Each single-step fork below holds the other two steps at canonical values unless noted as a combined rival.

| # | Step | Fork / Alternative | Source | Step Figures (CD / XE / IC, CAD M) | In Band? | Call (CD Net / Runner-Up) | Pin / Refutation |
|---|---|---|---|---|---|---|---|
| 1 | S1 | QR `tau = 0.95` frontier | Box VR1 | `40.147 / 49.449 / 64.900` | Yes | `CORE_DISC` (`8.507 / 4.542`) | Inside band; same call |
| 2 | S1 | QR `tau in {0.90, 0.98, 0.99, 0.995}` | Choice pt | `39.917-40.698 / 49.090-50.370 / 64.412-65.953` | Yes | `CORE_DISC` (`8.277-9.058`) | Inside band; same call |
| 3 | S1 | 16-quantile-bin P97 OLS frontier | Box VR2 | `40.303 / 50.176 / 65.622` | Yes | `CORE_DISC` (`8.663 / 5.268`) | Inside band; same call (fix box figs) |
| 4 | S1 | Stochastic Frontier (Normal-HalfNormal MLE) | Strongest rival | `40.739 / 50.251 / 65.802` | Yes | `CORE_DISC` (`9.099 / 5.343`) | Inside band; same call |
| 5 | S1 | Stochastic Frontier (Normal-Exponential MLE) | Strongest rival | `40.369 / 49.653 / 65.108` | Yes | `CORE_DISC` (`8.729 / 4.745`) | Inside band; same call |
| 6 | S1 | Dollar-level QR 0.97 (`drawn ~ lim + lc - 1`), Facility-avg QR 0.97, Quadratic QR 0.97 | Choice pt | `40.276-40.286 / 49.704-49.779 / 65.167-65.279` | Yes | `CORE_DISC` (`8.636-8.646`) | Inside band; same call |
| 7 | S1 | Strict 100% LP upper envelope (DEA) | Choice pt | `41.611 / 51.214 / 67.080` | No (+0.12 CD, +0.01 XE) | `CORE_DISC` (`9.971 / 6.306`) | Same call; refuted: yields `alpha = 1.0096, 1.0043 > 1.0` (capacity above 100% of credit limit, impossible as `drawn <= limit` on 100% of days) |
| 8 | S1 | LC boundary exclusive (`d < expiry`), SETTLED-only LCs, recent 24m/36m windows, annual-avg FY28 plan | Choice pt | `40.264-40.328 / 49.628-49.712 / 65.138-65.214` | Yes | `CORE_DISC` (`8.624-8.688`) | Inside band; same call (Term Sheet Sec 1.2, 3.1, 3.2 pin inclusive, both statuses, full archive, monthly) |
| 9 | S1 | Include `CANCELLED_PRE_ISSUE` drafts | Choice pt | `41.303 / 56.724 / 73.471` | No | `INDL_CONF` (`11.872 / 11.816`) | Pinned: Term Sheet Sec 3.1 explicitly excludes `CANCELLED_PRE_ISSUE` drafts |
| 10 | S1 | Raw headroom (`phi = 0.0`, `alpha = 1.0` / `0.965`) | Notes / Box WA2 | `43.736 (43.684) / 63.327 / 78.439` | No | `XBDR_EXPT` (`18.419 / 16.840`) | Pinned: Term Sheet Sec 3.2 requires usable capacity under scheduled LC balance; top-Q P97 ceiling MAE `0.3348 (0.2998)` vs `0.0308` |
| 11 | S1 | Uniform 1-to-1 LC subtraction (`phi = 1.0`, `alpha = 1.0` / `0.965`) | Notes / Box WA1 | `32.592 (30.981) / 58.635 (56.148) / 72.772 (69.701)` | No | `XBDR_EXPT` (`13.727 / 11.173`) | Pinned by direct data identity: in `CORE_DISC`, `drawn + active_lc > credit_limit` on **68.1%** of all days and **96.5%** of top-Q LC days (max `1.2874x`), directly falsifying 1-to-1 carve-out; top-Q MAE `0.1351 (0.1234)` vs `0.0308` |
| 12 | S1 | Pooled QR `tau = 0.97` across sectors (`phi = 0.3249`) | Notes | `39.955 / 63.327 / 78.437` | No | `XBDR_EXPT` (`18.419 / 16.839`) | Pinned by Wald interaction test rejecting equal LC slopes (`t = -211.5` INDL, `t = -247.5` XBDR, `p = 0`); top-Q MAE `0.1969` vs `0.0308` |
| 13 | S1 | OLS mean utilization applied as capacity | Choice pt | `37.641 / 44.659 / 58.487` | No | `CORE_DISC` (`6.001 / -0.249`) | Same call; field error (mean utilization is not capacity ceiling; Term Sheet Sec 3.2 specifies effective usable facility capacity) |
| 14 | S2 | WLS (`1/V^2`) no-int & with-int; Huber RLM with-int & no-int; OLS with-int; LAD median; Program-FE + `lanes*lot` + `v_21` | Box VR3-4 / Strongest rival | `6.968-6.995 / 17.658-17.714 / 33.735-34.045` | Yes | `CORE_DISC` (`8.637-8.664`) | Inside band; same call |
| 15 | S2 | Day-weighted lot size; actual bdays/mo (`19-23`); exclude 6 ERP-migrated programs; recent 24m (`>=2025-05`) | Choice pt | `6.925-7.007 / 17.658-17.737 / 33.684-34.045` | Yes | `CORE_DISC` (`8.625-8.707`) | Inside band; same call (Term Sheet Sec 1.3 & 4.1 pin 21 bdays and all 24 programs) |
| 16 | S2 | Linear DSO/throughput (`sum(EAD)/sum(V_21)`) & Program-FE DSO/throughput (omitting `lanes*lot`) | Notes / Box WA1-2 | `11.979 / 14.377 / 16.738` & `11.806 / 14.361 / 16.727` | No | `INDL_CONF` (`20.623` / `20.634`) | Pinned: Term Sheet Sec 4.1-4.2 keep all 6 ERP-migrated programs in scope and explicitly price EAD under contracted active trade lanes, billing-lot parameters, and throughput; omitting `lanes*lot` collapses on the 6 >30% ERP lot shifts (`24.45%` OOR MAE vs `2.36%`) |
| 17 | S2 | Pooled `(c0, c1)` across all 3 sectors | Notes | `9.243 / 18.265 / 29.594` | No | `INDL_CONF` (`7.767 / 6.389`) | Pinned: sector heterogeneity F-test `F(4, 1722) = 10,356.68, p = 0`; OOR MAE `12.08%` vs `2.36%` |
| 18 | S3 | Exact REML + Gamma; ML + Gamma; DerSimonian-Laird + Gamma; ANOVA + Lognormal / Normal / Beta; REML + Lognormal | Box VR5-6 / Strongest rival | `21.111-21.760 / 23.559-23.799 / 23.941-24.376` | Yes | `CORE_DISC` (`8.136-8.785`) | Inside band; same call |
| 19 | S3 | Exact Exposure-Weighted ANOVA + Gamma; Pool-equal-weighted `mu` + ANOVA; Pairwise within-pool covariance (pair-wt & pool-wt); 2-stage Krige (`se^2 = MSW`); Empirical variance-rescaled `v=8` pools | Choice pt / Strongest rival | `21.014-21.524 / 23.496-24.339 / 23.795-24.629` | Yes | `CORE_DISC` (`8.372-8.882`) | Inside band; same call |
| 20 | S3 | Clip `lr <= 1.0` (13 rows) or Drop `lr > 1.0` (13 rows); Seasonal Q1-Q4 separate ANOVA; 6 full calendar years (`2021Q1-2026Q4`) | Choice pt | `21.229-21.259 / 23.645-24.182 / 23.894-24.027` | Yes | `CORE_DISC` (`8.637-8.667`) | Inside band; same call |
| 21 | S3 | Recent 12 quarters (`>=2024Q2`) ANOVA + Gamma | Choice pt | `21.145 / 24.532 / 24.325` | No (+0.19 XE) | `CORE_DISC` (`8.751 / 3.908`) | Same call; pinned: Term Sheet Sec 5.1 fixes scope as `Q1 2021 through Q1 2027` |
| 22 | S3 | 5-point Krige OLS (`Var(pool_mean) ~ tau^2 + se^2/v`) & 5-point IRLS-WLS | Choice pt | `22.068 / 25.031 / 24.456` & `22.321 / 23.787 / 25.623` | No (+0.18 CD, +0.69 XE) | `CORE_DISC` (`7.828 / 3.408` & `7.575 / 4.652`) | Same call; statistically dominated when 33,120 obligor-level rows exist (discards 25,920 within-pool df, yielding `p = 0.665` for `tau^2` on XBDR_EXPT vs ANOVA `p = 4.3e-10` and worse held-out `v=8` MAE `0.00314` vs `0.00255`); 2-stage Krige using `MSW` lands inside band (`#19`) |
| 23 | S3 | Pooled global `(tau, se)` + sector `mu` + Gamma | Notes | `22.397 / 22.990 / 23.213` | No | `CORE_DISC` (`7.499 / 5.449`) | Same call; refuted by Levene `F = 333.03`, Bartlett `chi2 = 3442.5`, mixed LRT `chi2(4) = 2803.1`, nested scaling ANOVA `F(4,7194) = 5.95 (p = 8.9e-5)` |
| 24 | S3 | Obligor plug-in (`m = 1`), Unrescaled `v = 8` pool plug-in, i.i.d. CLT (`Var / m`), Annual 4-quarter pooled stop-loss | Notes / Box WA1-2 | Obligor `16.425 / 12.599 / 13.060`; v=8 `19.973 / 20.234 / 20.876`; CLT `26.437 / 26.627 / 26.838`; Annual `24.388 / 25.866 / 26.167` | No | CLT -> `Pass` (`3.459`); others -> `CORE_DISC` | Pinned: Term Sheet Sec 5.2 specifies quarterly stop-loss on `m = 120 / 180 / 160` obligor tranches (ruling out `m = 1`, `v = 8`, and annual pooling); within-sector ANOVA rejects i.i.d. CLT (`tau^2 = 0`) at `p < 1e-190`, `4.3e-10`, `9.9e-11` and held-out `v=8` SD MAE is `0.00645` vs `0.00255` |
| 25 | Comb | Strongest combined non-blocks rigorous rivals: (a) `SFA-HN + ProgFE-Lot + REML-LN`, (b) `SFA-Exp + ProgFE-Lot + EW-ANOVA`, (c) `SFA-Exp + ProgFE-Lot + REML-LN` | Strongest rival | All 9 step figures inside bands | Yes | `CORE_DISC`: (a) `8.590 vs 5.165`, (b) `8.712 vs 4.734`, (c) `8.220 vs 4.567` | All 9 asked figures inside bands; call identical |
| 26 | Comb | Full combined Rigorous Banking shortcut (`alpha = 1.0` 1-to-1 + ProgFE DSO + CLT) & Reflex shortcut (`phi = 0` + DSO + CLT/obligor) | Box WA1-2 | All 9 step figures outside bands | No | `INDL_CONF` (`25.407`, `31.063`, `44.841`) | Ruled out jointly by the pins in `#10`, `#11`, `#16`, and `#24` above |

Every single answer-changing alternative has a concrete pin from the Term Sheet or a direct empirical/statistical refutation from the shipped files. Zero unpinned forks survive.

### B.5 Convention Check

Every rule the author's primary solution relies on is either explicitly **stated** in the Term Sheet / pro forma workbook (operating window FY2027/28, archive cutoff 30 April 2027 / Q1 2027, CAD M units, 21 business-day monthly convention, excluding `boc_corra` and `staffing`, single-structure CAD 5.00M hurdle, Net Economic Contribution identity with fixed amortizations `3.40/3.60/3.80`, inclusive `ISSUED`/`SETTLED` LC scope excluding `CANCELLED_PRE_ISSUE`, monthly min(pipeline demand, effective capacity) fee calculation, all 24 programs including ERP-migrated programs using lanes/lot/throughput, `SETTLED` credit records excluding `VOID_REVERSED`, quarterly stop-loss at `5.90%` on `m = 120/180/160` tranches x `475.0M`) or **forced** by the data without moving the call or any graded figure outside its `+/-3%` band across estimator families (upper-envelope frontier vs SFA/QR/binned; sector lot-cycle + float vs WLS/Huber/LAD/FE; variance components vs REML/ML/EW-ANOVA/Lognormal/Normal/Beta). Zero unstated or contradicted deciding rules exist. (Only the secondary Step 1 hurried-route baseline `alpha = 0.965` is unstated in `submission.md`, flagged under `FIX_NOW`.)

### B.6 Prompt-Instruction Replay and Literal Population Compliance

Every sentence in `prompt.txt` was replayed literally:
1. *"What FY2027/28 factoring portfolio buyout (Core Invoice Discounting, Cross-Border Export Factoring, Industrial Supply-Chain Confirming, or Pass) delivers the highest net economic contribution above Laurentian's CAD 5.00M hurdle?"* -> Followed literally (`CORE_DISC` `8.644M > 5.00M`; `XBDR_EXPT` `4.805M`, `INDL_CONF` `3.594M`).
2. *"Acquiring a single structure covers the 1 July 2027 to 30 June 2028 operating year using archived books through 30 April 2027, with Pass chosen if no option clears CAD 5.00M."* -> Followed literally (all 5 historical ledgers end cleanly at `2027-04-30` / `2027Q1`; FY28 schedules cover `2027-07` through `2028-06`).
3. *"Estimate deployable factoring fee revenue and funded working-capital carrying charges in CAD millions for each buyout option across FY2027/28."* -> Followed literally; all 6 figures reported in CAD millions.
4. *"Also estimate expected retained first-loss credit-insurance losses in CAD millions for each buyout option under the quarterly stop-loss terms."* -> Followed literally; all 3 figures reported in CAD millions under quarterly `5.90%` stop-loss on `m = 120/180/160` obligors.
5. *"Return an Excel workbook opening with the buyout call and supporting sheets tracing every FY2027/28 figure back to the historical records."* -> Reflected in Supplementary Answers deliverable specification (`laurentian_buyout_valuation_fy28.xlsx`).

Pricing the literal population named by the prompt yields the exact golden figures and call.

### B.7 Margin Analysis

Across a 924-combination Cartesian grid of defensible estimators (`11` Step 1 x `7` Step 2 x `12` Step 3, including QR `0.90-0.99`, 16-bin P97 OLS, SFA HalfNormal, SFA Exponential, Dollar QR, Facility-avg QR, Quadratic QR, OLS with/without intercept, WLS, Huber, LAD, Program-FE + lot, Day-weighted lot, ANOVA/REML/ML + Gamma/Lognormal/Normal/Beta, Exposure-Weighted ANOVA, Pairwise covariance, 2-stage Krige `MSW`, Clipped `lr <= 1`, and Variance-rescaled `v = 8` empirical):
- **Flips**: `0 / 924`
- **`CORE_DISC` Net Economic Contribution range**: `CAD 7.762M to CAD 9.357M` (full spread `CAD 1.595M`)
- **`XBDR_EXPT` Net Economic Contribution range**: `CAD 3.919M to CAD 5.497M`
- **`INDL_CONF` Net Economic Contribution range**: `CAD 2.191M to CAD 4.472M`
- **Minimum gap above `max(CAD 5.00M hurdle, runner-up)`**: `CAD 2.762M` (canonical clearance `CAD 3.644M` = `2.28x` the full 924-combination `CORE_DISC` spread; canonical runner-up lead `CAD 3.840M`). Margin passes cleanly with no fragility.

### B.9 Reproducibility and Multi-Seed Stability

The canonical pipeline (exact LP quantile regression, OLS, unbalanced ANOVA + closed-form Gamma incomplete gamma integration) is completely deterministic with zero stochasticity. Where Step 3 stop-loss integration is alternatively evaluated by Monte Carlo simulation (`100,000` draws per sector) at canonical seed `20270514` plus four independent seeds (`42`, `12345`, `99999`, `20270515`), every seed lands strictly inside the Step 3 bands (`CORE_DISC 21.224-21.297`, `XBDR_EXPT 23.637-23.648`, `INDL_CONF 24.004-24.048`) and selects `Core Invoice Discounting`.

### B.10 Data Anomalies

- **Exact duplicate retransmissions**: `facility_daily_balances.csv` (`540` dup keys -> `27,000` unique), `import_lc_schedules.csv` (`58` dup keys -> `2,920` unique), `shipment_lot_billings.csv` (`722` dup keys -> `36,120` unique), `obligor_loss_records.csv` (`668` dup keys -> `33,390` unique). After stripping whitespace and parsing mixed dates/currency prefixes, **zero** duplicate keys have conflicting values in any column. Policy stated in Term Sheet Section 1.3.
- **Mixed Canadian dates and currency prefixes**: Slash dates have first field in `1..31` and second field in `1..12` (unambiguously `DD/MM/YYYY`), confirmed by `ic_sourcing_thread_may2027.txt` and Term Sheet Section 1.3; zero unparsed dates or numbers.
- **Void/cancelled statuses**: `379` `CANCELLED_PRE_ISSUE` LCs and `270` `VOID_REVERSED` credit rows (all `270` have null `realized_loss_rate`; all `33,120` `SETTLED` rows are non-null); exclusion policies stated in Term Sheet Sections 3.1 and 5.1.
- **Extreme loss rates (`realized_loss_rate > 1.0`)**: `13` of `33,120` `SETTLED` rows (`11` in `XBDR_EXPT`, `2` in `INDL_CONF`, max `1.945`). Tested as Fork `#20`: clipping at `1.0` (`21.252 / 23.857 / 24.027`) or dropping (`21.252 / 24.182 / 24.007`) leaves all figures squarely inside the Step 3 bands and preserves `Core Invoice Discounting`.

### Gates A to E Verdict

- **Gate A (Correctness)**: Pass on all 15 deciding/asked figures; 5 secondary prose/box-claim reproducibility issues in `submission.md` routed to `FIX_NOW`.
- **Gate B (Completeness & Vocabulary)**: Pass. Every decisive parameter, cutoff, scope rule, and vocabulary term is grounded in the 13 shipped files.
- **Gate C (Uniquely Forced & Margin)**: Pass. Zero defensible alternatives flip the call or push a graded figure outside its band; 0/924 Cartesian flips.
- **Gate D (Analytical Hardness, Not Semantics)**: Pass. Every step turns on genuine empirical structure in the ledgers rather than ambiguous wording.
- **Gate E (Unambiguous Prompt)**: Pass. Decision, operating window, archive cutoff, hurdle, units, and deliverable are all clearly pinned without prescribing method.

---

## Fix

- **prompt**: `none` (no changes needed)
- **input_files**: `none` (no changes needed)
- **solution** (`submission.md`, answer-block edits only -> `FIX_NOW`):
  1. **Step 1 hurried routes (`alpha = 0.965` vs `alpha = 1.0`)**: In Step-by-Step Step 1 point 2, Combine point 2, and Alternatives Box Wrong Approaches 1 and 2, either explicitly state that the `phi = 0.0` (`43.684 / 63.327 / 78.439`, MAE `0.2998`) and `phi = 1.0` (`30.981 / 56.148 / 69.701`, MAE `0.1234`) shortcuts apply a `0.965` baseline ceiling (`alpha = 0.965`), OR update them to literal `alpha = 1.0` (`phi = 0.0`: `43.736 / 63.327 / 78.439`, MAE `0.3348`; `phi = 1.0`: `32.592 / 58.635 / 72.772`, MAE `0.1351`; Rigorous banking route: `INDL_CONF CAD 25.407M vs CORE_DISC CAD -9.051M`).
  2. **Alternatives Box Valid Route 2 (`16-bin P97 OLS frontier`)**: Replace the unreproduced figures `40.245 / 49.317 / 64.785` (CORE_DISC net `8.605M`) with standard 16-quantile-bin mean-`x` P97 OLS (`CAD 40.303 million, CAD 50.176 million, CAD 65.622 million`; CORE_DISC net contribution `CAD 8.663 million`; all inside the Step 1 band), or state the exact custom bin-`x` definition used.
  3. **Step 2 Step-by-Step `r(EAD, V)` qualifier**: Change `"despite mean within-program correlation r(EAD, V) of 0.939, 0.963, and 0.944"` to `"despite mean within-program correlation r(EAD, V) of 0.939, 0.963, and 0.944 across the 18 steady-cadence programs (0.807, 0.878, and 0.807 across all 24 programs)"`.
  4. **Step 2 Step-by-Step pooled OOR MAE**: Change `"12.91% (5.5x) for pooled (c0, c1)"` to `"12.08% (5.1x) for pooled (c0, c1)"` so all four out-of-regime MAEs (`2.36%`, `24.45%`, `12.08%`, `65.07%`) evaluate on the identical 1,512-row pre-shift/steady training split and 216-row post-shift test split (updating the pooled composite error in Combine point 3 accordingly if retained).
  5. **Precision and pin polish**:
     - Update Alternatives Box Valid Route 5 (`REML + Gamma`) to exact profile REML (`CAD 21.390 million, CAD 23.656 million, CAD 24.253 million`, CORE_DISC net `CAD 8.506 million`, all inside Step 3 bands) or state the iterative REML convergence rule.
     - In Combine point 1, note that exact LP (`HiGHS`) QR `tau = 0.97` yields full-precision lead `CAD 3.840 million` (`8.644146 - 4.804545 = 3.839601`; `3.839` is the rounded display difference `8.644 - 4.805`).
     - In Combine point 3, define the composite archive falsification error (`Step1_topQ_MAE + Step2_OOR_MAE + 10 * Step3_v8_SD_MAE`) and clarify that the canonical pipeline is closed-form/deterministic (seed `20270514` applies only to Monte Carlo verification).
     - In Alternatives Box Wrong Approach 1, add the direct data-identity pin falsifying 1-to-1 LC subtraction (`drawn + active_lc > credit_limit` on `68.1%` of all `CORE_DISC` days and `96.5%` of top-quartile LC days) alongside Term Sheet Sections 4.1, 4.2, and 5.2 and the Step 2/Step 3 statistical tests.
