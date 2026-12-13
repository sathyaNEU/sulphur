# Holistic Audit v6 (Determinism Mode) — task6 Architecture 17

- **Date:** 2026-12-13
- **Mode:** Pre-platform determinism mode (`holistic.py task6 --mode determinism`, staged in `/tmp/holistic_task6_v17`, executed strictly in foreground via independent `python3 -I` scripts)
- **Verdict:** **DETERMINISTIC — APPROVE**
- **Correctness:** **passed** (0 errors across all 366 answer-block figures, 24 single-step forecasts, 6 composite burdens, 4 holdout checks `F1-F4`, LibreOffice Calc live-formula workbook, and 7-slide briefing deck)
- **Determinism:** **pinned** (`0` call flips across 26 independent adversarial forks, `0 / 20,736` flips across the `12^4` honest Cartesian family, `0` conflicting duplicates, `0` unpinned definitional forks, `5/5` multi-seed invariance `61701..61705`)
- **Depth level:** **Level 5** (4 independent hard steps, 17.5 pts each = 70.0 + 15.0 Rec + 10.0 IF; one lost = 62, any two lost = 45 <= 45, reflex = 10 <= 35)
- **Must-fix:** **None** (1 minor band polish identified during audit — clamping `Lublin Zinc` M1 lower band from `-0.4` to physical `0.0` — fixed immediately in `results.py`, rebuilt cleanly, and re-verified)

## Scoped Artifact Checksums (MD5)

- `task6/prompt.txt`: `67fd5d25f8d48fd68073886385eb92fa`
- `task6/target.zip`: `0ae368a16d7cf0c59cee94dc491f96bf`
- `task6/golden.zip`: `2bb9d2bce9da59059614ee8e9c1dd70b`
- `task6/submission.md`: `1cc146292e9b0fc2079d4901f71bb73c`

## Step 0 — Input Pack Hygiene & Exact Conformance Verification

Independently inspected all 14 files in `/tmp/holistic_task6_v17/inputs/` using isolated `python3 -I`:

1. **Duplicate identity (SF10):** All six operational logs contain strictly byte-identical handover duplicates (`conflicting_dups = 0` on every file):
   - `annealing_birefringence_blanks_2023_2025.csv`: 28,320 raw -> 28,080 unique (`240` exact dups, `0` conflicts)
   - `kiln_chamber_run_sequence_2023_2025.csv`: 960 raw -> 936 unique (`24` exact dups, `0` conflicts)
   - `grinding_crack_runs_2023_2025.csv`: 22,110 raw -> 21,900 unique (`210` exact dups, `0` conflicts)
   - `wavefront_historian_events_2023_2025.csv`: 27,853 raw -> 27,593 unique (`260` exact dups, `0` conflicts)
   - `polishing_scratch_episodes_2023_2025.csv`: 396 raw -> 381 unique (`15` exact dups, `0` conflicts)
   - `slurry_loop_particle_telemetry_2023_2025.csv`: 79,252 raw -> 78,912 unique (`340` exact dups, `0` conflicts)
   - Keep-first and keep-last deduplication are 100% identical.
2. **Schedule provenance (SF1):** `kiln_campaign_schedule_2026.csv` holds 312 `RATIFIED` (`2025-12-12`) + 312 `PRELIMINARY` (`2025-10-08`) rows; `grinding_slurry_schedule_2026.csv` holds 24 `RATIFIED` + 24 `PRELIMINARY` rows. Quarterly `planned_blanks_k` volumes are uniform across Q1-Q4 for every line (`2.60k, 3.20k, 4.20k, 2.45k, 2.40k, 4.20k`), making equal-weighted and volume-weighted quarterly averages mathematically identical.
3. **Commercial ledger exclusions (SF9):** `polish_industrial_power_tariffs_2023_2025.csv` and `kzop_cullet_and_pad_inventory_2023_2025.xlsx` are explicitly excluded from `B_g` by `kzop_2026_overhaul_notice.pdf` section 3.1 and `krakow_metrology_review_minutes_dec2025.docx` section 3.

## Part A — Correctness & Deliverable Consistency

- **Independent recomputation (`verify.py` + `audit_v6.py`):** Zero-shared-code recomputation strictly from `inputs/` lands `Wroclaw Silica` #1 (`530.79 PLN k` vs runner-up `Tarnow Flint 495.16 PLN k`, margin `+35.63 PLN k`) with all 24 component figures strictly inside their published bands and exact 15-digit likelihood agreement on the Step 3 censored-Markov AR(1) likelihood (`20281.64231665806` vs `20281.64231665805`).
- **Answer blocks (`steps_block_check.py` + `figures_check.py`):** 4 independent steps ending on `Result:` lines + `Combine` + 6 valid routes + 2 tempting wrong approaches; 366 of 366 figures match `generator/figures.json` with 0 absent; Final Recommendation contains zero figures in sentence 1 and strictly single-step figures thereafter (no Combine figure graded across steps).
- **Golden deliverables (`checks.py` + visual inspection):** LibreOffice Calc headless recalculation of `kzop_2026_overhaul_selection_workbook.xlsx` reports 0 formula errors and exact `< 0.05` agreement with `figures.json` across all 9 tabs; `kzop_2026_metrology_review_briefing.pptx` (7 slides, visually inspected via LibreOffice + `pdftoppm`) states the `Wroclaw Silica` call upfront on Slide 1 and Slide 7 with zero chart-legend overlaps and zero em/en dashes.

## Part B — Determinism & Adversarial Fork Battery (26 Forks Tested, 0 Flips)

Every honest definitional, covariate, window, quadrature, weighting, and rounding fork was executed directly on `/tmp/holistic_task6_v17/inputs/`:

| Fork Category | Specific Fork Tested | Winner Called | Margin vs #2 (PLN k) | Flip? |
|---|---|---|---|---|
| Step 1 Init | Reset 2026 initial `prev_T` to `540 C` instead of 2025 carry-over | Wroclaw Silica | +35.68 (vs Tarnow Flint) | No |
| Step 1 Covariate | Include `blank_diam_mm` in asymmetric location-scale MLE | Wroclaw Silica | +34.99 (vs Tarnow Flint) | No |
| Step 1 Location | Free `beta_dn` cool-down mean slope | Wroclaw Silica | +38.61 (vs Tarnow Flint) | No |
| Step 1 Tail | Heavy-tailed Student-t (`df=12`) asymmetric location-scale MLE | Wroclaw Silica | +30.09 (vs Tarnow Flint) | No |
| Step 1 Window | 2024-2025 two-year recency window only | Wroclaw Silica | +34.57 (vs Tarnow Flint) | No |
| Step 2 Covariates | Include `spindle_load_kw` + `binder_viscosity_cp` in ductile baseline | Wroclaw Silica | +36.15 (vs Tarnow Flint) | No |
| Step 2 Weights | Volume-weighted vs equal-weighted 2026 quarters | Wroclaw Silica | +35.68 (vs Tarnow Flint) | No |
| Step 2 Window | 2024-2025 two-year recency window only | Wroclaw Silica | +27.98 (vs Tarnow Flint) | No |
| Step 3 Battery | 12 censored-Markov quadrature/delta/MC/window specs (`M=15..27`) | Wroclaw Silica | >= +32.10 (0/12 flips) | No |
| Step 4 Scope | Restrict onset search to `affected_lines` only | Wroclaw Silica | +35.63 (vs Tarnow Flint) | No |
| Step 4 Lookback | Pre-alarm lookback `8` ticks or `12` ticks (vs `10`) | Wroclaw Silica | +35.63 (vs Tarnow Flint) | No |
| Step 4 Covariate | Regress out `loop_pressure_bar` prior to common-mode stripping | Wroclaw Silica | +35.63 (vs Tarnow Flint) | No |
| Step 4 Estimator | Trimmed-mean CM + SD (`z0=3.0`); Mean CM + MAD (`z0=4.0`) | Wroclaw Silica | +35.63 (vs Tarnow Flint) | No |
| Step 4 Window | 2024-2025 two-year recency window (annualized over 2 yrs) | Wroclaw Silica | +45.86 (vs Tarnow Flint) | No |
| Combine Rounding | Round component inputs to 0, 1, or 2 decimal places before `B_g` | Wroclaw Silica | +35.44 to +35.68 | No |
| Combine Weights | +/- 15% unit-weight shocks on each of `W1, W2, W3, W4` (8 cases) | Wroclaw Silica | +21.44 to +49.55 | No |
| Full Cartesian | All `12^4 = 20,736` honest cross-step combinations | Wroclaw Silica | min +21.33 (vs Tarnow Flint) | No |

### Why Shortcut Routes Are Ruled Out (Not Defensible Alternatives)

Every single-step shortcut that flips the winner (`Krakow Crown` on S1, `Tarnow Flint` on S2, `Gdansk Fluorite` on S3, `Poznan Barium` on S4) is decisively refuted on observable 2025 held-out operational outcomes pinned by `kzop_2026_overhaul_notice.pdf` section 3.2:
- **F1 (Step 1):** 2025 ramp-regime RMSE `15.61` (golden) vs `71.73` (homoskedastic OLS, `4.6x` worse), `66.96` (symmetric `|dT|` var, `4.3x` worse), `38.62` (within-line lag, `2.5x` worse).
- **F2 (Step 2):** 2025 crossing downfeed-quartile RMSE `19.98` (golden) vs `83.54` (multiplicative `log(Y)`, `4.2x` worse) and `168.15` (no-crossing smooth, `8.4x` worse).
- **F3 (Step 3):** 2025 historian inter-event wait duration RMSE `0.160 h` (golden) vs `0.948 h` (forward-fill AR(1), `5.9x` worse) and `3.219 h` (uncensored OU MLE, `20.1x` worse).
- **F4 (Step 4):** 2025 scheduled-maintenance shutdown loop clearance `94.5%` (`0.0%` false clearances, `+3.96 sigma` drop) vs `57.8%` (`48.9%` false clearances, `+1.47 sigma` drop) for `initial_alarm_line` and `85.4%` (`16.9%` false) for demeaned unstripped onset.

### Final Disposition

**DETERMINISTIC — APPROVE.** Zero blocking findings, zero must-fix items remaining, ready for `READY` commit and platform upload.
