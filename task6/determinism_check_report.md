# Determinism Check Report (Holistic Audit v6, Determinism Mode) -- task6 (Architecture 18)

- **Task:** `task6` (`Schelde Procesinstallaties NV`, Flanders, Belgium, EUR, plan year 2027, as-of `2026-12-31`)
- **Audit Mode:** Holistic Audit v6 -- Pre-Platform Determinism Mode (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`)
- **Audit Date:** `2026-12-13`
- **Audit Staging:** `/tmp/task6_v18_det/` via `holistic.py task6 --mode determinism` (fresh unzip of `target.zip`, zero shared generator code, isolated `python3 -I` verification script)
- **Manifest MD5s:**
  - `prompt.txt`: `03b9a8596dce4865dd342659b9647688` (496 bytes, `prompt_rewritten: false`)
  - `target.zip`: `efd1fce97c62b3319f7a619cdd83f8aa` (11 input files)
  - `submission.md`: `7bd430a72661c5ce94486a76a43dc37d`
- **Verdict:** **DETERMINISTIC -- APPROVE**
- **Decision Reproduces:** `yes`
- **Correctness:** `passed` (0 mismatches across 100% of audited archive counts, 12 component figures, 4 exposure figures, 12 bands, 6 valid routes, 2 wrong approaches, and all diagnostic closure checks)
- **Determinism:** `pinned` (0 unpinned forks across all substantive methodological, operational, and numerical choices; 0 flips across 13x14x13 aligned valid variants and 5 independent seeds)
- **Giveaways / Leaks:** `none`
- **Must-Fix:** `None`

---

## Step 0: Freshness, Input Inventory, and Contract Check

Unzipped `target.zip` (`efd1fce97c62b3319f7a619cdd83f8aa`) cleanly into `/tmp/task6_v18_det/inputs/` (11 files across 4 categories: database, document, spreadsheet, structured). Verified every file independently against `prompt.txt` and `SP_Covenant_2027_Specification.pdf`:

1. `SP_Covenant_2027_Specification.pdf` (2 pages): pins `N = 2,500` active skids, `C_event = EUR 112,000` (`EUR 280.0M` scale), annualized covenant ceiling `EUR 2.40M` tested on unrounded `E_q >= 2.40`, multiplicative formula `E_q = 280.0 * lambda_q(T_PM,q) * p_vuln,q * p_surge,q`, strict thresholds `> 68.0 MPa` (Section 2.1) and `> 27.0 K` (Section 2.3), steady-state cyclic preventive replacement averaged equally across the 2,500 active skids (Section 2.2), FW-3.2 tenth-unit and GEN-1 `+273.15` conformance plus blank/zero `active_load_mw` outage exclusion (Section 1.3), archive freeze `2026-12-31` and exclusion of the three commercial/licensing records (Section 1.2), and Empirical Consistency Criterion (Section 3.2). Zero method giveaways or banned terminology appear anywhere in the document.
2. `engineering_operations_circular_dec2026.docx`: brief internal memo confirming archive freeze (`2026-12-31`), FW-3.2 rollout across all four Belgian sites from `2026-07-01`, and legacy GEN-1 logger history. Zero method hints, zero golden figures, zero contradictions with `SP_Covenant_2027_Specification.pdf`.
3. `metrology_and_skid_register.sqlite`: `certification_bench` (`3,184` paired destructive tests), `skid_register` (`2,500` active skids: Antwerp `742`, Ghent `681`, Leuven `563`, Mechelen `514`), `sensor_firmware_revisions` (`FW-3.2` divisor `10.0`, `GEN-1` offset `+273.15`).
4. `field_inline_sensor_inspections_2026.csv`: `40,158` pre-campaign rows (`2027-Q1: 9,842`, `2027-Q2: 10,217`, `2027-Q3: 9,935`, `2027-Q4: 10,164`), of which `20,214` carry `FW-3.2`.
5. `seal_replacement_lifecycle_2022_2026.csv`: `16,292` spells across `2,500` active skids (`13,792` unplanned failures, `2,500` right-censored at `2026-12-31`, `2,071` skids with `>= 2` failures).
6. `ambient_circulation_baseline_2023_2026.tsv`: `29,925` idle circulation baseline rows (`Q1: 7,418`, `Q2: 7,634`, `Q3: 7,291`, `Q4: 7,582`) recording `intake_water_celsius` and `idle_delta_t_k`.
7. `active_thermal_telemetry_2023_2026.csv`: `41,143` raw rows; excluding `947` scheduled maintenance-outage rows (`active_load_mw` blank or `<= 0`) yields `40,196` active operating hours (`Q1: 9,914`, `Q2: 10,328`, `Q3: 9,765`, `Q4: 10,189`), of which `12,194` carry `GEN-1` `+273.15 K`.
8. `covenant_2027_schedule.json`: ratified 2027 schedule (`T_PM_days`: `720`, `480`, `165`, `110` for `2027-Q1..Q4`).
9. Distractors (`flanders_alloy_supplier_certificates.json`, `operator_pressure_vessel_certifications.xlsx`, `antwerp_port_cryogenic_tariff_bulletin.txt`): unlabelled, realistic commercial/regulatory records cleanly excluded by SP-COV-2027 Section 1.2; deleting them leaves every figure invariant to `1e-12`.

---

## Part A: Independent Answer-Key Reproduction (`python3 -I`)

An independent isolated script (`/tmp/task6_v18_det/work/audit_verify.py`, run with `python3 -I` against `/tmp/task6_v18_det/inputs/` only) recomputed every golden figure, valid alternative route, shortcut route, and diagnostic check from scratch. Every number matched `submission.md` to **0.000 drift**:

### Primary Golden Figures & Covenant Exposure

| Quarter | Step 1 `p_vuln,q` (>68.0 MPa) | Step 1 Band | Step 2 `lambda_q` (fail/skid-yr) | Step 2 Band | Step 3 `p_surge,q` (>27.0 K) | Step 3 Band | Exposure `E_q` (EUR M) | Status (`>= 2.40M`) |
|---|---|---|---|---|---|---|---|---|
| `2027-Q1` | `6.79%` (recomp `6.79%`) | `6.58% - 7.21%` | `1.124` (recomp `1.124`) | `1.089 - 1.158` | `5.24%` (recomp `5.24%`) | `4.63% - 5.40%` | `1.119` (recomp `1.119`) | Compliant (`-1.281M`) |
| `2027-Q2` | `11.67%` (recomp `11.67%`) | `11.32% - 12.03%` | `1.047` (recomp `1.047`) | `1.016 - 1.079` | `5.73%` (recomp `5.73%`) | `5.41% - 5.90%` | `1.960` (recomp `1.960`) | Compliant (`-0.440M`) |
| `2027-Q3` | `18.89%` (recomp `18.89%`) | `18.31% - 19.77%` | `0.535` (recomp `0.535`) | `0.519 - 0.552` | `6.13%` (recomp `6.13%`) | `5.78% - 6.32%` | `1.735` (recomp `1.735`) | Compliant (`-0.665M`) |
| `2027-Q4` | `83.10%` (recomp `83.10%`) | `80.61% - 85.60%` | `0.327` (recomp `0.327`) | `0.317 - 0.340` | `5.07%` (recomp `5.07%`) | `4.82% - 5.22%` | `3.859` (recomp `3.859`) | **BREACH (`+1.459M`)** |

- **Primary Call Reproduced:** First and sole breach in **`2027-Q4`** (`standby_cover_quarters = ["2027-Q4"]`).
- **Valid Alternative Routes Reproduced (0.000 drift, all inside stated bands, all calling `["2027-Q4"]`):**
  - Step 1 Joint 2D Gaussian MLE: `6.78%, 11.67%, 18.88%, 83.11%`
  - Step 1 2-component GMM EM: `7.17%, 11.91%, 19.36%, 82.69%`
  - Step 2 Empirical-Bayes per-skid posterior: `1.124, 1.047, 0.535, 0.327`
  - Step 2 5-point Heckman-Singer NPMLE: `1.117, 1.040, 0.532, 0.328`
  - Step 3 Shifted-Weibull FFT convolution MLE: `5.20%, 5.81%, 6.20%, 5.13%`
  - Step 3 3-cumulant MoM Gamma deconvolution: `5.24%, 5.67%, 5.79%, 5.17%`
- **Shortcut / Wrong Routes Reproduced (0.000 drift):**
  - Step 1 Discriminative Quadratic Logit: `24.07%, 26.74%, 31.54%, 57.76%` (`S1_only` `E_q = 3.969, 4.490, 2.897, 2.682` -> all 4 quarters breach)
  - Step 1 Algebraic GLS Plug-In: `21.23%, 25.58%, 32.31%, 68.51%`
  - Step 2 Pooled Marginal Burr XII: `1.171, 1.175, 0.803, 0.534` (`S2_only` `E_q = 1.166, 2.199, 2.602, 6.294` -> Q3+Q4 breach)
  - Step 2 First-Spell Burr XII: `0.737, 0.745, 0.464, 0.294`; Homogeneous Weibull: `1.093, 1.044, 0.852, 0.776`
  - Step 3 Conditional Background Mean Subtraction: `8.50%, 9.42%, 9.98%, 8.09%` (`S3_only` `E_q = 1.816, 3.226, 2.826, 6.159` -> Q2+Q3+Q4 breach)
  - Step 3 Gaussian Variance Deconvolution: `2.60%, 3.35%, 3.19%, 2.51%` (`S3_gauss` `E_q = 0.556, 1.146, 0.904, 1.913` -> zero breach)
  - Reflex Route (`QLogit + PoolBurr + MeanSub`): `E_q = 6.709, 8.289, 7.078, 6.982` (all 4 quarters breach)
  - Calibrated Route (`OLS + FirstBurr + Gauss`): `E_q = 1.304, 1.882, 1.317, 1.189` (zero quarters breach)
- **Diagnostic Closure Reproduced:**
  - Step 1 2D push-forward error: `0.182` golden vs `2.067` logit / `2.103` OLS / `2.787` algebraic inverse.
  - Step 2 within-skid consecutive-failure Spearman rank correlation (`n = 2,071` skids): observed `0.520`, golden shared-frailty `0.546` (5-seed check `99901..99905`: `[0.546, 0.538, 0.541, 0.534, 0.536]`), non-frailty `0.014`.
  - Step 3 active residual skewness: observed mean `-0.101`, shifted-Gamma convolution `-0.120`, Gaussian deconvolution `-0.487` (`dNLL = +307.9` to `+395.6` per season).

---

## Part B: Determinism & Pinning Gates (A through E)

- **Gate A (Prompt-Contract Alignment):** `PASS`. `prompt.txt` asks cleanly when in 2027 projected annualized severe-breach exposure first crosses EUR 2.40M and which quarters need external standby cover, plus quarterly forecasts, risk drivers, checks, sensitivity ranges, JSON, and Excel workbook. Every threshold, population, formula, and deliverable is pinned in `SP_Covenant_2027_Specification.pdf` and `covenant_2027_schedule.json`.
- **Gate B (Adversarial Fork Analysis):** `PASS`. Every plausible alternative interpretation or numerical choice was tested directly in isolated code:

| Fork ID | Alternative Choice Tested | Result (`Q1 / Q2 / Q3 / Q4`) | Call | Verdict |
|---|---|---|---|---|
| `F1` | Step 1 Joint 2D Gaussian MLE vs GLS Normal Deconvolution | `6.78 / 11.67 / 18.88 / 83.11%` | `["2027-Q4"]` | In band, 0 flip |
| `F2` | Step 1 2-component & 3-component GMM EM vs Normal Deconvolution | `7.17 / 11.91 / 19.36 / 82.69%` (2-comp) | `["2027-Q4"]` | In band, 0 flip |
| `F3` | Step 1 Huber-1.5/2.0, quad/cubic wall, bench-year FE, wall-stratified, skew-normal | All 13 variants inside bands | `["2027-Q4"]` | In band, 0 flip |
| `F4` | Step 2 exact all-2,500-skid integration (no 25-quantile `load_stress_index` compression) | `1.109 / 1.033 / 0.522 / 0.318` (`E_q: 1.105 / 1.933 / 1.694 / 3.743`) | `["2027-Q4"]` | **In band**, 0 flip |
| `F5` | Step 2 Empirical-Bayes posterior, unadjusted Gamma-Weibull, 4/5/6/7-pt Heckman-Singer NPMLE, 2022-25 sub-window, quad/stratified load | All 14 variants inside bands | `["2027-Q4"]` | In band, 0 flip |
| `F6` | Step 2 Spearman diagnostic across 5 independent RNG seeds (`99901..99905`) | `[0.546, 0.538, 0.541, 0.534, 0.536]` vs `0.520` obs | `["2027-Q4"]` | Stable, 0 flip |
| `F7` | Step 3 Shifted Weibull, LogNormal, Inverse-Gaussian, 3-cumulant MoM, Richardson-Lucy NPMLE, quad/cubic/spline temperature, fine/coarse grid | All 13 variants inside bands | `["2027-Q4"]` | In band, 0 flip |
| `F8` | Step 3 including the `947` blank/zero-load outage rows (violates Section 1.3) | `E_q: 1.085 / 1.929 / 1.700 / 3.767` | `["2027-Q4"]` | Ruled out by §1.3 & 0 flip |
| `F9` | Simultaneous upper/lower band envelopes (`13 x 14 x 13` honest Cartesian) | Q1 `1.004-1.187M`, Q2 `1.883-2.007M`, Q3 `1.635-1.812M`, Q4 `3.687-4.025M` | `["2027-Q4"]` | Min margin `EUR 0.393M`, 0 flip |
| `F10` | Step 1 discriminative bench regression (`QLogit`, `OLS`), Step 2 marginal Burr XII / hom. Weibull, Step 3 background mean subtraction / Gaussian deconv | Flip call (`Q1-Q4`, `Q3-Q4`, `Q2-Q4`, or `[]`) | Flips | **Explicitly ruled out** by SP-COV-2027 §2.1-2.3 + §3.2 observable archive closure checks (3.3x-18.5x separation) |

- **Gate C (Support & Extrapolation):** `PASS`. Every Step 1 field campaign lies 100% inside the `certification_bench` support `[16.0, 108.0] MPa`. Step 2 intervals (`720, 480, 165, 110` days) lie strictly inside the observed 1,825-day recurrent spell horizon. Step 3 seasonal cooling-water temperatures in `active_thermal_telemetry_2023_2026.csv` and `ambient_circulation_baseline_2023_2026.tsv` share identical seasonal support.
- **Gate D (Independent-Steps Separation & No Double Grading):** `PASS`. Step 1, Step 2, and Step 3 draw from completely disjoint operational files and independent mathematical structures; Combine grades only the final covenant recommendation (`15 pts`), with zero cross-step carry-forward.
- **Gate E (Deliverables & Reconciliation):** `PASS`. `schelde_2027_covenant_forecast.json` and `schelde_2027_distribution_workbook.xlsx` match `submission.md` exactly; LibreOffice Calc recalculation produces 0 formula errors; visual inspection of all 7 landscape tabs confirms clean presentation.

---

## Final Disposition

- **Verdict:** `DETERMINISTIC -- APPROVE`
- **Must-Fix Items:** None. Ready to advance to Stage 5 (`READY`) and platform evaluation.
