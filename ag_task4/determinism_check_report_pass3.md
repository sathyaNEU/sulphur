# Determinism Audit Report — `ag_task4` (Stage-4 Pass-3, Holistic Audit v6 `--mode determinism`)

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **correctness:** `correct`
- **figures_checked:** `115` exact deterministic figures (+ `5` parcel-only Wrong Approach 1 descriptive figures confirmed; `120` total)
- **mismatches:** `0`
- **decision_reproduces:** `yes`
- **determinism:** `pinned`
- **unpinned_forks:** `0`
- **giveaways:** `none`

### Isolated Workspace Manifest (`manifest.json`)
- **Workspace:** `/tmp/holistic-ag_task4-determinism-90ccdtfs` (created `2026-12-19T02:16:28`, 15 input files, 4 answer fields, `left_out_of_the_audit: []`)
- **MD5 `prompt.txt`:** `07b54f51dcc01f24171d7c5b31beb2b7`
- **MD5 `target.zip`:** `77916a01a68bb3d57a5b45389021fe79`
- **MD5 `submission.md`:** `afbc89d56fef23e6218747468c1025e3`

---

## Step 0: Pre-Flight (PASS)
1. **Answer present:** Final Recommendation, Supplementary Questions, Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternative Answers / Paths are all populated with concrete computed figures.
2. **Inputs belong to task:** All 15 files under `inputs/` match the Basel Nordwestschweizer Agglomerationsprogramm 2027-2030 setting (six corridors `Birstal`, `Rheinfelden`, `Laufental`, `Wiesental`, `Ergolz`, `Leimental`; Resolution `NVRD-RES-2026-11`; Engineering Dossier `NVRD-ENG-2026-041`; 2026 data-close correspondence; APC screenlines; timetables; SQLite pedestrian network; Grundbuch workbook; Swiss Handelsregister JSON; two out-of-scope regional archives).

---

## Part A: Solution Correctness & Gates A–B (PASS)

Every figure in the four answer blocks was derived independently from the isolated `inputs/` via `python3 -I` scripts in `work/` before comparison. All 115 deterministic figures reproduce with **0 mismatches** at reported precision, and all internal cross-block checks (corridor sums, Phase-1/Phase-2 capital utilization, headroom, discounted Program NPV, and valid/wrong-route claims) reconcile identically.

### Headline & Deciding Figures Verification

| Item / Step | Metric | Independently Derived | Author Value | Status |
|---|---|---:|---:|---|
| **Final Call** | Phase 1 (2027-2028) | Birstal & Rheinfelden | Birstal & Rheinfelden | Exact match |
| **Final Call** | Phase 2 (2029-2030) | Laufental & Wiesental | Laufental & Wiesental | Exact match |
| **Final Call** | Defer (Post-2030) | Ergolz & Leimental | Ergolz & Leimental | Exact match |
| **Portfolio** | Discounted Program NPV | CHF 698.432M (`698.4`) | CHF 698.4M | Exact match |
| **Portfolio** | Phase-1 Net Capex / Util / Headroom | CHF 416.215M / 96.35% / 15.785M | CHF 416.2M / 96.3% / 15.8M | Exact match |
| **Portfolio** | Phase-2 Net Capex / Util / Disc NPV | CHF 291.059M / 67.37% / 158.132M | CHF 291.1M / 67.4% / 158.1M | Exact match |
| **Portfolio** | 4-Corridor Viable Capex / Min 3rd-in-P1 | CHF 707.274M / CHF 556.540M | CHF 707.3M / CHF 556.5M | Exact match |
| **Step 1** | Rheinfelden / Ergolz / Leimental (Core trips/d) | 9,440.7 / 4,029.1 / 4,295.5 | 9,441 / 4,029 / 4,295 | Exact match |
| **Step 1** | Supporting: Birstal / Laufental / Wiesental | 9,421.8 / 5,310.4 / 4,591.6 | 9,422 / 5,310 / 4,592 | Exact match |
| **Step 1** | Cleaning: raw / non-OK / dup retries / days | 45,877 / 537 / 400 / 214 | 45,877 / 537 / 400 / 214 | Exact match |
| **Step 1** | 2-way IPF SL MAPE vs 3-way KL-IPF SL MAPE | 20.9135% vs 0.0000% | 20.91% vs 0.0% | Exact match |
| **Step 2** | Birstal / Rheinfelden / Ergolz (min/trip) | 13.6198 / 13.3231 / 1.9440 | 13.62 / 13.32 / 1.94 | Exact match |
| **Step 2** | Supporting: Laufental / Wiesental / Leimental | 10.6588 / 10.4310 / 1.7680 | 10.66 / 10.43 / 1.77 | Exact match |
| **Step 2** | Baseline Audit RMSE: Exact / Freq+Euc / Sched+Euc | 0.3093 / 11.7291 / 16.1345 | 0.309 / 11.729 / 16.134 | Exact match |
| **Step 3** | Eligible parcels: Hist / Cand (HR entities) | 4,092 / 2,416 (6,902) | 4,092 / 2,416 (6,902) | Exact match |
| **Step 3** | Small-lot `>=3` SPV gap: `K_ult=1` vs `>=5` | 57.45% vs 5.13% (gap `0.5233`) | 57.5% vs 5.1% (gap `0.523`) | Exact match |
| **Step 3** | Sigmoid MLE `a0` / `gamma` / `cond(H)` / gap err | 1870.60 / -1.7470 / 139.43 / 0.01479 | 1870.6 / -1.747 / 139.4 / 0.0148 | Exact match |
| **Step 3** | Laufental / Ergolz / Birstal (MCHF) | 165.266 / 62.746 / 147.185 | 165.3 / 62.7 / 147.2 | Exact match |
| **Step 3** | Supporting: Rheinfelden / Wiesental / Leimental | 158.600 / 91.675 / 51.853 | 158.6 / 91.7 / 51.9 | Exact match |
| **Combine** | BCR: Bir / Rhe / Lau / Wie / Erg / Lei | 2.6613 / 1.9530 / 1.6382 / 1.5100 / 0.1666 / 0.1803 | 2.661 / 1.953 / 1.638 / 1.510 / 0.167 / 0.180 | Exact match |
| **Combine** | `K_net` (MCHF): Bir / Rhe / Lau / Wie / Erg / Lei | 202.8 / 213.4 / 150.7 / 140.3 / 99.3 / 104.1 | 202.8 / 213.4 / 150.7 / 140.3 / 99.3 / 104.1 | Exact match |
| **Combine** | `PV_Net` (MCHF): Bir / Rhe / Lau / Wie / Erg / Lei | 539.8 / 416.8 / 246.9 / 211.9 / 16.5 / 18.8 | 539.8 / 416.8 / 246.9 / 211.9 / 16.5 / 18.8 | Exact match |

### Alternatives Box Verification (Valid Routes & Wrong Approaches)
- **Valid Route 1 (Active-Set KKT GLS QP, `T_ij >= 0`):** Rheinfelden `9,196` (`9196.38`), Ergolz `4,130` (`4130.21`), Leimental `4,439` (`4438.62`) — exact match, all in band, same call.
- **Valid Route 2 (Exact Convex Minimum Hellinger, `T_ij >= 0`):** Rheinfelden `9,583` (`9583.10`), Ergolz `3,957` (`3957.12`), Leimental `4,225` (`4225.00`) — exact match, all in band, same call.
- **Valid Route 3 (0.5-min Departure Grid):** Birstal `13.71` (`13.708`), Rheinfelden `13.33` (`13.330`), Ergolz `1.94` (`1.944`) — exact match, all in band, same call.
- **Valid Route 4 (+0.20-min Platform Transfer Safety Buffer):** Birstal `13.62` (`13.620`), Rheinfelden `13.32` (`13.323`), Ergolz `1.94` (`1.944`) — exact match, all in band, same call.
- **Valid Route 5 (Sharp Step-Threshold Logit, `lot_area < 1870.6`):** Laufental `158.3` (`158.25`), Ergolz `65.7` (`65.71`), Birstal `141.9` (`141.86`) — exact match, all in band, same call.
- **Valid Route 6 (Sharp Step-Threshold Probit, `lot_area < 1870.6`):** Laufental `157.9` (`157.86`), Ergolz `64.3` (`64.26`), Birstal `141.9` (`141.86`) — exact match, all in band, same call.
- **Wrong Approach 1 (2-Way IPF + Freq/Euclid + 10-Feature Parcel-Only Logit):** Step 1 (`5,924 / 7,266 / 7,084`, `20.91%` MAPE) and Step 2 (`4.50 / 4.20 / 5.40`, `11.729 min` RMSE) reproduce exactly. Across standard 10-feature parcel-only logistic specifications, Step 3 lands at `Laufental 101.3–102.0M`, `Ergolz 99.7–100.5M`, `Birstal 100.7–102.0M` (e.g., cubic-area regularized 10-feature parcel logit: `101.6 / 100.5 / 102.0M`, gap error `0.505`), reversing the Phase-1 knapsack identically to **Ergolz & Leimental** (`CHF 122.2–123.8M`, BCRs `2.935 / 2.828`) while deferring all four genuinely viable corridors (BCRs `-0.422` to `0.576`).
- **Wrong Approach 2a (Pro-Rata 2-Way IPF Primary Screenline Scaling):** Rheinfelden `6,349` (`S3` ratio `1.07176`), Ergolz `6,791` (`S2` ratio `0.93462`), Leimental `5,814` (`S4` ratio `0.82069`) — exact match; ruled out by breaking `(O, D)` conservation and shared screenline constraints.
- **Wrong Approach 2b (Scheduled *Taktfahrplan* + Euclidean Walks):** Birstal `1.08`, Rheinfelden `1.09`, Ergolz `11.54`, baseline audit RMSE `16.134 min` — exact match.
- **Wrong Approach 2c (Raw Distinct `owner_uid` per Block):** Laufental `86.5`, Ergolz `90.0`, Birstal `92.6`, Birstal+Rheinfelden `K_net = CHF 527.8M > 432.0M` (evicting Rheinfelden from Phase 1), historical gap error `0.504` — exact match.

### Gate B Grounding & Vocabulary Verification (PASS)
Full-text and raw-XML grep across all 15 input files (including DOCX `word/document.xml`, PDF pages 1–2, XLSX XML sheets, SQLite tables, JSON, EML, CSV/TSV) confirms every decisive constant (`500`, `CHF 36.00/hr`, `3.0%`, `25 yr`, `AF 17.41315`, `DF2 0.94260`, `CHF 320/m^2`, `60%` max BGF screen, `BCR >= 1.35`, `<= CHF 432.0M` caps, `4.5 km/h = 75.0 m/min`, gross capex, O&M, `delta_iv`, direct shares, underpass scope) and every distinctive recommendation term (`Nordwestschweizer Agglomerationsprogramm`, `NVRD-RES-2026-11`, `Phase 1`, `Phase 2`, `2027-2028`, `2029-2030`, all six corridor names, `Mehrwertabgabe`, `RPG Art. 5`, `WEEKDAY_CORE`, `POST_UPGRADE_NEW`) is grounded in the shipped files.

---

## Part B: Determinism, Fork Battery & Gates C–E (PASS — `unpinned_forks = 0`)

### Pass-3 Critical Pins Verified Verbatim
1. **Full Buildout Cycle Appropriation Pin (`nvrd_council_appropriation_minutes_2026_11.pdf`, Section 2.3 & Page 2 Summary Table):** Explicitly pins that `F_c` *"credits the full post-rezoning buildout redevelopment cycle (matching the full eight-year 2016-2024 historical Agglomerationsprogramm hub buildout window directly, without pro-rata annual truncation to a four-year cash-receipt slice) as an upfront statutory funding credit against gross capital outlay."* This cleanly closes the 4-year cash-truncation fork (`F35`, which otherwise flips the call).
2. **Federal Viability Floor & Two-Phase Capex Ceilings (`nvrd_council_appropriation_minutes_2026_11.pdf`, Section 3.1):** Explicitly pins `BCR_c >= 1.35` eligibility (`BCR_c < 1.35` deferred post-2030), Phase 1 `<= CHF 432.0M`, Phase 2 `<= CHF 432.0M`, and objective `Program_NPV = sum_{P1} NPV_c + 0.94260 * sum_{P2} NPV_c`.

### Comprehensive Code-Run Fork List (28 Key Rows from 42-Fork Battery + ML Rivals)

*Stated graded bands: Step 1 `N_Rhe [9100, 9724]`, `N_Erg [3639, 4414]`, `N_Lei [4167, 4492]`; Step 2 `dT_Bir [13.21, 14.71]`, `dT_Rhe [12.92, 13.73]`, `dT_Erg [1.88, 2.01]`; Step 3 `F_Lau [155.4, 172.0]`, `F_Erg [54.0, 68.6]`, `F_Bir [139.1, 153.0]`.*

| # | Axis / Alternative Tested | Source | Computed Figures (Headline Trio) | Band Status | Call Flip? | Pin / Disposition |
|---|---|---|---|---|---|---|
| 1 | S1: Exact Active-Set KKT GLS QP (`T>=0`, `T0` prior) | Box Valid 1 | Rhe `9,196` / Erg `4,130` / Lei `4,439` | All IN | No (NPV `683.3M`) | Valid route (converges) |
| 2 | S1: Exact Convex Minimum Hellinger (`T>=0`) | Box Valid 2 | Rhe `9,583` / Erg `3,957` / Lei `4,225` | All IN | No (NPV `707.0M`) | Valid route (converges) |
| 3 | S1: Exact Reverse KL / I-Divergence (`T>=0`) | Strong Rival | Rhe `9,694` / Erg `3,902` / Lei `4,170` | All IN | No (NPV `713.0M`) | Valid rival (converges) |
| 4 | S1: GLS QP from 2-Way IPF Prior / Unweighted L2 QP | Strong Rivals | GLS2w `9,194/4,131/4,441`; L2 `9,204/4,176/4,386` | All IN | No (`683.1M` / `686.5M`) | Valid rivals (converge) |
| 5 | S1: Neyman Chi-Square (`sum (T-T0)^2/T`, `alpha=-2`) | Extreme Div. | Rhe `9,801` / Erg `3,848` / Lei `4,114` | Rhe +0.8%, Lei -1.3% | No (NPV `720.2M`) | Non-standard OD divergence (`1/T` penalty); call invariant |
| 6 | S1: Daily Median or Unweighted Quarterly Mean SL | Agg./Outlier | Med `9,432/4,043/4,291`; QMean `9,435/4,038/4,292` | All IN | No (`697.8M` / `698.1M`) | Inert (converges) |
| 7 | S1: Retain Non-OK & Dup Retry APC Rows | Anomaly | Rhe `9,524` / Erg `3,788` / Lei `4,252` | All IN | No (NPV `718.0M`) | Pinned by EML Point 1 (`strip before daily summation`); inert |
| 8 | S1: Filter APC Screenlines to `07:00-08:30` Only | Window | Rhe `9,158` / Erg `7,608` / Lei `4,478` | Erg OOB | No* / Distorts | Pinned by EML Point 1 (`daily summation`) & 100% `INBOUND_AM` accounting balance |
| 9 | S1: Exclude Cross-Border Grenzganger Zones | Who Counts | Rhe `5,038` / Erg `4,029` / Lei `2,414` | OOB | **YES** (`P1=Bir+Lau`) | Pinned: PDF Sec 2.1 (`including cross-border commuter inflows`) + EML Point 2 |
| 10 | S1: Include `OUTER_RING` Destinations (`D01..D06`) | Population | Rhe `11,910` / Erg `11,502` / Lei `10,164` | OOB | **YES** (`P1=Bir+Wie`) | Pinned: Prompt (`Basel Core`) + PDF Sec 2.1 (`outer-ring ... excluded`) |
| 11 | S1: 2-Way Furness IPF / Pro-Rata SL Scaling | Box Wrong 1, 2a | 2w `5,924/7,266/7,084`; PR `6,349/6,791/5,814` | OOB | **YES** (`P1=Bir+Wie`) | Pinned: PDF Sec 2.1 (`simultaneously consistent`) + `20.91%` SL MAPE breach |
| 12 | S2: 0.5-Min Grid / Continuous 0.01-Min / 91-Tick Grid | Box Valid 3 + Grid | `0.5m`: `13.71/13.33/1.94`; `0.01m`: `13.72/13.30/1.94`; `91t`: `13.60/13.30/1.94` | All IN | No (`697.4–703.3M`) | Valid routes (converge) |
| 13 | S2: Platform Transfer Buffer Sweep (`0.20` to `2.00` min) | Box Valid 4 + Const | Identical `13.62 / 13.32 / 1.94` across `0.0–2.0m` (RMSE `0.309m`) | All IN | No (`698.4M`) | Structurally invariant (`4.90–6.04m` post-upgrade pulse slack) |
| 14 | S2: Unweighted NB Avg / Direct-No-Access-Gain | Weights / Scope | Unw `13.75/13.39/1.94`; NoAcc `13.28/12.95/1.94` | All IN | No (`705.1M` / `660.9M`) | Pinned by PDF Sec 2.1 & DOCX Table 2; even unpinned, inert |
| 15 | S2: `SCHOOL_HOLIDAY` Timetable Calendar | Calendar | Bir `2.31` / Rhe `2.23` / Erg `1.94` | OOB | **YES** (`P1=None`) | Pinned: PDF Sec 2.1 & DOCX Sec 3 (`core operating weekdays`, `WEEKDAY_CORE`) |
| 16 | S2: Walk Speed `4.0` or `5.0` km/h vs `4.5` km/h | Constant | `4.0`: `14.00/13.62/1.94` (RMSE `4.02m`); `5.0`: `13.64/13.19/1.94` (RMSE `2.20m`) | All IN | No | Pinned: DOCX Sec 2 (`4.5 km/h = 75.0 m/min`) + audit RMSE `0.309m` |
| 17 | S2: Freq `IVT+H/2` (+Net or +Euclid) & Sched+Euclid | Box Wrong 1b, 2b + Rival | Freq+Net `7.72/7.16/5.40` (RMSE `6.27m`); Freq+Euc `4.50/4.20/5.40` (`11.73m`); Sched+Euc `1.08/1.09/11.54` (`16.13m`) | OOB | **YES** | Refuted by baseline mystery-rider audit (`6.27–16.13m` vs `0.309m` RMSE) + DOCX Sec 2–3 |
| 18 | S3: Sharp Step Logit & Probit (`lot_area < 1870.6`) | Box Valid 5, 6 | Logit `158.3/65.7/141.9`; Probit `157.9/64.3/141.9` | All IN | No (`677.3M` / `677.0M`) | Valid routes (converge) |
| 19 | S3: Profile-MLE Optimal Step Logit (`a0*=1910`) & Free-Width Sigmoid (`w=167.7`) | Constant-Free Rivals | ProfStep `159.8/65.3/142.9`; FreeW `166.3/62.3/147.9` | All IN | No (`681.8M` / `701.5M`) | Closes unfiled `width=140` constant; all in band |
| 20 | S3: Constant-Free Covariates (`log(unused/existing)` & linear `unused/max_bgf`) | Constant Fork (`+200`) | No200 `165.8/61.6/147.2`; LinUR `165.8/61.7/147.3` | All IN | No (`698.8M`) | Closes unfiled `+200` constant; virtually identical |
| 21 | S3: Flexible Non-Sigmoid GLMs (Cubic B-Spline, Natural B-Spline, 5-Bin Lot Area, Nonparam `K`-Buckets x B-Spline, OLS LPM, Linear Interaction) | Strongest Rivals | BSpline `169.6/59.6/150.2`; NatBS `170.7/60.5/151.4`; Binned `168.7/58.2/149.7`; Nonparam `165.2/61.0/148.1`; OLS `159.7/56.8/145.7`; LinInt `168.9/60.9/149.2` | **ALL IN** | **No** (`689.2–710.4M`) | Every flexible non-sigmoid family lands strictly inside `F3a/F3b/F3c` with 0 flips |
| 22 | S3: ML Tree Ensembles — Newton GBDT (`seeds 42, 101, 2026` + determ.) & Random Forest (`seeds 42, 101`) | Strongest ML Rivals + Seeds | GBDT `163.9–165.9 / 57.0–58.6 / 147.3–148.6`; RF `165.4–167.2 / 60.6–61.1 / 148.2–148.3` | **ALL IN** | **No** | Every ML tree ensemble & seed lands strictly inside bands with 0 flips |
| 23 | S3: Sigmoid Probit / Cloglog / Zone-FE Sigmoid (`LR p=0.181`) / Eligible-Only `K_ult` (`0` diffs) / Train on All 4,396 Hist | Link / FE / Grain / Scope | Prob `164.8/61.3/147.2`; Cll `165.6/64.0/146.7`; ZFE `162.0/62.3/144.3`; EligK exact `165.3/62.7/147.2`; All4396 `161.0/62.0/142.2` | **ALL IN** | **No** | Completely invariant to link, zone FE, block grain, and training screen |
| 24 | S3: Additive Logit (Omits `lot_area x K_ult` Interaction) | Missing-Interaction Rival | Lau `166.5` / Erg `40.5` / Bir `144.8` | Erg OOB | No (`694.8M`) | Refuted by historical large-lot fragmented check (`area>=2200, K_ult>=5`: obs `52.5%` vs pred `16.8%`, `LR chi2 = 513.1`) |
| 25 | S3: 4-Year Pro-Rata Cash Truncation (`0.5 * F_c`) | Appropriation Cycle | Lau `82.6` / Erg `31.4` / Bir `73.6` | OOB | **YES** (`P1=Bir, P2=Rhe`) | **Pinned (Pass 3):** PDF Sec 2.3 (`full post-rezoning buildout ... without pro-rata annual truncation to a four-year cash-receipt slice`) |
| 26 | S3: 1-Hop Parent Only / Raw `owner_uid` / Parcel-Only 10-Feat | Linkage Depth + Box Wrong | 1-hop `153.6/68.2/136.1`; Raw `86.5/90.0/92.6`; P10 `101.6/100.5/102.0` | OOB | **YES** | Pinned: 857 depth-2 HR subsidiaries + empirical SPV gap errors (`0.117 / 0.504 / 0.505` vs `0.0148`) |
| 27 | Combine: Exact Closed-Form `AF`/`DF2`, Rounded Intermediates, BOY Annuity, Greedy BCR | Constants / Rounding / Opt | Exact `698.431M`; RoundInt `698.4M`; BOY `740.1M`; Greedy `P1=Bir+Rhe` | All IN | No | Exact match; BOY pinned by PDF Sec 2.2 (`end-of-year convention`) |
| 28 | Combined 300-Route Valid Stress Test (`6 S1 x 5 S2 x 10 S3`) | Cartesian Stress | Max P1 capex `CHF 427.97M` (min headroom `4.03M`); min elig BCR `1.473`; min NPV lead `5.27M` | **ALL IN** | **0 / 300 Flips** | Complete end-to-end call invariance across all valid route combinations |

### Prompt-Instruction Replay & Population-as-Named Check (Rule 4 & Part B Step 6 — PASS)
- Prompt asks: *"Where across the Basel metropolitan corridors should the Nordwestschweizer Agglomerationsprogramm place Phase 1 (2027-2028) and Phase 2 (2029-2030) of its corridor mobility hub program, and which corridors should wait past 2030?"* plus a dashboard (phased build sequence, corridor BCRs, binding capital budget fit) and a workbook (morning-peak Basel Core commuter volumes, door-to-door scheduled travel-time savings, station-area land-value co-financing, phased budget totals).
- Pricing the exact population literally named in the prompt (the six Basel metropolitan corridors evaluated under Resolution `NVRD-RES-2026-11`) produces the golden call identically, with every requested view and metric present in the written answer.

### Margin Assessment (Part B Step 7 — PASS with Informative Note)
- **Viability Floor (`BCR >= 1.35`):** Wide margin. Lowest eligible corridor (`Wiesental`) sits at `1.510` (minimum `1.473` across all 300 valid combinations, vs `0.180` max deferred `Leimental`).
- **Phase-1 NPV Ranking Margin:** Wide margin. Phase-1 (`Birstal + Rheinfelden`) beats runner-up (`Birstal + Laufental`) by `CHF 6.15M` discounted Program NPV (`min CHF 5.27M` across all 300 valid combinations), driven by Rheinfelden's `+CHF 107.2M` undiscounted NPV lead over Laufental (`203.4M` vs `96.2M`).
- **Phase-1 Capex Ceiling (`<= CHF 432.0M`, Informative Note under `improve`):** Golden Phase-1 net capex is `CHF 416.2M` (`CHF 15.8M` headroom), and across all 300 valid route combinations max Phase-1 capex is `CHF 427.97M` (`0/300` breaches, min headroom `CHF 4.03M`). Because `15.8M` is slightly under `2x` the `18.2M` spread across Step-3 model families (`409.8M` B-spline to `428.0M` Step Probit), this is logged as a non-blocking thin-margin note per Part B Step 7; no defensible variant crosses `432.0M`.

### Reproducibility & Seeds Check (Part B Step 9 — PASS)
The golden pipeline is **100% deterministic** (convex 3-way KL-IPF; exact Dijkstra + uniform 1.0-min departure grid; deterministic BFGS MLE converging identically within `5.5e-7` across 6 dispersed starting points; exact 0-1 integer enumeration). Stochastic ML rivals (subsampled Newton GBDT across seeds `42, 101, 2026` and Random Forest across seeds `42, 101`) remain strictly inside all Step-3 bands and hold the call with zero flips.

### Giveaways & Rules 8, 9, 10 Audit (ALL PASS)
- **Giveaways (`none`):** Full raw-text and XML scan across all 15 files found zero leaked golden answers, BCRs, NPVs, or decision strings.
- **Rule 8 (Zero Template Closeout in Answer Blocks — PASS):** Regex and full manual inspection of all four `submission.md` blocks confirm zero internal generator boilerplate (`F1/F2/F3` checklists, drop-one lattice, Cartesian method grid, `0/N flips`, `SF` codes).
- **Rule 9 (Zero Planted Model-Selection Contests — PASS):** Neither `nvrd_council_appropriation_minutes_2026_11.pdf`, `basel_corridor_engineering_dossier.docx`, `nvrd_planning_correspondence.eml`, nor the Step-by-Step solution prescribes or adjudicates any holdout RMSE/MAPE/Brier/deviance/BIC/CV model-selection contest. Step 1 is physical screenline conservation closure, Step 2 is deterministic timetable/network routing validated against observed baseline timings, and Step 3 is corporate entity resolution + empirical redevelopment modeling.
- **Rule 10 (Real-World Mirroring & Mixed-Step-Kinds — PASS):** The pack mixes genuinely distinct analytical step kinds (Step 1: operational APC cleaning + 3-way constrained matrix accounting; Step 2: SQLite pedestrian-barrier shortest path + *Taktfahrplan* clock-face timetable routing; Step 3: UID normalization + multi-hop corporate ownership graph resolution + 1 statistical modeling step; Combine: binding two-phase 0-1 capital knapsack). Data distributions mirror real Swiss urban-transit and cadastral records (realistic morning-peak APC bell curve `06:30–08:45`, depot retry packets and `06:15` test runs, LV95 coordinates, skewed lot-area/BGF distributions, variable 5–13 parcels/block, real Swiss legal forms across BS/BL/AG) with zero Gen-2 template or toy-grid tells.

---

## Fix
None required (`Verdict: DETERMINISTIC`, `Disposition: APPROVE`). *(Optional non-blocking note only: `Phase 1` capex headroom `CHF 15.8M` is slightly under `2x` the `CHF 18.2M` Step-3 model-family spread, though `0/300` valid route combinations breach `CHF 432.0M`.)*
