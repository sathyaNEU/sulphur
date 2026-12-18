# Determinism Audit Report — `task33` (Holistic Audit v6, Pre-Platform Determinism Pass 6)

## Audit Metadata & Verdict Summary

- **Mode:** Holistic Audit v6 (`determinism` mode: Step 0, Part A, Part B, plus Gates A–E; no model runs yet)
- **Workspace:** `/tmp/holistic-task33-determinism-5lq_fnkf` (`13` input files under `inputs/`, isolated execution via `python3 -I`)
- **Manifest MD5s:**
  - `prompt.txt`: `c639a64dc0b62f7e7fb19613c91464da`
  - `target.zip`: `760ff60a137d0042b47015af20a99a79`
  - `submission.md`: `78ea6bf34423c95716458d6e5679ba72`
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `FIX_NOW` *(strictly `submission.md` prose/diagnostic precision polish only — **ZERO** changes needed to `prompt.txt` or `target.zip`)*
- **Correctness (`Part A` / Gate A):** `pass` (all 10 regional statutory compliance metrics, all 10 PASS/FAIL calls, the conditional FY2027 accreditation recommendation, all 6 valid routes, and all wrong-approach regional figures reproduce; 3 minor intermediate/diagnostic wording-and-metric items in `submission.md` flagged under `MUST FIX` per Rule 6 / Part A.6)
- **Determinism (`Part B` / Gates B–E):** `pinned`
- **`unpinned_forks`:** `0` (22+ semantic forks and rivals executed in code; 0 call flips across all defensible methods and strongest rivals; 1 low-information marginal variant refuted at $z = +7.47$ by empirical adjacent-block lag-1 autocovariance)
- **`giveaways`:** `0` (verified across all 13 input files including full DOCX XML and tables)
- **Rule 8 (Zero template closeout / hygiene):** `PASS` (zero `F1`/`F2`/`F3`, drop-one lattice, Cartesian method grid, `0/N` flips, or internal code tags in answer blocks)

---

## Step 0: Pre-flight

1. **Answer present:** **PASS.** Final Recommendation, Supplementary Answers (with all 3 deliverable descriptions, all 10 regional metrics, statutory bands, and PASS/FAIL calls), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes + 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task:** **PASS.** All 13 input files in `inputs/` match Vest-Midt Airshed Monitoring Cooperative (`VMAMC`), 2024–2026 operating records, the 24 active + 2 retired stations (`STN-BRY`, `STN-KVA`), the 4 airshed districts (`Vest-Kyst`, `Fjord-Indre`, `Midt-Dal`, `Nord-Trondelag`), and the 3 regional service depots (`Bergen-Vest`, `Trondheim-Midt`, `Sogn-Indre`).

---

## Part A: Solution Correctness (Gate A)

### 1. Committed Deciding Figures — Independent Derivation vs Author Answer

Every figure was independently derived in Python (`work/p1_derive_and_forks.py`, `work/p1_exact_repro.py`, `work/p2_derive_and_forks.py`, `work/p1_p2_precision_check.py`, `work/p3_derive_and_rivals.py`, `work/p3_deep_check.py`) directly from `inputs/` before comparing with the author's written blocks.

| # | Regional Statutory Gate | Statutory Standard | Derived Value (Method) | Author Value | Author Band | Gate Call | Status |
|---|---|---|---|---|---|---|---|
| 1 | Vest-Kyst NO2 exceedances (> 200.0 ug/m^3) | <= 18.0 h/yr | **7.83 h/yr** (47 / 6 active stns) | 7.83 h/yr | 6.37–8.13 | PASS | Exact match |
| 2 | Midt-Dal NO2 valid calendar capture (8,760 h) | >= 90.0% | **96.27%** (96.2747%) | 96.27% | 93.38–99.17% | PASS | Exact match |
| 3 | Nord-Trondelag NO2 exceedances (> 200.0 ug/m^3) | <= 18.0 h/yr | **22.17 h/yr** (all-24 firmware fit: 133/6) / **22.33 h/yr** (16-decay only: 134/6) | 22.17 h/yr | 21.50–22.84 | FAIL | Exact match (`22.33` also in band) |
| 4 | Bergen-Vest 2027 O3 depot QA cost | <= NOK 1.50 M/yr | **NOK 11.46 M/yr** (11.4591M: 508 auto + 24 faults, 7,022.3h SLA) | NOK 11.46 M/yr | 11.11–11.81 | FAIL | Exact match |
| 5 | Trondheim-Midt 2027 O3 depot QA cost | <= NOK 1.50 M/yr | **NOK 11.97 M/yr** (11.9665M: 567 auto + 24 faults, 7,274.5h SLA) | NOK 11.97 M/yr | 11.60–12.33 | FAIL | Exact match |
| 6 | Sogn-Indre 2027 O3 depot QA cost | <= NOK 1.50 M/yr | **NOK 0.36 M/yr** (0.3641M at 0.0551/0.0449, 135 auto) / **0.37 M/yr** (0.3665M exact OLS, 136 auto) | NOK 0.36 M/yr | 0.35–0.38 | PASS | Exact match (`0.37` also in band) |
| 7 | Fjord-Indre daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 d/yr | **19.63 d/yr** (Kalman AR(1) + WLS $g_3$ + Pearson III) | 19.63 d/yr | 16.59–21.24 | FAIL | Exact match |
| 8 | Midt-Dal daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 d/yr | **16.45 d/yr** | 16.45 d/yr | 13.15–19.71 | FAIL | Exact match |
| 9 | Vest-Kyst daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 d/yr | **8.64 d/yr** (8.61–8.64 across rounding) | 8.63 d/yr | 7.69–11.06 | PASS | Match (0.01 rounding) |
| 10 | Nord-Trondelag daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 d/yr | **6.20 d/yr** | 6.20 d/yr | 5.90–7.72 | PASS | Exact match |

- **Main Recommendation:** Conditional FY2027 automated telemetry accreditation certifying the **5 passing gates** (Vest-Kyst NO2, Midt-Dal NO2 capture, Sogn-Indre O3 depot, Vest-Kyst PM2.5, Nord-Trondelag PM2.5) and mandating corrective remediation on the **5 failing gates** (Nord-Trondelag NO2, Bergen-Vest and Trondheim-Midt O3 depots, Fjord-Indre and Midt-Dal PM2.5), rejecting unconditional network-wide accreditation. **EXACT MATCH.**
- **Completeness & Consistency across blocks:** Every figure agrees verbatim across Final Recommendation, Supplementary Answers, Step-by-Step, and Combine. Conformed CSV row count `82` = `10` regional gates + `24 × 3` station-pillar rows. All stated statutory margins (`>= 4.17 h/yr`, `6.27 pct pts`, `NOK 1.14–10.47 M/yr`, `3.37–7.63 d/yr`) and raw flip counts (`3 + 2 + 2 = 7 of 10 gates`) check out identically.

### 2. Verification of Intermediate Counts, Parameters, Valid Routes & Wrong Approaches

- **Pillar 1 (NO2):**
  - 24 active stations (excluding `STN-BRY` decommissioned `2025-07-31` and `STN-KVA` decommissioned `2025-11-30`), 26 bench FTIR reassays (`gas_cylinder_metrology_ledger_2024_2026.tsv`), nominal `400.0 ug/m^3`.
  - Exponential OLS decay rates (through origin, 365-day yr): `GB-2025-07: k = 0.337594/yr` (`0.3376`), `GB-2025-11: k = 0.419193/yr` (`0.4192`); passivated lots flat (`GB-2024-02: 0.0024`, `GB-2025-01: 0.0002`, `GB-2025-04: 0.0014`, `GB-2026-01: 0.0056`). **EXACT MATCH.**
  - Physical custody (`check_utc >= logged_utc`, zero collisions, minimum swap-to-span gap `8.09 h`, zero swap-chain breaks): **1,258** stale logger strings in **2026** (plus 15 in late 2025 = **1,273** across 2024–2026). *(See `MUST FIX #1` to explicitly scope "in 2026".)*
  - Firmware classification: Of the 16 active stations exposed to decaying batches (`GB-2025-07`, `GB-2025-11`), 6 are unambiguously `AUTO_SPAN` (`STN-ASK`, `STN-LAK`, `STN-OSV`, `STN-OYG`, `STN-REN`, `STN-SOT`, mean `as_found_span_pct` `+43.3%` to `+58.8%`) and 10 are `CHECK_ONLY` (`STN-FAN`, `STN-GAU`, `STN-LAD`, `STN-LEV`, `STN-MAL`, `STN-MEL`, `STN-OPP`, `STN-ORK`, `STN-STJ`, `STN-SUN`). Among the 8 passivated-only stations, empirical span/audit MSE classifies 4 as `AUTO_SPAN` (`STN-ARD`, `STN-NOR`, `STN-STE`, `STN-VER`) and 4 as `CHECK_ONLY` (`STN-FLA`, `STN-FOR`, `STN-SOG`, `STN-VOS`). Classifying all 24 active stations (10 `AUTO_SPAN`, 14 `CHECK_ONLY`) reproduces exact Nord-Trondelag `22.17 h/yr` (nudging `STN-STE 2026-01-09T19:00Z` from `200.03` to `199.98 ug/m^3` under OLS `k = +0.000231/yr`, while median `k = -0.000054/yr` leaves it at `22.33 h/yr`), whereas scaling only the 6 decaying `AUTO_SPAN` stations gives `22.33 h/yr` (still well inside `21.50–22.84 h/yr`). Portable-reference closure RMS `2.79% vs 22.81% raw and 27.61%` reproduces to the hundredth on the 143 non-fault-audit 2026 portable-reference visits (95 valid `NO2_PORTABLE_REF_AUDIT` + 48 `NO2_CYLINDER_SWAP`, excluding hardware-fault audit `WO-2026-03738`) with integer-day age (`3.05% / 22.76% / 27.72%` on all 144 visits; `1.88% / 24.89% / 30.05%` on the 96 `NO2_PORTABLE_REF_AUDIT` rows alone, `1.12%` excluding `WO-2026-03738`). *(See `MUST FIX #2` per Rule 6.)*
  - Valid Route 1 (linear decay): `6.67 h/yr`, `96.14%`, `22.17 h/yr` — **EXACT MATCH.**
  - Valid Route 2 (robust median decay / mid-bracket age): `7.83`, `96.27%`, `22.33` (median) and `7.83`, `96.27%`, `22.17` (mid-bracket) — **EXACT MATCH.**
  - Wrong Approach 1 (raw span flags): `84.50 h/yr`, `25.38%`, `14.17 h/yr` — **EXACT MATCH.**
  - Wrong Approach 2 (uniform deflation with reconciled brackets): `14.33 h/yr` on Nord-Trondelag — **EXACT MATCH.**

- **Pillar 2 (O3):**
  - 24 active stations from commissioning date through `2026-12-31` (`25,925` station-days, zero calendar gaps, `569` missing `mda8_o3_ugm3` days with exact zero baseline shift).
  - Unflagged 2024–2025 EWMA transition regression: `lam_m = 0.055050` (`|xm| >= 1`, rounds to `0.0551`; `0.055048` unfiltered), `lam_v = 0.044878` (unfiltered, rounds to `0.0449`; `0.044991` for `sd > 3.5`). Internal variance `v` is unfloored while `sd_use = max(3.5, sqrt(v))`, proven directly by `0 / 25,925` legacy `3.10` replay alert mismatches (`max|dm| = 0.079`) and 14 missing-day historian rows printing raw `o3_ref_sd = 3.1..3.4 < 3.5` (flooring internal `v` produces 8 legacy alert mismatches and `max|dm| = 2.19`).
  - Flagged-day baseline freeze across **all 151 historically flagged active station-days** (123 in 2024, 14 in 2025, 14 in 2026; 152 if retired stations included): `max|dm| = 0.0`, `RMS(dm) = 0.00000 ug/m^3` vs **`1.3997 -> 1.400 ug/m^3`** under non-frozen EWMA. **EXACT MATCH.**
  - 2026 ticket queues (`1.98` threshold, 2-day cooldown, `08:00 UTC` release) + 64 real 2026 `O3_UV_LAMP_FAULT`s (24 BGV, 24 TRD, 16 SOG) under 2-van FIFO with `station_id` ascending tie-breaking: `508` BGV (`NOK 11.46 M/yr`), `567` TRD (`NOK 11.97 M/yr`), `135` SOG (`NOK 0.36 M/yr` at `0.0551/0.0449`, or `136` / `NOK 0.37 M/yr` at exact OLS `0.055048/0.044991`). **EXACT MATCH.**
  - Valid Route 3 (median-ratio, 30-day warmup): `11.46`, `11.97`, `0.36` (at `|xm| >= 5`; `0.37` at `|xm| >= 2`) — **EXACT MATCH.**
  - Valid Route 4 (2025-only OLS / Huber): `11.46`, `11.92–11.97`, `0.37` — **EXACT MATCH.**
  - Wrong Approaches: Static baseline `0.23, 0.21, 0.22 M/yr` — **EXACT MATCH.** Recursive replay without 2-van queueing `1.28, 1.42 M/yr` — **EXACT MATCH.**

- **Pillar 3 (PM2.5):**
  - `7,067` valid primary cassettes across 24 active stations (contiguous, `7,043` zero-gap transitions), excluding `124` lab-voided cassettes (`42 VOID_TARING_FAIL`, `42 VOID_PUMP_FLOW`, `40 VOID_TORN_FILTER`: 122 active `COLOCATED_QA` + 2 retired `PRIMARY`) and retired legacy sites (`339` valid retired rows). **EXACT MATCH.**
  - Exact irregular-block AR(1) Kalman state-space MLE (numerically verified against full Cholesky covariance to `1.42e-14`): `Fjord-Indre phi = 0.100`, `Midt-Dal phi = 0.307`, `Vest-Kyst phi = 0.705`, `Nord-Trondelag phi = 0.768`. **EXACT MATCH.**
  - WLS third-cumulant inversion (`w = n_L / g2(L, phi)^1.5` across `L in {2,3,4,5,7}`): daily skewness `Fjord-Indre 3.643 (3.64)`, `Midt-Dal 2.563 (2.56)`, `Vest-Kyst 1.267 (1.26)`, `Nord-Trondelag 0.778 (0.78)`. **EXACT MATCH.**
  - Valid Route 5 (Shifted LogNormal / Shifted Inverse-Gaussian on Kalman cumulants): FI `17.37–18.38`, MD `14.25–15.42`, VK `8.26–8.52`, NT `6.21–6.23` — **EXACT MATCH.**
  - Valid Route 6 (WLS block-moments + Gamma-AR(1) simulation, seed 77): WLS+cov+Gamma-AR(1) at seed 77 gives FI `20.31–21.00`, MD `16.31–16.71`, VK `8.62–9.26`, NT `5.99–6.12` (Kalman+Gamma-AR(1) at seed 77 gives `19.37, 15.89, 8.33, 6.24`); all remain inside stated bands and preserve all 4 district calls across seeds `77, 101, 2027`.
  - Wrong Approaches: Raw cassette thresholding FI `3.77`, MD `4.05` — **EXACT MATCH.** AR(1)-Gaussian FI `11.44`, MD `6.05` — **EXACT MATCH.** i.i.d. Gamma (`pooled_yL_pearson3`) VK `27.20`, NT `28.55` — **EXACT MATCH.**
  - **Diagnostic Discrepancy (`MUST FIX #3`):** Step 3 (lines 123–124) and Alternatives Wrong Approach 2 (line 140) cite a multi-length variance and skewness closure RMS of **`0.102` vs `1.357`** (AR(1)-Gaussian). On the 20 `(district, exposure_days)` cells, no single consistent closure formula simultaneously produces `0.102` and `1.357`:
    - Standardized `(ve/s2 - g2, ske/sk - g3/g2^1.5)` gives **`0.102`** for AR(1)-P3, but **`0.469`** for AR(1)-Gaussian (normalized by `sk_hat`).
    - Unscaled combined `(rel_var, skew)` gives **`0.213` vs `0.878`** unweighted (`0.200` vs `0.924` `n_L`-weighted), because Fjord-Indre empirical block skewness at `L = 3,4,5,7` exhibits finite-sample downward bias of `-0.45` to `-0.53`, creating an algebraic floor `>= 0.157` across 40 cells (`>= 0.223` across 20 skewness cells).
    - Block skewness RMS alone gives **`0.281` vs `1.243`** unweighted (**`0.267` vs `1.303`** `n_L`-weighted); pooled-district skewness RMS gives **`0.082` vs `1.523`**; relative block-variance RMS alone gives **`0.105` vs `0.242`** for i.i.d. Gamma (plus `+15.6σ` Vest-Kyst and `+19.4σ` Nord-Trondelag adjacent-block lag-1 autocovariance failure under i.i.d. Gamma).
    - While the statistical refutation of AR(1)-Gaussian and i.i.d. Gamma is overwhelming under every metric, `0.102 vs 1.357` should be replaced in `submission.md` with an explicitly defined, directly self-reproducing closure pair.

---

## Part B: Determinism (Gates B, C, D, E)

### 1. Deciding Steps & Pinning Architecture
Three fully independent analytical pillars feed the 10-gate conditional accreditation call:
1. **Pillar 1 (NO2):** Reconciling physical bottle custody (`field_service_work_orders_2024_2026.ndjson`) + bench batch decay (`gas_cylinder_metrology_ledger_2024_2026.tsv`) + dual analyzer firmware modes (`AUTO_SPAN` vs `CHECK_ONLY`) via portable-reference audits.
2. **Pillar 2 (O3):** Recovering SCADA EWMA weights + verifying exact flagged-day baseline freeze across the 151 historical alerts + replaying the `1.98` threshold through finite 2-van FIFO depot queueing with 24-hour hardware-fault SLA penalties.
3. **Pillar 3 (PM2.5):** Jointly recovering daily persistence ($\phi$) via exact irregular-block AR(1) state-space likelihood and daily positive skewness via multi-length third-cumulant inversion, then integrating the daily tail above `25.0 ug/m^3`.

### 2. Semantic Fork & Rival Battery (22 Rows Executed in Code)

| # | Category (Rule 1) | Fork / Rival Tested in Code | Source | Computed Figures (Key Gates) | Leaves Band? | Call Flips? | Pin / Resolution | Class |
|---|---|---|---|---|---|---|---|---|
| 1 | Who counts | Include retired stations `STN-BRY`, `STN-KVA` | Choice point / Rule 4 | P1/P2: 0 rows in 2026 (denom change barred). P3: FI `19.37`, MD `16.45`, VK `8.59`, NT `6.20` | No (P3) | No | Manual Sec. 1 & Filing Notice: "excluding legacy sites decommissioned before 2026" | Stated |
| 2 | Population & window | P3: 2026-only cassettes vs 2024–2026 multi-year | Choice point | FI `19.36`, MD `14.67`, VK `10.48`, NT `6.02` | No | No | Manual Sec. 3.3: "using the valid multi-year gravimetric cassette archive" | Stated |
| 3 | Population & window | P2: Start O3 replay on `2026-01-01` vs station commissioning | Choice point | BGV `11.45M`, TRD `11.92M`, SOG `0.36M` | No | No | Manual Sec. 3.2: "from station commissioning through 2026-12-31" | Stated |
| 4 | Population & window | P2: EWMA regression on `2024–2026` or `2025-only` vs `2024–2025` | Box VR4 / choice point | BGV `11.46M`, TRD `11.97M`, SOG `0.37M` | No | No | Valid route; inside all bands | Note (invariant) |
| 5 | Comparison units | P1: Capture denom = non-missing hours vs `8,760` calendar hours | Choice point | MD capture `98.81%` vs `96.27%` | No | No | Manual Sec. 2 & 3.1: "8,760 scheduled calendar hours in 2026" | Stated |
| 6 | Comparison units | P3: Station-level estimation averaged per district vs district-pooled | Choice point | FI `18.19`, MD `15.87`, VK `8.45`, NT `6.21` | No | No | Valid route; inside all bands | Note (invariant) |
| 7 | Estimator & neighbour | P1: Linear-in-age (`6.67, 96.14%, 22.17`), Median exp (`7.83, 96.27%, 22.33`), Free-intercept exp (`7.50, 96.27%, 22.33`) | Box VR1–2 / choice point | All 3 gates inside bands | No | No | Valid routes; all keep 3/3 NO2 calls | Note (invariant) |
| 8 | Estimator & neighbour | P2: Median-ratio warm30 (`11.46, 11.97, 0.36–0.37`), Huber 24–25 / 25-only (`11.46, 11.97, 0.37`) | Box VR3–4 / choice point | All 3 depots inside bands | No | No | Valid routes; all keep 3/3 O3 calls | Note (invariant) |
| 9 | Estimator & neighbour | P3: Tail families on Kalman cumulants — Shifted LogNormal, Shifted Inv-Gaussian, Shifted Weibull | Box VR5 / choice point | FI `17.37–18.69`, MD `14.25–15.98`, VK `8.26–8.81`, NT `6.02–6.23` | No | No | Valid routes; all inside bands & 4/4 calls identical | Note (invariant) |
| 10 | Estimator & neighbour | P3: WLS block-moments + lag-1 cov + Gamma-AR(1) sim (seeds `77, 101, 2027`) | Box VR6 / Rule 3 | FI `20.31–21.00`, MD `16.31–16.74`, VK `8.62–9.26`, NT `5.83–6.12` | No (`w_cov>=2`; 5.83 at `w=1` s2027) | No | Valid route; holds all 4 calls across all 3 seeds | Note (invariant) |
| 11 | **Strongest Rival** | P3: Non-linear Gaussian-Copula AR(1) with Pearson-III / LogNormal marginals matching Kalman $(\mu, \sigma^2, \phi)$ + block skewness (and marginal-only SMM) | Judge strongest rival (Rule 2) | Match-$\phi$: FI `17.30–20.07`, MD `14.32–16.08`, VK `7.05–7.12`, NT `5.22–5.27`. SMM: FI `18.51–21.77`, MD `15.34–17.51`, VK `10.03–10.40`, NT `4.08–4.20` | Minor lower edge on VK (`7.05` vs `7.69`) & NT (`5.22` vs `5.90`) | **No (0/4 flips)** | Keeps exact 4-district call (FI/MD FAIL, VK/NT PASS) with wide margin (>= 4.88 d/yr on VK, >= 6.73 d/yr on NT); fair Part C rubric band easily admits `7.0` / `5.2` while excluding raw (`2.83`/`3.16`) & Gauss (`2.14`/`1.99`) | Note (call invariant) |
| 12 | Refuted low-info variant | P3: Marginal-variance-only `var_only_abs` ignoring all 7,043 contiguous adjacent-block pairs | Choice point | FI `21.97`, MD `17.73`, **VK `12.99` (crosses 12.0!)**, NT `4.69` | Yes (VK) | **Yes (VK)** | **Refuted by data (`colocated_reference_samplers_2024_2026.tsv`):** empirical Vest-Kyst adjacent-block lag-1 autocovariance is **`5.495 (SE 0.352)`** vs `var_only_abs` predicted **`2.863`** (**$z = +7.47, p < 10^{-13}$**); Kalman AR(1) predicts `5.250` ($z = +0.70$). Standard time-series practice cannot discard contiguous temporal autocovariance. | Forced (data check) |
| 13 | Fitted form & ceiling | P1: Clamp passivated batch $k=0$ or classify only 16 decaying stations (`AUTO6`) vs all 24 (`AUTO10`); scale by `c_true/span_read` | You / choice point | `AUTO6`: `7.83, 96.27%, 22.33`; `c_true/span_read`: `7.50, 96.27%, 22.33` | No | No | All inside bands, 0 flips | Note (invariant) |
| 14 | Fitted form & ceiling | P2: Two-sided `\|z\| > 1.98` vs one-sided `z > 1.98` | Choice point | BGV `11.91M`, TRD `12.30M`, SOG `0.96M` | Yes (SOG, BGV) | No | Manual Sec. 3.2 ("above the station's rolling SCADA baseline") AND historian data (19 unflagged days with `z < -3.10`, 0 flagged with `z <= 0`) | Stated + Forced |
| 15 | Fitted form & ceiling | P2: Floor internal variance `v >= 3.5^2` vs unfloored `v` with `sd_use = max(3.5, sqrt(v))` | You / choice point | BGV `11.04M`, TRD `11.64M`, SOG `0.36M` | Slight (BGV `11.04` vs `11.11`) | No | **Refuted by historian data:** unfloored `v` gives **0/25,925** legacy alert mismatches and explains 14 missing-day rows printing `o3_ref_sd = 3.1..3.4 < 3.5`; flooring `v` causes 8 alert mismatches and `max\|dm\| = 2.19` | Forced (data check) |
| 16 | Weights | P3: 16 WLS third-cumulant / skewness weightings (`n_L`, `equal`, `n_L*L`, `n_L/g2^{1,1.5,2,3}`, `n_L/g3`, block vs global mean) | Choice point | FI `19.10–20.74`, MD `16.41–16.47`, VK `7.97–8.83`, NT `6.14–6.33` | No | No | All 16 variants inside bands, 0 flips | Note (invariant) |
| 17 | Boundary & missing | P1: Custody `check_utc >= logged_utc` vs `>` vs date-only `date_gt`; `> 200.0` vs `>= 200.0` | Choice point | `>=` vs `>`: 0 diffs (min gap `8.09h`); `date_gt`: `7.83, 95.86%, 22.33`; `>= 200`: 0 exact `200.0` rows | No | No | Zero collisions; all inside bands | Note (invariant) |
| 18 | Boundary & missing | P1: Dec 30–31 tail (48h after last check `2026-12-29T23:00Z`): `valid_unscaled` vs `carry_last` vs `drop_invalid` | Choice point | `carry_last`: `7.83, 96.27%, 22.17/22.33`; `drop_invalid`: `7.83, 95.73%, 21.17` | `drop_invalid` only (NT `21.17` vs `21.50`) | No | Manual Sec. 3.1 invalidates a 72h bracket only when a span check exceeds `+/- 10%`; Dec 30–31 has no failing check | Stated |
| 19 | Boundary & ties | P2: Same-timestamp `08:00 UTC` tie-breaking (`station_id asc` vs `desc`, `registry`, `travel asc/desc`, 3 random seeds); 2025 queue/cooldown carryover; fault `logged_utc` vs `onset_utc` | Choice point | BGV `11.45–11.48M`, TRD `11.93–11.99M`, SOG `0.36–0.37M` | No | No | Manual Sec. 3.2(c)–(d) pins `fault_onset_utc` and `station_id` ascending FIFO; invariant across all tie-breaks | Stated + Invariant |
| 20 | Units & rounding | P1: `365.0` vs `365.25` days/yr; exact UTC vs int days vs mid-bracket vs hourly `ts`. P2: rounded `0.0551/0.0449` vs exact `0.055048/0.044991`. P3: `365.0` vs `365.25` | Choice point | P1: identical `7.83, 96.27%, 22.17`; P2: SOG `0.3641` vs `0.3665`; P3: shifts `<= 0.01 d/yr` | No | No | All strictly inside bands, 0 flips | Note (invariant) |
| 21 | Tempting wrong (Box WA1) | Unreconciled raw pass (raw NO2 span flags, static O3 baselines, raw composite PM2.5) | Box WA1 | VK NO2 `84.50`, MD `25.38%`, NT `14.17`; BGV `0.23M`, TRD `0.21M`, SOG `0.22M`; FI `3.77`, MD `4.05` | Yes | **Yes (7/10 flips)** | Ruled out by portable-ref RMS (`22.81%` vs `2.79%`), exact 151-day historian freeze (`0.00000` vs `1.400`), and Manual Sec. 3.3 daily 24h EU 2024/2881 basis | Stated + Forced |
| 22 | Tempting wrong (Box WA2) | Partial single-layer fixes: uniform NO2 deflation (`NT 14.33`); O3 no-queue (`BGV 1.28M`, `TRD 1.42M`) or fault-priority queue (`1.29M`, `1.42M`); AR(1)-Gaussian (`FI 11.44`, `MD 6.05`); i.i.d. Gamma (`VK 27.20`, `NT 28.55`) | Box WA2 | Flips 2+ gates each | Yes | **Yes (2+/10 flips each)** | Ruled out by portable-ref firmware closure (`27.61%` vs `2.79%`), Manual Sec. 3.2(a),(d) explicit 2-van FIFO pin, and block skewness (`1.243` vs `0.281`) + lag-1 autocovariance (`+15.6σ`/`+19.4σ`) checks | Stated + Forced |

### 3. Constants Audit (Rule 1 & Rule 2)
Every constant used in the solution blocks is either explicitly pinned in a shipped governing file (`200.0 ug/m^3`, `18.0 h/yr`, `90.0%`, `8,760 h`, `72 h`, `400.0 ug/m^3`, `+/- 10.0%`, `3.10`, `1.98`, `NOK 1.50 M/yr`, `2 vans`, `08:00 UTC`, `2-day` cooldown, `travel_rt_hr`, `6.5 h`, `NOK 2,400`, `24.0 h` SLA, `NOK 1,450/hr`, `25.0 ug/m^3`, `12.0 d/yr`, `365 d/yr`) or empirically estimated directly from the shipped data (`k = 0.3376 / 0.4192`, `lam_m = 0.0551`, `lam_v = 0.0449`, `3.50 ug/m^3` SD floor, `phi = 0.100..0.768`, daily skewness `0.78..3.64`). **Zero ungrounded constants.**

### 4. Prompt-Instruction Replay & Population as Named (Part B.6, Rule 4, Gate E)
- **Sentence 1:** *"Where do Vest-Midt Airshed Monitoring Cooperative's airshed compliance gates and service depots clear the 2027 automated telemetry accreditation standards, and where is remediation needed?"* -> Literal solver evaluates all 10 regional compliance gates in `VMAMC_QA_Accreditation_Manual_Rev4.docx` Sec. 4 and `inspectorate_2027_filing_notice.eml` across the 24 active stations and 3 service depots. Author's answer follows literally. **PASS.**
- **Sentences 2–3:** *"Inspectorate reviewers need a short Word report covering the accreditation call and priority fixes alongside a CSV conformance register for the regional compliance database. Put the audited regional metrics in an Excel workbook so engineering staff can verify every figure against the 2024 to 2026 operating records."* -> Literal solver produces the Word report, CSV conformance register, and Excel audit workbook; author's answer specifies all three and commits every audited regional figure and call. **PASS.**
- **Gate B Vocabulary Check:** Every distinctive operational term in Final Recommendation (`FY2027`, `automated telemetry accreditation`, all 4 airsheds, all 3 depots, `NO2`/`O3`/`PM2.5`, `watchdog`, `calibration vans`, `gravimetric`, `cassettes`, `24-hour`, `remediation`, `unconditional accreditation`, `cylinder custody`, `valid calendar capture`, `exceedance`) appears verbatim in the shipped documents (`VMAMC_QA_Accreditation_Manual_Rev4.docx`, `inspectorate_2027_filing_notice.eml`, `field_ops_handoff_notes_2024_2026.txt`, `calibration_lab_technical_memo_2025.txt`). **PASS.**

### 5. Margin Robustness (Part B.7, Gate C)
| Gate | Statutory Line | Author Value | Defensible Variant Range (incl. Strongest Rival) | Minimum Margin to Line | Status |
|---|---|---|---|---|---|
| Vest-Kyst NO2 | <= 18.0 h/yr | 7.83 | 6.67 – 7.83 | 10.17 h/yr (PASS) | Wide, clean |
| Midt-Dal NO2 capture | >= 90.0% | 96.27% | 95.86% – 96.27% | 5.86 pct pts (PASS) | Wide, clean |
| Nord-Trondelag NO2 | <= 18.0 h/yr | 22.17 | 22.17 – 22.33 | 4.17 h/yr (FAIL) | Wide, clean |
| Bergen-Vest O3 cost | <= NOK 1.50 M/yr | 11.46 | 11.45 – 11.48 | NOK 9.95 M/yr (FAIL) | Wide, clean |
| Trondheim-Midt O3 cost | <= NOK 1.50 M/yr | 11.97 | 11.92 – 11.99 | NOK 10.42 M/yr (FAIL) | Wide, clean |
| Sogn-Indre O3 cost | <= NOK 1.50 M/yr | 0.36 | 0.36 – 0.37 | NOK 1.13 M/yr (PASS) | Wide, clean |
| Fjord-Indre PM2.5 | <= 12.0 d/yr | 19.63 | 17.30 – 21.77 | 5.30 d/yr (FAIL) | Wide, clean |
| Midt-Dal PM2.5 | <= 12.0 d/yr | 16.45 | 14.25 – 17.51 | 2.25 d/yr (FAIL) | Wide, clean |
| Vest-Kyst PM2.5 | <= 12.0 d/yr | 8.63 | 7.05 – 10.48 | 1.52 d/yr (PASS) | Clean (no flip) |
| Nord-Trondelag PM2.5 | <= 12.0 d/yr | 6.20 | 4.08 – 6.35 | 5.65 d/yr (PASS) | Wide, clean |

### 6. Reproducibility / Seeds (Part B.9, Rule 3)
- Primary solution is **100% deterministic**.
- Stochastic sensitivity route (Gamma-AR(1) simulation) explicitly states **`seed 77`** and was rerun at **`seed 77`**, **`seed 101`**, and **`seed 2027`**:
  - Kalman + Gamma-AR(1): FI `19.37 / 19.58 / 19.25`, MD `15.89 / 15.95 / 15.72`, VK `8.33 / 8.32 / 8.24`, NT `6.24 / 6.28 / 6.21` — **0 call flips, 100% inside bands.**
  - WLS+cov + Gamma-AR(1): FI `20.63 / 20.80 / 20.39`, MD `16.69 / 16.74 / 16.62`, VK `9.01 / 9.14 / 9.00`, NT `5.90 / 5.95 / 5.83` — **0 call flips.**

### 7. Data Anomalies, Distractors & Giveaways (Part B.10–11, Rule 8)
- **Data anomalies:** Zero duplicate keys, zero unknown station/cylinder IDs, zero depot mismatches, zero negative concentrations, zero exact threshold boundary hits (`== 200.0` or `== 25.0`), zero overlapping valid primary PM2.5 cassettes, zero retired-station records in 2026. All missing telemetry hours (5,576 in 2026 NO2), missing O3 days (569 active), and lab-voided PM2.5 cassettes (124) have explicit Manual rules.
- **Distractors:** `ambient_meteorology_precip_2024_2026.tsv` and `station_shelter_hvac_telemetry_2024_2026.json` contain realistic normal ranges (`rack_celsius_mean` 18.8–24.7 °C) and are cleanly excluded by Manual Sec. 1 ("restricted strictly to these three regulated pollutant programs").
- **Giveaways:** **0.** All four operational documents (`VMAMC_QA_Accreditation_Manual_Rev4.docx`, `inspectorate_2027_filing_notice.eml`, `calibration_lab_technical_memo_2025.txt`, `field_ops_handoff_notes_2024_2026.txt`) pin every operational rule with zero leaks of decisive numbers, verdicts, decay rates, firmware modes, EWMA freeze mechanics, or deconvolution methods.
- **Rule 8 Hygiene:** **PASS.** Zero internal generator boilerplate (`F1`/`F2`/`F3`, drop-one lattice, Cartesian method grid, `0/N flips`, or internal rubric/tag artifacts).

---

## MUST FIX (`submission.md` Only — Zero Changes to `prompt.txt` or `target.zip`)

All three items below are small precision edits in `submission.md` so the written Step-by-Step and Alternatives blocks rebuild cleanly on their own without guesswork (Rule 6 / Part A.6):

1. **Step 1 (`submission.md` Step 1, item 2 — stale cylinder string scope):** Replace `"superseding 1258 stale logger cylinder strings in automated_zero_span_checks_2024_2026.csv"` with `"superseding 1,258 stale 2026 logger cylinder strings (1,273 across 2024–2026) in automated_zero_span_checks_2024_2026.csv"` so the count does not read two ways against the 2024–2026 file span.
2. **Step 1 (`submission.md` Step 1, item 3 — all-24 firmware scoring & portable-ref RMS subset):** Clarify that the firmware classifier scores all 24 active stations (6 `AUTO_SPAN` and 10 `CHECK_ONLY` among the 16 decaying-batch stations, plus 4 `AUTO_SPAN` and 4 `CHECK_ONLY` among the 8 passivated-only stations whose near-zero drift shifts only one boundary hour on `STN-STE` from `22.33` to `22.17 hours/yr`, both well inside the `21.50–22.84` band), and specify that the `2.79% vs 22.81% raw and 27.61%` portable-reference closure RMS is computed across the 143 non-fault-audit 2026 portable-reference visits (95 valid quarterly audits + 48 swap verifications, excluding hardware-fault audit `WO-2026-03738`; on the 96 quarterly audits alone it is `1.88%` vs `24.89%` raw and `30.05%` uniform deflation).
3. **Step 3 & Alternatives (`submission.md` Step 3 items 3–4 and Wrong Approach 2 — PM2.5 closure RMS `0.102 vs 1.357`):** Replace the unreproduced combined pair `"0.102 vs 1.357"` with explicitly defined, directly reproducible closure metrics on the 20 `(district, exposure_days)` cells—for example: multi-length block-skewness closure RMS **`0.281`** (`0.267` `n_L`-weighted) under AR(1)-Pearson-III versus **`1.243`** (`1.303` weighted) under AR(1)-Gaussian, and relative block-variance closure RMS **`0.105`** versus **`0.242`** under i.i.d. Gamma (whose zero-persistence assumption is also rejected at `+15.6σ` in Vest-Kyst and `+19.4σ` in Nord-Trondelag by empirical adjacent-block lag-1 autocovariance).

## Optional `IMPROVE` Notes (Non-Blocking)
- In Supplementary Answers 3c–3d, widening the preliminary lower band floor slightly for Vest-Kyst (`7.69 -> 7.00 days/yr`) and Nord-Trondelag (`5.90 -> 5.20 days/yr`) would also admit the non-linear Gaussian-Copula AR(1) rival (`7.05–7.12` and `5.22–5.27 days/yr`) while retaining a wide separation from both the `12.0 days/yr` statutory ceiling and the wrong shortcuts (raw `2.83`/`3.16`, AR(1)-Gaussian `2.14`/`1.99`, i.i.d. Gamma `27.20`/`28.55`).
