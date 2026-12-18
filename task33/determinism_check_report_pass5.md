# Holistic Audit v6 (Determinism Mode) - Task 33 (Pass 5)

## Summary Header

- **Task**: `task33` (VMAMC Norway FY2027 AUTO-QA Accreditation, Architecture 11)
- **Audit mode**: Holistic Audit v6 pre-platform pass (`determinism` mode: Step 0, Part A, Part B, plus Gates A to E; no platform runs yet)
- **Workspace**: `/tmp/holistic-task33-determinism-qsvu6_jb`
- **Manifest MD5s**:
  - `prompt.txt`: `c639a64dc0b62f7e7fb19613c91464da`
  - `target.zip`: `548369f2fb08a62577589d944c660492`
  - `submission.md`: `85756aea32f9cc4559cd595fcc6618c2`
- **correctness**: `minor_errors` (all 10 PASS/FAIL gate calls and the main accreditation call are 100% correct; 7 of 10 point figures match exactly and 3 differ by tiny within-band deltas of 0.01 M/yr or 0.13 pct pts; however, `submission.md` contains two verifiable text/diagnostic discrepancies: a false `+/- 20% parameter sensitivity` claim in `Combine` and an unreproducible `130` flagged-day / `1.458` RMS diagnostic in Step 2.2)
- **determinism**: `pinned`
- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (targeted `submission.md` answer-block corrections only; zero changes required to `prompt.txt` or `target.zip`, not `REDESIGN` / `SEND_BACK`)
- **unpinned_forks**: `0` (zero answer-changing or band-breaking unpinned forks across 24 code-tested forks)
- **giveaways**: `none` (zero golden figures, zero scripts, zero deliverable copies in `target.zip`)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. `Final recommendation`, `Answers to the supplementary questions` (all 10 statutory gates with bands and PASS/FAIL verdicts plus deliverable descriptions), `Step-by-step solution` (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and `Alternatives the author considered and ruled out` (6 valid routes and 2 tempting wrong approaches) are all populated with actual computed figures.
2. **Inputs belong to this task**: PASS. All 13 shipped files in `inputs/` belong to Vest-Midt Airshed Monitoring Cooperative (VMAMC), 2024-01-01 through 2026-12-31 UTC, covering the 26 historical stations (24 active throughout 2026 plus 2 legacy sites decommissioned in 2025: `STN-BRY`, `STN-KVA`), 4 airshed districts (`Vest-Kyst`, `Fjord-Indre`, `Midt-Dal`, `Nord-Trondelag`), and 3 regional service depots (`Bergen-Vest`, `Trondheim-Midt`, `Sogn-Indre`).
3. **Full XML / table inspection**: `VMAMC_QA_Accreditation_Manual_Rev4.docx` was extracted directly from `word/document.xml` and `word/footer1.xml`, confirming both tables (Document Control table and Section 4 ten-gate statutory conformance table) and all operative definitions.

---

## Part A: Solution Correctness (and Gate A)

### A.1 and A.2: Deciding Figures and Completeness

The prompt asks where VMAMC's airshed compliance gates and service depots clear the 2027 automated telemetry accreditation standards and where remediation is needed, requesting a Word report, a CSV conformance register, and an Excel audit workbook. Both `inspectorate_2027_filing_notice.eml` and `VMAMC_QA_Accreditation_Manual_Rev4.docx` (Section 4) enumerate the exact 10 independent statutory gates evaluated across the 24 continuously active 2026 stations. Every asked gate and the main accreditation call has a concrete value in the author's written answer: **COMPLETENESS PASS**.

### A.3, A.4, and A.5: Independent Derivation vs Author's Values

All 10 figures were derived independently in Python (`python3 -I`) directly from `inputs/` before comparing with `submission.md`.

| Gate Code | Metric & Statutory Standard | Independent Literal Derivation | Author Value (Band) | Author Call | Match Outcome |
|---|---|---|---|---|---|
| Main Call | FY2027 accreditation determination | Conditional accreditation (5 PASS, 5 FAIL); reject unconditional | Conditional accreditation (5 PASS, 5 FAIL); reject unconditional | Conditional | **AGREES** |
| `P1_VestKyst_NO2_Excd` | Vest-Kyst valid NO2 > 200.0 ug/m^3 (`<= 18.0 h/yr`) | `7.83 hours/yr` (PASS) | `7.83 hours/yr` (`6.37 to 8.13`) | PASS | **AGREES EXACTLY** |
| `P1_MidtDal_NO2_Capt` | Midt-Dal valid NO2 capture (`>= 90.0%` of 8,760 h) | `96.14%` literal `logged_utc`; `96.27%` with `-24h` swap alignment (PASS) | `96.27%` (`93.38% to 99.17%`) | PASS | **WITHIN BAND** (0.13 pct pt swap-clock offset; see A.6 #4) |
| `P1_NordTrond_NO2_Excd` | Nord-Trondelag valid NO2 > 200.0 ug/m^3 (`<= 18.0 h/yr`) | `22.17 hours/yr` (FAIL) | `22.17 hours/yr` (`21.50 to 22.84`) | FAIL | **AGREES EXACTLY** |
| `P2_BergenVest_O3_Cost` | Bergen-Vest 2027 O3 depot QA cost (`<= 1.50 NOK M/yr`) | `11.46 M/yr` (`11.4591`, `station_id` asc); `11.47 M/yr` (`11.4727`, registry order) (FAIL) | `NOK 11.47 M/yr` (`11.12 to 11.82`) | FAIL | **MINOR AUTHOR SLIP** (0.01 M/yr tie-break; see A.6 #3) |
| `P2_TrondMidt_O3_Cost` | Trondheim-Midt 2027 O3 depot QA cost (`<= 1.50 NOK M/yr`) | `11.97 M/yr` (`11.9665`, `station_id` asc); `11.96 M/yr` (`11.9588`, registry order) (FAIL) | `NOK 11.96 M/yr` (`11.60 to 12.32`) | FAIL | **MINOR AUTHOR SLIP** (0.01 M/yr tie-break; see A.6 #3) |
| `P2_SognIndre_O3_Cost` | Sogn-Indre 2027 O3 depot QA cost (`<= 1.50 NOK M/yr`) | `0.37 M/yr` (`0.3665`, both orders) (PASS) | `NOK 0.37 M/yr` (`0.35 to 0.38`) | PASS | **AGREES EXACTLY** |
| `P3_FjordIndre_PM25_Days` | Fjord-Indre 24h PM2.5 > 25.0 ug/m^3 (`<= 12.0 d/yr`) | `19.63 days/yr` (`mu=12.932, sd=6.483, phi=0.100, skew=3.64`) (FAIL) | `19.63 days/yr` (`16.80 to 20.22`) | FAIL | **AGREES EXACTLY** |
| `P3_MidtDal_PM25_Days` | Midt-Dal 24h PM2.5 > 25.0 ug/m^3 (`<= 12.0 d/yr`) | `16.45 days/yr` (`mu=13.002, sd=5.632, phi=0.307, skew=2.56`) (FAIL) | `16.45 days/yr` (`13.69 to 17.04`) | FAIL | **AGREES EXACTLY** |
| `P3_VestKyst_PM25_Days` | Vest-Kyst 24h PM2.5 > 25.0 ug/m^3 (`<= 12.0 d/yr`) | `8.64 days/yr` (`mu=15.015, sd=3.961, phi=0.705, skew=1.27`) (PASS) | `8.63 days/yr` (`8.10 to 9.04`) | PASS | **AGREES** (0.01 rounding) |
| `P3_NordTrond_PM25_Days` | Nord-Trondelag 24h PM2.5 > 25.0 ug/m^3 (`<= 12.0 d/yr`) | `6.20 days/yr` (`mu=15.268, sd=3.822, phi=0.768, skew=0.78`) (PASS) | `6.20 days/yr` (`6.01 to 6.40`) | PASS | **AGREES EXACTLY** |

Note on non-gated Pillar 1 district metrics (checked for hidden contradictions): under reconciled custody and dual-firmware accounting, `Fjord-Indre NO2` = `1.00 h/yr` (`95.94%`), `Midt-Dal NO2 excd` = `8.17 h/yr`, `Vest-Kyst NO2 capture` = `96.16%`, and `Nord-Trondelag NO2 capture` = `95.99%`. Every non-gated metric also clears statutory ceilings, so no hidden contradiction exists.

### A.6: Internal Consistency, Intermediate Figures, and Claim Verification

Every number is consistent across `Final recommendation`, `Answers to the supplementary questions`, and `Step-by-step solution`, totals and denominators match (24 active stations = 6 per district = 8 per depot; 8,760 calendar hours in 2026; 7,067 valid primary cassettes excluding 124 lab-voided rows and 339 retired-station valid rows), and grain is respected across every table. However, adversarial code checks uncovered **six concrete internal-consistency issues** in `submission.md` (none affecting any PASS/FAIL call or determinism):

1. **False `+/- 20% parameter sensitivity` overclaim in `Combine` (Author error -> MUST FIX)**: `Combine` asserts that *"the ten-gate accreditation determination holds unchanged across alternative functional forms and +/- 20% parameter sensitivity checks."* Code testing falsifies this blanket claim on two pillars:
   - Perturbing Pillar 1 cylinder decay `k` by `-20%` drops Midt-Dal valid capture to `88.92%` (flips PASS to FAIL `< 90.0%`), and `+20%` drops Midt-Dal to `83.42%` (FAIL) and Nord-Trondelag exceedances to `15.00 hours/yr` (flips FAIL to PASS `<= 18.0`). (Actual estimation standard error on `k` is only `0.3% to 0.7%`, so `+/- 20%` is 30 to 60 SEs.)
   - Perturbing Pillar 3 daily `sd` by `-20%` drops Midt-Dal PM2.5 to `10.31 days/yr` (flips FAIL to PASS), and `+20%` raises Vest-Kyst PM2.5 to `14.59 days/yr` (flips PASS to FAIL). (Actual Kalman MLE Hessian relative SE on `sd` is `1.7% to 4.0%`, so `+/- 20%` is 5 to 12 SEs.)
   - By contrast, Pillar 2 SLA rate, on-site hours, and `lam_m` and Pillar 3 skewness all survive `+/- 20%` without flipping any gate. The `Combine` sentence must be narrowed to actual estimation uncertainty and alternative functional forms rather than claiming universal `+/- 20%` parameter invariance.

2. **Pillar 2 Step 2.2 unreproducible flagged-day count and non-frozen RMS (`130` / `1.458` vs actual `151` / `1.398`) (Author error -> MUST FIX)**: Step 2.2 states *"Verified the baseline update rule on all 130 historically flagged days under the legacy 3.10 threshold: next-day baseline mean shift is identically zero (RMS 0.00000 ug/m^3 versus 1.458 ug/m^3 under non-frozen EWMA)."* In `daily_o3_watchdog_historian_2024_2026.csv`, active stations contain exactly **151** rows with `watchdog_alert_status == 1` (`123` in 2024, `14` in 2025, `14` in 2026; `0` on retired stations), yielding frozen mean-shift RMS = `0.00000 ug/m^3` and non-frozen EWMA mean-shift RMS = **`1.398 ug/m^3`** across all 151 days (or `137` days and `1.441 ug/m^3` across 2024-2025). No natural filter yields `130` and `1.458`. The frozen-baseline proof itself holds 100%, but the text must quote the true shipped-file counts (`151` days, `1.398 ug/m^3`).

3. **Pillar 2 tie-break ordering (`11.47 / 11.96` vs Manual's `station_id` ascending `11.46 / 11.97`) (Author slip -> MUST FIX)**: `VMAMC_QA_Accreditation_Manual_Rev4.docx` Section 3.2(d) literally specifies *"breaking exact timestamp ties by station_id ascending, with hardware faults ahead of automated tickets only on identical timestamps."* Executing `station_id` ascending literally produces `Bergen-Vest = NOK 11.4591 M/yr` (`11.46 M/yr`), `Trondheim-Midt = NOK 11.9665 M/yr` (`11.97 M/yr`), and `Sogn-Indre = NOK 0.3665 M/yr` (`0.37 M/yr`). The author's `11.47` (`11.4727`) and `11.96` (`11.9588`) reproduce exactly only when `08:00 UTC` ties are broken in `station_master_registry_2026.json` array order rather than `station_id` ascending. The shift is `0.01 M/yr` (`< 0.1%`, dead center inside the `+/- 3%` bands), so it does not threaten determinism, but `submission.md` should align to `11.46` / `11.97` so the written answer obeys Manual Section 3.2(d) literally.

4. **Pillar 1 1-day cylinder-swap boundary offset (`1243` vs `1258` stale strings; `96.14%` vs `96.27%` Midt-Dal capture) (Data anomaly / alignment note -> MUST FIX transparency)**: Across the 48 `NO2_CYLINDER_SWAP` work orders in 2026, exactly 15 fall on 0-indexed day-of-year `doy0 % 3 == 0` (the morning after a `23:00 UTC` 72-hour check). On all 4 `CHECK_ONLY` stations in that group (`STN-FAN` 2026-01-28, `STN-LAD` 2026-02-24, `STN-MAL` 2026-01-31, `STN-ORK` 2026-02-21), the check 11 to 15 hours *before* `logged_utc` already measures the newly installed decayed cylinder (`err` vs new cylinder = `-1.56% to +0.88%`, vs old cylinder = `-22.79% to -18.92%`), and on `STN-ASK` the portable audit on `2026-02-24` already reflects `+27.96%` two days before `2026-02-26`. Using literal `check_dt >= logged_utc` supersedes `1,243` stale 2026 logger strings and yields `Midt-Dal capture = 96.14%` (with `Vest-Kyst = 7.83` and `Nord-Trondelag = 22.17` identical). Shifting custody 24 hours earlier yields `1,258` stale strings and `96.27%`. Both `96.14%` and `96.27%` sit well inside the `[93.38%, 99.17%]` band and clear `>= 90.0%` by more than 6 percentage points. Note this 1-day CMMS logging lag explicitly in Step 1.2 (or cite `1,243` / `96.14%` alongside `96.27%`).

5. **Minor intermediate wording and shortcut discrepancies**:
   - Step 1.3 states *"Classified all 24 active analyzers empirically into 12 AUTO_SPAN units and 12 CHECK_ONLY units."* In the shipped files, only 16 active stations ever receive decaying unpassivated bottles in 2026 (6 empirically unambiguous `AUTO_SPAN`: `STN-ASK`, `STN-LAK`, `STN-OSV`, `STN-OYG`, `STN-REN`, `STN-SOT`; 10 empirically unambiguous `CHECK_ONLY`); the remaining 8 stations (`STN-ARD`, `STN-FLA`, `STN-FOR`, `STN-NOR`, `STN-SOG`, `STN-VOS`, `STN-STE`, `STN-VER`) run passivated bottles all year (`c_true >= 398.58 ug/m^3`), making their firmware mode empirically unidentifiable from `~1%` audit noise and operationally immaterial (`c_true/400 >= 0.996`). Wording should clarify *"classified the 16 stations exposed to decaying cylinders into 6 AUTO_SPAN and 10 CHECK_ONLY units (the 8 passivated-only stations show near-zero drift under either mode)."*
   - Alternatives box wrong-approach numbers verified in code: raw pass (`VK 84.50, MD 25.38%, NT 14.17`; `BV 0.23, TM 0.21, SI 0.22`; `FI 3.77, MD 4.05`), O3 replay without queueing (`BV 1.28, TM 1.42`), and AR(1)-Gaussian PM2.5 (`FI 11.44, MD 6.05`) all match **to the exact hundredth**. Two wrong-approach numbers show minor formula-variant offsets with identical false verdicts: uniform NO2 deflation gives `NT 13.83` (reconciled validity) / `13.50` (raw validity) vs author `14.33` (both false PASS `< 18.0`); i.i.d. Gamma PM2.5 gives `VK 26.49-26.85`, `NT 26.65-27.37` vs author `27.20`, `28.55` (both false FAIL `> 12.0`); Pillar 3 closure RMS matches variance relative RMS (`0.099-0.105` vs `0.102`) and skewness RMS improvement (`0.27-0.28` vs Gaussian `1.23-1.30`, author `1.357`).

6. **Rule 8 boilerplate / internal-tag hygiene (MUST FIX wording cleanup)**: Answer blocks contain **zero** forbidden closeout boilerplate (`F1`/`F2`/`F3` checklists, "drop-one lattice", "Cartesian method grid", "0/N flips") and zero em dashes. However, the Alternatives box exposes nine internal script identifiers (`V1_lin_ols`, `V1_huber_med`, `V1_bracket_mid`, `V2_med_ewma`, `V2_2025_only`, `V2_huber_ewma`, `V3_kalman_sln`, `V3_kalman_ig`, `V3_wls_gar1mc`). Remove these internal code tags in favor of plain domain descriptions.

---

## Part B: Determinism (and Gates B to E)

### B.1 and B.2: Committed Answer and Deciding Steps

The committed recommendation is conditional FY2027 accreditation (5 PASS, 5 FAIL) driven by three strictly independent analytical steps:
1. **Pillar 1 deciding step**: Reconciling true physical cylinder custody (work orders superseding lagged logger serials), fitting batch-specific wall-adsorption decay (`GB-2025-07` `k=0.3376/yr`, `GB-2025-11` `k=0.4192/yr`, Welch `t=23.73, p=2.86e-6`), and separating `AUTO_SPAN` (deflate ambient NO2 by `c_true/400`) from `CHECK_ONLY` (re-evaluate `+/- 10.0%` span validity against `c_true` without deflating ambient NO2).
2. **Pillar 2 deciding step**: Recovering the SCADA EWMA parameters (`lam_m=0.0550`, `lam_v=0.0449`, `s_eff=max(3.5, sqrt(v))` with unfloored internal variance `v`), confirming frozen baselines on flagged days (`0.00000` shift RMS on all 151 legacy flags), replaying `tau=1.98` from commissioning with 2-day ticket cooldown, and simulating the 2-van strict FIFO depot queue with 24-hour hardware-fault restoration SLA.
3. **Pillar 3 deciding step**: Inverting irregular 2-to-7-day composite gravimetric PM2.5 cassettes into daily 24-hour exceedance rates (> `25.0 ug/m^3`) accounting jointly for daily lag-1 autocorrelation (`phi`) and positive daily skewness (`kappa_3`), rather than raw composite thresholding, symmetric Gaussian rescaling, or i.i.d. deconvolution.

**Pairwise Independence Check (Task Contract Rule 1)**: Every pillar reads disjoint pollutant streams (`continuous_telemetry_hourly` + `automated_zero_span_checks` + `gas_cylinder_metrology_ledger` vs `daily_o3_watchdog_historian` + `O3_UV_LAMP_FAULT` vs `colocated_reference_samplers`) and feeds `Combine` in native units without cross-pillar summation (`Manual` Section 4). Missing Step 1 never corrupts Step 2 or Step 3; missing Step 2 never corrupts Step 1 or Step 3; missing Step 3 never corrupts Step 1 or Step 2. All three steps are strictly independent, and no single sentence of hint makes the remaining two pillars routine (Rule 2).

### B.3 and B.4: Comprehensive Fork Table (24 Code-Tested Forks, Valid Routes, Strongest Rivals, and Wrong Approaches)

| # | Pillar | Alternative / Fork | Source | Code Result (Key Metrics) | Call Flips? | Leaves Band? | Pin (Quoted / Data Check) & Class |
|---|---|---|---|---|---|---|---|
| 1 | P1 | Linear-in-age batch decay (`V1_lin_ols`) | Box valid | `VK 6.67, MD 96.14% (96.00% cust0), NT 22.17` | No | No | Valid route; inside bands (`6.37-8.13`, `93.38-99.17%`, `21.50-22.84`) |
| 2 | P1 | Robust median batch decay (`V1_huber_med`) | Box valid | `VK 7.83, MD 96.27% (96.14% cust0), NT 22.33` | No | No | Valid route; inside bands |
| 3 | P1 | Mid-bracket or continuous hourly cylinder age; 365.25 d/yr; `>= 200.0` | Box valid / choice | `VK 7.83, MD 96.27%, NT 22.17` | No | No | Valid route; exact match |
| 4 | P1 | Literal `check_dt >= logged_utc` (no -24h swap shift) | You / choice | `VK 7.83, MD 96.14%, NT 22.17` | No | No | Inside all bands (0.13 pct pt delta on MD); see A.6 #4 |
| 5 | P1 | **Strongest rival**: Empirical decay `k` directly from `CHECK_ONLY` 72h span checks (`0.3409`, `0.4188`) | Strongest rival | `VK 7.83, MD 96.27%, NT 22.33` | No | No | Reaches identical call inside every band |
| 6 | P1 | Clamp passivated-batch `k = 0` | Choice point | `VK 7.83, MD 96.27%, NT 22.33` | No | No | Inside all bands |
| 7 | P1 | Exclude Dec 30-31, 2026 (no post-Dec 29 check) | Choice point | `VK 7.83, MD 95.73%, NT 21.00` | No | NT -0.50 below `21.50` | **Stated**: Manual Sec. 3.1 invalidates only *"Whenever an analyzer's true span response error ... exceeds +/- 10.0%"* (no failed check on Dec 30-31) |
| 8 | P1 | Pool decay `k` by supplier (`Scandic CalGas`) instead of master batch | Choice point | `VK 9.33, MD 96.55%, NT 22.17` | No | VK +1.20 above `8.13` | **Stated + Forced**: Lab Memo Sec. 1 (*"from each master batch"*); Welch `t = 23.73, p = 2.86e-6` separates `GB-2025-07` from `GB-2025-11` |
| 9 | P1 | Direct linear interpolation of quarterly `as_found_span_pct` (ignoring ledger/swaps) | Choice point | `VK 9.00, MD 96.27%, NT 22.33` | No | VK +0.87 above `8.13` | **Forced**: Ignores step-changes at cylinder swaps and blends `STN-OSV`'s genuine hardware fault audit (`+19.95%` vs `+44.32%`) |
| 10 | P1 | Raw unreconciled 72h span flags | Box wrong | `VK 84.50 (FAIL), MD 25.38% (FAIL), NT 14.17 (PASS)` | **YES (3)** | Yes | **Stated + Forced**: Manual Sec. 3.1 + portable-ref audit RMS `22.76%` vs `3.05%` |
| 11 | P1 | Uniform deflation on all sites (ignoring dual firmware) | Box wrong | `VK 6.83, MD 96.27% (25.38% raw), NT 13.83 (13.50) (PASS)` | **YES (1-2)** | Yes | **Stated + Forced**: Lab Memo Sec. 2 + portable-ref RMS `27.68%` vs `3.05%` |
| 12 | P1 | Use stale `reported_cylinder_serial` / guess firmware from analyzer model (`42iQ`) | Choice point | Stale: `VK 10.33, MD 77.19% (FAIL), NT 21.83`; Model: `VK 5.33, MD 40.09% (FAIL), NT 19.33` | **YES (1)** | Yes | **Stated + Forced**: Manual Sec. 3.1 (*"supersedes lagged logger configuration strings"*); Handoff Notes Sec. 3; Lab Memo Sec. 2 (*"Regardless of chassis model"*) |
| 13 | P2 | Median-ratio (`V2_med_ewma`), 2025-only (`V2_2025_only`), Huber (`V2_huber_ewma`) | Box valid | `BV 11.46-11.47, TM 11.96-11.97, SI 0.37` | No | No | Valid routes; inside all bands |
| 14 | P2 | Literal `station_id` ascending vs registry order; continuous 2024-26 queue; 2026-only cooldown; `tau >= 1.98`; replay from 2026-01-01 | You / choice | `BV 11.45-11.47, TM 11.92-11.97, SI 0.36-0.37` | No | No | All inside bands; zero call flips |
| 15 | P2 | Floor internal variance `v = max(3.5^2, v)` instead of flooring `s_eff = max(3.5, sqrt(v))` | You (first try) | `BV 11.04 (FAIL), TM 11.64 (FAIL), SI 0.37 (PASS)` | No | BV -0.08 below `11.12` | **Forced**: Fails 8/151 legacy `tau=3.10` alerts (`25,917/25,925` vs `25,925/25,925` unfloored) and contradicts all 14 missing-day rows with `o3_ref_sd` `3.1-3.4` (unfloored matches all 14 within `0.04`) |
| 16 | P2 | Post-mean variance update `(x - m_new)^2` or two-sided `|z| > 1.98` | Choice point | Post-m: `12.49, 12.07, 0.45`; 2-sided: `11.91, 12.30, 0.97` | No | Yes | **Stated + Forced**: Post-m gives 328 vs 151 legacy flags (`rms_m=2.03`); Manual Sec. 3.2 specifies *"above"* baseline (0 negative legacy flags) |
| 17 | P2 | Static historic baseline or non-frozen EWMA replay | Box wrong | Static: `0.23, 0.21, 0.22`; Non-frozen: `0.21, 0.20, 0.20` | **YES (2)** | Yes | **Stated + Forced**: Manual Sec. 3.2 mandates replay from commissioning; historian freeze check has `0.00000` vs `1.398` RMS on all 151 flagged days |
| 18 | P2 | Infinite vans (no queue), priority queue (faults jump FIFO), or sliding cooldown | Box wrong / choice | No-Q: `1.28, 1.42, 0.36`; Prio-Q: `1.29, 1.42, 0.37`; Slide: `0.33, 0.34, 0.34` | **YES (2)** | Yes | **Stated**: Manual Sec. 3.2(a),(b),(d) explicitly pins 2 vans, strict FIFO (faults ahead only on identical timestamps), and ticket-based 2-day cooldown (*"one automated ticket suppresses ... day d+1"*) |
| 19 | P3 | Shifted LogNormal (`V3_kalman_sln`), Shifted Inv-Gaussian (`V3_kalman_ig`), Shifted Weibull | Box valid / rival | SLN: `17.37, 14.25, 8.24, 6.22`; SIG: `18.38, 15.42, 8.49, 6.24`; Weib: `18.70, 15.98, 8.78, 6.04` | No | No | Valid routes; all 4 districts inside bands |
| 20 | P3 | Station-level Kalman + Pearson III averaged per district; 365.25 d/yr; alt 3rd-cumulant WLS weights (`n_L`, `n_L*L`, `n_L/g3`, `n_L/g2^2`); incl. retired sites | Strongest rival / choice | Stn-avg: `19.76, 15.71, 8.27, 6.15`; Alt-WLS: `19.10-20.01, 16.44-16.46, 8.33-8.83, 6.14-6.23`; Incl-ret: `FI 19.37, VK 8.59` | No | No | All inside author bands; zero flips |
| 21 | P3 | **Strongest rival**: Adjacent-block WLS (var + lag-1 cov) + Linear Gamma-AR(1) MC or Gaussian-Copula P3 AR(1) MC (seeds `77, 101, 2027`) | Box valid / rival | Kalman GAR1 MC (3 seeds): `19.32-19.78, 15.53-15.89, 8.47-8.62, 6.08-6.39` (all in band). Adj-WLS GAR1/Copula MC (3 seeds): `FI 20.16-20.81, MD 15.96-16.88, VK 9.42-9.64, NT 5.76-6.11` | No | Adj-WLS slightly outside VK (`9.04`), NT (`6.01`), FI (`20.22`) | **Call 100% invariant** across all methods and all 3 seeds; Kalman MLE is asymptotically efficient (uses all lags), while fair rubric bands easily cover Adj-WLS (`VK <= 9.65`, `NT >= 5.75`, `FI <= 20.85`) without touching `12.0` or wrong methods |
| 22 | P3 | 2026-only cassettes (ignoring 2024-2025 archive) | Choice point | `FI 18.23 (FAIL), MD 14.68 (FAIL), VK 10.41 (PASS), NT 6.44 (PASS)` | No | VK +1.37 above `9.04` | **Stated**: Manual Sec. 3.3 pins *"from the valid multi-year composite gravimetric cassette archive"* |
| 23 | P3 | Raw composite thresholding (day-weighted / unweighted) | Box wrong | Weighted: `FI 3.77 (PASS), MD 4.05 (PASS), VK 2.83, NT 3.16`; Unw: `5.56, 5.73, 3.89, 3.46` | **YES (2)** | Yes | **Stated**: Manual Sec. 3.3 explicitly rejects *"thresholding multi-day composite averages directly"* |
| 24 | P3 | AR(1)-Gaussian (ignoring skew) or i.i.d. Gamma (ignoring persistence) | Box wrong | Gauss: `FI 11.44 (PASS), MD 6.05 (PASS), VK 2.14, NT 1.99`; i.i.d. Gamma: `VK 26.49-26.85 (FAIL), NT 26.65-27.37 (FAIL)` | **YES (2)** | Yes | **Forced**: Multi-length block variance (`L*Var` doubles from `L=2` to `L=7` in VK/NT; lag-1/lag-2 autocovariance check) and skewness closure (`0.27` vs `1.23` Gaussian RMS) rule out both |

### B.5: Convention Check (Every Divergent First Attempt)

1. **Pillar 1 (`cust0` vs `cust24`, `96.14%` vs `96.27%`)**: Rule is **stated** in Manual Sec. 3.1 (work orders govern physical custody), with a 1-day logging offset on 15 swaps (`doy0 % 3 == 0`). Both readings land inside `[93.38%, 99.17%]` and yield identical PASS/FAIL calls.
2. **Pillar 2 (`v` floored vs unfloored)**: Rule is **forced** by two independent historian data identities (`25,925/25,925` vs `25,917/25,925` legacy alerts, plus all 14 missing-day `o3_ref_sd < 3.5` values matched within `0.04`). Call is identical either way (`11.04` vs `11.46` >> `1.50`).
3. **Pillar 2 (tie-break order, `11.46/11.97` vs `11.47/11.96`)**: Rule is **stated** in Manual Sec. 3.2(d) (`station_id ascending`). Author's `11.47/11.96` used registry order (`0.01 M/yr` diff, inside band); flagged as `FIX_NOW` alignment.
4. **Pillar 3 (Kalman MLE vs adjacent-block WLS)**: Standard statistical efficiency favors exact Kalman MLE over moment-matching WLS (`phi` SE `0.011-0.014` on coastal sites). Both produce identical PASS/FAIL calls across all four districts (`FI/MD` FAIL, `VK/NT` PASS); widening Pillar 3 bands slightly (suggested under `FIX_NOW` / improve) covers both cleanly.
5. **No contradicting documents and no external dependencies (Gate B)**: Every statutory threshold (`200.0 ug/m^3`, `18.0 h/yr`, `90.0%`, `8,760 h`, `+/- 10.0%`, `400.0 ug/m^3`, `tau = 1.98`, `NOK 1.50 M/yr`, `2 vans`, `08:00 UTC`, `2-day cooldown`, `6.5 h`, `NOK 2,400`, `24.0 h SLA`, `NOK 1,450/h`, `25.0 ug/m^3`, `12.0 d/yr`, `365 d`), every entity, and every rule lives in the shipped files. Gate B vocabulary grep across all 13 files confirms every core action term (`conditional`, `unconditional`, `remediation`, `FY2027`, `cylinder custody`, `firmware`, `watchdog`, `queue`, `gravimetric`, `cassette`, all 4 districts and 3 depots) appears verbatim in the input documents (only generic statistical/analytical phrasing like `deconvolving` or `two-van` paraphrasing `2 calibration vans` is standard analyst vocabulary).

### B.6: Prompt-Instruction Replay and Literal Population Check (Gate E & Rule 4)

- **Sentence 1**: *"Where do Vest-Midt Airshed Monitoring Cooperative's airshed compliance gates and service depots clear the 2027 automated telemetry accreditation standards, and where is remediation needed?"* -> Literal solver looks up the 10 compliance gates and 3 service depots in `inspectorate_2027_filing_notice.eml` and `VMAMC_QA_Accreditation_Manual_Rev4.docx`, restricts 2026 evaluation to the 24 active stations (excluding pre-2026 decommissioned sites per Manual Sec. 1), and reaches the exact same 5 PASS / 5 FAIL determination. Even if a solver checks all 4 non-gated NO2 metrics or includes retired sites in Pillar 3, the determination does not change.
- **Sentence 2**: *"Inspectorate reviewers need a short Word report covering the accreditation call and priority fixes alongside a CSV conformance register for the regional compliance database."* -> Author specifies `.docx` report and `.csv` register matching the Inspectorate notice.
- **Sentence 3**: *"Put the audited regional metrics in an Excel workbook so engineering staff can verify every figure against the 2024 to 2026 operating records."* -> Author specifies formula-linked `.xlsx` audit workbook.
- **Zero prompt departures** change what a solver does.

### B.7: Margin Check (Gate C)

Every single one of the 10 statutory gates clears or fails its statutory ceiling with a massive operational margin, far wider than twice the spread across all defensible variants:

| Gate | Threshold | Audited Value | Range Across Defensible Variants | Margin to Line | Margin / (2 * Spread) | Status |
|---|---|---|---|---|---|---|
| `P1_VestKyst_NO2_Excd` | `<= 18.0 h/yr` | `7.83` | `6.67 to 7.83` (spread `1.16`) | `10.17` | `4.38x` | **STRONG PASS** |
| `P1_MidtDal_NO2_Capt` | `>= 90.0%` | `96.27%` (`96.14%`) | `96.00% to 96.27%` (spread `0.27`) | `6.14 to 6.27` | `11.4x` | **STRONG PASS** |
| `P1_NordTrond_NO2_Excd` | `<= 18.0 h/yr` | `22.17` | `22.17 to 22.33` (spread `0.16`) | `4.17` | `13.0x` | **STRONG FAIL** |
| `P2_BergenVest_O3_Cost` | `<= 1.50 M/yr` | `11.46` (`11.47`) | `11.45 to 11.48` (spread `0.03`) | `9.96` | `166x` | **STRONG FAIL** |
| `P2_TrondMidt_O3_Cost` | `<= 1.50 M/yr` | `11.97` (`11.96`) | `11.91 to 11.97` (spread `0.06`) | `10.46` | `87x` | **STRONG FAIL** |
| `P2_SognIndre_O3_Cost` | `<= 1.50 M/yr` | `0.37` | `0.36 to 0.37` (spread `0.01`) | `1.13` | `56x` | **STRONG PASS** |
| `P3_FjordIndre_PM25_Days` | `<= 12.0 d/yr` | `19.63` | `17.37 to 20.81` (spread `3.44`) | `7.63` (`>= 5.37`) | `1.11x` (Kalman: `1.68x`) | **CLEAN FAIL** |
| `P3_MidtDal_PM25_Days` | `<= 12.0 d/yr` | `16.45` | `14.25 to 16.89` (spread `2.64`) | `4.45` (`>= 2.25`) | `0.84x` (note below) | **CLEAN FAIL** |
| `P3_VestKyst_PM25_Days` | `<= 12.0 d/yr` | `8.63` | `8.15 to 9.64` (spread `1.49`) | `3.37` (`>= 2.36`) | `1.13x` (Kalman: `2.67x`) | **CLEAN PASS** |
| `P3_NordTrond_PM25_Days` | `<= 12.0 d/yr` | `6.20` | `5.76 to 6.39` (spread `0.63`) | `5.80` (`>= 5.61`) | `4.60x` | **STRONG PASS** |

Note under `improve`: on `P3_MidtDal_PM25_Days`, the minimum valid distributional family (`Shifted LogNormal = 14.25`) sits `2.25 days/yr` above `12.0`, while the spread across all parametric families plus adjacent-block WLS (`14.25 to 16.89`, spread `2.64`) makes `margin / (2 * spread) = 0.84` (still `> 0` with every single valid variant firmly on the FAIL side `>= 14.25 > 12.0`; noted per Part B.7, not blocking).

### B.9: Reproducibility and Random Seeds

- Primary derivation across all three pillars is **100% deterministic** (analytic OLS, deterministic EWMA + FIFO queue simulation, deterministic Kalman state-space MLE + Pearson Type III `gamma.sf`).
- Stochastic sensitivity route (`Gamma-AR(1)` Monte Carlo, seed `77` stated in both Step 3.4 and Alternatives #6) was rerun at **three seeds (`77`, `101`, `2027`)** under both Kalman-fitted and WLS-fitted parameters:
  - Kalman + Linear Gamma-AR(1) MC: `seed 77 -> (19.32, 15.86, 8.53, 6.39)`; `seed 101 -> (19.78, 15.89, 8.62, 6.18)`; `seed 2027 -> (19.40, 15.53, 8.47, 6.08)`. All four districts stay inside the author's bands and preserve every PASS/FAIL call across all 3 seeds.
  - Adjacent-block WLS + Linear Gamma-AR(1) MC / Copula AR(1) MC: all 3 seeds preserve every PASS/FAIL call (`FI 20.16-20.81`, `MD 15.96-16.88`, `VK 9.42-9.64`, `NT 5.76-6.11`).
- **PASS**.

### B.10: Data Anomalies Checked

- **Retired stations (`STN-BRY`, `STN-KVA`)**: Decommissioned in 2025; explicitly excluded by Manual Sec. 1 and Inspectorate notice; have zero 2026 rows in NO2/O3/work-order archives.
- **Missing hourly NO2 & daily MDA8 O3**: Explicit policy in Manual Sec. 2 (missing NO2 excluded from exceedance numerator, retained in 8,760 denominator; missing O3 issues no alert and freezes baseline). Verified zero duplicate timestamps in `continuous_telemetry_hourly_2024_2026.csv` and `automated_zero_span_checks_2024_2026.csv`.
- **Lab-voided PM2.5 cassettes (`124` rows, including all `122` `COLOCATED_QA` rows)**: Every `COLOCATED_QA` row has `lab_qa_status = VOID_*` and `NaN` mass concentration; explicitly excluded by Manual Sec. 2, leaving `7,067` contiguous 1-day-gap valid `PRIMARY` cassettes across the 24 active stations.
- **Ancillary distractors (`ambient_meteorology_precip_2024_2026.tsv`, `station_shelter_hvac_telemetry_2024_2026.json`)**: Explicitly placed outside the three statutory pillars by Manual Sec. 1; verified clean (zero nulls, normal shelter temperatures `18.5-23.6 C`).
- **1-day swap logging offset on 15 swaps in 2026 (`doy0 % 3 == 0`)**: Documented in A.6 #4; changes only 1 bracket of Midt-Dal valid capture (`96.14%` vs `96.27%`, both well inside band, zero effect on any call).
- **14 missing-day `o3_ref_sd < 3.5` rows in O3 historian**: Consistent with unfloored internal variance `v` (`max |obs - sqrt(v)| = 0.04`), which uniquely pins the exact SCADA recursion (`25,925/25,925` legacy alerts).

### B.11: Giveaways Check

Grep scan across `VMAMC_QA_Accreditation_Manual_Rev4.docx`, `inspectorate_2027_filing_notice.eml`, `calibration_lab_technical_memo_2025.txt`, and `field_ops_handoff_notes_2024_2026.txt` confirms **zero** golden figures (`7.83`, `96.27`, `22.17`, `11.47`, `11.96`, `0.37`, `19.63`, `16.45`, `8.63`, `6.20`), zero fitted parameters (`0.3376`, `0.4192`, `0.055`, `0.0449`), zero method names (`Kalman`, `Pearson`, `AUTO_SPAN`, `CHECK_ONLY`), and zero helper scripts or deliverable copies. **PASS**.

### B.12: Gate Summary (Gates A to E)

- **Gate A (Correctness)**: `MINOR_DEFECTS_IN_BLOCKS` (all 10 calls correct, 7/10 exact and 3/10 within band; 2 factual text/diagnostic errors in `submission.md` blocks requiring `FIX_NOW`).
- **Gate B (Completeness & Grounding)**: `PASS`.
- **Gate C (Uniquely Forced & Margin)**: `PASS`.
- **Gate D (Analytical Difficulty, Not Semantics)**: `PASS`.
- **Gate E (Unambiguous Prompt on Decision, Open on Method)**: `PASS`.

---

## MUST FIX Items (`submission.md` Only - Zero Pack/Prompt Rebuild Required)

1. **Remove false `+/- 20% parameter sensitivity` claim in `Combine`**: Replace *"and +/- 20% parameter sensitivity checks"* with the actually verified robustness statement (e.g., holds across alternative functional forms, estimation variants, and empirical parameter uncertainty, noting that `+/- 20%` exceeds actual estimation SEs by 5x to 60x and flips Midt-Dal/Nord-Trondelag on `k` and Midt-Dal/Vest-Kyst on PM2.5 `sd`).
2. **Fix Step 2.2 flagged-day diagnostic count and non-frozen RMS**: Update *"all 130 historically flagged days ... versus 1.458 ug/m^3"* to the actual shipped-file values: **151 historically flagged days** across 2024-2026 (137 in 2024-2025) and **1.398 ug/m^3** non-frozen EWMA mean-shift RMS (1.441 ug/m^3 on 2024-2025), keeping `0.00000 ug/m^3` frozen RMS.
3. **Align Pillar 2 tie-break figures to Manual Section 3.2(d)'s `station_id ascending` rule**: Update `Bergen-Vest` from `NOK 11.47 M/yr` to **`NOK 11.46 M/yr`** (`11.4591`) and `Trondheim-Midt` from `NOK 11.96 M/yr` to **`NOK 11.97 M/yr`** (`11.9665`) across Final Recommendation, Supplementary Answers, Step 2.5, and Alternatives (keeping `Sogn-Indre = NOK 0.37 M/yr` and all bands unchanged).
4. **Clarify Pillar 1 firmware count and 1-day swap-log offset in Step 1**:
   - In Step 1.3, clarify that 16 active stations received decaying cylinders (empirically classified into **6 `AUTO_SPAN`** and **10 `CHECK_ONLY`** units), while the 8 passivated-only stations exhibit near-zero drift under either mode.
   - In Step 1.2, note that literal `check_dt >= logged_utc` supersedes `1,243` stale 2026 strings (`Midt-Dal = 96.14%`), while accounting for the 1-day CMMS logging lag on 15 boundary swaps supersedes `1,258` strings (`Midt-Dal = 96.27%`), both well within `[93.38%, 99.17%]`.
   - In Alternatives #2, align uniform-deflation Nord-Trondelag (`13.83 hours/yr` with reconciled validity / `13.50` raw, rather than `14.33`) and i.i.d. Gamma PM2.5 (`VK ~26.5-26.9`, `NT ~26.7-27.4`).
5. **Strip internal script identifiers in Alternatives box (Rule 8 hygiene)**: Remove parenthetical code tags (`V1_lin_ols`, `V1_huber_med`, `V1_bracket_mid`, `V2_med_ewma`, `V2_2025_only`, `V2_huber_ewma`, `V3_kalman_sln`, `V3_kalman_ig`, `V3_wls_gar1mc`) and write them in plain domain phrasing.

## Recommended Improvements (Non-Blocking)

1. **Slightly widen Pillar 3 rubric bands** (optional polish): Widening `Fjord-Indre` upper edge to `20.85`, `Vest-Kyst` upper edge to `9.65`, and `Nord-Trondelag` lower edge to `5.75` ensures that defensible adjacent-block moment-WLS estimators (which preserve all four PASS/FAIL calls with >2.3 days/yr margin) also fall strictly inside the numeric bands while still cleanly excluding every wrong approach.
2. **Note Midt-Dal PM2.5 parametric spread**: Across valid skewed daily families (`SLN 14.25` to `P3 16.45` / `Adj-WLS 16.89`), every variant clears the `12.0` FAIL line by `>= 2.25 days/yr`, though total cross-family spread (`2.64`) is slightly above half the distance to `12.0`. No action needed, recorded per Part B.7.
