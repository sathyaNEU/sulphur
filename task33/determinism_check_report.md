# Task 33 - Holistic Audit v6 (Determinism Mode)

- **Verdict**: **DETERMINISTIC**
- **Disposition**: **FIX_NOW** *(edits to `submission.md` only; `prompt.txt` and `target.zip` remain untouched)*
- **Workspace**: `/tmp/holistic-task33-determinism-4qeempbm` (generated via `python3 .claude/skills/determinism-check/holistic.py task33 --mode determinism`)
- **Audit specification**: `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md` (Step 0, Part A, Part B) + Gates A–E of `guidelines/determinism_judge_system_prompt.md`
- **Manifest MD5s**:
  - `prompt.txt`: `9d33d6b032183b5a2380e562fe9c6c8f`
  - `target.zip`: `a6ce84beb76a7e06873d52ba51d23a11`
  - `submission.md`: `c543188ccbe1092583a1b884b52eaf6d`
- **Input bundle**: 12 files (`172,811` core telemetry rows across 7 operational tables plus metadata/governance/schedule/distractor files); zero model runs yet.

---

## Step 0: Pre-Flight

1. **Answer present**: **PASS.** `Final Recommendation`, `Supplementary Questions`, `Step-by-Step` (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternatives` (6 valid routes, 2 tempting wrong approaches) are all populated with explicit computed figures.
2. **Inputs belong to this task**: **PASS.** All six northern Chilean observatories (`Atacama Crest`, `Copiapo Mesa`, `Elqui Ridge`, `Huasco Bench`, `Pampa Salar`, `Taltal Bluff`), dates (`2022-01-01` through `2026-12-31`, FY2027/28 operating schedule), consortium (`AURC`), and all 12 filenames match `prompt.txt` and `submission.md`. Core telemetry sums to exactly `172,811` records (`4,320` quarterly drift + `28,080` legacy barometry + `28,080` v2 barometry + `65,700` spectral residuals + `431` spectral alerts + `39,600` pyranometer checks + `6,600` DC bus rows).

---

## Part A: Solution Correctness (Gate A)

### A.1–A.4 Independent Derivation vs. Author's Figures

Every committed figure was derived from scratch in Python (`python3 -I`) from the 12 shipped workspace files before comparing with `submission.md`. All three analytical steps are strictly independent (disjoint input archives and outputs joined only in `Combine` via `Detector_Miss_Curves` and Table 1 unit rates).

| Item | Independent Derivation | Author (`submission.md`) | Match? | Notes |
|---|---|---|---|---|
| **Main recommendation (`tau*`)** | **10 W/m^2** | **10 W/m^2** | **EXACT** | Uniquely minimizes `C(tau)` over `{6..16}` |
| Total QA cost at 10 W/m^2 | **CLP 1,964.76 M** | **CLP 1,964.76 M** | **EXACT** | All 44 cells across `{6..16}` match within `<= 0.009 CLP M` |
| Savings vs legacy 15 W/m^2 (CLP 2,364.25 M) | **CLP 399.49 M/yr (16.90%)** | **CLP 399.49 M/yr (16.9%)** | **EXACT** | `2364.25 - 1964.76 = 399.49` |
| Margins vs adjacent 9 / 11 W/m^2 | **+59.59 M / +61.41 M** | **+59.59 M / +61.41 M** | **EXACT** | `2024.35` (9) and `2026.17` (11) |
| **Step 1 Network `D_encl` (120 active)** | **2,126.48 h/yr** (`2126.4820`) | **2,126.48 h/yr** | **EXACT** | Directional Gamma log-link GLM (`log R^2 = 0.9812`) |
| Step 1 stations: ER / AC / HB / TB / PS / CM | `535.94 / 456.54 / 406.23 / 334.45 / 323.18 / 70.15` | `535.94 / 456.54 / 406.23 / 334.45 / 323.18 / 70.15` | **EXACT** | All 6 stations exact to `0.00 h/yr` |
| Step 1 GLM slopes (`temp, dust, age, |du|, dir_du`) | `0.08950, 0.54234, 0.08836, 0.02185, 0.05460` | `0.0895, 0.5423, 0.0884, 0.0218, 0.0546` | **EXACT** | Rounding match (`0.02185 -> 0.0218` at 4dp) |
| Step 1 2025–26 polarity contrast (`dir_du >=10` vs `<=-10`) | Obs **`+1.8427`**, Dir **`+1.8462`**, Unsig **`+0.0074`** | Obs `+1.843`, Dir `+1.846`, Unsig `0.000` | **Minor prose gap** | Structural directional slope is `0.000`; empirical subset contrast under unsigned GLM is `+0.0074` |
| **Step 2 Upstream `H_up` / Downstream `H_down`** | **846.45 / 189.40 h/yr** (`1,035.85` total) | **846.45 / 189.40 h/yr** (`1,035.85` total) | **EXACT** | Clear-sky slot scan `[-9,+10]`, `|Z|>=3.5` for 2 consecutive slots |
| Step 2 stations: HB / AC / CM / ER / PS / TB | `305.76 / 220.63 / 160.13 / 159.94 / 109.08 / 80.32` | `305.76 / 220.63 / 160.13 / 159.94 / 109.08 / 80.32` | **EXACT** | All 6 stations exact to `0.00 h/yr` |
| Step 2 quiet MAD floors (AC/CM/ER/HB/PS/TB) | `0.9365 / 0.9569 / 0.8593 / 0.8824 / 3.6505 / 3.4774` | `0.94 / 0.96 / 0.86 / 0.88 / 3.65 / 3.48` | **EXACT with `[-10,+22)`** | Requires half-open `[-10,+22)` slot slice (`n=864`); closed `[-10,+22]` gives `n=687` (`0.97, 0.94, 0.82, 0.87, 3.77, 3.54`) but identical Step 2 hours |
| Step 2 HB->TB lag-3 asymmetry | Obs **`+0.1645`** (3 clear-sky slots) | Obs `+0.164` (`+0.151` upstream / `-0.140` downstream) | **Partial** | Obs `+0.1645` exact; formula for model-implied `+0.151` / `-0.140` unstated in blocks |
| **Step 3 `N_FA(6..16)` (Half-normal OLS + OLS)** | `2530.23, 2200.24, 1910.19, 1631.09, 1353.40, 1081.50, 826.87, 601.91, 415.56, 271.25, 166.94` | Identical to 2 dp on all 11 thresholds | **EXACT** | **Both defensible** with Gaussian MLE (`N_FA(10)=1363.50`, `AC@8=96.86`) & Joint Mixture MLE (`N_FA(10)=1392.31`, `AC@8=86.38`); see Part B |
| Step 3 at 8 W/m^2: HB / ER / TB / CM / AC / PS | `905.62 / 370.92 / 369.11 / 90.23 / 88.93 / 85.38` | `905.62 / 370.92 / 369.11 / 90.23 / 88.93 / 85.38` | **EXACT** | Ventilated dispersion `2.039 + 0.00180*GHI` requires **half-normal OLS** (`|r|*sqrt(pi/2)` on `GHI`) |
| Step 3 step jump across `dV=0` in `[-0.30,+0.30] V` | Obs **`+9.3065`**, Sharp base **`+10.3472`** | Obs `+9.307`, Pred `+10.347` | **EXACT** | `mean(dV<0)=9.9964` vs `mean(dV>=0)=0.6899` |

### A.5–A.6 Internal Consistency, Disagreements & Rebuildability Check (Rule 6)

- **Arithmetic & cross-block consistency**: Every headline figure agrees verbatim across `Final Recommendation`, `Supplementary Questions`, and `Step-by-Step`. All 44 cells of the 11-threshold table reconcile to `<= 0.009 CLP M`. Station sums match network totals up to 0.01 rounding (`Step 1 = 2,126.49` vs `2,126.48`, `Step 2 up = 846.46` vs `846.45`, `Step 2 down = 189.40`, `Step 3 @ 8 = 1,910.19`).
- **Key "Both defensible" finding (carried to Part B)**: In Step 3, my initial independent derivation used **exact heteroskedastic Gaussian MLE** on `dV >= 0` (`sigma_norm = 2.139 + 0.00195*GHI`, giving `AC@8 = 96.86`, `HB@8 = 906.15`, `N_FA(10) = 1,363.50`, `C(10) = CLP 1,974.71 M`, `tau* = 10`) and **full joint logistic-mixture MLE** across all 39,600 checks (`w = 0.02722 V`, `ΔLL = +2,442.41` over a sharp `dV=0` threshold, giving `AC@8 = 86.38`, `HB@8 = 927.33`, `N_FA(10) = 1,392.31`, `C(10) = CLP 2,003.08 M`, `tau* = 10`). Both reach the exact same **`10 W/m^2`** decision, **but** unbuffered Gaussian MLE (`96.86`) and buffered sharp-crossing models (`82.88–85.89`) fall outside the author's narrow `±3%` Atacama Crest band (`86.26–91.59`).
- **Rebuildability gaps in `submission.md` (Rule 6 `FIX_NOW`)**:
  1. Step 2 labels `[-10, +22]`, `[-9, +10]`, and `lag-3` as "hours" without noting they are **observed clear-sky daylight-slot indices** (6 slots/day, 14:00–19:00 UTC, skipping 19-hour nights), and writes closed `[-10, +22]` instead of half-open `[-10, +22)` (`n_quiet = 864`).
  2. Step 3 does not specify that `sigma_norm(GHI) = 2.039 + 0.00180*GHI` is fitted by **half-normal OLS** (`|r|*sqrt(pi/2)` on `GHI`) rather than Gaussian MLE or binned-SD OLS.
  3. Alternatives #5 (8-octile empirical pooling) and #6 (Gaussian MLE + Huber) omit that their quoted figures (`87.33/926.96` and `89.06/924.39`) also use a `0.06–0.10 V` exclusion buffer around `dV = 0` plus smooth `w = 0.030 V` logistic transition.
  4. Minor diagnostic imprecisions: Step 1 `61.56 to 97.74 kPa` is the **enclosure 5-year mean** range (observatory means `61.61–97.71 kPa`; weekly rows `59.19–100.66 kPa`); Step 1 unsigned contrast is `+0.0074` empirically (`0.000` structurally); Step 2 predicted lag-3 values (`+0.151`, `-0.140`) lack a stated derivation; Wrong Approach #1's exact Step 3 spline numbers (`478.48`, `548.38`, `2,207.63`, `+0.35 W/m^2`, `CLP 1,549.19 M`) and Wrong Approach #2's Step 2 raw-12 `HB = 42.84` / `CLP 1,913.65 M` could not be uniquely matched under standard GLM/spline parameterizations (though both wrong approaches independently reproduce the exact **`16 W/m^2`** call flip!); and `composite normalized RMS 1.335 vs 0.079` (`1.344 vs 0.079`) is an author-invented RMS of relative errors across the three archive checks (`sqrt(mean(((pred-obs)/obs)^2)) = 0.079` vs `1.337`) not defined in any shipped file.

---

## Part B: Determinism (Gates B–E)

### B.1 Committed Answer & B.2 Deciding Steps

- **Committed answer**: Set the network-wide FY2027/28 automated watchdog threshold to **`10 W/m^2`** (minimizing `C(tau)` at `CLP 1,964.76 M`, saving `CLP 399.49 M/yr` vs legacy `15 W/m^2`, leading `9 W/m^2` by `CLP 59.59 M` and `11 W/m^2` by `CLP 61.41 M`), driven by `D_encl = 2,126.48 h/yr`, `H_up = 846.45 h/yr`, `H_down = 189.40 h/yr`, and `N_FA(10) = 1,353.40` (`N_FA(8) = 1,910.19`).
- **Three independent deciding steps**:
  1. **Enclosure gauge-pressure polarity** (Step 1): Missing fixed pressurization polarity `sgn(supply_kpa - baro_kpa)` under-projects `D_encl` from `2,126.48` to `1,418.05 h/yr`, shifting `tau*` alone to `11 W/m^2`.
  2. **De-synopted own-noise cascade origination** (Step 2): Using earliest NDJSON alerts (or raw thresholds) attributes high-gain downstream alerts to Pampa Salar / Taltal Bluff (`H_up = 287.35, H_down = 726.57` vs `846.45, 189.40`), shifting `tau*` alone to `11 W/m^2`.
  3. **Per-unit `fan_hold_v` crossing under latest-effective acceptance certs** (Step 3): Ignoring unit `fan_hold_v` (raw-voltage linear/spline FE or direct historical carry-forward) or taking list-last/earliest certs breaks FY2027/28 voltage-shift response (`tau* -> 11` or `16 W/m^2`). Missing any two (or all three) flips the call cleanly to **`16 W/m^2`**.

### B.3–B.4 Comprehensive Fork List & Alternatives Table (22 Rows Run in Code)

Stated graded bands in `submission.md`: Step 1 Elqui Ridge `[519.86, 552.02]`, Copiapo Mesa `[68.05, 72.25]`; Step 2 Huasco Bench `[296.59, 314.93]`, Taltal Bluff `[77.91, 94.48]`; Step 3 Atacama Crest @ 8 `[86.26, 91.59]`, Huasco Bench @ 8 `[878.45, 932.79]`.

| # | Fork / Alternative (Category) | Source | Computed Key Figures | Leaves Stated Band? | Call `tau*` (Cost / Margin) | Pin / Status |
|---|---|---|---|---|---|---|
| 1 | **Step 1: Log-OLS with Duan smearing** *(estimator family)* | Box valid #1 | ER `536.37`, CM `70.19`, `D=2126.47` | No | **10** (`1964.76 M`, `+59.59 M`) | Valid route (inside band) |
| 2 | **Step 1: Continuous normalized `dP*du` (5-yr mean & quarterly)** *(fitted form)* | Box valid #2a / fork | Mean `dP`: ER `535.47`, CM `70.39` (`D=2126.86`); Qtr `dP`: ER `534.79`, CM `70.27` (`D=2122.94`) | No | **10** (`1964.83 M`, `+59.57 M`) | Valid route (inside band) |
| 3 | **Step 1: Per-obs directional slopes (`C(obs):dir_du`) vs full separate per-obs GLMs** *(aggregation/ceiling)* | Box valid #2b / choice point | `C(obs):dir_du`: ER `522.29`, CM `70.03` (`D=2124.91`); Separate GLMs: ER **`515.05`**, CM `70.67` (`D=2119.99`) | `C(obs):dir_du`: No; Sep GLMs: **ER -0.9% below 519.86** | **10** (`1964.47 M` / `1963.58 M`) | Separate 36-param GLM rejected vs shared slopes by LRT (`chi2=20.98, df=25, p=0.694`, ΔAIC `+29.0`); call holds (`FIX_NOW`: optionally widen ER floor to `515.0`) |
| 4 | **Step 1: Poisson log-link GLM & Enclosure-FE Gamma GLM** *(estimator neighbor)* | Choice point | Poisson: ER `527.80`, CM `69.76` (`D=2115.79`); Enc-FE: ER `537.34`, CM `69.43` (`D=2128.73`) | No | **10** (`1962.81 M` / `1965.17 M`) | Valid route (inside band) |
| 5 | **Step 1: Weekly-varying `sgn(dP)` vs constant polarity** *(weights / temporal)* | Choice point | Max unique weekly signs per enclosure = `1` (`min |dP|=0.6284 kPa`); 0 flips across 56,160 rows | No (identical) | **10** (`1964.76 M`, `+59.59 M`) | Mathematically identical |
| 6 | **Step 1: Single-year 2026 climatology vs 5-yr quarterly climatology** *(window)* | Choice point | ER `554.15`, CM `77.28`, `D=2287.79` | Yes (ER, CM) | **10** (`1994.18 M`, `+49.78 M`) | **PINNED** by Gov Sec. 2.3 & 3.2: *"using each observatory's five-year (2022-2026) quarterly mean ambient temperature and positive dust aerosol optical depth"* |
| 7 | **Step 1: Age advance Q1=`start+0.25..+1.00` vs `start..+0.75`** *(boundary/rounding)* | Choice point | ER `547.91`, CM `71.72`, `D=2173.98` | No | **10** (`1973.42 M`, `+56.70 M`) | **PINNED** by data identity (`fy27_start_age_yr - age_2026Q4 == 0.25` exact for all 120 units); still inside band |
| 8 | **Step 1: Station-mean age aggregation vs enclosure-level; all-216 scaled `20/36`** *(population / order of ops)* | Choice point | Mean-age: ER `531.15`, CM `69.92` (`D=2108.54`); All-216×20/36: ER `314.05`, CM `270.71` (`D=1583.46`) | Mean-age: No; All-216: Yes | **10** (`1961.49 M` / `1865.71 M`) | All-216 **PINNED** by Gov Sec. 3.1 (*"over the 120 active ventilated pyrheliometer enclosures"* in `Enclosure_Roster`); mean-age inside band |
| 9 | **Step 2: LOO-median/MAD synoptic stripping** *(comparison units)* | Box valid #3 | HB `305.76`, TB `80.32`, `H_up=846.30, H_dn=189.40` | No | **10** (`1964.72 M`, `+59.60 M`) | Valid route (exact match to box) |
| 10 | **Step 2: Trimmed-mean/IQR (`|Z|>=3.2`) & Huber/trimmed-SD (`|Z|>=3.8`)** *(estimator family / threshold)* | Box valid #4 | TrimIQR: HB `308.07`, TB `78.18` (`1965.30 M`); Huber-trimSD: HB `301.77–305.76`, TB `80.32–87.88` (box: `300.51, 94.48`) | No | **10** (`1965.30 M` / `1964.73 M`) | Valid routes (inside band) |
| 11 | **Step 2: Sustained onset threshold `|Z| in {3.0, 4.0}`, `consec=3`, window `[-12,+12]` vs `consec=1` / `[-6,+6]`** *(constants / window)* | Choice point | `t=3.0`: HB `298.83`, TB `80.32`; `t=4.0`: HB `305.76`, TB `80.32`; `c=3`: HB `305.76`, TB `78.38`; `w=[-12,+12]`: HB `304.92`, TB `81.67`. Narrow `w=[-6,+6]`: TB `75.85`; 1-hr spike `c=1`: HB `294.00`, PS `61.81` | `t=3/4, c=3, w12`: No; `c=1` / `w6`: Yes (noise spikes / truncated lags) | **10** (all `>= 59 M` margin) | All sustained multi-hour specs inside band; `c=1` admits 1-slot random noise spikes; `w=[-6,+6]` truncates 7 episodes with lags `-9..-7` slots |
| 12 | **Step 2: Wall-clock hours `[-9,+10]h` / `[-24,+24]h` vs `[-36,+36]h` / `[-48,+48]h`** *(time window)* | Rebuildability check | `[-9,+10]h` & `[-24,+24]h`: HB `305.76`, TB `75.85` (9 fallbacks on `[-9,+10]h`); `[-36,+36]h`: HB `305.76`, TB `82.06`; `[-48,+48]h`: HB `304.92`, TB `81.67` | `[-36,+36]h` & `[-48,+48]h`: No; `[-9,+10]h`: TB `-2.1` | **10** (all `>= 59 M` margin) | Overnight 19-hr gaps mean 6–9 daylight slots span 36–48 wall-clock hours (`FIX_NOW`: clarify slot indices in Step 2) |
| 13 | **Step 2: Single-origin vs split-alert vs double-count; worst-case onset tie-break** *(attribution / ties)* | Choice point | Split: `H_up=450.60, H_dn=570.24`; Double: `617.58, 730.41`; Worst tie-break (1/331 ties): HB `305.76`, TB `80.32` | Split/Double: Yes; Tie-break: No | **10** (Split `+5.89 M`, Tie `+59.93 M`) | Split & double-count **PINNED** by Gov Sec. 4.2 (*"credited once to the single physical originating observatory rather than split or double-counted"*) |
| 14 | **Step 2: Forgetting `mW_cm2 -> W/m^2` (`×10`) unit conversion** *(units)* | Choice point | HB `287.91`, TB `77.41`, `H_up=850.61, H_dn=184.47` | Yes (HB, TB) | **10** (`1965.77 M`, `+59.21 M`) | **PINNED** by Gov Sec. 2.3 (*"1 mW/cm^2 equals 10 W/m^2"*) & `field_calibration_bulletins.log` (`2022-04-28`) |
| 15 | **Step 3: Smooth logistic (`w=0.030 V`) with `0.06 V` buffer + HN-OLS / Gauss-MLE+Huber / Emp-8-octile** *(Box valid #5, #6)* | Box valid #5, #6 | HN+smooth: AC `87.93`, HB `921.02` (`1996.62 M`); MLE+Huber+smooth: AC `89.16`, HB `922.93` (`2000.56 M`); EmpOct8+buf+smooth: AC `90.27`, HB `922.10` (`2018.48 M`) | No | **10** (`+47.64` to `+53.23 M`) | Valid routes (inside band; `FIX_NOW`: document buffer & smooth transition on #5/#6) |
| 16 | **Step 3: Full joint logistic-mixture MLE (`w=0.02722 V` estimated on all 39,600 rows)** *(most rigorous physical model)* | Independent derivation | AC **`86.38`**, HB `927.33`, `N_FA(10)=1392.31` (`ΔLL=+2,442.41` vs sharp!) | Barely inside (`86.38` vs `86.26`) | **10** (`2003.08 M`, `+51.79 M`) | Valid route (true physical transition model); **confirms smooth stall transition near `dV=0`** |
| 17 | **Step 3: Unbuffered Gaussian MLE / Binned-SD OLS / Direct `dV`-Logit / Unbuffered Emp-8-octile (all `dV>=0`, sharp `dV=0`)** *(estimator family)* | Independent derivation / choice point | Gauss MLE: AC **`96.86`**, HB `906.15`; Binned-SD: AC **`96.51`**; `dV`-Logit: AC **`96.25`**; EmpOct8: AC **`105.05`**, HB `920.62` | **YES on AC@8** (`+8.2%` to `+18.1%` above `88.93`); HB@8 inside | **10** (`1974.71–2063.58 M`, `+36.77` to `+56.78 M`) | **BAND TOO NARROW (`FIX_NOW`)**: all select **`10 W/m^2`**, cleanly separated from every wrong approach (`AC@8 >= 208.08`); widen AC@8 band to **`[82.80, 105.50]`** |
| 18 | **Step 3: Buffered (`0.06–0.10 V`) clean-regime fit + sharp `dV=0` prediction** *(boundary buffer)* | Choice point | `HN+OLS buf=0.06`: AC **`83.50`**, HB `926.24`; `MLE+Huber buf=0.06`: AC **`84.73`**; `EmpOct8 buf=0.06`: AC **`85.89`**; `buf=0.10`: AC **`82.88–83.19`** | **YES on AC@8** (`-3.4%` to `-6.8%` below `88.93`); HB@8 inside | **10** (`1987.78–2009.73 M`, `+49.34` to `+54.94 M`) | **BAND TOO NARROW (`FIX_NOW`)**: all select **`10 W/m^2`**; covered cleanly by widening AC@8 band to **`[82.80, 105.50]`** |
| 19 | **Step 3: Parametric normal `(V_bus, GHI)` integration vs empirical 5-yr shifted `(V_bus, GHI)`** *(integration basis)* | Choice point | AC `88.04`, HB `906.85`, `N_FA(8)=1919.26`, `N_FA(10)=1362.30` | No | **10** (`1973.52 M`, `+58.71 M`) | Valid route (inside band) |
| 20 | **Step 3: Cert revision precedence (`list-last` or `earliest` vs latest `effective_date`) & UTC-04:00 timezone** *(superseded versions / units)* | Choice point | `ListLast`: AC `255.62`, HB `789.06`, **`tau*=11`**; `Earliest`: AC `345.15`, HB `682.45`, **`tau*=11`**; Forgot UTC-04:00: `0/39,600` matched | Yes (and flips to 11!) | **11** (Cert) / Join fails (TZ) | **PINNED** by Gov Sec. 5.2 (*"the certification carrying the latest effective date governs"*) & Sec. 2.3 (*"aligned on UTC; ... UTC-04:00"*) |
| 21 | **Strongest Standard In-File Rival** *(Unsigned+signed GLM + Earliest NDJSON alert + Raw-V natural/linear spline + Unit FE logit without certs)* | Box wrong #1 / strongest rival | Step 1: ER `271.75`, CM `221.83` (`D=1418.05`); Step 2: HB `69.51`, TB `387.61` (`H_up=287.35, H_dn=726.57`); Step 3: `cr(V,4)+UnitFE` AC `225.00`, HB `549.62` (`N_FA(10)=1400.88`); `linV+UnitFE` AC `396.94`, HB `406.22` (`N_FA(10)=1862.08`) | Yes (all 3 steps) | **16 W/m^2** (`1429.32 M` / `1471.13 M`) | **PINNED & REFUTED** by Gov Sec. 4.2, 5.1, 5.2 AND 3 direct archive checks (see B.5 below) |
| 22 | **Heuristic Single-Cutoff & Direct Historical Baseline** *(`|du|>=12%` subset GLM + raw 12 W/m^2 + global 12.50 V cutoff / direct historical exceedances)* | Box wrong #2 | Sub12 ER `269.89`; Raw12 HB `57.54–93.66`; Global `12.50 V` emp AC `304.57`, HB `837.97`; Direct hist AC `841.80`, HB `176.40` | Yes (all 3 steps) | **16 W/m^2** (`1546.92 M` / `1727.69 M`) | **PINNED & REFUTED** by Gov Sec. 2.3, 5.1, 5.2 AND all 3 empirical archive checks |

### B.5 Convention Check & Refutation of Strongest In-File Rival

Every deciding rule is either **stated** verbatim in `AURC_Watchdog_Governance_FY26_27.pdf` / `field_calibration_bulletins.log` or **forced** by massive, unambiguous physical archive identities:

1. **Step 1 (Enclosure gauge-pressure polarity)** - **FORCED + STATED** (Gov Sec. 2.3, 3.1–3.2, 5.1):
   - Every enclosure's `dP = supply_kpa - baro_kpa` has strictly constant sign across all 260 weeks (`min |dP| = 0.6284 kPa`, `0` sign flips in `56,160` rows; exact `18/18` split per observatory).
   - Adding `sgn(dP) * purge_shift` jumps Gamma GLM `log R^2` from `0.5915` to `0.9812` (`t = 273`, `p < 1e-300`), and 2025–26 stressed vs relieved quarters exhibit an observed `log(mean)` drift contrast of **`+1.8427`** (`+1.8462` predicted vs `+0.0074` unsigned).
   - Distractor check: adding 2026 `total_ozone_du` (`p = 0.72`) and `mean_cloud_fraction` (`p = 0.54`) has zero statistical signal, and Gov Sec. 1.2 explicitly excludes both files.
2. **Step 2 (De-synopted own-noise single-origin attribution)** - **FORCED + STATED** (Gov Sec. 2.3, 4.1–4.2, 5.1):
   - Gov Sec. 4.2 states single-origin accounting (no splitting or double-counting).
   - Downstream stations (`Pampa Salar 3.65`, `Taltal Bluff 3.48 W/m^2`) have ~4× higher quiet own-noise floors than upstream reference stations (`0.86–0.96 W/m^2`), causing downstream stations to cross the legacy `15 W/m^2` alert line first in **48/48** dual-alert Huasco Bench–Taltal Bluff episodes (`0/48` earliest-alert at Huasco Bench).
   - Yet in de-synopted residuals, Huasco Bench leads Taltal Bluff by 3 slots with observed lag-3 cross-correlation asymmetry **`+0.1645`** (`r(HB_t, TB_{t+3}) = 0.4779` vs `r(TB_t, HB_{t+3}) = 0.3134`) and originates **39/48** dual-alert episodes (plus 50 single-alert Taltal Bluff episodes where Huasco Bench shows `-4σ` to `-15σ` precursors that remained below `15 W/m^2`).
3. **Step 3 (Per-unit `fan_hold_v` crossing under latest-effective cert)** - **FORCED + STATED** (Gov Sec. 2.3, 5.1–5.2):
   - Gov Sec. 5.2 explicitly mandates latest `effective_date` precedence (`23/36` instruments are unsorted in `pyranometer_acceptance_certs.json`).
   - Mean watchdog residuals jump by **`+9.3065 W/m^2`** across `dV = 0` inside `[-0.30, +0.30] V` (`9.9964` below vs `0.6899` above), while within-unit raw-voltage linear slope is only `-4.81 W/m^2/V` (explaining at most `0.10 W/m^2` locally across `±0.02 V`). Joint logistic-mixture MLE on `dV` confirms a sharp-centered physical stall transition (`w = 0.0272 V`, `ΔLL = +2,442.41`).
4. **No unstated or contradicted deciding rule**: Every constant in `Combine` (`985,000`, `760,000`, `1,060,000` CLP; `{6..16} W/m^2`; `m_encl`, `m_up`, `m_down`; `220 checks/unit/yr`; `20 enclosures/station`; `duty_ratio`; `planned_v_shift_v`) comes verbatim from `AURC_Watchdog_Governance_FY26_27.pdf` and `radiometry_ops_schedule_FY27.xlsx`.

### B.6 Prompt-Instruction Replay & Population as Named

- Prompt: *"At what irradiance residual threshold should the AURC solar radiometry network set its automated FY2027/28 quality-control watchdog to minimize total expected annual quality-assurance cost across its northern Chilean observatories? Calibration engineering uses an Excel workbook of next season's station radiometric degradation and false-alarm dispatch projections across the candidate thresholds under the planned operating schedules. A short PowerPoint deck for the technical review covers the chosen threshold and its expected annual cost impact."*
- Literal replay & population as named: All 6 northern Chilean observatories, 120 active FY2027/28 enclosures, all 331 spectral episodes scaled to FY2027/28 duty, all 36 pyranometers at 220 checks/yr across `{6..16} W/m^2`. Pricing the exact named population reproduces **`10 W/m^2`** (`CLP 1,964.76 M`). Zero prompt-to-answer mismatches.

### B.7 Margin & Full Cross-Method Stability

- Baseline margin at `10 W/m^2` (`CLP 1,964.76 M`): beats `9 W/m^2` (`CLP 2,024.35 M`) by **`CLP 59.59 M`** and `11 W/m^2` (`CLP 2,026.17 M`) by **`CLP 61.41 M`**.
- **560-combination cross-method check** (8 defensible Step 1 models × 10 defensible Step 2 variants × 7 defensible Step 3 models including joint mixture MLE, unbuffered Gaussian MLE, and unbuffered 8-octile empirical pooling): **0/560 flips** - every single combination selects **`10 W/m^2`**, with `C(10)` spanning `CLP 1,957.81 M` to `2,065.69 M` and minimum clearance to the runner-up of **`CLP 32.99 M`** (`>= CLP 47.64 M` across all buffered/mixture Step 3 variants). No defensible variant crosses the decision threshold.

### B.9 Reproducibility / Seeds

- **Zero stochastic steps**: Every component (Gamma GLM IRLS, Median/MAD + deterministic window scan, Half-normal OLS + OLS + analytic Gaussian tail CDF/SF, discrete grid argmin) is 100% deterministic. Reruns match bit-for-bit; no seed required.

### B.10 Data Anomalies, Gate B Vocabulary, Giveaways & Template Check

- **Data anomalies**: Zero nulls, zero duplicate keys, zero exact `dV == 0` boundaries (`0/39,600` historical and FY2027/28), at most `1/39,600` exact integer `|qc_residual_wm2|` boundary tie, only `1/331` Step 2 onset tie (worst-case tie-break leaves HB `305.76`, TB `80.32`, `tau* = 10`). Unit transitions (`hPa -> kPa` April 2023; `mW_cm2 -> W/m^2` May 2022), July 2024 SCADA schema cutover, `UTC-04:00` bus timestamps, and unsorted `cert_revisions` (`23/36` not ordered chronologically) are all explicitly governed by `AURC_Watchdog_Governance_FY26_27.pdf` Sections 2.3 & 5.2 and `field_calibration_bulletins.log`.
- **Gate B vocabulary grep**: Every action and entity term in `Final Recommendation` (`AURC`, `FY2027/28`, `watchdog`, `irradiance residual`, `15 W/m^2`, `CLP`, all 6 observatories, `pyrheliometer`, `SCADA`, `barometry`, `thermal-drift`, `spectral-tracker`, `upstream`, `downstream`, `broadband pyranometer`, `ventilator`, `fan_hold_v`, `ISO-9060`, `LiFePO4`, `AGM`) appears verbatim in the shipped input files. Only analytical descriptor nouns (`gauge-pressure`, `polarity`, `cascade`) are absent from inputs, appropriately avoiding leakage.
- **Giveaways**: **NONE.** Full-corpus scan across all 12 files found zero recommendations, zero golden figures, and zero scripts (one coincidental substring `305.76` in `pyranometer_watchdog_hourly_2022_2026.csv` is an unrelated irradiance reading `ghi_wm2 = 305.769`).
- **Zero template closeout check (Rule 8)**: **PASS.** No `F1`/`F2`/`F3` checklists, "drop-one lattice", "Cartesian method grid", or "0/N flips" boilerplate appear anywhere in `submission.md`.

---

## Gates A–E Summary & Exact `FIX_NOW` Prescriptions

| Gate | Status | Summary |
|---|---|---|
| **Gate A** (Correctness) | **PASS** *(minor `FIX_NOW` prose/diagnostic cleanups)* | All committed headline figures and all 44 cost-table cells reproduce to `<= 0.009 CLP M`; 3 truly independent steps; minor rebuildability & wrong-approach diagnostic discrepancies in `submission.md`. |
| **Gate B** (Completeness & Vocab) | **PASS** | Every decisive input, rule, unit conversion, cost rate, and action term is grounded in the 12 shipped files. |
| **Gate C** (Uniquely Forced & Bands) | **PASS on decision (`10 W/m^2`) / `FIX_NOW` on Step 3 AC@8 band** | `10 W/m^2` holds across 560/560 valid combinations (`min margin CLP 32.99 M`); strongest rival (`16 W/m^2`) cleanly refuted. However, `submission.md`'s stated `AC@8` band (`86.26–91.59`) excludes valid Step 3 estimators (`82.88–105.05`), even though every wrong approach is `>= 208.08`. |
| **Gate D** (Analytical, Not Semantic) | **PASS** | All three steps turn on physical/statistical archive structure, not prompt semantics. |
| **Gate E** (Unambiguous Prompt) | **PASS** | Single committed integer threshold, explicit deliverables, clear population and cost objective. |

### Required `FIX_NOW` Edits (in `submission.md` only - do NOT modify `prompt.txt` or `target.zip`)

1. **Widen the stated Atacama Crest @ 8 W/m^2 graded band (and optionally Elqui Ridge's lower bound)**:
   - In `Final Recommendation` and `Supplementary Questions`, widen Atacama Crest @ 8 W/m^2 from `86.26 to 91.59` to **`82.80 to 105.50`** so it admits buffered sharp-crossing models (`82.88–85.89`), exact joint logistic-mixture MLE (`86.38`), unbuffered exact Gaussian MLE (`96.86`), binned-SD OLS (`96.51`), direct `dV`-logit (`96.25`), and unbuffered 8-octile empirical pooling (`105.05`) - all of which reach `10 W/m^2` - while keeping a >102-dispatch separation from every wrong Step 3 approach (`208.08–841.80`).
   - Optionally widen Elqui Ridge's lower edge slightly from `519.86` to `515.00` (admitting separate per-observatory GLMs at `515.05` while keeping >243 h/yr separation from unsigned GLMs at `269.89–271.75`), and add joint logistic-mixture MLE (`86.38`, `CLP 2,003.08 M`) and unbuffered Gaussian MLE (`96.86`, `CLP 1,974.71 M`) to the Alternatives box.
2. **Close Step-by-Step & Alternatives rebuildability gaps (Rule 6)**:
   - **Step 2 (`Step-by-Step`)**: State explicitly that the quiet mask `[-10, +22)` (half-open, 32 consecutive clear-sky slots, `n_quiet = 864`), onset scan `[-9, +10]`, and lag-3 correlation operate on **observed clear-sky daylight slots** (6 slots/day, 14:00–19:00 UTC), not wall-clock hours.
   - **Step 3 (`Step-by-Step`)**: State explicitly that ventilated dispersion `sigma_norm(GHI) = 2.039 + 0.00180 * GHI` on `dV >= 0` is estimated by **half-normal OLS** (`|qc_residual_wm2| * sqrt(pi/2)` regressed on `GHI`).
   - **Step 3 (`Alternatives` #5 & #6)**: State explicitly that the quoted 8-octile empirical pooling (`87.33 / 926.96`) and Gaussian MLE + Huber (`89.06 / 924.39`) routes use a `0.06–0.10 V` exclusion buffer around `dV = 0` plus `w = 0.030 V` smooth logistic transition.
3. **Clean up minor diagnostic/wording imprecisions in `submission.md`**:
   - **Step 1**: Specify `61.56 to 97.74 kPa` as **enclosure 5-year mean** ambient pressures, and note unsigned GLM contrast is `0.000` structurally (`+0.007` on the empirical 2025–26 subset).
   - **Step 2 & Wrong Approach #1**: Either state the exact formula for predicted lag-3 asymmetries (`+0.151`, `-0.140`) or replace them with the directly reproducible observed lag-3 asymmetry (`+0.1645`, `r(HB_t, TB_{t+3}) = 0.478` vs `r(TB_t, HB_{t+3}) = 0.313`) and dual-alert reversal (`39/48` HB-originated vs `0/48` earliest-alert at HB).
   - **Wrong Approaches #1 & #2**: Replace or explicitly specify the ungrounded `composite normalized RMS 1.335 vs 0.079` (`1.344 vs 0.079`) by citing the three archive checks directly; specify the exact spline/raw-12 configurations behind `478.48 / 548.38 / 2,207.63 / +0.35 W/m^2 / CLP 1,549.19 M` and `42.84 / CLP 1,913.65 M` (or replace with the cleanly reproduced natural-spline/linear-V+unit-FE values `AC@8 = 225.00–396.94`, `HB@8 = 406.22–549.62`, `CLP 1,429.32–1,471.13 M`, `tau* = 16 W/m^2`, and raw-12 `HB = 57.54–93.66`, `CLP 1,546.92 M`, `tau* = 16 W/m^2`); and update the `>= CLP 43.48 M` clearance note on line 135 to `>= CLP 32.99 M` if unbuffered empirical pooling is included.
