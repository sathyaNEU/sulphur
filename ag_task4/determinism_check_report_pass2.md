# Determinism Judge Report — `ag_task4` (Holistic Audit v6, Determinism Mode, Pass 2)

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Task:** `ag_task4` (Deltalijn 2027-2032 Corridor Phasing, Station-Precinct TOD Zoning, and Regional Co-Financing Authorization)
- **Audit mode:** `determinism` (Holistic Audit v6 Step 0, Part A, Part B + Gates A–E + House Rules 1–8; no model runs yet, difficulty not priced)
- **Workspace:** `/tmp/holistic-ag_task4-determinism-672q3scu`
- **Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `a089b3dd52e4ed359b2ad97544730df0`
  - `target.zip`: `2f07891022f2ee9f8b9108ff19029388`
  - `submission.md`: `556876707ed05fa14004b065a1adb132`

---

## Audit Summary Lines

- **correctness:** `correct`
- **figures_checked:** `58` (all 6 deciding benchmark figures, main recommendation & Combine totals, all intermediate structural parameters & residual diagnostics, all 6 Valid Routes, both Tempting Wrong Approaches, and all Step-by-Step hurried/baseline figures)
- **mismatches:** `none` (0 material mismatches; minor quadrature/retransformation tolerances of 0.01k on Valid Route #2 Gamma at Q=25 vs GL-60, 0.01 pp on Valid Route #6 FD retention `28.22%` vs `28.21%`, and ~0.3% on Valid Route #4 Dahl deg-2 Res value `EUR 1,072–1,084` bracketing `EUR 1,078` depending on variance retransformation—all inside bands)
- **decision_reproduces:** `yes` (`Plan P2-Standard`, Band Profile `(1, 1, 1)`)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (every answer-changing or band-escaping fork across 34 tested forks is ruled out by a verbatim quoted Charter rule or an archive data check recomputed in code)
- **giveaways:** `none` (verified across all 12 input files; `Band_1` capex EUR 1,450.0M matches the Charter Section 1.1 baseline capital programme used for scale-invariant NACE demand shares, and both Band 1 and Band 2 share identical 2027–2032 annual phasing weights; no input file reveals the authorization or any decisive benchmark figure)
- **gates_A_to_E:** `A: PASS | B: PASS | C: PASS | D: PASS | E: PASS`
- **rule_8_zero_template_closeout:** `PASS` (no `F1`/`F2`/`F3` closed-archive checklists, no "drop-one lattice", no "Cartesian method grid", no "0/N flips"; composite structural ratios `7.9x` and `9.4x` are domain sums of the three archive residual diagnostics `0.0078 + 0.0060 + 0.0197 = 0.0335` vs `0.2635` and `0.3138`)

---

## Step 0: Pre-Flight

1. **Answer present:** PASS. Final Recommendation, Supplementary Questions, Step-by-Step Solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 Valid Routes + 2 Tempting Wrong Approaches) are all populated with concrete computed figures.
2. **Inputs belong to this task:** PASS. All 12 shipped input files match the Rijn-Schie Metropolitan Spatial Planning Authority (RSMSA) Deltalijn 2027–2032 domain, entities, geographic identifiers, and 31 December 2025 cutoff (`sale_date <= 2025-12-23`, `published_date <= 2025-12-15`, `release_date <= 2025-11-06`, `last_inspection_date <= 2025-12-05`, `reporting_cutoff = 2025-11-30`).

---

## Part A: Independent Derivation and Correctness Verification

All figures were derived from raw input files in `/tmp/holistic-ag_task4-determinism-672q3scu/work/` via `python3 -I` before comparison with the author's answer blocks.

### A.1 Deciding Figures & Completeness

| Item | Prompt / Charter Basis | Recomputed Value (SE) | Author Value (Band) | Status |
|---|---|---|---|---|
| Main Authorization | Charter §§1.2–1.3 ordered triple `(Mode, LVC, Fin)` | **Plan P2-Standard** `(1, 1, 1)` | **Plan P2-Standard** `(1, 1, 1)` | Exact match |
| Step 1a: 2030 Core-to-Outer Commuting Gain | Charter §2.1: 22 core hubs -> 6 Outer Polder wards, peak rail/transit, k/day | **46.58k** (obs base) / **46.55k** (mod base) (SE `0.33k`) | **46.58k** (`39.24 to 50.80k`) | Exact match (Band 1: `35.0–58.0k`) |
| Step 1b: Metro Daily Travel-Time Savings | Charter §2.2: all 48 hubs & 30 wards, weekday peak, k hrs/day | **9.559k** (mod & obs) (SE `0.063k`) | **9.559k** (`9.239 to 10.113k`) | Exact match |
| Step 2a: Dedicated Office TOD Uplift | Charter §3.1 + Zoning JSON: `-0.6 -> +0.9`, `100*(E[post]/E[pre]-1)` % | **222.66%** -> **222.7%** (SE `2.94%`) | **222.7%** (`215.8 to 231.6%`) | Exact match (Band 1: `190.0–260.0%`) |
| Step 2b: Dedicated Residential Hub Land Value | Charter §3.2 + Zoning JSON: arithmetic E[V] at `(1.15, 0.10, 0.15)` EUR/sqm | **EUR 1,035.53** -> **EUR 1,036** (SE `EUR 7.5`) | **EUR 1,036** (`EUR 998 to 1,098`) | Exact match |
| Step 3a: Deltalijn Type-I Regional GVA Multiplier | Charter §4.1: `(v' (I - A_reg)^-1 d) / (v' d)` EUR/EUR | **1.4881** -> **1.488** (boot SE `0.0247`) | **1.488** (`1.443 to 1.533`) | Exact match (Band 1: `1.26–1.59`) |
| Step 3b: Programme-Weighted Local Retention | Charter §4.2: `100 * sum(w_k * r_k)` % | **28.78%** (boot SE `2.70%`) | **28.78%** (`22.51 to 35.14%`) | Exact match |

### A.2 Internal Consistency, Intermediate Parameters, Shortcuts, Valid Routes, and Wrong Approaches

- **Combine & Phasing Totals:** Direct Capex = `EUR 1,450.0M` (`55%` grant = `EUR 797.5M`, regional-municipal share = `EUR 652.5M`); annual spend `[130.5, 232.0, 333.5, 348.0, 261.0, 145.0]` matches `1,450.0 * [0.09, 0.16, 0.23, 0.24, 0.18, 0.10]` exactly; Direct GVA = `EUR 439.35M` (`439.4M`), Total Type-I GVA = `EUR 653.78M` (`653.8M`); Indicative Office LVC inflows = `48.5 ha * 10,000 * 0.22 * (EUR 1,133.94 - EUR 351.44)/sqm = EUR 83.49M` (`EUR 83.5M`). Statutory margins (`11.42k/day`, `32.7 pp`, `0.102`) match identically.
- **Step 1 Intermediate & Hurried Claims:** 48 hubs (22 `CORE_RDH`), 30 wards (6 `OUTER_POLDER_BRANCH`), 1,440 pairs, 461,443 weekday commuters (core 61.52%), 2025 core-to-outer = 12,382 (`12.38k`). LogNormal GH-20 recovers `mu = -2.593999` (`-2.5940`), `sigma = 1.464294` (`1.4643`), `cslp = +0.0078`, `dLL = 7,405.2 nats` over 8-basis cubic-spline PPML (5 quantile interior knots at `[15, 30, 50, 70, 85]%`: `R^2 = 0.9413`, `65.74k`, `8.076k`, `cslp = -0.1338`). Tanner-Gamma PPML reproduces `66.00k` and `8.174k`; Exponential PPML reproduces `78.18k` and `5.804k`.
- **Step 2 Intermediate & Hurried Claims:** 20,000 auctions (5,258 Office, 5,744 Logistics, 8,998 Residential), 642 pre-2021 `EUR_PER_ARE` records (all in 2020; converted area `3,170.54 ha` matches capacity report `3,170.5 ha`). 15-param CB-Normal MLE reproduces `bO_acc = 0.7809`, Residential `(6.6045, 0.1452, 0.1611, 0.3964, 0.4373)`, and latent Office cross-sector leakage `0.00602` (`0.0060`). Stratified linear OLS reproduces `154.947%` (`154.9%`) and `EUR 1,433.8` (`EUR 1,434`). All-5 + `log_access_index^2` OLS reproduces `136.27%` (`136.3%`), `EUR 1,531.3` (`EUR 1,531`), `t_freight = 13.4`, `t_park = 13.0`, and mean cross-sector leakage `0.0684`.
- **Step 3 Intermediate & Hurried Claims:** 23,043 raw rows -> 3,843 `PROVISIONAL` dropped -> 19,200 balanced `DEFINITIVE` (`48 x 50 x 8`), Zuid-Holland FTE share `22.00%` (`1,815.0k / 8,250.0k`). Gaussian Leontief precision MLE reproduces tradable RPCs `18.35%–38.58%` (`18.4 to 38.6%`), local RPCs `79.13%–94.05%` (`79.1 to 94.1%`), and shock RMS correlation `0.0197`. SLQ reproduces `3.2390` (`3.239`) and `98.88%`; FLQ (`delta=0.25`) reproduces `2.5453` (`2.545`), `85.57%`, and `RMS = 0.0973`; Eq-by-Eq OLS (excl. diagonal) reproduces `1.9867` (`1.987`), `56.99%`, and `RMS = 0.0613`.
- **Alternatives Box Valid Routes (all 6 run in code):**
  1. 4-class Latent-Class logit: recomputed `46.73k` (obs; `46.77k` mod) and `9.580k` (mod; `9.587k` obs), identical across 3 seeds (`42, 101, 2025`) -> **Exact match**, inside Step 1 bands, Plan P2-Standard.
  2. Gamma mixed-logit: recomputed `41.56k` (obs) and `9.937k` (mod) at 25-pt midpoint quantiles (`41.73k`/`9.924k` at exact GL-60) -> **Reproduces**, inside Step 1 bands, Plan P2-Standard.
  3. Correlated trivariate-Normal CB-MLE (18p): recomputed `225.71%` (`225.7%`) and `EUR 1,025.0` (`EUR 1,025`) (`rho = (+0.009, -0.069, -0.009)`, `dLL = +2.79`) -> **Exact match**, inside Step 2 bands, Plan P2-Standard.
  4. Dahl (2002) deg-2 multinomial selection: recomputed `218.98%` (`219.0%`) and `EUR 1,072.2–1,083.2` (`[p_a, p_b, (1-p_w)^2]` raw/smear/total-var), `219.93%` and `EUR 1,075.8–1,079.9` (full bivariate deg-2 with high-`p` variance), `220.63%` and `EUR 1,050.0–1,073.1` (`(1-p_w, (1-p_w)^2)`) -> **Reproduces**, inside Step 2 bands, Plan P2-Standard.
  5. Off-diagonal shock decorrelation GMM: recomputed `1.48749` (`1.487`) and `28.8253%` (`28.83%`) -> **Exact match**, inside Step 3 bands, Plan P2-Standard.
  6. Quarter-demeaned first-differenced Leontief MLE: recomputed `1.4697` (`1.470`) and `28.22%` (vs `28.21%`) -> **Reproduces**, inside Step 3 bands, Plan P2-Standard.
- **Alternatives Box Wrong Approaches (both run in code):**
  1. 8-basis Cubic-Spline PPML (`65.74k`, `8.076k`, B2) + All-5 quadratic OLS (`136.3%`, `EUR 1,531`, B0) + Eq-by-Eq OLS (`1.987`, `56.99%`, B2) -> authorizes `Plan P3-0-2`; composite diagnostic sum `0.1338 + 0.0684 + 0.0613 = 0.2635` (`7.87x -> 7.9x` structural `0.0335`). **Exact match, pins verified.**
  2. Tanner-Gamma PPML (`66.00k`, B2) + Stratified linear OLS (`154.9%`, `EUR 1,434`, B0) + FLQ `delta=0.25` (`2.545`, `85.57%`, B2) -> authorizes `Plan P3-0-2`; composite diagnostic sum `0.1481 + 0.0684 + 0.0973 = 0.3138` (`9.37x -> 9.4x` structural `0.0335`). **Exact match, pins verified.**

---

## Part B: Determinism Audit & Complete Fork Table (34 Forks Run in Code)

### B.1 Step 1 (Mobility) Forks & Rivals

| # | Fork / Alternative | Source | Computed Figure(s) | Leaves Band? | Call Flips? | Pin / Refutation |
|---|---|---|---|---|---|---|
| 1 | LogNormal GH-40 / GH-60 / QMC-200 / QMC-1000 | Choice point | `46.55–46.58k`, `9.559–9.561k` | No | No (`B1`) | Inside bands (`39.24–50.80k`, `9.239–10.113k`) |
| 2 | LogNormal MC-500 across 3 seeds (`42, 101, 2025`) | Reproducibility | `45.54–48.05k`, `9.452–9.634k` | No | No (`B1`) | Inside bands across all 3 seeds |
| 3 | Model baseline (`N_hat30 - N_hat25`) vs Observed baseline (`N_hat30 - N_obs25`) | Choice point | `46.55k` vs `46.58k`; `9.559k` vs `9.559k` | No | No (`B1`) | Identical to 0.03k; inside bands |
| 4 | Gamma mixed-logit (GL-60, QMC-20/25/40/200) | Box valid #2 | `40.77–41.73k`, `9.440–9.942k` | No | No (`B1`) | Inside bands (`LL = -1,382,181`) |
| 5 | Weibull mixed-logit (GL-40/60, QMC-200) | Choice point | `41.88–42.52k`, `9.412–9.896k` | No | No (`B1`) | Inside bands (`LL = -1,382,029`) |
| 6 | Inverse-Gaussian mixed-logit (GL-40/60, QMC-200) | Choice point | `48.60–48.87k`, `9.404–9.566k` | No | No (`B1`) | Inside bands (`LL = -1,381,841`) |
| 7 | Latent Class logit `C=3, 4 (3 seeds), 5` | Box valid #1 + choice | `C=3: 47.02–47.09k`; `C=4: 46.73–46.77k`; `C=5: 46.93–46.94k`; Hrs `9.524–9.587k` | No | No (`B1`) | Inside bands; `C=4` identical across seeds `42, 101, 2025` |
| 8 | Latent Class logit `C=2` | Choice point | `51.76k (obs) / 52.27k (mod)`, `9.240k (obs) / 9.228k (mod)` | Yes (`>50.80k`) | No (`B1`) | **Data check:** rejected by BIC/LR vs `C=3/4` (`dLL = -708 nats`, `LR = 1,416`, `dBIC = +1,364`) |
| 9 | LogNormal + Euclidean distance `dist_km` / No ward FE | Choice point | `+dist: 45.93–45.98k, 9.562–9.569k`; `No FE: 47.94–48.48k, 9.902–10.115k` | No (`+dist`) | No (`B1`) | `dist_km` null (`dLL = +0.3`); No ward FE loses `26,805` nats |
| 10 | Core-to-Outer (22 hubs) vs All-48-hubs gain | Choice point | `46.58k` vs `48.23k` | No (`48.23k` in band) | No (`B1`) | **Stated pin:** Charter §2.1 ("strictly ... from the 22 Rotterdam-Delft-Haaglanden core employment hubs to the 6 Outer Polder Branch residential wards") |
| 11 | Metro-wide (48 hubs) vs Core-only (22 hubs) hours saved | Choice point | `9.559k` vs `9.186k` | Yes (`9.186 < 9.239`) | No | **Stated pin:** Charter §2.2 ("summed across all 48 metropolitan employment hubs and all 30 residential wards") |
| 12 | Off-peak road times calibration (`Toff -> T30` / `Toff+dT`) | Choice point | `56.06–58.00k` / `90.61k` | Yes | Yes (`B2` on `Toff+dT`) | **Stated pin + data:** Charter §2.1 ("excluding off-peak highway road times"); loses `57,206` nats (`R^2 = 0.6015`) |
| 13 | Nested Logit by `ward_zone` (linear & Tanner-Gamma, common & free `lambda`) | Strongest non-mixed rival | Linear: `70.5–72.4k`, `7.50–7.52k`; Tanner-Gamma free `lam`: `64.54–66.29k`, `8.63–8.69k` | Yes | Yes (`B2`) | **Data check:** loses `7,072` nats (Tanner-Gamma NL, `LL = -1,388,882`) to `18,510` nats (linear NL, `LL = -1,400,320`) vs Mixed Logit (`-1,381,810`); fails choice-set congestion residual slope (`-0.1339` to `-0.2463` vs `+0.0078`) |
| 14 | Flexible IIA PPML gravity (8-basis Cubic-Spline, Tanner-Gamma, Power, Exp) | Box wrong #1–2 + notes | `65.74k`, `66.00k`, `68.88k`, `78.18k`; Hrs `5.804–8.174k` | Yes | Yes (`B2`) | **Data check:** loses `7,405` to `25,291` nats vs Mixed Logit; fails choice-set congestion residual slope (`-0.1338` to `-0.2825` vs `+0.0078`) |
| 15 | Doubly-Constrained RAS (fixing 2030 ward totals at 2025 `N_j`) | Choice point | `17.46k (obs) / 20.13k (mod)`, `AllGain = 0.00k`, Hrs `5.406k` | Yes | Yes (`B0`) | **Definition + data:** forces zero total Outer Polder growth (`AllGain = 0.00k`), contradicting growth-corridor forecasting; 2025 base identical to IIA PPML (`cslp = -0.1481`) |

### B.2 Step 2 (Station-Precinct Land Value) Forks & Rivals

| # | Fork / Alternative | Source | Computed Figure(s) | Leaves Band? | Call Flips? | Pin / Refutation |
|---|---|---|---|---|---|---|
| 16 | Pre-2021 `EUR_PER_ARE`: converted vs dropped vs unconverted | Choice point | Conv: `222.7%`, `1,036`; Drop (`n=19,358`): `222.7%`, `1,035`; Unconv: `387.3%`, `1,082` | Unconv only | Unconv (`B2`) | **Stated pin:** Charter §3.3 ("reported EUR per are divided by 100"); converted total area `3,170.54 ha` matches Capacity Report `3,170.5 ha` |
| 17 | Exact `%` uplift vs log-points (`150 * beta_O`) | Choice point | `222.7%` vs `117.1%` | Yes | Yes (`B0`) | **Stated pin:** Charter §3.1 (`100 times (expected post-rail value divided by expected pre-rail value minus 1)`) |
| 18 | Arithmetic expectation vs geometric median (Res hub) | Choice point | `EUR 1,036` vs `EUR 941` | Yes | No | **Stated pin:** Charter §3.2 ("arithmetic expected equilibrium land value in EUR per square meter (not the geometric median)") |
| 19 | Correlated Trivariate-Normal CB-MLE (18p) | Box valid #3 | `225.7%`, `EUR 1,025` | No | No (`B1`) | Inside bands (`215.8–231.6%`, `998–1,098`) |
| 20 | CB-Student-t (`df=10`, `df=free`) & CB-Logistic (exact MGF) | Choice point | `t(10): 222.0%, 1,045`; `t(free): 222.7%, 1,036`; `Logis: 221.8%, 1,051` | No | No (`B1`) | Inside bands; `t(free)` converges to Gaussian (`nu -> inf`) |
| 21 | CB-Normal 18p WITH `log(parcel_area_sqm)` in all 3 sectors | Brief fork | `222.71%`, `EUR 1,035.4` (overall/Res mean/Res med all `1,035.4–1,035.5`) | No | No (`B1`) | `log(area)` completely null (`dLL = +1.67` for 3 df; OLS `t = +0.05, +0.68, -0.47`); inside bands |
| 22 | Area-weighted 15p CB-Normal MLE (weighted by `parcel_area_sqm`) | Brief fork | `224.94%`, `EUR 1,041.6` | No | No (`B1`) | Inside bands |
| 23 | CB-Normal + District FEs / Quarter FEs / Both / `notary_memo` FEs | Choice point | `222.6–223.2%`, `EUR 1,035.1–1,035.4` | No | No (`B1`) | FEs insignificant (`F = 0.78–1.65`); inside bands |
| 24 | Lee (1983) IMR — without & WITH `log(parcel_area_sqm)` in Stage-1 MNL (and +area S2) | Brief fork | `228.35–228.49%`, `EUR 1,058.9–1,059.0` (corr var) / `1,024.5–1,024.7` (raw var) | No | No (`B1`) | All variants inside bands |
| 25 | Dahl (2002) deg-2 — without & WITH `log(parcel_area_sqm)` in Stage-1 MNL (+area S2, univariate & bivariate) | Box valid #4 + brief fork | `218.87–220.94%`, `EUR 1,032.3–1,092.6` (raw/smear/hiP/var-extrap) | No | No (`B1`) | All variants inside bands |
| 26 | Dahl (2002) deg-3 — without & WITH `log(parcel_area_sqm)` in Stage-1 MNL | Brief fork + strongest semiparametric rival | Office: `229.30–229.49%` (in band); Res (uncond var/smear extrap `p_R->1`): `EUR 1,007.2–1,015.9` (in band); Res (naive pooled resid var/smear): `EUR 992.1–994.9` | Naive pooled var only (`EUR 3–6` below `998`) | No (`B1`) | **Data check + §3.2:** `resid^2` on `1 - p_R` shows massive truncation heteroskedasticity (`t = -12.37`; `sd` rises `0.293 -> 0.415` as `p_R -> 1`), so pooled conditional variance understates Charter §3.2 unconditional E[V]; restoring `p_R -> 1` variance/smearing yields `EUR 1,007–1,016` inside band |
| 27 | Dubin-McFadden (1984) & BFG (2007) multinomial selection | Choice point | `DM: 221.1%, 1,068–1,084`; `BFG: 226.0%, 1,043–1,059` | No | No (`B1`) | All inside bands |
| 28 | Unadjusted Hedonic OLS (Stratified linear, All-5 linear, All-5+`acc^2`, Full quadratic) | Box wrong #1–2 + notes | `154.9% / 1,434`, `145.4% / 1,502`, `136.3% / 1,531`, `105.7% / 1,550` | Yes | Yes (`B0`) | **Data check + §3.1–3.2:** observed Office prices suffer severe cross-sector exclusion leakage (`t_freight = 13.4`, `t_park = 13.0`, mean `0.0684` vs `0.0060` in CB-MLE), proving upper-envelope truncation bias |

### B.3 Step 3 (Regional Input-Output) Forks & Rivals

| # | Fork / Alternative | Source | Computed Figure(s) | Leaves Band? | Call Flips? | Pin / Refutation |
|---|---|---|---|---|---|---|
| 29 | CBS vintage: `DEFINITIVE` vs `PROVISIONAL` (where avail) vs unfiltered average | Choice point | Def: `1.488`, `28.78%`; Prov/Unfilt: `1.489`, `28.97–29.11%` | No | No (`B1`) | **Stated pin:** Charter §4.3 ("strictly the latest definitive release vintage ... excluding superseded provisional estimates"); all variants inside bands anyway |
| 30 | Type-I GVA multiplier vs Output multiplier vs wrong `v = 1 - colSum(A_reg)` | Choice point | GVA: `1.488`; Output: `1.431`; Wrong `v`: `1.371` | Yes (`<1.443`) | No (`B1`) | **Stated pin:** Charter §4.1 exact formula `(v' (I - A_reg)^-1 d)/(v' d)` using Excel `VA_SHARE` (`v_nat`); `1 - colSum(A_reg)` misclassifies imports as value added |
| 31 | Demand-weighted vs unweighted local supply retention | Choice point | `28.78%` vs `55.52%` | Yes | No | **Stated pin:** Charter §4.2 ("weighted strictly by the Deltalijn direct capital demand shares") |
| 32 | Structural estimators: Unbounded `r`, Decorrelation GMM (`corr^2`/`cov^2`), Student-t QML (`df=5, 10, free`), Macro-index reg, Quarter-demeaned FD, FD + Macro-diff reg | Box valid #5–6 + choice | MultGVA `1.465–1.491`, RetW `28.06–28.99%` (Subzone bootstrap 95% CI: `1.447–1.531`, `23.54–34.45%`) | No | No (`B1`) | 100% of structural row-scaled estimators with macro-cycle removal land strictly inside both bands (`1.443–1.533`, `22.51–35.14%`) |
| 33 | Column-scaled `A_reg = A_nat @ diag(r)` MLE | Choice point | `1.2925`, `27.22%`, `RMS = 0.0225` | Mult only (`<1.443`) | No (`B1`) | **Standard I-O convention + Excel + data:** `NACE_Tech_Matrix_A` R3 pins rows = supplying sectors, and Charter §4.2 specifies RPCs (row multipliers `diag(r) A_nat`); row-scaled beats col-scaled by `2*dLL = +7.66` and avoids degenerate `r_Energy = 2.9%` |
| 34 | Omitting macro-cycle removal (`Raw FD`, `Subzone FE only`, `Raw levels`) AND Non-survey LQ (`SLQ`, `FLQ d=0.20–0.35`, `CILQ`) / Eq-by-Eq OLS | Box wrong #1–2 + choice | No-macro: `1.920–2.089` (`RMS 0.033–0.037`); SLQ `3.239` (`0.118`); FLQ `2.200–2.717` (`0.086–0.103`); Eq-OLS `1.907–1.987` (`0.056–0.061`, `r_local > 1.29–1.77`) | Yes | Yes (`B2`) | **Data check + shipped macro series:** `nl_macro_business_cycle_index.tsv` correlates `r = 0.928–0.974` with sector quarter means (`16.63%` of subzone-demeaned variance, `F = 9.4`); LQs ignore cross-hauling (`RMS 4.4–6.0x` higher); Eq-OLS omits simultaneous Jacobian (`RMS 3.1x` higher, unphysical `r > 1`) |

---

### B.4 Prompt-Instruction Replay (Gate E & Part B.6), Margin (Part B.7), Seeds (Part B.9), and Data Anomalies (Part B.10)

- **Prompt-Instruction Replay:** Every sentence in `prompt.txt` ("Which 2027-2032 Deltalijn corridor phasing and station-precinct zoning plan should the Rijn-Schie metropolitan board authorize?", "forecast the 2030 Outer Polder Branch daily commuting gain and metropolitan daily travel-time savings", "estimate dedicated commercial-office land-value uplift alongside residential station-hub land values", "Size the metropolitan Type-I gross value added multiplier and local supply retention in a workbook paired with a CSV phasing schedule", "Summarize the recommended plan and its spatial tradeoffs in a short slide deck for the budget review") maps 1-to-1 onto Charter Sections 1–5 and is obeyed literally by the author's solution. Every distinctive term in `FINAL_RECOMMENDATION` (`Plan P2-Standard`, `Core Rail + Outer Express BRT Feeder`, `Standard Commercial-Anchor TOD Land-Value Capture`, `6-Year Standard National Co-Financing`) appears verbatim in `rsmsa_deltalijn_spatial_planning_framework.pdf`. Zero departures.
- **Margins & Estimation Uncertainty:**
  - Step 1: `46.58k` (SE `0.33k`) vs `[35.0k, 58.0k)` -> `11.42k` below upper line (`34.5 SE`) and `11.58k` above lower line (`35.0 SE`). Cross-family spread across all valid mixed-logit specifications (`Gamma 41.03k` to `InvGauss 48.87k`) is `7.84k` (top-LL models LogNormal/LC-3,4,5/InvGauss spread is only `2.02k`); zero variant comes within `6.0k` of either statutory boundary. *(Minor improve note: `2 * 7.84k = 15.68k > 11.42k` across the widest parametric tail families, though zero crossing occurs.)*
  - Step 2: `222.7%` (SE `2.94%`) vs `[190.0%, 260.0%)` -> `32.7 pp` above lower line (`11.1 SE`) and `37.3 pp` below upper line (`12.7 SE`); spread across all selection models (`218.9%–229.7%`) is `10.8 pp` (`2x = 21.6 pp < 32.7 pp`).
  - Step 3: `1.488` (subzone-bootstrap SE `0.0247`, 95% CI `[1.447, 1.531]`) vs `[1.26, 1.59)` -> `0.102` below upper line (`4.1 SE`) and `0.228` above lower line (`9.2 SE`); spread across all row-scaled structural estimators (`1.465–1.491`) is `0.026` (`2x = 0.052 < 0.102`).
- **Reproducibility / Seeds:** Primary golden path is 100% deterministic (20-node Gauss-Hermite quadrature, analytical 15p Normal CB-MLE, closed-form sample covariance + Gaussian precision MLE; zero random steps). All tested stochastic rivals (MC-500 LogNormal and 4-class Latent Class across seeds `42, 101, 2025`) preserve both `Plan P2-Standard` and every graded band.
- **Data Anomalies:** Every Layer-1 data issue—642 pre-2021 `EUR_PER_ARE` records, semicolon/comma European CSV formatting, 3,843 superseded `PROVISIONAL` CBS rows, off-peak road travel times, and 2 recreational/heritage distractors—has an explicit governing rule in `rsmsa_deltalijn_spatial_planning_framework.pdf` (`§§1.4, 2.1, 3.3, 4.3`) and reconciles cleanly against `rsmsa_corridor_capacity_report.pdf`. Zero missing values, zero duplicate primary keys, zero post-cutoff dates.

---

## Fix

- **Where:** `none` (Disposition: **APPROVE**; zero required prompt, input-pack, or answer-block changes).
- **Optional non-blocking note (`improve`):** Under Step 2b (Dedicated Residential station-hub land value, current band `EUR 998 to EUR 1,098`), while every parametric competing-bid MLE, Lee (1983), BFG (2007), Dubin-McFadden (1984), Dahl (2002) deg-2, and truncation-variance-extrapolated Dahl (2002) deg-3 (`EUR 1,007–1,016`) land strictly inside `EUR 998–1,098`, a solver running Dahl (2002) deg-3 with unadjusted pooled residual variance / Duan smearing lands at `EUR 992–995` (refuted by `t = -12.37` truncation heteroskedasticity). Because unadjusted OLS sits far away at `EUR 1,434–1,531`, the author could optionally widen the Step 2b lower edge slightly (e.g., to `EUR 990`) if desired, though no change is required for determinism.
