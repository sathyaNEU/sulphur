# Determinism Check Report — `ag_task14` (Holistic Audit v6, Determinism Mode)

- **Audit workspace:** `/tmp/holistic-ag_task14-determinism-2ledbbjz` (`holistic.py ag_task14 --mode determinism`, exit 0)
- **Manifest MD5s:**
  - `prompt.txt`: `3b355abc53741927ebf2bef327ab1caf`
  - `target.zip`: `132f55841089e08682ef1b5a47a9a4f3`
  - `submission.md`: `b7752609fd452da8b89db0a56c8fda02`
- **Verdict:** **DETERMINISTIC (`SOLUTION_WRONG`)**
- **Disposition:** **FIX_NOW** (answer-block edits in `submission.md` only, plus syncing golden deliverables if they embed the unrefined Step 2 grid figure; `prompt.txt` and `target.zip` remain byte-identical with zero model-rerun impact).

---

## Holistic Audit v6 Summary Lines

- **correctness:** `fail` (`SOLUTION_WRONG` — Step 1 and Step 3 reproduce exactly to 4+ significant figures, but Step 2's point estimates and `R^2` reflect unrefined Lomb-Scargle frequency-grid discretization rather than the exact continuous-time 4-mode MLE on the conformed 8,400-poll archive; this `-2.26%` downward bias propagates into Step 2 `E_eddy`, Combine `ULR`, Box Valid Routes 3–4, and makes the Combine step 3 / Box Wrong Approach 2 claim that losing Step 3 alone pulls FY2029 ULR to `8.47%` and flips the trigger to FY2030 false under the exact Step 2 fit (`8.53%`, still FY2029). Box Valid Route 1 also states an unpinned 2-exp Hawkes optimizer value `0.6287 / 76.03 / 102.19` versus unconstrained global MLE `0.6332 / 77.13 / 104.58`.)
- **figures_checked:** 34 (main trigger call, 9 graded supplementary figures, 4 annual ULR percentages, 5 ETL staged row counts & mean MWh/fault, 6 Alternatives Box valid routes, 4 Alternatives Box wrong approaches, and 5 Step-by-Step intermediate/shortcut figures).
- **mismatches:**
  1. **Step 2 continuous-time slew rate & eddy losses (Author error — unrefined Lomb-Scargle grid quantization):** Exact continuous-time 4-mode NLS/OLS on `staged_harmonic_polls.csv` (`N = 8,400`, refined modes `[0.0416666, 0.0833331, 1.4150000, 2.6849992]` cyc/hr) gives `E[(dI/dt)^2] = 47,819.5 A^2/hr^2` (`47,812.0` at exact `[1/24, 1/12, 1.415, 2.685]`), `R^2 = 0.9825` (sub-Nyquist `< 0.50` cyc/hr `R^2 = 0.7109`), `E_eddy = 34.28 / 43.39 / 64.81 / 66.79 GWh/yr` (FY2028–FY2031), and `ULR = 6.78% / 9.09% / 10.86% / 10.98%`. The author states `46,736.8 A^2/hr^2` (`-2.26%`), `R^2 = 0.9613` (`R^2_sub = 0.6972`), `E_eddy = 33.51 / 42.41 / 63.35 / 65.28 GWh/yr`, and `ULR = 6.73% / 9.03% / 10.80% / 10.93%`. All three non-parametric shortcuts (`1h linear interp + FFT = 0.6904`, `30m cubic spline deriv(1) = 1.5318`, `shortest-gap FD dt<=0.50h = 6.1561 GWh`) reproduce the author's `0.69`, `1.53`, and `6.16 GWh` to 4 significant digits, proving identical `(t, y)` inputs; the author's `+800 A^2/hr^2` upward jump under Hann tapering (`46,736.8 -> 47,536.8`) versus `-62 A^2/hr^2` on exact frequencies (`47,812.0 -> 47,749.6`) confirms the author evaluated OLS on slightly quantized Lomb-Scargle grid bins without sub-grid refinement (and omitted the grid step from Step-by-Step, violating rebuild-on-its-own). While `47,819.5` still sits inside the author's current band (`45,101–48,373`), the band is skewed low around the biased point estimate.
  2. **Box Valid Routes 3 & 4 (propagate from unrefined Step 2 grid):** On exact refined frequencies, Huber-robust regression gives `47,749.0 A^2/hr^2` (`64.72 GWh` in FY2030) vs author `46,742.2` (`63.35`), and Hann-tapered WLS gives `47,749.6 A^2/hr^2` (`64.72 GWh`) vs author `47,536.8` (`64.43`).
  3. **Combine step 3 & Box Wrong Approach 2 (false single-loss flip claim for Step 3):** Author claims replacing Step 3 alone with daily max-minus-min DoD (`22.18 GWh` in FY2029) pulls FY2029 ULR to `8.47%` and shifts the trigger to `FY2030`. Using the exact Step 2 `E_eddy(FY2029) = 43.39 GWh`, losing Step 3 alone gives `ULR(FY2029) = 8.53%` (`8.5259%`), which remains above `8.50%` and still triggers `FY2029` (even under the author's own Box Valid Route 4 Hann `47,536.8`, losing Step 3 gives `8.51%`, still `FY2029`). Similarly, losing Step 1 alone gives `7.88%` under exact Step 2 (vs author `7.82%`, still flipping to `FY2030`).
  4. **Box Valid Route 1 (minor 2-exp Hawkes MLE optimizer discrepancy):** Author reports `eta = 0.6287`, `FY2029 = 76.03 GWh`, `FY2031 = 102.19 GWh` without stating decay-rate bounds. Unconstrained global 2-exp MLE (`LL = -26,443.82`, only `+0.99` LL above 1-exp) converges to `eta = 0.6332` (`b1 = 0.0260, b2 = 0.4668`), `FY2029 = 77.13 GWh`, `FY2031 = 104.58 GWh`; bounded `b >= 0.05` converges to `eta = 0.6279`, `FY2029 = 75.84 GWh`, `FY2031 = 101.78 GWh`. All stay strictly inside the Step 1 bands and call `FY2029`.
- **decision_reproduces:** `yes` (`FY2029` under both exact derivation `ULR(FY2029) = 9.09%` and author values `9.03%`, and under every single defensible alternative).
- **determinism:** `pinned` (every answer-changing or band-exiting fork has a quoted pin in `schedule_tvec_ulr_2028.pdf`, `tvec_fy2028_2031_network_outlook.xlsx`, or internal data conservation/diagnostics; zero unpinned forks; zero giveaways; zero stochasticity/seed sensitivity).
- **unpinned_forks:** `none`
- **giveaways:** `none` (verified across all 11 input files; `torrens_energy_balance_etl.py` implements Section 1.2 staging only and contains zero Hawkes, Lomb-Scargle, Rainflow, projection, or ULR code; zero template boilerplate in `submission.md`).

---

## Step 0: Pre-flight & Gate B–E / Hygiene Checks

- **Pre-flight:** PASS. Final recommendation, supplementary answers, step-by-step solution, and alternatives box are all populated with concrete computed values. All entities (`Torrens Valley Energy Co-operative Ltd`, 12 feeders, 48 BESS racks, FY2028–FY2031) and files match the 11 shipped inputs.
- **Template boilerplate check (Rule 8):** PASS. Zero placeholder tags, zero rubric/gate/stump-authoring text, zero boilerplate leakage in `submission.md` blocks.
- **Gate A (Correctness):** FAIL (`SOLUTION_WRONG`, repairable in `submission.md` via `FIX_NOW`; see Part A below).
- **Gate B (Every decisive fact/constant/vocabulary in shipped inputs):** PASS. Every constant (`12` feeders, `26,280` hrs, `8,760` hrs/yr, `c_eddy = 0.0074`, `R_0 = 3.5 mOhm`, `182.5`, `18.25`, `E_core_fixed = 18.00 GWh/yr`, `ULR_max = 8.50%`, and all annual `E_gross_sales`, `L_y`, `phi_y`, `gamma_y`, `N_racks`, `I_rms`) appears identically in both `schedule_tvec_ulr_2028.pdf` and `tvec_fy2028_2031_network_outlook.xlsx`, and the 12-feeder registry matches verbatim between `mv_fault_events_2025_2027.sqlite` and `tvec_fy2028_2031_network_outlook.xlsx`. All action vocabulary in Final Recommendation (`statutory`, `tariff reopener`, `Torrens Valley Energy Co-operative Ltd`, `FY2029`, `Schedule TVEC-ULR-2028`, `cascading fault`, `eddy-current`, `slew rate`, `community battery`, `BESS`, `ohmic`, `resistance growth`) appears in `schedule_tvec_ulr_2028.pdf`.
- **Gate C (Uniquely forced & margin robustness):** PASS. `FY2029` holds across every defensible estimator and even under the simultaneous worst-case valid combination (`Feeder-FE 75.75 + author coarse Step 2 42.41 + 3-pt cyclic 31.30 -> ULR(FY2029) = 8.96%`, `+0.46 pp` above 8.50%; with exact Step 2 `43.39 -> 9.01%`, `+0.51 pp`). `FY2028` stays at `6.73%–6.80%` (`-1.70 pp` below 8.50%). Every defensible rival lands inside each step's graded band (after re-centering Step 2 on exact `47,819.5`, every rigorous spectral estimator lands comfortably near band center).
- **Gate D (No semantic ambiguity / planted-objective clash):** PASS. No conflicting stakeholder objective; `prompt.txt` and `schedule_tvec_ulr_2028.pdf` align on the single statutory ULR ceiling `8.50%` across FY2028–FY2031.
- **Gate E (Prompt unambiguous on decision, units, and deliverables):** PASS. Prompt pins the decision (`first cross its 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, and what drives the annual loss profile`) and the three deliverables (`slide deck`, `workbook`, `Python script`); `schedule_tvec_ulr_2028.pdf` pins every equation, unit, and full-precision rule.
- **Hygiene:** PASS. 11 files across 6 distinct formats (`.pdf`, `.xlsx`, `.sqlite`, `.ndjson`, `.csv`, `.py`); realistic multi-batch/DST/unit mess; consistent timeline (`<= 2028-02-14` cutoff; PDF/XLSX metadata timestamps Feb 5–10, 2028); 3 unlabelled domain-plausible unrelated registers (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, `sa_streetlighting_luminaire_schedule_2028.xlsx`) cleanly outside Schedule Sections 2–3; zero giveaways or authoring disclosures.

---

## Part A: Independent Derivation vs Author Values

All staging was independently audited against raw files and verified to match `torrens_energy_balance_etl.py` (v3.8.1) 100%:
- `mv_fault_events`: 8,192 raw -> 243 diagnostic quarantined, 254 R1/R2 revision pairs (127 superseded + 127 stale rejected -> all resolve to latest `R2 AMENDED`), 1,673 unit conversions (`kWh`/`GJ -> MWh`) -> **7,695** conformed faults, mean `14.485714 MWh/fault`.
- `harmonic_polls`: 9,032 raw -> 265 diagnostic quarantined, 367 late `EXP-2024Q4-R1-BF` stale backfills rejected, 1,481 `kA -> A` conversions -> **8,400** conformed irregular polls (`t in [0.8249, 8387.3020]` hr, mean spacing `0.9985` hr, `dt in [0.380, 1.620]` hr).
- `bess_soc_telemetry`: 29,065 raw -> 1,033 diagnostic quarantined, 384 stale `EXP-2026Q2-R1` DST-fold duplicates rejected (identical values to R2), 6,659 `PCT -> FRAC` conversions, SA autumn DST fold (5 Apr 2026) realigned -> **27,648** rows (48 racks × 576 exact 300s UTC intervals).
- `bess_eis_tests`: 177 raw -> 33 `METER_LAB_BENCH` quarantined, 37 `Ohm -> mOhm` conversions -> **144** verified annual tests (48 racks × 3 years).
- `bess_fy_dispatch`: 24,240 raw -> 1,200 diagnostic quarantined, 4,652 `PCT -> FRAC` conversions, 1 Modbus 16-bit sequence rollover (`65535 -> 0` at FY2031 interval 5,055) unwrapped -> **23,040** rows (4 FYs × 5,760 intervals).

### Deciding Figures Comparison

| Item | Independent Exact Derivation | Author Written Value (Band) | Agreement / Outcome |
|---|---:|---:|---|
| **Main Call (Trigger Year)** | **FY2029** | **FY2029** | **AGREE** |
| Step 1: `mu_0` (faults/fdr-hr) | `0.009084` | `0.009084` | **AGREE** |
| Step 1: `eta` (branching ratio) | **`0.6277`** (`0.627712`) | `0.6277` (`0.6057–0.6497`) | **AGREE** |
| Step 1: `beta` (decay /hr) | `0.4628` (`0.462762`) | `0.4628` | **AGREE** |
| Step 1: Weekly Fano (emp / theo) | `8.17` / `7.22` | `8.17` / `7.22` | **AGREE** |
| Step 1: `E_cascade(FY2028)` | `39.92` GWh/yr | `39.92` GWh/yr | **AGREE** |
| Step 1: `E_cascade(FY2029)` | **`75.79`** GWh/yr | `75.79` (`73.14–78.45`) | **AGREE** |
| Step 1: `E_cascade(FY2030)` | `88.70` GWh/yr | `88.70` GWh/yr | **AGREE** |
| Step 1: `E_cascade(FY2031)` | **`101.68`** GWh/yr | `101.68` (`98.12–105.23`) | **AGREE** |
| Step 2: `E[(dI/dt)^2]` | **`47,819.5`** A²/hr² (`47,812.0` exact modes) | `46,736.8` (`45,101–48,373`) | **MISMATCH (`-2.26%`, Author error: unrefined LS grid; exact value inside current band near top)** |
| Step 2: `R^2` (4-mode / sub-Nyquist) | `0.9825` / `0.7109` | `0.9613` / `0.6972` | **MISMATCH (Author error: off-grid phase drift leaves >2× residual variance)** |
| Step 2: `E_eddy(FY2028)` | `34.28` GWh/yr | `33.51` GWh/yr | **MISMATCH (`-2.26%`, propagates from slew rate)** |
| Step 2: `E_eddy(FY2029)` | `43.39` GWh/yr | `42.41` GWh/yr | **MISMATCH (`-2.26%`, propagates from slew rate)** |
| Step 2: `E_eddy(FY2030)` | **`64.81`** GWh/yr | `63.35` (`61.13–65.56`) | **MISMATCH (`-2.26%`; inside current band near top)** |
| Step 2: `E_eddy(FY2031)` | **`66.79`** GWh/yr | `65.28` (`63.00–67.57`) | **MISMATCH (`-2.26%`; inside current band near top)** |
| Step 3: `alpha` / `beta` / `R^2` | `0.02526` / `2.610` / `0.9988` | `0.02526` / `2.610` / `0.9988` | **AGREE** |
| Step 3: `Delta_R(FY2031)` | **`32.78`** mOhm/yr (`32.7796`) | `32.78` (`28.67–36.89`) | **AGREE** |
| Step 3: `R_int(FY2031)` | `75.71` mOhm (`75.7088`) | `75.71` mOhm | **AGREE** |
| Step 3: `E_bess(FY2028)` | `10.86` GWh/yr | `10.86` GWh/yr | **AGREE** |
| Step 3: `E_bess(FY2029)` | `32.68` GWh/yr | `32.68` GWh/yr | **AGREE** |
| Step 3: `E_bess(FY2030)` | **`75.17`** GWh/yr | `75.17` (`67.72–82.62`) | **AGREE** |
| Step 3: `E_bess(FY2031)` | **`162.52`** GWh/yr | `162.52` (`144.56–180.48`) | **AGREE** |
| Combine: `ULR(FY2028)` | `6.78%` (`-1.72 pp`) | `6.73%` (`-1.77 pp`) | **MISMATCH (`-0.05 pp`, from Step 2)** |
| Combine: `ULR(FY2029)` | **`9.09%`** (`+0.59 pp`) | `9.03%` (`+0.53 pp`) | **MISMATCH (`-0.06 pp`, from Step 2; call identical)** |
| Combine: `ULR(FY2030)` | `10.86%` | `10.80%` | **MISMATCH (`-0.06 pp`, from Step 2)** |
| Combine: `ULR(FY2031)` | `10.98%` | `10.93%` | **MISMATCH (`-0.05 pp`, from Step 2)** |

---

## Part B: Determinism — Fork Battery (24 Rows Run in Code)

Every fork below was executed directly in `python3 -I` scripts in `work/`. Graded band compliance is checked against the author's stated bands (and noted where exact-centered Step 2 bands `46,146–49,493`, `62.55–67.08`, `64.46–69.13` apply).

| # | Fork / Variant | Source | Computed Figure(s) | Leaves Band? | Call (Flips?) | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | **Threshold inequality: `>` vs `>=` 8.50%** | Choice point | `ULR(FY2028)=6.78%`, `FY2029=9.09%` | No | `FY2029` (No) | **Pinned** (Schedule §1.1: `"greater than or equal to 8.50 percent"`); invariant either way. |
| 2 | **ULR denominator un-netted (`E_gross` vs `E_gross - E_cascade`)** | Choice point | `ULR(FY2028..31) = 6.61%, 8.73%, 10.45%, 10.64%` | N/A (ULR) | `FY2029` (No) | **Pinned** (Schedule §3.1: `E_gross_sales(y) - E_cascade(y)` verbatim); call unchanged even un-netted. |
| 3 | **Rounding path (2dp components / 4dp params vs full float64)** | Choice point | 2dp comp: `ULR29=9.09%`; rounded params: `9.03%` | No | `FY2029` (No) | **Pinned** (Schedule §3.2: `"full internal floating-point precision through to final percentage ULR(y)"`). |
| 4 | **Leap year FY2028 (`8,784` hrs vs filed `8,760` hrs)** | Choice point | `ULR(FY2028) = 6.80%` (vs `6.78%`) | No | `FY2029` (No) | **Pinned** (Schedule §§2.1–2.3 and `tvec_fy2028_2031_network_outlook.xlsx` hardcode `8,760` for FY2028–FY2031). |
| 5 | **ETL MV faults uncleaned (keep 243 diag + 254 dup revisions, 8,192 rows)** | Choice point | `eta=0.6465`, `mean=14.677 MWh`, `E29=87.11`, `E31=121.72` | **Yes** (`E29,E31`) | `FY2029` (No) | **Pinned** (Schedule §1.2 excludes diagnostic frames and specifies latest reconciled batch revision). |
| 6 | **ETL MV faults keep R1 / first-arrival instead of R2 latest** | Choice point | `mean_MWh=14.4891` (`+0.02%`) vs `14.4857` | No | `FY2029` (No) | **Pinned** (Schedule §1.2: `"latest reconciled export batch revision"`). |
| 7 | **ETL Harmonic polls: last-arrival wins (367 stale `EXP-2024Q4-R1-BF` overwrite R2)** | Choice point | `R^2=0.8892`, `slew=45,729.9`, `E30=61.98`, `ULR29=8.99%` | No (exits exact band) | `FY2029` (No) | **Pinned** (Schedule §1.2: latest reconciled batch revision governs; `EXP-2024Q4-R1-BF` is older backfill). |
| 8 | **ETL BESS FY2031 dispatch: no 16-bit sequence unwrap (drops 705 post-rollover rows)** | Choice point | `Delta_R(FY2031)=28.76 mOhm`, `E_bess(FY2031)=153.90 GWh` | No (near bottom) | `FY2029` (No) | **Pinned** (Schedule §1.2: `"unwrapped 16-bit sequence transmission governs"`). |
| 9 | **Step 1: Two-exponential sum kernel Hawkes MLE** | Box Valid Route 1 | Unconstrained: `eta=0.6332`, `E29=77.13`, `E31=104.58`; `b>=0.05`: `eta=0.6279`, `E29=75.84`, `E31=101.78` | No | `FY2029` (No) | **Valid route** (all inside Step 1 band; note minor box mismatch `0.6287/76.03/102.19`). |
| 10 | **Step 1: Veen-Schoenberg EM branching deconvolution** | Box Valid Route 2 | `eta=0.6277`, `E29=75.79`, `E31=101.68` | No | `FY2029` (No) | **Valid route** (reproduces box exactly, inside Step 1 band). |
| 11 | **Step 1 Strongest Rival: Feeder-FE (`mu_f` heterogeneous, shared `eta,beta`)** | Rival (you) | `eta=0.6275`, `E29=75.75`, `E31=101.58` (`LRT=12.65`, `df=11`, `p=0.32`) | No | `FY2029` (No) | **Valid route** (inside band; LRT confirms feeders homogeneous). |
| 12 | **Step 1 Rival: Per-feeder 36-param `(mu_f, eta_f, beta_f)` Hawkes MLE** | Rival (you) | Pooled §2.1 plug-in: `mean_eta=0.6259`, `E29=75.04`, `E31=100.32` (`LRT=31.41`, `df=33`, `p=0.55`); convex feeder-sum `E31=105.71` | Plug-in: No; Sum: `E31` (+0.48) | `FY2029` (No) | Plug-in is **inside band**; feeder-by-feeder convex sum violates §2.1 single-`eta` formula and overfits 33 insignificant params (`p=0.55`). |
| 13 | **Step 1 Rival: Power-law / Omori kernel Hawkes MLE** | Rival (you) | `eta=0.6286`, `E29=76.00`, `E31=102.13` (`p=41.5, c=86.2 -> exp`) | No | `FY2029` (No) | **Valid route** (converges to exponential kernel, inside band). |
| 14 | **Step 1 Rival: Binned weekly Fano moment inversion (`W=168h`) / multi-scale Fano NLS** | Rival (you) | `W=168h`: `eta=0.6501`, `E29=81.87`, `E31=115.45`; multi-scale NLS: `eta=0.6495`, `E29=81.70`, `E31=115.05` | **Yes** (`E29,E31`) | `FY2029` (No) | **Ruled out by standard practice:** single-bin inversion depends arbitrarily on `W` (`eta=0.452` at 6h to `0.651` at 336h), discards exact millisecond timestamps, and suffers high finite-bin variance (`SE(Fano)≈0.7`). |
| 15 | **Step 1: Median `MWh_per_fault` (`14.2401`) vs arithmetic mean (`14.4857`)** | Choice point | `E29=74.51`, `E31=99.95`, `ULR29=9.01%` | No | `FY2029` (No) | **Pinned** (Schedule §2.1: `"arithmetic mean ... per confirmed MV fault"`); still inside band either way. |
| 16 | **Step 1 Wrong: Linear scaling (`lam*L_y*phi_y`) & 1-gen 3-hr burst split** | Box Wrong 1a / Notes | Linear: `E29=54.80`, `E31=61.80`, `ULR29=7.88%` (`7.82%` auth); 1-gen: `E29=49.98`, `E31=55.20` | **Yes** | **`FY2030`** (**Flips**) | **Pinned** (Schedule §2.1 geometric cascade `mu_0*L_y/(1 - eta*phi_y)` + §3.2 Fano diagnostic `8.17 vs 1.00`). |
| 17 | **Step 2: Huber-robust, Hann-tapered WLS, Cauchy/L1, CLEAN, Monitor-FE, Per-monitor mean (on refined freqs)** | Box Valid 3–4 / Rivals | `slew = 47,598–47,841 A^2/hr^2`, `E30 = 64.51–64.84`, `E31 = 66.49–66.82` | No | `FY2029` (No) | **Valid routes** (all 9 continuous-time spectral estimators cluster within `±0.25%` around `47,819.5` and stay inside band). |
| 18 | **Step 2 Rival: Marginal 1-at-a-time Lomb-Scargle amplitude squaring (non-simultaneous)** | Rival (you) | `slew = 50,514.5` (`LS*Var = 50,595.7`), `E30 = 68.47` | **Yes** | `FY2029` (No) | **Ruled out by conservation (§3.2):** non-orthogonal irregular basis double-counts variance (`sum R^2_k = 1.0006 > 1.0`, negative implied noise variance). |
| 19 | **Step 2 Wrong: 1-hr linear FFT / 30-min cubic spline deriv / shortest-gap FD / sub-Nyquist `<0.5` only** | Box Wrong 1b / Notes | `E30 = 0.69`, `1.53`, `6.16`, `0.11 GWh`; 30m spline `ULR29 = 6.82%` | **Yes** | **`FY2031`** (**Flips**) | **Pinned** (Schedule §2.2 continuous-time `E[(dI/dt)^2]` + §3.2 spectral diagnostics: `R^2` jumps `0.7109 -> 0.9825` when super-Nyquist `1.415, 2.685` cyc/hr modes included). |
| 20 | **Step 3: Log-log OLS (± bias corr), 3-pt cyclic/non-cyclic Rainflow, double-period 4-pt, 144-row panel, Huber/WNLS, calendar intercept** | Box Valid 5–6 / Rivals | `Delta_R(FY2031) = 30.69–32.83 mOhm`, `E30 = 71.35–75.26`, `E31 = 153.35–162.73` | No | `FY2029` (No) | **Valid routes** (all 10 Rainflow variants sit cleanly inside Step 3 bands `28.67–36.89`, `67.72–82.62`, `144.56–180.48`). |
| 21 | **Step 3 Strongest Rival: Non-power-law Rainflow laws (`a2*r^2+a3*r^3` poly; `a*(exp(b*r)-1)` exp) & temp/SoC covariates** | Rival (you) | Poly (`R^2=0.9989`): `dR31=33.10`, `E31=163.46`; Exp (`R^2=0.9850`): `dR31=35.41`, `E31=168.66`; Temp `F=0.06` | No | `FY2029` (No) | **Valid routes** (historical range `[0, 0.856]` covers forecast `[0, 0.806]`; even non-power-law Rainflow stays inside Step 3 bands!). |
| 22 | **Step 3: Mid-year average `R_int` vs single-year reset `R_0 + Delta_R(y)`** | Choice point | Mid-yr: `E_bess(FY30/31)=56.49/127.34`, `ULR29=8.56%`; Reset: `43.50/77.88`, `ULR29=8.68%` | **Yes** (`E30,E31`) | `FY2029` (No) | **Pinned** (Schedule §2.3 verbatim: `"end-of-year fleet resistance accumulates as R_int(y) = R_0 + sum_{tau <= y} Delta_R(tau)"`). |
| 23 | **Step 3 Wrong: Daily max-min DoD, Linear EFC, Local turning-point swings** | Box Wrong 2 / Notes | Max-min (`R^2=0.3996`): `dR31=8.07`, `E31=64.33`, `ULR29=8.53%` (exact S2) / `8.47%` (auth S2); EFC (`R^2=0.4069`): `E31=94.19`; Local TP (`R^2=0.6515`): `E31=104.06` | **Yes** | `FY2029` under exact S2 (`FY2030` only under author's biased S2) | **Pinned** (Schedule §3.2 48-rack EIS archive reconciliation: `R^2 = 0.3996 / 0.4069 / 0.6515` vs `0.9988` under ASTM E1049 closed-loop hysteresis counting). |
| 24 | **Unrelated utility registers (`sa_relay_protection_calibration_2027.csv`, `co_op_battery_inverter_warranty_2027.csv`, `sa_streetlighting_luminaire_schedule_2028.xlsx`)** | Pack distractors | Zero mathematical inputs to Schedule §§2–3 equations | No | `FY2029` (No) | **Pinned** (outside Schedule TVEC-ULR-2028 statutory loss terms). |

---

## Box Verification, Shortcut Verification & Seeds

1. **Valid Routes in `Alternative Answers / Paths` (all 6 executed in code):**
   - Route 1 (2-exp Hawkes MLE): Unconstrained global MLE gives `eta = 0.6332`, `FY2029 = 77.13 GWh`, `FY2031 = 104.58 GWh` (bounded `b >= 0.05`: `0.6279 / 75.84 / 101.78`); author wrote `0.6287 / 76.03 / 102.19`. All inside band, all call `FY2029`.
   - Route 2 (Veen-Schoenberg EM): Recomputed `eta = 0.627711`, `FY2029 = 75.7921 GWh`, `FY2031 = 101.6751 GWh` — **exact match** to author `0.6277 / 75.79`, inside band, calls `FY2029`.
   - Route 3 (Huber-robust harmonic regression): On refined exact frequencies gives `47,749.0 A^2/hr^2`, `FY2030 = 64.72 GWh` (vs author `46,742.2 / 63.35` on unrefined grid). Inside band, calls `FY2029`.
   - Route 4 (Hann-tapered harmonic fit): On refined exact frequencies gives `47,749.6 A^2/hr^2`, `FY2030 = 64.72 GWh` (vs author `47,536.8 / 64.43` on unrefined grid). Inside band, calls `FY2029`.
   - Route 5 (Log-log OLS + lognormal bias correction on 4-pt Rainflow): Recomputed `Delta_R(FY2031) = 32.4915 mOhm`, `E_bess(FY2031) = 161.3546 GWh` (Duan/ddof=0) / `161.3557` (ddof=2) — **exact match** to author `32.49 / 161.35`, inside band, calls `FY2029`.
   - Route 6 (ASTM E1049 3-pt cyclic-reordered Rainflow NLS): Recomputed `Delta_R(FY2031) = 30.6877 mOhm`, `E_bess(FY2031) = 153.3450 GWh` — **exact match** to author `30.69 / 153.35`, inside band, calls `FY2029`.
2. **Wrong Approaches & Step-by-Step Hurried Shortcuts (all recomputed in code):**
   - Step 1 linear fault scaling (`lam*L_y*phi_y`): `54.8049` (FY2029), `61.7976` (FY2031) — **exact match** (`54.80`, `61.80`). Pin valid (Schedule §2.1 & Fano `8.17`).
   - Step 1 single-generation 3-hr burst split: `49.9775` (FY2029), `55.1996` (FY2031) — **exact match** (`49.98`, `55.20`). Pin valid.
   - Step 2 1-hr linear interp + FFT: `0.6904` GWh in FY2030 — **exact match** (`0.69`). Pin valid.
   - Step 2 30-min cubic spline analytical derivative: `1.5318` GWh in FY2030 — **exact match** (`1.53`). Pin valid.
   - Step 2 shortest-gap finite differences (`dt <= 0.50h` / bottom 10%): `6.1561` GWh in FY2030 — **exact match** (`6.16`). Pin valid.
   - Step 3 daily max-min DoD: `R^2 = 0.399634`, `E_bess(FY2031) = 64.3253` — **exact match** (`0.3996`, `64.33`). Pin valid (`R^2 = 0.3996 vs 0.9988`), **but** the trigger-flip claim (`8.47% -> FY2030`) fails under exact Step 2 (`8.53% -> FY2029`).
   - Step 3 linear EFC (origin): `R^2 = 0.406903` — **exact match** (`0.4069`). Pin valid.
   - Step 3 local peak-to-valley turning points: `R^2 = 0.651467`, `E_bess(FY2031) = 104.0617` — **exact match** (`0.6515`, `104.06`). Pin valid.
   - Combine all-three-shortcuts ULR: `4.50%, 5.08%, 5.06%, 4.53%` (`NO_REOPENER`) — **exact match** (`4.50% to 5.08%`).
3. **Randomness & Seeds:** No step uses random sampling, Monte Carlo, or bootstrap. Multi-start deterministic optimization tests across 3 random initializations (`seed = 1, 42, 999`) for Step 1 Hawkes MLE (`mu = 0.00908412, eta = 0.6277122, beta = 0.4627623`) and Step 3 Rainflow NLS (`alpha = 0.02525710, beta = 2.61001931`) converge identically to 7–8 significant digits.

## Prompt-Instruction Replay & Population as Named

- Prompt: `"When will Torrens Valley Energy Co-operative Ltd first cross its 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, and what drives the annual loss profile? The statutory filing needs a short slide deck covering the trigger year and annual loss breakdown. Network finance will trace the FY2028 to FY2031 projections in a workbook, while engineering needs a Python script that rebuilds the figures from the operating records."`
- Literal replay: Evaluating the named entity (`Torrens Valley Energy Co-operative Ltd`), named metric (`ULR` under `schedule_tvec_ulr_2028.pdf`), named threshold (`8.50%`), and named window (`FY2028 to FY2031`) across the conformed operating records forces `FY2029` (`9.09%`, `+0.59 pp` margin; `FY2028 = 6.78%`), with zero departure between literal reading and the golden call.

---

## Fix (Exact Answer-Block Edits Only — `FIX_NOW`)

- **Fix location:** `solution` (`submission.md` only; also regenerate golden deliverables if they embed `46,736.8`). Do **not** edit `prompt.txt` or `target.zip`.
- **Exact changes in `submission.md`:**
  1. **Update Step 2 exact continuous-time MLE figures & re-center Step 2 bands (`±3.5%` around exact MLE):**
     - Continuous-time mean-square current slew rate `E[(dI/dt)^2]`: `46,736.8` -> **`47,819.5 A^2/hr^2`** (band **`46,146 to 49,493 A^2/hr^2`**, which cleanly centers the exact MLE and admits every valid continuous-time estimator from 4×-Rayleigh `46,293` through per-monitor mean `47,841`).
     - Annual `E_eddy`: `33.51 / 42.41 / 63.35 / 65.28` -> **`34.28` (FY2028), `43.39` (FY2029), `64.81` (FY2030, band `62.55 to 67.08 GWh/yr`), and `66.79` (FY2031, band `64.46 to 69.13 GWh/yr`)**.
     - `R^2` in Step 2 sub-step 3: `0.9613` (vs `0.6972`) -> **`0.9825` (vs `0.7109` below 0.50 cyc/hr)**, and add one sentence specifying continuous sub-grid frequency refinement (e.g., variable-projection NLS / fine local Lomb-Scargle zoom to `[0.0416666, 0.0833331, 1.4150000, 2.6849992]` cyc/hr) so Step 2 rebuilds cleanly on its own.
  2. **Update Combine annual ULR figures (propagating exact Step 2):**
     - `6.73% (-1.77 pp), 9.03% (+0.53 pp), 10.80%, 10.93%` -> **`6.78% (-1.72 pp) in FY2028, 9.09% (+0.59 pp) in FY2029, 10.86% in FY2030, and 10.98% in FY2031`**.
  3. **Correct Combine step 3 & Alternatives Box Wrong Approach 2 single-loss claims:**
     - Replace `"even losing any single physical mechanism alone pushes FY2029 ULR below 8.50% (7.82%, 6.82%, or 8.47%) and reverses the trigger year"` with the exact recomputed facts: losing Step 1 alone (`54.80 GWh`) drops FY2029 ULR to **`7.88%`** (shifting trigger to `FY2030`); losing Step 2 alone (`1.03 GWh` in FY2029 / `1.53 GWh` in FY2030) drops FY2029 ULR to **`6.82%`** (shifting trigger to `FY2031`); losing Step 3 alone to daily max-min DoD (`22.18 GWh` in FY2029, `64.33 GWh` in FY2031) lowers FY2029 ULR to **`8.53%`** (margin collapses from `+0.59 pp` to `+0.03 pp` while collapsing FY2030–FY2031 BESS ohmic loss by 49%–60% and failing the 48-rack EIS diagnostic `R^2 = 0.3996 vs 0.9988`). Remove `"pulling FY2029 ULR to 8.47% and shifting the trigger to FY2030"` from Box Wrong Approach 2.
  4. **Update Alternatives Box Valid Routes 1, 3, and 4:**
     - Valid Route 1 (2-exp Hawkes MLE): update to unconstrained global MLE **`eta = 0.6332`, `FY2029 = 77.13 GWh`, `FY2031 = 104.58 GWh`** (or state bounded `b >= 0.05`: `0.6279 / 75.84 / 101.78`).
     - Valid Route 3 (Huber-robust harmonic fit on refined modes): update to **`47,749.0 A^2/hr^2`**, **`FY2030 E_eddy = 64.72 GWh`**.
     - Valid Route 4 (Hann-tapered WLS harmonic fit on refined modes): update to **`47,749.6 A^2/hr^2`**, **`FY2030 E_eddy = 64.72 GWh`**.
