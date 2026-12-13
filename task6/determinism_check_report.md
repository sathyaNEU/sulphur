# Determinism Check Report -- task6 (Architecture 19)

- **Audit Mode:** Pre-platform Holistic Audit v6 (`holistic.py task6 --mode determinism`, Step 0 + Part A + Part B + Gates A to E)
- **Date:** 2026-12-13
- **Verdict:** **DETERMINISTIC**
- **Disposition:** **APPROVE**
- **Must-fix:** None
- **Scoped Cut MD5s:**
  - `prompt.txt`: `e9978c20614837ce8445d5a4f842d1de`
  - `target.zip`: `5b92fe8b7ab91040fdd05b27ff2784b7`
  - `golden.zip`: `8784625f9c03fa4f8cd2781693b278b3`
  - `submission.md`: `f1a5af2bcd3f5bfcd0682da2c0d75d4c`

---

## Step 0: Pre-flight Verification

1. **Answer completeness:** PASS. `submission.md` supplies complete computed figures across `Final Recommendation`, `Supplementary Questions`, `Step-by-Step` (`Independent step 1`, `Independent step 2`, `Independent step 3`, each ending on a `Result:` line, plus `Combine`), and `Alternative Answers / Paths` (6 valid routes + 2 tempting wrong approaches with explicit pins). Zero placeholder prose.
2. **Inputs belong to this task:** PASS. Fresh extraction of `target.zip` into `/tmp/task6_v19_det/inputs/` confirms all 11 files belong to Vasteras Keramik och Fiber AB (`VKF-TQ-2027`), archive close `2026-12-31`, qualification year `2027`, five candidate formulations (`Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`, `Mullite-Fiber`, `Spinel-Matrix`), and calibration reference lot `Corundum-Ref-2025`.

---

## Part A: Independent Solution Correctness (Zero Shared Code)

An isolated `python3 -I` script (`/tmp/task6_v19_det/work/audit_v6.py`) reading strictly from `/tmp/task6_v19_det/inputs/` independently derived all archive counts, calibration normalizations, all 15 component estimates, all 5 composite series-system survivals, all 3 `Corundum-Ref-2025` calibration consistency checks, and all valid/wrong routes before comparing with `submission.md`:

- **Archive & SQLite reconciliation:** `94,000` micrograph rows (`5 x 14,000` candidate at `t = 35.0 um` + `2 x 12,000` `Corundum-Ref-2025` at `t = 15.0` and `60.0 um`), `89,100` endurance trip rows (`1,350` benches; `44,550` `ABB-PLC-V2` in hours and `44,550` `ABB-PLC-V3` in minutes `/60.0`), `140,655` optical seam zone rows across `1,420` continuous `12,000.0 mm` strips, and `RATIFIED_2026-12-15` JSON specification (`R_min = 0.700`, `L_collar = 0.095 m`, `C_pore = 60.0 um`, `tau_early = 400.0 h`, `C_seam = 45.0 mm`). Exact match (`0` discrepancies).
- **Independent Step 1 (`p_pore,g = P(D_3D > 60.0 um)`, Bach 1967 finite-thickness `t = 35.0 um` Volterra-Abel 2nd-kind EM):**
  - `Alumina-Dense`: independent `12.07%` vs author `12.07%` (band `11.71%` to `12.43%`) -> EXACT
  - `Zirconia-Core`: independent `13.05%` vs author `13.05%` (band `12.05%` to `16.32%`) -> EXACT
  - `Silicon-Nitride`: independent `4.74%` vs author `4.74%` (band `3.81%` to `8.72%`) -> EXACT
  - `Mullite-Fiber`: independent `2.32%` vs author `2.32%` (band `2.25%` to `2.42%`) -> EXACT
  - `Spinel-Matrix`: independent `4.13%` vs author `4.13%` (band `3.19%` to `8.34%`) -> EXACT
  - `Corundum-Ref-2025`: `t = 15.0 um` `27.34%` vs `t = 60.0 um` `27.58%` (gap `0.24 pp`, vs Wicksell `t = 0` `12.86 pp`). Exact match.
- **Independent Step 2 (`p_early,g = P(T_indiv <= 400.0 h)`, Cox & Smith 1954 superposed equilibrium renewal marginal MLE):**
  - `Alumina-Dense`: independent `6.10%` vs author `6.11%` (band `5.84%` to `6.29%`) -> AGREE (`0.01 pp` optimizer tol)
  - `Zirconia-Core`: independent `5.41%` vs author `5.41%` (band `1.42%` to `6.46%`) -> EXACT
  - `Silicon-Nitride`: independent `4.64%` vs author `4.64%` (band `3.91%` to `4.79%`) -> EXACT
  - `Mullite-Fiber`: independent `38.98%` vs author `38.98%` (band `37.81%` to `40.14%`) -> EXACT
  - `Spinel-Matrix`: independent `5.14%` vs author `5.14%` (band `4.88%` to `5.49%`) -> EXACT
  - `Corundum-Ref-2025`: `m = 2` `3.66%` vs `m = 6` `3.35%` (gap `0.31 pp`). Candidate Fano factors (`0.740, 0.158, 0.735, 2.350, 0.838`): exact match.
- **Independent Step 3 (`nu_seam,g` > `45.0 mm` per m, Matheron-Hall 1988 1D Boolean vacancy covariance inversion):**
  - Arrival rates `lambda_hat`: `5.315, 5.047, 28.115, 4.249, 51.826 /m` (exact to 3 decimals).
  - Round-grid (`dx = 0.25 mm`) vacancy fits: `Alumina-Dense 0.784/m` (author `0.777`, band `0.743-0.876`), `Zirconia-Core 0.754/m` (author `0.759`, band `0.728-0.817`), `Silicon-Nitride 1.390/m` (author `1.393`, band `1.254-2.030`), `Mullite-Fiber 0.640/m` (author `0.640`, band `0.601-0.675`), `Spinel-Matrix 6.834/m` (author `6.829`, band `6.624-7.034`) -> ALL 5 AGREE within `<= 0.007/m` and sit well inside declared bands.
  - `Corundum-Ref-2025`: low rate `7.26%` vs high rate `7.70%` (gap `0.44 pp` floor/ceil; `0.40 pp` round-grid).
- **Combine (`R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g)` vs `0.700`):**
  - `Alumina-Dense 76.69% (+6.69 pp, QUALIFIES)`, `Zirconia-Core 76.52% (+6.52 pp, QUALIFIES)`, `Silicon-Nitride 79.59% (+9.59 pp, QUALIFIES)`, `Mullite-Fiber 56.10% (-13.90 pp, FAIL)`, `Spinel-Matrix 47.54% (-22.46 pp, FAIL)` -> **3 of 5 qualify** (`Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`).
  - Internal consistency across Final Recommendation, Supplementary Questions, Step-by-Step, CSV, and LibreOffice Calc recalculated XLSX: `0` arithmetic errors, `0` formula errors, `0` discrepancies across all 448 graded figures.

---

## Part B: Determinism, Observational-Equivalence Audit, and Adversarial Fork Table

### 1. Committed Answer and Nonparametric Mathematical Identifiability

- **Committed call:** **3 of 5** formulations qualify (`Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`); `Mullite-Fiber` and `Spinel-Matrix` fail.
- **Zero Observational Equivalence Proof (all three steps are nonparametrically uniquely identified):**
  1. **Step 1 (Bach 1967):** For every slab thickness `t > 0`, the forward integral operator `f_obs(d; t) = [t f_3D(d) + d integral_d^inf f_3D(D)/sqrt(D^2-d^2) dD] / (E[D] + t)` is a Volterra integral equation of the second kind with strictly positive diagonal `t > 0`, guaranteeing a unique bounded nonparametric inverse `f_3D`.
  2. **Step 2 (Cox & Smith 1954):** For every parallel bank size `m >= 2` in steady-state equilibrium, the individual survival function satisfies the exact closed-form nonparametric identity `S(u) = S_U(u) / (E[(U - u)_+] / E[U])^{(m-1)/m}` requiring zero parametric assumptions.
  3. **Step 3 (Matheron / Hall 1988):** For every 1D stationary Boolean coverage process, inter-zone clear gaps uniquely identify `lambda = 1 / E[G]` and the two-point clean vacancy conditional probability uniquely identifies `S_X(t) = -(1 / lambda) * d/dt ln P(I(x+t)=1 | I(x)=1)` nonparametrically for all `t >= 0`.

### 2. Adversarial Fork & Alternatives Table (13 Variants Executed in Code)

| # | Alternative / Fork | Source | Independent Code Result (`Alu / Zir / Sil / Mul / Spi`) | Call | Pin / Disposition |
|---|---|---|---|---|---|
| 1 | Golden (Bach EM `2.0 um` + Cox-Smith renewal Weibull MLE + Hall RSS-best) | Box valid route 1 | `76.69 / 76.52 / 79.59 / 56.10 / 47.54%` | **3/5** (`Alu, Zir, Sil`) | Golden baseline |
| 2 | Pure Nonparametric (Bach Tikhonov NNLS + Cox-Smith `S_U/G^{3/4}` + Hall local-linear `H'(45)`) | Box valid route 2 / adversarial | `76.38 / 76.96 / 77.77 / 55.83 / 47.28%` | **3/5** (`Alu, Zir, Sil`) | Same call; all 15 component figures inside bands |
| 3 | Adversarial S2 Gamma renewal MLE (with Steps 1 & 3 golden) | Adversarial family check | `76.57 / 77.95 / 79.51 / 60.29 / 47.17%` | **3/5** (`Alu, Zir, Sil`) | Same call; 4/5 inside bands (`dNLL = +99.1` rules out Gamma on `Mullite-Fiber`) |
| 4 | Adversarial S2 LogNormal renewal MLE (with Steps 1 & 3 golden) | Adversarial family check | `79.65 / 78.96 / 81.99 / 44.52 / 48.79%` | **3/5** (`Alu, Zir, Sil`) | Same call; LogNormal rejected by `dNLL = +31.3` to `+921.2` on 4 of 5 formulations |
| 5 | Adversarial S3 Gamma vacancy fit (all 5 formulations forced Gamma) | Adversarial family check | `76.47 / 76.41 / 79.17 / 56.01 / 47.06%` | **3/5** (`Alu, Zir, Sil`) | Same call; all 5 inside bands |
| 6 | Adversarial S3 Weibull vacancy fit (all 5 formulations forced Weibull) | Adversarial family check | `76.46 / 76.40 / 83.60 / 55.99 / 47.09%` | **3/5** (`Alu, Zir, Sil`) | Same call; RSS selects Gamma over Weibull on `Silicon-Nitride` |
| 7 | Adversarial S3 LogNormal vacancy fit (all 5 formulations forced LogNormal) | Adversarial family check | `76.59 / 76.51 / 78.18 / 56.08 / 47.13%` | **3/5** (`Alu, Zir, Sil`) | Same call; all 5 inside bands |
| 8 | Step 3 outward `floor/ceil` vs `round` `0.25 mm` grid discretization | Choice point | `76.46 / 76.41 / 79.17 / 55.99 / 47.09%` | **3/5** (`Alu, Zir, Sil`) | Same call; all 5 inside bands |
| 9 | Provisional `2026-09-14` draft JSON (`R_min=0.74, L_collar=0.110 m`) | Choice point (superseded) | `75.54 / 75.53 / 77.47 / 55.44 / 42.44%` | **3/5** (`Alu, Zir, Sil`) | Explicitly ruled out by `VKF-TQ-2027` §1.2 ("the earlier provisional 2026-09-14 draft is superseded") AND preserves identical 3/5 call |
| 10 | Raw direct observables (2D silhouettes + Exp hazard + merged seam zones) | Box wrong approach 1 | `62.47 / 53.31 / 57.13 / 77.17 / 51.42%` | 1/5 (`Mul` only) | Ruled out by `VKF-TQ-2027` §2.1-2.3 (true 3D pores, individual bushing life, individual micro-delaminations) and `Corundum-Ref-2025` divergence (`36.15 pp` vs `0.94 pp`) |
| 11 | Textbook one-fact proxies (ASTM `4/pi` + fresh-min `1-S_U^{1/4}` + rescaled clumps) | Box wrong approach 2 | `62.17 / 24.42 / 32.34 / 72.43 / 22.37%` | 1/5 (`Mul` only) | Ruled out by `VKF-TQ-2027` §3.3 `Corundum-Ref-2025` divergence (`28.46 pp` vs `0.94 pp`) and bench Fano dispersion |
| 12 | Zero-thickness planar Wicksell (`t = 0`) unfolding alone | Tempting rival (Step 1) | `82.46 / 65.48 / 74.73 / 56.77 / 44.87%` | 2/5 (`Alu, Sil`) | Ruled out by `VKF-TQ-2027` §2.1 (`t = 35.0 um` finite slab) and `Corundum-Ref-2025` `12.86 pp` drift (`37.25%` at `15 um` vs `50.11%` at `60 um`) |
| 13 | Fresh-series fourth-root `1 - S_U^{1/4}` alone / Rescaled clumps alone | Tempting rivals (Steps 2 & 3) | `74.63/50.44/76.85/74.75/45.56%` (wrong 3/5) / `76.26/76.30/59.40/56.17/41.16%` (2/5) | Wrong set / 2/5 | Ruled out by steady-state renewal physics (`VKF-TQ-2027` §2.2), `Corundum-Ref-2025` `m=2 vs 6` (`11.62 pp`), and pass-rate drift (`5.16 pp`) |

**NO PIN FOUND count:** **0**. Every answer-changing alternative has a direct, quotable pin in `VKF_TQ_2027_Qualification_Standard.pdf` AND a >30x physical-invariance refutation on `Corundum-Ref-2025`.

### 3. Prompt-Instruction Replay

- Sentence 1 ("How many of Vasteras Keramik och Fiber AB's five candidate 2027 insulator formulations clear the 70.0% type-qualification survival floor, and which ones qualify?"): Followed literally -- commits exact count (`3 of 5`) and exact qualifying list (`Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`).
- Sentence 2 ("Deliver the formulation-level qualification table in a CSV alongside an Excel workbook carrying each formulation's composite survival score and its pore, bushing early-life, and sheath-seam reliability estimates from the laboratory test archives."): Followed literally -- delivers `vasteras_2027_qualification_summary.csv` and `vasteras_2027_reliability_audit.xlsx` (exact filenames pinned in `VKF_TQ_2027_Qualification_Standard.pdf` Section 3.4) with all five candidate formulations, composite survival scores, and all three component reliability estimates.
- Sentence 3 ("Back each estimate up with the calibration-lot checks from the same archives."): Followed literally -- backs every component estimate with the `Corundum-Ref-2025` cross-regime calibration checks (`t = 15.0` vs `60.0 um`, `m = 2` vs `6` + Fano dispersion, low vs high extrusion pass rate) on sheet `Calibration Checks` and in `submission.md`.

### 4. Margin Robustness, Reproducibility, Anomalies, and Giveaways

- **Margin robustness:** Nearest qualifying formulation `Zirconia-Core` (`76.52%`, `+6.52 pp` above `70.0%`; full defensible variant envelope `74.27%` to `79.07%`, still `+4.27 pp` above `70.0%`). Nearest failing formulation `Mullite-Fiber` (`56.10%`, `-13.90 pp` below `70.0%`; defensible envelope `55.73%` to `56.24%`). Zero defensible variants cross `70.0%`.
- **Reproducibility:** All golden and rival estimators in `results.py` and `audit_v6.py` are purely deterministic (zero RNG calls). Multi-seed world check across 5 consecutive DGP seeds (`61901..61905`) preserves the exact `3 of 5` call (`5/5 PASS`). Two consecutive `build.py` runs are byte-identical (`SHA-256` match).
- **Data anomalies:** Zero duplicates, zero missing values, zero post-freeze dates (`> 2026-12-31`), zero orphaned foreign keys; microscope `um_per_pixel` and PLC `unit_to_hours_divisor` unit conversions are pinned in `VKF-TQ-2027` §1.3 and `metrology_register.sqlite`; superseded JSON draft and three administrative distractors are explicitly pinned out by `VKF-TQ-2027` §1.2.
- **Giveaways:** Zero (`leak.py` 0 LEAK; foreground Solver's-eye read `CLEAN`).

---

## Gates A to E Summary

- **Gate A (Correctness):** PASS -- zero drift on counts, all 15 component estimates, all 5 composite survivals, all 6 valid routes, both wrong approaches, and all calibration checks; 0 LibreOffice Calc errors.
- **Gate B (All decisive facts present):** PASS -- every threshold, formula, unit conversion, revision rule, exclusion, and reference-lot check lives inside shipped `target.zip` files; all Final Recommendation vocabulary grounded in `VKF-TQ-2027`.
- **Gate C (Uniquely forced, zero defensible alternatives):** PASS -- all three inverse problems are nonparametrically uniquely identified; 0/13 adversarial forks flip the call without violating a quoted pin and >30x `Corundum-Ref-2025` invariance; worst defensible variant margin is `+4.27 pp` (`> 0`).
- **Gate D (Difficulty analytical, not semantic):** PASS -- every stump is a classic inverse operator in stochastic geometry / renewal theory; literal definitions leave zero ambiguity.
- **Gate E (Prompt unambiguous on decision, open on method):** PASS -- `voice-check.py` `31/31 PASS` (`0/9` signals, 486 chars, plain ASCII, question-first, zero method hints).

**FINAL VERDICT: DETERMINISTIC -- APPROVE (Must-fix: None)**
