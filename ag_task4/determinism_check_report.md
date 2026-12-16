# Determinism Audit Report — `ag_task4` (Holistic Audit v6, `determinism` mode)

**Verdict:** `NOT_DETERMINISTIC` (`not_pinned` — Part A solution figures are correct and reproducible, but one unpinned synthetic post-outcome collider in `inputs/zuid_holland_mixed_use_parcel_sales.csv` flips the main recommendation under valid Stage-1 multinomial selection routes and breaks the Step 2b band under competing-bid MLE / area-weighting)
**Disposition:** `SEND_BACK` (surgical `input_files` fix to decouple `parcel_area_reported` from `winning_sector` in `zuid_holland_mixed_use_parcel_sales.csv` and sync total hectares in `rsmsa_corridor_capacity_report.pdf`, plus two minor `submission.md` wording cleanups)

## Audit Metadata & Manifest

- **Workspace:** `/tmp/holistic-ag_task4-determinism-ac67eir3` (`inputs/`: 12 files, unzipped fresh)
- **Audit basis:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (Step 0, Part A, Part B) + Gates A–E (`guidelines/determinism_judge_system_prompt.md`)
- **MD5 checksums (`manifest.json`):**
  - `prompt.txt`: `a089b3dd52e4ed359b2ad97544730df0`
  - `target.zip`: `0497d935f324407980507ef182327f01`
  - `submission.md`: `83a862a2dfca2e37e93448af9575f92b`

## Holistic Audit v6 Summary Lines

- **correctness:** `correct` (all 6 headline figures, the Plan P2-Standard call, Combine phasing/LVC figures, and all Step-by-Step structural diagnostics reproduce from the shipped files; two minor shortcut/route wording gaps in `submission.md` flagged below)
- **figures_checked:** 34 (6 primary headline figures + 6 valid-route pairs + 8 shortcut/wrong-approach figures + 9 diagnostics/baseline controls + 5 Combine/phasing figures)
- **mismatches:** 0 on primary figures or call; 2 wording-dependent reproduction gaps in `submission.md`:
  1. **Alternatives Box Valid Route 6 ("First-differenced Leontief precision-matrix MLE"):** omitting quarter demeaning / macro-cycle removal on quarterly first differences yields `GVA mult = 2.0888` (Band 2, flips call) and `Ret_w = 66.86%`; adding quarter demeaning (`Delta x_{s,t} - mean_s(Delta x_{s,t})`) reproduces `1.4696` (`1.470`) and `28.22%` (`28.21%`).
  2. **Step 2 Step 2 & Wrong Approach 1 ("all-feature quadratic hedonic OLS"):** full 21-term quadratic OLS (all squares + pairwise interactions) gives `105.71%` (at zero) / `123.69%` (at Office mean) and `EUR 1,550/m²`; exact `136.27%` (`136.3%`) and `EUR 1,531.27` (`EUR 1,531`) comes specifically from all 5 linear covariates plus `log_access_index^2` (and Office OLS `park_school_frontage` t-stat is `12.91` / HC0 `12.95`, reported as `13.0`).
- **decision_reproduces:** `yes` (independent derivation from shipped files yields Band Profile `(1, 1, 1)` -> **Plan P2-Standard**)
- **determinism:** `not_pinned`
- **unpinned_forks:**
  1. **Post-outcome `parcel_area_reported` collider in `zuid_holland_mixed_use_parcel_sales.csv` (NO PIN FOUND in prompt or documents):**
     - **Dahl (2002) deg-2 with `log(parcel_area_sqm)` in Stage-1 MNL:** Office TOD uplift = **`169.37%`** (Band 0, crosses `190.0%` threshold -> **flips call from Plan P2-Standard to Hybrid Plan P2-0-1**), Residential hub value = **`EUR 1,413/m²`** (outside `[998, 1,098]`).
     - **Lee (1983) IMR with `log(parcel_area_sqm)` in Stage-1 MNL:** Office TOD uplift = **`165.59%`** (Band 0 -> **flips call to Hybrid Plan P2-0-1**), Residential hub value = **`EUR 1,414/m²`** (outside `[998, 1,098]`).
     - **18-param Competing-Bid Normal MLE including `log(parcel_area_sqm)` (`LR = 10,852`, $\Delta LL = +5,426$):** Office uplift = `221.79%` (Band 1, Plan P2-Standard), Residential hub value = **`EUR 877.54/m²`** (at overall mean area `1,432 m²`) or **`EUR 1,315.26/m²`** (at Residential mean area `622 m²`) — both far outside `[998, 1,098]`.
     - **Area-weighted 15-param Competing-Bid Normal MLE:** Office uplift = **`233.33%`** (Band 1, outside `[215.8, 231.6]`), Residential hub value = **`EUR 677.10/m²`** (outside `[998, 1,098]`).
- **giveaways:** `none` (zero leaked answers, forecasts, or solution scripts; Gate B vocabulary check passes — every distinctive recommendation phrase appears verbatim in `rsmsa_deltalijn_spatial_planning_framework.pdf`; Rule 8 template closeout check passes — zero `F1/F2/F3`, `closed-archive`, `drop-one`, `lattice`, `Cartesian`, `method grid`, or `0/N flips` boilerplate in `submission.md`).

---

## Step 0: Pre-flight & Gates A–E Summary

- **Step 0 (Answer present & inputs belong to task):** PASS. All answer blocks (`Final Recommendation`, `Supplementary Questions`, `Step-by-Step` with `Independent step 1`/`2`/`3` and `Combine` labels, and `Alternatives` box with 6 valid routes and 2 wrong approaches) are complete with computed numbers. All 12 input files match the Rijn-Schie Metropolitan Spatial Planning Authority (RSMSA) Deltalijn 2027–2032 setting (`48` hubs / `30` wards / `461,443` commuters; `20,000` mixed-use parcel sales / `4,187.2` ha; `8` Eurostat NACE sectors / `48` subzones × `50` quarters `2013Q3–2025Q4` / `EUR 1,450.0M` direct capex).
- **Gate A (Correctness & grain):** PASS (with two minor `submission.md` wording cleanups). All file grains honored (`1,440` OD pairs summing exactly to hub totals `461,443`; `642` pre-2021 `EUR_PER_ARE` parcel records converted by `/ 100` for price and `* 100` for area yielding `4,187.20 ha`; `3,843` superseded `PROVISIONAL` CBS rows dropped to recover the exact `19,200`-row balanced `DEFINITIVE` panel).
- **Gate B (Decisive facts present & vocabulary grounded):** PASS. Every statutory threshold, cutoff (`2025-12-31`), evaluation coordinate (`-0.6 -> 0.9`, `1.15 / 0.10 / 0.15`), technical coefficient, direct capex weight, and plan name is present in the shipped files.
- **Gate C / Gate D / Part B (Uniquely forced, no unpinned anomaly):** **FAIL** on Step 2 due to the unpinned post-outcome `parcel_area_reported` collider in `zuid_holland_mixed_use_parcel_sales.csv`. Steps 1 and 3 pass cleanly.
- **Gate E (Prompt unambiguous on decision, not method) & Prompt-Instruction Replay:** PASS. Every prompt ask maps 1-to-1 to operational definitions in `rsmsa_deltalijn_spatial_planning_framework.pdf` Sections 1.2–4.3 and `deltalijn_station_precinct_zoning_plan.json`. Pricing the literal prompt phrase `"2030 Outer Polder Branch daily commuting gain"` across all 48 hubs (`48.28k/day`) instead of the 22 core hubs (`46.58k/day`, explicitly pinned in Section 2.1) still stays inside Band 1 (`35.0–58.0k`) and inside the Step 1a rubric band (`39.24–50.80k`).

---

## Part A: Independent Derivation vs. Author's Answer

### Primary Deciding Figures & Combine Check

| Result | Author Value (Band) | Independent Code Derivation | Agreement | Statutory Band / Call |
|---|---|---|---|---|
| **Final Recommendation** | Plan P2-Standard `(1, 1, 1)` | Plan P2-Standard `(1, 1, 1)` | **EXACT** | Core Rail+BRT / Standard TOD / 6-Yr Co-Fin |
| **Step 1a:** 2030 Core-to-Outer gain | `46.58k/day` (`39.24–50.80k`) | `46.583k/day` (obs base) / `46.555k` (mod base); LogNormal 20-GH `mu=-2.59400, sig=1.46429` | **EXACT** | Band 1 (`35.0–58.0k`) |
| **Step 1b:** Metro daily hours saved | `9.559k hrs/day` (`9.239–10.113k`) | `9.5593k` (mod base) / `9.5588k` (obs base) | **EXACT** | Supporting ask |
| **Step 2a:** Dedicated Office TOD uplift | `222.7%` (`215.8–231.6%`) | `222.66%` (`beta_acc = 0.78095`) | **EXACT** | Band 1 (`190.0–260.0%`) |
| **Step 2b:** Dedicated Res hub value | `EUR 1,036/m²` (`998–1,098`) | `EUR 1,035.53/m²` (`b=[6.60453, 0.14517, 0.16107, 0.39639], sig=0.43734`) | **EXACT** | Supporting ask |
| **Step 3a:** Deltalijn Type-I GVA mult | `1.488` (`1.443–1.533`) | `1.4881` (total Type-I GVA `EUR 653.78M` on `439.35M` direct GVA) | **EXACT** | Band 1 (`1.26–1.59`) |
| **Step 3b:** Prog.-weighted local retention | `28.78%` (`22.51–35.14%`) | `28.78%` (tradable `18.35–38.58%`, local `79.13–94.05%`) | **EXACT** | Supporting ask |
| **Combine:** Capex / Grant / Office LVC | `1,450.0M` / `797.5M` (55%) / `652.5M` / `83.5M` | `1,450.00M` (`130.5+232.0+333.5+348.0+261.0+145.0`) / `797.50M` / `652.50M` / `83.49M` (`lot=0, fib=0`) | **EXACT** | Consistent |

### Verification of Alternatives Box Valid Routes, Tempting Wrong Approaches, & Step-by-Step Shortcuts

| Box / Step-by-Step Claim | Author's Claimed Value & Call | Our Code Reproduction | Status |
|---|---|---|---|
| **Valid 1:** 4-class Latent-Class logit | `46.73k/day`, `9.580k hrs` -> P2-Standard | `46.735k`, `9.5797k` (identical across seeds `42, 7, 123, 999`) | **EXACT** (in band) |
| **Valid 2:** Gamma Mixed-Logit | `41.55k/day`, `9.938k hrs` -> P2-Standard | `41.580k`, `9.9392k` (20-node GenLaguerre); `41.734k`, `9.9236k` (40-pt GL) | **EXACT** (in band) |
| **Valid 3:** Correlated 3-Normal CB MLE | `225.7%`, `EUR 1,025/m²` -> P2-Standard | `225.76%`, `EUR 1,024.91/m²` | **EXACT** (in band) |
| **Valid 4:** Dahl (2002) deg-2 control fn | `219.0%`, `EUR 1,078/m²` -> P2-Standard | `219.68%`, `EUR 1,076.09` (full-probs sq-MNL, extrap var); `220.63%`, `EUR 1,050–1,064` (index `p_k`) | **AGREE** (in band) |
| **Valid 5:** Off-diag decorrelation GMM | `1.487`, `28.83%` -> P2-Standard | `1.4875`, `28.83%` (corr moments, two-way FE) | **EXACT** (in band) |
| **Valid 6:** First-differenced Leontief MLE | `1.470`, `28.21%` -> P2-Standard | **Quarter-demeaned FD:** `1.4696`, `28.22%` (**Raw FD without quarter demeaning:** `2.0888`, `66.86%` -> Band 2!) | **WORDING GAP (`FIX_NOW`)** |
| **Wrong 1 / S1:** 8-basis Cubic-Spline PPML | `R²=0.941`, `65.74k`, `8.076k`, slope `0.1338`, `-7,405.2` nats | `R²=0.9413`, `65.85k`/`65.88k` (quantiles), `8.077k`, slope `0.1333` (`comp_exp10`), `-7,404.2` to `-7,405.6` nats | **AGREE** |
| **Wrong 2 / S1:** Tanner-Gamma PPML & Exp PPML | TG: `66.00k`, `8.174k` (slope `0.1481`); Exp: `78.18k`, `5.804k` | TG: `66.004k`, `8.1739k` (slope `0.1486`); Exp: `78.183k`, `5.8036k` | **EXACT** |
| **Wrong 2 / S2:** Stratified linear hedonic OLS | `154.9%`, `EUR 1,434/m²`; Office leakage `0.0684` (`t=13.4, 13.0` -> `0.0060`) | Own-feat: `154.95%`, `EUR 1,433.76`; all-5: `freight=0.07035 (t=13.40)`, `park=0.06636 (t=12.91)`, mean `0.06836 -> 0.00602` | **EXACT** (minor `12.9` vs `13.0`) |
| **Wrong 1 / S2:** "All-feature quadratic hedonic OLS" | `136.3%`, `EUR 1,531/m²` | All-5 + `acc^2`: `136.27%`, `EUR 1,531.27` (Full 21-term quad: `105.7%`/`123.7%`, `EUR 1,550`) | **WORDING GAP (`FIX_NOW`)** |
| **Wrong 1–2 / S3:** SLQ, FLQ(0.25), Eq-OLS | SLQ `3.239` (`98.88%`); FLQ `2.545` (`85.57%`, RMS `0.0973`); Eq-OLS `1.987` (`56.99%`, RMS `0.0613`) | SLQ `3.2390` (`98.88%`); FLQ `2.5453` (`85.57%`, RMS `0.0973`); Eq-OLS `1.9867` (`56.99%`, RMS `0.0613`) | **EXACT** |
| **Wrong 1–2 Composite Error Ratios** | `7.9x` (Wrong 1) and `0.3138 vs 0.0335 = 9.4x` (Wrong 2), both -> `Plan P3-0-2` | `(0.1333+0.0684+0.0613)/0.0335 = 7.85x`; `(0.1486+0.0684+0.0973)/0.0335 = 0.3143/0.0335 = 9.38x`; both `(2,0,2)` -> `Plan P3-0-2` | **EXACT** |

---

## Part B: Detailed Analysis of the Unpinned Data Anomaly (`parcel_area_reported`)

Inspection of `inputs/zuid_holland_mixed_use_parcel_sales.csv` reveals that `parcel_area_reported` (converted to `area_sqm`, totaling `4,187.20 ha`) was generated **strictly conditional on `winning_sector`** after the auction winner was determined:

- Within `OFFICE` (`n=5,258`): `log(area_sqm) ~ N(7.519, 0.355²)` (median `1,854 m²`), OLS slope of `log(price/m²)` on `log(area_sqm)` controlling for all 5 features = `+0.00068 (t = 0.05)`, $R^2(\text{log\_area} \sim y, y^2, X_5) = 0.0021$.
- Within `LOGISTICS` (`n=5,744`): `log(area_sqm) ~ N(8.341, 0.351²)` (median `4,180 m²`), slope = `+0.00608 (t = 0.68)`, $R^2 = 0.0005$.
- Within `RESIDENTIAL` (`n=8,998`): `log(area_sqm) ~ N(6.434, 0.350²)` (median `621 m²`), slope = `-0.00513 (t = -0.47)`, $R^2 = 0.0008$.

**Why this fails determinism (`not_pinned` / `SEND_BACK`):**
1. Nothing in `prompt.txt`, `rsmsa_deltalijn_spatial_planning_framework.pdf`, `rsmsa_corridor_capacity_report.pdf`, or `deltalijn_station_precinct_zoning_plan.json` states that `parcel_area_reported` is determined post-auction or instructs solvers to exclude it. On the contrary, `rsmsa_corridor_capacity_report.pdf` Section 2 describes the file as *"20,000 unrestricted mixed-use land auction closings totaling 4,187.2 hectares"*, where a lot's area is naturally understood as a pre-existing physical parcel attribute.
2. When a competent analyst implements the author's own **Valid Route 4 — Dahl (2002) degree-2 multinomial selection** (or **Lee 1983 IMR**) and includes `log(parcel_area_sqm)` in the Stage-1 multinomial logit for `winning_sector`, Stage-1 log-likelihood jumps by **`+10,178`** (pseudo-$R^2$: `0.38 -> 0.87`) while `log(parcel_area_sqm)` has zero direct effect in Stage-2 price OLS (`t < 0.7`) — presenting a textbook mirage of an ideal exclusion restriction. Because `parcel_area_reported` is actually a post-outcome descendant of `winning_sector`, including it collapses the selection correction and drives **Office TOD uplift to `169.37%` (Dahl) / `165.59%` (Lee) -> Band 0 -> flips the main recommendation from Plan P2-Standard to Hybrid Plan P2-0-1**, and pushes Residential hub value to **`EUR 1,413–1,414/m²`**.
3. Even under the author's own **Competing-Bid Normal MLE**, testing `log(parcel_area_sqm)` via likelihood ratio test gives **`LR = 10,852`** ($\Delta LL = +5,426$), shifting Residential hub value to **`EUR 877.54/m²`** (at overall mean area) or **`EUR 1,315.26/m²`** (at Residential mean area) — both far outside `[998, 1,098]`. Similarly, **area-weighting** the competing-bid MLE (a standard real-estate convention) moves Office uplift to `233.33%` and crashes Residential to `EUR 677.10/m²`.
4. Although deep diagnostics (`R^2(log_area ~ y, X_5 | winner) ~ 0`, posterior predictive check showing `CB+log_area` predicts within-Residential slope `-0.298 (t=-39.1)` vs observed `-0.005`, and Stage-2 cross-sector leakage staying at `t = 10.9, 11.9` under Dahl+area) can diagnose the generator artifact after the fact, under Holistic Audit v6 Part B steps 10 & 12 (*"Learnable from the data is not enough on its own: the question is whether a competent analyst following the prompt could be marked wrong"*), an undocumented post-outcome collider that flips the call on a blessed valid route is an unpinned data anomaly.

---

## Comprehensive Fork List (26 Rows, All Run in Code)

| # | Step | Fork / Rival / Convention | Source | Reproduced Figures | Leaves Band? | Flips Call? | Pin / Refutation Status |
|---|---|---|---|---|---|---|---|
| 1 | S1 | **Peak rail times vs Off-peak road times (`tau_offpeak_road_min_2025`)** (`TR25 -> T30` / `TR25 -> TR25-dT`) | Pinning list | `58.00k` (`-9.63k` hrs) / `92.54k` (`23.78k` hrs) | Yes | **Yes** (Band 2) | **PINNED (Stated + Data):** Framework §2.1 excludes off-peak road times; `LL` worse by `57,206` nats (`R²=0.602`). |
| 2 | S1 | **Core-to-Outer (22 hubs) vs All-48-hubs-to-Outer gain** | Pinning list / Rule 4 | `48.28k/day` (vs `46.58k`) | No (in `39.24–50.80k`) | No (Band 1) | **PINNED (Stated):** Framework §2.1 pins 22 core hubs; even literal all-hubs stays in band and Band 1. |
| 3 | S1 | **Metro-wide (48 hubs) vs Core-only (22 hubs) daily hours saved** | Pinning list | `9.186k` hrs/day (vs `9.559k`) | Yes (`< 9.239k`) | No | **PINNED (Stated):** Framework §2.2 explicitly sums across all 48 hubs and 30 wards. |
| 4 | S1 | **Model-baseline (`Nhat30-Nhat25`) vs Observed-baseline (`Nhat30-N`) & fixed-flow hours** | Choice point | Gain `46.555k` vs `46.583k`; Hrs `9.5593k` vs `9.5588k` (fixed-flow `9.368k`) | No | No | **No material fork:** all within `0.03k` and inside bands. |
| 5 | S1 | **LogNormal quadrature & QMC & 3 MC seeds (40/60-GH, 256-Sobol, 500-MC seeds `101, 202, 303`)** | Pinning list / Rule 3 | GH40/60/Sobol: `46.57–46.58k`, `9.559–9.562k`; MC seeds: `45.57, 45.84, 46.55k` & `9.53–9.57k` | No | No | **Valid route:** all cleanly inside Step 1 bands; seed-invariant. |
| 6 | S1 | **Preference families: Gamma, Weibull, Inverse-Gaussian, 3/4/5-class Latent Class** | Pinning list / Box 1–2 | Gamma `41.58–41.73k` (`9.92–9.94k`), Weibull `42.52k` (`9.90k`), InvGauss `48.60k` (`9.40k`), LC(3/4/5) `46.74–47.02k` (`9.52–9.58k`) | No | No | **Valid routes:** all inside `[39.24, 50.80]` & `[9.239, 10.113]`; LC(4) identical across 4 seeds (`42, 7, 123, 999`). |
| 7 | S1 | **Rival: LogNormal RC on `log(T)` / Normal RC on `T`** | Strong rival | LN-logT: `47.63k`, `10.01k` (`-2,712` nats); Normal-T: `38.01k`, `8.80k` (`-5,555` nats, 9% positive disutility) | Only Normal-T | No (both Band 1) | **PINNED (Data + Practice):** Both keep Band 1; LN-logT in bands; Normal-T loses `5,555` nats & violates monotonicity. |
| 8 | S1 | **Strongest Rival: Nested Logit (`ward_zone` nests, linear T / Tanner-Gamma)** | Strong rival | Linear: `70.49k`, `7.51k` (`-18,510` nats); TG: `64.54k`, `8.69k` (`-7,072` nats, congestion slope `0.1343`) | Yes | **Yes** (Band 2) | **PINNED (Data):** Refuted by `-7,072`-nat LL deficit (`R²=0.943` vs `0.997`) and persistent choice-set congestion slope `0.1343` vs `0.0079`. |
| 9 | S1 | **Flexible IIA gravity rivals (8-basis Cubic-Spline, Tanner-Gamma, Exp, Power PPML)** | Pinning list / Box Wrong | Spline `65.85k` (`8.08k`), TG `66.00k` (`8.17k`), Exp `78.18k` (`5.80k`), Power `68.88k` (`7.38k`) | Yes | **Yes** (Band 2) | **PINNED (Data):** Refuted by `-7,404` to `-25,291` nat LL loss and systematic choice-set congestion bias (`0.133–0.149` vs `0.008`). |
| 10 | S1 | **Doubly-constrained 2030 RAS (fixing 2025 ward totals)** | Choice point | `14.84k` Core->Outer (`0.00k` All->Outer) | Yes | **Yes** (Band 0) | **PINNED (Stated + Practice):** `rsmsa_corridor_capacity_report.pdf` §1 defines Outer Polder as 6 growth wards; holding ward totals fixed forbids residential sorting. |
| 11 | S2 | **Pre-2021 `EUR_PER_ARE` conversion (`/ 100`) omitted vs applied vs dropped** | Pinning list | Unconverted: `387.26%`, `EUR 1,082`; Dropped 642 rows: `222.71%`, `EUR 1,035`; Post-2020 only: `223.19%`, `EUR 1,038` | Only unconverted | **Yes** (unconv -> Band 2) | **PINNED (Stated):** Framework §3.3 mandates `/ 100` metric conversion (`100 m²/are`). Dropping pre-2021 rows stays in bands. |
| 12 | S2 | **Office exact `%` uplift vs log-point difference (`100 * d_logP`)** | Pinning list | Log-pts: `117.14%` (vs exact `222.66%`) | Yes | **Yes** (Band 0) | **PINNED (Stated):** Framework §3.1 explicitly writes `100 * (E[post]/E[pre] - 1)`. |
| 13 | S2 | **Residential arithmetic expected value vs geometric median** | Pinning list | Geometric median: `EUR 941.09/m²` (vs arithmetic `EUR 1,035.53/m²`) | Yes (`< 998`) | No | **PINNED (Stated):** Framework §3.2 & zoning JSON explicitly specify arithmetic expected EUR/m² (not geometric median). |
| 14 | S2 | **Competing-bid & multinomial selection rivals (Correlated Normal, Student-t, Logistic, Dahl deg-2, Lee IMR, +District/Quarter FEs)** | Pinning list / Box 3–4 | CorrNorm `225.8%`/`1,025`; t(5/10/est) `221.6–222.6%`/`1,017–1,065`; Logis `221.8%`/`1,048–1,050`; Dahl `219.7–220.9%`/`1,032–1,083`; Lee `228.2–228.5%`/`1,006–1,052`; +Dist/Qtr FE `222.6–223.2%`/`1,035` | No | No | **Valid routes:** all cleanly inside `[215.8, 231.6]` & `[998, 1,098]` (District FE LR=60.5 on 51 df, Quarter FE LR=74.4 on 69 df -> pure noise). |
| 15 | S2 | **Rival: Gumbel EV1 CB MLE & Dubin-McFadden/BFG** | Strong rival | Gumbel: `218.1%`, `1,105` (`-1,565` nats vs Normal); DMF: `231.2%`, `983` (truncated `s_res`) | Marginally on Res | No (Band 1) | **PINNED (Data / variance basis):** Gumbel loses `1,565` nats; DMF uses truncated residual variance rather than unconditional $\sigma_R$. |
| 16 | S2 | **Hedonic OLS rivals (Stratified linear, All-5 linear, All-5+`acc^2`, Full 21-term quad)** | Pinning list / Box Wrong | Strat `154.95%`/`1,434`; All-5 `145.4%`/`1,502`; `+acc^2` `136.27%`/`1,531`; Full-21 `105.7–123.7%`/`1,550` | Yes | **Yes** (Band 0) | **PINNED (Data):** Refuted by severe cross-sector exclusion leakage in Office OLS (`freight t=13.40`, `park t=12.91`, mean `0.0684` -> `0.0060` in CB MLE). |
| 17 | S2 | **UNPINNED FORK: `log(parcel_area_sqm)` in Stage-1 MNL of Dahl (2002) / Lee (1983)** | Choice point / Data anomaly | Dahl+area: **`169.37%`**, **`EUR 1,413`**; Lee+area: **`165.59%`**, **`EUR 1,414`** (Stage-1 MNL $\Delta LL = +10,178$, Stage-2 `t < 0.7`) | **Yes** | **YES (Band 0 -> Plan P2-0-1)** | **NO PIN FOUND:** Undocumented post-outcome collider (`winner -> parcel_area_reported`) in `zuid_holland_mixed_use_parcel_sales.csv`. |
| 18 | S2 | **UNPINNED FORK: `log(parcel_area_sqm)` in CB Normal MLE (`LR=10,852`) or Area-weighted CB MLE** | Choice point / Data anomaly | CB+area: `221.79%`, Res **`EUR 878`** (overall mean area) / **`EUR 1,315`** (Res mean area); Area-wt: **`233.33%`**, **`EUR 677`** | **Yes** | No (Band 1) | **NO PIN FOUND:** Same undocumented post-outcome `parcel_area_reported` artifact; `LR = 10,852` misleads standard model selection. |
| 19 | S3 | **CBS `DEFINITIVE` vs unfiltered/provisional vintage** | Pinning list | Avg all: `1.4894`, `28.97%`; Keep prov: `1.4894`, `29.11%` (vs DEFINITIVE `1.4881`, `28.78%`) | No | No | **PINNED (Stated):** Framework §4.3 mandates latest `DEFINITIVE` only (and vintage noise barely perturbs structural MLE). |
| 20 | S3 | **Type-I GVA multiplier vs Output multiplier vs wrong `v_reg = 1 - colSum(A_reg)`** | Pinning list / Choice point | Output mult: `1.4308`; wrong `v_reg`: `1.3706` (vs Type-I GVA `1.4881`) | Yes (`< 1.443`) | No (Band 1) | **PINNED (Stated + Practice):** Framework §4.1 writes exact GVA formula using `v_nat` (Excel `VA_SHARE`); `1 - colSum(A_reg)` miscounts imports as GVA. |
| 21 | S3 | **Direct-demand-weighted vs unweighted mean retention** | Pinning list | Unweighted mean `r`: `55.52%` (vs weighted `28.78%`) | Yes | No | **PINNED (Stated):** Framework §4.2 explicitly weights strictly by Deltalijn direct capital demand shares. |
| 22 | S3 | **Macro-cycle removal variants (Two-way FE, Macro-index reg, Subzone-macro slopes, Qtr-demeaned FD, Macro-diff FD)** | Pinning list / Box 6 | TW-FE `1.4881`/`28.78%`; MacroReg `1.4813`/`28.54%`; SzMacro `1.4815`/`29.09%`; Qtr-FD `1.4696`/`28.22%`; Macro-FD `1.4649`/`28.06%` | No | No | **Valid routes:** all cleanly inside `[1.443, 1.533]` & `[22.51%, 35.14%]`. |
| 23 | S3 | **Omitting macro removal (Subzone FE only / Raw FD) or using 6 COROP FEs instead of 48 subzone FEs** | Choice point | Subzone-only: `2.019`/`62.27%`; Raw FD: `2.089`/`66.86%`; COROP FE: `1.436`/`27.10%` | Yes | **Yes** (no macro -> Band 2) | **PINNED (Shipped file + Data):** `nl_macro_business_cycle_index.tsv` has `corr=0.928–0.974` ($R^2=86–95\%$) with quarter means (`RMS corr` degrades `0.0197 -> 0.0326–0.0374`); 48 subzone FEs beat 6 COROP FEs at $F(42,2303)=2.70\text{--}10.13$ ($p \le 2.9\times 10^{-8}$). |
| 24 | S3 | **Structural Leontief estimators: Decorrelation GMM (corr/cov/macro) & Student-t QML (MV-t & Ind-t, df=5/10/20) & unbounded `r`** | Pinning list / Box 5 | GMM: `1.481–1.491`, `28.61–28.99%`; Student-t QML: `1.477–1.486`, `27.95–28.72%`; Unbounded `r`: exact same `1.4881`, `28.78%` | No | No | **Valid routes:** all tightly inside `[1.443, 1.533]` & `[22.51%, 35.14%]`; bounds `[0.02, 1.00]` non-binding. |
| 25 | S3 | **SLQ, FLQ ($\delta=0.10\text{--}0.50$), and Eq-by-Eq OLS (excl/incl diagonal)** | Pinning list / Box Wrong | SLQ `3.239`/`98.88%`; FLQ(0.25) `2.545`/`85.57%` (all $\delta \le 0.50$: `1.849–3.053`); Eq-OLS `1.907–1.987`/`52.9–57.0%` | Yes | **Yes** (Band 2) | **PINNED (Data):** Refuted by off-diagonal shock RMS correlation (`0.056–0.118` vs `0.0197` for structural Leontief MLE/GMM); AR(1) of demeaned panel is `-0.045..+0.007` (no lag IV). |
| 26 | S3 | **Column-scaled `A diag(r)` MLE vs Row-scaled `diag(r) A` MLE** | Choice point | Col-scaled: `1.2925`, `27.22%`, `RMS corr = 0.0225` (worse LL by `3.83` nats) | Yes (`< 1.443`) | No (Band 1) | **PINNED (Practice + Data):** Standard IO RPC definition scales supplying rows (`a^{reg}_{ij} = r_i a^{nat}_{ij}`, matching §4.2 & Excel row-supply layout) and fits better (`RMS 0.0197` vs `0.0225`). |

---

## Margin & Reproducibility Checks (Part B Steps 7 & 9)

- **Step 1 Margin:** Primary `46.58k` vs thresholds `35.0k` (gap `11.58k`) and `58.0k` (gap `11.42k`). Valid non-IIA range (`41.58k`–`48.60k`, spread `7.02k`) stays solidly in Band 1 (min distance `6.58k` to `35.0k`, `9.40k` to `58.0k`; note min distance `< 2 * spread`, benign thin-note observation only).
- **Step 2 Margin:** Primary `222.7%` vs thresholds `190.0%` (gap `32.7 pp`) and `260.0%` (gap `37.3 pp`). Excluding the `parcel_area_reported` collider, valid range (`218.1%`–`231.2%`, spread `13.1 pp`) satisfies `min_gap (28.1 pp) > 2 * spread (26.2 pp)`. **Fails Part B Step 7** once `parcel_area_reported` is included in Stage-1 Dahl/Lee (`169.4%` / `165.6%` crosses `190.0%`).
- **Step 3 Margin:** Primary `1.488` vs thresholds `1.26` (gap `0.228`) and `1.59` (gap `0.102`). Valid range (`1.4649`–`1.4906`, spread `0.0257`) cleanly satisfies `min_gap (0.0994) > 2 * spread (0.0514)`. Sub-period splits (`2013Q3–2019Q3`: `1.5105`, `2019Q4–2025Q4`: `1.4655`) also remain inside the rubric band.
- **Reproducibility / Seeds:** All primary estimators (20-node Gauss-Hermite LogNormal mixed-logit, closed-form 15-param Normal competing-bid MLE, closed-form Gaussian Leontief precision-matrix MLE) are deterministic with zero Monte Carlo randomness. Checking stochastic alternatives across multiple seeds confirms full stability: 500-draw MC LogNormal across seeds `101, 202, 303` yields `45.57k, 45.84k, 46.55k` (all in band, all Plan P2-Standard), and 4-class Latent-Class logit across seeds `42, 7, 123, 999` converges to the exact same optimum (`46.735k`, `9.580k`).

---

## Fix (Exact Required Changes)

1. **`input_files` (SEND_BACK — required to close unpinned Fork #17–18):**
   - In `zuid_holland_mixed_use_parcel_sales.csv` (generator for parcel sales), generate `parcel_area_reported` **independently of `winning_sector`** (from a single realistic pre-auction LogNormal parcel-area distribution across mixed-use auction lots, preserving the `642` pre-2021 `EUR_PER_ARE` unit conversions by dividing area by `100` on those rows) so that `parcel_area_reported` is a genuine pre-auction parcel attribute rather than a post-outcome descendant of `winning_sector`. Update the single baseline total-hectares count (`4,187.2 hectares`) in `rsmsa_corridor_capacity_report.pdf` (table and Section 2) to match the regenerated CSV sum. Because none of the golden models depend on `parcel_area_reported`, **zero golden figures change**, while Dahl/Lee with `log(area_sqm)`, CB MLE with `log(area_sqm)`, and area-weighted CB MLE will all remain cleanly inside the Step 2 bands and on Plan P2-Standard.
   - *(Less-preferred alternative if CSV cannot be touched: add a WHAT pin in `rsmsa_corridor_capacity_report.pdf` Section 2 and `rsmsa_deltalijn_spatial_planning_framework.pdf` Section 3.3 explicitly noting that `parcel_area_reported` records post-closing developer-subdivided lot area determined after sector award rather than pre-auction parcel size, so it is a post-outcome attribute. Regenerating `parcel_area_reported` independently of `winning_sector` is strictly superior because it avoids adding any hinty prose and restores economic coherence to the unrestricted mixed-use auction.)*
2. **`solution` (`submission.md`, FIX_NOW wording cleanups alongside the pack fix):**
   - **Alternatives Box, Valid Route 6:** Change `"First-differenced Leontief precision-matrix maximum likelihood (eliminating sub-region fixed effects by quarterly differencing)"` to `"Quarter-demeaned first-differenced Leontief precision-matrix maximum likelihood (eliminating sub-region fixed effects by quarterly differencing and the common national business cycle by quarter demeaning)"` so the route reproduces `1.470` / `28.21%` literally rather than raw first-differencing's `2.089` / `66.86%`.
   - **Step 2 Step 2 & Alternatives Box Wrong Approach 1:** Clarify `"all-feature quadratic hedonic OLS"` to `"all-feature hedonic OLS with quadratic accessibility (log_access_index^2)"` (and `t = 12.9` for park-school frontage, matching OLS `12.91`), so the claimed shortcut numbers `136.3%` and `EUR 1,531/m²` reproduce unambiguously.
   - *(Optional clarity polish in Step 1 Step 2: state the exact competing close-alternative mass expression `sum_{k != j} exp(-T_{ik}/10)` and absolute/signed convention for the `0.1338 -> 0.0078` congestion slope diagnostic.)*
3. **`prompt`:** None required (`prompt.txt` is clean, concise, leak-free, and pins every ask cleanly via the framework charter).
