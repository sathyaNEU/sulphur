# Holistic Audit v6 (Determinism Mode) Report: ag_task5 (v5)

## Executive Summary & Audit Status Lines
- **Overall Verdict:** `DETERMINISTIC`
- **Disposition / Recommendation:** `PROCEED (APPROVE)`
- **Step 0 (Pre-flight):** `PASS`
- **correctness:** `correct`
- **figures_checked:** `35/35` deciding cell figures (21 step rates + 7 combined totals + 7 threshold margins), `7/7` Redesign/Monitoring designations, `4/4` Primary Risk Channels, `12/12` control totals, `3/3` held-out 2026 falsification checks (F1, F2, F3), `6/6` author valid routes, `2/2` author shortcut routes, and `4/4` independence-lattice rows.
- **mismatches:** `0` material mismatches (all 35 deciding figures, all 7 designations, and all 4 primary channels match the author's written answer to 2 decimal places, max abs diff `<= 0.0049`). Two non-deciding narrative figures differ trivially by minor secondary convention (`F3` Linear-T shortcut MSE `13.226` vs author `14.264`, both >23x worse than model `0.569`; `V_J1` Chapman stratum + BadgeKM EOM + QuadWear gives `PUMP-02 26.75` vs author `26.55`, both well above 20.00).
- **decision_reproduces:** `true`
- **determinism:** `pinned`
- **unpinned_forks:** `0` (0 designation flips and 0 primary-channel flips across 55+ individual adversarial forks, 1,512 judge Cartesian cross-step combinations, 2,057 generator Cartesian combinations, stacked worst-corner stress tests, and all 6 +/-5% component perturbations; 0 forks move any graded figure outside a fair rubric band).
- **giveaway_check:** `PASS` (zero PDF, Excel, or CSV signposting, zero hidden sheets/comments/formulas, zero leaked answers or method names across all 19 input files).

## Step 0: Completeness & Scope Check (`PASS`)
1. **Answer present:** Final Recommendation, Supplementary Questions (all 21 cell-step figures with bands), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes + 2 tempting wrong approaches with quantitative claims and pins) are all complete and concrete.
2. **Inputs belong to this task:** All 19 files belong to Lindholmen Precision Assembly AB (Gothenburg, Sweden), covering all 7 canonical assembly cells (`VALV-01`, `PUMP-02`, `ACTU-03`, `GEAR-04`, `SENS-05`, `HYDR-06`, `SEAL-07`), Q1-2024 legacy codes (`LPA-C1`..`LPA-C7`), 2024-2026 operating records, and 2027 approved/draft schedules, plus 3 realistic non-ergonomic distractors (`LPA_Facility_Energy_Audit_2026.pdf`, `gothenburg_warehouse_pallet_shipments_2026.xlsx`, `plant_compressed_air_telemetry_2026.csv`).

## Part A: Solution Correctness (`correct`)

All figures were independently derived from scratch in `/tmp/holistic-ag_task5/work/` reading only `/tmp/holistic-ag_task5/inputs/`.

### A.1 Control Totals Verification
| Control Item | Independent Code | Author Claim | Status |
|---|---|---|---|
| `mes_batch_run_log_2024_2026.csv` raw / exact dups / clean | 107,211 / 195 / 107,016 | 195 dups / 107,016 clean | EXACT |
| `badge_shift_attendance_log_2024_2026.csv` raw / exact dups / clean | 133,510 / 215 / 133,295 | 215 dups / 133,295 clean | EXACT |
| MES `operator_hours` vs Badge `shift_hours` (2024-2026, all 21 cell-years) | 1,066,360.0 / 1,066,360.0 (ratio 1.0000) | reconciles 1.0000 | EXACT |
| `ehs_ergonomic_incident_log_2024_2026.csv` rows | 5,345 (0 dups, 100% officer match to roster) | 5,345 | EXACT |
| `ehs_officer_roster_2024_2026.csv` rows / officers | 1,092 (156 wks x 7 cells) / 12 officers | 1,092 / 12 officers | EXACT |
| `plant_safety_calendar_2024_2026.csv` lock dates | 12 quarterly lock dates | 12 quarterly lock dates | EXACT |
| `occupational_clinic_referrals_2024_2026.csv` acute MSD / rehab / non-MSD | 4,404 / 1,921 / 1,850 (exact 3,313 EHS matches, 100% severity agreement) | 4,404 / 1,921 / 1,850 | EXACT |
| `training_qualification_register_2026.csv` certs / Dec-2026 active seats | 374 certs; active seats match `2027_Cell_Targets` 7/7 | 374 certs | EXACT |
| `qa_assembly_defect_log_2024_2026.csv` cognitive defects | 7,286 | 7,286 | EXACT |
| `tool_maintenance_work_orders_2024_2026.csv` overhaul / routine | 3,412 `PREVENTIVE_OVERHAUL` / 1,989 routine | 3,412 / 1,989 | EXACT |
| `tool_vibration_spot_checks_2024_2026.csv` / `tool_vibration_incident_log_2024_2026.csv` | 2,940 / 4,935 (71.9% spot-checks within 18d of overhaul) | 2,940 / 4,935 (71.9% <=18d) | EXACT |
| `capital_ergonomics_plan_2027.xlsx` approved / draft weekly rows; 2027 planned hours | 364 `APPROVED_2027` / 156 `DRAFT_2026` (3 draft plans); 451,200 hrs | 3 draft plans / 156 rows dropped; 451,200 hrs | EXACT |

### A.2 Model Parameters Verification (Steps 1, 2, 3)
- **Step 1 (Dual-system CR MLE):** `p_cl_fa = 0.4409` (author `0.441`), `p_ehs_sev = 0.9528` (`0.953`), `p_cl_sev = 0.8799` (`0.880`), lock multipliers `0.2577` (`0.258`) in 0-7d and `0.5517` (`0.552`) in 8-21d, strict (`OFF-01..06`) vs standard (`OFF-07..12`) mean base capture `0.3619` (`0.362`) vs `0.9222` (`0.922`), `beta_H = 1.5856` (`1.586`), `beta_sev = 1.7842` (`1.784`), `beta_naive = 0.7098` (`0.710`), `beta_union = 1.1757` (`1.176`), 1D raw EHS `4.88` vs `4.96`.
- **Step 2 (Cert-vintage survival MLE + exponential learning curve):** Annual cell attrition `ACTU-03 48.02%`, `SEAL-07 28.51%`, `PUMP-02 11.87%`, `GEAR-04 11.10%`, `VALV-01 7.71%`, `HYDR-06 6.47%`, `SENS-05 6.22%`, plant pooled `17.47%`; learning curve `err_asym = 3.4985` (`3.4986`), `err_nov = 27.6772` (`27.6773`), `tau = 151.48` (`151.47`).
- **Step 3 (Post-overhaul power wear + convex A(8) hinge MLE):** Bearing wear `a_hv(u) = 2.8588 + 5.7502 * (u/180)^1.8694`, `R^2 = 0.8900` (all-WO reset `R^2 = 0.4700`); convex dose-response `r_base = 2.2852` (`2.285`), `k_dose = 5.0870` (`5.087`), `a8_thresh = 2.4637` (`2.464`), `p_dose = 1.6866` (`1.687`); `SENS-05` peak `A(8) = 6.84` m/s^2 across `21` weeks above threshold.

### A.3 Exact Numeric Verification Table (2027 Projected Rates per 1,000 Planned Operator-Hours)
| Cell | S1 Repro (Author) | S2 Repro (Author) | S3 Repro (Author) | Total Repro (Author) | Margin vs 20.00 | Designation (Author) | Primary Risk Channel (Lead) | Status |
|---|---:|---:|---:|---:|---:|---|---|---|
| `PUMP-02` | 18.44 (18.44) | 6.10 (6.10) | 2.30 (2.30) | 26.84 (26.84) | +6.84 (+6.84) | Redesign (Redesign) | Musculoskeletal Overexertion (+12.34) | EXACT |
| `VALV-01` | 16.77 (16.77) | 5.63 (5.63) | 2.30 (2.30) | 24.70 (24.70) | +4.70 (+4.70) | Redesign (Redesign) | Musculoskeletal Overexertion (+11.15) | EXACT |
| `SENS-05` | 5.19 (5.19) | 4.58 (4.58) | 13.74 (13.74) | 23.51 (23.51) | +3.51 (+3.51) | Redesign (Redesign) | Hand-Arm Tooling (+8.55) | EXACT |
| `ACTU-03` | 3.67 (3.67) | 15.50 (15.50) | 2.29 (2.29) | 21.45 (21.45) | +1.45 (+1.45) | Redesign (Redesign) | Cognitive Assembly Error (+11.82) | EXACT |
| `SEAL-07` | 5.66 (5.66) | 9.57 (9.57) | 2.72 (2.72) | 17.95 (17.95) | -2.05 (-2.05) | Monitoring (Monitoring) | N/A (Monitoring) | EXACT |
| `HYDR-06` | 5.59 (5.59) | 6.59 (6.59) | 2.86 (2.86) | 15.04 (15.04) | -4.96 (-4.96) | Monitoring (Monitoring) | N/A (Monitoring) | EXACT |
| `GEAR-04` | 4.25 (4.25) | 5.73 (5.73) | 2.39 (2.39) | 12.37 (12.37) | -7.63 (-7.63) | Monitoring (Monitoring) | N/A (Monitoring) | EXACT |

### A.4 Held-Out 2026 Falsification Checks (F1, F2, F3) & Independence Lattice
- **F1 (2026 cell x lock_band clinic-anchored MSD, n=21):** Joint CR MLE `MSE 1.707 / MAE 0.821` vs Naive Union `5.325`, Raw EHS Poisson `14.339`, Trailing `18.278`.
- **F2 (2026 Dec-2025 cohort exits, n=7):** Cert-Survival `Brier MSE 0.0026 / MAE 0.0415` (Badge KM `0.0012`) vs Pooled flat `0.0264` and Zero attrition `0.0606`.
- **F3 (2026 cell-month vibration, n=84):** Convex `A(8)` `MSE 0.5695 / RMSE 0.7546` vs Mean-`A(8)` plug-in `8.9538`, Linear tool-hours `13.226`, Trailing `38.1348`.
- **Independence Lattice:** Omit Step 1 only -> `PUMP-02 13.94`, `VALV-01 16.67` (Mon); Omit Step 2 only -> `ACTU-03 18.32` (Mon); Omit Step 3 only -> `SENS-05 12.74` (Mon); Omit all 3 (`rigorous`) -> misses all 4 Redesign cells; `direct` trailing 2026 -> misses all 4 Redesign cells and flags `HYDR-06 29.72` false Redesign.

## Part B: Determinism & Robustness (`pinned`)

### B.1 Adversarial Fork Coverage (55+ Individual Forks + 1,512 Cross-Step Cartesian Combinations)
- **Step 1 (24 forks tested):** Joint CR MLE, separate FA/SV union-offset, clinic-anchored Poisson (sep & joint HT), severe-tier invariance scaling, logistic-link CR, log-linear CR, continuous days-to-lock CR (28d mult/logit), 2-cluster officer CR, 4 lock bands, cell-specific `p_cl_fa`, Chapman stratum CR, EHS-offset, Horvitz-Thompson cell-week, simultaneous 6-cell Poisson-Multinomial MLE, 2025-2026 only CR, badge-hours denominator, batch-count heavy share, cell-specific `beta_H`, separate 3-tier capture, clinic `visit_date` linkage (`visit_date == onset_date` for 4,404/4,404 acute rows). **0 designation flips, 0 primary-channel flips.**
- **Step 2 (19 forks tested):** Cert-survival (integer months & exact calendar days), Badge-exit KM (24-26 & 25-26), SOM & EOM exit timing, historical 20.0 cadence, Wright power law with asymptote, natural spline LC, 12-bin empirical LC, Cell-FE multiplicative & additive LC, 2025-2026 LC, cumulative hours, start/end evaluation, Q1 ramp, and multi-axis stacked `BadgeKM + Wright+Asym + EOM` and `CellFE_Mult + EOM`. **0 designation flips, 0 primary-channel flips.**
- **Step 3 (16 forks tested):** Power/quadratic/cubic/binned bearing wear, free-threshold power hinge, statutory `2.50 m/s^2` hinge, quadratic hinge, smooth softplus, natural quadratic `A(8)` spline, 16-bin empirical `A(8)` linear interp, consistent `u_start` / week-index age, daily-within-week 365-day integration, proper daily fit (zero dropped events), 2025-2026 fit, and LRT-rejected restrictions. **0 designation flips, 0 primary-channel flips.**

### B.2 Cartesian Cross-Step Sensitivity (14 x 12 x 9 = 1,512 Combinations) & Perturbations
- **Designation Flips:** `0 / 1,512` (0.00%).
- **Primary-Channel Flips:** `0 / 1,512` (0.00%).
- **+/-5% Component Perturbations (all 6):** `0 / 6` designation or primary-channel flips.
- **Per-Cell Cartesian Ranges:** `PUMP-02` `[25.20, 29.52]` (worst gap `+5.20`, min lead `11.04`); `VALV-01` `[23.92, 26.91]` (`+3.92`, `10.63`); `SENS-05` `[22.66, 24.49]` (`+2.66`, `8.28`); `ACTU-03` `[20.21, 21.64]` (`+0.21`, `10.89`; even stacking `SevInv + CellFE_Mult + EOM + QuadFree` gives `20.003 >= 20.00`); `SEAL-07` `[17.55, 18.88]` (`-1.12`); `HYDR-06` `[14.37, 15.78]` (`-4.22`); `GEAR-04` `[11.44, 13.29]` (`-6.71`).

### B.3 Reproducibility & Giveaway Check (`PASS`)
- Deterministic smooth MLE/NLS across all three steps (max start-point perturbation diff `<= 4.6e-6`).
- Zero PDF, Excel, or CSV signposting; zero hidden sheets, comments, or synthetic metadata tells across all 19 files.

## Final Verdict & Non-Blocking Improvement Notes
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `PROCEED (APPROVE)` (zero `must_fix` items).
- **Non-blocking `improve` notes:** (1) Stacking three valid Step 2 choices (`BadgeKM + Wright+Asym + EOM`) sits `0.08-0.18` below lower bounds on three non-deciding cells (`VALV-01`, `PUMP-02`, `SENS-05`) and `ClinicAnchored_JointHT` sits `0.10` below `PUMP-02` S1 lower bound; all deciding calls and primary channels remain 100% invariant. (2) Under extreme multi-step Cartesian stacking, `ACTU-03` and `SEAL-07` have worst-case margins narrower than half their spread (0 flips across all 1,512 combinations). (3) Two secondary prose shortcut/joint numbers (`F3` linear MSE `13.226` vs `14.264`; `V_J1` `PUMP-02` `26.75` vs `26.55`) reflect minor secondary coding conventions without affecting any graded figure or call.
