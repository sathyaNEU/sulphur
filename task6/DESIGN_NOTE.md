# task6: Pohjola Massatutkimus Oy 2026 contractual quality-guarantee surcharge dial setting across six processed mineral streams

## Stump core

```
=== TASK6 ARCHITECTURE 16 DIAGNOSTICS (SEED 61601) ===
Cartesian 12x12x12 = 1,728 crosses: flips = 0, worst margin = 1.01 EUR/kt (Apatite Concentrate)

--- Per-Stream Component & Composite Summary ---
Stream               | R1_tr R1_gd R1_bt R1_em | R2_tr R2_gd R2_ln R2_ut | R3_tr R3_gd R3_bk | E_gd  Dial      | E_rfx E_dir
Quartz Sand          | 220.1 213.9   5.5 281.6 |  46.4  44.7  58.0  36.6 | 174.5 177.4 173.4 | 21.20 EUR 24/kt | 12.96 24.02
Feldspar Fines       | 102.4 122.7  28.3 307.9 |  42.7  41.9  48.9  32.1 | 133.7 129.3 132.5 | 14.57 EUR 18/kt | 11.17 22.13
Dolomite Gravel      | 177.6 176.9   2.8 267.6 | 297.0 295.5 203.7 148.2 |  60.5  64.5  60.7 | 27.23 EUR 30/kt | 14.66 18.13
Olivine Grit         |  64.1  67.8   6.7 265.1 |  45.8  48.9   0.0  49.1 | 169.8 170.0  87.0 | 14.88 EUR 18/kt |  5.06 29.46
Talc Powder          |  66.8  62.0   2.5 255.0 | 123.8 118.9 120.2  82.1 | 322.4 317.4 145.1 | 26.60 EUR 30/kt | 14.69 22.27
Apatite Concentrate  |  69.5  87.6   7.0 268.7 | 139.7 139.8  96.3  76.0 |  80.1  79.4 180.5 | 15.73 EUR 18/kt | 15.52 23.24

--- 2025 Held-Out Falsification Suite (F1, F2, F3) ---
  F1 (2025 v=8 exceedance RMSE /1k):    gold=15.06  dir=90.86  boot=57.37  pICC=32.36  invS=70.12  over=113.56
  F2 (2025 L=4h fallback RMSE /1k h):   gold=13.01  dir=151.61  lin=54.69  untr=77.66  over=206.10
  F3 (2025 divergent-layer RMSE /1k):   gold=15.66  dir=41.04  bulk=27.15  b+rho=25.97  poolL=28.28  over=58.18
  Composite ratios (gold=1.00): direct=6.77x, rigorous=3.25x, one_fact=3.31x, over=9.03x

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Apatite Concentrate | 12/18/24 | 15.73 | 0.684 | 15.52 | 23.24 | 15.52 | forced |
| Dolomite Gravel | 12/18/24 | 27.23 | 0.693 | 14.66 | 18.13 | 14.66 | S2 |
| Feldspar Fines | 12/18/24 | 14.57 | 0.745 | 11.17 | 22.13 | 11.17 | S1 |
| Olivine Grit | 12/18/24 | 14.88 | 0.804 | 5.063 | 29.46 | 5.063 | forced |
| Quartz Sand | 12/18/24 | 21.2 | 0.208 | 12.96 | 24.02 | 12.96 | forced |
| Talc Powder | 12/18/24 | 26.6 | 1.17 | 14.69 | 22.27 | 14.69 | S3 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Dolomite_Gravel | Step1 | 176.9 | 170 to 187.3 | moves | - | - | lost |
| S1_Feldspar_Fines | Step1 | 122.7 | 97.44 to 149.1 | moves | - | - | lost |
| S1_Quartz_Sand | Step1 | 213.9 | 206.7 to 220.2 | moves | - | - | lost |
| S2_Apatite_Concentrate | Step2 | 139.8 | 134.9 to 143 | - | moves | - | lost |
| S2_Dolomite_Gravel | Step2 | 295.5 | 285.8 to 312.5 | - | moves | - | lost |
| S2_Olivine_Grit | Step2 | 48.88 | 40.46 to 64.04 | - | moves | - | lost |
| S3_Apatite_Concentrate | Step3 | 79.41 | 71.2 to 91.19 | - | - | moves | lost |
| S3_Olivine_Grit | Step3 | 170 | 159.2 to 187.1 | - | - | moves | lost |
| S3_Talc_Powder | Step3 | 317.4 | 287.3 to 340.1 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task6 architecture 16 (seed 61601)
```

Unobserved part: Each mineral stream's 2026 contractual quality-guarantee surcharge dial rests on three unrecorded 2026 target distributions: (1) true commercial 64-tonne barge-lot impurity grade `theta_i` above 14.0 (lab jars measure noisy `v_i`-spear composites `Y_i = theta_i + e_bar_i` with `v_i in {1, 2, 4, 8}` 2-kg sampling spears); (2) upstream inline analyzer outage renewals `D` shorter than the active controller cache validity timer `L_p in {4, 6, 9, 12}` hours, which never produce a fallback log row yet emerge when 2026 TTLs shift to 2.0h, 2.8h, or 14.5h; and (3) each silo chute's vertical density-stratum draw weights `w_g(rho)` across incoming kiln batch densities when 2026 quarry bench assays preserve 1D marginal means and SDs while reversing the joint density-contaminant gradient (`[12, 24, 36] -> [36, 24, 12]`).
Instruments: (1) `lot_impurity_assays_2023_2025.csv` (54,000 lot assays, one row per barge lot, read raw gives empirical rates 255 to 308 per 1,000 because within-lot probe noise inflates variance) paired with `field_sampling_logs_2023_2025.csv` (`probe_spears in {1, 2, 4, 8}`, zero mean shift `t ~ 0`); (2) `controller_fallback_spells_2023_2025.csv` (only logged spells with `D > L_p`, read raw gives 36.7 to 247.2 h/1,000 h) paired with `controller_cache_config_history_2023_2025.csv` (`cache_ttl_hours in {4, 6, 9, 12}`); (3) `silo_discharge_quality_2023_2025.csv` (6,024 stream-days, bulk contaminant `R^2 = 0.56-0.61`, read raw or bulk-regressed predicts zero 2026 shift because 2026 marginal bulk mean 24.0 ppm and density 1,450 kg/m3 are unchanged) paired with `kiln_discharge_batches_2023_2025.csv` (individual kiln batch densities and contaminants) and `quarry_2026_bench_assays.csv`.
Referee: Chronological 2023-2024 trained, 2025 held-out falsification suite covering observable archive slices without seeing 2026 targets: F1 predicts 2025 `v = 8` spear-probe exceedance from 2023-2024 `v <= 4` grabs (golden RMSE 15.06 vs direct 90.86, block-bootstrap 57.37, pooled-ICC 32.36, inv-sqrt-v 70.12, over 113.56 per 1,000); F2 predicts 2025 `L = 4.0h` fallback hours from 2023-2024 `L >= 6.0h` windows (golden RMSE 13.01 vs direct 151.61, linear TTL 54.69, untruncated 77.66, over 206.10 h/1,000 h); F3 predicts 2025 divergent-layer chute exceedance days from 2023-2024 fits (golden RMSE 15.66 vs direct 41.04, bulk OLS 27.15, bulk+density 25.97, pooled layers 28.28, over 58.18 per 1,000 kt). Composite normalized error ratios (golden = 1.00): direct 6.77x, rigorous 3.25x, one-fact 3.31x, over 9.03x.
Strongest standard route: For Feldspar Fines (opened by S1), lot-level block resampling (`L135`, averaging `k = 20` sampled lots) collapses R1 from 122.7 to 28.3 and pulls E from 14.57 to 11.17 (EUR 12/kt instead of EUR 18/kt), while raw empirical assay exceedance inflates R1 to 307.9 and pushes E to 22.13 (EUR 24/kt), both refuted by `field_sampling_logs_2023_2025.csv` and F1 (57.37 and 90.86 vs 15.06). For Dolomite Gravel (opened by S2), window-rate linear regression on `cache_ttl_hours` understates nonlinear left-truncation at `L = 2.0h` (203.7 vs 295.5) and drops E from 27.23 to 22.18 (EUR 24/kt instead of EUR 30/kt), while log-linear extrapolation overshoots to 410.1, both refuted by `controller_cache_config_history_2023_2025.csv` and F2 (54.69 vs 13.01). For Talc Powder (opened by S3), seasonal daily OLS on bulk contaminant and bulk density (`R^2 = 0.608`) projects 145.1 against marginal-invariant 2026 bench assays and drops E from 26.60 to 17.13 (EUR 18/kt instead of EUR 30/kt), refuted by `kiln_discharge_batches_2023_2025.csv` and F3 (27.15 vs 15.66).
Said out loud: S1: Historical assay jars composite varying probe spear counts whose variance decomposes into irreducible lot-to-lot variance plus within-lot probe variance divided by spear count, rescaling to true 64-tonne barge lots (4 dependent steps left: merge sampling logs, fit per-stream heteroskedastic variance components, verify on 2025 `v = 8` holdout, evaluate commercial-lot upper-tail exceedance). S2: Blending controllers log stale fallback spells only when upstream analyzer outage duration exceeds the active cache validity timer, left-truncating short outages and shifting 2026 fallback hours nonlinearly under ratified TTL changes (4 dependent steps left: reconstruct operating windows by TTL regime, fit left-truncated renewal MLE, validate 2025 `L = 4h` holdout, integrate 2026 excess hours). S3: Each mineral stream silo discharge chute draws selectively from a specific vertical bulk-density stratum of incoming kiln batches whose joint density-contaminant distribution reverses in 2026 while 1D marginals remain unchanged (4 dependent steps left: align kiln batches to daily discharge, recover per-stream density-stratum receptor weights, validate on 2025 divergent-layer days, project onto 2026 bench assays).
Worth: S1 worth 3.96 EUR/kt on Feldspar Fines (5.3x family spread 0.745, band 97.44 to 149.1 on R1); S2 worth 5.05 EUR/kt on Dolomite Gravel (7.3x family spread 0.693, band 285.8 to 312.5 on R2); S3 worth 9.47 EUR/kt on Talc Powder (8.1x family spread 1.17, band 287.3 to 340.1 on R3).
Regimes: Each stump operates cleanly across multiple regimes on opposite sides of the dial boundaries: S1 distinguishes low-ICC high-probe-noise Feldspar Fines (ICC 0.068) from high-ICC Quartz Sand (0.348) and Dolomite Gravel (0.271) so both under-shrinkage (empirical/v8) and over-shrinkage (block bootstrap) fail; S2 moves Dolomite Gravel and Apatite Concentrate sharply upward under tighter 2026 TTLs (2.0h, 2.8h) while trapping Olivine Grit sharply downward under a lengthened TTL (14.5h); S3 opens LIGHT-drawing Talc Powder and Olivine Grit upward while trapping DENSE-drawing Apatite Concentrate downward and keeping MID-drawing Quartz Sand, Feldspar Fines, and Dolomite Gravel neutral.
Sharp: S1: (1) target is true barge-lot grade exceedance `theta > 14.0`, (2) sampling logs carry `probe_spears` with zero mean shift, (3) `v in {1,2,4,8}` variance-vs-`1/v` separates `tau_g^2` and `sigma_g^2` uniquely with zero finite-vs-infinite ambiguity (`32,000` spears = exact `tau_g^2`), (4) F1 2025 `v = 8` holdout crushes all rivals 2.1x-6.0x, (5) 12 estimators (MLE, inf-support, REML, WLS/OLS MoM, Student-t, Huber, subsets) hold the call with 0 flips. S2: (1) target is 2026 expected stale fallback hours/1,000 h at ratified TTLs, (2) fallback spells record only `W_i = D_i - L_p > 0`, (3) varying `L_p in {4,6,9,12}` uniquely identifies both `lambda_g` and `D` distribution across 96,384 analyzer-hours/stream, (4) F2 2025 `L = 4h` holdout crushes all rivals 4.2x-11.7x, (5) 12 estimators (LogNormal, Gamma, InvGauss, LogLogistic, Weibull, reg, subperiods, drop-12, even-win, trim, Count+Rate GMM) hold the call with 0 flips. S3: (1) target is 2026 expected chute off-grade rate/1,000 kt under 2026 quarry bench assays, (2) 2026 1D marginal ppm (24.0 +/- 12.1) and density (1,451 +/- 248) match 2023-2025 identically, (3) daily kiln batch layer shocks (`R^2_gold 0.79-0.87` vs `R^2_bulk 0.56-0.61`) uniquely identify per-stream receptor weights, (4) F3 2025 divergent-layer holdout crushes all rivals 1.7x-2.6x, (5) 12 estimators (NNLS, OLS, Huber, Ridge, 3/4/5/6 quantile bins, Gaussian kernel, soft RBF, no-season, 2023-24) hold the call with 0 flips.
Earns: Each single hard step lost alone earns 60/100; any two hard steps lost earn 35/100 (all <= 45); fixing any single stump alone earns 35/100; reflex route earns 10/100 (<= 35); rigorous standard, calibrated, cutoff, generous, and hedge run routes all earn 10/100 (<= 45).

## Build brief

World: Pohjola Massatutkimus Oy (Tampere and Turku, Finland, EUR), an industrial bulk-mineral processing manufacturer operating six mineral product streams (`Quartz Sand`, `Feldspar Fines`, `Dolomite Gravel`, `Olivine Grit`, `Talc Powder`, `Apatite Concentrate`) across January 2023 through September 2025 (1,004 days; 2023-2024 = 731 days, 2025 = 273 days) setting 2026 contractual quality-guarantee surcharge dials (`EUR 12/kt`, `EUR 18/kt`, `EUR 24/kt`, `EUR 30/kt`). Authorized personas from `guard.py names --geo Finland --seed 61601`: Reino Voutilainen, Birgitta Koistinen, Aapo Väisänen, Liisa Koski, Airi Myllymäki, Jani Lappalainen, Tapio Karvinen.
Frozen: `task6/generator/core.py` (seed `61601`, `W1 = 0.042`, `W2 = 0.055`, `W3 = 0.055`, `LINES = [12.0, 18.0, 24.0]`, `C_CRIT = 14.0`, `M_TARGET = 32000.0`, `V_LEVELS = [1, 2, 4, 8]`, `L_GRID = [4, 6, 9, 12]`, `RHO_CUTS = (1300, 1600)`, `S1_PARAMS`, `S2_PARAMS`, `S3_PARAMS`, `HIST_LAYER_MU = [12, 24, 36]`, `PLAN_2026_LAYER_MU = [36, 24, 12]`, and all 3 core MLE/NNLS estimators and 12-variant batteries per step). The build imports `core.py` directly and never alters its RNG draw order or parameters.
Files: 12 realistic Finnish operational files in `task6/target/` across 4 categories (PDF, DOCX, CSV, XLSX), zero house-template tells (`0/6` on `guard.py surface`):
  1. `pohjola_2026_tariff_specification.pdf` (2-page governing specification via LibreOffice Writer `officepdf.py`; pins scope, exact Jan 2023 - Sep 2025 archive close, deduplication keys, ratified-revision selection, exact WHAT definitions of R1 true 64-tonne barge-lot impurity rejection above 14.0, R2 expected 2026 stale-certificate fallback hours per 1,000 analyzer operating hours, R3 expected 2026 chute off-grade rate per 1,000 kt, exact composite `E_g = 0.042 R1 + 0.055 R2 + 0.055 R3`, unrounded dial cuts `< 12 / [12, 18) / [18, 24) / >= 24`, 2025 chronological accuracy check requirement, and JSON + XLSX deliverable contract; ZERO method words).
  2. `tampere_operations_committee_note_oct2025.docx` (briefing memo via `python-docx` + `postprocess.py`, dated 2025-10-16; confirms 30 Sep 2025 archive freeze, ratified 2026 operating schedule approval, and non-tariff status of auxiliary logistics/energy records; zero model guidance).
  3. `lot_impurity_assays_2023_2025.csv` (primary S1 spine: 54,000 unique barge-lot lab assays + ~420 asynchronous exact duplicate rows = ~54,420 rows; `lot_id, assay_date, stream_name, impurity_index, lab_shift, instrument_code`; NO `probe_spears` column).
  4. `field_sampling_logs_2023_2025.csv` (secondary S1 grain: 54,000 rows + ~260 duplicates, mixed Finnish `DD.MM.YYYY` / ISO dates + UTF-8 BOM + trailing spaces; `lot_id, sample_date, rig_code, shift_code, probe_spears, ambient_temp_c, moisture_pct`).
  5. `controller_fallback_spells_2023_2025.csv` (primary S2 record: logged stale-certificate fallback spells `W_i = D_i - L_p > 0` + ~180 exact duplicate `spell_id` rows; `spell_id, stream_name, analyzer_id, spell_start_utc, fallback_hours, fallback_reason`; NO `cache_ttl_hours` column).
  6. `controller_cache_config_history_2023_2025.csv` (secondary S2 grain: 720 stream-window rows covering all 120 windows x 6 streams across 4 parallel analyzers/stream = 96,384 analyzer-hours/stream; `config_id, stream_name, window_start_utc, window_end_utc, active_analyzers, operating_hours, cache_ttl_hours, firmware_rev, polling_sec, heartbeat_ms`).
  7. `silo_discharge_quality_2023_2025.csv` (primary S3 daily file: 6,024 stream-day rows + ~75 duplicate `discharge_day_id` rows; `discharge_day_id, production_date, stream_name, chute_offgrade_per_kt, daily_bulk_contaminant_ppm, daily_bulk_density_kg_m3, throughput_kt, ambient_humidity_pct`).
  8. `kiln_discharge_batches_2023_2025.csv` (secondary S3 batch file: ~54,000 kiln batch rows + ~310 duplicate `batch_id` rows; `batch_id, production_date, stream_name, kiln_line, batch_density_kg_m3, batch_contaminant_ppm, batch_mass_t`).
  9. `operating_schedule_2026.csv` (ratified 2026 controller cache TTL settings and stream tonnage schedule, with superseded `PRELIMINARY` revision rows distinguished by `revision_status` and `ratified_date` alongside `RATIFIED` 2025-10-14 rows; NOT a `DRAFT_2026` XLSX).
  10. `quarry_2026_bench_assays.csv` (10,800 core assays = 1,800 per stream across 2026 quarry benches; `core_id, bench_sector, stream_name, bulk_density_kg_m3, contaminant_ppm, moisture_pct`; exact 1D marginal match to 2023-2025 with reversed density-contaminant stratification).
  11. `finnish_rail_freight_tariffs_2023_2025.csv` (unlabelled realistic distractor: VR Transpoint bulk-mineral rail tariff index by corridor/month; unused in surcharge exposure).
  12. `tampere_turku_energy_and_barge_costs_2023_2025.xlsx` (unlabelled realistic distractor XLSX via `openpyxl` + `postprocess.py`: Nord Pool Finland electricity spot ledger + Turku coastal bunker surcharge schedule; unused in surcharge exposure).
Never filed: Never include `probe_spears` inside `lot_impurity_assays_2023_2025.csv`, never include `cache_ttl_hours` inside `controller_fallback_spells_2023_2025.csv`, never include stratum labels (`LIGHT/MID/DENSE`) or density-layer columns inside `silo_discharge_quality_2023_2025.csv` or `kiln_discharge_batches_2023_2025.csv`, never mention variance components / left-truncation / renewal / density stratification / receptor weights / `tau^2 + sig^2/v` in any document or prompt, never use hyphenated site codes (`ABC-01`), never name any PDF `Charter`/`Standard`, never ship a crosswalk CSV or `DRAFT_2026` XLSX, and never prefix workbook tabs with `00 Executive ...` or `Step1/2/3`.
Goldens: Two deliverables in `task6/golden.zip` matching `prompt.txt`:
  - `pohjola_2026_surcharge_dials.json`: clean billing-engine JSON carrying metadata, tariff decision rule, exact recommendation string, all 6 streams' final 2026 dials (`EUR 12/kt`..`EUR 30/kt`), unrounded composite `E_g`, all 3 modelled 2026 rates (`R1, R2, R3`), component contributions, nearest boundary margins, and 2025 chronological verification summary.
  - `pohjola_2026_distribution_workbook.xlsx`: analyst-grade Excel workbook (`postprocess.py`, shared strings, zero `\n` inside cells, live Excel formulas verified via LibreOffice Calc) with plain business tab names (`Surcharge Dials`, `Archive Audit`, `Barge Lot Impurity`, `Analyzer Cache Fallback`, `Silo Chute Discharge`, `2025 Holdout Checks`, `Specification Sensitivity`, `Method Notes`), carrying every `figures.json` value, all 36 rival/family checks, and the full route comparison.
Free: Narrative phrasing in the memo/workbook notes, auxiliary operational fields (`rig_code`, `firmware_rev`, `kiln_line`, `bench_sector`), realistic Finnish business-day mtimes skipping weekends and Finnish public holidays (6 Dec, Epiphany, Midsummer), and distractor row granularity.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Commercial 64-tonne barge-lot impurity rejection rates (> 14.0 per 1,000 lots) | hard | S1 | Per-stream 2026 expected barge-lot impurity rejection rates per 1,000 lots (`Feldspar Fines 122.7`, `Quartz Sand 213.9`, `Dolomite Gravel 176.9`; plus `Apatite Concentrate 87.6`, `Olivine Grit 67.8`, `Talc Powder 62.0`) | 25.0 |
| Independent step 2: Expected 2026 stale-certificate fallback hours (per 1,000 analyzer operating hours) | hard | S2 | Per-stream 2026 expected stale-certificate fallback hours per 1,000 operating hours (`Dolomite Gravel 295.5`, `Apatite Concentrate 139.8`, `Olivine Grit 48.9`; plus `Talc Powder 118.9`, `Quartz Sand 44.7`, `Feldspar Fines 41.9`) | 25.0 |
| Independent step 3: Expected 2026 silo-chute off-grade discharge rates (per 1,000 kt) | hard | S3 | Per-stream 2026 expected chute off-grade discharge rates per 1,000 kt (`Talc Powder 317.4`, `Olivine Grit 170.0`, `Apatite Concentrate 79.4`; plus `Quartz Sand 177.4`, `Feldspar Fines 129.3`, `Dolomite Gravel 64.5`) | 25.0 |

Pair test: Verified directly in `core.py` arithmetic: dropping S1 moves only Step 1 figures (`0` Step 2 or Step 3 figures move) and flips Feldspar Fines (`14.57 -> 11.17`, EUR 18/kt to EUR 12/kt) and Quartz Sand (`21.20 -> 12.96`, EUR 24/kt to EUR 18/kt); dropping S2 moves only Step 2 figures (`0` Step 1 or Step 3 figures move) and flips Dolomite Gravel (`27.23 -> 22.18`, EUR 30/kt to EUR 24/kt); dropping S3 moves only Step 3 figures (`0` Step 1 or Step 2 figures move) and flips Talc Powder (`26.60 -> 17.13`, EUR 30/kt to EUR 18/kt), Apatite Concentrate (`15.73 -> 21.29`, EUR 18/kt to EUR 24/kt), and Olivine Grit (`14.88 -> 10.31`, EUR 18/kt to EUR 12/kt). Leaving out any pair (`S1+S2`, `S1+S3`, `S2+S3`) produces distinct wrong calls and scores `35/100`.
Combine: Unrounded `E_g = 0.042 * R1_g + 0.055 * R2_g + 0.055 * R3_g` (EUR/kt) maps each stream to the lowest surcharge dial rung `{EUR 12/kt, EUR 18/kt, EUR 24/kt, EUR 30/kt}` at or above `E_g` (`< 12 -> 12`, `[12, 18) -> 18`, `[18, 24) -> 24`, `>= 24 -> 30`); `E_g` itself is never graded as a cross-step item, only the final dial call (15 pts) and the 9 single-step component figures (3 per step, 8.33 pts each).
Points shape: Final recommendation call = 15.0 pts; Step 1 = 25.0 pts (3 items x 8.33); Step 2 = 25.0 pts (3 items x 8.33); Step 3 = 25.0 pts (3 items x 8.33); Instruction following = 10.0 pts (assumed passed); total = 100.0 pts; independent steps total = 75.0 pts (each 20 to 30, largest single item 8.33 < 20). One hard step lost earns 60/100; any two hard steps lost earn 35/100; reflex route earns 10/100.

## Alternative paths

Valid routes: Every step has 12 tested defensible estimators across model families, weighting schemes, robust losses, and temporal splits (1,728 Cartesian crosses, 0 dial flips, worst margin 1.01 EUR/kt):
  - Step 1 (`Feldspar Fines 122.7`, band `97.44 to 149.1`; `Quartz Sand 213.9`, band `206.7 to 220.2`; `Dolomite Gravel 176.9`, band `170.0 to 187.3`): Normal MLE (finite 32,000-spear support), infinite-support Normal MLE (`tau_g` only, identical to < 0.04/1,000), REML, WLS/OLS method-of-moments variance regression on `1/v`, Student-t (`df = 25, 40`), Huber M-estimator, `v >= 2` subsample, 2023-24 / 2024-25 subperiods, and 0.2% trimmed MLE.
  - Step 2 (`Dolomite Gravel 295.5`, band `285.8 to 312.5`; `Apatite Concentrate 139.8`, band `134.9 to 143.0`; `Olivine Grit 48.9`, band `40.46 to 64.04`): Left-truncated renewal MLE under LogNormal, Gamma, Inverse-Gaussian, Log-Logistic, and Weibull outage durations, L2-regularized MLE (`reg = 0.05`), 2023-24 / 2024-25 subperiods, drop `L = 12h`, even windows, 0.5% trimmed spells, and joint Poisson-count plus excess-rate GMM.
  - Step 3 (`Talc Powder 317.4`, band `287.3 to 340.1`; `Olivine Grit 170.0`, band `159.2 to 187.1`; `Apatite Concentrate 79.4`, band `71.2 to 91.19`): 3-stratum NNLS at `(1300, 1600)` kg/m3, unconstrained OLS, Huber M-regression, Ridge (`lam = 25`), 3/4/5/6 empirical density-quantile bins, continuous Gaussian density kernel, normalized smooth RBF density basis (no hard cuts), no-seasonality NNLS, and 2023-24 subperiod NNLS.
Wrong approaches:
  - Lot-level block resampling (`L135`, averaging `k = 20` sampled lots) or raw empirical assay exceedance on Step 1: block resampling collapses Feldspar Fines R1 to 28.3 (`E = 11.17 -> EUR 12/kt`) and Quartz Sand to 5.5 (`E = 12.96 -> EUR 18/kt`), while raw empirical exceedance inflates Feldspar Fines R1 to 307.9 (`E = 22.13 -> EUR 24/kt`) and Quartz Sand to 281.6 (`E = 24.02 -> EUR 30/kt`); ruled out by `field_sampling_logs_2023_2025.csv` heteroskedasticity (`Var(Y|v) = tau_g^2 + sig_g^2/v`) and 2025 `v = 8` holdout F1 (RMSE 57.37 and 90.86 vs golden 15.06).
  - Historical fallback averages, linear TTL OLS, log-linear TTL regression, or untruncated duration fits on Step 2: linear TTL regression drops Dolomite Gravel R2 to 203.7 (`E = 22.18 -> EUR 24/kt`) and collapses Olivine Grit to 0.0, log-linear overshoots Dolomite Gravel to 410.1, and untruncated duration fitting collapses Dolomite Gravel to 148.2 (`E = 19.13 -> EUR 24/kt`); ruled out by `controller_cache_config_history_2023_2025.csv` regime shifts and 2025 `L = 4h` holdout F2 (RMSE 54.69 to 151.61 vs golden 13.01).
  - Daily bulk contaminant and bulk density seasonal regression (`R^2 = 0.56-0.61`) or pooled cross-stream density-layer regression on Step 3: bulk regression predicts zero shift against marginal-invariant 2026 bench assays, dropping Talc Powder R3 to 145.1 (`E = 17.13 -> EUR 18/kt`), inflating Apatite Concentrate to 180.5 (`E = 21.29 -> EUR 24/kt`), and dropping Olivine Grit to 87.0 (`E = 10.31 -> EUR 12/kt`); ruled out by `kiln_discharge_batches_2023_2025.csv` stratified kiln-batch variation (`R^2` jump 0.56-0.61 -> 0.79-0.87) and 2025 divergent-layer holdout F3 (RMSE 27.15 vs golden 15.66).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed Jan 2023 - Sep 2025 archive panel (54,000 unique barge lots, 720 TTL windows across 96,384 analyzer-hrs/stream, 6,024 stream-days, 10,800 2026 bench cores, ratified 2026 schedule) | assembly-reconciliation | `pohjola_2026_tariff_specification.pdf` §1.2 and primary key deduplication | exact | method shortcut: skips deduplication or keeps PRELIMINARY schedule rows | - | Ungraded (hygiene) |
| R2 | Per-stream expected 2026 true 64-tonne barge-lot impurity rejection rates (> 14.0 per 1,000 lots): Feldspar Fines 122.7, Quartz Sand 213.9, Dolomite Gravel 176.9 | uncertainty | `pohjola_2026_tariff_specification.pdf` §2.1 and `lot_impurity_assays_2023_2025.csv` + `field_sampling_logs_2023_2025.csv` | Feldspar [97.44, 149.1], Quartz [206.7, 220.2], Dolomite [170.0, 187.3] | method shortcut: discards `field_sampling_logs_2023_2025.csv` after zero mean slope on `probe_spears` or runs lot-level block resampling (`L135`), ignoring `Var(Y given v) = tau_g^2 + sig_g^2/v` | R1 | Step 1 result |
| R3 | Per-stream expected 2026 stale-certificate fallback hours (per 1,000 analyzer operating hours): Dolomite Gravel 295.5, Apatite Concentrate 139.8, Olivine Grit 48.9 | missingness-measurement | `pohjola_2026_tariff_specification.pdf` §2.2 and `controller_fallback_spells_2023_2025.csv` + `controller_cache_config_history_2023_2025.csv` + `operating_schedule_2026.csv` | Dolomite [285.8, 312.5], Apatite [134.9, 143.0], Olivine [40.46, 64.04] | method shortcut: fits historical pooled rate, linear TTL OLS, or untruncated spell duration without left-truncated renewal likelihood | R1 | Step 2 result |
| R4 | Per-stream expected 2026 silo-chute off-grade discharge rates (per 1,000 kt): Talc Powder 317.4, Olivine Grit 170.0, Apatite Concentrate 79.4 | modeling | `pohjola_2026_tariff_specification.pdf` §2.3 and `silo_discharge_quality_2023_2025.csv` + `kiln_discharge_batches_2023_2025.csv` + `quarry_2026_bench_assays.csv` | Talc [287.3, 340.1], Olivine [159.2, 187.1], Apatite [71.2, 91.19] | self-confirming check: fits daily bulk contaminant + density regression (`R^2 ~ 0.58`) and projects onto marginal-invariant 2026 bench assays without kiln-batch density-stratum receptor mixing | R1 | Step 3 result |
| R5 | Chronological 2023-2024 trained, 2025 held-out validation suite F1 (15.06 /1k), F2 (13.01 h/1k h), F3 (15.66 /1k kt) | validation | `pohjola_2026_tariff_specification.pdf` §3.2 chronological split (2023-2024 vs 2025) | F1 [12.0, 20.0], F2 [9.5, 18.0], F3 [13.5, 19.5] | self-confirming check: evaluates CV strictly inside naive single-file feature spaces without testing cross-support, cross-TTL, or divergent-layer slices | R2, R3, R4 | Ungraded (falsification) |
| R6 | Final 2026 quality-guarantee surcharge dial call: EUR 30/kt (Dolomite Gravel, Talc Powder), EUR 24/kt (Quartz Sand), EUR 18/kt (Apatite Concentrate, Olivine Grit, Feldspar Fines) | synthesis | `pohjola_2026_tariff_specification.pdf` §3.1 (`E_g = 0.042 R1 + 0.055 R2 + 0.055 R3`, cuts 12/18/24) | exact 6-stream dial vector | unfinished chain: combines biased shortcut estimates from R2, R3, R4 and misprices 5 of 6 mineral streams | R2, R3, R4 | Final recommendation |

Carry-forward: Step 1 owns `R2` (`S1_Feldspar_Fines`, `S1_Quartz_Sand`, `S1_Dolomite_Gravel`, moved only by `S1`); Step 2 owns `R3` (`S2_Dolomite_Gravel`, `S2_Apatite_Concentrate`, `S2_Olivine_Grit`, moved only by `S2`); Step 3 owns `R4` (`S3_Talc_Powder`, `S3_Olivine_Grit`, `S3_Apatite_Concentrate`, moved only by `S3`). No graded figure uses another step's output.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance and ratified schedule filtering | Missed | Right | Right |
| R2 Barge-lot impurity rejection (Step 1) | Missed | Missed | Right |
| R3 Stale-certificate fallback hours (Step 2) | Missed | Missed | Right |
| R4 Silo-chute off-grade discharge (Step 3) | Missed | Missed | Right |
| R5 Chronological 2025 validation suite F1-F3 | Missed | Missed | Right |
| R6 Final 2026 surcharge dial call | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming that `probe_spears` enters variance via `tau^2 + sig^2/v` (or that cache TTL left-truncates outage renewals, or that silo chutes draw from vertical density layers) without fitting stream-specific models rescues 1 of 6 results at most (0% of Step 1, 33% of Step 2, or 0% of Step 3 via one-fact shortcuts; never lands R6).
Pair estimate: Careful but hurried pass (rigorous standard route: lot block-bootstrap + linear TTL OLS + daily bulk seasonal OLS) earns 10/100 on the v6 rubric (<= 45); any careful run that cracks one hard step and misses two earns 35/100 (<= 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Barge-lot impurity rejection estimand | Raw lab jar assay exceedance vs true 64-tonne barge-lot grade exceedance vs finite 32,000-spear vs infinite-spear limit | True 64-tonne barge-lot grade `theta_i > 14.0` (32,000 x 2-kg spear limit identical to `tau_g` to < 0.04/1,000) | `pohjola_2026_tariff_specification.pdf` §2.1 pins true 64-tonne barge-lot impurity grade above 14.0; finite vs infinite support gives `same call` |
| SF2 | Step 1 variance-component estimator family | Normal MLE vs REML vs WLS/OLS MoM vs Student-t vs Huber vs trimmed MLE | Per-stream Normal variance-component MLE | `same call` across all 12 estimators (0/1,728 flips) |
| SF3 | Stale-certificate fallback unit and denominator | Total fallback hours per calendar year vs expected fallback hours per 1,000 analyzer operating hours | Expected fallback hours per 1,000 analyzer operating hours across active inline analyzers | `pohjola_2026_tariff_specification.pdf` §2.2 pins per 1,000 analyzer operating hours |
| SF4 | Step 2 upstream outage duration family | LogNormal vs Gamma vs Inverse-Gaussian vs Log-Logistic vs Weibull vs Count+Rate GMM | Per-stream left-truncated LogNormal renewal MLE | `same call` across all 12 estimators (0/1,728 flips); 2025 F2 holdout rules out untruncated/linear/log-linear rivals |
| SF5 | 2026 operating schedule revision selection | `RATIFIED` 2025-10-14 rows vs superseded `PRELIMINARY` rows | `RATIFIED` 2025-10-14 rows only | `pohjola_2026_tariff_specification.pdf` §1.2 and `tampere_operations_committee_note_oct2025.docx` pin ratified 2026 schedule |
| SF6 | Step 3 silo density-layer discretization | Fixed cuts (1300, 1600) vs 3/4/5/6 empirical quantile bins vs continuous Gaussian kernel vs smooth RBF basis vs OLS/Huber/Ridge | 3-stratum NNLS at (1300, 1600) kg/m3 with annual Fourier seasonality | `same call` across all 12 specifications (0/1,728 flips); kiln-batch density modes at 1150/1450/1750 kg/m3 cleanly separate |
| SF7 | Step 3 2026 seasonal baseline evaluation | Annualized mean across full calendar year (zero-mean annual Fourier harmonics) vs specific quarter | Full-year expected daily rate (annual Fourier mean = 0) | `pohjola_2026_tariff_specification.pdf` §2.3 pins full-year expected 2026 chute off-grade rate; no-seasonality variant gives `same call` |
| SF8 | Composite surcharge formula and boundary rounding | Rounded component rates vs unrounded `E_g = 0.042 R1 + 0.055 R2 + 0.055 R3` against `< 12 / [12, 18) / [18, 24) / >= 24` | Unrounded `E_g` against exact boundary lines `[12.0, 18.0, 24.0]` | `pohjola_2026_tariff_specification.pdf` §3.1 pins unrounded `E_g`; all 6 margins >= 2.27 EUR/kt (`same call` even under 1-decimal rounding) |
| SF9 | Auxiliary freight and energy files | Include freight/energy tariffs in composite cost vs exclude as non-quality logistics files | Excluded from quality-guarantee surcharge exposure | `pohjola_2026_tariff_specification.pdf` §1.1, §3.1 and `tampere_operations_committee_note_oct2025.docx` define exposure exclusively from the three quality rates |
| SF10 | Exact duplicate archive ingestion records | Keep raw duplicates vs deduplicate once on primary key (`lot_id`, `spell_id`, `discharge_day_id`, `batch_id`) | Deduplicate exact duplicate keys once before estimation | `pohjola_2026_tariff_specification.pdf` §1.2 pins single deduplication on primary keys |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Commercial barge-lot impurity threshold | 14.0 impurity index units | `pohjola_2026_tariff_specification.pdf` §2.1 |
| Commercial barge-lot mass and spear mass | 64 tonnes (32,000 x 2-kg spear equivalents) | `pohjola_2026_tariff_specification.pdf` §2.1 |
| Composite exposure weights `(W1, W2, W3)` | 0.042, 0.055, 0.055 | `pohjola_2026_tariff_specification.pdf` §3.1 |
| Surcharge dial rungs and boundary cuts | EUR 12 (< 12), EUR 18 ([12, 18)), EUR 24 ([18, 24)), EUR 30 (>= 24) per kt | `pohjola_2026_tariff_specification.pdf` §3.1 |
| Ratified 2026 controller cache TTLs | Quartz 6.4h, Feldspar 5.8h, Dolomite 2.0h, Olivine 14.5h, Talc 4.8h, Apatite 2.8h | `operating_schedule_2026.csv` (`revision_status = RATIFIED`) |
| Historical analyzer operating windows & TTLs | 120 windows x 6 streams x 4 analyzers (`L in {4, 6, 9, 12}` h) | `controller_cache_config_history_2023_2025.csv` |
| 2026 quarry bench joint `(density, contaminant)` sample | 10,800 cores (1,800/stream, marginal mean 24.0 ppm, SD 12.1, rho 1,451 kg/m3) | `quarry_2026_bench_assays.csv` |
| Archive observation horizon and chronological split | 2023-01-01 to 2025-09-30 (1,004 days; 2023-2024 train vs 2025 check) | `pohjola_2026_tariff_specification.pdf` §1.2, §3.2 |
| Step 1 variance-component family spread | Max spread 34.5/1,000 on Feldspar Fines (0.745 EUR/kt); all 12 variants same dial | measured `spread` in `generator/core.py` |
| Step 2 left-truncated renewal family spread | Max spread 17.7 h/1,000 h on Dolomite Gravel (0.693 EUR/kt); all 12 variants same dial | measured `spread` in `generator/core.py` |
| Step 3 vertical-silo receptor family spread | Max spread 35.2/1,000 kt on Talc Powder (1.17 EUR/kt); all 12 variants same dial | measured `spread` in `generator/core.py` |

Variant battery: 36 variants of every modelled transport (12 per step: Normal/inf/REML/WLS/OLS/Student-t/Huber/subsets on S1; LogNormal/Gamma/InvGauss/LogLogistic/Weibull/reg/subperiods/drop-12/even/trim/GMM on S2; NNLS/OLS/Huber/Ridge/q3-q6/Gaussian-kernel/soft-RBF/no-season/2023-24 on S3) and 1,728 Cartesian crosses across all 3 steps, all filing one answer (`0` flips, worst margin `1.01 EUR/kt`) and invariant across 5 independent RNG seeds (`61601..61605`).

## Template check

Chain signature: `assembly-reconciliation -> uncertainty -> missingness-measurement -> modeling -> validation -> synthesis`.
Question form: `how-much` (`how-much | for | json+xlsx`), avoiding recent shells (`where | operations | csv+xlsx` on `task22`, `what | report | xlsx` on `ag_task12`, `which | escrow | docx+xlsx` on `task38`).
Nearest build: `task33` (`v7`, environmental sensor networks, `flagged-set` threshold triage on Chilean observatories using barometric sign-flip interaction and spectral cascade attribution); `task6 v16` differs completely in domain (General Statistics & Data Science bulk-mineral quality distribution assessment), decision form (`dial_setting` / `shape 04` / `defined-metric` / 4-rung EUR/kt tariff dials), deliverables (`json+xlsx`), and all three statistical mechanisms (`support_effect`, `served_state_outlives_source_failure`, `layered_receiving_body`, driver similarity `<= 0.06` against every card on file, `0` closed strategies, `0/6` house-template tells).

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

