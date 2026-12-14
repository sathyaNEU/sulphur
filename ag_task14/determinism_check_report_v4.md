# Determinism Check Report — `ag_task14` (v4, Pre-Platform Holistic Audit v6)

- **Audit workspace**: `/tmp/holistic-ag_task14-determinism-x2qdgrrt` (`python3 .claude/skills/determinism-check/holistic.py ag_task14 --mode determinism`)
- **Client audit text**: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (supplemented by Gates A–E of `guidelines/determinism_judge_system_prompt.md`)
- **Manifest MD5s**:
  - `prompt.txt`: `3b355abc53741927ebf2bef327ab1caf`
  - `target.zip`: `88029663f4b63f803d76f7d24c92c72a`
  - `submission.md`: `375ed93152e07df6de4c0e8656988566`
- **Isolation note**: Per the Holistic Audit v6 and determinism-judge isolation contract, only the staged workspace (`audit_prompt.md`, `manifest.json`, and the 11 shipped input files in `inputs/`) was read. Deliverable files in `golden/` / `golden.zip` (`torrens_fy2028_ulr_reopener_model.xlsx`, `torrens_fy2028_ulr_regulatory_brief.pptx`, `torrens_fy2028_ulr_pipeline.py`) are excluded from the audit workspace and were not inspected; every numeric figure in the staged written answer blocks was derived independently in code (`python3 -I` scripts in `work/`) directly from `inputs/`.

---

## Executive Summary

- **Verdict**: **NOT_DETERMINISTIC** (`not_pinned`)
- **Disposition**: **SEND_BACK** (input-pack dimensional contradiction in `schedule_tvec_ulr_2028.pdf` and `tvec_fy2028_2031_network_outlook.xlsx` must be repaired before platform runs, alongside minor answer-block edits in `submission.md`)
- **correctness**: **PARTIAL / DEFECTS FOUND** — Under literal evaluation of the printed algebraic equation in Schedule Section 2.2 (`/ 1,000,000`), all 4 annual ULR figures, all 9 supplementary point estimates and bands, all 6 Alternatives-box valid routes, and all shortcut baselines reproduce to reported precision. However, two concrete defects were found:
  1. **Self-contradictory dimensional units in Schedule Section 2.2 & Excel outlook (`1,000x` error)**: Both `schedule_tvec_ulr_2028.pdf` (Section 2.2) and `tvec_fy2028_2031_network_outlook.xlsx` (`Harmonic_Eddy_Parameters`, Col C `Eddy_Loss_Coeff_W_per_A2hr2`) state `c_eddy = 0.0074 W / (A^2/hr^2)`, yet Section 2.2's equation divides `W * hr/yr` by `1,000,000` (which yields **MWh/yr**, not **GWh/yr**; `1 GWh = 10^9 Wh = 10^6 kWh`). `submission.md` Step 2.4 repeats `c_eddy = 0.0074 W/(A^2/hr^2)` while reporting `64.83 GWh/yr`. Under physically consistent `Wh -> GWh` conversion (`/ 1,000,000,000`, matching Sections 1.2, 2.1, and 2.3), `E_eddy` drops 1,000x to `0.034–0.067 GWh/yr` and the statutory trigger flips from **FY2029** to **FY2031**.
  2. **Factor-of-2 error on likelihood-ratio statistics in Step 1.2 and Alternatives box**: The written blocks state *"rejecting discrete AR(1) by `2*DeltaLL = 321.1` and Matern-3/2 by `81.5`"*. Independent exact Durbin-Levinson/Kalman, conditional ARMA(1,1), and Whittle MLE calculations show `DeltaLL = 321.1–321.5` vs AR(1) and `80.7–80.8` vs Matérn-3/2, so **`2*DeltaLL` is actually `642.3–643.0` (vs AR(1)) and `161.3–161.7` (vs Matérn-3/2)**.
- **figures_checked**: **52** distinct claimed figures (1 trigger call, 9 supplementary metrics + 9 bands, 16 annual component & ULR projections, 12 ETL / diagnostic / statistical claims, 6 valid-route claims, 8 shortcut/omission claims)
- **mismatches**: **3**
  1. Schedule Section 2.2 / Step 2.4 unit equation: `0.0074 W/(A^2/hr^2) * 47,829.28 A^2/hr^2 * 12 * 1.32^2 * 8,760 hr/yr = 64.83 MWh/yr = 0.06483 GWh/yr` (vs author `64.83 GWh/yr` via `/ 1,000,000` — off by `1,000x` dimensionally; `c_eddy` must be `0.0074 kW/(A^2/hr^2)` or `7.4 W/(A^2/hr^2)` with `/ 1,000,000,000`).
  2. Step 1.2 / Alternatives box `2*DeltaLL` vs discrete AR(1): author `321.1` vs actual `2*DeltaLL = 642.7` (`DeltaLL = 321.4`).
  3. Step 1.2 / Alternatives box `2*DeltaLL` vs block-averaged Matérn-3/2: author `81.5` vs actual `2*DeltaLL = 161.5` (`DeltaLL = 80.8`).
  *(Note: Step 3.4 CV Ridge validation `R^2` is reported as `0.3406`; 5-fold CV gives `0.3490` shuffled / `0.3202` sequential depending on fold split, while full-fit predictions `24.27` / `96.37 GWh` match exactly — benign split variation.)*
- **decision_reproduces**: **CONDITIONAL — YES** under the literal algebraic formula printed in PDF Section 2.2 (`FY2029`, `ULR = 9.02%`); **NO** under dimensionally consistent `W*hr -> GWh` conversion (`FY2031`, `ULR(FY2029) = 6.87%`, `ULR(FY2031) = 8.82%`).
- **determinism**: **`not_pinned`**
- **unpinned_forks**: **1 blocking fork**
  - **Fork 01 — Schedule Section 2.2 dimensional unit contradiction (`W/(A^2/hr^2)` vs `/ 1,000,000` -> `GWh/yr`)**:
    - Literal formula `/ 1,000,000`: `E_eddy = 34.29 / 43.40 / 64.83 / 66.81 GWh/yr`, `ULR = 7.46% / 9.02% / 10.05% / 10.76%` -> **`FY2029`**.
    - Physical `W*hr -> GWh` (`/ 1,000,000,000`, consistent with `Eddy_Loss_Coeff_W_per_A2hr2 = 0.0074` in Excel, `c_eddy = 0.0074 W/(A^2/hr^2)` in PDF, and Sections 1.2, 2.1, 2.3): `E_eddy = 0.034 / 0.043 / 0.065 / 0.067 GWh/yr`, `ULR = 5.23% / 6.87% / 7.55% / 8.82%` -> **`FY2031`** (`E_eddy` leaves band by 1,000x and trigger call flips).
- **giveaways**: **NONE** (all 11 input files scanned across CSV, NDJSON, SQLite, PDF, XLSX XML/comments/hidden sheets, and Python source; zero golden figures, zero method names, zero deliverable copies; `torrens_energy_balance_etl.py` performs Layer 1 conformation only with zero loss modeling or ULR arithmetic).

*(Note: Apart from the single dimensional contradiction in Section 2.2 and the two answer-block must-fixes — the `2*DeltaLL` factor-of-2 label and missing Step 3.2 random seed — the statistical/physical design across all three independent steps is exceptionally tight, reproducible, and well-pinned.)*

---

## Step 0: Pre-Flight

1. **Answer present**: **PASS**. Final recommendation (`FY2029`), Supplementary Questions (9 metrics with explicit bands and 3 deliverable summaries), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (6 valid routes, 2 tempting wrong approaches) are all populated with concrete values.
2. **Inputs belong to this task**: **PASS**. All 11 staged input files match `Torrens Valley Energy Co-operative Ltd`, `Schedule TVEC-ULR-2028`, FY2028–FY2031 regulatory window, and the 8.50% ULR reopener ceiling.

---

## Part A: Solution Correctness

### A.1 Telemetry Conformation Audit (`torrens_energy_balance_etl.py` vs Raw Exports)

Running `python3 -I inputs/torrens_energy_balance_etl.py` passed `6/6` validation checks and conformed all 5 raw streams cleanly per Schedule Section 1.2:
- `mv_feeder_15min_current_2025_2027.csv`: 74,451 raw -> 2,152 diagnostic quarantined, 299 superseded `EXP-2026Q2-R1` backfills dropped, 14,222 `kA->A` conversions, 37,518 ACST/ACDT realignments (including April 5, 2026 SA autumn DST fold) -> exact **72,000** rows (12 feeders x 6,000 consecutive intervals, all 71,988 adjacent timestamp gaps exactly `900.0 s`).
- `inverter_harmonic_current_polls_2025_2027.ndjson`: 9,044 raw -> 245 diagnostic quarantined, 399 stale `-R1-BF` backfills rejected, 1,538 `kA->A` conversions -> exact **8,400** irregular polls across 4 monitors (`PQ_BUS_AH01`, `PQ_BUS_BA02`, `PQ_BUS_EY04`, `PQ_BUS_FL03`), mean interval `0.9995 hr` (`1.00 hr`), min `0.3800 hr`, max `1.6197 hr`.
- `lateral_hourly_current_2025_2027.csv`: 24,451 raw -> 869 diagnostic quarantined, 542 `-R1` rows superseded by `-R2`, 5,004 `mA->A` conversions -> exact **23,040** rows (480 hours x 48 laterals).
- `substation_neutral_ct_2025_2027.sqlite`: 614 raw -> 36 diagnostic quarantined, 98 `-R1` rows superseded by `-R2`/`-REV2` (62 superseded duplicates + 36 stale backfills depending on arrival order), 113 `kA->A` conversions -> exact **480** hours (`0..479`).
- `lateral_fy2028_2031_profiles.csv`: 19,471 raw -> 1,039 diagnostic quarantined (`CAL_CHECK_SKIP`, `SIM_INJECT`), 3,650 `mA->A` conversions, 1 16-bit sequence rollover unwrapped (`65535 -> 0` at FY2031 hr 81 `LAT-207`) -> exact **18,432** rows (4 FYs x 96 hours x 48 laterals).

All parameters in `tvec_fy2028_2031_network_outlook.xlsx` match `schedule_tvec_ulr_2028.pdf` cell-for-cell (`E_billed_sales`: 1350, 1710, 2150, 2800 GWh/yr; `E_core_fixed`: 18.00; `L_y`: 1.02, 1.08, 1.12, 1.16; `kappa_y`: 0.98, 1.28, 1.40, 1.56; `gamma_y`: 0.96, 1.08, 1.32, 1.34; `R_neutral_zone`: 16.5 Ohm; `c_eddy`: 0.0074; `ULR_max`: 8.50%). Minor Excel hygiene note: `Neutral_Return_Parameters!D4:D7` (`=B4*C4`) have no cached formula values (`None` under `openpyxl(..., data_only=True)`).

### A.2 Independent Derivation vs Author Figures

| Item | Independent Derivation | Author Value | Status |
|---|---|---|---|
| **Step 1 — MV Feeder Conductor Joule Heating (`E_cond`)** | | | |
| Diurnal-detrended (24h+12h) lag-1 ACF / lag-2:lag-1 ratio | mean `0.4183` / `0.2354` (pooled `0.4188` / `0.2363`) | `0.4184` / `0.2354` | Agree |
| `2*DeltaLL` Block-OU vs discrete AR(1) | **`642.73`** exact (`DeltaLL = 321.37`; std-pooled `DeltaLL = 321.48`) | `321.1` (labeled `2*DeltaLL`) | **MISMATCH (2x)** |
| `2*DeltaLL` Block-OU vs block-Matérn-3/2 | **`161.53`** exact (`DeltaLL = 80.77`; std-pooled `DeltaLL = 80.65`) | `81.5` (labeled `2*DeltaLL`) | **MISMATCH (2x)** |
| Continuous-time correlation time `tau` (std-pooled cond / exact Kalman) | `9.984 min` (`u=1.5024`) / `9.986 min` (`u=1.5021`) | `9.98 min` (`u=1.5024`) [band `9.48–10.49`] | Agree |
| Vanmarcke attenuation factor `gamma(u)` | `0.642386` (35.76% attenuated) | `0.6424` (35.8%) | Agree |
| `E_cond(FY2028..FY2031)` (GWh/yr) | `45.92`, `73.87`, `87.33`, `106.88` (exact Kalman: `45.91, 73.86, 87.33, 106.87`) | `45.92`, `73.87` [71.28–76.45], `87.33`, `106.88` [103.14–110.62] | Agree |
| Valid Route 1 — Whittle spectral MLE (`tau`, FY29, FY31) | `9.99 min`, `73.86 GWh`, `106.86 GWh` | `9.99 min`, `73.86 GWh`, `106.87 GWh` | Agree |
| Valid Route 2 — Vanmarcke NLS 15–120m (`tau`, FY29) | `10.15 min` non-ov / `10.11 min` ov, `73.45` / `73.54 GWh` | `10.13 min`, `73.50 GWh` | Agree |
| Shortcuts — Direct 15m squaring / Linear 15m-30m extrap (FY29, FY31) | `50.51 / 72.19 GWh` and `62.68 / 90.26 GWh` | `50.51 / 72.19` and `62.68 / 90.26 GWh` | Agree |
| **Step 2 — Harmonic Eddy-Current Loss (`E_eddy`)** | | | |
| Unaliased 4 periodic modes (cyc/hr; scanned up to 50 cyc/hr) | `0.0416668, 0.0833332, 1.4149998, 2.6849998` (zero peaks above noise floor `0.0036` up to 50 cyc/hr) | `0.0416668, 0.0833332, 1.4149998, 2.6849998` | Agree |
| Variance fit `R^2` (4 modes vs <0.50 cyc/hr only) | `0.981020` vs `0.705156` (residual white noise `std=4.57 A`, lag-1 `0.0058`) | `0.9810` vs `0.7052` | Agree |
| Mean-square current slew rate `E[(dI/dt)^2]` | `47,829.28 A^2/hr^2` | `47,829.3` [band `46,155–49,503`] | Agree |
| `E_eddy(FY2028..FY2031)` — **Literal PDF Sec 2.2 (`/ 1,000,000`)** | `34.29`, `43.40`, `64.83`, `66.81` (**MWh/yr** if `c_eddy` in `W/(A^2/hr^2)`) | `34.29`, `43.40`, `64.83` [62.56–67.10], `66.81` [64.47–69.15] GWh/yr | **DIMENSIONAL MISMATCH** |
| `E_eddy(FY2028..FY2031)` — **Physical `W*hr -> GWh` (`/ 1,000,000,000`)** | **`0.0343`, `0.0434`, `0.0648`, `0.0668 GWh/yr`** | `34.29, 43.40, 64.83, 66.81 GWh/yr` | **MISMATCH (1,000x)** |
| Valid Route 3 — Huber-robust fit (`slew`, FY30 literal `/1e6`) | `47,812.48 A^2/hr^2`, `64.80 GWh` | `47,812.5`, `64.80 GWh` | Agree (under `/1e6`) |
| Valid Route 4 — Hann-tapered fit (`slew`, FY30 literal `/1e6`) | `47,742.05 A^2/hr^2`, `64.71 GWh` | `47,742.1`, `64.71 GWh` | Agree (under `/1e6`) |
| Shortcuts (FY30 literal `/1e6`): 1-hr FFT / 30m CubicSpline / `dt<=0.50` FD | `0.70` / `1.51` / `5.80 GWh` | `0.70` / `1.51` / `5.80 GWh` | Agree (under `/1e6`) |
| **Step 3 — Three-Phase Neutral-Return Loss (`E_neutral`)** | | | |
| 48-lateral phase recovery (BM intensity & WF amplitude, 20+5 seeds) | Unique `16/16/16` partition, 0 polish swaps, `R^2(I^2)=0.99583`, `RMSE(I)=1.90 A` | `16/16/16`, `R^2=0.9958`, `RMSE=1.90 A` | Agree |
| `E[I_N(y)^2]` FY2028–FY2031 (`A^2`) | `6,090`, `19,759`, `40,426`, `84,050` | `6,090`, `19,759`, `40,426`, `84,050` [81,108–86,991] | Agree |
| `E_neutral(FY2028..FY2031)` (`GWh/yr`) | `10.56`, `34.27`, `70.12`, `145.78` | `10.56`, `34.27` [33.07–35.47], `70.12`, `145.78` [140.68–150.88] | Agree |
| Valid Route 5 — Wirtinger Flow L-BFGS + 120-deg rounding | Identical partition: `84,050 A^2`, `145.78 GWh` | `84,050 A^2`, `145.78 GWh` | Agree |
| Valid Route 6 — Unsnapped rank-2 BM directly | `83,860.58 A^2` (`83,861`), `145.45 GWh` | `83,861 A^2`, `145.45 GWh` | Agree |
| Shortcuts — Diagonal OLS / 1,176-feat Ridge / Random CD | Diag `R^2=0.2620` (`9.45`/`12.71`); Ridge `24.27`/`96.37` (CV `R^2=0.3490`/`0.3202`); CD `R^2 <= -0.68` | Diag `0.2620` (`9.45`/`12.71`); Ridge `0.3406` (`24.27`/`96.37`); CD `<= -0.60` | Agree |
| **Combine — Statutory ULR & Trigger Year** | | | |
| ULR FY2028–FY2031 (literal Sec 2.2 `/1e6`) | `7.46%` (`-1.04 pp`), `9.02%` (`+0.52 pp`), `10.05%`, `10.76%` -> **FY2029** | `7.46%`, `9.02%`, `10.05%`, `10.76%` -> **FY2029** | Agree (under `/1e6`) |
| ULR FY2028–FY2031 (physical `W*hr -> GWh` `/1e9`) | **`5.23%`, `6.87%`, `7.55%`, `8.82%` -> FY2031** | **FY2029** | **FLIPS CALL** |
| Combine 3 shortcut claims (all 3 shortcuts; single-mechanism shortcut FY29) | All 3: `3.60%` (FY31) to `4.41%` (FY29) -> `NO_REOPENER`; single shortcuts FY29: `7.88%`, `6.92%`, `7.80%` | `3.60%` to `4.41%` (`NO_REOPENER`); `7.88%`, `6.92%`, `7.80%` | Agree |

### A.3 Internal Consistency & Band Audit
- Every figure agrees consistently across `Final recommendation`, `Answers to supplementary questions`, and `Step-by-step solution`.
- All 9 stated bands meet Audit v6 Rule 15 (`>= +-3%`): `tau` is `+-5.0%`; all 8 other metrics are `+-3.5%`. Under literal `/1e6`, all 6 Alternatives-box valid routes land well inside their respective bands and produce `FY2029`.
- **Gate A verdict**: **FAIL (minor prose errors + Section 2.2 dimensional inconsistency)** — `2*DeltaLL` is misstated by 2x (`321.1`/`81.5` instead of `642.7`/`161.5`), and Step 2.4 repeats the dimensionally inconsistent `c_eddy = 0.0074 W/(A^2/hr^2)` while computing GWh via `/ 1,000,000`.

---

## Part B: Determinism

### B.1 Committed Answer & Deciding Steps
- **Committed call**: Lodge statutory tariff reopener effective **FY2029** (rejecting FY2030, FY2031, and `NO_REOPENER`).
- **Deciding steps**: Three structurally independent estimation chains (`Step 1` sub-hourly OU deconvolution for `E_cond`, `Step 2` unaliased irregular-timestamp harmonic slew rate for `E_eddy`, `Step 3` rank-2 three-phase phasor sensing for `E_neutral`), combined into `ULR(y) = E_loss(y) / [E_billed_sales(y) + E_loss(y)] * 100%` against `8.50%`. Omitting or shortcutting any single mechanism pulls FY2029 ULR below 8.50% (`7.88%`, `6.92%`, or `7.80%`).

### B.2 Full Semantic & Methodological Fork Battery (26 Rows Run in Code)

| # | Alternative / Fork | Source | Key Figures (`ULR28 / ULR29 / ULR30 / ULR31`) | Call | Band Status | Pin / Verdict |
|---|---|---|---|---|---|---|
| 00 | Author baseline (Std-pooled OU + 4-mode OLS `/1e6` + Discrete BM) | Baseline | `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Reference |
| **01** | **Sec 2.2 Physical `W*hr -> GWh` conversion (`/ 1,000,000,000`) honoring `c_eddy = 0.0074 W/(A^2/hr^2)`** | **You / Unit & dimensional choice point** | `E_eddy = 0.034/0.043/0.065/0.067 GWh`; **`5.23% / 6.87% / 7.55% / 8.82%`** | **`FY2031` (FLIPS)** | **OUT OF BAND** (`Ee30=0.06`, `Ee31=0.07`) | **NO PIN FOUND — CONTRADICTED** (PDF Sec 2.2 & Excel `Harmonic_Eddy_Parameters` state `W/(A^2/hr^2)`, contradicting `/ 1,000,000 -> GWh/yr`; Sections 1.2, 2.1, 2.3 use `/ 10^9` for `W*hr -> GWh`) |
| 02 | ULR denominator = `E_billed_sales` only (instead of injected energy) | Choice point (denom) | `8.06% / 9.91% / 11.18% / 12.05%` | `FY2029` | All in band | **PINNED (stated)**: PDF Sec 3.1 `ULR(y) = E_loss(y) / [ E_billed_sales(y) + E_loss(y) ] * 100%` (also keeps `FY2029`) |
| 03 | Leap-year `8,784 hr/yr` for FY2028 (includes Feb 29, 2028) | Choice point (annualising) | `7.47% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | **PINNED (stated)**: PDF Secs 2.1–2.3 `* 8,760` and Excel `Hours_Per_Year = 8760` for FY2028 |
| 04 | Rounding intermediate GWh to 2 decimals before ULR | Choice point (rounding) | `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | **PINNED (stated)**: PDF Sec 3.2 *"full internal floating-point precision through to final percentage ULR(y)"* |
| 05 | Step 1 Exact Kalman OU MLE (unstandardized per-feeder var) | Choice point (estimator) | `tau=9.99`, `Ec29=73.86`, `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Valid route — inside band, same call |
| 06 | Step 1 Per-feeder Block-OU MLE (12 distinct `tau_f` in `9.50–10.37 min`) | Choice point (aggregation) | `mean tau=9.99`, `Ec29=73.84`, `7.46% / 9.02% / 10.05% / 10.75%` | `FY2029` | All in band | Valid route — inside band, same call |
| 07 | Step 1 Whittle spectral MLE | Box VR1 | `tau=9.99`, `Ec29=73.86`, `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Valid route — inside band, same call |
| 08 | Step 1 Multi-scale Vanmarcke NLS (15m–120m rollups) | Box VR2 | `tau=10.15` (ov `10.11`), `Ec29=73.45`, `7.44% / 9.00% / 10.03% / 10.74%` | `FY2029` | All in band | Valid route — inside band, same call |
| 09 | Step 1 96-bin empirical Adelaide local-time TOD detrending + OU MLE (also MoM `r1` / `r2/r1`: `73.70` / `72.86`) | Choice point (detrending / DST) | `tau=10.07`, `Ec29=73.32`, `7.44% / 8.99% / 10.03% / 10.73%` | `FY2029` | All in band | Valid route — inside band, same call (UTC 96-bin gives `73.34`; `h=1..4` gives `73.87`) |
| 10 | Step 1 Strongest rival: Block-OU + additive white measurement noise (excluding noise) | Strongest rival (model family) | `tau=10.44`, `r_noise=2.90%`, `Ec29=70.87`, `7.34% / 8.87% / 9.92% / 10.63%` | `FY2029` | Out (`Ec29=70.87 < 71.28`) | **PINNED (forced by data + Sec 2.1)**: Exact Kalman LR `2*DeltaLL = 3.77 < 3.84` (`p=0.052`), `DeltaBIC = +7.41` rejects extra noise parameter; Sec 2.1 posits no instrument noise in integrating meters (unlike Sec 2.2); still calls `FY2029` |
| 11 | Step 1 Rival kernels: Block-Matérn-3/2 MLE / Block-SqExp MLE / Discrete AR(1) | Notes / Box wrong / model family | M3/2 `Ec29=63.96` (`8.54%`), SqExp `gamma=0.807`, AR(1) `phi=0.419` | `FY2029` (M3/2) | Out (`Ec29=63.96`) | **PINNED (forced by data + Sec 3.2)**: Rejected by exact `2*DeltaLL = 161.5` (M3/2), `498.1` (SqExp), `642.7` (AR(1)); empirical `r2/r1 = 0.235` vs `0.130` (M3/2), `0.045` (SqExp), `0.418` (AR(1)) |
| 12 | Step 1 Direct 15-min interval squaring (`gamma = 1`) | Box wrong 1 / Notes | `Ec29=50.51`, `6.58% / 7.88% / 8.99% / 9.76%` | `FY2030` | Out (`Ec29=50.51`) | **PINNED (stated + standard practice)**: Jensen's inequality / Sec 2.1 *"integrates instantaneous squared current I_f(t)^2 continuously"* + Sec 3.2 |
| 13 | Step 1 Linear 15m/30m variance extrapolation | Box wrong 1 / Notes | `Ec29=62.68`, `7.04% / 8.48% / 9.55% / 10.28%` | `FY2030` | Out (`Ec29=62.68`) | **PINNED (forced by data + Sec 3.2)**: Linear extrapolation ignores convex Vanmarcke attenuation and fails positive-MA block-OU likelihood diagnostics |
| 14 | Step 2 Huber-robust simultaneous harmonic regression | Box VR3 | `slew=47,812.5`, `Ee30=64.80`, `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Valid route — inside band, same call (under `/1e6`) |
| 15 | Step 2 Hann-tapered weighted harmonic fit | Box VR4 | `slew=47,742.1`, `Ee30=64.71`, `7.45% / 9.02% / 10.05% / 10.75%` | `FY2029` | All in band | Valid route — inside band, same call (under `/1e6`) |
| 16 | Step 2 Per-monitor separate harmonic fits averaged across 4 `monitor_id`s (also exact nominal freqs & ETL 6-dec hr) | Choice point (stratification / precision) | `slew=47,829.1`, `Ee30=64.83`, `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Valid route — all 4 monitors share identical amplitudes & phases; inside band, same call |
| 17 | Step 2 Uniform 1-hr linear/bin resampling + FFT | Box wrong 1 / Notes | `slew=519.2`, `Ee30=0.70`, `5.25% / 6.89% / 7.57% / 8.84%` | `FY2031` | Out (`slew=519`, `Ee30=0.70`) | **PINNED (forced by data + Sec 2.2/3.2)**: Aliases away `1.415` and `2.685 cyc/hr` modes (`R^2 = 0.7052` vs `0.9810`) |
| 18 | Step 2 30-min CubicSpline analytic derivative | Box wrong 1 / Notes | `slew=1,113.5`, `Ee30=1.51`, `5.28% / 6.92% / 7.60% / 8.86%` | `FY2031` | Out (`slew=1113`, `Ee30=1.51`) | **PINNED (forced by data + Sec 2.2/3.2)**: Low-pass filters super-Nyquist oscillations (`1.415`, `2.685 cyc/hr`) |
| 19 | Step 2 Shortest-gap finite differences (`dt <= 0.50 hr`, `n=806`) | Notes / choice point | `slew=4,281.7`, `Ee30=5.80`, `5.43% / 7.07% / 7.77% / 8.99%` | `FY2031` | Out (`slew=4282`, `Ee30=5.80`) | **PINNED (forced by data + Sec 2.2/3.2)**: Min gap `0.380 hr` > half-period `0.186 hr` of `2.685 cyc/hr` mode, severely sinc-attenuating slew rate and mixing white noise |
| 20 | Step 3 Amplitude Wirtinger Flow L-BFGS + 120-deg rounding | Box VR5 | `I_N^2(31)=84,050`, `En31=145.78`, `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Valid route — recovers identical 16/16/16 partition across 5/5 seeds |
| 21 | Step 3 Unsnapped rank-2 Burer-Monteiro (and unsnapped WF: `83,932 A^2`, `145.58 GWh`) | Box VR6 / Strongest rival | `I_N^2(31)=83,861`, `En31=145.45`, `7.46% / 9.02% / 10.05% / 10.75%` | `FY2029` | All in band | Valid route — inside band, same call |
| 22 | Step 3 Adding historical CT residual variance (`+3.61 A^2`) to forecast `E[I_N^2]` | Choice point (noise bias) | `I_N^2(31)=84,053`, `En31=145.79`, `7.46% / 9.02% / 10.05% / 10.76%` | `FY2029` | All in band | Negligible (`+0.006 GWh`); inside band, same call |
| 23 | Step 3 Diagonal `1 + I_m + I_m^2` OLS | Box wrong 2 / Notes | `En29=9.45`, `En31=12.71`, `7.27% / 7.80% / 7.77% / 6.80%` | `NO_REOPENER` | Out (`En29=9.45`, `En31=12.71`) | **PINNED (forced by data + Sec 2.3/3.2)**: Ignores cross-lateral phase cancellation; `R^2 = 0.2620` (CV `-0.2406`) vs `0.9958` |
| 24 | Step 3 Full 1,176-feature degree-2 CV Ridge (plus Random CD, Sequential 1/3 split, Mount Barker 4-lateral subset) | Box wrong 2 / Notes / Population | Ridge `En29=24.27`, `En31=96.37` (`8.53%`); Seq `En31=33.46`; MB-4 `R^2=-0.443` | `FY2029` (Ridge) / `NO_REOPENER` (Seq) | Out (`En29=24.27`, `En31=96.37`) | **PINNED (forced by data + Sec 2.3/3.2)**: Underdetermined (`p=1176 > T=480`), CV `R^2 = 0.3490/0.3202`; CD `<= -0.68`; Seq `-0.91`; MB-4 `-0.44` vs `0.9958` |
| 25 | Combined min/max across all valid routes (LocalTOD+Hann+Unsnap vs StdOU+OLS+Discrete) | Margin stress test | `ULR28: 7.44–7.46%`, `ULR29: 8.99–9.02%`, `ULR30: 10.02–10.05%`, `ULR31: 10.72–10.76%` | `FY2029` | All in band | Spread only `0.03 pp` vs `+0.49 pp` margin above `8.50%` (once Sec 2.2 unit bug fixed) |
| 26 | `ddof=1` vs `ddof=0` in Step 1 `Var_15m` (plus skipping ETL `kA->A` / diagnostics) | Choice point / Data anomalies | `ddof=1`: `7.46% / 9.02% / 10.05% / 10.76%` (`+0.01%`); No `kA->A`: `mean(I^2)` drops `-18.1%` | `FY2029` (`ddof=1`) | `ddof=1` in band | ETL anomalies **PINNED (stated)** by PDF Sec 1.2 & `torrens_energy_balance_etl.py` |

### B.3 Convention Check (Part B Step 5)
- **Step 2.2 Unit Conversion (`c_eddy = 0.0074 W/(A^2/hr^2)` with `/ 1,000,000` -> `GWh/yr`)**: **CONTRADICTED**.
  - Supporting author's numerical output: PDF Section 2.2 prints `E_eddy(y) = 12 * c_eddy * (gamma_y^2) * E[(dI/dt)^2] * 8,760 / 1,000,000` labeled `(GWh/yr)`.
  - Supporting physical `/ 1,000,000,000` (`FY2031`): The very next sentence of PDF Section 2.2 states `c_eddy = 0.0074 W / (A^2/hr^2)`; `tvec_fy2028_2031_network_outlook.xlsx` (`Harmonic_Eddy_Parameters`) labels Col C `Eddy_Loss_Coeff_W_per_A2hr2 = 0.0074` (without printing `/ 1,000,000`); PDF Section 1.2 mandates conforming to canonical engineering units (`Amperes, Ohms, and GWh per year`); and PDF Sections 2.1 and 2.3 both divide `W * hr/yr` by `1,000,000,000` to obtain `GWh/yr`.
- All other conventions (injected-energy ULR denominator, `8,760 hr/yr`, full float precision, 48-lateral 3-phase vector sum, diagnostic quarantine, batch/sequence precedence, SA DST realignment) are **STATED** in `schedule_tvec_ulr_2028.pdf` and `tvec_fy2028_2031_network_outlook.xlsx`, with zero contradictions.

### B.4 Prompt-Instruction Replay & Population as Named (Part B Step 6)
- Prompt: *"When will Torrens Valley Energy Co-operative Ltd first cross its 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, and what drives the annual loss profile? The statutory filing needs a short slide deck covering the trigger year and annual loss breakdown. Network finance will trace the FY2028 to FY2031 projections in a workbook, while engineering needs a Python script that rebuilds the figures from the operating records."*
- Literal population: Torrens Valley Energy Co-operative Ltd across FY2028–FY2031 (`12` rural MV feeders, `48` laterals, `8,400` conformed harmonic polls, `4` fiscal years). Matches the author's scope literally.
- Three unrelated registers (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, `sa_streetlighting_luminaire_schedule_2028.xlsx`) sit cleanly outside Schedule Sections 2 and 3.
- Note on `tau` units (Gate E / Rule 7): Schedule Section 2.1 intentionally does not name `tau` or its time unit (to avoid leaking the OU method), so grading `tau` should accept unit-equivalent expressions (`9.98 min` = `0.1664 hr` = `599 s`).

### B.5 Margin Analysis (Part B Step 7)
- **Including Fork 01 (Section 2.2 unit contradiction)**: **FAIL** — physical `W*hr -> GWh` (`/ 10^9`) drops `ULR(FY2029)` from `9.02%` to `6.87%` (crossing the `8.50%` ceiling by `-1.63 pp`) and flips the trigger year to **FY2031** (`8.82%`).
- **Excluding Fork 01 (once Section 2.2 units are repaired)**: **PASS (robust)** — across all defensible variants across all 3 steps, `ULR(FY2028)` spans `7.44%–7.46%` (`-1.04` to `-1.06 pp` below `8.50%`) and `ULR(FY2029)` spans `8.99%–9.02%` (`+0.49` to `+0.52 pp` above `8.50%`). The gap to threshold (`0.49 pp`) is `>16x` the valid-variant spread (`0.03 pp`).

### B.6 Reproducibility & Seeds (Part B Step 9)
- Step 3.2 uses Burer-Monteiro L-BFGS factorization of `U in R^(48x2)` (and Step 3.4 uses CV Ridge and random-start coordinate descent), which depend on random initialization/splits, yet **no seed is stated** in `submission.md`.
- Re-running Burer-Monteiro L-BFGS across **20 independent random seeds** (plus 5 amplitude Wirtinger Flow seeds) recovered the **exact same 16/16/16 phase partition** in `25/25` runs (0 polish swaps), and unsnapped `FY2031 E[I_N^2]` stayed constant at `83,860.5821–83,860.5827 A^2`.
- Per Audit v6 Rule 5 / Part B Step 9: call and figures are 100% seed-invariant; missing seed is a **must-fix** (not a fail).

### B.7 Data Anomalies & Giveaways (Part B Steps 10–11)
- **Data anomalies**: All diagnostic frames, mixed `kA`/`mA`/`A` units, ACST/ACDT/UTC timestamps including the April 5, 2026 DST fold, superseded `-R1`/`-R1-BF` batches, `-REV2` SQLite revisions, and the 16-bit sequence rollover in FY2031 profiles have an explicit stated policy in Schedule Section 1.2 and canonical implementation in `torrens_energy_balance_etl.py`.
- **Giveaways**: None found across all 11 input files. All Gate B recommendation vocabulary (`Torrens Valley Energy Co-operative Ltd`, `Schedule TVEC-ULR-2028`, `reopener`, `FY2029`, `Joule heating`, `eddy-current`, `neutral-return`, `slew rate`, `8.50`, `16.5`, `0.0074`, `18.00`) is grounded in the shipped inputs.

---

## Fix (Exact Required Changes)

1. **`input_files` (BLOCKING — resolves `not_pinned` / SEND_BACK; zero change to any numeric target or `FY2029` call)**:
   - **Preferred (preserves exact numeric constant `0.0074` and `/ 1,000,000`)**:
     - In `target/schedule_tvec_ulr_2028.pdf` (Page 1, Section 2.2): change `where c_eddy = 0.0074 W / (A^2/hr^2)` to **`where c_eddy = 0.0074 kW / (A^2/hr^2)`** (making `kW * hr / 1,000,000 = GWh` dimensionally exact).
     - In `target/tvec_fy2028_2031_network_outlook.xlsx` (Sheet `Harmonic_Eddy_Parameters`, cell `C3`): change column header `Eddy_Loss_Coeff_W_per_A2hr2` to **`Eddy_Loss_Coeff_kW_per_A2hr2`** (keeping value `0.0074`). While regenerating the workbook, recalculate/cache formula values in `Neutral_Return_Parameters!D4:D7` (`=B4*C4` -> cached `198.0`).
     - *(Equivalent alternative: change `c_eddy` to `7.4 W / (A^2/hr^2)` in PDF, Excel, and solution, and change `/ 1,000,000` in PDF Section 2.2 to `/ 1,000,000,000`.)*
   - Rebuild `target.zip` and verify byte-identical numeric outputs (`E_eddy = 34.29, 43.40, 64.83, 66.81 GWh/yr`, `ULR = 7.46%, 9.02%, 10.05%, 10.76%`, trigger `FY2029`).

2. **`solution` (`submission.md` — and mirror in golden deliverables if those strings appear there)**:
   - **Step 2.4**: update `c_eddy = 0.0074 W/(A^2/hr^2)` to **`c_eddy = 0.0074 kW/(A^2/hr^2)`** (matching the repaired Schedule & Excel register).
   - **Step 1.2 & Alternatives box (Tempting wrong approach 1)**: correct the factor-of-2 likelihood-ratio label from `2*DeltaLL = 321.1` (vs discrete AR(1)) and `81.5` (vs Matérn-3/2) to exact **`2*DeltaLL = 642.7` vs discrete AR(1) and `161.5` vs block-averaged Matérn-3/2** (or explicitly label `321.4` and `80.8` as `DeltaLL`, not `2*DeltaLL`).
   - **Step 1.3 (rebuild transparency)**: note that the conditional Gaussian ARMA(1,1) MLE pools unit-variance-standardized residuals across the 12 feeders (which reproduces exact `u = 1.5024`, `tau = 9.98 min`, `FY2029 = 73.87 GWh`, `FY2031 = 106.88 GWh`; unstandardized exact Kalman MLE gives `tau = 9.99 min`, `73.86` / `106.87 GWh`).
   - **Step 3.2 (Rule 5 / Part B Step 9 seed requirement)**: state the fixed random seed (e.g., `seed = 42` or multi-seed initialization) used for Burer-Monteiro L-BFGS factorization of `U in R^(48x2)` (and note seed invariance across runs).
   - **Supplementary Questions 1a**: add unit equivalence `(0.1664 hr / 599 s)` beside `9.98 min` (band `9.48 to 10.49 min`) so any valid time unit passes cleanly.

3. **`prompt`**: **None required** (the prompt is concise, leak-free, and unambiguous on the decision and deliverables).
