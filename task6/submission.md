## Tags
Domain: General Statistics & Data Science
Subdomain: Exploratory Data Analysis & Distribution Assessment
Task type: Production-line quality distribution modeling and overhaul allocation
Analysis type: Descriptive & Distribution

## Final Recommendation
Assign Krakowskie Zaklady Optyki Precyzyjnej's single 2026 metrology overhaul slot to Wroclaw Silica, rejecting overhaul allocation to Tarnow Flint, Gdansk Fluorite, Krakow Crown, Poznan Barium, and Lublin Zinc.
Under the ratified 2026 production schedules, Wroclaw Silica projects 212.9 annealing birefringence rejects per 1,000 finished blanks, 432.1 grinding sub-surface crack rejects per 1,000 finished blanks, 166.6 sustained 3-hour wavefront exceedance hours per 1,000 active operating hours, and 224.3 line-originated slurry-contamination scratch blanks per 1,000 planned blanks.
Across the five retained lines, Tarnow Flint posts 604.1 grinding crack rejects alongside 19.5 birefringence rejects and 96.5 wavefront hours, Gdansk Fluorite posts 403.4 originated scratch blanks alongside 56.5 wavefront hours, Krakow Crown posts 199.9 wavefront hours alongside 43.8 birefringence rejects, Poznan Barium posts 301.1 originated scratch blanks alongside 27.9 birefringence rejects, and Lublin Zinc remains lowest across all four defect distributions.

## How is each model stumped?

### Independent step 1: Projected 2026 annealing birefringence exceedance rates (> 18.0 nm/cm per 1,000 finished blanks)

**Where it fails.** Response 1 filed Gdansk Fluorite at 257.464270 per 1,000 blanks (golden 102.9, band 96.5 to 109.4) and Lublin Zinc at 7.625505 (golden 0.6, band 0.0 to 1.6), while landing the other four lines inside band (Wroclaw Silica 221.990596, Krakow Crown 40.202033, Tarnow Flint 20.339704, Poznan Barium 28.610934). Although Response 1 recognized predecessor-driven variance inflation inside Kiln A, it split Kiln B and Kiln C on soak temperature alone rather than applying the shared-chamber thermal-step mechanism uniformly across all three kilns: "B/C split at 550 C (historical clusters end 545.33, resume 558.00); low B/C σ decreases log-linearly with soak; means carry soak/dwell slopes; apparent line-switch terms rejected as soak-cluster confounding." That inflated Gdansk Fluorite by +154.55 per 1,000 blanks and flipped the overhaul call from Wroclaw Silica (530.79 PLN k) to Gdansk Fluorite (556.160984 PLN k vs Wroclaw Silica 528.408226 PLN k).

**Why it's fair.** The physical shared-chamber layout across all three annealing chambers (Kiln A, Kiln B, Kiln C) sits openly in `kzop_2026_overhaul_notice.pdf` section 2.1, `krakow_metrology_review_minutes_dec2025.docx` section 2, `kiln_chamber_run_sequence_2023_2025.csv` (936 chamber runs), `annealing_birefringence_blanks_2023_2025.csv` (28,080 blanks), and `kiln_campaign_schedule_2026.csv` (312 ratified runs). However, post-run triage and Holistic Audit v6 also documented an identifiability defect in Kiln B history: because Kiln B alternated 568 C and 540 C across 2023-2025 with zero historical flat high-temperature runs (`corr(T, u_up) = 0.98864`), Response 1's 550 C regime split achieved nearly identical 2025 Gdansk holdout calibration (NLL 2.17523 vs golden 2.16803; Brier 0.19569 vs 0.19555) and diverged only when the 2026 schedule moved Gdansk Fluorite onto flat `dt = 0` runs, making the Step 1 call flip a `defensible_alternative` (`not_pinned`) rather than a clean analytical stump.

**Why it takes reasoning.** Identifying asymmetric cool-down variance inflation alongside warm-up mean shifts across interleaved shared-chamber schedules requires testing whether a single physical chamber-ramp law generalizes across all three chambers rather than fitting chamber-specific temperature cutoffs. Even after spotting "predecessor-driven variance inflation, not a mean switch" in Kiln A, stopping at a binary post-high indicator in Kiln A and a 550 C temperature split in Kiln B/C produces the wrong 2026 Gdansk projection (257.46 vs 102.9) and reverses the overhaul decision.

**Independence and overall outcome.** Response 1 landed Independent step 3 (6/6 in band via forward first-passage/survival Gaussian AR(1) MLE), Independent step 4 (6/6 exact to six decimals via unaffected-line common-mode stripping and maintenance-checked onset), and Independent step 2 (5/6 in band via ductile-limit profile-NLL additive jump and skew-normal residuals), and missed only Independent step 1 on Gdansk Fluorite and Lublin Zinc (calling Gdansk Fluorite at 556.160984 PLN k instead of Wroclaw Silica at 530.79 PLN k). Because Response 1 solved three of four independent steps (0.63 strict / 0.95 fair on Holistic Audit v6, well above the 0.50 bar) and its sole call flip stemmed from Kiln B historical collinearity rather than a clean analytical stump, Architecture 17 does not meet the bar and routes to REDESIGN.

## Supplementary Questions

### kzop_2026_overhaul_selection_workbook.xlsx
Nine-tab engineering workbook holding the line ranking, archive audit, four fitted 2026 distribution schedules, 2025 holdout checks, and sensitivity tables.

1. Projected 2026 annealing birefringence exceedance rates strictly above 18.0 nm/cm per 1,000 finished blanks (sheet Kiln Annealing):
   a. Krakow Crown: 43.8 per 1,000 finished blanks (band 38.0 to 49.5).
   b. Tarnow Flint: 19.5 per 1,000 finished blanks (band 16.9 to 22.2).
   c. Wroclaw Silica: 212.9 per 1,000 finished blanks (band 197.8 to 228.0).
   d. Gdansk Fluorite: 102.9 per 1,000 finished blanks (band 96.5 to 109.4).
   e. Poznan Barium: 27.9 per 1,000 finished blanks (band 23.5 to 32.4).
   f. Lublin Zinc: 0.6 per 1,000 finished blanks (band 0.0 to 1.6).

2. Projected 2026 grinding sub-surface micro-crack exceedance rates strictly above 12.0 um per 1,000 finished blanks (sheet Grinding Cracks):
   a. Krakow Crown: 340.1 per 1,000 finished blanks (band 321.5 to 358.8).
   b. Tarnow Flint: 604.1 per 1,000 finished blanks (band 579.4 to 628.9).
   c. Wroclaw Silica: 432.1 per 1,000 finished blanks (band 398.6 to 465.6).
   d. Gdansk Fluorite: 377.9 per 1,000 finished blanks (band 363.1 to 392.6).
   e. Poznan Barium: 333.3 per 1,000 finished blanks (band 319.5 to 347.2).
   f. Lublin Zinc: 33.3 per 1,000 finished blanks (band 28.4 to 38.2).

3. Projected 2026 sustained 3-hour laser wavefront-RMS exceedance rates strictly above 43.0 nm per 1,000 active operating hours (sheet Wavefront Stability):
   a. Krakow Crown: 199.9 per 1,000 active operating hours (band 193.9 to 205.9).
   b. Tarnow Flint: 96.5 per 1,000 active operating hours (band 93.6 to 99.4).
   c. Wroclaw Silica: 166.6 per 1,000 active operating hours (band 161.6 to 171.6).
   d. Gdansk Fluorite: 56.5 per 1,000 active operating hours (band 54.8 to 58.2).
   e. Poznan Barium: 176.1 per 1,000 active operating hours (band 169.8 to 182.4).
   f. Lublin Zinc: 45.7 per 1,000 active operating hours (band 44.2 to 47.3).

4. Projected 2026 line-originated slurry-contamination scratch scrap rates per 1,000 planned finished blanks (sheet Slurry Loop Onset):
   a. Krakow Crown: 344.4 per 1,000 planned blanks (band 334.0 to 354.7).
   b. Tarnow Flint: 219.3 per 1,000 planned blanks (band 212.7 to 225.8).
   c. Wroclaw Silica: 224.3 per 1,000 planned blanks (band 217.6 to 231.0).
   d. Gdansk Fluorite: 403.4 per 1,000 planned blanks (band 391.3 to 415.5).
   e. Poznan Barium: 301.1 per 1,000 planned blanks (band 292.0 to 310.1).
   f. Lublin Zinc: 82.3 per 1,000 planned blanks (band 75.5 to 89.1).

### kzop_2026_metrology_review_briefing.pptx
Seven-slide executive briefing deck opening on Slide 1 with the Wroclaw Silica overhaul call and charting all four fitted 2026 defect distributions, 2025 holdout verification checks, and sensitivity comparisons.

## Step-by-Step

Independent step 1: Projected 2026 annealing birefringence exceedance rates (> 18.0 nm/cm per 1,000 finished blanks)
1. Conformed `annealing_birefringence_blanks_2023_2025.csv` (28,080 unique blank inspections after removing 240 duplicate `blank_id` rows) and `kiln_chamber_run_sequence_2023_2025.csv` (936 unique chamber runs) in chronological `chamber_seq` order across Kiln A, Kiln B, and Kiln C, then filtered `kiln_campaign_schedule_2026.csv` to the 312 ratified 2026 runs (52 runs per line) per `kzop_2026_overhaul_notice.pdf` section 1.2.
2. Computed physical inter-run thermal steps from the immediately preceding run in the same shared chamber (`u_up = max(0, T_curr - T_prev)` and `u_dn = max(0, T_prev - T_curr)`). While cool-down temperature drops produce no shift in mean birefringence, conditional residual variance expands asymmetrically with squared cool-down drop (`sig0^2 + phi_dn * u_dn^2`) whereas warm-up steps shift only the mean.
3. Fitted per-line asymmetric Gaussian location-scale MLEs across all 28,080 blanks and integrated exact tail probability strictly above 18.0 nm/cm across each line's 52 ratified 2026 runs. By contrast, hurried homoskedastic OLS drops cool-down steps and predicts 45.4 on Wroclaw Silica and 244.8 on Krakow Crown, while symmetric absolute-step variance inflates Krakow Crown to 259.5; the chronological 2023-2024 to 2025 chamber ramp-regime check rules out both rivals (RMSE 15.61 vs 71.73 homoskedastic, 66.96 symmetric variance, and 38.62 within-line lag).
4. Result: Expected 2026 annealing birefringence rejects (> 18.0 nm/cm) per 1,000 finished blanks: Krakow Crown 43.8 (band 38.0 to 49.5); Tarnow Flint 19.5 (band 16.9 to 22.2); Wroclaw Silica 212.9 (band 197.8 to 228.0); Gdansk Fluorite 102.9 (band 96.5 to 109.4); Poznan Barium 27.9 (band 23.5 to 32.4); Lublin Zinc 0.6 (band 0.0 to 1.6).

Independent step 2: Projected 2026 grinding sub-surface crack exceedance rates (> 12.0 um per 1,000 finished blanks)
1. Conformed `grinding_crack_runs_2023_2025.csv` (21,900 unique runs after removing 210 duplicate `grind_run_id` rows), joined `slurry_lot_certificates_2023_2025.csv` (228 certified lots) on `slurry_lot_id` to recover each batch's `ductile_limit_ms`, and filtered `grinding_slurry_schedule_2026.csv` to the 24 ratified 2026 quarterly allocations per `kzop_2026_overhaul_notice.pdf` section 1.2.
2. Partitioned historical runs into ductile operation (`wheel_speed_ms <= ductile_limit_ms`) and brittle-crossing operation (`wheel_speed_ms > ductile_limit_ms`). On ductile runs, crack depth follows a LogNormal baseline in downfeed and wheel speed; on crossing runs, brittle fracture convolves an additive Normal crack increment in microns onto the LogNormal ductile baseline rather than multiplying crack depth proportionally in log space.
3. Fitted per-line LogNormal ductile baselines and exact Gauss-Hermite additive convolution MLEs on crossing runs, then integrated exact probability strictly above 12.0 um equal-weighted across each line's four ratified 2026 quarters. By contrast, hurried multiplicative `log(Y)` crossing regression overstates high-downfeed Tarnow Flint at 753.5 (vs 604.1) and understates Wroclaw Silica at 246.8 (vs 432.1), while ignoring slurry crossing drops Wroclaw Silica to 206.0; the chronological 2025 crossing downfeed-quartile check rules out both rivals (RMSE 19.98 vs 83.54 multiplicative and 168.15 no-crossing).
4. Result: Expected 2026 grinding sub-surface crack rejects (> 12.0 um) per 1,000 finished blanks: Krakow Crown 340.1 (band 321.5 to 358.8); Tarnow Flint 604.1 (band 579.4 to 628.9); Wroclaw Silica 432.1 (band 398.6 to 465.6); Gdansk Fluorite 377.9 (band 363.1 to 392.6); Poznan Barium 333.3 (band 319.5 to 347.2); Lublin Zinc 33.3 (band 28.4 to 38.2).

Independent step 3: Projected 2026 sustained 3-hour laser wavefront-RMS exceedance rates (> 43.0 nm per 1,000 active operating hours)
1. Conformed `wavefront_historian_events_2023_2025.csv` (27,593 unique events after removing 260 duplicate `event_id` rows across 26,304 active operating hours per line over 1,096 days). Inspecting inter-event gaps reveals PLC deadband exception reporting paired with a 24-hour CompMax heartbeat: every gap strictly under 24 hours reflects a sharp line-specific deadband floor (`delta_g` ranging from 5.4 nm on Wroclaw Silica to 13.5 nm on Gdansk Fluorite).
2. Built the exact censored-Markov AR(1) likelihood via 21-point Gauss-Legendre quadrature over each unobserved deadband corridor `|X_t - anchor| < delta_g`, conditioning explicitly on the survival probability of staying inside the deadband through intermediate hours and either exiting on exception ticks or remaining inside on 24-hour heartbeat ticks.
3. Evaluated each line's exact stationary 3-consecutive-hour joint Gaussian exceedance probability `P(X_t > 43.0, X_{t+1} > 43.0, X_{t+2} > 43.0)` per 1,000 active operating hours per `kzop_2026_overhaul_notice.pdf` section 2.3. By contrast, hurried forward-fill/ZOH holds transient excursions flat across wide deadbands and inflates low-persistence Gdansk Fluorite from 56.5 to 235.8, linear interpolation inflates it to 209.8, and uncensored irregular-time OU MLE distorts persistence across all lines (Krakow Crown 111.0 vs 199.9); the chronological 2025 inter-event wait duration check rules out both rivals (wait RMSE 0.160 hours vs 3.219 uncensored OU and 0.948 forward-fill AR(1)).
4. Result: Expected 2026 sustained 3-hour wavefront-RMS exceedances (> 43.0 nm) per 1,000 active operating hours: Krakow Crown 199.9 (band 193.9 to 205.9); Tarnow Flint 96.5 (band 93.6 to 99.4); Wroclaw Silica 166.6 (band 161.6 to 171.6); Gdansk Fluorite 56.5 (band 54.8 to 58.2); Poznan Barium 176.1 (band 169.8 to 182.4); Lublin Zinc 45.7 (band 44.2 to 47.3).

Independent step 4: Projected 2026 line-originated slurry-contamination scratch scrap rates (per 1,000 planned blanks)
1. Conformed `polishing_scratch_episodes_2023_2025.csv` (381 unique episodes), `slurry_loop_particle_telemetry_2023_2025.csv` (78,912 unique 2-hour inline particle readings across 13,152 ticks), and `polishing_maintenance_log_2023_2025.csv` (374 scheduled isolation shutdowns), extracting ratified 2026 annual line volumes (`planned_blanks_k`) from `grinding_slurry_schedule_2026.csv` per `kzop_2026_overhaul_notice.pdf` section 2.4.
2. Masked active episode windows to isolate quiet-state loop ticks, removed line-specific quiet medians (ranging from 118.68 /ml on Wroclaw Silica to 417.99 /ml on Poznan Barium), stripped plant-wide common-mode supply drift via cross-line median at each 2-hour tick, and normalized each line's residual series by its quiet-tick MAD scale.
3. Attributed each episode's total loop-wide `scrapped_blanks` to the line showing the earliest sustained two-tick onset at `z >= 3.5` inside the pre-alarm propagation window, annualized over the 3-year archive, and normalized per 1,000 planned 2026 blanks. By contrast, hurried attribution to `initial_alarm_line` blames high-baseline downstream victim Poznan Barium at 972.4 (vs 301.1) and drops upstream source Wroclaw Silica to 5.3 (vs 224.3), while demeaned onset without common-mode stripping drops Wroclaw Silica to 135.2; the observable 2025 scheduled-maintenance shutdown check rules out both rivals (loop clearance 94.5% with 0.0% false clearances and +3.96 sigma drop vs 57.8% with 48.9% false clearances and +1.47 sigma drop for `initial_alarm_line`, and 85.4% for demeaned unstripped onset).
4. Result: Expected 2026 line-originated slurry-contamination scratch scrap per 1,000 planned blanks: Krakow Crown 344.4 (band 334.0 to 354.7); Tarnow Flint 219.3 (band 212.7 to 225.8); Wroclaw Silica 224.3 (band 217.6 to 231.0); Gdansk Fluorite 403.4 (band 391.3 to 415.5); Poznan Barium 301.1 (band 292.0 to 310.1); Lublin Zinc 82.3 (band 75.5 to 89.1).

Combine
1. Combined the four independent 2026 distributions using KZOP's contractual unit weights (`B_g = 0.48 * M1 + 0.55 * M2 + 0.50 * M3 + 0.48 * M4` PLN thousands per 1,000 finished blanks, excluding `polish_industrial_power_tariffs_2023_2025.csv` and `kzop_cullet_and_pad_inventory_2023_2025.xlsx` per `kzop_2026_overhaul_notice.pdf` section 3.1): Wroclaw Silica 530.79, Tarnow Flint 495.16, Gdansk Fluorite 479.12, Krakow Crown 473.31, Poznan Barium 429.30, and Lublin Zinc 80.97 PLN k.
2. Single-winner margin and independence: Wroclaw Silica leads runner-up Tarnow Flint by +35.63 PLN k (the thinnest margin against any challenger). Dropping any single independent step flips the overhaul call to a different wrong line: dropping step 1 calls Krakow Crown (569.80 vs Wroclaw Silica 450.39), dropping step 2 calls Tarnow Flint (577.32 vs Wroclaw Silica 428.90), dropping step 3 calls Gdansk Fluorite (568.76 vs Wroclaw Silica 552.09), and dropping step 4 calls Poznan Barium (751.53 vs Wroclaw Silica 425.68); dropping any pair of steps or taking all four shortcuts also misses the call (rigorous shortcut route calls Poznan Barium at 826.47 vs Wroclaw Silica 264.68).
3. Determinism and invariance: Across all 48 tested honest estimator variants (12 per stream) and all 20,736 Cartesian combinations, Wroclaw Silica remains #1 with 0 flips and a worst-case margin of +21.33 PLN k over Tarnow Flint. All 8 unit-weight +/- 10% perturbations hold Wroclaw Silica #1, and the call holds across five independent generator seeds (61701 through 61705, fixed analysis seed 61701 for stochastic simulation sensitivity checks).
4. Composite observable 2025 falsification error confirms every model choice simultaneously: golden 44.59 vs direct shortcuts 304.68 (6.83x worse) and rigorous shortcuts 216.27 (4.85x worse).

## Alternative Answers / Paths

Valid routes:
1. Two-stage weighted least squares on squared annealing residuals (`sig0^2 + phi_dn * u_dn^2`) instead of joint location-scale MLE gives Wroclaw Silica 213.2 and Krakow Crown 43.8 per 1,000 blanks (inside step bands) and keeps Wroclaw Silica #1.
2. Student-t location-scale annealing MLE gives Wroclaw Silica 207.3 and Gdansk Fluorite 102.0 per 1,000 blanks (inside step bands) and keeps Wroclaw Silica #1.
3. Fitting a Gamma brittle increment or empirical ductile-residual convolution in grinding gives Tarnow Flint 605.2 (Gamma) or 600.6 (empirical) and Wroclaw Silica 420.3 or 420.0 per 1,000 blanks (inside step bands) and keeps Wroclaw Silica #1.
4. Using 25-point Simpson quadrature or 120,000-draw stochastic simulation (seed 61701) for the censored-Markov wavefront AR(1) gives Gdansk Fluorite 56.5 (Simpson) or 57.9 (simulation) and Wroclaw Silica 166.6 or 167.6 per 1,000 active hours (inside step bands) and keeps Wroclaw Silica #1.
5. Stripping slurry-loop common-mode drift via first principal component (`PCA-1`) or using a stricter `z >= 4.0` onset threshold gives Poznan Barium 301.1 (`PCA-1`) or 301.1 (`z >= 4.0`) and Wroclaw Silica 224.3 or 224.3 per 1,000 planned blanks (inside step bands) and keeps Wroclaw Silica #1.
6. Combining empirical standardized annealing residuals (209.8), 2024-2025 recency windows in grinding (432.2) and wavefront (165.5), and quiet-tick standard-deviation scaling in slurry onset (224.3) places every Wroclaw Silica figure inside its step band and keeps Wroclaw Silica #1 with zero flips across all 20,736 Cartesian crosses.

Tempting wrong approaches:
1. Fitting homoskedastic annealing OLS (dropping zero-mean cool-down steps) or multiplicative `log(Y)` grinding crossing regression gives Wroclaw Silica 45.4 and Krakow Crown 244.8 in annealing (flipping the overhaul call to Krakow Crown at 569.80 PLN k), or Tarnow Flint 753.5 and Wroclaw Silica 246.8 in grinding (flipping the call to Tarnow Flint at 577.32 PLN k); both are ruled out by the chronological 2025 data checks pinned in `kzop_2026_overhaul_notice.pdf` section 3.2 (2025 ramp-regime RMSE 71.73 vs golden 15.61, and 2025 downfeed-quartile RMSE 83.54 vs golden 19.98).
2. Reconstructing irregular wavefront events by SCADA forward-fill/ZOH or attributing slurry scratch episodes to `initial_alarm_line` gives Gdansk Fluorite 235.8 sustained wavefront hours (flipping the call to Gdansk Fluorite at 568.76 PLN k) or Poznan Barium 972.4 and Wroclaw Silica 5.3 scratch scrap (flipping the call to Poznan Barium at 751.53 PLN k, and 826.47 PLN k when all four shortcuts combine); both are ruled out by `kzop_2026_overhaul_notice.pdf` sections 2.3, 2.4, and 3.2 and the observable 2025 data checks (inter-event wait RMSE 0.948 and 3.219 vs golden 0.160 hours, and scheduled-maintenance shutdown loop clearance 57.8% with 48.9% false clearances vs golden 94.5% with 0.0% false clearances).
