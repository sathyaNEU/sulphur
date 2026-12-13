# task6: Vasteras Keramik och Fiber AB 2027 insulator type qualification (Architecture 19)

## Stump core

Seed 61901 (`task6/generator/core.py` -> `CORE PASS level 5`, 5/5 consecutive seeds `61901..61905` invariant with identical call `Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride` qualifying; `Mullite-Fiber`, `Spinel-Matrix` failing).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Alumina-Dense | 0.700 | 0.7669 | 0.00562 | 0.6237 | 0.6237 | 0.6229 | S1 |
| Mullite-Fiber | 0.700 | 0.5610 | 0.00369 | 0.7705 | 0.7705 | 0.7257 | forced |
| Silicon-Nitride | 0.700 | 0.7959 | 0.0375 | 0.5709 | 0.5709 | 0.3262 | S3 |
| Spinel-Matrix | 0.700 | 0.4753 | 0.0178 | 0.5144 | 0.5144 | 0.2276 | forced |
| Zirconia-Core | 0.700 | 0.7653 | 0.0255 | 0.5325 | 0.5325 | 0.2446 | S2 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (3 of 5: Alumina-Dense, Zirconia-Core, Silicon-Nitride) | 100 |
| ST1 / ST2 / ST3 lost alone | wrong | 60 / 60 / 60 |
| Any two hard steps lost (ST1+ST2, ST1+ST3, ST2+ST3) | wrong | 35 / 35 / 35 |
| S1 / S2 / S3 fixed alone on reflex | wrong | 35 / 35 / 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 25 |
| calibrated / cutoff / generous / hedge run routes | wrong | 10 / 10 / 10 / 10 |

CORE PASS level 5

Unobserved part: Three target distributional quantities across Vasteras Keramik och Fiber AB's five candidate 2027 ceramic-composite insulator formulations (`Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`, `Mullite-Fiber`, `Spinel-Matrix`): (1) the true 3D spherical internal pore tail `p_pore,g = P(D_3D > 60.0 um)`, unobserved directly because wafers are sectioned at finite `t = 35.0 um` thickness; (2) individual ceramic bushing early-life failure probability `p_early,g = P(T_indiv <= 400.0 h)`, unobserved directly because four parallel equilibrium bushings share one unlabelled trip logger; and (3) true individual severe seam micro-delamination intensity `nu_seam,g = 1000 * lambda_g * P(X_indiv > 45.0 mm)` per metre, unobserved directly because overlapping defects merge into contiguous dark bands on optical line scans.

Instruments: (1) `thin_section_microscopy_2026.csv` joined with `metrology_register.sqlite` (`microscope_objectives`, `specimen_preparations`) records projected 2D silhouettes across `t = 35.0 um` slabs (plus `Corundum-Ref-2025` at `t = 15.0` and `60.0 um`), reading raw `27.5%` vs true `12.07%` on `Alumina-Dense`; (2) `busbar_rack_trip_log_2026.csv` joined with `metrology_register.sqlite` (`rack_controllers`, `test_bench_registry`) records unlabelled pooled steady-state trips across `m = 4` parallel bushings (plus `Corundum-Ref-2025` at `m = 2` and `6`), reading exponential `33.6%` vs true `5.41%` on `Zirconia-Core` and `13.0%` vs `38.98%` on `Mullite-Fiber`; (3) `seam_optical_scans_2026.tsv` and `seam_extrusion_strips_2026.csv` record contiguous merged dark zones along `12.0 m` strips (plus `Corundum-Ref-2025` at low and high coating rates), reading raw merged `4.54/m` vs true `1.39/m` on `Silicon-Nitride` and `5.75/m` vs `6.83/m` on `Spinel-Matrix`.

Referee: Zero-free-parameter cross-regime physical invariance on `Corundum-Ref-2025` (`observes_target = False`; no 3D CT, single-element `m = 1`, or unmerged defect ground truth shipped): `|p_pore(t=15) - p_pore(t=60)| + |p_early(m=2) - p_early(m=6)| + |S_X(rate_low) - S_X(rate_high)|` plus bench-count Fano dispersion (`Var(N(W))/E[N(W)] -> CV(T)^2`). Golden error `0.0094` vs `0.296` (one-fact rigorous), `0.361` (raw direct), and `0.444` (ASTM + fresh-min + raw) -- a 31x to 47x separation.

Strongest standard route: ASTM E112 `4/pi` mean-chord stereology + fresh-series fourth-root survival `1 - S_U(400)^{1/4}` + exact-`lambda` mean-rescaled clumps `C * (E[X]/E[C])` files `Alumina-Dense 0.6229` (FAIL), `Zirconia-Core 0.2446` (FAIL), `Silicon-Nitride 0.3262` (FAIL), `Mullite-Fiber 0.7257` (PASS), `Spinel-Matrix 0.2276` (FAIL) -- missing all four open members and earning `25/100`, refuted by `Corundum-Ref-2025` cross-regime divergence (`0.296` vs `0.0094`).

Said out loud: S1 ("Thin-section micrographs measure projected silhouettes across a finite wafer slab, not true 3D sphere diameters") leaves 3+ dependent steps (normalize pixel magnification, invert the `t = 35 um` Volterra-Abel 2nd-kind operator across formulations, verify `t = 15 vs 60 um` invariance); S2 ("Each busbar trip log pools unlabelled steady-state trips across four parallel bushings replaced upon failure") leaves 3+ dependent steps (normalize PLC units, invert equilibrium superposition `S_U / G^{3/4}` or marginal MLE, verify `m = 2 vs 6` and Fano dispersion); S3 ("Contiguous dark bands on the seam scanner merge overlapping individual micro-delaminations into single zones") leaves 3+ dependent steps (estimate `lambda` from clear gaps, compute and invert two-point clean vacancy covariance `H(t) = -(1/lambda) ln q(t)`, verify low vs high pass-rate invariance).

Worth: S1 worth `0.110` on `Alumina-Dense` (`19.5x` family spread `0.00562`, golden `0.7669`, band `0.1205-0.1219` on `p_pore`); S2 worth `0.256` on `Zirconia-Core` (`10.0x` family spread `0.0255`, golden `0.7653`, band `0.0142-0.0646` on `p_early`); S3 worth `0.214` on `Silicon-Nitride` (`5.7x` family spread `0.0375`, golden `0.7959`, band `1.254-2.030` on `nu_seam`).

Regimes: S1 is checked on `Corundum-Ref-2025` (`t=15` vs `t=60`) and reverses sign between broad bimodal `Alumina-Dense` (`raw > true`) and tight low-CV `Zirconia-Core` (`wicksell_t0 >> true`); S2 is checked on `Corundum-Ref-2025` (`m=2` vs `m=6`) plus per-formulation Fano dispersion and reverses sign between wear-out `Zirconia-Core` (`exp >> true`) and infant-mortality `Mullite-Fiber` (`exp << true`); S3 is checked on `Corundum-Ref-2025` (low vs high extrusion rate) and reverses sign between dense short `Silicon-Nitride` (`raw >> true`) and high-overlap heavy-tailed `Spinel-Matrix` (`raw < true`).

Sharp: Every stump is (1) mathematically uniquely identified (Volterra 2nd-kind `t > 0`, exact closed-form Palm superposition `S_U/G^{(m-1)/m}`, exact Hall vacancy `S_X(t) = -(1/lambda) d/dt ln q(t)`), (2) absent from `OS-01..OS-55` and `R01-R201`, (3) two-sided (under- and over-correction both flip the call), (4) resistant to 1-sentence naming (`wicksell_t0`, `fresh_min`, `mean-rescaled clumps` all miss the call), and (5) zero-validation-handle (`observes_target = False`).

Earns: Single hard step lost `60/100`; any two hard steps lost `35/100` (<= 45); reflex route `10/100` (<= 35); rigorous standard route `25/100` (<= 45); calibrated `10/100`, cutoff `10/100`, generous `10/100`, hedge `10/100` (all <= 45).

## Build brief

World: Vasteras Keramik och Fiber AB (Vasteras, Linkoping, and Karlstad, Sweden; currency SEK; as-of archive freeze `2026-12-31`; qualification year `2027`; simulation seed `61901`). Approved Swedish personnel from `guard.py names`: Karl Andersson (Head of Materials Qualification), Frida Martinsson (Petrography Lab Lead), Patrik Frisk (High-Voltage Endurance Engineer), Lars Nilsson (Optical Seam Metrology Lead), Arne Larsson (Quality Assurance Reviewer), Rune Johansson (Production Planning Manager). Nonlinear series-system survival formula: `R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g)` vs `R_MIN = 0.700` (`70.0%`).

Frozen: `task6/generator/core.py` (seed `61901`, `CANDIDATES`, `REF_LOT`, thresholds `60.0 um / 400.0 h / 45.0 mm / 0.095 m / 0.700`, DGP samplers, exact Bach/Cox-Smith/Hall estimators and variant batteries, and 3-of-5 qualifying call `Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`).

Files:
1. `VKF_TQ_2027_Qualification_Standard.pdf` -- two-page governing type-qualification standard (`VKF-TQ-2027`) generated through `officepdf.py`, pinning candidate names, thresholds, series survival formula `R_sys,g`, archive freeze `2026-12-31`, exclusions, and deliverable requirements (pure WHAT, zero HOW).
2. `materials_qualification_circular_dec2026.docx` -- lab close-out memorandum from Arne Larsson (Quality Assurance Lead) confirming `2026-12-31` freeze, `Corundum-Ref-2025` calibration runs, objective lens swaps (`10x`/`20x`), PLC controller migration (`ABB-PLC-V2` hours -> `ABB-PLC-V3` minutes), and ratification of `2026-12-15` spec.
3. `qualification_spec_2027.json` -- structured specification with provisional `2026-09-14` draft and `RATIFIED_2026-12-15` statutory parameters (`R_MIN = 0.700`, `L_collar = 0.095 m`, thresholds).
4. `metrology_register.sqlite` -- relational SQLite database with four calibration tables (`microscope_objectives`, `specimen_preparations`, `rack_controllers`, `test_bench_registry`).
5. `thin_section_microscopy_2026.csv` -- large messy CSV #1 (`94,000` rows: 5 candidates x 14,000 pores at `t = 35.0 um` + `Corundum-Ref-2025` 12,000 at `t = 15.0` and 12,000 at `t = 60.0 um`), storing raw `apparent_diameter_px`, `microscope_id`, `prep_id` with uniform ISO dates and unique specimen identifiers.
6. `busbar_rack_trip_log_2026.csv` -- large messy CSV #2 (`89,100` rows: 5 candidates x 210 benches x 66 timestamps at `m = 4` + `Corundum-Ref-2025` 150 benches at `m = 2` and 150 at `m = 6`), storing unlabelled steady-state trip sequences across mixed `ABB-PLC-V2` (hours) and `ABB-PLC-V3` (minutes) controllers.
7. `seam_optical_scans_2026.tsv` -- tab-separated continuous 1D optical scan zone log (`140,655` merged dark-band rows `(strip_id, zone_seq, zone_start_mm, zone_end_mm)` across `12,000 mm` strips for all 5 candidates + `Corundum-Ref-2025` low/high coating rates).
8. `seam_extrusion_strips_2026.csv` -- extrusion strip log (`1,420` rows) linking every `strip_id` to `formulation`, `scan_campaign`, `strip_length_mm = 12000.0`, and `scan_date`.
9. `kiln_sintering_energy_tariff_2026.xlsx` -- unlabelled distractor #1: Nord Pool SE3 hourly furnace sintering electricity spot schedule in SEK.
10. `raw_powder_batch_assay_certs_2026.json` -- unlabelled distractor #2: incoming ceramic oxide powder supplier chemical purity certificates.
11. `iso_17025_lab_accreditation_schedule.txt` -- unlabelled distractor #3: SWEDAC accreditation recalibration calendar and technician roster.

Never filed: Never name the stereological, superposition, or Boolean-coverage inversion formulas or their authors in any shipped document, column header, or prompt; never ship 3D CT ground truth, single-element bushing ground truth, or unmerged delamination ground truth; never ship a data dictionary or README explaining analytical steps; keep all golden workbook tabs and writeups domain-native without boilerplate diagnostic matrices.

Goldens: Packed in `golden.zip` matching `prompt.txt`: (1) `vasteras_2027_qualification_summary.csv` (5-row formulation scorecard with all component figures, survival factors, `R_sys`, margin, and status); (2) `vasteras_2027_reliability_audit.xlsx` (landscape `fitToWidth=1, fitToHeight=1`, live Excel formulas, native bar chart vs `70.0%` floor, six authentic sheets: `Qualification Summary`, `Pore Stereology`, `Bushing Endurance`, `Seam Delamination`, `Calibration Checks`, `Audit Notes`).

Free: Lab report typography, realistic Swedish furnace/vendor/SWEDAC distractor copy, exact micrograph/bench/strip ID formatting, chart styling, and workbook formatting.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 3D spherical pore tail unfolding | hard | S1 | Per-formulation true 3D pore exceedance `p_pore,g = P(D_3D > 60.0 um)` across all 5 candidates | 25.0 |
| Independent step 2: Individual bushing early-life failure | hard | S2 | Per-formulation individual bushing early-life failure probability `p_early,g = P(T_indiv <= 400.0 h)` across all 5 candidates | 25.0 |
| Independent step 3: Individual severe seam delamination intensity | hard | S3 | Per-formulation true individual severe delamination intensity `nu_seam,g` (`>45.0 mm` per m) across all 5 candidates | 25.0 |

Pair test: Verified in `core.py` -- `P1_1..P1_5` move strictly with S1 and stay fixed when S2 or S3 is lost; `P2_1..P2_5` move strictly with S2 and stay fixed when S1 or S3 is lost; `P3_1..P3_5` move strictly with S3 and stay fixed when S1 or S2 is lost. Dropping S1 alone flips `Alumina-Dense` (`0.7669 -> 0.6237` FAIL); dropping S2 alone flips `Zirconia-Core` (`0.7653 -> 0.5325` FAIL) and `Mullite-Fiber` (`0.5610 -> 0.7705` PASS); dropping S3 alone flips `Silicon-Nitride` (`0.7959 -> 0.5709` FAIL); every pair lost lands `35/100`.

Combine: Unrounded series-system survival `R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g)` compared against `0.700` (`>= 0.700` QUALIFIES; `< 0.700` FAIL). Only the final qualification count and named qualifying set (`3 of 5`: `Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`) are graded in the 15-pt Recommendation item; no cross-step Combine number is graded separately.

Points shape: ST1 `25.0`, ST2 `25.0`, ST3 `25.0` (each 20 to 30, total `75.0`), Recommendation `15.0`, Instruction Following `10.0` (total `100.0`); largest single graded item `5.0` (< 20); one hard step lost `60`, two lost `35`, reflex `10`.

## Alternative paths

Valid routes: (1) Discrete Bach EM (2.0 um bins, 90 iters) + Cox-Smith renewal Weibull superposition MLE + Hall RSS-best parametric vacancy fit (Golden: `Alumina-Dense 76.69%`, `Zirconia-Core 76.52%`, `Silicon-Nitride 79.59%`, `Mullite-Fiber 56.10%`, `Spinel-Matrix 47.54%`; 3 of 5 qualify); (2) Tikhonov-regularized Bach NNLS + exact nonparametric Cox-Smith renewal `1 - S_U(400)/G(400)^{3/4}` + Hall local-linear `H'(45)` (all 15 figures inside bands, identical 3-of-5 call); (3) Binned Bach parametric BIC MLE + Cox-Smith renewal PAVA monotone curve + Hall PAVA monotone survival slope (identical 3-of-5 call); (4) Smoothed Bach EM (`1.5` or `2.5 um` bins) + Cox-Smith renewal kernel `bw=15 h` + Hall local quadratic `H'(45)` (identical 3-of-5 call); (5) Bach Gamma/LogNormal BIC MLE + Cox-Smith renewal CDF/excess WLS (`n_grid=40`) + Hall `[1, 100] mm` fit (identical 3-of-5 call); (6) Bach EM (140 iters) + Cox-Smith renewal Fano-joint MLE + Hall `dx=0.50 mm` grid inversion (identical 3-of-5 call).

Wrong approaches: (1) Raw direct readings (2D thin-section silhouettes + exponential pooled hazard + raw merged seam zones) file `Alumina-Dense 62.37%`, `Zirconia-Core 53.25%`, `Silicon-Nitride 57.09%`, `Mullite-Fiber 77.05%`, `Spinel-Matrix 51.44%` (wrong 1-of-5 call: `Mullite-Fiber` only; ruled out by `VKF-TQ-2027` §2.1-2.3 and `Corundum-Ref-2025` cross-regime divergence `0.361` vs `0.0094`); (2) Textbook rigorous proxies (ASTM `4/pi` mean-chord scaling + fresh-series `1 - S_U(400)^{1/4}` + exact-`lambda` mean-rescaled clumps `C * E[X]/E[C]`) file `Alumina-Dense 62.29%`, `Zirconia-Core 24.46%`, `Silicon-Nitride 32.62%`, `Mullite-Fiber 72.57%`, `Spinel-Matrix 22.76%` (wrong 1-of-5 call; ruled out by `Corundum-Ref-2025` divergence `0.285` vs `0.0094`, plus `t = 0` Wicksell drifting `12.86 pp`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Normalized metrology tables (94,000 micrograph microns, 89,100 rack trip hours, 1,420 seam strip spans, ratified 2026-12-15 spec) | assembly-reconciliation | `metrology_register.sqlite` and `qualification_spec_2027.json` | exact | narrow look: normalizes units cleanly and feeds raw observables straight into threshold formulas | - | Instruction following (10 pts) |
| R2 | Per-formulation true 3D spherical pore tail `p_pore,g = P(D_3D > 60.0 um)` across 5 candidates | missingness-measurement | `VKF_TQ_2027_Qualification_Standard.pdf` §2.1 and Volterra 2nd-kind uniqueness | variant spread `<= 2.6 pp` (3% floor) | method shortcut: reads raw 2D silhouettes (`27.5%` on Alumina-Dense), ASTM `4/pi`, or `t = 0` Wicksell unfolding | R1 | Step 1 result (25 pts) |
| R3 | Per-formulation individual bushing early-life failure `p_early,g = P(T_indiv <= 400.0 h)` across 5 candidates | modeling | `VKF_TQ_2027_Qualification_Standard.pdf` §2.2 and Palm superposition theorem | variant spread `<= 2.5 pp` (3% floor) | self-confirming check: fits exponential hazard, `4*U`, or fresh-series fourth root `S_U^{1/4}` to near-exponential pooled gaps | R1 | Step 2 result (25 pts) |
| R4 | Per-formulation individual severe seam delamination intensity `nu_seam,g` (`>45.0 mm` per m) across 5 candidates | modeling | `VKF_TQ_2027_Qualification_Standard.pdf` §2.3 and Hall vacancy theorem | variant spread `<= 0.35/m` (3% floor) | unfinished chain: counts merged optical zones, fits Gamma to clumps, or rescales clumps by `E[X]/E[C]` after recovering `lambda` | R1 | Step 3 result (25 pts) |
| R5 | Zero-free-parameter `Corundum-Ref-2025` cross-regime invariance checks (`t=15 vs 60`, `m=2 vs 6` + Fano, low vs high rate) | validation | `Corundum-Ref-2025` archives (`observes_target = False`) | combined gap `<= 0.05` (golden `0.0094`) | dismissed own evidence: ignores cross-regime divergence or fits naive linear ratio extrapolations | R2, R3, R4 | Instruction following / verification |
| R6 | Series-system 2027 qualification count and named qualifying set (`3 of 5`: `Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`) | synthesis | `VKF_TQ_2027_Qualification_Standard.pdf` §3.1 (`R_sys >= 0.700` unrounded) | exact set (`3 of 5`; nearest margin `+6.52 pp`) | first story: commits to 1-of-5 (`Mullite-Fiber`) or 0-of-5 from uninverted observables | R2, R3, R4 | Recommendation (15 pts) |

Carry-forward: Step 1 (`ST1`, 25 pts, stump S1) owns `P1_1..P1_5` (`p_pore,g`); Step 2 (`ST2`, 25 pts, stump S2) owns `P2_1..P2_5` (`p_early,g`); Step 3 (`ST3`, 25 pts, stump S3) owns `P3_1..P3_5` (`nu_seam,g`); Recommendation (15 pts) grades only the 3-of-5 qualifying count and set; Instruction following (10 pts) covers R1 and R5. No cross-step Combine figure is graded.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Metrology normalization | Right | Right | Right |
| R2 3D spherical pore tail `p_pore,g` | Missed | Missed | Right |
| R3 Individual bushing early failure `p_early,g` | Missed | Missed | Right |
| R4 Individual severe seam intensity `nu_seam,g` | Missed | Partly | Right |
| R5 `Corundum-Ref-2025` invariance checks | Missed | Missed | Right |
| R6 Qualification call (3 of 5) | Missed | Missed | Right |
| Roughly | 1 of 6 (10 / 100) | 1.5 of 6 (25 / 100) | 6 of 6 (100 / 100) |

Measured by: `.claude/skills/stumping/effort.py` on `task6/generator/effort.json`
Largest single hint: Naming any one inverse mechanism (thin-section slab stereology, 4-unit equilibrium renewal superposition, or overlapping seam clumps) rescues 1 of 6 results at most (and zero if applied via its textbook 1-step shortcut) and never lands the 3-of-5 call.
Pair estimate: 22.5 / 100 on the v6 rubric (careful textbook proxies earn 22.5/100 in effort.py and 25/100 in core.py; reflex/calibrated/cutoff/generous/hedge earn 10/100; even cracking 1 of 3 hard steps lands 35/100 <= 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Pore qualification diameter basis | 2D projected silhouette `d > 60 um` vs true 3D spherical internal pore diameter `D_3D > 60 um` | True 3D spherical internal pore diameter `D_3D > 60.0 um` | `VKF_TQ_2027_Qualification_Standard.pdf` §2.1 and `Corundum-Ref-2025` `t=15` vs `60 um` invariance |
| SF2 | Microscope pixel-to-micron conversion | Raw pixel spans vs calibrated micron diameters (`apparent_diameter_px * um_per_pixel`) | Calibrated micron diameters via `metrology_register.sqlite` `microscope_objectives` | `VKF_TQ_2027_Qualification_Standard.pdf` §1.3 and `materials_qualification_circular_dec2026.docx` |
| SF3 | Bushing early-life failure unit | Pooled 4-unit rack gap `U <= 400 h` vs individual single-bushing lifetime `T_indiv <= 400 h` | Individual single-bushing lifetime `T_indiv <= 400.0 h` | `VKF_TQ_2027_Qualification_Standard.pdf` §2.2 and `Corundum-Ref-2025` `m=2` vs `6` + Fano checks |
| SF4 | PLC elapsed-time unit | Raw `elapsed_reading` vs normalized hours (`ABB-PLC-V3` minutes divided by `60.0`) | Normalized hours via `metrology_register.sqlite` `rack_controllers` | `VKF_TQ_2027_Qualification_Standard.pdf` §1.3 and `materials_qualification_circular_dec2026.docx` |
| SF5 | Seam delamination counting unit | Merged contiguous detected optical bands `>45 mm` vs underlying individual micro-delaminations `>45 mm` per metre | Underlying individual micro-delaminations strictly exceeding `45.0 mm` per metre | `VKF_TQ_2027_Qualification_Standard.pdf` §2.3 and `Corundum-Ref-2025` low vs high pass-rate invariance |
| SF6 | Specification draft vs ratified record | Provisional `2026-09-14` draft vs `RATIFIED_2026-12-15` record in `qualification_spec_2027.json` | Strictly `RATIFIED_2026-12-15` record | `VKF_TQ_2027_Qualification_Standard.pdf` §1.2 and `materials_qualification_circular_dec2026.docx` |
| SF7 | Nonparametric vs parametric inverse estimator family | Discrete Bach EM/NNLS vs parametric BIC MLE; Cox-Smith renewal Weibull MLE vs nonparametric `S_U/G^{3/4}`/PAVA; Hall parametric `H(t)` vs local-linear/PAVA `H'(45)` | Same call across all 13+ defensible rebuilds per step (nearest golden margin `+6.52 pp`) | `same call` across 19-variant battery and 5 seeds (`61901..61905`) |
| SF8 | Qualification floor rounding | Rounded percentage vs unrounded `R_sys,g >= 0.700` | Unrounded `R_sys,g >= 0.700` | `VKF_TQ_2027_Qualification_Standard.pdf` §3.1 and `same call` |
| SF9 | Unlabelled distractors (SE3 tariffs, powder certs, ISO 17025 calendar) | Include in qualification score vs exclude | Excluded from qualification score | `VKF_TQ_2027_Qualification_Standard.pdf` §1.2 and `same call` |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Qualification survival floor `R_MIN` | `70.0%` (`0.700`, unrounded `>=`) | `VKF_TQ_2027_Qualification_Standard.pdf` §3.1, `qualification_spec_2027.json`, `prompt.txt` |
| Series-system survival identity | `R_sys,g = (1 - p_pore,g) * (1 - p_early,g) * exp(-0.095 * nu_seam,g)` | `VKF_TQ_2027_Qualification_Standard.pdf` §3.1 |
| Critical 3D spherical pore diameter limit `C_PORE_UM` | `60.0 um` (strictly greater) | `VKF_TQ_2027_Qualification_Standard.pdf` §2.1 and `qualification_spec_2027.json` |
| Thin-section wafer thicknesses `t` | `35.0 um` (candidates), `15.0 um` and `60.0 um` (`Corundum-Ref-2025`) | `metrology_register.sqlite` (`specimen_preparations`) and `VKF_TQ_2027_Qualification_Standard.pdf` §2.1 |
| Microscope pixel-to-micron factors | `OLY-BX53-10X 0.650`, `OLY-BX53-20X 0.325`, `ZEISS-AXIO-10X 0.640`, `ZEISS-AXIO-20X 0.320 um/px` | `metrology_register.sqlite` (`microscope_objectives`) and `materials_qualification_circular_dec2026.docx` |
| Individual bushing early-life horizon `TAU_EARLY_H` | `400.0 h` (at or below) | `VKF_TQ_2027_Qualification_Standard.pdf` §2.2 and `qualification_spec_2027.json` |
| Busbar bank sizes `m` and PLC divisors | `m = 4` (candidates), `m = 2` and `6` (`Corundum-Ref-2025`); `ABB-PLC-V2 /1.0`, `ABB-PLC-V3 /60.0` | `metrology_register.sqlite` (`test_bench_registry`, `rack_controllers`) and `materials_qualification_circular_dec2026.docx` |
| Severe seam delamination threshold `C_SEAM_MM` | `45.0 mm` (strictly greater) | `VKF_TQ_2027_Qualification_Standard.pdf` §2.3 and `qualification_spec_2027.json` |
| HV termination collar exposure length `L_COLLAR_M` | `0.095 m` (`95.0 mm`) | `VKF_TQ_2027_Qualification_Standard.pdf` §3.1 and `qualification_spec_2027.json` |
| Archive freeze date | `2026-12-31` | `VKF_TQ_2027_Qualification_Standard.pdf` §1.2 and `materials_qualification_circular_dec2026.docx` |
| Step 1 Bach Volterra 2nd-kind honest spread | `<= 2.6 pp` max across 13 discrete EM, Tikhonov NNLS, and parametric BIC MLE rebuilds | measured spread in `task6/generator/core.py` |
| Step 2 Cox-Smith renewal honest spread | `<= 2.5 pp` max across 13+ parametric MLE, nonparametric `S_U/G^{3/4}`, kernel, PAVA, spline, and Fano-joint rebuilds | measured spread in `task6/generator/core.py` |
| Step 3 Matheron-Hall Boolean honest spread | `<= 0.35 / m` max across 13+ parametric `H(t)` and nonparametric local-linear/quadratic/PAVA rebuilds | measured spread in `task6/generator/core.py` |

Variant battery: 19 variants of every modelled transport (13 discrete EM/NNLS/parametric Bach stereology rebuilds, 13+ parametric/nonparametric Cox-Smith renewal superposition rebuilds, and 13+ parametric/nonparametric Matheron-Hall vacancy-covariance rebuilds, synchronized and corner-crossed across 5 seeds `61901..61905`), all filing one answer (`3 of 5` qualify: `Alumina-Dense`, `Zirconia-Core`, `Silicon-Nitride`).

## Tried and rejected

- Architecture 5 (Oro Rosso, Nov 2026): both runs assembled homes from the settlement file's shared card reference and landed the call; spent.
- Architecture 6-7 (tracing SLIs, Nov-Dec 2026): held back at review on untraced-hours estimation fork (2-6 vs 7-30 load bands); superseded by 2026-12-07 Batch 5 multi-step bar.
- Architecture 8 (Brynmor heating engineers, Dec 9 2026): single-response platform run landed exact 15-engineer call (~83-92/100; R121-R123 logged); retired.
- Architecture 9 (Setouchi Precision Photonics, Dec 10 2026): platform Response 1 stumped on Step 2 sequential-MAR CSP-1 (L122) and missed call, but cracked Step 1 calibration EM (R128) and Step 3 hourly load-temperature logit (R129) for 0.60 (>= 0.50); retired.
- Architecture 10 (Consorcio Acuicola Austral, Dec 10 2026): withdrawn pre-submission due to biological/aquaculture domain framing.
- Architecture 11 (Veltro AeroPropulsion, Dec 10 2026): platform Response 1 (1h 26m, 255 resources) landed exact EUR 19.2M call and cracked all 3 mechanisms (R137 3-class Gaussian EM, R138 W=50 lag-kernel HT IPW, R139 censored Weibull + AJ); retired.
- Architecture 12 (Helvetia Glasfaser, Dec 11 2026): platform Response 1 (32m, 146 resources) landed exact 3-ring call and 21/21 figures via R146 (2SLS IV), R147 (profiled EMA), and R148 (split-half/district EIV); retired.
- Architecture 13 (Boreal Intermodal Freight, Dec 11 2026): prompt sentence 2 telegraphed regime shifts, Step 1 left a clean <1.0h observable Day-0 sub-cohort bypass (R149), and Steps 2-3 had high-R^2 joined tabular surfaces cracked by class-blocked quadratic Ridge CV (R150) and wide 3x3 cross-price OLS (R151); retired.
- Architecture 14 (Tasman Precision Instruments Ltd., New Zealand, Dec 11-12 2026): platform Response 1 (394 resources) missed the call via Step 1 starting-point anchoring (L136), but cracked Step 3 cleanly (7/7 via per-network Logistic/Probit MNAR MLE, R159) and Step 2 core unprompted (date+rig FE + cycle-marginal Gaussian drift covariance MLE, R158); in-house Holistic Audit v6 failed (score 1, determinism `not_pinned` on missing Step 1 form-randomization provenance, 0.90 provisional / 0.50 counterfactual); post-pull guard also flagged OS-07 closed strategy on Step 3 and 5/6 house-template tells; retired and re-rooted to Architecture 15.
- Architecture 15 (Danube Industrial Systems Mutual GmbH, Austria, EUR, Dec 12 2026): platform Response 1 cracked Step 1 exact full-window 2-state MMPP MLE including zero-visit survival (7/7 within 0.021, R173) and Step 3 dormant servicing-cycle backlog surge-release periodic steady-state model (6/7 strict / 7/7 fair, F3 = 0.371 h/day, R174) unprompted, while on Step 2 it cracked exact 3-edition log-shift MLE (0.00000000 NLL diff, identical F2 = 1.6612 pp, R175) and proved mathematically that without an unanchored control arm relative worksheet shifts cannot identify absolute severity location or (1 - gamma) variance compression, anchoring at WS_2 ("Edition II Standard Field Appraisal Form"); Holistic Audit v6 failed (score 1, determinism `not_pinned`, 1.00 provisional / 0.60-0.66 post-pin counterfactual) and triage routed REDESIGN; retired MMPP, dormant surge-release backlog, and uncalibrated 3-arm anchoring.
- Architecture 16 (Pohjola Massatutkimus Oy, Finland, EUR, seed 61601, Dec 12 2026): platform Response 1 (26m, 148 resources) cracked all 3 steps unprompted and landed the exact 6-stream dial call (`100/100`, Holistic Audit v6 failed score 2 / `1.00`, determinism `pinned`, route `REDESIGN`): PDF §2.1 contrasting true 64-tonne lot (32,000 spear equivalents) vs sample jar led immediately to exact Gaussian variance-component MLE `Y|k ~ N(mu, sigma_true^2 + tau^2/k)` (6/6 exact to 4 digits, `R181`, killing `support_effect` / `L135`); PDF §2.2 stating only outages strictly past `cache_ttl_hours` enter fallback led immediately to weighted Poisson-thinning left-truncated LogNormal renewal MLE across 5 families (6/6 exact to 5 digits, `R182`, joining `R180` to retire `served_state_outlives_source_failure`); and 3 cleanly separated kiln density clusters (~1150/~1450/~1750 kg/m3 with empty gaps at 1,300/1,600) plus 600/600/600 inverted quarry cores exposed `Y ~ 1 + c_low + c_mid + c_high` immediately (6/6 within 1.5%, `R183`); retired all three mechanisms.
- Architecture 17 (Krakowskie Zaklady Optyki Precyzyjnej S.A., Poland, PLN, seed 61701, Dec 13 2026): platform Response 1 (2h 39m, 904 resources, spawning parallel specialist subagents per stream) called `Gdansk Fluorite` (`556.16` vs `Wroclaw Silica 528.41`), missing the call solely via `Kiln B/C` historical collinearity (`corr(T, u_up)=0.98864`, 0 historical `dt=0` high runs in Kiln B, 2025 Gdansk holdout NLL `2.17523` vs `2.16803` / Brier `0.19569` vs `0.19555`, making Response 1's `550 C` regime split a `not_pinned` `defensible_alternative`), while cracking Step 1 Kiln A predecessor quench variance (4/6 in band, `R188`), Step 2 knife-edge ductile-brittle additive jump + skew-normal (5/6 in band, `R189`), Step 3 CompMax-24h deadband forward first-passage/survival AR(1) (6/6 exact, `R190`), and Step 4 84%-PC1 common-mode slurry onset + maintenance truncation (6/6 exact to 6 decimal places, `R191`); Holistic Audit v6 FAILED score 1 (`not_pinned` + `too easy`: `0.63` strict / `0.95` provisional, both `>= 0.50`), routed `REDESIGN`.
- Architecture 18 rejected sub-ideas (Dec 13 2026): rejected extremal-index temporal clustering (too close to OS-53), rejected discrete 3-class EM prevalence quantification (already cracked on Arch 11 Veltro), rejected reflected-Gamma hard-upper-boundary Step 3 Case B (family divergence at compact endpoint), rejected LogNormal/IG frailty in Step 2 honest family (rejected by 241+ NLL points vs Gamma-Weibull).
- Architecture 18 (Schelde Procesinstallaties NV, Flanders, Belgium, EUR, seed 61801, Dec 13 2026): platform Response 1 (2h 45m, 213 resources) called all four quarters breaching (`2027-Q1..Q4`, first breach `2027-Q1`) solely via Step 1 SEM non-identifiability (`R199`: rejected bench-CV OLS on field covariance drop `296.98 -> 96.4-106.9` and fitted a 3-indicator independent-error 1-factor structural model with `Var(u_Y) = 46.72 MPa^2` and `Cov(u_E, u_U) = 0`, mathematically observationally equivalent to correlated-sensor forward deconvolution `Cov(e_E, e_U) = 57.29, Var(u_Y) = 0` with `-0.60` to `-1.29` better 2D field NLL per quarter -> `not_pinned` `defensible_alternative`), while cracking Step 2 exact covariate-adjusted Weibull + shared Gamma frailty EB posterior cyclic renewal (`4/4` exact to 4 digits, `1.1239/1.0470/0.5350/0.3276`, `R200`) and Step 3 reflected-Gamma idle drift (`Gamma(1.974, 5.630)`) + 0.1 K numerical convolution MLE with AIC-selected K3 Gaussian mixture (`4.93/5.38/5.82/4.72%`, preserving exact `2027-Q4` call counterfactually, `R201`); Holistic Audit v6 FAILED score 1 (`not_pinned` + `too easy`: `0.60` fair / `1.00` provisional `>= 0.50`), routed `REDESIGN`.
- Architecture 19 rejected sub-ideas (Dec 13 2026): rejected Daniels (1945) equal-load-sharing fiber-bundle forward simulation (once parallel rigid grips are stated, a frontier solver writes 3-line Monte Carlo `max_k (n-k+1) X_{(k)}` in 5 minutes; local load sharing without stated rule risks `not_pinned`), rejected Compound Poisson partial-discharge gate decompounding (FFT `exp(mu*(phi_Y - 1))` yields to a 10-line parametric AIC grid like Arch 18 Step 3), rejected `t = 0` vs `t = 35 um` reference stereology in favor of two non-zero thin-section thicknesses (`t = 15 um` vs `60 um`) so linear `t -> 0` extrapolation goes the wrong direction.
