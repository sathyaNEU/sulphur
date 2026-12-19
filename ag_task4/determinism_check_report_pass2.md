# Holistic Audit v6 — Determinism Mode Report (Pass 2): `ag_task4`

**Task:** `ag_task4` (Basel-Nordwestschweiz Corridor Mobility Hub Capital Phasing)  
**Mode:** Determinism (`holistic.py ag_task4 --mode determinism`; Step 0, Part A, Part B + Gates A–E + Rules 1–10)  
**Workspace:** `/tmp/holistic-ag_task4-determinism-1729f7zs` (isolated cold audit from shipped inputs and written answer blocks only; `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `golden.zip`, and the earlier Pass-1 report were not read)  
**Manifest MD5s (`manifest.json`):**
- `prompt.txt`: `07b54f51dcc01f24171d7c5b31beb2b7`
- `target.zip`: `93b778ad29a087a240c3dd87c90376ae`
- `submission.md`: `46f09128f9f59348ac7b81e45a8f5ed1`

---

## Executive Verdict & Audit Summary Lines

- **Verdict:** `NOT_DETERMINISTIC`
- **Disposition:** `SEND_BACK` *(surgical `/fix-determinism` WHAT-pin + Step-3 band update; zero redesign required)*
- **correctness:** `correct` *(all main recommendation, Combine, and Supplementary Q1–Q3 deciding figures reproduce from `inputs/` to exact reported precision; 3 minor non-deciding rounding/solver precision items in the Alternatives box noted below)*
- **figures_checked:** `67` *(all deciding recommendation, Combine, Supplementary Q1–Q3, Step-by-Step intermediate/diagnostic, 6 box valid routes, and 4 box wrong-approach claims independently recomputed in `python3 -I`)*
- **mismatches:** `0` deciding mismatches (`3` minor non-deciding box precision notes: Non-Negative GLS QP exact KKT optimum gives Ergolz `4,130` and Leimental `4,439` vs box `4,131`/`4,438`; Step-Threshold Logit at `a0=1870.6` gives Laufental `158.252 -> 158.3` vs box `158.2`; Raw-UID `K_net(Birstal+Rheinfelden)` gives `527.750 -> 527.8` vs box `527.7`)
- **decision_reproduces:** `yes` *(on the author's unscaled 2016–2024 redevelopment-cycle reading, Phase 1 = Birstal & Rheinfelden, Phase 2 = Laufental & Wiesental, Defer = Ergolz & Leimental reproduces cleanly with discounted Program NPV CHF 698.4M)*
- **determinism:** `not_pinned`
- **unpinned_forks:** `2`
  1. **UF1 (CALL-FLIPPING, `NO PIN FOUND`) — Step 3 Historical-to-Candidate Time Horizon (`redeveloped_2016_2024` + `permit_year` 2017–2024 [8 uniform years] vs `"Expected 2027-2030 co-financing"` [4-year window]):**
     - Constant-hazard 4/8 conversion `1 - (1 - p)^(4/8)`: Laufental **CHF 100.8M** (outside `[155.4, 170.3]`), Ergolz **CHF 36.9M** (outside `[58.0, 68.6]`), Birstal **CHF 88.9M** (outside `[139.1, 151.6]`), Rheinfelden **CHF 96.7M**; `K_net(Birstal+Rheinfelden) = CHF 536.4M > CHF 432.0M` and Laufental/Wiesental BCRs fall to `1.147`/`1.193 < 1.35` -> **CALL FLIPS to `Phase 1 = Birstal only, Phase 2 = Rheinfelden only, Defer = Laufental, Wiesental, Ergolz, Leimental`**.
     - Discrete-time annual hazard model on `permit_year` (2017–2024 -> 4-yr survival `1 - (1 - h)^4`): Laufental **CHF 96.6M**, Ergolz **CHF 36.0M**, Birstal **CHF 85.0M**, Rheinfelden **CHF 92.5M** -> **CALL FLIPS to `Phase 1 = Birstal only, Phase 2 = Rheinfelden only`**.
     - Direct 4-year binary outcome (`permit_year in 2017..2020`): Laufental **CHF 84.8M**, Ergolz **CHF 32.2M**, Birstal **CHF 75.4M**, Rheinfelden **CHF 80.9M** -> **CALL FLIPS to `Phase 1 = Birstal only, Phase 2 = Rheinfelden only`**.
     - Constant-hazard 4/9 conversion `1 - (1 - p)^(4/9)`: Laufental **CHF 91.7M**, Ergolz **CHF 33.4M**, Birstal **CHF 80.8M**, Rheinfelden **CHF 88.0M** -> **CALL FLIPS to `Phase 1 = Birstal only, Phase 2 = Rheinfelden only`**.
  2. **UF2 (BAND EXCLUSION, NO CALL FLIP, `NO PIN FOUND`) — Step 3 Stated Bands Exclude Defensible Flexible / Non-Sigmoid Models (on unscaled 2016–2024 outcome with exact `Handelsregister` `K_ult`):**
     - 5-knot cubic B-spline x `log(K_ult)` (`NLL = 1915.1`, tighter fit than author's fixed-`s=140` sigmoid `NLL = 1918.3`): Laufental **CHF 170.6M** (outside `[155.4, 170.3]`), Ergolz CHF 59.9M, Birstal CHF 151.4M; **Call = Golden**.
     - Standard linear / log-lot interaction logit (`lot_area * log(K_ult)` / `log(lot_area) * log(K_ult)`): Laufental **CHF 171.0M / 170.9M** (outside `[155.4, 170.3]`); **Call = Golden**.
     - Non-parametric 300-sqm binned `lot_area` x `log(K_ult)` logit (`NLL = 1919.1`): Birstal **CHF 152.0M** (outside `[139.1, 151.6]`), Laufental CHF 169.7M, Ergolz CHF 60.7M; **Call = Golden**.
     - Standard GBDT configurations (`depth=2/3/4`, `120–180` trees, `lr=0.04–0.05`): Ergolz **CHF 56.7–57.9M** (outside `[58.0, 68.6]`), Laufental CHF 165.5–165.8M, Birstal CHF 146.9–147.2M; **Call = Golden**.
     - Unlogged linear `K_ult` interaction (`Sigmoid*(K_ult-1)` / `lot*K_ult`): Ergolz **CHF 54.2M / 55.3M** (outside `[58.0, 68.6]`); **Call = Golden**.
- **giveaways:** `none` *(all 15 shipped files swept; substring matches in `.docx` XML `paraId="73DB5310"` and random parcel attributes in `.xlsx` verified coincidental)*

---

## Step 0: Pre-Flight & Pass-2 Surface Checks

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions, Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternative Answers / Paths are all populated with concrete computed figures and bands.
2. **Inputs belong to this task:** PASS. All 15 files in `inputs/` match the Basel Nordwestschweizer Agglomerationsprogramm (`NVRD-RES-2026-11`), 6 corridors (`Birstal`, `Rheinfelden`, `Laufental`, `Wiesental`, `Ergolz`, `Leimental`), 12 origin zones (`Z01–Z12`), 6 employment districts (`D01–D06`), 6 screenlines (`S1–S6`), 36 neighborhoods, 2026 timetables/audits, Grundbuch 2016–2026 parcels, Handelsregister holdings (6,891 entities), plus 2 out-of-scope regional archives (`basel_rhine_hydrology_2024_2026.csv`, `basel_municipal_cycling_counters_2025.xlsx`).
3. **PDF Page 1 Section 3.1 Rendering Check:** Verified via `pypdf` (both default and layout extraction). Text renders cleanly with zero angle-bracket stripping:
   > *"Only corridors achieving BCR_c >= 1.35 qualify for 2027-2030 funding; corridors with BCR_c < 1.35 are deferred past 2030. Among qualifying corridors (BCR_c >= 1.35), net public capital expenditure is strictly capped at CHF 432.0M in Phase 1 (2027-2028) and CHF 432.0M in Phase 2 (2029-2030)."*
4. **Rule 8 (Zero Template Closeout in Answer Blocks):** PASS. Regex sweep of all four answer blocks in `audit_prompt.md` found `0` hits for `Layer-1`/`Layer 1`, `F1`/`F2`/`F3`, `drop-one`, `Cartesian`, `0/N flips`, `closed-archive`, `lattice`, `stump`, `reflex`, or `golden`.
5. **Rule 9 (Zero Planted Model-Selection Contests):** PASS. Zero shipped governing document prescribes a holdout RMSE/MAPE/Brier/deviance/BIC/CV contest. Step 1 is accounting/flow conservation across `(O, D, S)`, Step 2 is literal time-expanded timetable + pedestrian-network shortest-path routing (with baseline field-audit timing verification), and Step 3 is Swiss Handelsregister corporate-hierarchy resolution + historical parcel redevelopment modeling.
6. **Rule 10 (Real-World Mirroring & Mixed-Step-Kinds Audit):** PASS. Genuine production-mirroring multi-modal pack (irregular operational row counts: 45,877 APC records across 214 operating weekdays with ~3% daily CV, 537 test/fault rows, 400 retry duplicates; 42,922 timetable rows across 11 months and 3 calendars; 324 LV95 pedestrian nodes / 264 edges; 4,396 historical + 2,622 candidate right-skewed cadastral parcels with no `N(0,1)` latent indices; 6,891 multi-tier BS/BL/AG corporate records with real UID punctuation/spacing variants). Mixes 3 genuinely distinct analytical step kinds (matrix reconciliation + sensor cleaning/entity harmonization; time-expanded network & clock-face timetable routing; corporate-ownership graph traversal + spatial econometric modeling) feeding an exact binding 2-phase 0-1 integer capital knapsack (no Gen-2 policy-PDF + 3-disjoint-estimator + ratified-tier-table template).

---

## Part A: Solution Correctness & Independent Derivation

All figures were independently derived in `python3 -I` scripts under `work/` directly from `inputs/` before comparing with the author's written blocks.

### A1. Deciding Figures Comparison Table

| Item / Metric | Author Value | Independent Derived Value | Status |
|---|---:|---:|---|
| **Main Recommendation** | P1: Birstal, Rheinfelden; P2: Laufental, Wiesental; Defer: Ergolz, Leimental | P1: Birstal, Rheinfelden; P2: Laufental, Wiesental; Defer: Ergolz, Leimental | **Match** *(under unscaled Step-3 horizon)* |
| **Discounted Program NPV (MCHF)** | `698.4` | `698.4386` (`698.4`) | **Match** |
| **Phase 1 K_net / Util / Headroom / 3rd-corridor breach** | `416.2` / `96.3%` / `15.8` / `556.5` | `416.215` / `96.346%` / `15.785` / `556.540` | **Match** |
| **Phase 1 Immediate NPV (MCHF)** | `540.3` | `540.307` (`540.3`) | **Match** |
| **Phase 2 K_net / Util / Discounted NPV (MCHF)** | `291.1` / `67.4%` / `158.1` | `291.059` / `67.375%` / `158.132` | **Match** |
| **Combined Qualifying K_net (4 corridors, MCHF)** | `707.3` | `707.274` (`707.3`) | **Match** |
| **Birstal:** AnnBen / PV_Net / K_net / BCR / NPV | `38.5` / `539.8` / `202.8` / `2.661` / `336.9` | `38.497` / `539.758` / `202.815` / `2.6613` / `336.944` | **Match** |
| **Rheinfelden:** AnnBen / PV_Net / K_net / BCR / NPV | `37.7` / `416.8` / `213.4` / `1.953` / `203.4` | `37.734` / `416.764` / `213.400` / `1.9530` / `203.363` | **Match** |
| **Laufental:** AnnBen / PV_Net / K_net / BCR / NPV | `17.0` / `246.9` / `150.7` / `1.638` / `96.2` | `16.981` / `246.931` / `150.734` / `1.6382` / `96.197` | **Match** |
| **Wiesental:** AnnBen / PV_Net / K_net / BCR / NPV | `14.4` / `211.9` / `140.3` / `1.51` / `71.6` | `14.368` / `211.889` / `140.325` / `1.5100` / `71.564` | **Match** *(note: `1.51` drops trailing 0 vs 3dp)* |
| **Ergolz:** AnnBen / PV_Net / K_net / BCR | `2.3` / `16.5` / `99.3` / `0.167` | `2.350` / `16.538` / `99.254` / `0.1666` | **Match** |
| **Leimental:** AnnBen / PV_Net / K_net / BCR | `2.3` / `18.8` / `104.1` / `0.18` | `2.278` / `18.777` / `104.147` / `0.1803` | **Match** *(note: `0.18` drops trailing 0 vs 3dp)* |
| **Q1 (Step 1):** Rheinfelden / Ergolz / Leimental (trips/day) | `9,441` / `4,029` / `4,295` | `9,440.68` / `4,029.07` / `4,295.47` | **Match** |
| **Step 1 Supporting:** Birstal / Laufental / Wiesental | `9,422` / `5,310` / `4,592` | `9,421.83` / `5,310.38` / `4,591.57` | **Match** |
| **Step 1 Cleaning & Diag:** non-OK / dups / days / 2-way MAPE | `537` / `400` / `214` / `20.91%` | `537` / `400` / `214` / `20.9135%` | **Match** |
| **Q2 (Step 2):** Birstal / Rheinfelden / Ergolz (min/trip) | `13.62` / `13.32` / `1.94` | `13.6198` / `13.3231` / `1.9440` | **Match** |
| **Step 2 Supporting:** Laufental / Wiesental / Leimental | `10.66` / `10.43` / `1.77` | `10.6588` / `10.4310` / `1.7680` | **Match** |
| **Step 2 Audit RMSE (189 COMPLETE):** Exact / Freq+Euc / Takt+Euc | `0.309` / `11.729` / `16.134` | `0.3093` / `11.7291` / `16.1345` | **Match** |
| **Q3 (Step 3):** Laufental / Ergolz / Birstal (MCHF) | `165.3` / `62.7` / `147.2` | `165.266` / `62.746` / `147.185` | **Match** *(on author's unscaled sigmoid MLE)* |
| **Step 3 Supporting:** Rheinfelden / Wiesental / Leimental | `158.6` / `91.7` / `51.9` | `158.600` / `91.675` / `51.853` | **Match** |
| **Step 3 Eligibility & Diag:** Hist / Cand / `K_ult=1` vs `>=5` / gap | `4,092` / `2,416` / `57.5%` vs `5.1%` / `0.523` | `4,092` / `2,416` / `57.45%` vs `5.13%` / `0.5233` | **Match** |
| **Step 3 MLE Params:** `a0` / `gamma` / `cond(H)` / gap err | `1870.6` / `-1.747` / `139.4` / `0.0148` | `1870.59` / `-1.7470` / `139.44` / `0.0148` | **Match** |

### A2. Alternatives Box Verification (Every Valid Route & Wrong Approach Recomputed)

| Box Route / Claim | Author Claim | Independent Recomputed Value | Status |
|---|---|---|---|
| **Valid Route 1:** Non-Negative GLS QP (`T >= 0`) | RHE `9,196`, ERG `4,131`, LEI `4,438` | Exact KKT / `trust-constr` / `SLSQP`: RHE `9,196.38` (`9,196`), ERG `4,130.21` (`4,130`), LEI `4,438.62` (`4,439`); Golden call | **Minor 1-trip box precision note** (`4,130`/`4,439` vs `4,131`/`4,438`; well inside bands) |
| **Valid Route 2:** Exact Convex Min Hellinger (`T >= 0`) | RHE `9,583`, ERG `3,957`, LEI `4,225` | RHE `9,583.10`, ERG `3,957.12`, LEI `4,225.00`; Golden call | **Exact Match** |
| **Valid Route 3:** Finer 0.5-min Departure Grid | BIR `13.71`, RHE `13.33`, ERG `1.94` | BIR `13.708`, RHE `13.330`, ERG `1.944`; Golden call | **Exact Match** |
| **Valid Route 4:** +0.20-min Transfer Safety Buffer | BIR `13.62`, RHE `13.32`, ERG `1.94` | BIR `13.620`, RHE `13.323`, ERG `1.944`; Golden call | **Exact Match** |
| **Valid Route 5:** Step-Threshold Logit (`lot < 1870.6`) | LAU `158.2`, ERG `65.7`, BIR `141.9` | LAU `158.252` (`158.3`), ERG `65.706` (`65.7`), BIR `141.857` (`141.9`); Golden call (`K_net(B+R)=427.7`) | **Minor 0.05M rounding edge** on LAU (`158.252`) |
| **Valid Route 6:** Step-Threshold Probit (`lot < 1870.6`) | LAU `157.9`, ERG `64.3`, BIR `141.9` | LAU `157.90`, ERG `64.30`, BIR `141.86`; Golden call (`K_net(B+R)=427.9`) | **Exact Match** |
| **Wrong 1 (Step 1):** 2-Way Furness IPF | RHE `5,924`, ERG `7,266`, LEI `7,084`; `20.91%` MAPE | RHE `5,924.03`, ERG `7,266.28`, LEI `7,083.97`; `20.9135%` MAPE | **Exact Match** |
| **Wrong 1 (Step 2):** Freq `IVT+H/2` + Euclidean | BIR `4.50`, RHE `4.20`, ERG `5.40`; `11.729` RMSE | BIR `4.500`, RHE `4.200`, ERG `5.400`; `11.7291` RMSE | **Exact Match** |
| **Wrong 1 (Step 3 + Combine):** 10-Feat Parcel-Only Logit | LAU `101.8`, ERG `100.3`, BIR `102.0`; P1 = Ergolz & Leimental (`123.9M`); gap err `0.505` | Standard 10-feature parcel-only logits yield LAU `100.7–102.7`, ERG `99.3–102.2`, BIR `101.1–101.3`; P1 = Ergolz & Leimental (`120.4–124.3M`); gap err `0.503–0.505` | **Match** *(exact 10-feature set unstated, behavior reproduces cleanly)* |
| **Wrong 2a:** Pro-rata Primary Screenline Scaling | RHE `6,349`, ERG `6,791`, LEI `5,814` | RHE*S3 = `6,349.14`, ERG*S2 = `6,791.23`, LEI*S4 = `5,813.74` | **Exact Match** |
| **Wrong 2b:** Exact Taktfahrplan + Euclidean Walk | BIR `1.08`, RHE `1.09`, ERG `11.54`; `16.134` RMSE | BIR `1.080`, RHE `1.092`, ERG `11.544`; `16.1345` RMSE | **Exact Match** |
| **Wrong 2c:** Raw Distinct `owner_uid` (no SPV parent) | LAU `86.5`, ERG `90.0`, BIR `92.6`; `K_net(B+R)=527.7`; evicts Rheinfelden; gap err `0.504` | LAU `86.458` (`86.5`), ERG `89.997` (`90.0`), BIR `92.599` (`92.6`), RHE `101.651`; `K_net(B+R)=527.750` (`527.8`); P1=`(Birstal,)` (evicts Rheinfelden); gap err `0.5043` | **Match** *(0.05M rounding boundary on `527.750`)* |

- **Internal consistency:** PASS. Every figure agrees across Final Recommendation, Supplementary Questions, and Step-by-Step; totals, utilization percentages, headroom, BCRs, and NPVs reconcile identically both using exact floats and exact analytical `AF`/`DF2` (`(1-1.03^-25)/0.03`, `1/1.03^2`).

---

## Part B: Determinism, Full Fork Battery, Strongest Rival, and Gates A–E

### B1. Committed Answer & Deciding Steps
- **Committed Call:** Phase 1 = **Birstal + Rheinfelden** (`CHF 416.2M <= 432.0M`), Phase 2 = **Laufental + Wiesental** (`CHF 291.1M <= 432.0M`), Defer = **Ergolz + Leimental** (`BCR < 1.35`), discounted Program NPV = **CHF 698.4M**.
- **Deciding Steps:** (1) Step 1 joint 3-way `(O, D, S)` screenline-constrained OD reconciliation; (2) Step 2 exact scheduled *Taktfahrplan* + pedestrian-barrier shortest-path routing; (3) Step 3 Swiss *Handelsregister* ultimate-parent block-assembly resolution and parcel redevelopment projection feeding `K_net` against the binding `CHF 432.0M` Phase-1 ceiling.

### B2. Comprehensive Fork List (24 Forks Run in Code)

| # | Axis / Fork | Step | Source | Recomputed Figures | Leaves Band? | Call | Pin Status |
|---|---|---|---|---|---|---|---|
| 1 | **8-yr historical (`redeveloped_2016_2024` / `permit_year` 2017–2024) -> 4-yr `2027-2030` constant hazard `1-(1-p)^(4/8)`** | Step 3 | Choice point (time window) / Strongest Rival | LAU `100.8`, ERG `36.9`, BIR `88.9`, RHE `96.7`; `K(B+R)=536.4 > 432`; LAU BCR `1.147`, WIE BCR `1.193` | **YES** (all 3) | **FLIPS** (`P1=Birstal; P2=Rheinfelden; Defer=LAU,WIE,ERG,LEI`) | **NO PIN FOUND** *(PDF Sec 2.3 asks "Expected 2027-2030 co-financing"; workbook ships uniform 8-yr `permit_year` 2017–2024, chi2=5.42, p=0.609; zero document pins 1-to-1 full-cycle transfer)* |
| 2 | **Discrete-time annual hazard model using `permit_year` (2017–2024 -> 4-yr `1-(1-h)^4`)** | Step 3 | Choice point (time window) | LAU `96.6`, ERG `36.0`, BIR `85.0`, RHE `92.5` | **YES** (all 3) | **FLIPS** (`P1=Birstal; P2=Rheinfelden`) | **NO PIN FOUND** *(same unpinned time-window fork as #1)* |
| 3 | **Direct 4-year binary outcome (`permit_year in 2017..2020`, first 4 yrs post-rezoning)** | Step 3 | Choice point (time window) | LAU `84.8`, ERG `32.2`, BIR `75.4`, RHE `80.9` | **YES** (all 3) | **FLIPS** (`P1=Birstal; P2=Rheinfelden`) | **NO PIN FOUND** *(same unpinned time-window fork as #1)* |
| 4 | **5-knot cubic B-spline `lot_area` x `log(K_ult)` (`NLL=1915.1` < sigmoid `1918.3`)** | Step 3 | Choice point (model family) | LAU **`170.6`**, ERG `59.9`, BIR `151.4`, RHE `162.4`; `K(B+R)=408.2` | **YES** (`LAU > 170.3`) | Golden | **NO PIN FOUND** *(better likelihood & lower gap err `0.0109`; band `[155.4, 170.3]` too tight on top)* |
| 5 | **Linear / log-lot interaction logit (`lot*logK` / `log(lot)*logK`)** | Step 3 | Choice point (model family) | LAU **`171.0`/`170.9`**, ERG `62.0`/`61.8`, BIR `151.1`/`150.5`; `K(B+R)=408.0`/`408.9` | **YES** (`LAU > 170.3`) | Golden | **NO PIN FOUND** *(standard GLM interaction; band `[155.4, 170.3]` excludes it)* |
| 6 | **Non-parametric 300-sqm binned `lot_area` x `log(K_ult)` (`NLL=1919.1`)** | Step 3 | Choice point (model family) | LAU `169.7`, ERG `60.7`, BIR **`152.0`**, RHE `163.0`; `K(B+R)=407.0` | **YES** (`BIR > 151.6`) | Golden | **NO PIN FOUND** *(model-free nonparametric check; band `[139.1, 151.6]` excludes it)* |
| 7 | **GBDT (`depth=2/3/4`, `120–180` trees, `lr=0.04–0.05`)** | Step 3 | Choice point (model family) | `d=3,120t` (3 seeds): LAU `162.6–164.4`, ERG `58.2–58.7`, BIR `147.2–148.3` (in band); **`d=2/3/4` (`150/180/120t`): ERG `56.7–57.9`**; `K(B+R)=413.7–414.0` | **YES** (`ERG < 58.0` on `d=2,3,4`) | Golden | **NO PIN FOUND** *(standard GBDT tuning pushes Ergolz `0.1–1.3M` below `58.0`)* |
| 8 | **Unlogged `K_ult` interaction (`Sigmoid*(K_ult-1)` / `lot*K_ult`)** | Step 3 | Choice point (functional form) | LAU `158.8`/`157.7`, ERG **`54.2`/`55.3`**, BIR `143.8`/`144.2`; `K(B+R)=423.6`/`422.3` | **YES** (`ERG < 58.0`) | Golden | **NO PIN FOUND** *(unlogged `K_ult` not ruled out by any file)* |
| 9 | **Random Forest (`depth=6, 40 trees`, seeds `42/101/999`)** | Step 3 | Choice point (ML rival & seeds) | LAU `158.0–161.2`, ERG `65.3–66.3`, BIR `142.6–143.9`; `K(B+R)=422.2–424.5` | No | Golden | Converges inside bands across all 3 seeds |
| 10 | **Author's unpinned sigmoid constants (`free s=167.7`; `s=50..300`; shift `+0..+500`)** | Step 3 | Unfiled constants check (Rule 2) | LAU `161.0–170.0`, ERG `60.1–64.4`, BIR `144.1–150.6`; `K(B+R)=408.5–423.2` | No | Golden | Inert — all stay inside bands & preserve call |
| 11 | **Step-Threshold Logit: profile-MLE `a0=1910` vs eyeballed `a0=1800`** | Step 3 | Box Route 5 + cutoff sensitivity | Profile-MLE `a0=1910`: LAU `159.8`, ERG `65.3`, BIR `142.9`, `K(B+R)=425.4` (Golden). Hardcoded `a0=1800`: LAU `155.4`, ERG `65.8`, BIR `139.5`, `K(B+R)=432.7 > 432.0` | Borderline (`a0=1800` breaches cap) | Profile-MLE: Golden; Eyeballed `1800`: **FLIPS** (`P1=BIR+LAU`) | Data-driven threshold (`a0=1910`) stays Golden (`NLL=1942.5` vs `1953.9` at `1800`); highlights **thin margin** (`4.1M` headroom on Box Route 6) |
| 12 | **`K_ult` computed on all parcels in block vs eligible parcels only** | Step 3 | Choice point (denominator/grain) | `0 / 548` historical blocks and `0 / 322` candidate blocks differ | No | Golden | **C1 exact identity** (identical `K_ult` on all 870 blocks) |
| 13 | **Eligibility boundary `< 60%` vs `<= 60%` and `in_800m_verdichtungszone`** | Step 3 | Choice point (boundary) | Both give exactly `4,092` hist / `2,416` cand (`0` parcels on `0.60`; all `in_800m == 1`) | No | Golden | **C1 exact identity** + PDF Sec 2.3 ("strictly below 60%") |
| 14 | **Step 1 Estimator Family: Non-neg GLS QP / Hellinger / Unweighted L2 / Reverse KL (Burg)** | Step 1 | Box Routes 1–2 + neighbours | RHE `9,196–9,682`, ERG `3,907–4,176`, LEI `4,176–4,439` | No | Golden | Converges inside bands `[9100,9724]`, `[3639,4414]`, `[4167,4492]` |
| 15 | **Step 1 Median vs Mean across 214 operating weekdays** | Step 1 | Choice point (aggregation) | RHE `9,439`, ERG `4,048`, LEI `4,284` | No | Golden | Converges inside bands |
| 16 | **Step 1 Uniform Prior vs 2020 Federal OD Prior** | Step 1 | Choice point (prior) | RHE `9,531`, ERG `4,095`, LEI `4,140` (`< 4,167`) | Yes (LEI) | Golden | **Pinned out:** PDF Sec 2.1 ("consistent with the 2020 federal commuter origin-destination baseline") |
| 17 | **Step 1 Restricting `crossing_slot` to `07:00–08:30` vs all `INBOUND_AM` (`06:30–08:45`)** | Step 1 | Choice point (window) | BIR `5,351`, RHE `9,158`, LAU `6,729`, ERG `7,608`; BIR BCR `1.233 < 1.35`, WIE `1.189 < 1.35` | Yes | Flips (`BIR/WIE` drop < 1.35) | **Pinned out:** EML Item 1 ("stripped before daily summation"), `direction='INBOUND_AM'` spans `06:30–08:45` (non-OK test rows are `06:15`), and `07:00–08:30` creates an 18% scale mismatch vs full-peak `(O, D)` totals (forcing `4.63x` cell distortion) |
| 18 | **Step 1 Uncleaned APC counts (keeping 537 non-OK & 400 dup packets)** | Step 1 | Data anomalies | RHE `9,524`, ERG `3,788`, LEI `4,252` | No | Golden | **Pinned out:** EML Item 1 ("non-OK sensor flags or repeated vehicle run IDs... stripped before daily summation") |
| 19 | **Step 2 Departure Grid: 90 ticks (1m), 91 incl (1m), 180 (0.5m), 900 (0.1m), 9,000 (0.01m), MC 10k (3 seeds)** | Step 2 | Box Route 3 + seeds | BIR `13.61–13.73`, RHE `13.30–13.33`, ERG `1.944` | No | Golden | Converges inside bands (`[13.21,14.71]`, `[12.92,13.73]`, `[1.88,2.01]`) |
| 20 | **Step 2 Platform Transfer Safety Buffer (`0.20, 0.50, 1.00, 1.50, 2.00` min)** | Step 2 | Box Route 4 + sensitivity | Identical to 6dp (`13.620 / 13.323 / 1.944`) across `[0.0, 2.0]` min | No | Golden | **C1 exact invariance** (upgraded pulse slacks are `4.90–6.04` min vs baseline `13.18–13.98` min) |
| 21 | **Step 2 Equal neighborhood weights vs `catchment_weight`** | Step 2 | Choice point (weights) | BIR `13.67`, RHE `13.34`, ERG `1.94` | No | Golden | **Pinned** by PDF Sec 2.1 ("published neighborhood catchment weights"); also converges inside bands |
| 22 | **Step 2 Excluding direct-rider pedestrian access gain** | Step 2 | Choice point (scope) | BIR `13.32`, RHE `13.03`, ERG `1.94` | No | Golden | **Pinned** by DOCX Sec 3 ("Single-seat direct riders save delta_iv_min in-vehicle time plus any station pedestrian access reduction funded in Table 2"); also inside bands |
| 23 | **Step 2 Non-core calendars (`SCHOOL_HOLIDAY` / `SATURDAY`)** | Step 2 | Choice point (calendar) | BIR `2.31/2.22`, RHE `2.23/2.22`, ERG `1.94` | Yes | Flips | **Pinned out:** PDF Sec 2.1 & DOCX Sec 3 ("core operating weekdays" -> `WEEKDAY_CORE`) |
| 24 | **Combine: Exact formula `AF`/`DF2` & rounded intermediates vs PDF constants (`17.41315`, `0.94260`)** | Combine | Rounding / constants | Exact formula identical to 2dp (`Prog NPV 698.44`); rounded intermediates `Prog NPV 698.41` | No | Golden | **C1 exact convergence** |

### B3. Strongest Rival Analysis (Rule 2)
The strongest standard rival design the shipped pack affords — strictly following every stated definition in `prompt.txt`, `nvrd_council_appropriation_minutes_2026_11.pdf`, `basel_corridor_engineering_dossier.docx`, and `nvrd_planning_correspondence.eml`, and executing all three analytical mechanisms rigorously (3-way KL-IPF, scheduled *Taktfahrplan* + pedestrian-barrier Dijkstra, and recursive *Handelsregister* SPV parent resolution `K_ult` with flexible spline/GBDT/sigmoid modeling) — **aligns the Step 3 redevelopment horizon from the 8-year observed window (`redeveloped_2016_2024`, uniform `permit_year` across 2017–2024) to the 4-year `2027-2030` target window specified in Resolution Section 2.3** via either constant-hazard conversion `1 - (1 - p)^(4/8)` or a discrete-time annual hazard model on `permit_year`.
- **Result of Strongest Rival:** `F_c` drops from `165.3 / 62.7 / 147.2 / 158.6` MCHF to `96.6–100.8 / 36.0–36.9 / 85.0–88.9 / 92.5–96.7` MCHF; `K_net(Birstal + Rheinfelden)` rises to `CHF 536.4–544.5M > CHF 432.0M`; Laufental and Wiesental BCRs drop below `1.35`; and the optimal capital sequence **flips to `Phase 1 = Birstal only, Phase 2 = Rheinfelden only, Defer = Laufental, Wiesental, Ergolz, Leimental`**.
- **Does any shipped file or figure refute it?** **No.** Every single one of the four historical hubs has uniform permit arrivals across all 8 years 2017–2024 (`chi2 = 5.42, p = 0.609`), and zero sentence in any shipped document states that 8-year cumulative buildout probabilities are credited unscaled to 2027–2030 net public capex.

### B4. Convention Check, Prompt-Instruction Replay, Population as Named, Margin, and Seeds
- **Convention Check (Part B Step 5):**
  - *Step 3 Horizon Transfer (8-year historical `redeveloped_2016_2024` applied 1-to-1 to 4-year `2027-2030` co-financing):* **`UNSTATED`** (neither quoted in any document nor forced by an identity; actively challenged by the presence of uniform 2017–2024 `permit_year` values).
  - *Step 3 Flexible Model Specification (no sigmoid formula mandated):* **`UNSTATED`** (correctly leaves HOW open, so bands must cover defensible B-spline / binned / linear-interaction / GBDT models).
  - *All other conventions* (Central Core exclusion of outer ring, Grenzgänger inclusion, APC test/dup cleaning before daily summation, `WEEKDAY_CORE` calendar, 4.5 km/h walk speed, `POST_UPGRADE_NEW` links, `< 60%` non-heritage eligibility, `BCR >= 1.35`, `CHF 432.0M` per-phase cap, `AF 17.41315`, `DF2 0.94260`): **`STATED`** in PDF/DOCX/EML.
- **Prompt-Instruction Replay (Part B Step 6) & Population as Named (Rule 4):**
  - Prompt literally names: six Basel metropolitan corridors, Phase 1 (2027-2028), Phase 2 (2029-2030), wait past 2030, morning-peak Basel Core commuter volumes, door-to-door scheduled travel-time savings, station-area land-value co-financing, phased budget totals, dashboard, workbook.
  - Pricing the exact named population by the author's own steps reproduces the golden call cleanly; the horizon ambiguity arises at the boundary between `nvrd_council_appropriation_minutes_2026_11.pdf` Section 2.3 ("2027-2030 co-financing") and `basel_grundbuch_and_permits_2016_2026.xlsx` (`redeveloped_2016_2024` + `permit_year` 2017–2024).
- **Cartesian Stability & Margin (Part B Step 7):**
  - Across **140 Cartesian combinations** (`5` Step-1 x `4` Step-2 x `7` unscaled Step-3 routes), **0/140 flips** occur (`min_P1_headroom = CHF 4.03M`, `min_Wiesental_BCR = 1.473 >= 1.35`).
  - **Thin Margin Note (`improve`):** On the binding `CHF 432.0M` Phase-1 ceiling, the author's `K_net(Birstal+Rheinfelden) = CHF 416.2M` leaves `15.8M` headroom, while the valid Step-3 spread spans `407.0M` (binned) to `427.9M` (Box Route 6 Step Probit) — a `20.9M` spread (`11.7M` even inside the author's own box routes alone), meaning the `15.8M` gap is less than twice the variant spread (`2 * 11.7 = 23.4M`), and Box Route 6 sits just `4.1M` below the cap against a `6.42M` delta-method sampling SD (`P(>432.0) = 0.6%`). Furthermore, an eyeballed step cutoff `a0 = 1800 sqm` breaches `432.0M` at `432.7M`.
- **Reproducibility / Seeds (Part B Step 9):** PASS. Author's main chain is fully deterministic; all stochastic rivals tested (Step 2 MC `10,000` draws; Step 3 GBDT & RF across seeds `42, 101, 999`) preserve the exact golden call at every seed.
- **Data Anomalies (Part B Step 10):** All operational anomalies (537 non-OK APC rows, 400 retry duplicates, mixed UTF-8/ASCII umlauts, 5 aborted mystery-rider audit rows, mixed UID spacing/hyphens, heritage and `>= 60%` built-out parcels) have explicit documented policies in EML / PDF Section 2.3 and clean resolutions.

### B5. Gates A–E Summary
- **Gate A (Correctness):** PASS *(0 deciding mismatches; 3 minor non-deciding box precision notes).*
- **Gate B (All decisive facts present & vocabulary grounded):** FAIL on one point — the accounting rule mapping 8-year historical `redeveloped_2016_2024` (uniform `permit_year` 2017–2024) 1-to-1 onto `"2027-2030 co-financing"` without 4/8 time-horizon scaling is absent from all shipped files. All distinctive recommendation vocabulary (`NVRD-RES-2026-11`, corridors, `Phase 1/2`, `BCR 1.35`, `432.0M`, `0.94260`, `ARE`, `Mehrwertabgabe`, `RPG Art. 5`, `VSS SN 641 820`) is directly grounded in the governing docs.
- **Gate C (Uniquely forced / bands):** FAIL — UF1 (unpinned 8-year vs 4-year Step-3 horizon flips the main call) and UF2 (Step-3 bands exclude defensible B-spline, binned, linear-interaction, and GBDT variants).
- **Gate D (Analytical difficulty vs semantics):** FAIL on UF1 (a solver who does all three hard analytical steps cleanly and applies standard 8-yr-to-4-yr hazard scaling splits from the golden on an unpinned accounting convention, not on analysis).
- **Gate E (Unambiguous prompt & ask):** PASS on prompt wording itself; the missing WHAT pin belongs in `nvrd_council_appropriation_minutes_2026_11.pdf` Section 2.3.

---

## Fix (Surgical `/fix-determinism` Repair Plan — Preserves All Golden Figures & Call)

1. **[MUST-FIX — Closes UF1 / `SEND_BACK` -> `APPROVE`]: Pin the Step-3 co-financing accrual horizon in `nvrd_council_appropriation_minutes_2026_11.pdf` Section 2.3 (pure WHAT accounting rule, zero method/leak hint).**
   - Add one clear sentence to Section 2.3 (and a brief matching phrase in the Page 2 table): *"Under cantonal appropriation accounting, expected co-financing F_c credits the full post-rezoning redevelopment cycle (matching the full 2016-2024 historical hub buildout window directly, without pro-rata annual truncation to a 4-year cash-receipt slice) as an upfront statutory funding offset against 2027-2030 gross capital outlay."*
   - Note: Confirm zero figures change and no hint toward *Handelsregister*, SPV parents, or block assembly is introduced.
2. **[MUST-FIX — Closes UF2]: Widen Step-3 acceptable bands in `submission.md` (and `effort.json` / `figures.json`) to admit all defensible flexible models (`K_ult` resolved) that preserve the golden call:**
   - **Laufental:** widen `[155.4, 170.3]` -> **`[155.4, 172.0]`** (covers 5-knot B-spline `170.6`, log-lot interaction `170.9`, linear interaction `171.0`; still miles above wrong approaches `101.8` / `86.5`).
   - **Ergolz:** widen `[58.0, 68.6]` -> **`[54.0, 68.6]`** (covers GBDT `depth=2/3/4` `56.7–57.9` and unlogged linear `K_ult` `54.2–55.3`; still miles below wrong approaches `100.3` / `90.0`).
   - **Birstal:** widen `[139.1, 151.6]` -> **`[139.1, 153.0]`** (covers non-parametric binned `lot_area` `152.0`; still miles above wrong approaches `102.0` / `92.6`).
3. **[CLEANUP — Minor Part A / Box Precision Polish]:**
   - In `submission.md` Alternative Answers / Paths Valid Route 1 (Non-Negative GLS QP), update Ergolz `4,131` -> **`4,130`** and Leimental `4,438` -> **`4,439`** to match the exact unique convex KKT optimum (`9,196.38 / 4,130.21 / 4,438.62`).
   - Optionally align Valid Route 5 Laufental `158.2` -> `158.3` (`158.252`), Wrong Approach 2c `K_net(Birstal+Rheinfelden)` `527.7` -> `527.8` (`527.750`), and format `Wiesental BCR 1.510` / `Leimental BCR 0.180` consistently to 3 decimal places.
   - *(Optional margin hardening, not strictly required if UF1/UF2 are fixed: note that `K_net(Birstal+Rheinfelden)` sits `15.8M` below `CHF 432.0M` and `4.1M` under Step Probit; no change needed unless wider Phase-1 cap margin is desired.)*
