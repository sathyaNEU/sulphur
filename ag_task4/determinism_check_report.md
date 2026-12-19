# Holistic Audit v6 — Determinism Mode Report (`ag_task4`)

- **Task:** `ag_task4` (Basel-Nordwestschweiz Corridor Mobility Hub Capital Phasing)
- **Mode:** `determinism` (pre-platform pass: Step 0, Part A, Part B, Gates A–E, plus Determinism Rules 1–10)
- **Workspace:** `/tmp/holistic-ag_task4-determinism-nff6_ib1` (strict Holistic Audit v6 isolation maintained: read ONLY staged `audit_prompt.md`, `manifest.json`, and the 15 shipped files under `inputs/`; `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, and `golden/` deliverables were deliberately NOT read)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `07b54f51dcc01f24171d7c5b31beb2b7`
  - `target.zip`: `6387562ab228e2ddf5f84fe942657d0c`
  - `submission.md`: `7cb6fea9abd4864ec83c5c658e2d9b58`
  - `client_text`: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
  - `input_files`: 15 | `answer_fields`: final recommendation, supplementary questions, step-by-step, alternative answers / paths | `left_out_of_the_audit`: none

---

## Audit Summary Lines

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW`
- **correctness:** `pass_with_minor_fixes` (all headline recommendations, BCRs, net capex, NPVs, Step 2 savings, Step 3 co-financing, Step 3 MLE parameters, and the optimal two-phase knapsack sequence reproduce exactly; 6 minor non-decision-moving numeric/diagnostic discrepancies and 1 corrupted clause in the shipped PDF require `FIX_NOW` cleanup)
- **figures_checked:** `83` (27 Combine/Recommendation figures + 11 Step 1 figures + 10 Step 2 figures + 15 Step 3 figures + 20 Alternatives Box valid-route and wrong-approach figures)
- **mismatches:** `7` minor non-decision-moving discrepancies (Step 1 converged rounding `+1` on Laufental/Ergolz/Leimental summing to `37,092` vs `D_core = 37,089`, 2-way IPF MAPE `20.92%` vs `20.91%`, Birstal `PV_Net` `539.7` vs `539.8`, Step 2 baseline audit RMSEs `0.304/11.748/16.209` vs `0.309/11.729/16.135`, Box Valid #1 unconstrained GLS negative cell `-182.69`, Box Valid #2 Hellinger `9,434/4,041/4,291` vs exact convex `9,583/3,957/4,225`, Box Wrong #1 Freq+Eucl `+0.45` offset and #2c Raw UID `K_net 506.5` vs `527.8`)
- **decision_reproduces:** `true` (`Phase 1 = Birstal & Rheinfelden`, `Phase 2 = Laufental & Wiesental`, `Defer = Ergolz & Leimental`, discounted Program NPV = `CHF 698.4 million`)
- **determinism:** `pinned` (`0/385` flips across the full valid-method Cartesian grid across Steps 1 × 2 × 3)
- **unpinned_forks:** `0` (all answer-changing forks are pinned by quoted prompt/resolution/dossier/email lines or exact topological/empirical data identities)
- **giveaways:** `none` (0 real giveaways across all 15 input files; substring sweeps hit only coincidental UIDs, trip IDs, and Rhine discharge values; all Gate B action vocabulary is grounded in the inputs)

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Questions, Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box are all populated with explicit computed figures.
2. **Inputs belong to this task:** **PASS.** All 15 input files match the Basel-Nordwestschweiz 2027–2030 Corridor Mobility Hub appropriation (`NVRD-RES-2026-11`, `NVRD-ENG-2026-041`, corridors `Birstal`, `Rheinfelden`, `Laufental`, `Wiesental`, `Ergolz`, `Leimental`, 2026 operating dates, Swiss LV95 coordinates, Swiss `CHE-xxx.xxx.xxx` UIDs). Out-of-scope archives (`basel_rhine_hydrology_2024_2026.csv` and `basel_municipal_cycling_counters_2025.xlsx`) are genuine unlabelled regional distractors.

---

## Part A: Solution Correctness (Derived Independently Before Comparison)

All figures were derived from scratch in `/tmp/holistic-ag_task4-determinism-nff6_ib1/work/` using `python3 -I` from the 15 shipped files and statutory parameters in `nvrd_council_appropriation_minutes_2026_11.pdf` (`NVRD-RES-2026-11`) and `basel_corridor_engineering_dossier.docx` (`NVRD-ENG-2026-041`).

### A.1 Statutory Inputs Verified from Shipped Documents (Gate B)
- `nvrd_council_appropriation_minutes_2026_11.pdf`: 500 peak legs/yr (`250 × 2`), VOT `CHF 36.00/hr` (VSS SN 641 820), real discount rate `3.0%/yr` over 25 years (`AF_25_3pct = 17.41315`), Phase 2 two-year deferral factor `0.94260` (`1 / 1.03^2`), RPG Art. 5 Mehrwertabgabe `CHF 320/m²` net new BGF, eligibility `is_heritage == 0` and `existing_bgf_sqm < 0.60 * lot_area_sqm * zoned_max_far`, federal viability floor `BCR >= 1.35`, binding net public capex ceilings `Phase 1 <= CHF 432.0M` and `Phase 2 <= CHF 432.0M`, objective `max sum_{P1} NPV_c + 0.94260 * sum_{P2} NPV_c`.
- **PDF Rendering Defect Found (`FIX_NOW`):** On Page 1, Section 3.1 of `nvrd_council_appropriation_minutes_2026_11.pdf` reads verbatim:
  > *"Only corridors achieving BCR_c >= 1.35 qualify for 2027-2030 funding; corridors with BCR_c = 1.35), net public capital expenditure is strictly capped at CHF 432.0M..."*
  An unescaped `< ... >` span (`< 1.35 are deferred past 2030. Among qualifying corridors (BCR_c >`) was swallowed during PDF generation. Because the first half of the sentence (`Only corridors achieving BCR_c >= 1.35 qualify for 2027-2030 funding`) and Page 2's Statutory Parameter table (`BCR >= 1.35 (else Defer post-2030)`) unambiguously pin the rule, this does not create an unpinned fork, but the PDF sentence must be regenerated cleanly.
- `basel_corridor_engineering_dossier.docx` (extracted via XML parser including both tables): Table 1 gross capex (`350.0, 372.0, 316.0, 232.0, 162.0, 156.0` MCHF), annual O&M (`7.5, 13.8, 2.8, 2.2, 1.4, 1.2` MCHF/yr), feeder speedup `delta_iv_min` (`4.5, 4.2, 4.6, 4.4, 5.4, 5.2` min), trunk headways (S1/S3/S6 `15 min`, Tram 10 `10 min`), direct single-seat shares (`24%, 26%, 44%, 48%, 36%, 34%`); Section 2 walk speed `4.5 km/h = 75.0 m/min` (VSS SN 640 070) and Table 2 `POST_UPGRADE_NEW` underpass eligibility (Birstal, Rheinfelden, Laufental, Wiesental only; Ergolz and Leimental unchanged); Section 3 fixed outer feeder departure slots & fixed trunk clock-face pulses across `07:00–08:30`.
- `nvrd_planning_correspondence.eml`: confirms 214 core operating weekdays, stripping non-OK sensor flags and duplicate `vehicle_run_id` retry packets before daily summation, UTF-8 umlaut harmonization via `Z01–Z12`, cross-border inflows already included in 2026 totals, Swiss UID punctuation/spacing normalization, and excluding non-`COMPLETE` mystery-rider audit rows.

### A.2 Independent Derivation vs Author Values

| Step / Item | Independent Derivation | Author Value | Status / Notes |
|---|---|---|---|
| **Step 1 Cleaning** (`rhine_birs_screenline_counts_2026.csv`) | `537` non-OK (`320` TEST_RUN + `217` CALIBRATION_FAULT), `400` duplicate `vehicle_run_id` retry packets (`PKT-*-R1`, identical APC), `44,940` valid rows (`214 × 210`), `214` weekdays | `537` non-OK, `400` retries, `214` weekdays | **Agree** (clean order invariant) |
| **Step 1 2-way `(O, D)` IPF screenline MAPE** | `20.9135%` (`20.91%`) | `20.92%` | **Minor mismatch** (`0.01 pp`) |
| **Step 1 3-way KL-IPF Core Volumes (trips/day)** | Birstal `9,421.83` (`9,422`), Rheinfelden `9,440.68` (`9,441`), Laufental `5,310.38` (`5,310`), Wiesental `4,591.57` (`4,592`), Ergolz `4,029.07` (`4,029`), Leimental `4,295.47` (`4,295`); **sum = `37,089.00` = `D_core`** (order-invariant across ODS/SOD/OSD, `0.0000%` MAPE) | Birstal `9,422`, Rheinfelden `9,441`, Laufental `5,311`, Wiesental `4,592`, Ergolz `4,030`, Leimental `4,296`; **sum = `37,092`** (`+3` over `D_core`) | **Minor author error** (`+0.53` to `+0.93` on 3 corridors, matching stopping IPF around iter ~172 instead of full convergence; all <0.025%, no Combine impact) |
| **Step 2 Mystery-Rider Audit Cleaning & RMSE** | `189` `COMPLETE` of `194` (`5` NaN aborted/GPS). RMSE: Sched+Net **`0.3093 min`**, Freq+Eucl **`11.7291 min`**, Sched+Eucl **`16.1345 min`** (Freq+Net `6.2653 min`) | `189` of `194`; RMSE: `0.304`, `11.748`, `16.209 min` | **Count agrees; minor 3rd-decimal diagnostic mismatch** on RMSE (refutation factor 38×–52× intact) |
| **Step 2 Scheduled Door-to-Door Savings (min/trip, 1.0-min `[0..89]` grid)** | Birstal `13.6198` (`13.62`), Rheinfelden `13.3231` (`13.32`), Laufental `10.6588` (`10.66`), Wiesental `10.4310` (`10.43`), Ergolz `1.9440` (`1.94`), Leimental `1.7680` (`1.77`) | `13.62`, `13.32`, `10.66`, `10.43`, `1.94`, `1.77` | **Exact agreement** (all 6 corridors) |
| **Step 3 Eligibility & UID Linkage** | Hist `4,092` / `4,396`, Cand `2,416` / `2,622`; `0` boundary parcels at `util == 0.60`; `100%` normalized UIDs in HR (`6,891` entities, chain depths 0–2); `K_ult` identical on all-parcels vs eligible-only (`0` diffs across `6,508` eligible parcels) | `4,092` hist, `2,416` cand, `6,891` HR entities | **Exact agreement** |
| **Step 3 Empirical Small-Lot Diagnostic & MLE** | `K_ult=1`: `57.45%` (`57.5%`), `K_ult>=5`: `5.13%` (`5.1%`), gap `0.5233` (`0.523`); MLE (`s=140`): `a0 = 1870.59 sqm` (`1870.6`), `gamma = -1.7470` (`-1.747`), gap abs err `0.0148`; numerical Hessian (`a0/1000`): full rank `6`, `cond(H) = 139.43` (`139.4`), identical optimum from 6/6 dispersed starting points (`a0 ∈ [1200, 2600]`) | `57.5%`, `5.1%`, `0.523`; `a0 = 1870.6`, `gamma = -1.747`, `cond(H) = 139.4`, gap err `0.0148` | **Exact agreement** |
| **Step 3 Expected RPG Art. 5 Co-Financing (MCHF)** | Birstal `147.185` (`147.2`), Rheinfelden `158.600` (`158.6`), Laufental `165.266` (`165.3`), Wiesental `91.675` (`91.7`), Ergolz `62.746` (`62.7`), Leimental `51.853` (`51.9`) | `147.2`, `158.6`, `165.3`, `91.7`, `62.7`, `51.9` | **Exact agreement** (all 6 corridors) |
| **Combine — Corridor Annual Benefit / PV_Net / K_net / BCR / NPV** | **Birstal:** Ben `38.497` (`38.5`), PV_Net **`539.756` (`539.8`)**, K_net `202.815` (`202.8`), BCR `2.6613` (`2.661`), NPV `336.941` (`336.9`). **Rheinfelden:** `37.7 / 416.8 / 213.4 / 1.953 / 203.4`. **Laufental:** `17.0 / 246.9 / 150.7 / 1.638 / 96.2`. **Wiesental:** `14.4 / 211.9 / 140.3 / 1.510 / 71.6`. **Ergolz:** `2.4 / 16.5 / 99.3 / 0.167`. **Leimental:** `2.3 / 18.8 / 104.1 / 0.180`. | Identical on 29 of 30 figures; author wrote Birstal `PV_Net CHF 539.7 million` | **29/30 exact; 1 minor rounding mismatch** (Birstal `PV_Net` `539.756` rounds to `539.8`, not `539.7`) |
| **Combine — Binding 0-1 Capital Knapsack** | **P1 = Birstal + Rheinfelden** (`K1 = 416.215` -> `416.2M`, util `96.35% -> 96.3%`, headroom `15.785 -> 15.8M`, min 3-corridor adding to P1 = `556.540 -> 556.5M`, P1 NPV `540.307 -> 540.3M`); **P2 = Laufental + Wiesental** (`K2 = 291.059 -> 291.1M`, util `67.37% -> 67.4%`, disc NPV `158.132 -> 158.1M`); **Defer = Ergolz + Leimental**; total viable net capex `707.274 -> 707.3M`; **Discounted Program NPV = `698.439 -> 698.4M`** | Exact match on every figure and call | **Exact agreement** |

### A.3 Verification of Alternatives Box Valid Routes & Wrong Approaches (Rule 3 & Part A.6)

| Box Entry | Author Claimed Figures & Outcome | Independently Recomputed | Status / Pin Verification |
|---|---|---|---|
| **Valid #1:** Step 1 Weighted Chi-Square / GLS (KKT) | Rhe `8,877`, Erg `4,319`, Lei `4,569` (in-band, same call) | Unconstrained KKT exact match (`8,877 / 4,319 / 4,569`), **BUT contains negative cell flows (`min = -182.69`)**! Non-negative GLS QP (`T >= 0`): Rhe `9,196`, Erg `4,130`, Lei `4,439` (in-band, same call, NPV `683.3M`) | **Flagged (`FIX_NOW`):** replace unconstrained KKT with physically valid non-negative GLS QP |
| **Valid #2:** Step 1 Minimum Hellinger-Distance | Rhe `9,434`, Erg `4,041`, Lei `4,291` (in-band, same call) | Exact convex Minimum Hellinger (`min sum (sqrt(T)-sqrt(T0))^2` s.t. `M T = b`): **Rhe `9,583`, Erg `3,957`, Lei `4,225`** (all in-band, same call, NPV `707.0M`) | **Minor mismatch (`FIX_NOW`):** update to exact convex Hellinger figures (`9,583 / 3,957 / 4,225`) |
| **Valid #3:** Step 2 0.5-min departure grid | Bir `13.71`, Rhe `13.33`, Erg `1.94` | `13.708`, `13.330`, `1.944` (all in-band, same call, NPV `701.2M`) | **Exact agreement** |
| **Valid #4:** Step 2 `+0.20`-min platform buffer | Bir `13.62`, Rhe `13.32`, Erg `1.94` | `13.620`, `13.323`, `1.944` (all in-band, same call, NPV `698.4M`) | **Exact agreement** |
| **Valid #5:** Step 3 Sharp Step-Logit (`a0=1870.6`) | Lau `158.2`, Erg `65.7`, Bir `141.9` | `158.25`, `65.71`, `141.86` (all in-band, same call, NPV `677.3M`) | **Exact agreement** |
| **Valid #6:** Step 3 Sharp Step-Probit (`a0=1870.6`) | Lau `157.9`, Erg `64.3`, Bir `141.9` | `157.86`, `64.26`, `141.86` (all in-band, same call, NPV `677.0M`) | **Exact agreement** |
| **Wrong #1:** 2-way IPF + Freq/Eucl + 10-feat Parcel-Only | S1 `5,924/7,266/7,084` (20.92% MAPE); S2 `4.95/4.65/5.85` (11.748 RMSE); S3 `101.8/100.3/102.0` (0.505 gap err); flips P1 to `Ergolz & Leimental` (`CHF 123.9M`) | S1 `5,924/7,266/7,084` (`20.91%` MAPE); S2 pure Freq+Eucl **`4.50/4.20/5.40`** (`11.729` RMSE — author added unexplained `+0.45 min` even on unupgraded Ergolz); S3 `101.6/99.0/101.4` (`0.506` gap err); **flips P1 to `Ergolz & Leimental` (`CHF 123.95M`)** | **Pin valid & flip verified; minor `FIX_NOW`** on Freq+Eucl `+0.45` offset and RMSE |
| **Wrong #2a:** Pro-rata primary-screenline scaling | Rhe `6,349`, Erg `6,791`, Lei `5,814` | Exact match (`6,349.1 / 6,791.2 / 5,813.7` using S3/S2/S4 ratios); breaks `(O, D)` conservation | **Exact agreement; pin valid** |
| **Wrong #2b:** Scheduled Taktfahrplan + Euclidean walk | Bir `1.08`, Rhe `1.09`, Erg `11.54` (16.209 RMSE) | Exact savings (`1.080 / 1.092 / 11.544`); flips P1 to `Ergolz & Leimental`; baseline RMSE `16.135 min` | **Savings exact; pin valid** |
| **Wrong #2c:** Raw `owner_uid` without HR SPV resolution | Lau `89.4`, Erg `90.4`, Bir `92.7`; Bir+Rhe `K_net = 506.5M` > `432M`; gap err `0.506` | Recomputed Raw Sigmoid (`K_raw`): **Lau `86.5`, Erg `90.0`, Bir `92.6`, Bir+Rhe `K_net = 527.8M` > `432M`** (evicts Rheinfelden to P2; gap err `0.504`; unnormalized raw string gives `88.2/91.6/93.7`, `K_net = 525.1M`) | **Pin valid & eviction verified; minor `FIX_NOW`** on recomputed Raw UID figures |

---

## Part B: Determinism Audit

### B.1 Committed Answer & Deciding Steps
- **Committed Call:** `Phase 1 = Birstal & Rheinfelden` (`CHF 416.2M`), `Phase 2 = Laufental & Wiesental` (`CHF 291.1M`), `Defer = Ergolz & Leimental` (`Program NPV = CHF 698.4M`).
- **Three Independent Deciding Steps:** (1) 3-way `(O, D, S)` screenline-constrained OD reconciliation (vs 2-way IPF), (2) time-expanded *Taktfahrplan* + pedestrian-barrier network routing (vs frequency/Euclidean), (3) Swiss *Handelsregister* SPV corporate-tree resolution + footprint-gated block-assembly modeling (vs parcel-only / raw `owner_uid`). Missing any single step flips the optimal capital phasing sequence (verified in Forks #36–#39 and Wrong #2c).

### B.2 Comprehensive Fork Table & Strongest Rival (Rules 1, 2, 3, 4, 5 — 32 Forks Run in Code)

| # | Fork / Choice Point | Source | Key Figures Computed | Call & Flip? | Graded Band Status | Pin / Verdict |
|---|---|---|---|---|---|---|
| 1 | Step 1: Non-negative Weighted GLS (`T >= 0` QP) | Strong rival / Box #1 fix | Rhe `9,196`, Erg `4,130`, Lei `4,439`; NPV `683.3M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 2 | Step 1: Unconstrained KKT GLS | Box Valid #1 | Rhe `8,877`, Erg `4,319`, Lei `4,569`; min cell `-182.69` | Same (`NO FLIP`) | All 9 in-band | Standard practice rejects negative flows; NN-GLS is valid |
| 3 | Step 1: Exact Convex Minimum Hellinger-Distance | Box Valid #2 | Rhe `9,583`, Erg `3,957`, Lei `4,225`; NPV `707.0M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 4 | Step 1: Reverse KL (Burg Entropy) | Estimator neighbour | Rhe `9,682`, Erg `3,907`, Lei `4,176`; NPV `713.0M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 5 | Step 1: Non-negative Unweighted L2 | Estimator neighbour | Rhe `9,153`, Erg `4,193`, Lei `4,412`; NPV `684.7M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 6 | Step 1: MaxEnt Uniform Prior (drops 2020 OD) | Choice point | Rhe `9,530`, Erg `4,095`, Lei `4,140` (`-27` below `4,167`) | Same (`NO FLIP`) | `N_Leimental` `-0.6%` OOB | **PINNED:** PDF Sec 2.1 mandates consistency with `2020 federal commuter OD baseline` |
| 7 | Step 1: Median daily screenline (214 days) vs Mean | Aggregation / outliers | Rhe `9,439`, Erg `4,048`, Lei `4,284`; NPV `697.8M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 8 | Step 1: Raw uncleaned screenlines (keep non-OK & dups) | Missing/anomaly | Rhe `9,524`, Erg `3,788`, Lei `4,252`; NPV `718.0M` | Same (`NO FLIP`) | All 9 in-band | **PINNED:** EML Sec 1 (`non-OK sensor flags or repeated vehicle run IDs ... stripped before daily summation`) |
| 9 | Step 1: Filter screenlines to `07:00–08:30` only (keep full `O, D`) | Window fork | Bir `5,351`, Rhe `9,158`, Erg `7,608`; `P1 = Rhe + Lau`, Defer `Bir, Wie, Erg, Lei` | **FLIPS** | `N_Ergolz` OOB | **PINNED:** (1) EML Sec 1 specifies full `"daily summation"` of `INBOUND_AM`; (2) truncating `crossing_slot` drops `18.0%` (`06:30/06:45/08:45`) of peak crossings while keeping 100% of `O`/`D` (`D_KL` surges `19,388 -> 25,738`), a denominator/window mismatch error |
| 10 | Step 1: Include Outer Ring destinations (`D01–D06`) | Population fork (Rule 4) | Rhe `11,910`, Erg `11,502`, Lei `10,164`; `P1 = Bir + Wie` | **FLIPS** | 3 Step-1 OOB | **PINNED:** Prompt literally names `"Basel Core commuter volumes"`; PDF Sec 2.1 explicitly excludes `Dreispitz_Muttenz, Pratteln_Schweizerhalle, Riehen_Nord` |
| 11 | Step 1: Enforce `(screenline_id, corridor_served)` as passenger origins | Data semantics check | LP **INFEASIBLE** (`Birstal` on `S4+S6 = 8,179` > `S1 = 7,072`) | Infeasible | N/A | **PINNED (Forced by data identity):** `corridor_served` is the transit line label (e.g., S3 carries riders from multiple corridors); aggregate 6-screenline LP is feasible |
| 12 | Step 1: 2-way `(O, D)` IPF only (ignores screenlines) | Box Wrong #1 | Rhe `5,924`, Erg `7,266`, Lei `7,084`; `P1 = Bir + Wie`, Defer `Rhe, Lau, Erg, Lei` | **FLIPS** | 3 Step-1 OOB | **PINNED:** PDF Sec 2.1 mandates consistency with 2026 Rhine/Birs screenlines; 2-way breaches them by `20.91%` MAPE |
| 13 | Step 2: 0.5-min departure grid (`180` pts) | Box Valid #3 | Bir `13.71`, Rhe `13.33`, Erg `1.94`; NPV `701.2M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 14 | Step 2: Continuous limit 0.1-min grid (`900` pts) / 0.01-min | Grid discretization | Bir `13.73`, Rhe `13.31`, Erg `1.94`; NPV `703.5M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 15 | Step 2: `1.0-min` inclusive endpoints `[0..90]` (`91` pts) | Boundary case | Bir `13.61`, Rhe `13.31`, Erg `1.94` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 16 | Step 2: `+0.20`-min & `+1.00`-min transfer buffer | Box Valid #4 / constant | Identical (`13.62 / 13.32 / 1.94`; buffer up to `2.00 min` unchanged!) | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted; huge pulse slack >= 4.9 min post-upgrade) |
| 17 | Step 2: Equal `1/6` neighborhood weights | Weights fork | Bir `13.64`, Rhe `13.32`, Erg `1.94`; NPV `705.1M` | Same (`NO FLIP`) | All 9 in-band | **PINNED:** PDF Sec 2.1 (`published neighborhood catchment weights`), yet even unweighted stays in-band and holds call |
| 18 | Step 2: Exclude direct-rider pedestrian access gain | Scope fork | Bir `13.32`, Rhe `13.03`, Erg `1.94`; NPV `660.9M` | Same (`NO FLIP`) | All 9 in-band | **PINNED:** DOCX Sec 3 (`Single-seat direct riders save delta_iv_min ... plus any station pedestrian access reduction funded in Table 2`), yet still in-band |
| 19 | Step 2: Walk speed `5.0 km/h` (vs `4.5 km/h`) | Constant fork | Bir `13.52`, Rhe `13.21`, Erg `1.94`; NPV `688.5M` | Same (`NO FLIP`) | All 9 in-band | **PINNED:** DOCX Sec 2 (`4.5 km/h = 75.0 m/min`, exact match to `walk_min` in SQLite), yet still in-band |
| 20 | Step 2: `SCHOOL_HOLIDAY` timetable vs `WEEKDAY_CORE` | Calendar/window | Bir `2.31`, Rhe `2.23`, Erg `1.94`; all deferred | **FLIPS** | 2 Step-2 OOB | **PINNED:** PDF Sec 2.1 & DOCX Sec 3 explicitly mandate `"core operating weekdays"` (`WEEKDAY_CORE`) |
| 21 | Step 2: Freq `IVT+H/2` + Ped Network (ignores Takt pulses) | Box Wrong / neighbour | Bir `7.72`, Rhe `7.16`, Erg `5.40`; all deferred | **FLIPS** | 3 Step-2 OOB | **PINNED:** PDF Sec 2.1 (`complete scheduled door-to-door`), DOCX Sec 3 (`clock-face pulses`), and `6.265 min` vs `0.309 min` mystery-rider RMSE |
| 22 | Step 2: Scheduled Taktfahrplan + Euclidean walks | Box Wrong #2b | Bir `1.08`, Rhe `1.09`, Erg `11.54`; `P1 = Erg + Lei` | **FLIPS** | 3 Step-2 OOB | **PINNED:** `basel_pedestrian_network.sqlite` physical barriers + `16.135 min` vs `0.309 min` mystery-rider RMSE |
| 23 | Step 3: Free sigmoid scale `s` (estimated `167.7` vs `140`) | Constant fork (unpinned `140`) | Lau `166.3`, Erg `62.3`, Bir `147.9`; NPV `701.5M` | Same (`NO FLIP`) | All 9 in-band | Unpinned constant `140` is completely harmless; free `s` is inside band |
| 24 | Step 3: Drop `+200` denominator stabilizer (`log(unused/existing)`) | Constant fork (unpinned `200`) | Lau `165.8`, Erg `61.6`, Bir `147.2`; `a0=1855` | Same (`NO FLIP`) | All 9 in-band | Unpinned constant `200` is completely harmless; `+0` is inside band |
| 25 | Step 3: Sharp Step-Logit & Step-Probit (`a0=1870.6` and profile-MLE `1910`) | Box Valid #5 & #6 | Lau `157.9–159.8`, Erg `63.8–65.7`, Bir `141.9–142.9`; NPV `677–682M` | Same (`NO FLIP`) | All 9 in-band | Valid routes (admitted) |
| 26 | Step 3: Linear Interaction Logit (`area * log K_ult`) | Estimator neighbour | Lau `168.9`, Erg `60.9`, Bir `149.2`; NPV `710.1M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 27 | Step 3: Piecewise-Linear Spline Logit (`5` knots × `log K_ult`) | **Strongest Semi-Parametric Rival** | Lau `169.6`, Erg `59.2`, Bir `150.4`; NPV `712.1M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted) |
| 28 | Step 3: Regularized GBDT (`nt=60` across 3 seeds `42, 7, 2026`; `nt=80` across 3 seeds) | **Strongest ML Rival + Seed Check** | `nt=60`: Lau `158.6–160.5`, Erg `60.1–60.6`, Bir `142.8–143.8` (`ALL in-band`); `nt=80`: Lau `161.5–163.5`, Bir `144.8–146.7`, Erg `58.4–58.7` (`-0.4` to `-0.7` below `59.1`) | Same (`0/6 FLIPS`) | `nt=60`: all in-band; `nt=80`: `F_Erg` `-0.7M` below edge | Call rock-solid across all seeds; `nt=60` all in-band; note widening `F_Ergolz` lower bound from `59.1` to `58.0` admits deeper ML trees too |
| 29 | Step 3: Historical Zone Fixed Effects (mean intercept) | Spec / confounding | Lau `162.8`, Erg `64.0`, Bir `145.1` (`LRT = 4.87, df=3, p=0.18`); NPV `688.0M` | Same (`NO FLIP`) | All 9 in-band | Valid route (admitted; zone effects insignificant) |
| 30 | Step 3: Binary `(K_ult > 1)` vs Linear `(K_ult - 1)` | Functional form ceiling | Linear: `F_Erg 54.2`, Same call (`2*dNLL = 18.3`); Binary: `F_Erg 82.2`, **FLIPS** to `Bir+Lau` (`2*dNLL = 231.6`) | Linear: No flip; Binary: **FLIPS** | Binary 3 OOB | **PINNED BY DATA:** Historical small-lot rates decline monotonically (`K=1: 57.7%, K=2: 30.6%, K=3: 19.2%, K=4: 12.9%, K>=5: 5.1%`); Binary collapses `K=2` and `K>=5` to `13.2%` (`p < 1e-50`) |
| 31 | Step 3: Unscreened parcels (ignore heritage / `<60%` FAR) | Eligibility fork | Lau `165.6`, Erg `64.4`, Bir `146.3`; NPV `700.3M` | Same (`NO FLIP`) | All 9 in-band | **PINNED:** PDF Sec 2.3 (`restricted strictly to non-heritage under-utilized parcels ... < 60%`) |
| 32 | Combine: Exact `AF`/`1/1.03^2` vs 5-dec doc & `PV_Net` obj & **Joint Strongest Rival (`NN-GLS + 0.1-min + Spline`)** | Rounding / order / joint rival | Exact AF/Def2: NPV `698.44M`; Joint Rival: NPV `702.07M`, `K1 = 408.6M`, all 9 in-band | Same (`NO FLIP`) | All 9 in-band | Completely invariant to rounding, objective (`NPV` vs `PV_Net`), and joint strongest rivals |

### B.3 Cartesian Valid-Method Robustness, Margins, Prompt Replay, Seeds & Anomalies
- **Cartesian Valid-Method Grid (7 valid Step-1 × 5 valid Step-2 × 11 valid Step-3 = 385 combinations):** **`0 / 385` flips** (100% yield `Phase 1 = Birstal & Rheinfelden`, `Phase 2 = Laufental & Wiesental`, `Defer = Ergolz & Leimental`). Across all 385 combinations: minimum Phase-1 headroom is **`CHF 4.03 million`** (Step-Probit, `K1 = 427.98M <= 432.0M`), minimum viable corridor BCR is **`1.450`** (vs `1.35` floor), maximum deferred corridor BCR is **`0.208`** (vs `1.35` floor).
- **Margin Analysis (Part B.7):**
  - Baseline NPV lead over runner-up schedule (`P1 = Birstal + Laufental, P2 = Rheinfelden + Wiesental`, `NPV = CHF 692.29M`) is **`CHF 6.15 million`** (exact for fixed inputs; positive across all 385 valid combinations).
  - Phase-1 budget headroom (`CHF 15.8M` baseline; range `CHF 4.03M` to `CHF 23.4M` across all valid Step-3 models) never crosses `0`, though at `CHF 4.03M` under Step-Probit the lower margin is thin (note under `improve`, not a fail since 0/385 valid variants cross `CHF 432.0M`).
  - Viability floor margins are massive: lowest viable corridor (`Wiesental`, BCR `1.510`, range `1.450–1.564`) sits `>= +0.100` above `1.35`; highest deferred corridor (`Leimental`, BCR `0.180`, range `0.165–0.208`) sits `>= 1.14` below `1.35`.
- **Prompt-Instruction Replay (Part B.6) & Population as Named (Rule 4):** Every sentence in `prompt.txt` is followed literally. `"morning-peak Basel Core commuter volumes"` matches `NVRD-RES-2026-11` Sec 2.1 (`CENTRAL_CORE` districts `D01–D03`) identically; dashboard and workbook contents map 1-for-1 to the requested deliverables.
- **Reproducibility & Seeds (Part B.9):** All author steps (3-way KL-IPF, Dijkstra + 1.0-min uniform grid, 6-start BFGS nonlinear MLE, exact 0-1 integer enumeration) are 100% deterministic (zero stochastic steps; 6/6 dispersed MLE starting points converge identically to 6 decimals; stochastic GBDT rival holds the exact call across 3 independent seeds `42, 7, 2026`).
- **Data Anomalies (Part B.10):** All Layer-1 anomalies (`537` non-OK APC rows, `400` duplicate `vehicle_run_id` retry packets, UTF-8 umlaut variants across `Z01–Z12`, `5` non-`COMPLETE` mystery-rider rows with `NaN` times, Swiss UID spacing/punctuation variants, heritage and `>=60%` FAR parcels) have explicit, unambiguous policies in `nvrd_planning_correspondence.eml` and `nvrd_council_appropriation_minutes_2026_11.pdf`. Zero boundary parcels sit at `util == 0.60`.

---

## Rules 8, 9, and 10 Checks (Anti-Template, Zero Planted Contests, Real-World Mirroring)

- **Rule 8 (Zero template closeout in answer blocks):** **MINOR `FIX_NOW` WORDING CLEANUP.** Zero occurrences of `F1`/`F2`/`F3`, closed-archive checklists, `"drop-one lattice"`, `"Cartesian method grid"`, or `"0/N flips"`. One minor internal term (`"Clean Layer-1 operational records"`) appears in Step-by-Step Step 1 bullet 2 and should be reworded to `"Clean operational APC records"`.
- **Rule 9 (RED FLAG — Zero planted model-selection contests):** **PASS.** Grep across all three governing documents (`PDF`, `DOCX`, `EML`) returned **zero hits** for RMSE, MAPE, Brier, deviance, BIC, AIC, holdout, CV, or any estimator/method name (`IPF`, `Hellinger`, `Dijkstra`, `sigmoid`, `logit`, `probit`, `knapsack`). Step 1 enforces physical screenline conservation, Step 2 enforces scheduled clock-face + pedestrian-barrier physics (validated against field mystery-rider timings), and Step 3 resolves real Swiss *Handelsregister* corporate ownership trees (`parent_uid` recursion) — every valid statistical/ML model on `K_ult` agrees on the call.
- **Rule 10 (Real-world mirroring & mixed-step-kinds audit):** **PASS.** Mixed step kinds across three distinct analytical disciplines — only **1** statistical modeling step (Step 3, coupled with recursive JSON corporate-tree entity linkage & cadastral screening), alongside constrained matrix reconciliation + APC log cleaning (Step 1), deterministic spatial graph shortest-path + timetable simulation (Step 2), and binding 0-1 capital-budget knapsack (Combine). Zero Gen-2 recipe drift (no ratified tier table, no 3 disjoint simulated estimator-trick streams, no exact round grids or N(0,1) latent indices; realistic Basel geography, Swiss LV95 coordinates, 214 operating weekday calendar with seasonal Q1–Q4 variation, heterogeneous block sizes 5–13 parcels, realistic Swiss `AG`/`GmbH`/`Holding AG` corporate hierarchies, and two realistic unlabelled distractors).

---

## Fix (`must_fix` Items for `FIX_NOW` Disposition)

No redesign, no prompt edit, and no change to the committed phasing decision is needed. Apply these targeted repairs before platform runs:

1. **Repair corrupted sentence in `nvrd_council_appropriation_minutes_2026_11.pdf` (Page 1, Section 3.1):** Escape `<` and `>` before PDF rendering so Section 3.1 reads cleanly (`"...qualify for 2027-2030 funding; corridors with BCR_c < 1.35 are deferred past 2030. Among qualifying corridors (BCR_c >= 1.35), net public capital expenditure is strictly capped at CHF 432.0M..."`) instead of the truncated `"corridors with BCR_c = 1.35), net public capital expenditure..."`.
2. **Reconcile minor Step 1 & Combine rounding figures in `submission.md`:**
   - Update Step 1 converged KL-IPF corridor volumes to `Laufental 5,310`, `Ergolz 4,029`, `Leimental 4,295` (summing exactly to `37,089` = `D_core`, rather than `5,311 / 4,030 / 4,296` summing to `37,092`), and update 2-way IPF screenline MAPE from `20.92%` to `20.91%`.
   - Update Combine Birstal `PV_Net` from `CHF 539.7 million` to `CHF 539.8 million` (`539.756 MCHF`).
   - Update Step 2 baseline audit RMSE diagnostics to `0.309 min` (vs `0.304`), `11.729 min` (vs `11.748`), and `16.135 min` (vs `16.209`).
3. **Tighten Alternatives Box figures and pins in `submission.md`:**
   - Replace Valid Route #1 (unconstrained KKT GLS, which produces a `-182.69` negative OD cell) with **Non-negative Weighted GLS QP (`T_ij >= 0`)**: `Rheinfelden 9,196, Ergolz 4,130, Leimental 4,439 trips/day`.
   - Update Valid Route #2 (Exact Convex Minimum Hellinger-Distance) from `9,434 / 4,041 / 4,291` to `9,583 / 3,957 / 4,225 trips/day`.
   - Update Wrong Approach #1 pure Freq `IVT+H/2` + Euclidean savings from `4.95 / 4.65 / 5.85` to `4.50 / 4.20 / 5.40 min/trip`, and Wrong Approach #2c Raw `owner_uid` figures from `89.4 / 90.4 / 92.7` (`K_net 506.5M`) to `86.5 / 90.0 / 92.6 MCHF` (`K_net 527.8M`, gap error `0.504`).
4. **Wording & self-contained rebuild clarity in `submission.md` (Rules 6 & 8):**
   - Replace `"Clean Layer-1 operational records"` (Step 1 bullet 2) with `"Clean operational APC records"`.
   - In Step 2 bullet 4, explicitly state the 90 integer-minute grid `[07:00, 07:01, ..., 08:29]`, and in Step 3 bullet 4 note `cond(H) = 139.4` in scaled `a0/1000` coordinates.
   - *(Optional improvement)* Widen `F_Ergolz` lower band slightly from `59.1` to `58.0 MCHF` so deeper 80-tree GBDT models (`58.4–58.7 MCHF`) also sit cleanly inside band while retaining a `>21 MCHF` margin against every wrong approach (`90.0–100.3 MCHF`).

---

Verdict: DETERMINISTIC
Disposition: FIX_NOW
