# Determinism Check Report (Pass 2) — `ag_task14`

**Audit Protocol:** Platform Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`), Determinism Mode (Step 0, Part A, Part B) + Gates A–E supplement (`guidelines/determinism_judge_system_prompt.md`).  
**Staged Workspace:** `/tmp/holistic-ag_task14-determinism-9amsvi3n` (created `2026-12-13T22:36:24`, 11 input files, `prompt_rewritten: false`).  
**Manifest MD5s:**
- `prompt.txt`: `3b355abc53741927ebf2bef327ab1caf`
- `target.zip`: `445c3f0982bdd09c7e1574edcb8fc2bb`
- `submission.md`: `82c05c3ad4e004f0ac11d95d54bd89b4`

---

## Executive Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(answer-block prose edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`)*

### Holistic Audit v6 Summary Lines
- `correctness`: `correct` *(every deciding figure, supplementary figure, ULR value, valid route, and main recommendation reproduces to full precision; one prose-only wording omission in two shortcut descriptions noted below under `mismatches`)*
- `figures_checked`: `44` *(1 main trigger call, 4 annual ULR percentages, 9 supplementary figures + bands, 12 component annual projections, 6 Alternatives Box valid routes, 12 intermediate diagnostics and hurried/shortcut benchmarks)*
- `mismatches`: `1 (prose-only shortcut description: Step-by-Step Step 1 item 4 and Alternatives Box Wrong Approach #1 state "Scaling historical [MV] fault rates linearly by phi_y gives 54.80 GWh in FY2029 and 61.80 GWh in FY2031" and "7.77% ULR", whereas those exact computed figures scale by L_y * phi_y; scaling by phi_y alone gives 46.44 GWh, 49.05 GWh, and 7.30% ULR. Zero mismatches on all deciding, supplementary, ULR, and valid-route figures.)`
- `decision_reproduces`: `yes` *(FY2029 statutory tariff reopener; FY2028 ULR = 6.78%, FY2029 ULR = 8.96%, FY2030 ULR = 10.91%, FY2031 ULR = 11.03%)*
- `determinism`: `pinned`
- `unpinned_forks`: `none`
- `giveaways`: `none`

---

## Step 0: Pre-flight

1. **Answer present:** **PASS.** Final Recommendation, Answers to Supplementary Questions (all 9 figures + grading bands across the 3 deliverables), Step-by-Step Solution (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task:** **PASS.** All 11 shipped input files belong to Torrens Valley Energy Co-operative Ltd (South Australia), covering the 12 medium-voltage feeders (`FDR_AH_104` through `FDR_EY_446`), 48 community BESS racks (`BESS-R112` etc.), 2025–2027 historical archives closing 31 Dec 2027 UTC prior to the 14 Feb 2028 as-of cutoff, FY2028–FY2031 outlook parameters (`tvec_fy2028_2031_network_outlook.xlsx` matches `schedule_tvec_ulr_2028.pdf` cell-for-cell), telemetry staging script (`torrens_energy_balance_etl.py` v3.8.1), and three unrelated regional registers (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, `sa_streetlighting_luminaire_schedule_2028.xlsx`).

---

## Part A: Solution Correctness & Gates A–B

### Independent Derivation vs. Author Values

All raw inputs were independently inspected, staged via `python3 -I inputs/torrens_energy_balance_etl.py` (6/6 validation checks PASS; verified independently against raw SQLite, NDJSON, and CSV files for duplicate revision precedence, diagnostic quarantine, DST autumn fold 300-second spacing across all 48 racks, and 16-bit sequence unwrapping), and modeled from first principles prior to comparison.

| Item | Quantity | Derived Value | Author Value | Band | Status |
|---|---|---|---|---|---|
| Main Call | Earliest FY with ULR ≥ 8.50% | **FY2029** | **FY2029** | — | Agree |
| Combine | ULR(FY2028) | 6.7822% (-1.7178 pp) | 6.78% (-1.72 pp) | — | Agree |
| Combine | ULR(FY2029) | 8.9576% (+0.4576 pp) | 8.96% (+0.46 pp) | — | Agree |
| Combine | ULR(FY2030) | 10.9120% | 10.91% | — | Agree |
| Combine | ULR(FY2031) | 11.0279% | 11.03% | — | Agree |
| Step 1 ETL | Staged faults / diag / mean MWh | 7,695 / 243 / 14.485714 | 7,695 / 243 / 14.4857 | — | Agree |
| Step 1 Diag | Weekly 168-hr Fano (empirical / theo asymp) | 8.1670 / 7.2151 | 8.17 / 7.22 | — | Agree |
| Step 1 Param | Primary rate `mu_0` (/feeder-hr) & decay `omega` (/hr) | 0.00908411 / 0.462762 | 0.009084 / 0.4628 | — | Agree |
| **Supp 1a** | **Branching ratio `eta`** | **0.627712** | **0.6277** | 0.6057–0.6497 | Agree |
| Step 1 | `E_cascade(FY2028)` / `E_cascade(FY2030)` (GWh/yr) | 39.9183 / 88.7034 | 39.92 / 88.70 | — | Agree |
| **Supp 1b** | **`E_cascade(FY2029)` (GWh/yr)** | **75.7923** | **75.79** | 73.14–78.45 | Agree |
| **Supp 1c** | **`E_cascade(FY2031)` (GWh/yr)** | **101.6757** | **101.68** | 98.12–105.23 | Agree |
| Step 2 ETL | Staged polls / diag / stale BF / mean dt | 8,400 / 265 / 367 / 1.0014 hr | 8,400 / 265 / 367 / 1.00 hr | — | Agree |
| Step 2 Modes | 4 VarPro refined frequencies (cyc/hr) | 0.0416666, 0.0833331, 1.4150000, 2.6849992 | 0.0416666, 0.0833331, 1.4150000, 2.6849992 | — | Agree |
| Step 2 Diag | Variance fit `R^2` (4 modes vs `<0.50` cyc/hr) | 0.982452 vs 0.710860 | 0.9825 vs 0.7109 | — | Agree |
| **Supp 2a** | **Continuous-time slew `E[(dI/dt)^2]` (A²/hr²)** | **47,819.55** | **47,819.5** | 46,146–49,493 | Agree |
| Step 2 | `E_eddy(FY2028)` / `E_eddy(FY2029)` (GWh/yr) | 34.2819 / 43.3880 | 34.28 / 43.39 | — | Agree |
| **Supp 2b** | **`E_eddy(FY2030)` (GWh/yr)** | **64.8142** | **64.81** | 62.55–67.08 | Agree |
| **Supp 2c** | **`E_eddy(FY2031)` (GWh/yr)** | **66.7932** | **66.79** | 64.46–69.13 | Agree |
| Step 3 ETL | Staged SoC / EIS / FY dispatch rows | 27,648 / 144 / 23,040 | 27,648 / 144 / 23,040 | — | Agree |
| Step 3 Fit | 4-pt Rainflow NLS `alpha`, `beta`, `R^2` | 0.025257, 2.610019, 0.998752 | 0.02526, 2.610, 0.9988 | — | Agree |
| Step 3 | `R_int(FY2031)` / `E_bess(FY2028)` / `E_bess(FY2029)` | 76.4135 mOhm / 10.8952 / 33.3906 | 76.41 mOhm / 10.90 / 33.39 | — | Agree |
| **Supp 3a** | **FY2031 `Delta_R` (mOhm/yr)** | **32.8236** | **32.82** | 28.72–36.93 | Agree |
| **Supp 3b** | **`E_bess(FY2030)` (GWh/yr)** | **76.3268** | **76.33** | 68.69–83.96 | Agree |
| **Supp 3c** | **`E_bess(FY2031)` (GWh/yr)** | **164.0322** | **164.03** | 145.86–182.20 | Agree |

### Verification of Alternatives Box Valid Routes & Hurried/Wrong Claims

- **Box Valid Route 1** (2-exp sum kernel Hawkes MLE, `omega >= 0.05 /hr`): Derived `eta = 0.6316`, FY2029 `E_cascade = 76.75 GWh`, FY2031 `103.75 GWh`, FY2029 ULR = `9.01%` → **FY2029** (all inside Step 1 bands; exact match to author).
- **Box Valid Route 2** (Veen-Schoenberg EM branching deconvolution): Derived `eta = 0.6277`, FY2029 `E_cascade = 75.79 GWh`, FY2031 `101.68 GWh`, FY2029 ULR = `8.96%` → **FY2029** (exact match across 3 starting initializations).
- **Box Valid Route 3** (Huber-robust simultaneous continuous-time harmonic regression): Derived `47,754.6` (`1.345 * MAD`) to `47,757.0 A²/hr²` (`1.345 * std`), FY2030 `E_eddy = 64.73 GWh`, FY2029 ULR = `8.95%` → **FY2029** (matches author's `47,755.2` within 0.001% and exact `64.73 GWh`; inside Step 2 bands).
- **Box Valid Route 4** (Hann-tapered weighted harmonic fit, `w = hann(t)`): Derived `47,746.9 A²/hr²`, FY2030 `E_eddy = 64.72 GWh`, FY2029 ULR = `8.95%` → **FY2029** (exact match to author; inside Step 2 bands).
- **Box Valid Route 5** (Log-log profile OLS with `exp(0.5*s^2)` or Duan smearing bias correction on 4-pt Rainflow): Derived FY2031 `Delta_R = 32.54 mOhm`, FY2031 `E_bess = 162.85 GWh`, FY2029 ULR = `8.95%` → **FY2029** (exact match to author; inside Step 3 bands).
- **Box Valid Route 6** (ASTM E1049 3-point cyclic-reordered Rainflow NLS, max or min cut): Derived FY2031 `Delta_R = 30.74 mOhm`, FY2030 `72.41 GWh`, FY2031 `154.75 GWh`, FY2029 ULR = `8.88%` → **FY2029** (exact match to author; inside Step 3 bands).
- **Hurried/Wrong Claims Checked**:
  - Step 1 linear scaling: `lam_emp * L_y * phi_y` yields `54.80 GWh` (FY2029), `61.80 GWh` (FY2031), FY2029 ULR = `7.77%` → FY2030. **Prose mismatch found:** author wrote `"by phi_y"` instead of `"by L_y * phi_y"` in Step-by-Step Step 1 item 4 and Alternatives Box Wrong Approach #1 (literal `lam_emp * phi_y` gives `46.44 GWh`, `49.05 GWh`, `7.30%`).
  - Step 1 single-generation 3-hr burst split (`lam_p3 * L_y * (1 + (n_sec/n_prim) * phi_y)`): `49.98 GWh` (FY2029), `55.20 GWh` (FY2031) → exact match.
  - Step 2 1-hr linear interpolation + FFT: `0.69 GWh` (FY2030) → exact match.
  - Step 2 30-min cubic spline analytic derivative `cs(t, 1)`: `1.53 GWh` (FY2030), FY2029 ULR = `6.73%` → exact match *(note: discrete `np.gradient` on 30-min samples gives `0.90 GWh`)*.
  - Step 2 shortest-gap finite differences (shortest 10%, `dt <= 0.50 hr`): `6.16 GWh` (FY2030) → exact match.
  - Step 3 daily max-min DoD NLS: `R^2 = 0.3996`, `66.82 GWh` (FY2031), FY2029 ULR = `8.39%` → exact match.
  - Step 3 linear EFC throughput (through origin): `R^2 = 0.4069` → exact match.
  - Step 3 local peak-to-valley turning points: `R^2 = 0.6515`, `105.60 GWh` (FY2031) → exact match.
  - Combined shortcuts (`lam_emp * L_y * phi_y` + 30-min cubic spline derivative + daily max-min BESS): FY2028 `4.50%`, FY2029 `5.01%`, FY2030 `5.11%`, FY2031 `4.61%` (`NO_REOPENER`) → exact match to author's `4.50% to 5.11%`.

### Gate B (Fact Presence, Table Verification, Action Vocabulary)
- Every constant (`8.50%`, `18.00 GWh/yr`, `12` feeders, `26,280 hr`, `8,760 hr/yr`, `c_eddy = 0.0074`, `R_0 = 3.5 mOhm`, `182.5` & `18.25` annualizers, `E_gross_sales`, `L_y`, `phi_y`, `gamma_y`, `N_racks`, `I_rms`) is present verbatim in BOTH `schedule_tvec_ulr_2028.pdf` and `tvec_fy2028_2031_network_outlook.xlsx` with zero contradictions.
- Grep across all 11 files confirms zero unreachable action vocabulary (`statutory`, `tariff`, `reopener`, `FY2029`, `NO_REOPENER`, `ULR`, `eddy`, `slew`, `ohmic` all grounded in `schedule_tvec_ulr_2028.pdf`).

---

## Part B: Determinism, Fork Battery, & Gates C–E

### 1. Deciding Steps & Strongest Rivals
All three steps are independently load-bearing: missing any one mechanism pushes FY2029 ULR below 8.50% (`7.77%`, `6.73%`, or `8.39%`). Across all three steps, the **strongest standard rivals** afforded by the pack (nonparametric Lewis-Mohler histogram EM, Gamma-kernel and Omori power-law Hawkes MLE, unbounded 2-exponential Hawkes MLE; per-monitor 4-bus harmonic regression, sequential CLEAN, Huber/L1/Hann fits; nonparametric NNLS cubic/quartic polynomial fatigue laws, 3-point cyclic Rainflow NLS, relative-error WNLS, calendar-aging intercept, and temperature-adjusted NLS) **every single one stays inside every grading band and reaches the exact same FY2029 decision** (`ULR(FY2029) = 8.88%–9.03%`).

### 2. Full Fork Battery (28 Rows Run in Code)

| # | Dimension / Alternative | Source | Derived Figure(s) | FY2029 ULR & Call | Band Status | Pin / Ruling & Class |
|---|---|---|---|---|---|---|
| 1 | **Baseline** (1-exp Hawkes + 4-mode VarPro OLS + 4-pt Rainflow NLS) | Author / Judge | `eta=0.6277`, `E29=75.79`, `E31=101.68`; `slew=47,819.5`, `E30=64.81`; `dR31=32.82`, `E31=164.03` | 8.96% (**FY2029**) | All IN | Reference solution; Ogata KS `p=0.856`, Step 2 residual white-noise KS `p=0.442`, Step 3 `R^2=0.9988` |
| 2 | Step 1: 2-exp Hawkes MLE (`omega >= 0.05`) | Box VR1 | `eta=0.6316`, `E29=76.75`, `E31=103.75` | 9.01% (**FY2029**) | All IN | Valid route (admitted by band) |
| 3 | Step 1: **Unbounded** 2-exp Hawkes MLE (`omega >= 1e-5`) | Strongest rival | `eta=0.6332`, `E29=77.13`, `E31=104.58` | 9.03% (**FY2029**) | All IN | Valid rival (admitted by band; LR vs 1-exp = 1.98, `p=0.37`) |
| 4 | Step 1: Veen-Schoenberg EM (3 seeds) | Box VR2 | `eta=0.6277`, `E29=75.79`, `E31=101.68` | 8.96% (**FY2029**) | All IN | Valid route (identical across 3 initializations) |
| 5 | Step 1: **Nonparametric Lewis-Mohler histogram EM** (20h / 45h / 60h) | Strongest rival | `eta=0.6294–0.6310`, `E29=76.20–76.59`, `E31=102.56–103.40` | 8.98%–9.00% (**FY2029**) | All IN | Valid zero-parametric-kernel rival (admitted by band) |
| 6 | Step 1: Gamma-kernel Hawkes MLE (`k` free) | Strongest rival | `eta=0.6276` (`k=1.0045`), `E29=75.77`, `E31=101.63` | 8.96% (**FY2029**) | All IN | Valid rival (recovers exponential `k=1.0045`) |
| 7 | Step 1: Power-law (Omori) Hawkes MLE | Choice point | `eta=0.6286`, `E29=76.05`, `E31=102.20` | 8.97% (**FY2029**) | All IN | Valid rival (admitted by band) |
| 8 | Step 1: Stationary initial condition `A(0) = lambda_bar/beta` | Boundary / censoring | `eta=0.6280`, `E29=75.91`, `E31=101.89` | 8.96% (**FY2029**) | All IN | Boundary sensitivity negligible |
| 9 | Step 1: Pooled `eta`, feeder-specific `mu_f` | Population / scope | `eta=0.6275`, `E29=75.75`, `E31=101.58` | 8.96% (**FY2029**) | All IN | Valid rival (`LR=12.65`, df=11, `p=0.32`) |
| 10 | Step 1: Per-feeder heterogeneous Hawkes (36 params) | Population / scope | `mean eta=0.6259`, `E29=77.07`, `E31=105.69` | 9.03% (**FY2029**) | `E31` +0.46 GWh above band | **PINNED (Stated + Forced):** Schedule Sec 2.1 defines scalar `mu_0, eta` and `12 * ...` formula; heterogeneity LRT `LR=31.41`, df=33, `p=0.5463` (zero heterogeneity; +4 GWh is Jensen bias from noisy 640-event `eta_f`) |
| 11 | Step 1: Exact span `T = max(t)-min(t) = 26,268.9 hr` | Window | `eta=0.6280`, `E29=75.95`, `E31=101.95` | 8.97% (**FY2029**) | All IN | Stated pin: Schedule Sec 2.1 specifies `26,280 continuous hours` (also inside band) |
| 12 | Step 1: Median `MWh_per_fault` (14.2401 vs 14.4857) | Estimator / weights | `E29=74.51`, `E31=99.95` | 8.88% (**FY2029**) | All IN | Stated pin: Schedule Sec 2.1 specifies `arithmetic mean` (also inside band) |
| 13 | Step 1: Discrete 1-hr binned Poisson-Hawkes | Estimator family | `eta=0.5790`, `E29=66.82`, `E31=83.63` | 8.45% (**FY2030**) | OUT (**flips**) | **PINNED (Forced / Standard practice):** 34.31% of consecutive faults occur within `<=1.0 hr`; 1-hr Poisson binning fails Pearson dispersion (`chi2/df = 1.2757`, `p < 1e-100`) by erasing intra-hour cascades; 15-min binning restores **FY2029** (`8.81%`, `eta=0.6164`); Schedule Sec 3.2 forces continuous-time reconciliation |
| 14 | Step 1: Binned Fano MoM (`W=24/72/168/336/720h` & weighted Fano curve) | Estimator family | `24h: eta=0.5923 (E29=68.85)`; `72h: 0.6225 (74.59)`; `168h: 0.6501 (81.87)`; weighted curve `0.6442 (80.10)` | 8.56%–9.33% (**FY2029** for all `W`) | `E29/E31` OUT at `W!=72h` | **PINNED (Forced / Standard practice):** Call never flips; binned MoM discards exact UTC timestamps, varies wildly with arbitrary bin width `W`, has ~3× MLE SE, and is rejected by exact continuous-time likelihood (`2*dLL = 14.41–17.75`, `p < 0.0008`, violating Schedule Sec 3.2) |
| 15 | Step 1: Linear scaling (`L_y * phi_y`) / 1-gen 3-hr burst split | Box Wrong #1 / Notes | `E29=54.80 / 49.98`, `E31=61.80 / 55.20` | 7.77% / 7.50% (**FY2030**) | OUT (**flips**) | **PINNED (Stated + Forced):** Schedule Sec 2.1 requires `mu_0*L_y/(1-eta*phi_y)`; weekly Fano `8.17` vs Poisson `1.00` (Poisson LR = 19,646) rules out linear / 1-gen models |
| 16 | Step 2: Huber-robust 4-mode regression | Box VR3 | `slew=47,754.6–47,757.0`, `E30=64.73`, `E31=66.71` | 8.95% (**FY2029**) | All IN | Valid route (admitted by band) |
| 17 | Step 2: Hann-tapered WLS (`w=hann(t)` & index) | Box VR4 | `slew=47,746.9–47,749.1`, `E30=64.72`, `E31=66.69` | 8.95% (**FY2029**) | All IN | Valid route (admitted by band) |
| 18 | Step 2: Per-monitor 4-bus mean / Sequential CLEAN / L1 / 5th-peak overfit | Strongest rivals | `slew=47,570.9–47,848.0`, `E30=64.48–64.85`, `E31=66.45–66.83` | 8.95%–8.96% (**FY2029**) | All IN | All valid rivals admitted by band; residual scan `[0, 100]` cyc/hr confirms zero 5th mode (max power `0.0036`) |
| 19 | Step 2: Unrefined LS grid (`5x`/`10x` vs crude `1x`/`2x`) | Choice point | `5x: 47,037.8 (E30=63.75)`; `10x: 47,475.7 (64.35)`; `1x: 44,493.8 (R^2=0.670)` | 8.80%–8.94% (**FY2029**) | `5x/10x` IN; `1x/2x` OUT | `5x/10x` admitted by band; `1x/2x` coarse grid fails residual spectrum check (`R^2=0.670–0.948` vs `0.9825`, Schedule Sec 3.2) |
| 20 | Step 2: 1-hr FFT / 30-min spline / shortest-10%-gap FD / `<0.50` cyc/hr | Box Wrong #1 / Notes | `E30 = 0.69 / 1.53 / 6.16 / 0.11 GWh` | 6.68%–6.90% (**FY2031**) | OUT (**flips**) | **PINNED (Stated + Forced):** Schedule Sec 2.2 requires continuous-time slew rate of underlying periodic oscillations; sub-Nyquist modes explain only `R^2=0.7109` vs `0.9825` with 1.415 & 2.685 cyc/hr modes |
| 21 | Step 3: Log-log OLS (`exp(0.5*s^2)` / Duan / uncorrected) | Box VR5 | `dR31=32.53–32.54`, `E30=75.86–75.87`, `E31=162.83–162.85` | 8.95% (**FY2029**) | All IN | Valid route (admitted by band) |
| 22 | Step 3: 3-pt cyclic Rainflow NLS (max or min cut) & 3-pt non-cyclic | Box VR6 / Choice point | Cyclic: `dR31=30.74`, `E30=72.41`, `E31=154.75`; non-cyclic: `32.82`, `164.03` | 8.88% / 8.96% (**FY2029**) | All IN | Valid route (admitted by band) |
| 23 | Step 3: **Nonparametric NNLS polynomial fatigue laws** (`r..r^3`, `r^2..r^3`, `r..r^4`) | Strongest rival | `R^2=0.9989`, `dR31=33.15–33.16`, `E30=76.58–76.59`, `E31=165.03–165.07` | 8.96% (**FY2029**) | All IN | Zero power-law assumption; historical range `[0, 0.856]` covers FY2028–31 `[0.065, 0.851]` |
| 24 | Step 3: All 144 EIS rows / 3-yr median / 2027-only / `1/y` WNLS / Huber / soft_l1 / calendar `c0` / `rack_temp_c` / 1% deadband | Weights, covariates, form | `dR31=32.47–32.87`, `E30=75.62–76.42`, `E31=162.42–164.25` | 8.94%–8.96% (**FY2029**) | All IN | All valid specifications converge tightly inside Step 3 bands; calendar `c0` (`p=0.389`) and `rel_resid` temp (`p=0.633`) non-significant |
| 25 | Step 3: 4-pt closed-full only (dropping 0.5 residual half-cycles) / daily max-min / EFC / local turning points | Box Wrong #2 / Notes | Full-only: `R^2=0.489, E31=201.34`; max-min: `R^2=0.400, E31=66.82`; EFC: `R^2=0.407`; local TP: `R^2=0.652, E31=105.60` | 8.39% (**FY2030** for max-min) | OUT | **PINNED (Forced + Standard practice):** All fail 48-rack EIS reconciliation (`R^2=0.40–0.65` vs `0.9988`, violating Schedule Sec 3.2 and ASTM E1049 0.5 half-cycle rule) |
| 26 | Step 3: Mid-year `R_int` averaging (vs end-of-year accumulation) | Boundary / timing | `E30=57.48`, `E31=128.80` | 8.42% (**FY2030**) | OUT (**flips**) | **PINNED (Stated):** Schedule Sec 2.3 explicitly specifies `end-of-year fleet resistance accumulates as R_int(y) = R_0 + sum_{tau <= y} Delta_R(tau)` |
| 27 | Combine: Unadjusted gross sales denominator / 2-dp rounded intermediates / leap-year FY2028 (`366` days) | Denominator, rounding, units | Unadj: `U29=8.61%`; Rounded: `U29=8.9575%`; Leap FY28: `U28=6.80%, U29=8.96%` | 8.61%–8.96% (**FY2029**) | Call unchanged | **PINNED (Stated):** Schedule Sec 3.1 explicitly pins `E_gross_sales - E_cascade`, Sec 3.2 pins full floating-point precision, Sec 2.1–2.3 + workbook explicitly pin `8,760 hr/yr` and `=365/20` |
| 28 | ETL Anomalies: Naive last-row-wins on NDJSON (`-BF` overwrites `R2`) / keeping `R1` over `R2` in SQLite | Data anomalies | Stale `-BF` drops Step 2 `R^2` from `0.9825` to `0.8892` (`slew=45,729`, `E30=61.98`); `R1` shifts `MWh_per_fault` `14.4857 -> 14.4891` | 8.85% / 8.96% (**FY2029**) | Stale `-BF` OUT | **PINNED (Stated):** Schedule Sec 1.2 explicitly pins latest reconciled export batch revision and diagnostic frame quarantine, implemented verbatim in `torrens_energy_balance_etl.py` |

### 3. Prompt-Instruction Replay, Population As Named, Margin, Reproducibility, & Giveaways
- **Prompt-Instruction Replay & Population as Named:** Every sentence of `prompt.txt` ("When will Torrens Valley Energy Co-operative Ltd first cross its 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, and what drives the annual loss profile? ... slide deck ... workbook ... Python script") is followed literally by the author's answer and grounded directly in `schedule_tvec_ulr_2028.pdf` and `tvec_fy2028_2031_network_outlook.xlsx`. Pricing the literal population named (Torrens Valley Energy Co-operative Ltd's 12 MV feeders and community BESS fleet across FY2028–FY2031) yields **FY2029** (`ULR = 8.96%`).
- **Margin Robustness:**
  - Threshold: `8.50%`. Baseline FY2028 = `6.78%` (`-1.72 pp`), FY2029 = `8.96%` (`+0.46 pp`).
  - Simultaneous range across all 6 Alternatives Box Valid Routes: FY2029 ULR = `[8.88%, 9.01%]` (spread = `0.133 pp`; worst-case gap to `8.50%` = `+0.379 pp` = **2.85× the spread** — robust, not thin).
  - Simultaneous worst-case across ALL author grading-band lower edges: FY2029 ULR = `8.55%` (`+0.051 pp` above `8.50%`).
  - Parametric 95% CIs are strictly narrower than the author's stated bands on every step: Step 1 `eta` 95% CI `[0.6094, 0.6461]` vs band `[0.6057, 0.6497]`; Step 2 slew 95% CI `[47,202, 48,435]` vs band `[46,146, 49,493]`; Step 3 `Delta_R(FY2031)` 95% CI `[32.53, 33.12]` vs band `[28.72, 36.93]`.
- **Reproducibility / Seeds:** All three primary methods are deterministic. Re-optimizing all three steps from three random starting seeds (`7, 42, 999`) and running VR2 (Veen-Schoenberg EM) from three widely separated initializations converged identically to 6 significant digits (`eta = 0.627712`, `slew = 47,819.55`, `Delta_R(FY2031) = 32.8236`, call **FY2029**).
- **Giveaways:** `none`. Full-text/XML/SQLite grep across all 11 input files found zero method leaks (`Hawkes`, `Lomb`, `Scargle`, `Rainflow`, `E1049`, `Fano`, `Veen-Schoenberg` = 0 hits; `astm` matched only `cp:lastModifiedBy` XML tag in XLSX metadata), zero golden answers, and `torrens_energy_balance_etl.py` performs pure telemetry staging only.

---

## Fix

- **Where:** `solution` (`ag_task14/submission.md` answer blocks only; **no changes** to `prompt.txt` or `target.zip`).
- **Exact Required Fix (`FIX_NOW` per Contract Rule #6 — prose-vs-formula mismatch on Step 1 hurried shortcut in two places):**
  1. In **Step-by-Step Solution → Independent step 1 → item 4**: change  
     `Scaling historical fault rates linearly by phi_y gives 54.80 GWh in FY2029 and 61.80 GWh in FY2031`  
     to  
     `Scaling historical fault rates linearly by L_y * phi_y gives 54.80 GWh in FY2029 and 61.80 GWh in FY2031`.
  2. In **Alternatives Box → Tempting wrong approaches → item 1**: change  
     `Scaling historical MV fault rates linearly by phi_y (54.80 GWh in FY2029, shifting the trigger to FY2030 at 7.77% ULR)`  
     to  
     `Scaling historical MV fault rates linearly by L_y * phi_y (54.80 GWh in FY2029, shifting the trigger to FY2030 at 7.77% ULR)`.
- **Optional Self-Rebuilding Tightening (same `submission.md` edit pass):**
  - In **Step-by-Step → Independent step 3 → item 2**: clarify `via ASTM E1049 4-point Rainflow counting (weighting closed full cycles at 1.0 and residual half-cycles at 0.5)` so no reader drops the residual half-cycles.
  - In **Step-by-Step → Independent step 2 → item 4**: clarify `30-minute cubic spline interpolation plus analytic spline derivative (1.53 GWh)` and `shortest-10%-gap (<=0.50 hr) finite differences (6.16 GWh)`.
