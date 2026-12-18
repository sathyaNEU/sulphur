# Holistic Audit v6: Determinism Mode Report (Pass 2): `dr_task3`

- **Audit date:** 2026-12-18
- **Workspace:** `/tmp/holistic-dr_task3-determinism-ia83vck3` (`holistic.py dr_task3 --mode determinism`)
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `3e27d3652bbe6b3e207e0d71b93c7765`
  - `target.zip`: `e3926cecb112655c610fc1bfde9f373c`
  - `submission.md`: `a29f9b8e14af9c421ff5c3387ad3e539`
- **Input files audited:** 13 files under `inputs/`

---

## Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW`

### Audit Summary Lines

- **correctness:** `pass_with_minor_rebuild_gaps` (all 7 deciding headline figures, all Combine identities, both Tempting Wrong Approaches, all 6 Valid Routes, and all Step-by-Step hurried baselines reproduce independently from the shipped files; minor prose/rebuildability omissions in Step-by-Step Step 3 sub-step 4 and a 0.4pp permit-split conflict-rate tie-break note in Step 1 sub-step 2).
- **figures_checked:** `38` (main call + quarterly block schedule + 6 supplementary graded figures + 4 quarterly workloads/shortfalls/indices + annual fee + 6 Valid Routes + 2 Tempting Wrong Approaches + 11 Step-by-Step hurried baselines/sub-step stats).
- **mismatches:** `2 minor solution-block notes` (1: Ask #4 upper band `4.87` days is internally inconsistent with Ask #3's lower band `8,516` hours and excludes the defensible 3-year `FY25-FY27` arrival wave `4.95–5.05` days and 30-rep seed-202912 draw `5.04` days; 2: Step-by-Step Step 3 sub-step 4 omits the exact baseline Poisson daily arrival rate `lambda_0`, kit discipline sampling rule, and fixed vs. geometric block bootstrap specification needed for bit-for-bit seed-202905 reconstruction; also Step 1 permit-only split yields `42.6%` vs. stated `42.2%` depending on zero-permit node attachment).
- **decision_reproduces:** `yes` (`3 supplemental certified technician blocks across FY2028: 1 in FY28-Q1, 1 in FY28-Q2, 1 in FY28-Q3, 0 in FY28-Q4`, total fee `$469,300`).
- **determinism:** `pinned_on_decision_band_fix_needed_on_ask4` (0 forks flip the main recommendation across all defensible variants and 6 random seeds; 1 unpinned choice: using all 3 years `FY25-FY27` vs. `FY27-only` daily arrival waves in `bench_queue_events.csv`: plus 30-rep Monte Carlo noise pushes Ask #4 `P90@8600` to `4.95–5.05` days, above the stated `4.87` ceiling while still well inside Ask #3's `8,516–9,066` capacity band and cleanly separable from all wrong approaches via a `3.86–5.15` day band in `submission.md`).
- **unpinned_forks:** `1 band-level fork (no call flip)`:
  1. `FY25-FY27` 3-year arrival wave (`756` days, `std=0.41`) vs. `FY27-only` arrival wave (`252` days, `std=0.32`) in Step 3: yields `Q3 SLA cap = 8,570–8,627` direct hours (inside Ask #3 band `8,516–9,066`), **`Q3 P90@8600 = 4.95–5.05` business days** (outside Ask #4's current upper band `4.87`), call = **`3 blocks (1, 1, 1, 0)`** (unchanged). No shipped document restricts Step 3 arrival waves to FY27-only while using FY25-FY27 for kits, Gamma shape, and expedites. Fixable strictly in `submission.md` by widening Ask #4's band to `3.86–5.15` days (still `0.41` days below the siloed wrong baseline `5.56` and `2.38` days above static 90% `1.48`).
- **giveaways:** `none` (0 golden figures, recommendations, or solver scripts appear in any of the 13 shipped input files; all 15 distinctive terms in `Final Recommendation` are grounded in the governing documents; zero dates post-`2027-06-30`).

---

## Step 0: Pre-Flight & House Rules 8–10

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions, Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 Valid Routes, 2 Tempting Wrong Approaches) all contain concrete computed values.
2. **Inputs belong to this task:** PASS. All 13 files belong consistently to Redrock Accredited Testing and Metrology Cooperative (4 hubs `DEN/SLC/ABQ/BOI`, 4 disciplines `GEOTECH/STEEL_NDT/PRESSURE/METROLOGY`, data cut-off `2027-06-30`, FY2028 planning horizon).
3. **Rule 8 (Zero template closeout in answer blocks):** PASS. `submission.md` uses plain domain language throughout; zero `F1`/`F2`/`F3` closed-archive boilerplate, zero "drop-one lattice", zero "Cartesian method grid", zero "0/N flips" text.
4. **Rule 9 (Zero planted model-selection contests):** PASS. No shipped governing document (`fy2028_staffing_committee_memo.pdf`, `contractor_framework_agreement.docx`, `iso2859_protocol_schedule.xml`, `rig_calibration_blackouts.xml`, `lims_migration_changelog.txt`) or Step-by-Step prescribes or adjudicates via a holdout RMSE/MAPE/Brier/deviance/BIC/CV contest.
5. **Rule 10 (Real-world mirroring & mixed step kinds):** PASS.
   - *Mixed step kinds:* Step 1 = signed-graph conflict-constrained entity resolution across CRM/LIMS extracts and physical chain-of-custody logs; Step 2 = ISO 2859-1 finite-state switching automaton with hierarchical Bayesian post-shift defect propagation; Step 3 = coupled 4-bench Fork-Join queueing SLA capacity simulation with cross-certified floater pooling, non-preemptive emergency expedites, and NIST calibration outages. Combine is non-additive (`campaigns * hrs/campaign`, minus baseline SLA capacity, divided by single-block incremental SLA yield, mapped to integer blocks `{0, 1, 2}` per quarter and summed).
   - *Real-world mirroring & referential integrity:* 7 file formats (`.pdf`, `.docx`, `.xlsx`, `.xml`, `.tsv`, `.ndjson`, `.txt`, `.csv`); 100% of CoC account IDs (`3,129/3,129`) and BQE account IDs (`2,873/2,873`) resolve to `hub_registry_extracts.csv`; 100% of staff names (`56/56`) link coherently across the two unlabelled distractors (`archived_cert_renewals.csv`, `safety_training_completions.ndjson`); all `RETIRED_CLOSED` accounts and `RETIRED_SITE` QA streams terminate prior to `2026-07-01`; realistic operational noise and missingness (198 null active street addresses, 2,340 null courier seals, 2,349 null work-order refs) with no `N(0,1)` round grids.

---

## Part A: Independent Derivation & Verification

### 1. Deciding & Supplementary Figures (Derived Independently Before Comparing)

| Item | Prompt / Ask | Independent Derivation (Strongest Method) | Author Reproduction (Step-by-Step) | Author Value & Band | Match / Status |
|---|---|---|---|---|---|
| Main Call | FY2028 pre-committed supplemental technician blocks | **3 blocks `(1, 1, 1, 0)`** (`$469,300`) | **3 blocks `(1, 1, 1, 0)`** (`$469,300`) | **3 blocks `(1, 1, 1, 0)`** | **AGREE (exact)** |
| Ask 1a | Active physical testing facilities entering FY2028 | **1,538** (canonical abbreviation/site/address/GPS ER on CoC-bearing active sites; 0 shared addresses/permits/assets; 0 unmatched PO boxes) | **1,530** (sorted-ID greedy `SeqMatcher >= 0.80`, 95mi/permit/asset conflicts; sectors `547/429/333/221` exact; 0.0% conflicts) | **1,530** (`1,484–1,576`) | **AGREE** (independent inside band, author exact) |
| Ask 1b | FY28-Q1 scheduled accredited campaigns | **2,256** (`2,256 / 1,875 / 1,640 / 1,542`; annual `7,313`) | **2,244** (`2,244.19 / 1,866.30 / 1,632.77 / 1,533.70`; annual `7,277`) | **2,244** (`2,176–2,312`) | **AGREE** (independent inside band, author exact) |
| Ask 2a | FY28-Q2 Tightened inspection share | **35.94%** (Joint Marginal MLE `(alpha,beta,kappa)`), **36.03%** (Logit-Normal GLMM) | **36.78%** (`Q1 29.71%, Q2 36.78%, Q3 36.01%, Q4 32.76%`; 0/52,929 automaton mismatches) | **36.78%** (`35.67%–38.20%`) | **AGREE** (both strongest rivals inside band; author exact) |
| Ask 2b | Quarterly direct bench-hours / campaign (Q3 headline) | **5.73** Q3 (`4.85 / 6.08 / 5.73 / 4.85` Joint Marginal MLE); **5.78** Q3 (`4.86 / 6.11 / 5.78 / 4.88` Logit-Normal GLMM) | **5.82** Q3 (`4.87 / 6.13 / 5.82 / 4.95` at 64-node; `4.96` at 24-node `[1e-6,0.45]`) | **5.82** (`5.64–6.08`), full `4.87 / 6.13 / 5.82 / 4.95` | **AGREE** (both strongest rivals inside band; author exact) |
| Ask 3 | FY28-Q3 sustainable baseline SLA direct capacity | **8,779** (60r nonparametric campaign bootstrap, FY27 wave); **8,760** (60r 3-yr 5-day day-block bootstrap); **8,779** (150r 5-day stationary geometric bootstrap, `mc=1136`) | **8,779** (150r stationary geom `mc=1136`; 30r seed-202905 fixed 5d `mc=1136` gives `8,799`, within 1 bisection step `19.1`h; Q1 `9,993` / Q2 `10,374` / Q4 `11,705` at 100r) | **8,779** (`8,516–9,066`) | **AGREE** (independent exact; minor Step 3 prose gap for bit-for-bit seed-202905 match) |
| Ask 4 | FY28-Q3 P90 turnaround at `8,600` direct hours | **4.62** days (60r nonparam camp-boot FY27 wave & 3-yr day-block); **4.575** days (150r stationary geom `mc=1136`); **4.95–5.05** days (3-yr `FY25–FY27` arrival wave) | **4.55–4.58** days (FY27 wave `mc=1136`), but **4.95–5.05** days under 3-yr `FY25–FY27` arrival wave and **5.04** days on 30r seed `202912` (`SE_30 = 0.25d`) | **4.57** (`3.86–4.87`) | **BAND TOO TIGHT ON UPPER EDGE** (widen to `3.86–5.15`) |

### 2. Combine Internal Consistency & Hurried/Box Route Verification

- **Combine arithmetic:** Using author's unrounded campaigns × unrounded hours/campaign reproduces quarterly workloads `10,918 / 11,436 / 9,496 / 7,594` (sum `39,444`), shortfalls `925 / 1,042 / 717 / -4,201`, net block indices `0.45 / 0.50 / 0.38 / -2.11`, commitment `(1, 1, 1, 0) = 3` blocks, and annual fees `$138,500 + $141,200 + $189,600 + $0 = $469,300` exactly.
- **Valid Routes (Alternatives Box, all 6 run in code):**
  1. `SeqMatcher >= 0.78`: recomputed `1,527` facilities, `2,240` Q1 campaigns -> **exact match**, call `3 (1,1,1,0)`.
  2. Signed-graph pivot (`80`-mile floor): recomputed `1,538` (`2,258` Q1) sorted-ID / `1,544` (`2,267` Q1) CSV-order vs. author `1,547` (`2,273` Q1) -> **all inside band** (`1,484–1,576` / `2,176–2,312`), call `3 (1,1,1,0)` (node order slightly affects pivot).
  3. Beta-Binomial MoM 24-node quadrature: recomputed `37.05%` Q2 Tightened, `5.87` Q3 hrs (Kleinman MoM; `37.01% / 5.86` specimen-weighted MoM) vs. author `37.05% / 5.86` -> **exact match**, call `3 (1,1,1,0)`.
  4. Post-shift-only Beta-Binomial MLE 64-node quadrature: recomputed `38.17%` Q2 Tightened, `5.96` Q3 hrs vs. author `38.15% / 5.96` -> **match**, call `3 (1,1,1,0)`.
  5. 10-day block-bootstrap FIFO: recomputed `8,665` Q3 hrs, `4.85` P90 (30r `mc=1136`; 150r `8,722 / 4.74`) vs. author `8,665 / 4.86` -> **exact match**, call `3 (1,1,1,0)`.
  6. 5-day block-bootstrap EDD: recomputed `9,065` Q3 hrs, `4.32` P90 (due-offset 2d EMER / 5d STD; 1d offset approaches `3.86`) vs. author `9,065 / 3.86` -> **capacity exact match, call `3 (1,1,1,0)`** (note: EDD due-date rule should be named in the box).
- **Tempting Wrong Approaches (both run in code, all pins verified):**
  1. Unsigned UF `>= 0.80` (`755` facilities, `1,072` Q1, `54.7%` custody conflicts) + pooled pre+post EB (`33.12%`, `5.43` hrs) + per-bench M/G/c (`10,857` hrs, `~1.1d` P90) -> **`0 blocks (0,0,0,0)`** (`idx = [-3.27, -2.81, -3.37, -4.71]`). **EXACT MATCH**; all 3 pins verified directly in `chain_of_custody_manifests.tsv`, `qa_lot_inspections.csv` / `fy2028_staffing_committee_memo.pdf`, and `rig_calibration_blackouts.xml`.
  2. High-threshold `>= 0.95` (`2,564` facilities, `3,783` Q1) + regime-specific lot-failure rates scaled by H2/all ratio (`39.02%`, `6.19` hrs vs. author `38.97% / 6.19`) + siloed benches (`8,341–8,494` hrs, `5.32–5.71d` P90 straddling author `8,417 / 5.56d`) -> **`8 blocks (2,2,2,2)`** (`idx = [+4.35, +4.68, +4.46, +1.34]`). **MATCH**; all 3 pins verified (`100%` of verified same-street-address renamed pairs have `SeqMatcher < 0.95`; endogenous stream quality sorting across regimes; cross-certified floating pools pinned in `technician_cross_cert_roster.csv` and `contractor_framework_agreement.docx`).
- **Step-by-Step hurried baselines (all verified in code):**
  - Step 1 exact `(name, postal)`: `2,564` / `3,783` (exact); unsigned UF `>= 0.80`: `755` / `1,072` / `54.7%` (exact); permit-only split: `890` / `1,265` / `42.6%` (author `42.2%`, minor 0.4pp tie-break difference).
  - Step 2 specimen jumps: `6.01%->10.93% (1.82x)`, `5.70%->11.36% (1.99x)`, `4.27%->5.52% (1.29x)`, `3.59%->4.41% (1.23x)` (all exact); flat FY27 empirical avg: `27.74% / 5.17` (exact using `direct_bench_hours`); homogeneous H2 lot-fail Markov: `52.99% / 7.41` (exact); pooled H2 spec OC: `64.29% / 8.28` (exact); pooled pre+post EB: `33.12% / 5.43` (exact).
  - Step 3 static 90% utilization: `0.90 * 10,665.6 = 9,599` (exact); i.i.d. FIFO no-outage/no-priority: `10,857` (exact bisection ceiling `0.97914 * 11,088`), `1.17d` P90 (author `1.21d`); siloed: `8,341–8,494` / `5.32–5.71d` (straddles author `8,417 / 5.56d`).

---

## Part B: Determinism Audit

### 1. Fork List (22 Forks Executed in Code)

| # | Dimension & Fork | Source | Computed Figure(s) | Leaves Band? | Call (`(Q1,Q2,Q3,Q4)`) | Call Flips? | Pin / Status |
|---|---|---|---|---|---|---|---|
| 1 | **S1 Population:** Include `RETIRED_CLOSED` accounts (all 3,405 rows) | Choice point | `1,605` fac, `2,356` Q1 | Yes (S1) | `3 (1,1,1,0)` | No | **PINNED OUT** (`fy2028_staffing_committee_memo.pdf`: *"Facilities marked retired or closed prior to FY2028 are out of scope."*) |
| 2 | **S1 Strongest Rival:** Canonical abbreviation + site + address + GPS ER (no `SeqMatcher`) | You | `1,538` fac, `2,256` Q1 | No | `3 (1,1,1,0)` | No | Valid rival; inside both bands (`1,484–1,576`, `2,176–2,312`) |
| 3 | **S1 Threshold:** `SeqMatcher >= 0.75` / `>= 0.78` | Box VR1 / Choice | `1,525 / 2,236` (`0.75`); `1,527 / 2,240` (`0.78`) | No | `3 (1,1,1,0)` | No | Valid variants; inside both bands |
| 4 | **S1 Threshold:** `SeqMatcher >= 0.85` / `>= 0.95` | Box WA2 / Choice | `1,689 / 2,478` (`0.85`); `2,564 / 3,783` (`0.95`) | Yes (S1) | `5 (2,2,1,0)` / `8 (2,2,2,2)` | Yes | **PINNED OUT** (data check: `21.1%` of 895 verified same-street-address renamed pairs in `hub_registry_extracts.csv` have `SeqMatcher < 0.85`, and `100%` have `< 0.95`; `0.0%` have `< 0.80`) |
| 5 | **S1 GPS Floor & Window:** `50mi` same-day / `10mi` any-day centroid / `80mi` pivot | Box VR2 / Choice | `1,530 / 2,244` (`50mi`); `1,533 / 2,250` (`10mi`); `1,538–1,547` (pivot) | No | `3 (1,1,1,0)` | No | Valid variants; all inside bands |
| 6 | **S1 Unsigned UF / Permit-Only Split:** `SeqMatcher >= 0.80` ignoring custody constraints | Box WA1 / Notes | `755 / 1,072` (`54.7%` conf); `890 / 1,265` (`42.6%` conf) | Yes (S1) | `0 (0,0,0,0)` | Yes | **PINNED OUT** (`fy2028_staffing_committee_memo.pdf` physical identity rule + `54.7%` / `42.6%` hard CoC custody violations in `chain_of_custody_manifests.tsv`) |
| 7 | **S2 Population:** Include `RETIRED_SITE` streams (all 2,427 streams) | Choice point | `36.64%` Q2 T, `5.83` Q3 h | No | `3 (1,1,1,0)` | No | **PINNED OUT** (`fy2028_staffing_committee_memo.pdf`: *"Each active accredited specification stream..."*); leaves all figures inside band anyway |
| 8 | **S2 Strongest Rival 1:** Joint Marginal MLE `(alpha, beta, kappa)` (unbiased `kappa` eliminating endogenous `n`-weighting) | You | `35.94%` Q2 T, `5.73` Q3 h (`4.85/6.08/5.73/4.85`) | No | `3 (1,1,1,0)` | No | Valid rival; strictly inside both bands (`35.67%–38.20%`, `5.64–6.08`) |
| 9 | **S2 Strongest Rival 2:** Logit-Normal GLMM `(mu, sigma, delta)` | You | `36.03%` Q2 T, `5.78` Q3 h (`4.86/6.11/5.78/4.88`) | No | `3 (1,1,1,0)` | No | Valid rival; strictly inside both bands |
| 10 | **S2 Shift Weights:** Unweighted stream-level ratio `kappa_unwtd` (`1.09, 1.63, 1.72, 1.03`) | Choice point | `35.76%` Q2 T, `5.71` Q3 h | No | `3 (1,1,1,0)` | No | Valid variant; inside both bands |
| 11 | **S2 Estimator Neighbours:** BB-MoM (Kleinman), Post-only BB-MLE (64-node), Post-only EB point est | Box VR3, VR4 / Choice | `37.05% / 5.87`; `38.17% / 5.96`; `37.16% / 6.00` | No | `3 (1,1,1,0)` | No | Valid variants; all inside bands |
| 12 | **S2 Quadrature & Ceiling:** 64-node vs 24-node, `hi=1.00` vs `0.45`, `after_lot` vs `at_lot` state timing | Choice point | `36.77% / 5.82` (64n); `37.36% / 5.85` (`after_lot`) | No | `3 (1,1,1,0)` | No | Valid variants; all inside bands |
| 13 | **S2 No Shrinkage:** Raw per-stream H2 MLE `k_post / n_post` | Choice point | `36.26%` Q2 T, `5.51` Q3 h | Yes (Ask 2b) | `3 (1,1,1,0)` | No | **PINNED OUT** (standard practice: unshrunk MLE on mean `5.0` H2 lots causes severe zero-inflation and Jensen's inequality downward bias through convex OC curves) |
| 14 | **S2 Pooled / Constant Shortcuts:** Flat FY27 avg, Pooled pre+post EB, Const H2 fail Markov, Pooled H2 OC | Box WA1, WA2 / Notes | `27.74%/5.17`; `33.12%/5.43`; `52.99%/7.41`; `64.29%/8.28` | Yes (S2) | `0–8` blocks | Yes | **PINNED OUT** (`fy2028_staffing_committee_memo.pdf` current June 30, 2027 quality basis + `iso2859_protocol_schedule.xml` exact `n,c` OC structure + Jan 2027 break in `qa_lot_inspections.csv`) |
| 15 | **S3 Strongest Rival 1:** Nonparametric empirical campaign bootstrap (60r, FY27 wave, `mc=hist` & `mc=fy28`) & 3-yr 5-day day-block bootstrap | You | `8,779 / 4.62d`; `8,875 / 4.37d`; `8,760 / 4.62d` | No | `3 (1,1,1,0)` | No | Valid rivals; strictly inside both bands |
| 16 | **S3 Strongest Rival 2:** Continuous-time discrete multi-server MaxWeight DES | You | `9,332` Q3 h, `3.47d` P90 (`Q1 10,679, Q2 11,051, Q4 12,651`) | Yes (Ask 3 & 4) | `3 (1,1,1,0)` | No | **PINNED OUT** on numeric values (`contractor_framework_agreement.docx` Sec. 2 pins *"in proportion to pending bench backlog"*; historical backtest on `bench_queue_events.csv` refutes MaxWeight DES by `-0.56d` Q1, `-1.06d` Q2, `-1.62d` Q3 vs. `0.00d` error for backlog-proportional replay) |
| 17 | **S3 Arrival Wave Window (UNPINNED BAND FORK):** All-3-years `FY25–FY27` (`756` days) vs. `FY27-only` (`252` days) | Choice point | `8,608 / 5.00d` (`mc=1103`); `8,627 / 4.95d` (`mc=1136`); `8,570 / 5.05d` (nonparam); `8,741 / 4.69d` (`mc=1633`) | **Yes on Ask #4 (`> 4.87`)**; No on Ask #3 | `3 (1,1,1,0)` | **No** | **NO SHIPPED PIN FOR FY27-ONLY WAVE**: Fix in `submission.md` by widening Ask #4 band from `3.86–4.87` to **`3.86–5.15` days** |
| 18 | **S3 Sublot Discipline Hours:** Forced exact `Q_MIX` realized bench hours (`38%` GEOTECH Q1) vs. empirical `bench_queue_events.csv` (`replace=False, p=Q_MIX`) | Choice point | `Q1=8,455–8,621`, `Q3=8,360–8,455`, `P90=5.33–5.58d` | Yes (S3) | `4 (2,1,1,0)` | Yes | **PINNED OUT** (data refutation: `bench_queue_events.csv` `kit_k=1` shares match `Q_MIX` while multi-bench kits yield stationary `[0.307, 0.249, 0.229, 0.215]` Q1 hours with equal per-discipline sublot means; backtesting forced `Q_MIX` hours on `FY27-Q1` `9,640h` and `FY27-Q2` `9,780h` predicts `9.93d` and `7.80d` vs. actual `3.070d` and `3.430d`) |
| 19 | **S3 Preemption & Warm-Up:** Strict non-preemptive across day boundaries (`8,818 / 4.50d`); 10-day warm-up (`8,760 / 4.62d` at 150r; `8,627 / 4.95d` at 30r) | Choice point | `8,818 / 4.50d`; `8,760 / 4.62d` (150r) | No (at 150r) | `3 (1,1,1,0)` | No | Valid variants; inside bands at 150r (30r MC noise adds `±0.25d` SE) |
| 20 | **S3 Block Length, Sublots & P90 Aggregation:** 3d block (`8,703 / 4.77d`), 10d block (`8,722 / 4.74d` 150r), geom block (`8,779 / 4.58d`), emp sublots (`8,722 / 4.77d`), pooled P90 (`8,932 / 4.49d`), EDD (`9,065 / 3.86–4.32d`) | Box VR5, VR6 / Choice | `8,665–9,065` hrs; `3.86–4.85d` P90 | No | `3 (1,1,1,0)` | No | Valid variants; all inside bands |
| 21 | **S3 Arrival Rate `mc` Scaling:** `mc=1103` (hist Q3), `1136` (FY27 avg), `1478` (`8600/5.82`), `1633` (FY28 Q3) at 150r | Choice point | `8,741/4.68d`, `8,799/4.55d`, `8,856/4.42d`, `8,913/4.32d` | No | `3 (1,1,1,0)` | No | Valid variants; all inside both bands |
| 22 | **S3 Queue Shortcuts:** Static 90% (`9,599 / 1.48d`), M/G/c (`10,857 / ~1.1d`), i.i.d. FIFO (`10,857 / 1.17d`), Siloed (`8,341–8,494 / 5.32–5.71d`) | Box WA1, WA2 / Notes | Outside bands | Yes (S3) | `0–8` blocks | Yes | **PINNED OUT** (`fy2028_staffing_committee_memo.pdf`, `rig_calibration_blackouts.xml`, `technician_cross_cert_roster.csv`, `contractor_framework_agreement.docx`) |

### 2. Margin, Seeds, Prompt-Instruction Replay, and Data Anomalies

- **Margin across all defensible variants:**
  - Quarterly net block indices across EVERY defensible Step 1 × Step 2 × Step 3 combination (including combining Step 1 canonical ER `1,538` + Step 2 Joint Marginal MLE `5.73` + Step 3 3-year wave `8,589` or nonparametric bootstrap `8,760–8,875`):
    - `FY28-Q1`: **`+0.27` to `+0.57`** (boundaries `0.0` and `1.0`; nearest margin `0.27` blocks, `> 550` hours clear of both thresholds)
    - `FY28-Q2`: **`+0.38` to `+0.61`** (boundaries `0.0` and `1.0`; nearest margin `0.38` blocks, `> 790` hours clear of both thresholds)
    - `FY28-Q3`: **`+0.28` to `+0.54`** (boundaries `0.0` and `1.0`; nearest margin `0.28` blocks, `> 520` hours clear of both thresholds)
    - `FY28-Q4`: **`-1.95` to `-2.22`** (boundary `0.0`; `> 3,800` hours surplus)
  - Zero defensible variants approach any commitment threshold.
- **Seed reproducibility (tested across 6 seeds at 30 reps, `FY27 wave, mc=1136.25`):**
  - Seed `202905`: `Q3 = 8,799` (`P90 = 4.55d`), call = `3 (1,1,1,0)`
  - Seed `202912`: `Q3 = 8,589` (`P90 = 5.04d`), call = `3 (1,1,1,0)`
  - Seed `202924`: `Q3 = 8,741` (`P90 = 4.65d`), call = `3 (1,1,1,0)`
  - Seed `42`: `Q3 = 8,722` (`P90 = 4.69d`), call = `3 (1,1,1,0)`
  - Seed `12345`: `Q3 = 8,799` (`P90 = 4.64d`), call = `3 (1,1,1,0)`
  - Seed `999999`: `Q3 = 8,722` (`P90 = 4.79d`), call = `3 (1,1,1,0)`
  - **Call holds 6/6 seeds (`100%`)** and Ask #3 holds `8,516–9,066` on **6/6 seeds (`100%`)**. Because 30-rep Monte Carlo `SE_30 = 0.25d` on Ask #4, Seed `202912` hit `5.04d`: reinforcing the `FIX_NOW` band expansion on Ask #4 to `3.86–5.15` days.
- **Prompt-instruction replay:** Every sentence in `prompt.txt` is satisfied literally by the author's answer (main block count across FY2028, workbook with quarterly block counts, active facilities, Q1 campaigns, quarterly direct bench-hours per campaign, Q2 tightened share, Q3 sustainable baseline capacity, and Python script reproducing the FY2028 forecast and Q3 8,600-hour turnaround benchmark). No literal reading of the prompt points away from the golden call.
- **Data anomalies:** `RETIRED_CLOSED` (`232` rows) and `RETIRED_SITE` (`124` streams) are explicitly excluded by `fy2028_staffing_committee_memo.pdf`; `276` PO-box billing shells (zero CoC) are explicitly consolidated by the memo; `198` active rows with null `service_address` retain CoC GPS/name evidence; `293` `CARRYOVER` rows in `bench_queue_events.csv` occur at days 58–63 outside the pinned interior window (days 6–57 inclusive).
- **Gates A–E summary:**
  - Gate A (Correctness): **PASS with `FIX_NOW` rebuildability notes** (Step 3 sub-step 4 missing `lambda_0`/kit-sampling/bootstrap-type prose; Ask #4 upper band `4.87` inconsistent with Ask #3 lower band `8,516`).
  - Gate B (All decisive facts & vocabulary in shipped files): **PASS** (100% of rules, parameters, rosters, outages, mixes, cadences, and `Final Recommendation` terms verified in shipped files/tables/XML).
  - Gate C (Uniquely forced, margin robust): **PASS on main call and Asks 1a, 1b, 2a, 2b, 3; `FIX_NOW` band update on Ask #4** (`3.86–5.15` days admits 3-year `FY25–FY27` arrival wave and 30-rep MC variance while preserving wide separation from all wrong approaches `1.07–1.48d` and `5.56d`).
  - Gate D (Analytical hardness, no semantic lottery): **PASS**.
  - Gate E (Unambiguous prompt on decision, silent on method): **PASS**.

---

## Fix

- **Where:** `solution` (`submission.md` only); `prompt`: **none**; `input_files`: **none**.
- **Exact changes in `submission.md`:**
  1. **Widen Ask #4 band in Supplementary Questions (#4a) and Step-by-Step (Step 3 sub-step 5):** Change `band 3.86 to 4.87 business days` to **`band 3.86 to 5.15 business days`** (resolves the mathematical inconsistency with Ask #3's lower bound `8,516 < 8,600` hours, admits the defensible all-3-years `FY25–FY27` arrival wave `4.95–5.05` days and 30-rep seed variance `SE_30 = 0.25d`, and maintains clean separation from all wrong baselines `1.07–1.48d` and `5.56d`). Optionally note the 3-year `FY25–FY27` arrival-wave variant (`8,608–8,627` Q3 hours, `4.95–5.00` days P90, `3 blocks (1, 1, 1, 0)`) in the Alternatives box.
  2. **Complete Step-by-Step Step 3 sub-step 4 so the block rebuilds on its own (House Rule 6):** Add one sentence explicitly stating (a) the baseline daily Poisson campaign count rate (`lambda_0` prior to wave weighting), (b) that multi-discipline kits draw distinct benches without replacement using quarterly `Discipline Mix` weights (matching historical `bench_queue_events.csv` sub-lot shares and `FY27-Q1/Q2` turnarounds), (c) whether the stationary 5-day circular block bootstrap uses geometric random block lengths or fixed 5-day circular blocks, and (d) day-boundary queue ordering matching `bench_queue_events.csv`.
  3. **Minor polish in Step 1 sub-step 2 & Alternatives Box:** Confirm/reconcile the permit-only split custody conflict rate (`42.6%` when zero-permit nodes attach to the largest permit cluster vs. stated `42.2%`), and state the priority due-date offset used for Valid Route 6 (`EDD`) and node ordering used for Valid Route 2 (`pivot`).
