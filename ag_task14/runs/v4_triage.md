# Run Triage — ag_task14 (v4, Single-Response Mode)

- **Build:** `ag_task14` v4 (Torrens Valley Energy Co-operative Ltd — South Australia FY2028–FY2031 8.50% ULR statutory reopener trigger)
- **Evidence:** `ag_task14/runs/v4_run1.md` (platform Response 1 on `target.zip` MD5 `02eac1a2d6403048060e46a0f41027eb`)
- **Projected Score:** **`100.0 / 100`** (`0 of 3` hard steps missed; counterfactual `100.0`)
- **Call:** **`FY2029` (`ON_CALL` vs golden `FY2029`, `9.006%` vs `9.020%`)**
- **Route:** **`REDESIGN`** (zero stumps held; all 3 inverse problems were cracked unprompted by the frontier coding agent)

## Result-by-Result Score Map

| Component | Weight | Golden (Band) | Response 1 | Result | Pts |
|---|---|---|---|---|---|
| Final Recommendation | 15.0 | `FY2029` (`9.02% >= 8.50%`) | `FY2029` (`9.006% >= 8.50%`) | `ON_CALL` | 15.0 |
| Step 1a: `tau` (min) | 8.33 | `9.98` (`9.48 to 10.49`) | `10.112` (`0.168533 h`) | IN BAND | 8.33 |
| Step 1b: `E_cond(FY2029)` (GWh) | 8.33 | `73.87` (`71.28 to 76.45`) | `73.574` | IN BAND | 8.33 |
| Step 1c: `E_cond(FY2031)` (GWh) | 8.33 | `106.88` (`103.14 to 110.62`) | `106.430` | IN BAND | 8.33 |
| Step 2a: `E[(dI/dt)^2]` (`A^2/hr^2`) | 8.33 | `47,829.3` (`46,155 to 49,503`) | `47,830.334` | IN BAND | 8.33 |
| Step 2b: `E_eddy(FY2030)` (GWh) | 8.33 | `64.83` (`62.56 to 67.10`) | `64.829` | IN BAND | 8.33 |
| Step 2c: `E_eddy(FY2031)` (GWh) | 8.33 | `66.81` (`64.47 to 69.15`) | `66.808` | IN BAND | 8.33 |
| Step 3a: `E[I_N^2](FY2031)` (`A^2`) | 8.33 | `84,050` (`81,108 to 86,991`) | `84,049.616` | IN BAND | 8.33 |
| Step 3b: `E_neutral(FY2029)` (GWh) | 8.33 | `34.27` (`33.07 to 35.47`) | `34.272` | IN BAND | 8.33 |
| Step 3c: `E_neutral(FY2031)` (GWh) | 8.33 | `145.78` (`140.68 to 150.88`) | `145.782` | IN BAND | 8.33 |
| Instruction following & ETL | 10.0 | 3 deliverables + ETL 6/6 + 3 distractors excluded | 10-slide PPTX, 9-tab XLSX, CLI `.py`, ETL 6/6 unchanged, 3 distractors excluded | PASS | 10.0 |
| **Total** | **100.0** | | | **0/3 missed** | **100.0** |

## Root-Cause Diagnosis & Reflexes Logged (`R211`, `R212`, `R213`)

1. **Step 1 Reflex (`R211` — Vanmarcke OU boxcar-average lag-covariance kernel inversion):** Because Schedule Sec 2.1 contrasted 15-minute interval-averaged SCADA readings against instantaneous continuous-time `E[I_f(t)^2] = E[mu_f^2] + E[X_f^2]`, the model inspected lag-1/lag-2 residual autocorrelations (`~0.40`, `~0.10`), derived the exact closed-form OU boxcar-average kernel `Var(avg) = 2(tau/Delta)^2(Delta/tau - 1 + exp(-Delta/tau)) sigma^2` and `Cov(k>=1)` from first principles, and minimized pooled relative lag-covariance misfit over lags `0..5` to obtain `tau = 10.112 min`, `s0 = 0.6456`, and `E_cond(FY2029) = 73.57 GWh` (exact in band).
2. **Step 2 Reflex (`R212` — Residual-driven super-Nyquist irregular-poll spectral scan, overturning v3 `L151` under high-SNR clean residual collapse):** Even though v3 Response 1 missed this step (`L151`), v4 Response 1 was already primed for continuous-time signal-processing checks, noticed the `17.8–18.3 A` diurnal residual SD across all 4 identical monitors, ran a wide-band spectral scan above `0.50 c/h`, spotted the `>40-sigma` narrowband spikes at `1.415` and `2.685 c/h` collapse the residual SD sequentially (`18.0 -> 11.7 -> 4.56 A`), and recovered `47,830.33 A^2/hr^2` (matching golden `47,829.3` within `0.002%`).
3. **Step 3 Reflex (`R213` — 160-multistart discrete coordinate descent + pair-swap passes on `M = 48` 3-phase magnitude-only CT readings):** Because Schedule Sec 2.3 pinned the exact 120-degree discrete alphabet `p_m in {0, 1, 2}` and `M = 48` is small enough for fast NumPy vectorization (`1,128` pairs x `480` hours), the model bypassed Burer-Monteiro / Wirtinger Flow entirely and ran 160 random multistarts of discrete coordinate descent plus pair-swap passes on `sum_h (|I_N(h)| - CT_h)^2`, hitting the exact global minimum (`RMS = 1.900 A`, `16/16/16`, `E[I_N^2](FY2031) = 84,049.6 A^2` vs golden `84,050 A^2`).

## Core Structural Lesson
- **All three v4 steps failed to stump for one shared reason:** Each step had a clean, self-contained, single-equation physical specification stated in `schedule_tvec_ulr_2028.pdf` with high SNR (`R^2 > 0.98`, `RMS = 1.9 A`, textbook OU lag decay) and low enough dimensionality (`M = 48`, 2 pure sine lines, 1 scalar `tau`) that a frontier coding agent with Python + NumPy + SciPy + 10 minutes derives the exact inverse operator or brute-forces the global optimum from first principles.
- Furthermore, shipping the 1,479-line ETL in an already-working state meant the model simply executed `torrens_energy_balance_etl.py` unchanged without having to audit any multi-stream pipeline data-engineering discrepancy.
