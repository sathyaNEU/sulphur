# Holistic Audit v6 Report: task33 (Holistic Mode, Single-Response)

## Audit Provenance
- Workspace: `/tmp/holistic-task33-holistic-fkkj0stb` (isolated read-only inputs, 13 files)
- `prompt.txt` md5: `a3930028d05d1c07291673db51b07129`
- `target.zip` md5: `760ff60a137d0042b47015af20a99a79`
- `submission.md` md5: `1b0873ff6d075cedf880f1a34a39cd8d`
- `runs/run1.md` md5: `fec1ff049777e060548d4f145a3e96ca` (21,609 chars; 0 saved deliverable files)
- Run 2: omitted (single-response mode per No output rule; gate rests on Run 1 alone, thin evidence)

---

## verdict
failed

## score
1/5

## failed_checks
- decision not robust: NO2 auto-span retroactive gain recovery and bracket reinstatement are unstated in all shipped files and directly contradicted by the accreditation manual's > +/- 10.0% bracket invalidation rule, flipping the Midt-Dal NO2 capture gate and the main accreditation call; additionally, the stated PM2.5 bands for Fjord-Indre and Vest-Kyst exclude equally defensible deconvolution models reaching the same verdicts
- too easy: Run 1 scored 0.54 (provisional strict file-location rubric with unpinned alternatives admitted) and 0.95 substantively on chat figures (0.61 substantively even against the author's intended Step 1 reading with fair Step 3 bands, and 0.52 even under the author's narrow Step 3 bands), above the 0.50 gate

## Routes:
REDESIGN (blocking determinism contradiction in Pillar 1 plus empirical difficulty failure across Pillar 2 and Pillar 3; a pure determinism fix cannot bring the build below 0.50 because Run 1 already solved Pillar 2 completely at 25/25, got all 4 Pillar 3 verdicts right, and would score 0.61 to 0.95 substantively even after fixing Pillar 1)

## summary
- correctness: passed
- determinism: not_pinned
- gate: Run 1 0.54 (substantive 0.95; counterfactual author-Step-1 substantive 0.61), Run 2 n/a, mean 0.54, failed (0.50 or above; provisional until task is fixed, gate rests on one run, thin evidence)
- steps: 3 independent steps (3 hard structurally; Step 2 did not stump Run 1), labels present, heaviest step share 25%, largest item 15%
- verdict: failed

---

## Step 0: Pre-flight
- **Answer present:** passed. Final recommendation, supplementary answers, step-by-step solution, and alternatives box are complete with computed values.
- **Inputs belong to this task:** passed. All 13 input files match Vest-Midt Airshed Monitoring Cooperative (VMAMC), its 24 active and 2 decommissioned stations (`STN-BRY`, `STN-KVA`), its four Norwegian airsheds (`Vest-Kyst`, `Fjord-Indre`, `Midt-Dal`, `Nord-Trondelag`), its three service depots (`Bergen-Vest`, `Trondheim-Midt`, `Sogn-Indre`), and 2024 to 2026 UTC monitoring extracts.

---

## figures_checked
- **Main recommendation (ten-gate accreditation determination):** My derivation under author's Step 1 method = conditional FY2027 accreditation, 5 PASS / 5 FAIL; under literal Manual Sec 3.1 invalidation = reject unconditional accreditation, 4 PASS / 6 FAIL (Midt-Dal NO2 capture flips to FAIL); Author = conditional FY2027 accreditation, 5 PASS / 5 FAIL. **Disagree (both defensible / Manual contradicts author's Step 1 rule; changes the recommendation; carried to Part B).**
- **P1 Vest-Kyst NO2 valid exceedance hours/yr (limit <= 18.0):** My derivation under author's dual-firmware gain-recovery method = 7.83 hours/yr (47/6; PASS); under literal Manual Sec 3.1 invalidation = 4.17 hours/yr (25/6; PASS); Author = 7.83 hours/yr (band 6.37 to 8.13; PASS). **Disagree on reading (reproduces 7.83 under author's method, 4.17 under literal Manual Sec 3.1; same PASS verdict, outside author's band; carried to Part B).**
- **P1 Midt-Dal NO2 valid calendar capture % (limit >= 90.0%):** My derivation under author's dual-firmware gain-recovery method = 96.27% (PASS); under literal Manual Sec 3.1 invalidation = 81.21% (81.2043% with Run 1 panel; FAIL); Author = 96.27% (band 93.38% to 99.17%; PASS). **Disagree on reading (reproduces 96.27% under author's method, 81.21% FAIL under literal Manual Sec 3.1; FLIPS THE GATE AND MAIN RECOMMENDATION; carried to Part B).**
- **P1 Nord-Trondelag NO2 valid exceedance hours/yr (limit <= 18.0):** My derivation = 22.33 hours/yr (134/6) with flat NordGas k = 0 and 22.17 hours/yr (133/6) if passivated station `STN-STE` is treated as auto-span with fitted `GB-2025-01` k = 0.000231/yr (scaling single hour `200.03` on 2026-01-09T19:00Z to `199.98`); Author = 22.17 hours/yr (band 21.50 to 22.84; FAIL). **Agree (within 1 station-hour, inside band, same FAIL call; note passivated-only 5/3 split is unobservable in data).**
- **P2 Bergen-Vest 2027 O3 depot QA cost (limit <= NOK 1.50 M/yr):** My derivation = NOK 11.4591 M/yr (508 automated + 24 UV-lamp faults; dispatch 1.2768 M + SLA penalty 10.1823 M; FAIL); Author = NOK 11.46 M/yr (band 11.11 to 11.81; FAIL). **Agree (exact match).**
- **P2 Trondheim-Midt 2027 O3 depot QA cost (limit <= NOK 1.50 M/yr):** My derivation = NOK 11.9665 M/yr (567 automated + 24 UV-lamp faults; dispatch 1.4184 M + SLA penalty 10.5481 M; FAIL); Author = NOK 11.97 M/yr (band 11.60 to 12.33; FAIL). **Agree (exact match).**
- **P2 Sogn-Indre 2027 O3 depot QA cost (limit <= NOK 1.50 M/yr):** My derivation = NOK 0.3641 M/yr (OLS 0.0551/0.0449, 135 automated + 16 faults) and NOK 0.3665 M/yr (exact 0.055/0.045, 136 automated + 16 faults; PASS); Author = NOK 0.36 M/yr (band 0.35 to 0.38; PASS). **Agree (exact match).**
- **P3 Fjord-Indre daily 24h PM2.5 exceedance rate (limit <= 12.0 days/yr):** My derivation under author's Kalman AR(1) + Pearson III = 19.58 days/yr (w = n*L, skew 3.67) / 19.25 (w = n, skew 3.88; FAIL); under 2-component LogNormal mixture = 23.59 to 23.65 days/yr (i.i.d.) and 22.68 to 23.66 days/yr (with AR(1) phi = 0.10; FAIL); Author = 19.63 days/yr (band 16.59 to 21.24; FAIL). **Disagree on model family (author's Kalman+P3 reproduces ~19.6; defensible 2-component LogNormal mixture gives 22.7 to 23.7, same FAIL call, far better KS fit, outside author's band; carried to Part B).**
- **P3 Midt-Dal daily 24h PM2.5 exceedance rate (limit <= 12.0 days/yr):** My derivation under author's Kalman AR(1) + Pearson III = 16.45 days/yr (phi = 0.3069, skew = 2.5627; FAIL); under AR(1)-copula 2-component LogNormal mixture = 17.75 days/yr (FAIL); under Run 1's i.i.d. mixture = 24.48 pooled / 24.65 station-scaled (FAIL, data-refuted by lag-1 LRT p = 2.10e-09); Author = 16.45 days/yr (band 13.15 to 19.71; FAIL). **Agree (exact match; Run 1's i.i.d. miss on Midt-Dal is a genuine analytical error).**
- **P3 Vest-Kyst daily 24h PM2.5 exceedance rate (limit <= 12.0 days/yr):** My derivation under author's Kalman AR(1) + Pearson III = 8.49 days/yr (w = n) / 8.20 (w = n*L; PASS); under standard Log-AR(1) / 2-parameter LogNormal = 5.98 to 6.60 days/yr (Run 1: 6.21; PASS); Author = 8.63 days/yr (band 7.69 to 11.06; PASS). **Disagree on model family (author's Kalman+P3 reproduces ~8.5; standard Log-AR(1) gives 6.0 to 6.6, same PASS call, strong KS fit, outside author's band; carried to Part B).**
- **P3 Nord-Trondelag daily 24h PM2.5 exceedance rate (limit <= 12.0 days/yr):** My derivation under author's Kalman AR(1) + Pearson III = 6.14 days/yr (w = n) / 6.16 (w = n*L; PASS); under Log-AR(1) = 6.02 to 6.16 days/yr (Run 1: 6.04; PASS); Author = 6.20 days/yr (band 5.90 to 7.72; PASS). **Agree.**
- **Internal consistency and shortcut claims:** Verified exact: 1,258 stale 2026 logger strings out of 2,904 active checks; batch decay `GB-2025-07` k = 0.3376/yr and `GB-2025-11` k = 0.4192/yr (365-day year); 143 non-fault-audit portable-reference visits (using post-swap cylinder on swap visits) RMS 2.80% dual vs 22.81% raw vs 27.65% uniform; hurried raw NO2 span pass `VK 84.50, MD 25.38%, NT 14.17`; uniform NO2 deflation `NT 14.00` (author `14.33`, same false PASS); O3 151 flagged days RMS 0.00000, static baseline `0.2304 / 0.2064 / 0.2160 M`, no-queue `1.2768 / 1.4184 M`; PM2.5 7,067 valid active primary cassettes (note minor wording slip: 124 lab-voided is across all 26 stations, comprising 122 active `COLOCATED_QA` plus 2 retired `PRIMARY` cassettes), raw composite `FI 3.77, MD 4.05`, AR(1)-Gaussian `FI 11.44, MD 6.05`, i.i.d. Gamma `VK 21.71-25.68, NT 19.83-27.40`, Shifted LogNormal `17.34 / 14.25 / 8.15 / 6.14`, Shifted Inverse-Gaussian `18.33 / 15.42 / 8.38 / 6.17`.

---

## alternatives_table

| Alternative | Source | Figure and Call (from code) | Pin (quoted) or NO PIN FOUND | Convention Class |
|---|---|---|---|---|
| 1. Literal Manual Sec 3.1 > +/- 10.0% bracket invalidation on all 24 active sites without retroactive AUTO_SPAN gain rescaling (exp decay or unaffected-panel Scandic concentration) | run (Run 1) / you | VK NO2 4.17 h/yr (PASS, outside 6.37-8.13), **MD NO2 capture 81.20% to 81.21% (FAIL < 90.0%)**, NT NO2 22.33 h/yr (FAIL). **FLIPS MAIN RECOMMENDATION (4 PASS / 6 FAIL vs 5 PASS / 5 FAIL).** | **NO PIN FOUND.** `VMAMC_QA_Accreditation_Manual_Rev4.docx` Sec 3.1 literally commands: "Whenever an analyzer's true span response error relative to the actual delivered span-gas concentration exceeds +/- 10.0%, the preceding 72-hour unverified sampling bracket is invalidated." No shipped file mentions `AUTO_SPAN`, `CHECK_ONLY`, or retroactive gain rescaling. | **contradicted** (and unstated) |
| 2. Linear-in-age NO2 cylinder batch decay fit (with dual-firmware recovery) | box valid route 1 | VK 6.67 h/yr (PASS), MD 96.14% (PASS), NT 22.17 to 22.33 h/yr (FAIL). Reaches author's answer inside band. | Valid route; reaches author's call. | n/a (valid route) |
| 3. Robust median NO2 batch decay rate and mid-bracket cylinder-age evaluation | box valid route 2 | VK 7.83 h/yr (PASS), MD 96.27% (PASS), NT 22.33 h/yr (FAIL). Reaches author's answer inside band. | Valid route; reaches author's call. | n/a (valid route) |
| 4. Flat NordGas k = 0 (no rescaling on passivated-only stations) vs fitted tiny NordGas k | choice point / you | VK 7.83 h/yr, MD 96.27%, NT 22.33 vs 22.17 h/yr. Same 3 calls, inside band. | Passivated-only 5/3 firmware split is unidentifiable in data; harmless (1 station-hour shift inside band). | unstated (non-deciding) |
| 5. NO2 Dec 30-31 48-hour post-check tail invalidated vs valid / last-check | choice point / run | Under author dual: VK 7.83, MD 95.73%, NT 21.17 (all same calls). Under Run 1 literal: VK 4.17, MD 80.66%, NT 21.17. | Unstated tail policy, but does not flip any gate. | unstated (non-deciding) |
| 6. Raw nominal 400.0 ug/m^3 NO2 span pass (no custody reconciliation or gas decay) | box wrong approach 1 / notes | VK 84.50 h/yr (false FAIL), MD 25.38% (false FAIL), NT 14.17 h/yr (false PASS). | **PINNED OUT** by Manual Sec 3.1 ("true span response error relative to the actual delivered span-gas concentration"; "Official physical cylinder custody... is governed by the field service work-order installation and removal log") plus FTIR reassays and portable-reference closure (22.81% raw RMS). | stated / forced |
| 7. Uniform NO2 deflation of all 16 Scandic-exposed sites including CHECK_ONLY sites | box wrong approach 2 / notes | VK 6.83 h/yr, MD 96.27%, NT 14.00 h/yr (false PASS). | **PINNED OUT** by portable-reference audits on the 10 CHECK_ONLY sites (median `as_found_span_pct` within +/- 0.9%, uniform deflation RMS 27.65% vs 2.80% dual; ambient 2026 mean matches 2024-2025). | forced |
| 8. Median-ratio (30d warmup), 2025-only OLS, or Huber O3 smoothing recovery | box valid routes 3 & 4 | BGV 11.4591 M (FAIL), TRD 11.9665 M (FAIL), SOG 0.3665 M (PASS). Reaches author's answer inside band. | Valid routes; exact match on all 3 depot calls. | n/a (valid route) |
| 9. Static O3 historian baseline or unfrozen EWMA or frozen EWMA without 2-van FIFO queue | box wrong approaches 1 & 2 / notes | Static: 0.2304 / 0.2064 / 0.2160 M (all PASS). Unfrozen: 0.2184 / 0.2040 / 0.2040 M. No queue: 1.2768 / 1.4184 / 0.3648 M (all PASS). | **PINNED OUT** by exact zero-delta flagged-day freeze across all 151 historical alerts (RMS 0.00000; 25,925/25,925 legacy match) and Manual Sec 3.2(a)-(f) explicit 2-van FIFO queue and SLA rules. | forced / stated |
| 10. O3 rolling cooldown (suppressed alert extends cooldown) vs fixed ticket cooldown | choice point | Rolling: 0.3336 / 0.3480 / 0.3375 M (flips BGV & TRD to PASS). | **PINNED OUT** by Manual Sec 3.2(b): "(one automated ticket suppresses additional automated tickets at that same station on day d+1)". | stated |
| 11. Shifted LogNormal or Shifted Inverse-Gaussian daily PM2.5 tail on Kalman cumulants | box valid route 5 | SLN: FI 17.34, MD 14.25, VK 8.15, NT 6.14; SIG: FI 18.33, MD 15.42, VK 8.38, NT 6.17 (all same 4 verdicts, inside bands). | Valid routes; reach author's 4 district calls inside bands. | n/a (valid route) |
| 12. WLS block-moment (var + adj-cov) + Gamma-AR(1) simulation (seeds 77, 101, 2027) | box valid route 6 | Seed 77: FI 17.86, MD 16.61, VK 8.57, NT 6.08 (seeds 101 & 2027 within +/- 0.35; same 4 verdicts, inside bands). | Valid route; reaches author's call across all seeds. | n/a (valid route) |
| 13. Fjord-Indre 2-component LogNormal daily mixture (i.i.d. or with AR(1) phi = 0.10) | run (Run 1) / you | i.i.d. MLE (Run 1): **FI 23.60 pooled / 23.65 station-scaled (FAIL > 12.0, outside author's 16.59-21.24 band)**. With AR(1) copula phi = 0.10 and exact Kalman sd = 6.48: **22.68 to 23.66 (FAIL)**. | **NO PIN FOUND against this model family.** On FI, i.i.d. is not rejected (`LRT chi2(1) = 2.74, p = 0.098`; adj `r = 0.046, p = 0.056`); 2-comp LogNormal passes KS on all lengths (`p = 0.12 to 0.63`), whereas Author's Pearson III fails KS (`L=2: KS = 0.161, p = 4.56e-11`) because 18.2% of L=2 cassettes fall below P3's hard lower bound `9.37 ug/m^3`. Same FAIL call; author's band is over-narrow. | unstated (same verdict; band-breaking) |
| 14. Vest-Kyst Log-scale AR(1) Gaussian (2-parameter LogNormal daily) | run (Run 1) / you | Run 1 Log-AR(1) (`rho = 0.7094`): **VK 5.98 pooled / 6.21 station-scaled (PASS <= 12.0, outside author's 7.69-11.06 band)**. Kalman + 2-param LogNormal: **6.60 (PASS)**. | **NO PIN FOUND against this model family.** Standard textbook PM2.5 model capturing exact maritime persistence (`rho = 0.709` vs `0.705`); passes KS on L=2,3,4,7 (`p = 0.55 to 0.79`, beating P3 on L=2 and L=4); implied skew `0.79-0.81` sits at edge of noisy sample-k3 95% CI `[0.82, 1.68]` (P3 95% CI `[6.68, 10.01]`). Same PASS call; author's band is over-narrow. | unstated (same verdict; band-breaking) |
| 15. Midt-Dal i.i.d. 2-component LogNormal mixture (ignoring phi = 0.307) | run (Run 1) | MD 24.48 pooled / 24.65 station-scaled (FAIL, outside 13.15-19.71 band). | **PINNED OUT by data (analytical error on MD).** Midt-Dal exhibits highly significant lag-1 persistence: adj `r = 0.1253 (p = 1.15e-07)`, exact Kalman LRT vs i.i.d. `chi2(1) = 35.88 (p = 2.10e-09)`. Omitting `phi = 0.307` inflates daily SD by +20% (6.76 vs 5.63), underpredicts L=7 variance by 20%, and fails L=2 KS (`p = 0.0157`). Adding `phi = 0.307` to the same 2-comp LogNormal mixture drops MD to `17.75` (inside author's band; KS `p = 0.066-0.759`). | forced (data-refuted) |
| 16. Raw PM2.5 composite thresholding, AR(1)-Gaussian, or i.i.d. Gamma | box wrong approaches 1 & 2 / notes | Raw: FI 3.77-5.56, MD 4.05-5.73 (false PASS). AR(1)-Gauss: FI 11.44, MD 6.05 (false PASS). i.i.d. Gamma: VK 21.7-25.7, NT 19.8-27.4 (false FAIL). | **PINNED OUT** by Manual Sec 3.3 (daily 24h statutory basis), multi-length block-skewness closure (1.243 RMS Gaussian vs 0.276-0.322 skewed), and lag-1 LRT on VK (`p = 1.8e-113`) and NT (`p = 7.5e-167`). | stated / forced |

**Alternatives box status:** Filled (6 valid routes, 2 tempting wrong approaches), **but missing a decision-flipping alternative**: literal `VMAMC_QA_Accreditation_Manual_Rev4.docx` Sec 3.1 > +/- 10.0% bracket invalidation without `AUTO_SPAN` gain recovery (and missing the valid Pillar 3 2-component LogNormal mixture on Fjord-Indre and Log-AR(1) on Vest-Kyst).

---

## prompt_instructions
- *"What are Vest-Midt Airshed Monitoring Cooperative's calibrated 2026 NO2 exceedance hours and valid capture, modeled 2027 ozone watchdog depot costs, and estimated daily 24-hour PM2.5 exceedance rates across its Norwegian airsheds?"*
  - Literal solver consults `VMAMC_QA_Accreditation_Manual_Rev4.docx` and `inspectorate_2027_filing_notice.eml` for the operational definitions. Because Manual Sec 3.1 explicitly mandates invalidating any 72-hour bracket with true span response error > +/- 10.0% relative to actual delivered gas (and never authorizes retroactive gain rescaling on `AUTO_SPAN` analyzers), a literal solver obtains Midt-Dal capture = 81.20% (FAIL) and Vest-Kyst exceedances = 4.17 h/yr (PASS), contradicting the author's 96.27% (PASS) and 7.83 h/yr (PASS). **FAIL (author's answer departs from the shipped manual's literal validity rule in a way that changes what a solver does and flips the decision; runs are stale once fixed).**
  - Minor wording note: "across its Norwegian airsheds" sounds like all four airsheds for NO2 as well, whereas the Inspectorate notice lists 3 specific NO2 gates; the author's supplementary block lists only the 3 NO2 gates (non-blocking wording note).
- *"Build an Excel workbook from the 2024 to 2026 sensor and sampler records to determine where the network clears or misses 2027 monitoring standards, plus a CSV for the regional air-quality database."*
  - Literal solver builds `.xlsx` and `.csv` deliverables covering the ten regional statutory gates and active station records. Author matches.
- *"Engineering needs a short Word report covering the regional determinations and priority field fixes for 2027."*
  - Literal solver writes a `.docx` report with the regional determinations and prioritized 2027 remediation actions. Author matches.

---

## margin
- **P1 Midt-Dal NO2 valid capture (limit >= 90.0%):** Author 96.27%, defensible range 81.20% to 96.27% -> **crosses (fail)** (literal Manual Sec 3.1 invalidation lands at 81.20% FAIL, 8.80 pp below the 90.0% floor).
- **P1 Vest-Kyst NO2 exceedances (limit <= 18.0 h/yr):** Author 7.83, defensible range 4.17 to 7.83 -> **clear** (same PASS call, though range spans outside author's 6.37-8.13 band).
- **P1 Nord-Trondelag NO2 exceedances (limit <= 18.0 h/yr):** Author 22.17, defensible range 21.17 to 22.33 -> **clear**.
- **P2 O3 depots (limit <= NOK 1.50 M/yr):** Bergen-Vest 11.46 (range 11.46-11.46), Trondheim-Midt 11.97 (range 11.92-11.97), Sogn-Indre 0.36 (range 0.36-0.37) -> **clear**.
- **P3 PM2.5 districts (limit <= 12.0 days/yr):** Fjord-Indre 19.63 (range 16.37-23.66), Midt-Dal 16.45 (range 13.58-19.71 across persistence-preserving models), Vest-Kyst 8.63 (range 5.98-11.06), Nord-Trondelag 6.20 (range 5.73-7.72) -> **clear** on all four PASS/FAIL calls.

---

## reproducibility
**seed stated.** The main analysis across all three pillars is deterministic (exact Kalman AR(1) MLE + WLS third-cumulant inversion + analytical Pearson III CDF). The stochastic Gamma-AR(1) simulation sensitivity route states seed 77; rerunning across seeds 77, 101, and 2027 yields identical gate calls and narrow variation inside bands (`FI 17.57-18.11`, `MD 16.33-16.82`, `VK 8.33-8.57`, `NT 5.73-6.08` under WLS+copula; `FI 18.93-19.39`, `MD 15.54-15.88`, `VK 8.31-8.47`, `NT 6.04-6.29` under Kalman+linear-AR1).

---

## result_map
- **R1** (`Independent step 1`): Reconciled 2026 NO2 statutory exceedances and valid calendar capture across the 24 active stations (work-order custody, FTIR batch decay, dual-behavior analyzer classification, 72h bracket audit) | label: `Independent step 1` | hard: **yes** | depends_on: `none` | share: **25%** | figures: `P1_VestKyst_NO2_Excd`, `P1_MidtDal_NO2_Capt`, `P1_NordTrond_NO2_Excd`.
- **R2** (`Independent step 2`): Replayed 2027 O3 watchdog regional depot costs (SCADA baseline smoothing + flagged-day freeze recovery, 1.98 replay with 2-day cooldown, 2-van FIFO queue with 24h SLA penalty) | label: `Independent step 2` | hard: **yes** (structurally; failed to stump Run 1) | depends_on: `none` | share: **25%** | figures: `P2_BergenVest_O3_Cost`, `P2_TrondMidt_O3_Cost`, `P2_SognIndre_O3_Cost`.
- **R3** (`Independent step 3`): Deconvolved daily 24-hour PM2.5 exceedance rates from irregular 2-to-7-day gravimetric cassettes (joint temporal persistence and positive daily skewness) | label: `Independent step 3` | hard: **yes** (structurally; Run 1 got all 4 verdicts right and missed only Midt-Dal persistence) | depends_on: `none` | share: **25%** | figures: `P3_FjordIndre_PM25_Days`, `P3_MidtDal_PM25_Days`, `P3_VestKyst_PM25_Days`, `P3_NordTrond_PM25_Days`.
- **Pair test:**
  - `R1 vs R2`: A solver who applies raw nominal 400.0 NO2 span checks (failing R1) can still recover the O3 historian baseline freeze and 2-van queue from the O3 historian and work orders (passing R2), and vice versa (Run 1 passed R2 completely while diverging on R1).
  - `R1 vs R3`: A solver who misses NO2 cylinder custody/decay (failing R1) can still fit the multi-day PM2.5 deconvolution on `colocated_reference_samplers_2024_2026.tsv` (passing R3), and vice versa.
  - `R2 vs R3`: A solver who evaluates O3 against the static historical baseline (failing R2) can still deconvolve multi-day PM2.5 cassettes (passing R3), and vice versa.
- **Independent steps:** 3 independent steps, all 3 hard structurally (shortcuts fail every step: raw NO2 flips all 3 gates, static/no-queue O3 flips BGV & TRD, raw/Gaussian/i.i.d.-Gamma PM2.5 flips 2 districts each).
- **One main recommendation:** Yes (one unified FY2027 accreditation determination across the ten independent regional gates).
- **One-insight sentence:** No single sentence makes the rest of the task routine; the highest-leverage single-pillar hint ("recover the frozen-baseline O3 EWMA and run the 2-van FIFO queue" or "reconcile NO2 cylinder custody and rescale AUTO_SPAN sites") unlocks only one 25% step while leaving two independent 25% pillars untouched.

---

## insight_type
**none** (no single planted defect, rule application, shallow hidden factor, single reading, or replay decides the whole task across all three pillars). However, note that in practice Pillar 2 (which is a clean deterministic EWMA replay + FIFO queue) was completely solved by Run 1, and Pillar 1's divergence came from a document-contradicted unstated rule rather than an analytical error.

---

## fairness_table

| Check | Result |
|---|---|
| Largest item weight (must be below 20) | 15 (REC; largest non-REC item is 12) |
| Final recommendation item weight (must be 15), and it contains no figure, count or band | 15, yes |
| Share per step (list each, target 20 to 30, none above 30, recommendation item not included) | R1: 25%, R2: 25%, R3: 25% |
| Independent steps (count from C0, three or more) and how many are hard (two or more) | 3 independent steps, 3 hard |
| Step-by-step labels | present |
| Instruction following plus small supporting asks (total, about 10) | 10 (5 IF at 1 pt each + 5 Other) |
| No criterion is graded against another step's result, and no own-basis or follow-through credit | yes |
| Every band contains your value, the author's value and every same-conclusion variant in the alternatives table | yes (including unpinned Part B readings per provisional grading rule) |
| Narrowest band on a modelled or estimated figure, as % of value (3% or more each side) | 3.01% each side (Midt-Dal capture 93.38% to 99.17%; NT NO2 3.02%; BGV/TRD O3 3.05%) |
| Linked bands agree by arithmetic | yes |
| No two criteria grade the same number, the same claim, or a constant multiple of one | yes |
| No set or order criterion is all-or-nothing on marginal members | yes |
| Every criterion is asked for by the prompt, or is the deciding figure | yes |
| Method or process items total 5 points or less, and only when the prompt asks how | yes (0 points) |
| Location of each criterion follows the prompt | yes (directly asked metrics in `either`; determinations, recommendation, and priority fixes in `report`) |
| No zero or negative weights | yes |
| The author's written answer would pass every criterion | yes |

---

## run_scores
- **Usable runs:** 1 (`Run 1`; `Run 2` omitted in single-response mode -> gate rests on one run, thin evidence).
- **Instruction-following points assumed:** 5 of 5 (Items 15 to 19, 1 point each).
- **Files graded:** 0 deliverable files were saved for Run 1 (only `runs/run1.md` was provided); per audit rules, Run 1 was graded from its response alone, causing all `report`-located criteria (Items 1, 2, 6, 9, 14 totaling 41 points) to fail on strict file-location grounds while `either`-located criteria (headline figures directly asked in prompt Sentence 1, totaling 54 points plus 5 IF) were graded from `runs/run1.md`.
- **Official v6 score (strict file-location, Part B unpinned alternatives admitted, provisional):** **Run 1 = 0.54**, Run 2 = n/a, **mean = 0.54 (FAILED, >= 0.50)**.
- **Substantive score on chat figures (grading all content items on Run 1's reported calls/figures as if its listed deliverables match its response, Part B unpinned alternatives admitted):** **Run 1 = 0.95** (passing 18 of 19 items, failing ONLY Item 11 Midt-Dal PM2.5 at 5 points).
- **Counterfactual substantive diagnostics (if Step 1 were pinned to author's `AUTO_SPAN` gain recovery):**
  - With fair expanded Step 3 bands: **0.61** (Run 1 fails REC 15 + R1 verdicts/VK/MD 19 + R3 MD 5 = 39 lost; still **FAILED >= 0.50**).
  - Even with author's over-narrow Step 3 bands: **0.52** (Run 1 additionally fails FI 5 + VK 4 = 48 lost; still **FAILED >= 0.50**).
  - Strict missing-files with author's Step 1 + fair Step 3 bands: 0.42 (only below 0.50 due to the 41-point missing-file artifact, not analytical failure).
- **Shape (C3):** On the official provisional rubric, Run 1 earned 54 points (all 18 numeric R1 points under unpinned bands, all 18 numeric R2 points, 13 of 18 numeric R3 points, plus 5 IF) and missed 46 points (41 points from missing deliverable files + 5 points from Item 11 Midt-Dal PM2.5). Substantively, Run 1 missed only 5 points (Item 11). Highest run score: 0.54 strict / 0.95 substantive.
- **Run 1 first-break label:** **defensible_alternative** (on Step 1) and **method_shortcut** (on Step 3 Midt-Dal only).
  - Evidence (Step 1): Run 1 reconstructed all 1,258 stale work-order custodies, estimated decayed Scandic gas concentration, identified the exact 6 affected stations (`ASK, LAK, OSV, OYG, REN, SOT`), evaluated concentration adjustment as a sensitivity, and explicitly declined to replace bracket invalidation citing `VMAMC_QA_Accreditation_Manual_Rev4.docx` Sec 3.1 ("the Manual invalidates brackets rather than adjusting concentrations, so this is sensitivity only, not the gate basis"). Noticed the deciding issue? **yes** (noticed custody mismatch, gas decay, and the exact 6 high-drift stations; followed the Manual's literal invalidation rule rather than unstated auto-span gain recovery).
  - Evidence (Step 3 Midt-Dal): Fitted an i.i.d. 2-component LogNormal mixture on Midt-Dal (`24.6548 days/yr`), ignoring Midt-Dal's statistically significant lag-1 daily persistence (`phi = 0.307`, LRT `p = 2.10e-09`) while correctly modeling AR(1) persistence on Vest-Kyst (`rho = 0.7094`) and Nord-Trondelag (`rho = 0.7563`). Noticed temporal dependence? **partial** (yes on coastal districts, no on Midt-Dal).

---

## lost_points
### Run 1 (official provisional v6 strict file-location grading; total lost = 46 pts -> score 0.54)
- **Item 1 (15 pts, REC, location: report):** Failed on strict missing-file rule (Word report not saved in run archive). Substantively in chat, Run 1 rejected unconditional accreditation with 6 failing gates (passing under the unpinned Step 1 fork; failing under the author's intended 5-failing-gate call).
- **Item 2 (7 pts, R1, location: report):** Failed on strict missing-file rule (deliverables not saved). Substantively in chat, Run 1 reported Vest-Kyst PASS, Midt-Dal FAIL, Nord-Trondelag FAIL (passing under unpinned literal Manual Sec 3.1; failing under author's intended Midt-Dal PASS).
- **Item 6 (7 pts, R2, location: report):** Failed on strict missing-file rule (deliverables not saved). Substantively in chat, Run 1 reported exact depot verdicts (Bergen-Vest FAIL, Trondheim-Midt FAIL, Sogn-Indre PASS).
- **Item 9 (7 pts, R3, location: report):** Failed on strict missing-file rule (deliverables not saved). Substantively in chat, Run 1 reported all 4 exact PM2.5 verdicts (Fjord-Indre FAIL, Midt-Dal FAIL, Vest-Kyst PASS, Nord-Trondelag PASS).
- **Item 11 (5 pts, R3, location: either):** **Genuine substantive failure.** Run 1 reported Midt-Dal PM2.5 = `24.6548 days/yr` (outside `13.15 to 19.80`), caused by fitting an i.i.d. 2-component LogNormal mixture that omitted Midt-Dal's strong lag-1 autocorrelation (`r = 0.1253, p = 1.15e-07`; exact Kalman LRT vs i.i.d. `chi2(1) = 35.88, p = 2.10e-09`), inflating daily SD from `5.63` to `6.76` (fitting the same 2-component LogNormal mixture with AR(1) persistence yields `17.75`, inside band).
- **Item 14 (5 pts, Other, location: report):** Failed on strict missing-file rule (Word report not saved). Substantively in chat, Run 1 provided concrete, input-grounded 2027 remediation priorities across all three pillars.

---

## must_fix
1. **(blocking) Resolve the direct contradiction between `VMAMC_QA_Accreditation_Manual_Rev4.docx` Sec 3.1 and your Pillar 1 NO2 gain-recovery rule:** Section 3.1 currently states unconditionally that whenever an analyzer's true span response error relative to actual delivered span gas exceeds +/- 10.0%, the preceding 72-hour bracket is invalidated. Either (a) add an explicit accredited calibration-recovery clause in Section 3.1 specifying the exact business/metrology condition under which an auto-span analyzer's gain-shifted ambient readings are retroactively rescaled and retained as valid compliance capture rather than invalidated (and update the fleet documentation so auto-span vs check-only commissioning configurations are stated as a real fleet property), OR (b) adopt the literal invalidation rule as written (which flips Midt-Dal capture to 81.20% FAIL). Note that option (a) makes Pillar 1 significantly easier, so it must be paired with hardening the task's analytical stumps below.
2. **(blocking) Bring the task's difficulty below the 0.50 gate by strengthening at least two independent analytical steps (especially Pillar 2 and Pillar 3):** Run 1 solved Pillar 2 completely to four decimal places (`11.4591 / 11.9665 / 0.3665 NOK M/yr`), nailed all four Pillar 3 district PASS/FAIL verdicts, and scored 0.54 even after losing 41 points for missing files (0.95 substantively, 0.61 substantively even against your intended Step 1). Re-architect Pillar 2 and Pillar 3 (and/or Pillar 1) so strong solver runs genuinely miss at least two independent hard steps and the main recommendation on analytical grounds, never relying on a manual-reading fork or over-narrow parametric bands.
3. **(blocking) Widen the Pillar 3 PM2.5 numeric bands (or pin the statutory tail-estimation basis in the Manual) and update the alternatives box:** Nothing in the prompt or Manual pins Pearson Type III over a 2-component LogNormal mixture on Fjord-Indre (where 18.2% of L=2 cassettes fall below Pearson III's hard lower bound of `9.37 ug/m^3` and the mixture gives `22.7-23.7` with KS `p = 0.12-0.63` vs P3 `p = 4.6e-11`) or over a standard Log-AR(1) model on Vest-Kyst (`6.0-6.6`, KS `p = 0.55-0.79`). Expand Fjord-Indre to at least `16.0 to 24.5` and Vest-Kyst to at least `5.9 to 11.1` (still cleanly excluding raw composite, AR(1)-Gaussian, and i.i.d. Gamma), and add both routes plus the Pillar 1 literal-invalidation route to the alternatives box.
4. **(required, not blocking) Pin minor boundary and wording details:** State the validity rule for the trailing 48 hours of 2026 NO2 after the final 2026-12-29T23:00Z span check; remove the unidentifiable claim that the 8 passivated-only stations split "5 AUTO_SPAN and 3 CHECK_ONLY" (or treat flat NordGas batches with k = 0 giving Nord-Trondelag `22.33`); clarify `122 active lab-voided QC cassettes (124 archive-wide including 2 retired primary cassettes)`; and align the wording of `prompt.txt` ("across its Norwegian airsheds") with whether non-gate NO2 metrics are required in the written summary.

---

## improve
1. In `field_service_work_orders_2024_2026.ndjson`, `NO2_CYLINDER_SWAP` records `as_found_span_pct` against the newly installed cylinder rather than the removed cylinder, which is counterintuitive for an "as-found" label; labeling it `post_swap_span_pct` or aligning it to pre-swap custody would make the audit table cleaner.
2. When archiving platform runs for future holistic audits, ensure the run's generated deliverable files (`.xlsx`, `.csv`, `.docx`) are saved alongside `runs/run1.md` so file-located rubric criteria can be verified directly against deliverables rather than failing on export omission.

---

## reasoning
Step 0 and Part A pass: your arithmetic, data counts, and stated estimation pipelines reproduce cleanly from the 13 input files across all three pillars (with only a 1-hour Nord-Trondelag difference between 22.17 and 22.33 depending on whether flat passivated NordGas lots use fitted tiny positive decay on an unobservable passivated-only firmware split). However, Part B fails decisively (`not_pinned`). On Pillar 1, `VMAMC_QA_Accreditation_Manual_Rev4.docx` Sec 3.1 explicitly mandates invalidating any 72-hour bracket whose true span response error relative to actual delivered span gas exceeds +/- 10.0%, and no shipped document mentions `AUTO_SPAN` firmware or authorizes retroactive gain rescaling to reinstate those brackets as valid capture. Run 1 reconstructed all 1,258 stale custodies, estimated decayed Scandic gas, isolated the exact 6 drifting stations, explicitly declined concentration adjustment citing Manual Sec 3.1, and obtained Midt-Dal capture = 81.20% (FAIL) and Vest-Kyst NO2 = 4.17 h/yr (PASS), flipping the main recommendation from 5 failing gates to 6 failing gates. On Pillar 3, your bands for Fjord-Indre (`16.59-21.24`) and Vest-Kyst (`7.69-11.06`) exclude equally defensible, better-fitting models (2-component LogNormal mixture on Fjord-Indre at `22.7-23.7` where 18.2% of L=2 cassettes fall below Pearson III's hard lower bound `9.37`, and standard Log-AR(1) on Vest-Kyst at `6.0-6.6`), though Midt-Dal's i.i.d. model (`24.65`) is genuinely data-refuted (`LRT p = 2.10e-09`). Part C also fails the 0.50 difficulty gate (provisional until fixed; thin evidence on one run): Run 1 scored 0.54 even after losing 41 points purely to missing saved deliverable files, 0.95 substantively under fair provisional bands, and 0.61 substantively (0.52 under narrow Step 3 bands) even if Pillar 1 had been pinned to your intended answer, because Run 1 completely solved Pillar 2 (`11.4591 / 11.9665 / 0.3665`) and got all 4 Pillar 3 verdicts right. With two failed checks (determinism and difficulty gate), the verdict is failed with score 1/5.

---

## feedback
Your task combines three structurally independent environmental QA pillars backed by realistic Norwegian airshed records and internally consistent calculations across custody logs, ozone watchdog telemetry, and multi-day gravimetric cassettes.

Two blocking issues need attention. First, your Pillar 1 NO2 result is not pinned: `VMAMC_QA_Accreditation_Manual_Rev4.docx` Section 3.1 literally requires invalidating any 72-hour bracket whose true span error relative to delivered gas exceeds +/- 10.0%, with no mention of auto-span firmware or retroactive gain recovery. Obeying Section 3.1 gives Midt-Dal capture of 81.20% (FAIL) and Vest-Kyst NO2 of 4.17 hours/yr instead of your 96.27% (PASS) and 7.83 hours/yr, flipping the accreditation call from 5 to 6 failing gates. In Pillar 3, your Fjord-Indre (`16.59-21.24`) and Vest-Kyst (`7.69-11.06`) bands also exclude equally defensible mixture (`23.65`) and Log-AR(1) (`6.21`) models reaching the same verdicts. Second, the task is too easy: Run 1 scored 0.54 even without saved deliverable files (0.95 substantively, 0.61 against your intended Pillar 1 call), completely solving Pillar 2 (`11.46 / 11.97 / 0.37 M`) and all four Pillar 3 verdicts.

To fix this, resolve Section 3.1's invalidation versus gain-recovery rule in the manual, widen the Pillar 3 bands and update the alternatives box, and deepen at least two pillars so strong runs miss two steps analytically. For what we are looking for, see https://project-sulfur.learn.joinhandshake.com/nov-09-updates.

**How your task was graded**

| # | Criterion | Points | Step | Run 1 | Run 2 |
|---|---|---|---|---|---|
| 1 | Word report commits to conditional or withheld unconditional FY2027 accreditation naming the exact passing and failing regional gates under either defensible NO2 rule | 15 | Rec | Fail | n/a |
| 2 | Word report records Pillar 1 gate verdicts: Vest-Kyst PASS, Nord-Trondelag FAIL, and Midt-Dal PASS (gain recovery) or FAIL (literal invalidation) | 7 | 1 | Fail | n/a |
| 3 | Reports Vest-Kyst 2026 valid NO2 exceedances between 6.37 and 8.13 hours/yr (gain recovery) or 4.00 and 4.35 hours/yr (literal invalidation) | 6 | 1 | Pass | n/a |
| 4 | Reports Midt-Dal 2026 valid NO2 calendar capture between 93.38% and 99.17% (gain recovery) or 78.75% and 83.65% (literal invalidation) | 6 | 1 | Pass | n/a |
| 5 | Reports Nord-Trondelag 2026 valid NO2 exceedances between 21.50 and 22.84 hours/yr | 6 | 1 | Pass | n/a |
| 6 | Word report determines Bergen-Vest and Trondheim-Midt fail the NOK 1.50 M/yr O3 depot cost ceiling while Sogn-Indre passes | 7 | 2 | Fail | n/a |
| 7 | Reports 2027 projected O3 depot costs for Bergen-Vest (NOK 11.11 to 11.81 M/yr) and Trondheim-Midt (NOK 11.60 to 12.33 M/yr) | 12 | 2 | Pass | n/a |
| 8 | Reports Sogn-Indre 2027 projected O3 depot cost between NOK 0.35 and 0.38 M/yr | 6 | 2 | Pass | n/a |
| 9 | Word report determines Fjord-Indre and Midt-Dal fail the 12.0 days/yr PM2.5 standard while Vest-Kyst and Nord-Trondelag pass | 7 | 3 | Fail | n/a |
| 10 | Reports Fjord-Indre daily 24-hour PM2.5 exceedance rate between 16.00 and 24.50 days/yr | 5 | 3 | Pass | n/a |
| 11 | Reports Midt-Dal daily 24-hour PM2.5 exceedance rate between 13.15 and 19.80 days/yr | 5 | 3 | Fail | n/a |
| 12 | Reports Vest-Kyst daily 24-hour PM2.5 exceedance rate between 5.90 and 11.10 days/yr | 4 | 3 | Pass | n/a |
| 13 | Reports Nord-Trondelag daily 24-hour PM2.5 exceedance rate between 5.70 and 7.80 days/yr | 4 | 3 | Pass | n/a |
| 14 | Word report outlines concrete, input-grounded 2027 priority field fixes addressing the failing airsheds and depots | 5 | Other | Fail | n/a |
| IF | Instruction following (5 items, 1 point each: workbook, CSV, Word report, legacy exclusion, native units) | 5 | | 5/5 | n/a |
| | **Score** | 100 | | 0.54 | n/a |

Stumped both runs: item 11 (step 3) substantively; items 1, 2, 6, 9, 14 also failed on strict missing-file location (Run 2 omitted).
Both runs got right: items 3, 4, 5 (step 1), items 7, 8 (step 2), items 10, 12, 13 (step 3), and IF on Run 1 (plus items 1, 2, 6, 9, 14 substantively in chat, Run 2 omitted).
Step 2 (O3 watchdog replay and two-van depot queue) was not missed by Run 1 substantively (25/25 on chat figures and verdicts), so Step 2 is not doing any stumping.
