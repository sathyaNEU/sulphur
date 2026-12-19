# Holistic Audit v6 — Determinism Mode (Pass 2) — `dr_task3`

In-house pre-platform replay of Holistic Audit v6 (`determinism` mode, Step 0, Part A, Part B, Gates A–E, and House Rules 1–10), 2026-12-19.
Workspace: `/tmp/holistic-dr_task3-determinism-seov0gjw` (13 input files; all computations executed via `python3 -I` inside `work/`).
Manifest MD5s:
- `prompt.txt`: `f835272a80a3f48cf2233708552d39a0`
- `target.zip`: `1bb7cd2388d1557d68cb301a18037963`
- `submission.md`: `011d3250c1ac785a05a2b474d9dda09c`

---

## Summary Verdict & Audit Lines

- **Verdict**: `NOT_DETERMINISTIC`
- **Disposition**: `SEND_BACK`
- **correctness**: `correct` (all primary Step 1, Step 2, Step 3, and Combine figures and all wrong-approach/shortcut claims reproduce exactly; two minor non-decisive notes on Alternatives Box #4 Gamma EM upper bound and 0.05 rounding order in Combine `1,122.55` vs `1,122.5`)
- **figures_checked**: `58` (primary deciding figures, Combine trajectory, all 6 Alternatives Box valid route families, both Tempting Wrong Approaches, all Step-by-Step hurried figures, and all twin-chamber 40-hour survival validation checks)
- **mismatches**: `2 minor (non-decisive)` — (1) Alternatives Box #4 reports `751.0 to 764.3` (2028-H2) and `809.2 to 823.5` (2029-H1) for two-component Log-Normal or Gamma mixture EM on `k=1`: exact Log-Normal MLE reproduces the lower end (`751.02` / `809.25`, reserve `1,124.8`), whereas exact 2-component Gamma MLE also yields `751.02` / `809.29` (`1,125.0`, and Gamma MoM per cluster yields `749.34` / `807.54`), not `764.3` / `823.5` (which sits near 2-component Weibull MLE `767.81` / `827.79`); (2) Unrounded Combine arithmetic yields `2028-H2` ending reserve `1,122.5507` (`1,122.6`, headroom `-67.4`) while adding the 1-dp rounded components (`1,581.5 + 507.9 + 533.6 - 748.0 - 752.5`) yields `1,122.5` (`-67.5`).
- **decision_reproduces**: `yes` (under the author's primary `k=1` empirical method and every pure non-hybrid pooled `k=1+k=2` estimator; **flips to `2029-H1`** under three defensible hybrid observed-`k=2` + joint `k=1+k=2` 2-component parametric mixture MLEs)
- **determinism**: `not_pinned`
- **unpinned_forks**:
  1. **Hybrid observed-`k=2` + Joint `k=1+k=2` 2-Component Log-Normal Mixture MLE (`k=3,4`)**: `2028-H1 = 717.34`, `2028-H2 = 714.82` (below `715.0` band floor), `2029-H1 = 771.97` (below `772.0` band floor), `2028-H2 Ending Reserve = 1,190.87 > 1,190.0` (or `1,191.41` with valid largest-remainder integer clearing `1,582.0`) -> **call flips to `2029-H1`** (`NO PIN FOUND`; passes the `S_2(40)` check at `0.4640` vs `0.4706` observed, error `0.0066`, 3.4x closer than the author's `0.4483`).
  2. **Hybrid observed-`k=2` + Joint `k=1+k=2` 2-Component Inverse-Gaussian Mixture MLE (`k=3,4`)**: `2028-H1 = 717.34`, `2028-H2 = 714.87` (below `715.0`), `2029-H1 = 772.03`, `2028-H2 Ending Reserve = 1,190.82 > 1,190.0` -> **call flips to `2029-H1`** (`NO PIN FOUND`).
  3. **Hybrid observed-`k=2` + Joint `k=1+k=2` 2-Component Log-Logistic Mixture MLE (`k=3,4`)**: `2028-H1 = 716.45`, `2028-H2 = 713.82` (below `715.0`), `2029-H1 = 770.72` (below `772.0`), `2028-H2 Ending Reserve = 1,192.77 > 1,190.0` -> **call flips to `2029-H1`** (`NO PIN FOUND`).
  4. **Gate C Margin / Boundary Fragility across the entire pooled `k=1+k=2` cluster**: Even on the author's own Box #5 valid route (`Hybrid obs-k=2 + KM NPMLE`), `R_H2 = 1,187.99` sits only `2.01` crucibles (`0.17%`) below `1,190.0`; `Hybrid obs-k=2 + Pooled Nelson-Aalen` sits `0.74` crucibles below (`1,189.26`, shrinking to `0.20` crucibles at `1,189.80` when combined with Box #1 valid largest-remainder clearing `1,582.0`); pure `Joint 2-Comp Log-Logistic MLE` sits `1.83` below (`1,188.17`), pure `Joint 2-Comp Log-Normal MLE` sits `4.17` below (`1,185.83`), and pure `Pooled KM NPMLE` sits `6.90` below (`1,183.10`) — against a `98.7`-crucible valid-estimator spread (`1,094.1` to `1,192.8`) and a `58.7`-crucible pooled bootstrap SE (`P(R_H2 > 1,190) = 42.8%`).
- **giveaways**: `none`

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation commits to `2028-H2` with concrete values; Supplementary Answers report every requested figure and band; Step-by-Step labels `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine` with concrete derivations; Alternatives Box provides 6 valid route groups and 2 tempting wrong approaches.
2. **Inputs belong to this task**: PASS. All 13 files belong to Hanbit Quartz and Silicon-Carbide Materials Corp. (HQSM), South Korean depots (`D1_Hwaseong`–`D5_Gumi`), 17 crystal-puller lines (`L01`–`L17`), 4 finish tiers (`300mm-EUV`, `300mm-NAND`, `300mm-Logic`, `300mm-Power`), 4 melters (`M0_Yeosu`–`M3_Ulsan`), 7 pool members (`HQSM`, `W1`–`W6`), 2022–2027 historical data, and 2028-H1–2029-H2 planning windows with the `1,190.0`-crucible continuity floor.

---

## Part A: Solution Correctness

### Independent Derivation vs. Author Figures

All quantities were independently derived from the raw files (including XML table extraction of `hqsm_depot_operations_spec.docx`, exact `Fraction` Eisenberg-Noe active-set clearing, nonparametric and BFGS/Simpson MLE survival estimators, and dual-verified pure-Python Simplex LP / Branch-and-Bound MILP solvers) before comparing to `submission.md`.

| Component / Figure | Independent Derivation | Author Value | Author Band | Status |
|---|---:|---:|---|---|
| **Step 1**: Ledger rows / unique serials | `23,217` / `3,811` | `23,217` / — | exact | Agree |
| **Step 1**: Opening + receipts - issues (`1014 + 2797 - 2715`) | `1,096` (307/-307 shuttles, 0-delta scans) | `1,096` | exact | Agree |
| **Step 1**: Customer bailment exclusion (D1 54, D2 37, D3 26) | `117` | `117` | exact | Agree |
| **Step 1**: HQSM-owned physical floor (vs ERP `2,108`) | `979` (`2,108` ERP) | `979` (`2,108.0`) | exact | Agree |
| **Step 1**: Exact Eisenberg-Noe realized pool inflow | `773.468107` (`W1 75.01%`, `W5 77.61%`) | `773.5` (`75.0%`, `77.6%`) | `750.2–796.7` | Agree |
| **Step 1**: HQSM outbound obligation / Unencumbered opening reserve | `171.0` / `1,581.468107` | `171.0` / `1,581.5` | `1,534.0–1,629.0` | Agree |
| **Step 2**: Historical runs / crucibles / hours | `1,746` / `2,715` / `193,626.68` | `1,746` / `2,715` / `193,626.7` | exact | Agree |
| **Step 2**: Empirical $S_1(t)^k$ (`k=1` only) — `2028-H1` | `747.99` | `748.0` | — | Agree |
| **Step 2**: Empirical $S_1(t)^k$ (`k=1` only) — `2028-H2` | `752.49` | `752.5` | `715.0–775.1` | Agree |
| **Step 2**: Empirical $S_1(t)^k$ (`k=1` only) — `2029-H1` | `810.93` | `810.9` | `772.0–835.3` | Agree |
| **Step 2**: Empirical $S_1(t)^k$ (`k=1` only) — `2029-H2` | `583.37` | `583.4` | — | Agree |
| **Step 2**: Twin-chamber `S_2(40)` observed vs empirical $S_1^2$ | `0.470588` vs `0.448288` (err `0.022301`) | `0.4706` vs `0.4483` (`0.0223`) | — | Agree |
| **Step 3**: Contracted allocations (`28H1`–`29H2`) | `708, 738, 766, 794` | `708.0, 738.0, 766.0, 794.0` | exact | Agree |
| **Step 3**: Shared etch-bay slot budgets (`28H1`–`29H2`) | `800, 846, 890, 936` | `800.0, 846.0, 890.0, 936.0` | exact | Agree |
| **Step 3**: Joint LP deliverable supply — `2028-H1` | `507.9459` (primal=dual gap `<1e-11`) | `507.9` | — | Agree |
| **Step 3**: Joint LP deliverable supply — `2028-H2` | `533.6216` | `533.6` | `517.6–549.7` | Agree |
| **Step 3**: Joint LP deliverable supply — `2029-H1` | `557.2973` | `557.3` | `540.5–574.1` | Agree |
| **Step 3**: Joint LP deliverable supply — `2029-H2` | `580.7027` | `580.7` | — | Agree |
| **Combine**: Ending reserves (`28H1, 28H2, 29H1, 29H2`) | Unrounded: `1341.42, 1122.55, 868.92, 866.25`; 1-dp sum: `1341.4, 1122.5, 868.9, 866.2` | `1341.4, 1122.5, 868.9, 866.2` | — | Agree (0.05 rounding note on `28H2`) |
| **Main Call**: First review window `<= 1,190.0` | `2028-H2` (under primary method) | `2028-H2` | — | Agree (primary) |

### Verification of Alternatives Box, Hurried Figures, and Seeds (House Rule 3)

- **Step 1 shortcuts & Box #1**:
  - Direct-counterparty gross netting: `1,012.0` inflow / `1,820.0` opening -> **Reproduces exactly**.
  - Single-pass acyclic cascade (3-hop Jacobi propagation from W3): `843.46 -> 843.5` inflow / `1,651.46 -> 1,651.5` opening -> **Reproduces exactly**.
  - 100% receivables write-off: `979 - 171 = 808.0` -> **Reproduces exactly**.
  - Whole-crucible integer clearing: `floor` gives `768 / 1,576`, `largest-remainder` gives `774 / 1,582` (both from `p_bar` and from `0`, proving uniqueness) -> **Reproduces Box #1 (`768.0–774.0`, `1,576.0–1,582.0`) exactly**.
- **Step 2 shortcuts & Box #2–#5**:
  - Flat historical rate (`2,715 / 193,626.68`): `194.27 -> 194.3` (28H2), `199.81 -> 199.8` (29H1) -> **Reproduces exactly**.
  - Linear `k`-scaling: `295.30 -> 295.3` (28H2), `314.49 -> 314.5` (29H1), `S_1(40) = 0.6689` -> **Reproduces exactly**.
  - Two-point `k=1/k=2` linear rate extrapolation: `496.24 -> 496.2` (28H2), `532.26 -> 532.3` (29H1) -> **Reproduces exactly**.
  - Method-of-moments single-Weibull (`ddof=1`): `627.99 -> 628.0` (28H2), `676.51 -> 676.5` (29H1), `S_2(40) = 0.7686` (err `0.2980`) -> **Reproduces exactly**.
  - MLE single-Weibull (`k=1`): `813.30 -> 813.3` (28H2), `877.11 -> 877.1` (29H1), `S_2(40) = 0.6356` -> **Reproduces exactly**.
  - Memoryless Exponential (`k=1` mean): `948.99 -> 949.0` (28H1), `920.00 -> 920.0` (28H2), `999.72 -> 999.7` (29H1), `S_2(40) = 0.5531` -> **Reproduces exactly**.
  - **Box #2 (Rubin Bayesian bootstrap, seed 8101, 140 draws)** & **Direct resampling (seed 9201, 4,000 draws)** — seed verification at 3 seeds each (`python3` Mersenne Twister):
    - Rubin BB (mean `E[T_k]`): seed `8101` -> `H2=756.5, 29H1=814.5, R_H2=1,114.7`; seed `2027` -> `741.0, 798.3, 1,143.0`; seed `77777` -> `743.6, 801.1, 1,138.2` (author reports `758.0 / 815.5 / 1,115.9` with NumPy RNG). All seeds land inside Step 2 bands and preserve `2028-H2`.
    - Direct MC resampling (4,000 draws): seed `9201` -> `762.3, 820.3, 1,113.3`; seed `2027` -> `771.4, 830.0, 1,091.9`; seed `77777` -> `760.0, 818.6, 1,104.3`. All seeds land inside Step 2 bands and preserve `2028-H2`.
    - Pooled KM Bayesian Bootstrap (200 draws): seed `8101` -> `718.1, 775.2, 1,184.3`; seed `2027` -> `718.0, 775.3, 1,184.6`; seed `77777` -> `719.2, 776.4, 1,182.2`. All preserve `2028-H2`.
  - **Box #3 (5-hr actuarial life-table / adaptive log-KDE on `k=1`)**:
    - 5-hr piecewise constant hazard (`k=1`): `753.07 -> 753.1` (28H2), `811.58 -> 811.6` (29H1), `R_H2 = 1,121.9` -> **Reproduces lower bound exactly**.
    - Mode-local log-KDE (`k=1`): `757.8 / 816.8` (`1,112.5`); `0.28x` Scott log-KDE: `764.8 / 831.1`. (Note: global-SD Silverman/Abramson log-KDE oversmooths the 70-hour bimodal gap to `825.2–858.4`, still `2028-H2`).
  - **Box #4 (2-Component Log-Normal / Gamma EM on `k=1`)**:
    - Exact 2-Comp Log-Normal MLE (`k=1`): `751.02 -> 751.0` (28H2), `809.25 -> 809.2` (29H1), `R_H2 = 1,124.8` -> **Reproduces lower bound exactly**.
    - Exact 2-Comp Gamma MLE (`k=1`): `751.02` / `809.29` (`1,125.0`), Gamma MoM per cluster: `749.34` / `807.54` (`1,127.8`) -> **Minor mismatch** vs author's claimed upper bound `764.3 / 823.5` (`1,101.6`), which is closer to 2-Comp Weibull MLE (`767.81 / 827.79`, `1,094.1`). Non-decisive (all inside bands, all `2028-H2`).
  - **Box #5 (Pooled `k=1+k=2` estimators)**:
    - Exact KM NPMLE: `718.89 -> 718.9` (28H2), `776.06 -> 776.1` (29H1), `R_H2 = 1,183.10 -> 1,183.1` -> **Reproduces exactly**.
    - Pooled Nelson-Aalen: `718.05 -> 718.0` (28H2), `775.13 -> 775.1` (29H1), `R_H2 = 1,184.74 -> 1,184.7` -> **Reproduces exactly**.
    - Hybrid obs-`k=2` + KM NPMLE: `716.58 -> 716.6` (28H2), `773.78 -> 773.8` (29H1), `R_H2 = 1,187.99 -> 1,188.0` -> **Reproduces exactly**.
    - Composite `k=1+k=2` survival (run-weighted): `724.11` / `781.47` / `1,173.5` (author: `724.2 / 781.6 / 1,173.3`) -> **Reproduces within 0.1–0.2**.
- **Step 3 shortcuts & Box #6**:
  - Shuttle-minimizing LP tie-break: `507.95, 533.62, 557.30, 580.70`, `0.0000` ISO-4 EUV shuttles -> **Reproduces exactly**.
  - Exact whole-crucible MILP (proven optimal via Branch-and-Bound): `507, 533, 556, 579`; `R_H2 = 1,121.0` -> **Reproduces exactly**.
  - Decoupled per-grade LPs: `612.0, 638.0, 662.0, 685.0` -> **Reproduces `638.0` and `662.0` exactly**.
  - Unweighted shared-bay LP: `608.0, 634.0, 658.0, 681.0` -> **Reproduces `634.0` and `658.0` exactly**.
  - Local depot optimization (shuttles disabled): `477.71, 502.05, 526.85, 551.65` (lifts `30.24, 31.57, 30.45, 29.05`) -> **Reproduces exactly**.
- **Combine shortcut bounds**:
  - Upward combos (`Acyclic 1,651.5` / `Gross 1,820.0` + `MoM Weibull` + `Unweighted` / `Decoupled`): `1,567.3` (Acyclic + MoM Weibull + Unweighted in 2029-H1) to `1,904.0` (Gross + MoM Weibull + Decoupled in 2029-H2) -> **Reproduces exactly**.
  - Downward combo (`808.0 + 477.71 - 948.99`): `336.72 -> 336.7` in 2028-H1 -> **Reproduces exactly**.

---

## Part B: Determinism Audit & Fork Table (26 Rows Run in Code)

### Committed Answer & Deciding Steps
- **Committed answer**: `2028-H2` (first review window `<= 1,190.0` crucibles), resting on Step 1 `1,581.5` (`773.5` pool inflow), Step 2 `752.5` (28H2) / `810.9` (29H1), and Step 3 `533.6` (28H2) / `557.3` (29H1).
- **Deciding steps**: Step 1 (multilateral swap-pool clearing fixed point vs gross/acyclic approximations), Step 2 (bimodal series-system reliability estimation for `k=2,3,4` — **especially `k=1`-only vs pooled `k=1+k=2` and hybrid observed-`k=2` + joint parametric MLEs**), and Step 3 (coupled grade-weighted shared etch-bay + shuttle LP).

### Complete Fork List (Run in Code)

Baseline when varying one step: Step 1 = `1,581.47`, Step 2 = `747.99 / 752.49 / 810.93 / 583.37`, Step 3 = `507.95 / 533.62 / 557.30 / 580.70` (`R_H2 = 1,122.55`, Call = `2028-H2`).

| # | Step & Fork / Alternative | Source | Graded Figures (`Step1` or `28H2/29H1`) | `R_H2` vs `1,190.0` | Call | Band / Call Status | Pin / Verdict |
|---:|---|---|---|---:|---|---|---|
| 1 | S1: Whole-crucible integer clearing (`floor`) | Box #1 / rounding | Inflow `768.0`, Open `1,576.0` | `1,117.1` | `2028-H2` | In band, same call | Valid route (in band) |
| 2 | S1: Whole-crucible integer clearing (`largest_remainder`) | Box #1 / rounding | Inflow `774.0`, Open `1,582.0` | `1,123.1` | `2028-H2` | In band, same call | Valid route (in band) |
| 3 | S1: Direct-counterparty gross netting | Box wrong #1 / notes | Inflow `1,012.0`, Open `1,820.0` | `1,361.1` | `2029-H1` | Out, flips | **PINNED**: Spec Sec. 2 Art. 7 simultaneous pro-rata clearing (`hqsm_depot_operations_spec.docx` [P7]) |
| 4 | S1: Single-pass acyclic cascade (3-hop Jacobi) | Box wrong #1 / notes | Inflow `843.5`, Open `1,651.5` | `1,192.5` | `2029-H1` | Out, flips | **PINNED**: Violates Art. 7 simultaneous balance conservation around cyclic `W4-W1-W5-W6` ring |
| 5 | S1: Keep customer bailment (`+117` units) | Choice point (who counts) | Open `1,698.5` | `1,239.6` | `2029-H1` | Out, flips | **PINNED**: Spec Sec. 2 [P6] "excluded from HQSM's unencumbered reserve" |
| 6 | S1: Unadjusted ERP book snapshot (`2,108`) | Choice point (source) | Open `2,108.0` | `1,649.1` | `>2029` | Out, flips | **PINNED**: `depot_erp_snapshots.csv` (`INCLUDED_IN_BOOK`) + Spec [P6] reconcile to serialized ledger |
| 7 | S1: 100% write-off of swap receivables | Box wrong #2 | Inflow `0.0`, Open `808.0` | `349.1` (`H1=568.0`) | `2028-H1` | Out, flips | **PINNED**: Spec Sec. 2 Art. 7 pro-rata physical delivery from audited partner floors |
| 8 | S2: Exact U-statistic without-replacement (`k=1`) | Choice point (estimator) | `758.1 / 817.3` | `1,113.0` | `2028-H2` | In band, same call | Valid route (in band) |
| 9 | S2: Empirical $S_1^k$ trapezoidal (`k=1`) | Choice point (quadrature) | `760.1 / 819.6` | `1,108.2` | `2028-H2` | In band, same call | Valid route (in band) |
| 10 | S2: 2-Comp Log-Normal / Gamma / Weibull MLE (`k=1`) | Box #4 / model family | `751.0–767.8` / `809.2–827.8` | `1,094.1–1,125.0` | `2028-H2` | In band, same call | Valid route (in band) |
| 11 | S2: **Pooled `k=1+k=2` Exact KM NPMLE (step & trap)** | **Strongest NP rival** / Box #5 | `718.9 / 776.1` (trap `721.5 / 779.1`) | **`1,183.1`** (`1,178.1`) | `2028-H2` | In band, same call | Valid route (**thin margin `-6.9`**) |
| 12 | S2: **Pooled `k=1+k=2` Exact Discrete Series NPMLE (EM)** | **Strongest NP rival** (exact ties) | `719.4 / 776.7` | **`1,182.1`** | `2028-H2` | In band, same call | Valid route (**thin margin `-7.9`**) |
| 13 | S2: **Pooled `k=1+k=2` Nelson-Aalen & Fleming-Harrington** | Box #5 / rival | `718.0–718.1` / `775.1–775.2` | **`1,184.6–1,184.7`** | `2028-H2` | In band, same call | Valid route (**thin margin `-5.3`**) |
| 14 | S2: **Joint 2-Comp Gamma MLE (pooled `k=1+k=2`, best LL)** | **Strongest param rival** | `718.7 / 775.9` | **`1,183.2`** | `2028-H2` | In band, same call | Valid route (**thin margin `-6.8`**) |
| 15 | S2: **Joint 2-Comp Weibull / Trunc-Norm MLE (pooled)** | **Strongest param rival** | `722.8–732.6` / `780.4–791.1` | `1,158.3–1,176.0` | `2028-H2` | In band, same call | Valid route (in band) |
| 16 | S2: **Joint 2-Comp Log-Normal / Inv-Gauss / Log-Logistic MLE (pooled)** | **Strongest param rivals** | `716.0–717.3` / `773.0–774.4` | **`1,185.8–1,188.2`** | `2028-H2` | In band, same call | Valid route (**razor-thin margin `-1.8` to `-4.2`**) |
| 17 | S2: **Hybrid obs-`k=2` + Pooled KM / Gamma / Nelson-Aalen (`k=3,4`)** | Box #5 / strong rival | `715.9–716.6` / `773.0–773.8` | **`1,188.0–1,189.3`** (`1,189.8` w/ int S1) | `2028-H2` | In band, same call | Valid route (**razor-thin margin `-0.2` to `-2.0`**) |
| 18 | S2: **Hybrid obs-`k=2` + Joint 2-Comp Log-Normal MLE (`k=3,4`)** | **Strongest hybrid rival** (Box #4+#5) | **`714.8 / 772.0`** (`H1=717.3`) | **`1,190.87`** (`1,191.41` w/ int S1) | **`2029-H1`** | **OUT of band, FLIPS CALL** | **`NO PIN FOUND` (not_pinned / unstated)** |
| 19 | S2: **Hybrid obs-`k=2` + Joint 2-Comp Inv-Gaussian / Log-Logistic MLE (`k=3,4`)** | **Strongest hybrid rivals** | **`713.8–714.9`** / **`770.7–772.0`** | **`1,190.82–1,192.77`** | **`2029-H1`** | **OUT of band, FLIPS CALL** | **`NO PIN FOUND` (not_pinned / unstated)** |
| 20 | S2: Pooled `k=1+k=2` 5h piecewise hazard / 5h exact-linear actuarial | Choice point (life-table) | `716.4–721.1` / `773.5–778.4` | `1,179.2–1,187.8` | `2028-H2` | In band, same call | Valid route (10h discrete actuarial hits `1,193.6` via coarse-bin bias on 14h early mode) |
| 21 | S2: Pool across all tiers (ignore finish tier) | Choice point (aggregation) | `694.8 / 757.0` | `1,218.6` | `2029-H1` | Out, flips | **PINNED**: Spec Sec. 3 [P10] "for that finish tier" |
| 22 | S2: Per-line pooled KM (instead of per-tier) | Choice point (aggregation) | `713.1 / 771.7` | `1,182.5` | `2028-H2` | Just below band, same call | **PINNED**: Spec Sec. 3 [P10] "for that finish tier" (and 6 lines have zero `k=1` history) |
| 23 | S2: Unimodal Single-Weibull MoM / MLE / Exponential / Log-Normal / Gamma | Box wrong #1,#2 / choice point | MoM `628.0`; MLE-W `813.3`; Exp `920.0`; LN `1025.7`; Gam `895.7` | `549.9–1,315.4` | `2028-H1`/`2028-H2`/`>2029` | Out | **PINNED**: Refuted by extreme bimodality (0/777 runs in `[40, 100]h`) & `S_2(40)` check (`0.4706` obs vs `0.553–0.769` unimodal) |
| 24 | S3: Exact whole-crucible MILP (`507, 533, 556, 579`) | Box #6 / integrality | `533.0 / 556.0` | `1,121.0` | `2028-H2` | In band, same call | Valid route (in band) |
| 25 | S3: Strictly 1-hop direct shuttle constraint ($\sum_v s_{d\to v,g} \le q_{d,g}$) | Choice point (Spec [P13] "directly") | `532.5 / 556.2` (`H1=506.3`) | `1,119.8` | `2028-H2` | In band, same call | Valid route (in band, deeper breach) |
| 26 | S3: Unweighted bays (`634/658`), Decoupled per-grade (`638/662`), No-shuttle (`502/527`) | Box wrong #1,#2 | `634/658`, `638/662`, `502.0/526.8` | `1,323.0`, `1,331.0`, `1,060.7` | `2029-H1`/`2028-H2` | Out | **PINNED**: Spec Sec. 4 [P12]–[P13] grade slot weights, shared budgets, and permitted shuttle lanes |

### Convention Check, Prompt-Instruction Replay & Literal Population Replay

- **Convention check (Step 2 `k=1`-only vs pooled `k=1+k=2` + observed-`k=2` hybrid)**:
  - The author's primary answer uses `k=1` runs only (`n=777`), leaving out `969` completed `k=2` runs; meanwhile the author's Alternatives Box #5 accepts pooling `k=1+k=2` (and specifically accepts `hybrid observed-k=2 plus KM NPMLE`, `1,188.0`), and Box #4 accepts 2-component Log-Normal mixtures.
  - Classification of any rule that would forbid `Hybrid obs-k=2 + Joint 2-Comp Log-Normal / Inv-Gaussian / Log-Logistic MLE`: **`unstated`**. Neither `prompt.txt` nor `hqsm_depot_operations_spec.docx` [P10] restricts Step 2 to `k=1` alone or forbids using direct observed `k=2` tier means for `k=2` lines alongside a joint `k=1+k=2` bimodal parametric fit for `k=3,4`. On the contrary, pooling all 1,746 runs under exact series-system likelihood cuts bootstrap variance nearly in half (SE `58.7` vs `112.0`) and improves the `S_2(40)` validation fit (`0.4640` vs `0.4706` observed, error `0.0066` vs `0.0223` for `k=1` empirical).
- **Prompt-instruction replay & literal population replay (House Rule 4)**:
  - Every sentence in `prompt.txt` (breach threshold `<= 1,190`, 2028–2029 semi-annual windows, unencumbered opening stock + forward puller consumption + deliverable qualified supply, CSV and dashboard deliverables) maps literally to the author's population (all 5 depots, 17 lines, 4 tiers, 4 melters, 7 pool entities). Replaying the prompt literally by the author's own steps reproduces `1,581.5`, `748.0/752.5/810.9/583.4`, `507.9/533.6/557.3/580.7`, and `2028-H2`. The determinism failure is not a population mismatch — it is **margin/boundary fragility at the `1,190.0` floor under valid pooled/hybrid Step 2 rivals**.

### Margin & Uncertainty Analysis (Part B Step 7 & Gate C)

- **Deciding quantity**: `2028-H2` ending unencumbered strategic reserve vs. `1,190.0`-crucible operational continuity floor.
- **Range across defensible variants**:
  - Pure `k=1` valid variants: `1,091.9` (Direct MC seed 2027) to `1,143.0` (Rubin BB seed 2027); primary = `1,122.55`.
  - Pure pooled `k=1+k=2` valid variants: `1,158.3` (Joint 2-Comp Weibull) to `1,188.2` (Joint 2-Comp Log-Logistic), with Exact KM NPMLE = `1,183.1`, Joint 2-Comp Gamma = `1,183.2`, Nelson-Aalen = `1,184.7`, Joint 2-Comp Log-Normal = `1,185.8`.
  - Hybrid obs-`k=2` + pooled valid variants: `1,187.2` (Exact Series NPMLE), `1,188.0` (KM NPMLE, author Box #5), `1,188.5` (Joint 2-Comp Gamma), `1,189.3` (Pooled Nelson-Aalen; `1,189.8` with largest-remainder Step 1), **`1,190.82` (Joint 2-Comp Inv-Gaussian -> `2029-H1`)**, **`1,190.87` (Joint 2-Comp Log-Normal -> `2029-H1`; `1,191.41` with largest-remainder Step 1)**, and **`1,192.77` (Joint 2-Comp Log-Logistic -> `2029-H1`)**.
- **Root cause of the `+60` to `+68` crucible jump**: In `puller_consumption_log.csv`, finite-sample realizations in `k=2` happened to have slightly lower early-failure rates than `k=1` in 3 of 4 tiers (`300mm-EUV`: `E_emp[T2|k=1]=75.11h` vs obs `k=2` mean `83.21h`, `z=+1.84`; `Logic`: `99.18h` vs `108.04h`, `z=+1.36`; `Power`: `102.21h` vs `111.92h`, `z=+1.04`; `NAND`: `87.73h` vs `83.59h`, `z=-0.96`). While statistically consistent with a single shared `S_1(t)`, that draw pushes every pooled `k=1+k=2` estimator ~`60–68` crucibles higher than `k=1` alone, slamming straight into and across the `1,190.0` floor.
- **Bootstrap sampling SE (`B=500`)**: `SD = 112.0` (`k=1` empirical, `P(<=1,190) = 74.0%`), `SD = 58.7` (pooled `k=1+k=2` KM, `P(<=1,190) = 57.2%`, 90% CI `[1,079.7, 1,272.8]`). Both Audit v6 Part B step 7 (`Fail: any defensible variant lands on the other side of the threshold`) and Gate C `(a) reasonable range across valid estimates straddles the deciding line` fail.

### Gate B Vocabulary, Data Anomalies, & Giveaways

- **Gate B vocabulary**: PASS. Every substantive term in Final Recommendation (`Hanbit Quartz and Silicon-Carbide Materials`, `continuity floor`, `melter expansion`, `2028-H1`–`2029-H2`, `unencumbered`, `pool`, `continuous-recharge`, `crystal-puller`, `multi-chamber`, `etch-bay`, `slot`, `shuttle`, `300mm`, `1,190`) is grounded in the shipped files.
- **Data anomalies**: None unpinned. All 23,217 movement rows, 1,746 puller runs, 9 bailment lots, 17 swap obligations, 6 warehouse audits, 80 depot certification rows, 8 shuttle permits, and 64 melter allocations have zero missing keys, zero duplicates, and clean cross-file joins.
- **Giveaways**: NONE. Zero decisive values, breach call wording, or solver method names (`eisenberg`, `kaplan`, `weibull`, `bimodal`, `simplex`, `linear program`) appear in any input file.

---

## House Rules 8, 9, and 10 Audit

### Rule 8: Zero Template Closeout in Answer Blocks — **PASS**
Zero occurrences of internal generator boilerplate (`F1`/`F2`/`F3` closed-archive checklists, `drop-one lattice`, `Cartesian method grid`, `0/N flips`) anywhere in `submission.md`.

### Rule 9: Zero Planted Model-Selection Contests — **PASS**
Zero occurrences of holdout RMSE/MAPE/MAE/Brier/deviance/BIC/AIC/cross-validation/diagnostic-contest rules in `hqsm_depot_operations_spec.docx`, any spreadsheet/CSV/TSV/NDJSON file, or `submission.md`.

### Rule 10: Production-Data Realism, Mixed Step Kinds, & Full Per-Serial FIFO Lifecycle Audit — **PASS**
- **Mixed step kinds & zero Gen-2 drift**: Non-Gen-2 architecture across `.docx`, `.xlsx`, `.csv`, `.tsv`, and `.ndjson` with genuinely distinct step kinds — Step 1 (`reconciliation_or_entity_linkage` + simultaneous multilateral pool clearing equilibrium), Step 2 (`model_or_estimator_choice` — the sole statistical/model step, bimodal series-system renewal reliability), and Step 3 (`decision_or_tradeoff_analysis` — coupled grade-weighted shared cleanroom etch-bay and shuttle network LP).
- **Full per-serial FIFO lifecycle audit on `physical_movement_ledger.csv` (23,217 rows, 3,811 unique `crucible_serial`s)**:
  - `tier_changes = 0`, `multi_entry = 0`, `multi_issue = 0`, `wrong_start = 0`, `post_issue_events = 0`, `same_ts_serial = 0`.
  - `wrong_depot_scan = 0`, `wrong_depot_shuttle_out = 0`, `wrong_depot_shuttle_in = 0`, `wrong_depot_issue = 0`, `neg_or_gt1_balance = 0`.
  - All `307` `INTER_DEPOT_SHUTTLE_OUT`/`IN` pairs match cleanly on `ref_doc_id`, serial, and finish tier with `0` timestamp inversions, `0` unpermitted corridors, and `0` EUV units on ISO-5 lanes.
  - All `2,715` `PULLER_ISSUE` rows match `puller_consumption_log.csv` 1-to-1 on `ref_doc_id == run_id`, exact count (`chambers_k == crucibles_consumed`), `depot_code`, and `finish_tier`, with issue timestamps strictly `1.50` to `4.50` hours (`median 3.04h`) before each run's start timestamp (`issue_after_start = 0`).
  - **FIFO ordering**: `2,715 / 2,715` (`100.0%`) of `PULLER_ISSUE` events consume exact FIFO rank `0` (oldest crucible at that depot-tier).
  - Running balances remain `>= 1` at every active `(depot, finish_tier)` across 2022–2027; `MELTER_RECEIPT` at uncertified `(depot, tier) = 0`; customer bailment lots are strictly below physical floor at every `(depot, tier)`.
- **Puller log & distractor realism**: `0` line concurrency overlaps across all 17 lines over 6 years (minimum turnaround gap `20.57` hours); early (`<60h`) and normal (`>=60h`) operator notes align cleanly with emergency cooldown vs routine end-of-cycle operations; no boundary clipping walls in `run_duration_hours` (`min=3.50`, `max=313.10`, count `1` each) or `cleanroom_gowning_audits.csv` (`min=145`, `max=3,193`, count `1` each); both distractors (`cleanroom_gowning_audits.csv` with 3,463 all-PASS audits, `wafer_box_barcode_scans.ndjson` with 1,427 unrelated FOUP gate scans and 0 overlap with crucible serials) are organic and non-signaling.

---

## Fix (Required for `SEND_BACK`)

- **Where**: `input_files` (preferred) OR `prompt` + `input_files` + `solution` (answer blocks).
- **Exact change (choose one of two clean pack repairs — do NOT add a method pin forbidding `k=1+k=2` pooling or observed `k=2` means)**:
  1. **Preferred — Re-seed / calibrate `puller_consumption_log.csv` (and synced `physical_movement_ledger.csv` issue timestamps) to eliminate the `+60`-to-`+68`-crucible `k=1`-vs-`k=2` finite-sample drift**: Regenerate the `k=2` draw (keeping the exact same bimodal DGP, 1-to-1 ledger linkage, and FIFO serial conservation) so each tier's `k=2` empirical early-failure rate and mean closely match `S_1(t)^2` from `k=1` (bringing pooled KM NPMLE, Joint 2-Comp Log-Normal/Gamma/Inv-Gaussian/Log-Logistic MLEs, and all Hybrid obs-`k=2` + Joint parametric MLEs down into ~`1,115–1,145` for `2028-H2` ending reserve — leaving a clean **45+ crucible safety margin** below `1,190.0` across EVERY valid Step 1/2/3 route while keeping single-step `Acyclic 1-pass` above `1,190.0` and `2028-H1` safely above `1,190.0`).
  2. **Alternative — Raise the continuity floor in `prompt.txt` and `hqsm_depot_operations_spec.docx` from `1,190.0` to `1,225.0`–`1,235.0`** (with an optional minor adjustment to the Step 1 `W3`/`W4`/`W6` swap cycle if single-step `Acyclic 1-pass` alone must still land above the floor): this places `2028-H2` ending reserve at least `32–42` crucibles below the floor across ALL valid routes (including `Hybrid obs-k=2 + Joint 2-Comp Log-Logistic = 1,192.8`) while keeping `2028-H1` at least `93–103` crucibles above the floor (`>= 1,328.3`) and keeping Bailment (`1,239.6`), Gross Netting (`1,361.1`), MoM Single-Weibull (`1,315.4`), Unweighted LP (`1,323.0`), and Decoupled LP (`1,331.0`) above the floor; simultaneously widen the Step 2 lower bands slightly to `712.0` (`2028-H2`) and `769.0` (`2029-H1`) to admit all hybrid pooled parametric MLEs.
- **Minor answer-block cleanups (`submission.md`) to include in the same pass**:
  - Re-verify or update Alternatives Box #4's upper bound (`764.3 / 823.5`, reserve `1,101.6`) so it matches exact Gamma/Weibull mixture MLE (`Gamma MLE k=1 = 751.0 / 809.3`; `Weibull MLE k=1 = 767.8 / 827.8`), and add the pooled Joint 2-Comp parametric MLEs to Box #5.
  - Note whether `2028-H2` ending reserve `1,122.5` (vs `1,122.6` unrounded `1,122.5507`) is computed from rounded 1-dp components or unrounded values so the Combine line matches both conventions transparently.
