# Holistic Audit v6 (Determinism Mode, Pass 2) - task22

In-house replay of the platform's Holistic Audit v6 in `determinism` mode (Pass 2, after Stage-4 polish), 2026-12-12; `prompt.txt` `ae6417d89c9cab376c42cf5fbaf1c8f9`, `target.zip` `a302952d00c5cf09d17bf2d7fe5d6f0b`, `submission.md` `5a55aa5d2688b2154ac0f7a93e87653d`; workspace `/tmp/holistic-task22-determinism-2n8b40rf` (16 input files, strict isolation enforced, all code executed under `python3 -I` in `work/`).

## Summary Verdict

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: `26` (5 E1 + 5 E2 + 5 E3 + 5 Net VoLL + 5 call-off flags + 1 total standby commitment)
- **mismatches**: `0`
- **decision_reproduces**: `true`
- **determinism**: `pinned`
- **unpinned_forks**: `0`
- **giveaways**: `none`
- **Fix**: `none` (all 26 deciding figures, 15 admissible bands, 5 valid routes, 2 wrong-approach blocks, and Step-by-Step diagnostics reproduce cleanly; three optional non-blocking wording notes are recorded under Improve)

---

## Step 0: Pre-Flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions (with all 15 point estimates and 15 admissible bands), Step-by-Step Solution (labelled Independent step 1, Independent step 2, Independent step 3, Combine), and Alternatives box (5 valid routes + 2 wrong-approach blocks) are complete with computed values.
2. **Inputs belong to this task**: PASS. All 16 shipped files match Caledonian Grid Transmission Ltd (Scotland), core Winter 2027/28 operating periods `P08_Nov` through `P12_Mar` (1 November 2027 to 19 March 2028, 140 days), as-of date 10 May 2027, archive close 4 April 2027, GBP 17,000/MWh VoLL, and GBP 12.00M per-period option fee. Two operational records (`substation_ester_oil_inventory.xlsx` and `helicopter_line_patrol_log_fy26_fy27.csv`) carry no unserved-energy outcomes (verified distractor correlations with circuit thermal EUE: `r = -0.0383` for patrol count, `r = -0.0557` for IR hotspots).
3. **Gate B file-structure & vocabulary check**: PASS. Full PyMuPDF text and table extraction on `caledonian_winter28_adequacy_brief.pdf` (2 pages, Table 1 extracted cleanly) and openpyxl/pandas inspection of all 3 sheets of `substation_ester_oil_inventory.xlsx` confirm every decisive rule, threshold, date, and vocabulary term in Final Recommendation (`synchronous-condenser`, `call-off`, `P08_Nov` to `P12_Mar`, `uncontracted`, `thermal-overload`, `VoLL`, `transfer plan`, `forced-outage`, `Met Office`, `ALS/FR`, `reliability relief`, `transmission and distribution interface`, `12.00`, `17,000`, `Caledonian Grid`, `standby`) is grounded directly in `prompt.txt`, `caledonian_winter28_adequacy_brief.pdf`, and the CSV schemas.

---

## Part A: Solution Correctness

### A.1 Independent Derivation vs Author Figures (26 Deciding Figures)

Every figure was derived independently in Python from the 16 shipped files and the governing rules in `prompt.txt` and `caledonian_winter28_adequacy_brief.pdf` before comparing against `submission.md`.

| # | Stream / Item | Period | Independently Derived | Author Value | Admissible Band (Width) | Status |
|---|---|---|---|---|---|---|
| 1 | E1 Corridor Thermal VoLL (GBP M) | P08_Nov | 6.646 (6.6458) | 6.646 | 6.440 to 6.852 (+-3.10%) | AGREE |
| 2 | E1 Corridor Thermal VoLL (GBP M) | P09_Dec | 3.465 (3.4646) | 3.465 | 3.357 to 3.572 (+-3.10%) | AGREE |
| 3 | E1 Corridor Thermal VoLL (GBP M) | P10_Jan | 7.512 (7.5117) | 7.512 | 7.277 to 7.745 (+-3.11%) | AGREE |
| 4 | E1 Corridor Thermal VoLL (GBP M) | P11_Feb | 3.500 (3.4998) | 3.500 | 3.391 to 3.608 (+-3.10%) | AGREE |
| 5 | E1 Corridor Thermal VoLL (GBP M) | P12_Mar | 7.316 (7.3156) | 7.316 | 7.089 to 7.542 (+-3.10%) | AGREE |
| 6 | E2 Non-Corridor Normal VoLL (GBP M) | P08_Nov | 10.749 (10.7488) | 10.749 | 10.416 to 11.082 (+-3.10%) | AGREE |
| 7 | E2 Non-Corridor Normal VoLL (GBP M) | P09_Dec | 7.948 (7.9479) | 7.948 | 7.702 to 8.194 (+-3.10%) | AGREE |
| 8 | E2 Non-Corridor Normal VoLL (GBP M) | P10_Jan | 9.475 (9.4751) | 9.475 | 9.181 to 9.769 (+-3.10%) | AGREE |
| 9 | E2 Non-Corridor Normal VoLL (GBP M) | P11_Feb | 5.446 (5.4462) | 5.446 | 5.277 to 5.615 (+-3.10%) | AGREE |
| 10 | E2 Non-Corridor Normal VoLL (GBP M) | P12_Mar | 9.545 (9.5448) | 9.545 | 9.249 to 9.841 (+-3.10%) | AGREE |
| 11 | E3 Net ALS/FR Relief (GBP M) | P08_Nov | 1.438 (1.4382) | 1.438 | 1.331 to 1.563 (-7.44%/+8.69%) | AGREE |
| 12 | E3 Net ALS/FR Relief (GBP M) | P09_Dec | 2.214 (2.2141) | 2.214 | 2.146 to 2.283 (-3.07%/+3.12%) | AGREE |
| 13 | E3 Net ALS/FR Relief (GBP M) | P10_Jan | 1.580 (1.5804) | 1.580 | 1.464 to 1.713 (-7.34%/+8.42%) | AGREE |
| 14 | E3 Net ALS/FR Relief (GBP M) | P11_Feb | 2.485 (2.4851) | 2.485 | 2.402 to 2.573 (-3.34%/+3.54%) | AGREE |
| 15 | E3 Net ALS/FR Relief (GBP M) | P12_Mar | 1.365 (1.3651) | 1.365 | 1.257 to 1.495 (-7.91%/+9.52%) | AGREE |
| 16 | Net VoLL = E1 + E2 - E3 (GBP M) | P08_Nov | 15.96 (15.9564) | 15.96 | margin +3.96 vs 12.00 | AGREE |
| 17 | Net VoLL = E1 + E2 - E3 (GBP M) | P09_Dec | 9.20 (9.1985) | 9.20 | margin -2.80 vs 12.00 | AGREE |
| 18 | Net VoLL = E1 + E2 - E3 (GBP M) | P10_Jan | 15.41 (15.4064) | 15.41 | margin +3.41 vs 12.00 | AGREE |
| 19 | Net VoLL = E1 + E2 - E3 (GBP M) | P11_Feb | 6.46 (6.4609) | 6.46 | margin -5.54 vs 12.00 | AGREE |
| 20 | Net VoLL = E1 + E2 - E3 (GBP M) | P12_Mar | 15.50 (15.4953) | 15.50 | margin +3.50 vs 12.00 | AGREE |
| 21 | Call-Off Flag (>= GBP 12.00M) | P08_Nov | EXERCISE | EXERCISE | forced | AGREE |
| 22 | Call-Off Flag (>= GBP 12.00M) | P09_Dec | NO_EXERCISE | NO_EXERCISE | forced | AGREE |
| 23 | Call-Off Flag (>= GBP 12.00M) | P10_Jan | EXERCISE | EXERCISE | forced | AGREE |
| 24 | Call-Off Flag (>= GBP 12.00M) | P11_Feb | NO_EXERCISE | NO_EXERCISE | forced | AGREE |
| 25 | Call-Off Flag (>= GBP 12.00M) | P12_Mar | EXERCISE | EXERCISE | forced | AGREE |
| 26 | Total Standby Commitment (GBP M) | Winter | 36.00 | 36.00 | 3 x 12.00 | AGREE |

All 26 deciding figures agree with zero mismatches (`0/26`). All 15 admissible bands meet or exceed the +-3% minimum rule for modelled figures (`>= +-3.07%` everywhere, widened to `-7.34%..+9.52%` on high-wind E3 periods to cover all defensible interface estimators).

### A.2 Internal Consistency & Step-by-Step Diagnostics Verification

Every figure agrees across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine. Both full float64 precision (`15.9564, 9.1985, 15.4064, 6.4609, 15.4953`) and summing rounded 3-decimal stream figures (`15.957, 9.199, 15.407, 6.461, 15.496`) round identically to `15.96, 9.20, 15.41, 6.46, 15.50 GBP M`.

Every cleaning count, diagnostic, shortcut claim, and pairs-profile figure in Step-by-Step was recomputed in code:

- **Step 1 (E1)**:
  - Cleaning: 420 circuits; `corridor_outages` 8,580 -> 8,400 ACTIVE unique rows; `hv_bus_scada` 34,250 -> 33,600 ACTIVE unique rows (80 winter weeks); outlook 2,100 rows. Exact.
  - Fleet split: 210 net-importing circuits (`mean r_c = +0.5365` -> `+0.537`), 210 net-exporting circuits (`mean r_c = -0.5277` -> `-0.528`). Exact.
  - Unconditional historical period means: `P08_Nov 5.338, P09_Dec 5.319, P10_Jan 5.331, P11_Feb 5.316, P12_Mar 5.350` (`5.316 to 5.350 GBP M`). Exact.
  - Pooled flow-blind shift slope `t = -0.8901` (`-0.89`). Conformed `r_c * transfer_shift` slope `4.6922` (`4.692`), Duan smearing `1.03138` (`1.0314`). Exact.
  - Shortcuts: flow-blind period+year FE (Duan, FY2026/27 baseline) `5.431, 5.486, 5.441, 5.472, 5.450`; flow-blind circuit-FE (+age) `5.433, 5.485, 5.440, 5.471, 5.450` (`exp(0.5*mse)`) and `5.417, 5.469, 5.424, 5.455, 5.434` (Duan); voltage-tier proxy (`I(voltage_kv==400)*transfer_shift + transfer_shift`, no `shift^2`) `5.477, 5.474, 5.461, 5.461, 5.479`. Exact.
  - Out-of-time F1 (`|transfer_shift| >= 0.10`, `n = 1,164`: 567 stressing, 597 relieving): observed `0.6839`, conformed SCADA `0.7308` (error `0.0469`), flow-blind circuit-FE `0.0615` (error `0.6224`, `13.3x` worse), flow-blind physical `-0.0003` (error `0.6842`, `14.6x` worse); full OOT log-RMSE `0.2510` vs `0.3473`. Exact.
- **Step 2 (E2)**:
  - Cleaning: `noncorridor_outages` 860 -> 836 ACTIVE unique rows (209 weeks); `operating_calendar` 261 weeks; `scotland_met_daily` 43,952 -> 43,832 VALID unique rows across 30 years (1997-04-04 to 2027-04-04; 30 years per winter date, 7 leap-year observations for 29 Feb). Exact.
  - Calendar shift: historical operating weeks shift `-6 to -2 days` earlier than FY2027/28; four-year mean `-4.2500` (`-4.25`) days across non-leap-affected W31-W48, `-4.1750` across all 20 winter weeks W31-W50 (note: Python IEEE-754 float64 formats `-83.5/20 = -4.17499999999999982...` at `:.2f` as `-4.17`, matching `submission.md`, whereas decimal rounding is `-4.18`); FY2026/27 Week 53 snaps FY2027/28 forward by `+6 days` (`2026-10-26` to `2027-11-01`). Op-week FE in-sample `R^2 = 0.9827` (`0.983`). Exact.
  - Deconvolution: `doy365 = 58.5` under 0-based indexing (`0..364`: Feb 28 = 58, Feb 29 = 58.5, Mar 1 = 59; identical to 1-based `59.5`) with Fourier `K = 16` and ridge `12.0 * (k / 10)^2` yields frost slope `0.5664` (`0.566` MWh/frost-dd), wind slope `0.0960` MWh/kt, and golden E2 `10.749, 7.948, 9.475, 5.446, 9.545`. Comparing `12.0 * (2*pi*k / 52)^2` gives `10.748, 7.949, 9.474, 5.448, 9.544` (period differences `-0.0009, +0.0009, -0.0010, +0.0013, -0.0005`, max `0.0013 GBP M`).
  - Shortcuts: 52-week op-week FE `8.547, 9.996, 8.589, 6.362, 8.428`; raw op-week means `8.602, 9.900, 8.642, 6.376, 8.539`; `+1-week` shift `11.898, 6.895, 9.731, 5.225, 10.242`. Held-out FY2026/27 F2 MAE: deconvolution `0.1629` (`0.163`) vs op-week FE `0.7727` (`0.773`, `4.7x` worse) vs 1-week shift `1.6232` (`1.623`, `10.0x` worse). Exact.
- **Step 3 (E3)**:
  - Cleaning: 28 BSPs; pilot 2,316 -> 2,240 COMPLETE unique rows; live faults 3,474 -> 3,404 ACTIVE unique rows; 196 cogen units; DNO log 24,260 -> 23,828 ACTIVE unique rows (exact 7 units x 3,404 faults); outlook 140 rows. Exact.
  - Gross BSP relief: pilot log-OLS Duan smearing `1.02357` (`1.0236`), ALS_FR reduction `64.9489%` (`64.9%`), gross BSP savings `3.672, 2.533, 3.976, 2.984, 3.702`. Pilot `log(load_factor)` `t = 36.2371` (`36.24`); held-out Jan-Mar 2025 log-RMSE `0.2160` vs `0.2716`; high-vs-low contrast (`>= 1.00` vs `<= 0.85`): observed `0.3505`, with `load_factor` (separate slopes) `0.3637`, without `load_factor` `-0.0084` (`27.19x` -> `27.2x` worse). Applying pilot `load_factor` scaling (`(lf / 0.95) ** 1.0221`) to the live baseline gives `1.477, 2.238, 1.627, 2.512, 1.404` (all inside E3 bands; using implied live mean `0.9459` also lands inside all bands at `1.494, 2.249, 1.645, 2.525, 1.420`). Exact.
  - Live sag & cascade: pilot max `bypass_sag_pu = 0.0450 pu`; live sag OLS `is_ar = +0.2295`, `wind_share = +0.3624`, `bus_weakness_idx = +0.0816`, residual std `0.04263` (`0.0426`). Relay trip logit sag slope `9.53754969` (`9.538` at 3 dec, `9.5375` at 4 dec). Conditional cold-purge restart durations: G59_LEGACY `3.2669` (`3.27 h`), G99_FAST `2.7938` (`2.79 h`), G99_RIDE_THROUGH `2.3959` (`2.40 h`). Incremental cascade offsets via 7-point Gauss-Hermite: `2.234, 0.319, 2.396, 0.499, 2.337`. Exact.
  - Shortcuts: raw pilot overall mean `3.443, 2.534, 3.508, 3.053, 3.508` (`2.534 to 3.508`); flat annual mean cogen deduction `1.994, 1.298, 2.266, 1.496, 1.992`; G59-only cutoff (all 3,404 faults flat incremental `1.7534` MWh/fault) `2.926, 1.984, 3.216, 2.322, 2.942`; gross AUTO_RECLOSE over-deduction `0.218, 2.150, 0.155, 2.378, 0.033`. Out-of-time F3 (`wind >= 0.70` vs `<= 0.45`): observed incremental `4.1092` (`4.109`), golden `4.1769` (`4.177`, error `0.0678`), BSP-only `0.000`, flat-average `0.000`, G59-only `1.3342` (`1.334`), gross AUTO_RECLOSE `7.1628` (`7.163`, observed gross `6.9920` -> `6.992`). Exact.
- **Combine (Pairs Profile & Perturbations)**:
  - All 7 single/pair/triple shortcut combinations reproduce to `0.00 GBP M`: drop S1 only (`14.74, 11.22, 13.34, 8.43, 13.63`, `36.00M`, min room `0.78`); drop S2 only (`13.75, 11.25, 14.52, 7.38, 14.38`, `36.00M`, min room `0.75`); drop S3 only (`13.72, 8.88, 13.01, 5.96, 13.16`, `36.00M`, min room `1.01`); drop S1+S2 (`12.54, 13.27, 12.45, 9.35, 12.51`, `48.00M`); drop S1+S3 (`12.51, 10.90, 10.94, 7.93, 11.29`, `12.00M` P08_Nov); drop S2+S3 (`11.52, 10.93, 12.12, 6.88, 12.04`, `24.00M` P10_Jan+P12_Mar); drop all three (`10.31, 12.95, 10.05, 8.85, 10.18`, `12.00M` P09_Dec).
  - All 6 single-stream `+/-20%` forcing perturbations reproduce identically (`P08_Nov, P10_Jan, P12_Mar`, `36.00M`).

### A.3 Verification of All Valid Routes and Wrong Approaches in the Alternatives Box

All 5 valid routes and both wrong-approach blocks were recomputed in code:

| Box Entry | Recomputed E1 / E2 / E3 (GBP M) | Recomputed Net VoLL (GBP M) | Author Net VoLL | All 15 Bands? | Call |
|---|---|---|---|---|---|
| Valid Route 1 (WLS E1 + B-spline K=52 lam=4.0 E2 + BSP FE Probit E3) | E1 `[6.645,3.466,7.506,3.496,7.349]`; E2 `[10.691,7.981,9.455,5.497,9.534]`; E3 `[1.496,2.196,1.644,2.462,1.424]` | `[15.84, 9.25, 15.32, 6.53, 15.46]` | `[15.84, 9.25, 15.32, 6.53, 15.46]` | YES (0 OOB) | 36.00M (same) |
| Valid Route 2 (Gamma GLM E1 + Fourier K=20 E2 + Gamma CLogLog E3) | E1 `[6.635,3.467,7.511,3.498,7.307]`; E2 `[10.658,8.019,9.446,5.469,9.475]`; E3 `[1.413,2.250,1.516,2.543,1.320]` | `[15.88, 9.24, 15.44, 6.42, 15.46]` (diff 0.01 on P11 from GLM tol) | `[15.88, 9.24, 15.44, 6.43, 15.46]` | YES (0 OOB) | 36.00M (same) |
| Valid Route 3 (Huber E1 + Fourier K=16 WLS E2 + RF Logit `is_ar*wind` E3) | E1 `[6.645,3.459,7.512,3.490,7.304]`; E2 `[10.753,7.917,9.448,5.467,9.552]`; E3 `[1.442,2.242,1.579,2.523,1.367]` | `[15.96, 9.13, 15.38, 6.43, 15.49]` (within 0.01) | `[15.95, 9.13, 15.38, 6.44, 15.50]` | YES (0 OOB) | 36.00M (same) |
| Valid Route 4 (`u^2 - r^2` + `r^2` + `shift^2` E1 + Huber E2 + Per-relay emp dur E3) | E1 `[6.637,3.449,7.489,3.485,7.296]`; E2 `[10.788,7.995,9.486,5.456,9.529]`; E3 `[1.432,2.216,1.574,2.488,1.359]` | `[15.99, 9.23, 15.40, 6.45, 15.47]` (within 0.03 from Huber penalty scale) | `[16.00, 9.21, 15.39, 6.44, 15.44]` | YES (0 OOB) | 36.00M (same) |
| Valid Route 5 (3-yr E1 + Fourier K=16 Gamma id E2 + 3-yr E3) | E1 `[6.655,3.452,7.489,3.490,7.276]`; E2 `[10.832,7.907,9.427,5.475,9.627]`; E3 `[1.482,2.214,1.627,2.487,1.411]` | `[16.00, 9.14, 15.29, 6.48, 15.49]` (within 0.02) | `[15.99, 9.14, 15.31, 6.48, 15.50]` | YES (0 OOB) | 36.00M (same) |
| Wrong 1 (Single-table shortcuts / raw means) | Shortcuts: E1 `[5.431..5.450]`, E2 `[8.547..8.428]`, E3 `[3.672..3.702]`; Raw: `[10.50,12.69,10.47,8.64,10.38]` | `[10.31, 12.95, 10.05, 8.85, 10.18]` | `[10.31, 12.95, 10.05, 8.85, 10.18]` | NO (15 OOB) | 12.00M P09_Dec only (FLIPS) |
| Wrong 2 (`E1_FB + E2_FE - E3_G59` and Gross AUTO_RECLOSE over-deduction) | `E1_FB+E2_FE-E3_G59`: `[11.05,13.50,10.81,9.51,10.94]`; Gross AR E3 `[0.218,2.150,0.155,2.378,0.033]` | `[11.05, 13.50, 10.81, 9.51, 10.94]` and `[17.18, 9.26, 16.83, 6.57, 16.83]` | Exact match | NO (OOB on P08/P10/P12 for gross AR) | P09_Dec only (FLIPS) / 36.00M (OOB E3) |

---

## Part B: Determinism

### B.1 Committed Answer & Deciding Steps

- **Committed answer**: Exercise the GBP 12.00M synchronous-condenser call-off option in `P08_Nov` (Net VoLL `15.96 GBP M`), `P10_Jan` (`15.41 GBP M`), and `P12_Mar` (`15.50 GBP M`), and leave `P09_Dec` (`9.20 GBP M`) and `P11_Feb` (`6.46 GBP M`) uncontracted, for a total standby commitment of `36.00 GBP M`.
- **Deciding steps**: (1) Conforming signed SCADA baseline loading `r_c` against `transfer_shift` in E1; (2) Calendar-date deconvolution onto continuous day-of-year (removing operating-week calendar drift and Week 53 snap) evaluated at 30-year Met Office daily normals in E2; (3) Netting wind- and sag-dependent incremental DNO embedded co-generator restart cascades (AUTO_RECLOSE minus MANUAL) from load-factor-adjusted gross BSP relief in E3.

### B.2 Comprehensive Fork & Alternatives Table (22 Forks Run in Code)

| # | Alternative / Fork | Source | Computed E1 / E2 / E3 & Net VoLL (GBP M) | Leaves Band? | Flips Call? | Pin (Quoted) or Status |
|---|---|---|---|---|---|---|
| 1 | Keep `SENSOR_FAULT` / `TEST_CAL` in `scotland_met_daily` (literal Section 6 wording check) | choice point (pop.) | Net `[15.96, 9.20, 15.41, 6.46, 15.48]` | NO (0 OOB) | NO | Safe: even un-filtered met stays inside all 5 E2 bands; `obs_status == VALID` is standard cleaning |
| 2 | No status filtering & no deduplication across all 3 streams | choice point (pop.) | E1 P09 `3.581`, P11 `3.636`; E2 P08 `11.085`, P09 `8.244`, P10 `9.817`; Net `[16.38, 9.58, 15.91, 6.70, 15.57]` | YES (5 OOB) | NO | PINNED: PDF Sec. 6 ("Settlement calculations cover active, completed operational records... counting each unique operational event or reading once") |
| 3 | Un-normalized casing/whitespace string joins (E1 `circuit_id` drops 137 rows; E3 `bsp_id`/`cogen_id` drops 58 faults/806 DNO rows) | choice point (pop.) | E1 Net `[15.96, 9.20, 15.40, 6.46, 15.50]`; E3 `[1.432, 2.214, 1.573, 2.485, 1.358]` | NO (0 OOB) | NO | Safe: both normalized and un-normalized stay inside all 15 bands |
| 4 | E1 age divisor `365.0` vs `365.25`, period midpoint date, or omitting age | choice point (const.) | `365.0` / midpoint Net `[15.96, 9.20, 15.41, 6.46, 15.50]`; omit age `[15.78, 9.12, 15.20, 6.38, 15.29]` | NO (0 OOB) | NO | Safe: PDF Sec. 3 pins age to 4 Apr 2027 + 1 yr; all variants stay inside E1 bands |
| 5 | **Strongest rival E1a**: Circuit-FE panel (`420` circuit dummies) + `r_c * transfer_shift` (Duan & `exp(0.5*mse)`) | you / rival | Duan E1 `[6.623, 3.464, 7.475, 3.499, 7.281]`; Net `[15.93, 9.20, 15.37, 6.46, 15.46]` (OOT RMSE `0.2608` vs `0.2510`) | NO (0 OOB) | NO | Safe: admitted inside all 5 E1 bands |
| 6 | **Strongest rival E1b**: Physical `|r_c + shift|` + `(r_c + shift)^2`, or linear `r_shift` (no `shift^2`), or `+ region_band` / `+ op_year` FE | you / rival | `|r_c+s|` Net `[15.94, 9.27, 15.43, 6.52, 15.51]`; linear E1 `[6.639, 3.403, 7.449, 3.443, 7.268]`; region/year FE `[15.93-15.96, ...]` | NO (0 OOB) | NO | Safe: all admitted inside all 5 E1 bands |
| 7 | E1 pure `u^2 - r^2` WITHOUT separate `transfer_shift^2` (constraining `b(shift^2) = 0.5 * b(r_c * shift)`) | choice point (form) | E1 `[6.626, 3.620, 7.614, 3.642, 7.382]`; Net `[15.94, 9.35, 15.51, 6.60, 15.56]` | YES (2 OOB: P09 `3.620`, P11 `3.642`) | NO | PINNED: PDF Sec. 2 (out-of-time accuracy) + data refutation: free `shift^2` rejects equality constraint at `t = -7.01` (`p = 2.65e-12`), worse OOT log-RMSE (`0.25184` vs `0.25095` golden / `0.25106` Route 4) and worse OOT period MAE (`0.0690` vs `0.0658`) |
| 8 | E1 time-varying period-matched `r_{c,p}` (FY26/27 forecast `r_c`), Poisson GLM (PPML), `exp(0.5*mse)`, no smearing, 2-year window, or including helicopter patrol distractor | choice point (est./win.) | PPML Net `[15.95, 9.18, 15.39, 6.44, 15.50]`; 2-yr `[15.87, 9.24, 15.38, 6.48, 15.40]`; no-smear `[15.75, 9.09, 15.18, 6.35, 15.27]`; heli identical | NO (0 OOB) | NO | Safe: all admitted inside all 5 E1 bands |
| 9 | E1 ML rivals: `HistGradientBoostingRegressor` vs `RandomForestRegressor` | rival (ML) | HGBR E1 `[6.580, 3.493, 7.368, 3.519, 7.208]` (OOT `0.2580`, 0 OOB); RF E1 `[6.496, 3.467, 7.234, 3.488, 7.067]` (OOT `0.2667`, 2 OOB) | HGBR NO; RF YES (P10, P12) | NO | PINNED: HGBR admitted; RF fails to extrapolate `transfer_shift` to `0.257` and is refuted by PDF Sec. 2 OOT log-RMSE (`0.2667` vs `0.2510`) |
| 10 | **Strongest rival E2a**: Regional 4-zone separate daily Fourier deconvolutions summed (each region matched to its own met zone) | you / rival | E2 `[10.749, 7.948, 9.475, 5.446, 9.545]` (OOT FY26/27 MAE `0.1642` vs `0.1629`); Net `[15.96, 9.20, 15.41, 6.46, 15.50]` | NO (0 OOB) | NO | Safe: matches golden to `0.001 GBP M` across all 5 periods |
| 11 | E2 Fourier `K = 10, 12, 14, 16, 20, 26`, penalty `lam = 0, 1, 5, 12, 25, 50`, log-weekly Fourier `K=16`, nonlinear weather (`f^2, w^2, f*w`), 3-year window | choice point (basis/reg.) | All `K in [10..26]`, all `lam in [0..50]`, log-weekly `[10.776, 7.839, 9.599, 5.490, 9.458]`, nonlinear, 3-yr | NO (0 OOB) | NO | Safe: every well-resolved deconvolution lands inside all 5 E2 bands |
| 12 | E2 underfit low-harmonic Fourier `K = 6` or `K = 8` | choice point (ceiling) | `K=8` E2 `[10.797, 8.278, 9.268, 5.328, 9.964]` (OOT MAE `0.3036`); `K=6` OOT MAE `0.6471` | YES (2 OOB for K=8; 4 for K=6) | NO | PINNED: PDF Sec. 2 (out-of-time accuracy); `K=8` OOT FY26/27 MAE `0.3036` is `1.9x` worse than `K=16` (`0.1629`) and `2.2x` worse than `K=20` (`0.1411`) |
| 13 | E2 leap-day handling: raw doy `period=365.25`, interpolated 29 Feb normal `(Feb28+Mar1)/2`, 1-based `59.5`, or literal 1-based `58.5` | choice point (boundary) | `365.25` Net `[15.84, 9.31, 15.40, 6.47, 15.60]`; interp 29 Feb exact; 1-based `58.5` P12_Mar `9.531` | NO (0 OOB) | NO | Safe: all leap-day conventions stay inside all 5 E2 bands |
| 14 | **Strongest rival E3a**: Pilot separate `log(rated) + log(lf)`, `C(bsp_id) + log(lf)`, `is_als * C(bsp_id) + log(lf)`, Poisson GLM (PPML), `exp(0.5*mse)`, or live baseline + pilot `load_factor` scaling | you / rival | All land inside E3 bands (live+pilot scaling `[1.477, 2.238, 1.627, 2.512, 1.404]` at ref `0.95` or `[1.494, 2.249, 1.645, 2.525, 1.420]` at implied ref `0.9459`) | NO (0 OOB) | NO | Safe: all admitted inside all 5 E3 bands |
| 15 | E3 live-only gross BSP relief (omitting `load_factor`) | notes / choice point | E3 `[1.438, 2.383, 1.345, 2.757, 1.404]`; Net `[15.96, 9.03, 15.64, 6.19, 15.46]` | YES (3 OOB: P09, P10, P11) | NO | PINNED: PDF Sec. 2 & Sec. 5 ("under the filed Winter 2027/28 operating outlook") + pilot `log(load_factor)` `t = 36.24`, OOT Jan-Mar 2025 log-RMSE `0.2160` vs `0.2716`, `27.2x` worse high-vs-low contrast |
| 16 | E3 sag-noise integration: plug-in mean sag (0-pt), 21-pt GH, empirical 3,404-residual average, Monte Carlo (seeds 42, 123, 999) | choice point (integ./seed) | Plug-in Net `[16.01, 9.19, 15.46, 6.46, 15.55]`; 21-pt GH, emp residual, and MC seeds 42/123/999 match within `0.01` | NO (0 OOB) | NO | Safe: all admitted inside all 5 E3 bands |
| 17 | E3 cascade specification: reduced-form logit (`is_ar * wind + is_ar * relay + wind * relay + weak`), two-stage HGBClassifier (`sag + relay`), duration with `sector` FE | rival / choice point | RF-int Net `[15.95, 9.17, 15.41, 6.42, 15.49]`; 2-stage HGB E3 `[1.494, 2.210, 1.632, 2.482, 1.412]`; sector dur exact | NO (0 OOB) | NO | Safe: all admitted inside all 5 E3 bands |
| 18 | E3 direct fault-level linear OLS (`is_ar * wind`) or fault-level Poisson GLM or reduced-form HGBClassifier (omitting sag) | rival | OLS P09 `2.306` (OOT F3 err `0.1798` vs `0.0678`); Poisson 4 OOB (F3 err `1.2213`, `18x` worse); RF-HGB P12 `1.547` (OOT log-loss `0.4314` vs `0.4284`, F3 err `0.1660`, `2.4x` worse) | YES (1 to 4 OOB) | NO | PINNED: PDF Sec. 2 (out-of-time accuracy); all three lose clearly on OOT F3 contrast and unit log-loss because they drop the physical sag-to-relay sigmoid |
| 19 | Order of operations & rounding (3-decimal sum vs float64; threshold strict `>` vs `>=`) | choice point (unit/round) | Max diff `0.00073 GBP M`; identical 2-decimal Net VoLLs; min distance to `12.00` is `2.80 GBP M` | NO (0 OOB) | NO | Safe: invariant |
| 20 | Flow-blind E1 + Op-week FE E2 + Gross BSP-only E3 (Wrong Approach 1) | box wrong / notes | Net `[10.31, 12.95, 10.05, 8.85, 10.18]` | YES (15 OOB) | YES (P09_Dec only, 12.00M) | PINNED: PDF Sec. 2 & Sec. 5 + OOT F1 (`13.3x`), F2 (`4.7x`), F3 (`0.000 vs 4.109`) |
| 21 | +1-week shift E2 / flat cogen E3 / G59-only cutoff (`E1_FB + E2_FE - E3_G59`) (Wrong Approach 2a) | box wrong / notes | Net `[11.05, 13.50, 10.81, 9.51, 10.94]` | YES (OOB) | YES (P09_Dec only, 12.00M) | PINNED: PDF Sec. 2 & Sec. 5 + OOT F2 (`10.0x`) & F3 (`0.000` / `1.334` vs `4.109`) |
| 22 | Gross AUTO_RECLOSE co-generator over-deduction without netting MANUAL baseline (Wrong Approach 2b) | box wrong / notes | E3 `[0.218, 2.150, 0.155, 2.378, 0.033]`; Net `[17.18, 9.26, 16.83, 6.57, 16.83]` | YES (3 OOB: P08, P10, P12) | NO | PINNED: PDF Sec. 5 ("attributable to auto-reclosing over manual restoration") + F3 (`7.163` [obs gross `6.992`] vs `4.109` incremental) |

**Total unpinned forks**: `0`. Every defensible alternative either lands inside all 15 admissible bands with the exact `36.00 GBP M` call, or is cleanly refuted by a quoted PDF section and an explicit out-of-time data check under Section 2's out-of-time accuracy criterion.

### B.3 Convention Check

No unstated, contradicted, or unsourced deciding rule exists:
- VoLL (`GBP 17,000/MWh`), Net exposure identity (`E1 + E2 - E3`), option fee (`GBP 12.00M`), exercise rule (`>= GBP 12.00M`), and out-of-time accuracy model-selection criterion are all stated explicitly in `prompt.txt` and `caledonian_winter28_adequacy_brief.pdf` Section 2.
- Core winter periods (`P08_Nov` to `P12_Mar`, 1 November 2027 to 19 March 2028, 28 days each including 29 February 2028) are stated in `prompt.txt`, PDF Table 1, PDF Section 4, and `operating_calendar_fy24_fy28.csv`.
- Circuit age reference (`4 April 2027` close + 1 year for Winter 2027/28) is stated in PDF Section 3.
- 30-year Met Office unweighted four-zone climate normal is stated in PDF Section 4.
- Full TSO+DNO interface boundary and incremental auto-reclosing over manual restoration are stated in `prompt.txt` and PDF Section 5.
- Record governance (active, completed operational records through 4 April 2027, counting each unique event/reading once) is stated in PDF Section 6.

### B.4 Prompt-Instruction Replay & Literal Section 6 Population Compliance

| Prompt / Brief Instruction | Literal Solver Behavior | Author Compliance | Status |
|---|---|---|---|
| "exercise the GBP 12.00 million synchronous-condenser call-off option in any core Winter 2027/28 operating period (1 November 2027 to 19 March 2028), or leave all periods uncontracted" | Evaluate each of P08_Nov..P12_Mar against GBP 12.00M, decide per period and total commitment | Exercises P08_Nov, P10_Jan, P12_Mar (36.00M); leaves P09_Dec, P11_Feb uncontracted | PASS |
| "For each winter period as of 10 May 2027, commit to the tightest figures the records honestly support in GBP millions at GBP 17,000 per MWh" | Use records through 4 April 2027 close, value at GBP 0.017M/MWh, commit to out-of-time tightest estimates | Follows literally; no post-close leakage | PASS |
| "Exercise any period where net exposure reaches GBP 12.00 million, reporting corridor thermal-overload exposure under the Winter 2027/28 transfer plan and non-corridor forced-outage exposure under normal winter weather" | Compute E1 under `winter28_corridor_transfer_outlook.csv`, E2 under 30-yr Met Office normals, apply `Net >= 12.00` | Follows literally | PASS |
| "Also report net automated line-sectionalizing reliability relief across the transmission and distribution interface, showing how you get from the records to every period figure" | Net incremental DNO cogen cascade losses from gross BSP savings across full TSO-DNO boundary | Follows literally | PASS |
| "The dispatch system loads a CSV holding the call-off flags, total commitment, and period figures in GBP millions. A spreadsheet opening on the call-off schedule carries the period breakdowns, historical checks, and charts for operations review." | Deliver CSV (`P08_Nov..P12_Mar` + `Winter_Total`) and workbook opening on call-off schedule | Matches PDF Section 6 and Supplementary Answers | PASS |
| PDF Section 6 (trimmed): "Settlement calculations cover active, completed operational records through the 4 April 2027 archive close (as of 10 May 2027), counting each unique operational event or reading once." | Filter `ACTIVE`/`COMPLETE`/`VALID` and deduplicate unique records. Tested literal variants: keeping `SENSOR_FAULT`/`TEST_CAL` in met OR skipping string case/whitespace normalization both keep **0 OOB** and **0 call flips** | Follows literally; zero population fragility | PASS |

### B.5 Margin & 3,375 Cartesian Grid

- Thinnest threshold margin on golden estimates: `P09_Dec` at `-2.80 GBP M` (`9.20` vs `12.00`); next thinnest `P10_Jan` (`+3.41`), `P12_Mar` (`+3.50`), `P08_Nov` (`+3.96`), `P11_Feb` (`-5.54`).
- Independent `15 x 15 x 15 = 3,375` Cartesian grid of defensible E1 x E2 x E3 estimators (covering all 5 valid routes plus Circuit-FE, PPML, `|r_c+s|`, 2-yr/3-yr windows, Fourier `K=12..26`, B-spline `lam=3.5..10`, WLS, Huber, Probit, CLogLog): **`0` call flips**, minimum threshold margin **`2.604 GBP M`** (`>= 2.60 GBP M` as claimed). Period spreads across this wider 15x15x15 grid are `0.363 to 0.461 GBP M`, yielding margin-to-spread ratios of **`7.34x to 14.83x`** (far above the `2.0x` thin-margin threshold).

### B.6 Reproducibility & Seeds

- The golden path uses zero randomness: closed-form OLS (Step 1), closed-form Fourier ridge (Step 2), closed-form OLS + deterministic L-BFGS-B logit + exact 7-point Gauss-Hermite quadrature (Step 3).
- Verified stochastic Monte Carlo integration of the live sag noise at three independent seeds (`42, 123, 999`): `0` OOB and `0` call flips (`Net VoLL` within `0.01 GBP M` of golden at all three seeds).

### B.7 Data Anomalies & Giveaways

- **Data anomalies**: Every anomaly (mixed `YYYY-MM-DD` / `DD/MM/YYYY` dates, mixed-case/whitespace IDs, exact and normalized duplicate records with zero payload conflicts, and `CANCELLED`/`TEST_SWITCH`/`TEST_ENTRY`/`CANCELLED_TEST`/`ABORTED_TEST`/`SENSOR_FAULT`/`TEST_CAL` rows) is cleanly resolved by PDF Section 6 and standard parsing. No record in the modelling tables post-dates the 4 April 2027 archive close.
- **Giveaways**: None. Automated scan across all 16 files found zero golden figures, zero recommendations, and zero scripts (the single `6.46` string in `substation_ester_oil_inventory.xlsx` is an unrelated `GBP 6.46/L` ester oil invoice rate on `PO_OIL_89279`).

---

## Fix / Improve

- **Fix**: `none` (Disposition `APPROVE`).
- **Improve** (optional, non-blocking wording polish only, zero effect on figures, bands, or verdict):
  1. In Step 2 (calendar shift parenthetical), `-83.5 / 20 = -4.175` days prints as `-4.17` under IEEE-754 float64 `:.2f` formatting but rounds to `-4.18` under exact decimal rounding; writing `-4.175` (or `-4.18`) removes any ambiguity.
  2. In Step 2 (`doy365 = 58.5`), adding `(0-indexed 0..364)` clarifies that 29 February sits halfway between 28 February (`58`) and 1 March (`59`) (even 1-based literal `58.5` stays well inside the P12_Mar band at `9.531`).
  3. In Step 2 (`12.0 * (2*pi*k / 52)^2 staying within 0.001 GBP M`), exact max period delta is `0.0013 GBP M` on `P11_Feb` (`5.448` vs `5.446`); saying `within 0.002 GBP M` is exact at 3 decimals.
