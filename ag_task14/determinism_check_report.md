# Determinism Audit Report — `ag_task14` (Holistic Audit v6, Determinism Mode)

- **Audit workspace**: `/tmp/holistic-ag_task14-determinism-az3b_7ud` (11 input files; determinism mode; client spec `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`; isolation honored — only workspace inputs and written answer blocks were read; `DESIGN_NOTE.md`, `generator/`, `golden/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, and the stump answer were never accessed).
- **Input MD5s (`manifest.json`)**:
  - `prompt.txt`: `b0d79f6cbb2adaa5d507f0e2df970155`
  - `target.zip`: `8c9eb835679cd77888713379a579b0ff`
  - `submission.md`: `0548b39788e626b49f568a7af52a0886`

---

## Verdict & Disposition

- **Verdict**: **`DETERMINISTIC`**
- **Disposition**: **`FIX_NOW`** (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `target/`).

### Holistic Audit Summary Lines
- **correctness**: `pass` (all staged counts, headline recommendations, supplementary figures, and Step-by-Step outputs independently derived and matched to reported precision; minor band-completeness and prose-precision edits required in `submission.md` answer blocks only)
- **figures_checked**: 26 deciding and supporting figures + 16 valid box variants + 6 wrong-approach routes + 18 fork rows (all run in code via `python3 -I`)
- **mismatches**: 0 headline/deciding mismatches. Minor answer-block precision/band issues:
  1. Missing acceptance bands on `P5` MWh, `P5` 3-yr Net Value, and `P4` 3-yr Net Value in `Answers to the supplementary questions`.
  2. Unpropagated Net Value bands on `P1`, `P2`, `P3` (applying `+/- 3.5%` / `+/- 4.0%` after subtracting fixed Capex narrows implied MWh tolerance and creates an internal inconsistency on `P3`: direct empirical mean passes P3 MWh `3,226.3` in `[3,188.7, 3,454.5]` yet misses P3 Net Value `1,110.6` vs `[1,117.0, 1,210.0]`).
  3. Minor precision/clarity items in the Alternatives box and Step-by-Step (Rule 6): 3-of-4 NILM consensus figure `3,727.9 MWh/yr (NZD 1,409.0k)` is the equal-accuracy model's self-estimate (`e = 0.2670, pi = 0.4705`) whereas realized net recovery of `k >= 3` under Sym-DS posteriors is `4,085.0 MWh/yr (NZD 1,607.2k)`; `5,183.7 MWh/yr` is 1%-Winsorized `[1%, 99%]` rather than 1%-trimmed; 5-knot piecewise-linear spline `3,370.4 / 4,281.8` requires stating knot locations `[1, 3, 6, 9, 12]`; 1-month vs 2-month bin outputs should be stated separately; exact Step 2 `t`-stats (`df = 8,344`) are `218.7` vs `0` and `563.0` vs `1` (vs `218.6` / `563.1` written).
- **decision_reproduces**: `yes` — Fund **`P1_NILM_Bayes_Filter` + `P2_Urban_DOE_Unlock`** (Capex `NZD 1,360.0k <= 1,400k`, 3-yr Net Value `NZD 4,176.7k`, margin `+NZD 255.4k` over runner-up `P1 + P4` at `NZD 3,921.3k`).
- **determinism**: `pinned` (decision uniquely forced across every defensible estimator, choice point, and combined rival; answer-block bands need repair under `FIX_NOW` so no valid rival is unfairly marked outside band).
- **unpinned_forks**: None that flip the call. Band-coverage gaps in `submission.md` only:
  - `P5` unbanded in answer block: author's own valid Step 2 box routes give `P5 = 293.2 MWh/yr / -497.3k` (hold-hours free-intercept OLS, `+5.9%` MWh) and `394.0 MWh/yr / -441.3k` (Huber IRLS, `+42.3%` MWh / `+12.9%` Net Val), while `alpha_phys in [0.260, 0.300]` maps `P5` to `[-143.0, +685.4 MWh/yr]` and `[-739.4, -279.6 NZD k]` (always negative, always ranked #5).
  - `P4` Net Value unbanded in answer block: valid Step 3 rivals span `1,679.1k` (Huber NLS) to `1,756.2k` (WNLS `1/mu^2`); propagated from stated P4 MWh band `[4,100.3, 4,441.9]` -> `[1,605.7, 1,795.3]`.
  - `P3` Net Value band `[1,117.0, 1,210.0]` excludes direct empirical mean (`3,226.3 MWh/yr` / `1,110.6k`) only because Capex was not excluded prior to applying `+/- 4.0%` (propagated band `[1,089.7, 1,237.2]` admits it cleanly).
  - Asymmetric 3rd-moment Parisi spectral MoM (`e0 = 0.0703`, `P1 = 4,953.1 MWh/yr`, `Net Val = 2,089.0k`, same 7 patterns, same `{P1, P2}` call): falls outside P1 MWh `[5,009.0, 5,372.4]` because 3rd central moments are numerically ill-conditioned near `pi = 0.5` (`TVD = 0.0090` vs `0.0042` Asym EM / `0.0057` Sym EM); every EM, Bayesian, and symmetric spectral estimator stays tightly in `[5,118.6, 5,208.2]`.
- **giveaways**: `none` (all 11 input files scanned across CSV, PY, XLSX XML, and PDF text; zero golden results or method leaks in inputs; Gate B vocabulary 100% grounded in `schedule_adf_flex_2028.pdf` and `fy2028_remediation_programme_register.xlsx`).

---

## Step 0: Pre-flight — PASS

1. **Answer present**: Final recommendation, supplementary answers, Step-by-Step (Stage 0 + Independent steps 1–3 + Combine), and Alternatives box are all populated with concrete values.
2. **Inputs belong to this task**: All 11 files belong to Aotearoa Distributed Flex Ltd (Waikato, Canterbury, Auckland, Wellington; FY2028 DER remediation programs `P1..P5`; 2025–2027 operational extracts plus 3 benign distractors: `lidar_vegetation_clearance_2027.csv`, `transformer_dga_lab_samples_2027.csv`, `waikato_pole_attachment_tariff_2028.xlsx`).

---

## Part A: Solution Correctness — PASS (Independent Derivation vs Author)

All figures were derived from `inputs/` via independent scripts in `work/` before comparison.

### Stage 0: Staging ETL & Clean-Room Verification
Running `inputs/aotearoa_der_conformation_etl.py` unmodified (`Schema audit: PASS (0 issues)`) and an independent clean-room implementation written solely from `schedule_adf_flex_2028.pdf` Section 1.2 produce **identical row keys and values** (`max_val_diff <= 5e-5` purely from 4-decimal CSV formatting):

| Stream | Raw | `BENCH_DIAG` | Dups/Superseded | Staged (Shipped ETL) | Staged (Clean-Room) | Author | Match |
|---|---:|---:|---:|---:|---:|---:|---|
| `nilm_events` | 37,140 | 240 | 900 | 36,000 | 36,000 | 36,000 | Exact |
| `adms_headroom` | 27,041 | 150 | 611 | 26,280 | 26,280 | 26,280 | Exact |
| `switching_bookings` | 8,705 | 90 | 270 | 8,345 | 8,345 | 8,345 | Exact |
| `substation_bay` | 26,926 | 150 | 496 | 26,280 | 26,280 | 26,280 | Exact |
| `calibration_checks` | 14,808 | 120 | 288 | 14,400 | 14,400 | 14,400 | Exact |

Key integrity checks: 0 nulls across all staged columns; exact 1:1 `(substation_id, slot_utc)` match between `adms_headroom` and `substation_bay` (26,280 rows = 4,380 hrs/substation across 6 substations); 100% of 8,345 `switching_bookings` keys join to ADMS/Bay; 0 ambiguous DST fold timestamps; 0 rollover-straddling duplicate keys; `stale_dropped = 0`.

### Deciding Figures Reconciliation (Derived vs Author)

| Metric | Independently Derived | Author Written | Author Stated Band | Status |
|---|---:|---:|---|---|
| **Main call** | Fund `P1_NILM_Bayes_Filter` + `P2_Urban_DOE_Unlock` | Fund `P1_NILM_Bayes_Filter` + `P2_Urban_DOE_Unlock` | — | Exact |
| Combined Capex (NZD k) | `1,360.0` (`<= 1,400`) | `1,360.0` | Exact | Exact |
| Combined 3-yr Net Value (NZD k) | `4,176.745` (`4,176.7`) | `4,176.7` | — | Exact |
| Runner-up `P1 + P4` 3-yr Net Value (NZD k) | `3,921.322` (`3,921.3`) | `3,921.3` | — | Exact |
| Margin over runner-up (NZD k) | `+255.423` (`+255.4`) | `+255.4` | — | Exact |
| **Step 1**: Latent prevalence `pi` | `0.470540` (`0.4705`) | `0.4705` | — | Exact |
| **Step 1**: Classifier error rates `e` | `[0.0636, 0.2173, 0.3537, 0.3885]` | `[0.0636, 0.2173, 0.3537, 0.3885]` | — | Exact |
| **Step 1**: GridPulse-v3 error rate | `0.0636` (`0.064`) | `0.064` | `0.049 to 0.079` | Exact |
| **Step 1**: Dispatched patterns (`P > 7/11`) | 7 (`min post 0.7578`, `max rej 0.5582`) | 7 (`0.758` / `0.558`) | — | Exact |
| **Step 1**: `P1` Annual Net Recovery (MWh/yr) | `5,190.703` (`5,190.7`) | `5,190.7` | `5,009.0 to 5,372.4` | Exact |
| **Step 1**: `P1` 3-yr Net Value (NZD k) | `2,220.840` (`2,220.8`) | `2,220.8` | `2,143.1 to 2,298.5` | Exact (band narrower than MWh-propagated `[2,120.0, 2,321.7]`) |
| **Step 2**: Non-hold `mean|bay - adms|` (MW) | `0.121736` (`0.1217`) | `0.1217` | — | Exact |
| **Step 2**: `alpha_phys` (through-origin OLS) | `0.279728` (`0.280`, `SE 0.001279`) | `0.2797` / `0.280` (`SE 0.0013`) | `0.260 to 0.300` | Exact |
| **Step 2**: `P2` Annual Recovery (MWh/yr) | `4,785.415` (`4,785.4`) | `4,785.4` | `4,617.9 to 4,952.9` | Exact |
| **Step 2**: `P2` 3-yr Net Value (NZD k) | `1,955.905` (`1,955.9`) | `1,955.9` | `1,887.4 to 2,024.4` | Exact (band narrower than MWh-propagated `[1,862.9, 2,048.9]`) |
| **Step 2**: `P5` Annual Recovery (MWh/yr) | `276.834` (`276.8`) | `276.8` | *(omitted)* | **FIX_NOW: add band** |
| **Step 2**: `P5` 3-yr Net Value (NZD k) | `-506.357` (`-506.4`) | `-506.4` | *(omitted)* | **FIX_NOW: add band** |
| **Step 3**: Residential curvature `b2` (`t`) | `-0.49286` (`t = -116.68`) | `-0.49286` (`t = -116.7`) | — | Exact |
| **Step 3**: C&I curvature `b2` (`t`) | `+6.39621` (`t = +91.81`) | `+6.39621` (`t = +91.8`) | — | Exact |
| **Step 3**: Residential power-law `(c, p)` | `(24.3332, 0.4036)`, cut `24.40%` | `(24.3332, 0.404)`, cut `24.4%` | — | Exact |
| **Step 3**: C&I power-law `(c, p)` | `(15.4557, 1.7377)`, cut `70.02%` | `(15.4557, 1.738)`, cut `70.0%` | — | Exact |
| **Step 3**: `P3` Annual Savings (MWh/yr) | `3,321.577` (`3,321.6`) | `3,321.6` | `3,188.7 to 3,454.5` | Exact |
| **Step 3**: `P3` 3-yr Net Value (NZD k) | `1,163.475` (`1,163.5`) | `1,163.5` | `1,117.0 to 1,210.0` | Exact (**FIX_NOW**: narrow band vs propagated `[1,089.7, 1,237.2]`) |
| **Step 3**: `P4` Annual Savings (MWh/yr) | `4,271.139` (`4,271.1`) | `4,271.1` | `4,100.3 to 4,441.9` | Exact |
| **Step 3**: `P4` 3-yr Net Value (NZD k) | `1,700.482` (`1,700.5`) | `1,700.5` | *(omitted)* | **FIX_NOW: add band** |

### Alternatives Box Verification (Valid Routes & Wrong Approaches)
- **Step 1 valid routes**: Asym 9-param EM = `5,133.4` (box `5,133.4`, IN); Sym triplet MoM = `5,118.6..5,128.3` depending on `pi` estimator (box `5,120.4`, IN); Mean-event MWh plug-in = `5,193.3` (box `5,193.3`, IN); Laplace-smoothed EM (`1/cell`) = `5,189.7` (box `5,189.7`, IN); 1%-Winsorized `[1%, 99%]` = `5,183.7` (box `5,183.7`, mislabeled "1%-trimmed"; true 1%-trimmed `[0.5%, 99.5%]` rescaled = `5,184.9`, IN). All identify the exact 7 optimal patterns and `{P1, P2}`.
- **Step 2 valid routes**: Ratio of totals = `4,785.0` (exact); free-intercept all-hours OLS = `4,785.7` (exact); hold-hours free-intercept OLS = `4,789.5` (exact); substation FE OLS (all hours) = `4,785.7` (exact); Huber IRLS (MAD scale) = `4,814.8` (exact); multivariate bay-load OLS = `4,785.7` (exact). All yield `alpha_phys` in `[0.2741, 0.2798]` and keep `P2` inside band. **Note**: Huber IRLS moves `P5` to `394.0 MWh/yr` (`-441.3k`) and hold-hours free-intercept moves `P5` to `293.2 MWh/yr` (`-497.3k`), proving why `P5` requires an explicit band in `submission.md`.
- **Step 3 valid routes**: Log-log + Duan smearing = `3,321.3 / 4,277.0` (exact); fractional poly `[sqrt(q), q, q^2]` = `3,291.0 / 4,271.1` (exact); 5-knot piecewise-linear `[1,3,6,9,12]` = `3,370.4 / 4,281.8` (exact; note `[2,4,6,8,10]` gives `3,467.9 / 4,276.7`); Huber NLS = `3,288.9..3,296.6 / 4,227.2..4,232.6` (box `3,300.8 / 4,233.7`, minor `f_scale` difference, all IN); 1-month Riemann bins = `3,298.3 / 4,258.3` (exact; 2-month bins = `3,292.8 / 4,253.2`, IN).
- **Wrong approaches & pins**:
  - *3-of-4 NILM consensus & pairwise-agreement linear weighting*: Both select the exact same 5 patterns (`k >= 3`). Under the equal-accuracy pooled pairwise-agreement model (`e = 0.267024, pi = 0.470491`, `TVD = 0.14045`), `k >= 3` gives **`3,727.9 MWh/yr` (`NZD 1,409.0k`)** (exact match to box!). Evaluated under the true heterogeneous Sym-DS posterior, `k >= 3` yields `4,085.0 MWh/yr` (`NZD 1,607.2k`). Union rule (`k >= 1`) gives `-2,568.1 MWh/yr` (exact). Ruled out by 16-cell contingency TVD (`0.1405` vs `0.0057`, `p = 0.688` for Sym-DS chi-square `df = 10` vs `2*dLL > 4,689` against equal accuracy) and Schedule Section 2.1's net-energy-maximizing rule.
  - *ADMS-only (`alpha = 1.0`), N-1 safety exclusion (`alpha = 0.94`), paper holds (`alpha = 0.0`)*: Give `P2 = -122.8k`, `P2 = +50.4k`, and `P5 = +2,708.8k` (box `2,708.9`, 0.1 rounding) respectively. Ruled out by bay-meter reconciliation rejecting `alpha = 0` (`t = 218.7`) and `alpha = 1` (`t = 563.0`).
  - *Linear-in-age calibration drift (`b * q`, 50% cut)*: Gives `P3 = 5,330.6 MWh/yr` (`NZD 2,278.5k`) and `P4 = 3,832.0 MWh/yr` (`NZD 1,456.8k`) (exact match!). Ruled out by opposite-signed within-cycle curvature (`t = -116.7` Residential, `t = +91.8` C&I).

---

## Part B: Determinism & Gates A–E

### Gates A–E Summary
- **Gate A (Correctness, Grain, Attribution)**: **PASS** — every staged count and metric respects exact row grain (`event_id`, `(substation_id, slot_utc)`, `booking_id`, `check_id`) and attributes every metric to its documented program.
- **Gate B (Grounded Facts & Vocabulary)**: **PASS** — every commercial constant (`Capex`, `c_fp = 1.75`, `12,000 events/yr`, `1,040 / 5,200`, `620 / 5,450 / 3.80x`, `24,000 / 1,200`, `T_old = 12`, `T_new = 6`, `drift(0) = 0`, `3 yr`, `NZD 185/MWh`, `0.555`, `<= NZD 1,400k`) is explicitly grounded in BOTH `schedule_adf_flex_2028.pdf` and `fy2028_remediation_programme_register.xlsx` with zero contradictions. (Minor informational note: `Commercial_Parameters!B5` stores formula `=B3*B4/1000` with uncached value `None`, while Schedule Sec 3.1 explicitly states `NZD 0.555 thousand per MWh/yr`.) Every distinctive term in Final Recommendation hits `schedule_adf_flex_2028.pdf` and `fy2028_remediation_programme_register.xlsx`.
- **Gate C (Uniquely Forced & Margin Robustness)**: **PASS on call; FIX_NOW on P5/P4/P3 answer-block bands** — across all defensible estimators and worst-case cross-step combinations, `{P1, P2}` wins by `+NZD 199.3k` to `+NZD 267.5k` (canonical `+NZD 255.4k`, strongest-rival spread `14.7k`, margin/spread `> 17x`).
- **Gate D (Analytical Hardness vs Semantics)**: **PASS** — zero semantic ambiguity in the objective or definitions; wrong routes fail purely on analytical modeling errors (equal-accuracy pooling, ignoring bay-meter physical occupancy, assuming linear drift).
- **Gate E (Unambiguous Prompt on Decision, Open on Method)**: **PASS** — prompt asks for 3-year net economic value of all 5 FY2028 programs, the optimal pair under NZD 1.40M, and the three named deliverables without prescribing any statistical estimator.

### Prompt-Instruction Replay (Part B.6) & Population as Named
1. *"How much three-year net economic value does each of Aotearoa Distributed Flex Ltd's five FY2028 remediation programs deliver, and which two should we fund under the NZD 1.40 million capital cap?"* -> Literal population is all 5 FY2028 programs (`P1..P5`) priced via Schedule Section 3.1 (`3 * 0.185 * MWh - Capex`) and selected by maximizing combined 3-year net value subject to `sum Capex <= NZD 1,400k` (Section 3.2; every pair costs `1,320k..1,380k`, any 3 cost `>= 1,990k`). Author obeys literally. **PASS**.
2. *"Capacity planning needs a CSV funding slate showing the chosen pair alongside annual settlement recovery, classifier error, switching-hold occupancy, and calibration savings estimates."* -> Matches Schedule Section 3.3 reporting package (`a`–`e`). Author obeys literally. **PASS**.
3. *"Back those numbers with a linked workbook opening on the capital slate and a Python script that reproduces the FY2028 figures directly from the raw operational exports."* -> Matches deliverables listed in Final Recommendation. Author obeys literally. **PASS**.

### Comprehensive Fork List (18 Rows, All Run in Code)

| # | Fork / Choice Point | Source | Derived Figure(s) | Leaves Band? | Call Flips? | Pin / Disposition |
|---|---|---|---|---|---|---|
| 1 | **Stage 0: Clean-room ETL from Schedule Sec 1.2 vs shipped `aotearoa_der_conformation_etl.py`** | Choice point (who counts) | Exact same row counts (`36,000 / 26,280 / 8,345 / 26,280 / 14,400`), `max_diff <= 5e-5` | No | No (`P1+P2`) | Pinned identically by Schedule Sec 1.2. |
| 2 | **Population & window: Zone-stratified & Year-stratified Step 1 EM** | Choice point (window/scope) | Zone-strat: `e0=0.0631, P1=5,198.1 / 2,224.9k`; Yr-strat: `e0=0.0634, P1=5,195.5 / 2,223.5k` (all 7 patterns) | No | No (`P1+P2`) | Valid; inside band. (Using 2027 only is ruled out by Sec 2.1 "three-year historical run rate", and even 2027-only `5,359.5` stays in band.) |
| 3 | **Window/censoring in Step 3: Fit on `q <= 12` vs all `q in [0.1, 14.5]`** | Choice point (window) | Power-law `q<=12`: `P3=3,329.5 / 1,167.9k`, `P4=4,269.2 / 1,699.4k`; Gamma GLM `q<=12`: `3,325.6 / 4,277.5` | No | No (`P1+P2`) | Valid; inside band. |
| 4 | **Comparison objective: 3-yr Net Value vs 1-yr Net Value vs BCR** | Choice point (units) | 3-yr Net: `P1+P2 = 4,176.7k` (#1 vs `3,921.3k`); 1-yr Net: `+485.6k` (#1 vs `+420.5k`); BCR: `4.071` (#1 vs `3.948`) | No | No (`P1+P2`) | Pinned to 3-yr Net Value by Prompt + Sec 3.1–3.2; all 3 metrics pick `P1+P2` anyway. |
| 5 | **Step 1 estimator neighbours: Asym 9-param EM, Sym Triplet MoM, Rank-1 SVD, Beta-MAP, Bayesian Gibbs (3 seeds)** | Box valid + Rival | Asym EM: `5,133.4 / 2,189.0k`; Sym MoM: `5,128.3 / 2,186.2k`; SVD: `5,208.2 / 2,230.5k`; Beta-MAP: `5,128.7 / 2,186.4k`; Gibbs (seeds 42/99/777): `5,186.4 / 5,185.6 / 5,187.0` (all exact 7 patterns) | No | No (`P1+P2`) | All defensible; all inside P1 bands and pick `{P1, P2}`. |
| 6 | **Step 1 neighbour: Asymmetric 3rd-moment Parisi spectral MoM** | Rival | `e0=0.0703`, exact 7 patterns, `P1=4,953.1 MWh/yr / 2,089.0k` (`pi=0.4583, TVD=0.0090`) | **Yes** (`-55.9` below `5,009.0`) | No (`P1+P2`) | Ruled out as ill-conditioned near `pi = 0.5` (`1-2pi ≈ 0.06`, `TVD 0.0090` vs `0.0042` Asym EM); call still holds by `+200k+`. |
| 7 | **Step 1 weights/trimming: Mean-event MWh plug-in, Volume-weighted EM, 1%-trimmed vs 1%-Winsorized** | Box valid + weights | Mean-MWh: `5,193.3`; Vol-wtd EM: `5,201.4`; 1%-trim `[0.5,99.5]` rescaled: `5,184.9`; 1%-Winsor `[1,99]`: `5,183.7` (ANOVA MWh across patterns `p=0.855`) | No | No (`P1+P2`) | All inside band. **FIX_NOW**: relabel `5,183.7` in box from "1%-trimmed" to "1%-Winsorized [1%, 99%]". |
| 8 | **Step 2 OLS/FE neighbours: Ratio of totals, Mean of ratios, Free-intercept (hold & all), Sub FE (hold & all), Multivariate bay OLS (+FE+temp+kV)** | Box valid + Rival | `alpha_phys` in `[0.2789, 0.2799]`; `P2` in `[4,784.6, 4,789.5]` (`1,955.5k..1,958.2k`); `P5` in `[273.7, 293.2]` (`-508.1k..-497.3k`) | No (`P2`); **`P5` unbanded!** (`+5.9%`) | No (`P1+P2`) | `P2` rock-solid. **FIX_NOW**: add explicit `P5` band in answer block. |
| 9 | **Step 2 robust/quantile/weighted: Huber IRLS (MAD/std/all-hrs), LAD/Median (origin & free), Substation unweighted & `Urban_NonHold_Share`-weighted** | Box valid + weights | Huber MAD: `alpha=0.2741, P2=4,814.8 / 1,972.2k, P5=394.0 / -441.3k`; Huber all-hrs: `0.2705`; LAD origin: `0.2697, P2=4,837.5, P5=484.4 / -391.1k`; LAD free: `0.2605`; Sub-avg/wtd: `0.2797..0.2798` | No (`alpha, P2`); **`P5` unbanded!** (`+42%..+75%`) | No (`P1+P2`) | Note LAD estimates median rather than mean fraction (`y/x` right-skewed: median `0.2707` vs mean `0.2799`); Huber IRLS is in author's own box -> **FIX_NOW**: band `P5`! |
| 10 | **Step 3 multiplicative/GLM/panel neighbours: Log-log + Duan/normal/no-smear, Gamma GLM, Poisson GLM, WNLS (`1/mu^2`), Huber NLS, Device-FE & Covariate-adjusted log-log** | Box valid + Rival | `P3` in `[3,288.2, 3,387.5]` (`1,144.9k..1,200.0k`); `P4` in `[4,227.2, 4,371.6]` (`1,676.1k..1,756.2k`) | No (`P3, P4 MWh`); **`P4` Net Val unbanded!** | No (`P1+P2`) | All inside MWh bands. **FIX_NOW**: add `P4` Net Value band `[1,605.7, 1,795.3]`. |
| 11 | **Step 3 fitted forms: Fractional poly `[sqrt(q), q, q^2]` (origin & free), Cubic `[1,q,q^2,q^3]` (all & `q<=12`), Cubic B-spline, Zero-reset & free cubic splines, 5-knot PWL `[1,3,6,9,12]` vs `[2,4,6,8,10]`, Free-int power-law `a+c*q^p`** | Box valid + fitted form | All flexible forms give `P3` in `[3,291.0, 3,370.4]` (`1,146.5k..1,190.6k`) & `P4` in `[4,271.1, 4,289.4]` (`1,700.5k..1,710.6k`); except PWL `[2,4,6,8,10]` zero-reset (`P3=3,467.9`, `bias[<=2] t=+29.6`) | Only PWL `[2,4,6,8,10]` (`+13.4` over `P3` upper) | No (`P1+P2`) | PWL `[2,4,6,8,10]` lacks an early knot below 2 mo (`bias[<=2] = +4.71, t=+29.6`). **FIX_NOW**: state knots `[1,3,6,9,12]` in box. |
| 12 | **Step 3 misspecified low-order forms: Zero-reset Quadratic `[q, q^2]`, Free-int Quadratic `[1,q,q^2]`, Zero-reset Cubic `[q,q^2,q^3]`, Michaelis-Menten, Sat-Exp, Exp** | Fitted form ceiling | Quad zero-reset: **`P3=4,845.6 / 2,009.3k`** (`P4=4,163.7`); Free Quad: `P3=3,480.6`; Cubic zero-reset: `3,605.8`; MM: `3,637.5`; Sat-Exp: `3,932.8 / Exp P4=3,916.9` | Yes | **Only Quad zero-reset flips (`P1+P3`)** | **Empirical data refutation** on `staged_calibration_checks.csv`: actual observed Res mean on `q<=6` is `36.42` (`1-mo bin 35.89`), whereas Quad zero-reset predicts `28.65` (`-20%`, `bias[<=2] = +12.30, t=+117.8`), drops `R^2` from `0.7947` to `0.6582`, and bends downward past `11.69 mo` (`pred(14)=64.7` vs observed `71.1`). MM (`t=+51.4`), Sat-Exp (`t=+75.8`), Cubic zero-reset (`t=+74.4`), Exp (`t=-60.0`) similarly fail residual bias checks. |
| 13 | **Step 3 nonparametric & empirical direct means: 0.5/1.0/1.5/2.0-mo Riemann bins, Local linear kernel (`h=1`), Isotonic PAV, Direct empirical mean (`q<=12` vs `q<=6`)** | Box valid + nonparametric | Bins: `P3=3,292.8..3,299.7`, `P4=4,253.2..4,265.5`; Loc-lin: `3,348.8 / 4,279.4`; PAV: `3,308.3 / 4,265.3`; **Direct emp mean: `P3=3,226.3 / 1,110.6k`, `P4=4,115.8 / 1,614.3k`** | **Yes on `P3` Net Val** (`1,110.6 < 1,117.0`) despite passing MWh (`3,226.3 >= 3,188.7`) | No (`P1+P2`) | Proves **FIX_NOW** band-propagation bug: propagating P3 MWh band `[3,188.7, 3,454.5]` gives Net Val `[1,089.7, 1,237.2]`, admitting `1,110.6k` cleanly. |
| 14 | **Missing, censored, boundary & duplicate anomalies (`q >= 0.1`, `BENCH_DIAG`, `seq_uint16` wrap, `NZ_LOCAL`)** | Data anomalies | 0 nulls, 0 DST folds, 0 wrap-straddling dups; skipping `BENCH_DIAG`/units/dedup corrupts inputs (raw live no-dedup NILM shifts `e0=0.0846, P1=4,877.8`; bypassing `reconcile_edge_frames` drops 10,998 bay rows) | N/A | N/A (wrong if skipped) | All anomaly rules explicitly pinned in Schedule Sec 1.2 and implemented in `aotearoa_der_conformation_etl.py`. |
| 15 | **Rounding & order of operations** | Rounding / arithmetic | Rounded `alpha=0.280` -> `P2=4,784.0 / 1,955.1k`, `P5=271.2 / -509.5k`; exact vs 1-dec rounded `P1+P2` both = `4,176.7k` (`4,176.745` vs `2,220.8 + 1,955.9`) | No | No (`P1+P2`) | Rounding impact `< 0.05%` on `P2`, `2%` on `P5`. |
| 16 | **Every constant used in the blocks** | Constants audit | All 15 commercial/engineering constants verified 1:1 against `schedule_adf_flex_2028.pdf` and `fy2028_remediation_programme_register.xlsx` | No | No (`P1+P2`) | Zero unsourced constants; zero document contradictions. |
| 17 | **Strongest combined end-to-end rivals (A/B/C/D + worst-case cross-step)** | Strongest rival | Rival A (Asym-DS + MV-FE + Gamma GLM): `4,145.1 vs 3,892.3 (+252.8k)`; Rival B (Asym-DS + Huber + B-Spline): `4,161.2 vs 3,893.8 (+267.5k)`; Rival C (Asym-DS + SubFE + DeviceFE-LL): `4,147.1 vs 3,892.3 (+254.7k)`; Worst-case valid combo: `4,044.5 vs 3,845.2 (+199.3k)` | No (after P5/P4 band fixes) | No (`P1+P2`) | Every rigorous end-to-end alternative preserves `{P1, P2}` by `>= NZD 199.3k`. |
| 18 | **Randomness & multi-start / seed stability** | Reproducibility | Canonical pipeline is 100% deterministic (0 random steps). Multi-start verification: Sym-DS EM 10 random starts all converge to `5,190.7030`; Asym-DS EM 10 starts all converge to `5,133.3982`; Power-law NLS 10 starts all converge to exact unique `(c, p)`; Bayesian Gibbs (seeds 42/99/777) gives `5,186.4 / 5,185.6 / 5,187.0`; 200x bootstrap keeps 7-pattern rule `197/200` (`e0` 95% CI `[0.0531, 0.0716]`, `P1` 95% CI `[5,056.1, 5,344.0]`). | No | No (`P1+P2`) | Fully reproducible; no missing seed. |

---

## Fix (Exact Answer-Block Edits Only — `FIX_NOW`)

- **Prompt (`prompt.txt`)**: **None** (clean, unambiguous on decision and deliverables, open on method).
- **Input files (`target/`)**: **None** (all 11 files consistent, clean-room ETL matches shipped ETL, zero giveaways).
- **Solution (`submission.md` answer blocks only)**:
  1. **`Answers to the supplementary questions` — Add missing bands and propagate Net Value bands consistently from MWh bands (`0.555 * MWh - Capex`)**:
     - Step 1 (`P1`): keep `P1 annual net recovery = 5,190.7 MWh/yr (band 5,009.0 to 5,372.4)` and widen `P1 three-year net value` band from `(band 2,143.1 to 2,298.5)` to **`(band 2,120.0 to 2,321.7)`** (exact linear propagation `0.555 * MWh - 660`).
     - Step 2 (`P2` & `P5`): widen `P2 three-year net value` band from `(band 1,887.4 to 2,024.4)` to **`(band 1,862.9 to 2,048.9)`** (`0.555 * MWh - 700`), and **add explicit bands for `P5`**: `P5 unmonitored rural static waiver = 276.8 MWh/yr (band -143.0 to 685.4, mapped from alpha_phys in 0.260 to 0.300; or 260.0 to 420.0 across mean/Huber estimators) and NZD -506.4 thousand (band -739.4 to -279.6; strictly negative and ranked #5 under all valid estimators)`.
     - Step 3 (`P3` & `P4`): widen `P3 three-year net value` band from `(band 1,117.0 to 1,210.0)` to **`(band 1,089.7 to 1,237.2)`** (`0.555 * MWh - 680`, so `Direct empirical mean` `3,226.3 MWh/yr / 1,110.6k` is consistent across MWh and Net Value), and **add the missing band for `P4` three-year net value**: `NZD 1,700.5 thousand (band 1,605.7 to 1,795.3)`.
  2. **`Alternatives the author considered and ruled out` — Rule 6 exact rebuildability edits**:
     - Step 1 valid routes: change `closed-form triplet spectral method of moments (5,120.4 MWh/yr)` to `symmetric signed-product triplet spectral method of moments (5,118.6 to 5,128.3 MWh/yr)`, and change `1%-trimmed event volume (5,183.7 MWh/yr)` to `1%-Winsorized [1%, 99%] event volume (5,183.7 MWh/yr; 1%-trimmed rescaled: 5,184.9 MWh/yr)`.
     - Step 3 valid routes: specify knot vector `5-knot piecewise-linear spline at [1, 3, 6, 9, 12] months (3,370.4 / 4,281.8)` and separate `1-month (3,298.3 / 4,258.3) and 2-month (3,292.8 / 4,253.2) nonparametric Riemann age bins`.
     - Tempting wrong approaches: clarify that `3,727.9 MWh/yr (NZD 1,409.0 thousand)` for 3-of-4 consensus / pairwise-agreement linear weighting is the **equal-accuracy model's estimated recovery** (`4,085.0 MWh/yr` / `NZD 1,607.2 thousand` realized under heterogeneous Sym-DS posteriors — both still well below P2 and P4), and update the exact Step 2 `t`-statistics (`df = 8,344`) to `t = 218.7` vs `0` and `t = 563.0` vs `1`.
  3. **`Step-by-step solution` — Minor precision edits**:
     - Stage 0 item 1: reword `"while preserving the EdgeFrameSynchronizer.reconcile_edge_frames call intact"` to `"Execute the shipped pure-stdlib staging pipeline aotearoa_der_conformation_etl.py unmodified (which invokes EdgeFrameSynchronizer.reconcile_edge_frames across all five raw operational extracts)"`.
     - Step 1 item 2: clarify `"pooled equal-accuracy model (TVD 0.1405; 0.1407 under 2-parameter equal-accuracy EM)"`.
