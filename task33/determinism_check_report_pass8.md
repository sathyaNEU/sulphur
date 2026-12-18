# Task 33 Determinism Audit Report (Pass 8: Prompt Reframe Verification)

- **Task:** `task33` (Vest-Midt Airshed Monitoring Cooperative FY2027 Automated Telemetry QA Accreditation)
- **Mode:** Determinism (Holistic Audit v6 pre-platform pass: Step 0, Part A, Part B, Gates A to E; strict workspace isolation)
- **Workspace:** `/tmp/holistic-task33-determinism-jecplziu` (`python3 .claude/skills/determinism-check/holistic.py task33 --mode determinism`, exit 0, 13 input files)
- **Client Audit Spec:** `guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`
- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

---

## 1. Manifest MD5 Verification

Exact MD5 checksums verified identically against both `/tmp/holistic-task33-determinism-jecplziu/manifest.json` and `md5sum`:

| Artifact | Verified MD5 | Match |
|---|---|---|
| `task33/prompt.txt` | `a3930028d05d1c07291673db51b07129` | Exact match |
| `task33/target.zip` | `760ff60a137d0042b47015af20a99a79` | Exact match |
| `task33/submission.md` | `1b0873ff6d075cedf880f1a34a39cd8d` | Exact match |

Answer fields audited in workspace: `final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths` (`left_out_of_the_audit: ["tags"]`, `prompt_rewritten: false`).

---

## 2. Step 0: Pre-Flight

- **Answer present:** PASS. Final Recommendation, Supplementary Answers (including all 3 deliverable summaries and all 10 regional gate figures/bands/verdicts), Step-by-Step (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (6 valid routes + 2 tempting wrong approaches) are all populated with computed figures.
- **Inputs belong to this task:** PASS. All 13 input files in `inputs/` match Vest-Midt Airshed Monitoring Cooperative (VMAMC), its 24 active + 2 retired Norwegian stations (`STN-BRY`, `STN-KVA`), 4 airshed districts (`Vest-Kyst`, `Fjord-Indre`, `Midt-Dal`, `Nord-Trondelag`), 3 regional service depots (`Bergen-Vest`, `Trondheim-Midt`, `Sogn-Indre`), 2024 to 2026 telemetry/work-order/sampler archives, and FY2027 accreditation standards (`EN-14211`, `EN-14625`, `EN-12341`, `EU Directive 2024/2881`).

---

## 3. Part A: Solution Correctness and Gate A (Independent Derivation)

Every deciding figure was derived independently in `work/` (`python3 -I`) from the 13 shipped files before comparing against the author's written answer.

| Gate Code | Pillar / Metric | Statutory Standard | Independent Derivation | Author Value (Band) | Author / Derived Call | Agreement |
|---|---|---|---|---|---|---|
| `P1_VestKyst_NO2_Excd` | NO2 valid exceedances (> 200.0 ug/m^3) | <= 18.0 h/yr | 7.83 h/yr | 7.83 h/yr (6.37 to 8.13) | PASS / PASS | Exact |
| `P1_MidtDal_NO2_Capt` | NO2 valid calendar capture (of 8,760 h) | >= 90.0% | 96.27% | 96.27% (93.38% to 99.17%) | PASS / PASS | Exact |
| `P1_NordTrond_NO2_Excd` | NO2 valid exceedances (> 200.0 ug/m^3) | <= 18.0 h/yr | 22.17 h/yr (22.33 flat passivated) | 22.17 h/yr (21.50 to 22.84) | FAIL / FAIL | Exact (both in band) |
| `P2_BergenVest_O3_Cost` | 2027 O3 watchdog depot QA cost | <= NOK 1.50 M/yr | NOK 11.46 M/yr (508t + 24f) | NOK 11.46 M/yr (11.11 to 11.81) | FAIL / FAIL | Exact |
| `P2_TrondMidt_O3_Cost` | 2027 O3 watchdog depot QA cost | <= NOK 1.50 M/yr | NOK 11.97 M/yr (567t + 24f) | NOK 11.97 M/yr (11.60 to 12.33) | FAIL / FAIL | Exact |
| `P2_SognIndre_O3_Cost` | 2027 O3 watchdog depot QA cost | <= NOK 1.50 M/yr | NOK 0.36 to 0.37 M/yr (135 to 136t + 16f) | NOK 0.36 M/yr (0.35 to 0.38) | PASS / PASS | Exact (in band) |
| `P3_FjordIndre_PM25_Days` | Daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 days/yr | 19.65 days/yr (19.25 to 20.42 WLS range) | 19.63 days/yr (16.59 to 21.24) | FAIL / FAIL | Agree (in band) |
| `P3_MidtDal_PM25_Days` | Daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 days/yr | 16.45 days/yr (16.41 to 16.45 WLS range) | 16.45 days/yr (13.15 to 19.71) | FAIL / FAIL | Exact |
| `P3_VestKyst_PM25_Days` | Daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 days/yr | 8.49 days/yr (8.00 to 8.63 WLS range) | 8.63 days/yr (7.69 to 11.06) | PASS / PASS | Agree (in band) |
| `P3_NordTrond_PM25_Days` | Daily 24h PM2.5 (> 25.0 ug/m^3) | <= 12.0 days/yr | 6.19 days/yr (6.14 to 6.31 WLS range) | 6.20 days/yr (5.90 to 7.72) | PASS / PASS | Exact |

**Committed overall call:** Issue conditional FY2027 automated telemetry accreditation certifying the 5 passing regional gates (`Vest-Kyst NO2`, `Midt-Dal NO2 capture`, `Sogn-Indre O3 depot`, `Vest-Kyst PM2.5`, `Nord-Trondelag PM2.5`) and mandating corrective remediation on the 5 failing gates (`Nord-Trondelag NO2`, `Bergen-Vest O3 depot`, `Trondheim-Midt O3 depot`, `Fjord-Indre PM2.5`, `Midt-Dal PM2.5`), rejecting unconditional network-wide accreditation.

**Supporting intermediate checks verified from raw files:**
- Pillar 1: 24 continuously active stations (`STN-BRY`, `STN-KVA` decommissioned in 2025 with 0 rows in 2026); 26 bench FTIR re-assays giving exponential decay `k = 0.3376/yr` (`GB-2025-07`) and `k = 0.4192/yr` (`GB-2025-11`); 1,258 stale 2026 logger cylinder strings superseded by `field_service_work_orders_2024_2026.ndjson`; 16 decay-exposed stations cleanly separate into 6 `AUTO_SPAN` and 10 `CHECK_ONLY` units; 143 non-fault-audit 2026 portable-reference visits (95 valid quarterly audits + 48 swap verifications) reduce closure RMS to `2.80%` (author `2.79%`) vs `22.81%` raw and `27.65%` (author `27.61%`) uniform deflation.
- Pillar 2: 151 historically flagged O3 days across 2024 to 2026 show exact zero baseline update (`RMS = 0.00000 ug/m^3` vs `1.3997 ug/m^3` non-frozen EWMA); 2024 to 2025 unflagged transition OLS recovers `lam_m = 0.05505` and `lam_v = 0.04498` with `3.50 ug/m^3` z-score SD floor (`0` alert mismatches across 25,925 active historian rows and `0.0287 ug/m^3` SD RMS, matching the theoretical `0.1/sqrt(12) = 0.0289` 1-decimal rounding floor); 64 active 2026 UV-lamp faults (`24` Bergen-Vest, `24` Trondheim-Midt, `16` Sogn-Indre); 2026 ticket queues match (`508`, `567`, `135` to `136`).
- Pillar 3: 7,067 valid active `PRIMARY` quartz cassettes (`124` lab-voided QC cassettes excluded: 122 `COLOCATED_QA` + 2 retired voids); exact irregular-block AR(1) Kalman likelihood (verified to `2.84e-14` against dense Cholesky) recovers `phi = 0.100` (Fjord-Indre), `0.307` (Midt-Dal), `0.705` (Vest-Kyst), and `0.768` (Nord-Trondelag) with relative block-variance closure RMS `0.105` (vs `0.309 to 0.373` i.i.d.) and multi-length block-skewness closure RMS `0.214 to 0.324` (vs `1.238` symmetric AR(1)-Gaussian).
- Internal consistency: All 10 figures, units, thresholds, PASS/FAIL statuses, and deliverable specifications (`vmamc_qa_conformance_audit_2026.xlsx`, `vmamc_conformed_network_qa_2026.csv` with `10 + 24*3 = 82` rows, `vmamc_auto_qa_determination_2027.docx`) agree cleanly across Final Recommendation, Supplementary Answers, Step-by-Step, and Combine.

---

## 4. Gate E: Literal Prompt-Instruction Replay (Updated `prompt.txt`)

Exact text of updated `task33/prompt.txt` (`a3930028d05d1c07291673db51b07129`):

> What are Vest-Midt Airshed Monitoring Cooperative's calibrated 2026 NO2 exceedance hours and valid capture, modeled 2027 ozone watchdog depot costs, and estimated daily 24-hour PM2.5 exceedance rates across its Norwegian airsheds? Build an Excel workbook from the 2024 to 2026 sensor and sampler records to determine where the network clears or misses 2027 monitoring standards, plus a CSV for the regional air-quality database. Engineering needs a short Word report covering the regional determinations and priority field fixes for 2027.

| Prompt Clause | Literal Solver Action | Author Answer Alignment | Gate E Status |
|---|---|---|---|
| "What are Vest-Midt Airshed Monitoring Cooperative's calibrated 2026 NO2 exceedance hours and valid capture..." | Reads `VMAMC_QA_Accreditation_Manual_Rev4.docx` and `inspectorate_2027_filing_notice.eml`, reconciles cylinder metrology/custody and analyzer span behavior across 2026 active sites, reports calibrated regional NO2 exceedance hours (> 200.0 ug/m^3, <= 18.0 h/yr) and valid calendar capture (>= 90.0% of 8,760 h). | Exact match on all 3 Pillar 1 gates (`Vest-Kyst 7.83 h/yr PASS`, `Midt-Dal 96.27% PASS`, `Nord-Trondelag 22.17 h/yr FAIL`). Non-gated NO2 district cells also clear cleanly (`Fjord-Indre 0.83 h/yr, 95.94%`; `Vest-Kyst 96.16%`; `Midt-Dal 8.17 h/yr`; `Nord-Trondelag 95.99%`), so evaluating all 4 airsheds yields the exact same failing NO2 gate (`Nord-Trondelag`). | PASS |
| "...modeled 2027 ozone watchdog depot costs..." | Recovers PLC watchdog baseline dynamics from `daily_o3_watchdog_historian_2024_2026.csv`, replays proposed 2027 threshold (`1.98`) from commissioning through 2026-12-31, simulates two-van FIFO depot queues with 2026 UV-lamp faults against `<= NOK 1.50 M/yr` across all 3 depots. | Exact match on all 3 Pillar 2 gates (`Bergen-Vest NOK 11.46 M/yr FAIL`, `Trondheim-Midt NOK 11.97 M/yr FAIL`, `Sogn-Indre NOK 0.36 M/yr PASS`). | PASS |
| "...and estimated daily 24-hour PM2.5 exceedance rates across its Norwegian airsheds?" | Estimates EU Directive 2024/2881 daily 24-hour PM2.5 exceedance days (> 25.0 ug/m^3, <= 12.0 days/yr) from the valid multi-day gravimetric cassette archive across all 4 Norwegian airsheds. | Exact match on all 4 Pillar 3 gates (`Fjord-Indre 19.63 FAIL`, `Midt-Dal 16.45 FAIL`, `Vest-Kyst 8.63 PASS`, `Nord-Trondelag 6.20 PASS`). | PASS |
| "Build an Excel workbook from the 2024 to 2026 sensor and sampler records to determine where the network clears or misses 2027 monitoring standards..." | Produces formula-linked Excel audit workbook (`vmamc_qa_conformance_audit_2026.xlsx`) tying the 2024 to 2026 active-station records to the 10 statutory gates and conditional 5 PASS / 5 FAIL network determination. | Exact match with deliverable 3 in `inspectorate_2027_filing_notice.eml` and `submission.md`. | PASS |
| "...plus a CSV for the regional air-quality database." | Produces conformed CSV (`vmamc_conformed_network_qa_2026.csv`) structured for direct regional compliance database ingestion covering all 10 regional gates and 24 active stations. | Exact match with deliverable 2 in `inspectorate_2027_filing_notice.eml` and `submission.md`. | PASS |
| "Engineering needs a short Word report covering the regional determinations and priority field fixes for 2027." | Produces concise Word report (`vmamc_auto_qa_determination_2027.docx`) stating the 10 regional determinations (5 PASS / 5 FAIL) and prioritized 2027 field remediation fixes for failing airsheds/depots. | Exact match with deliverable 1 in `inspectorate_2027_filing_notice.eml` and `submission.md`. | PASS |

**Population as named check:** The prompt asks for VMAMC's Norwegian airsheds from 2024 to 2026 records against 2027 monitoring standards; both `VMAMC_QA_Accreditation_Manual_Rev4.docx` Section 1 and `inspectorate_2027_filing_notice.eml` pin the active compliance population to the 24 stations active through 2026 (excluding legacy stations `STN-BRY` and `STN-KVA` retired in 2025). Even if retired stations were erroneously retained, they have zero 2026 NO2/O3 records and leave PM2.5 squarely in band (`Fjord-Indre 19.83 FAIL`, `Vest-Kyst 8.09 PASS`).

**Method/trap giveaway check on updated prompt:** The reframed wording ("calibrated 2026 NO2 exceedance hours and valid capture", "modeled 2027 ozone watchdog depot costs", "estimated daily 24-hour PM2.5 exceedance rates", "2024 to 2026 sensor and sampler records", "regional determinations and priority field fixes for 2027") uses standard environmental-science phrasing and leaks ZERO analytical mechanisms (no mention of cylinder wall-adsorption decay, stale logger serials, dual firmware, baseline freeze, two-van FIFO saturation, Kalman AR(1), skewness, or Pearson Type III).

---

## 5. Gate B: Grounded Facts, Vocabulary Match, and Giveaway Scan

- **All statutory thresholds, constants, and operational rules located in shipped files:** Verified across full XML extraction of `VMAMC_QA_Accreditation_Manual_Rev4.docx` (paragraphs, footer, and both embedded tables), `inspectorate_2027_filing_notice.eml`, `station_master_registry_2026.json`, `calibration_lab_technical_memo_2025.txt`, and `field_ops_handoff_notes_2024_2026.txt`. Every constant used by the author (`200.0 ug/m^3`, `18.0 h/yr`, `90.0%`, `8,760 h`, `400.0 ug/m^3`, `+/- 10.0%`, `72 hours`, `3.10`, `1.98`, `NOK 1.50 M/yr`, `2` vans, `08:00 UTC`, `2-day` cooldown, `6.5 hours`, `NOK 2,400`, `24.0-hour` SLA, `NOK 1,450/hr`, `25.0 ug/m^3`, `12.0 days/yr`) appears verbatim in the shipped manual and/or filing notice.
- **Gate B action-vocabulary grep:** Every operative decision term in `Final Recommendation` (`FY2027`, `automated telemetry accreditation`, `conditional`/`unconditional accreditation`, `remediation`, `calibration vans`, `cylinder custody`, `watchdog`, `queue`, `gravimetric`, plus all 7 district/depot names and 10 gate metrics) matches verbatim across the shipped documents. Explanatory diagnostic terms (`dual-firmware`, `AUTO_SPAN`, `CHECK_ONLY`, `deconvolving`) describe analytical mechanisms discovered from the data rather than ungrounded remediation actions.
- **Ancillary distractors verified non-contradictory:** `ambient_meteorology_precip_2024_2026.tsv` (26,762 rows) and `station_shelter_hvac_telemetry_2024_2026.json` (894 monthly shelter rows; rack temperatures 18.8 to 24.7 C) lie explicitly outside the three regulated pollutant programs per Manual Section 1 and introduce no contradicting rule or hidden failure.
- **Giveaway scan:** Zero golden gate values, zero decay rates/EWMA weights, zero verdict counts (`5 PASS / 5 FAIL`), and zero analytical method names appear in any prose document, XML metadata (`docProps/core.xml`, `docProps/app.xml`, `word/footer1.xml`), JSON header, or work-order summary.
- **Zero template closeout (Rule 8):** Scanned all author answer fields in workspace (`audit_prompt.md` lines 75 to 141): zero occurrences of `F1`/`F2`/`F3`, closed-archive checklists, drop-one lattice, Cartesian method grid, `0/N flips`, or em dashes.

---

## 6. Part B: Fork Table, Strongest Rivals, Box Verification, and Seed Check

All 19 alternatives below were executed directly in code (`work/derive_p1_full.py`, `work/derive_p2.py`, `work/derive_p3.py`, `work/check_p3_fast.py`, `work/check_extra_forks.py`, `work/check_strongest_rivals.py`):

| # | Pillar / Dimension | Alternative / Fork | Source | Computed Figures (from code) | Leaves Band? | Call Flips? | Pin or Status |
|---|---|---|---|---|---|---|---|
| 1 | P1: Functional form | Linear-in-age NO2 cylinder batch decay | Box valid route 1 | VK 6.67, MD 96.05% to 96.14%, NT 22.33 | No | No | Valid route; preserves all 3 P1 calls |
| 2 | P1: Estimator | Robust median batch decay rate | Box valid route 2a | VK 7.83, MD 96.27%, NT 22.33 | No | No | Valid route; preserves all 3 P1 calls |
| 3 | P1: Age reference | Mid-bracket (-36h) or start-bracket (-71h) cylinder age | Box valid route 2b / choice point | VK 7.83, MD 96.27%, NT 22.33 | No | No | Valid route; preserves all 3 P1 calls |
| 4 | P1: Strongest rival | Free-intercept exponential fit `C0 * exp(-k*t)` | Strongest rival (P1) | VK 7.50, MD 96.27%, NT 22.33 | No | No | Agrees inside all bands; same calls |
| 5 | P1: Boundary (tail) | Dec 30 to 31 (48h after last 72h check) invalidated vs uninvalidated | Choice point (boundary) | VK 7.83, MD 95.73% vs 96.27%, NT 21.17 vs 22.17 | NT 21.17 slightly below 21.50 | No (FAIL >> 18.0) | Manual Sec 3.1: invalidates preceding 72h only when check exceeds +/- 10% |
| 6 | P1: Denominator | Valid capture over non-null observed hours instead of 8,760 calendar hours | Choice point (denominator) | MD 98.81% vs 96.27% | No (in 93.38 to 99.17%) | No | Pinned by Manual Sec 2 & 3.1: "8,760-hour annual calendar denominator" |
| 7 | P1: Wrong approach | Raw 72h NO2 span flags (no cylinder/firmware reconciliation) | Box wrong approach 1 | VK 84.50 (FAIL), MD 25.38% (FAIL), NT 14.17 (PASS) | Yes | Yes (3 P1 gates) | Data-pinned: portable-ref closure RMS 22.81% vs 2.80%; Manual Sec 3.1 custody/true delivered gas |
| 8 | P1: Wrong approach | Uniform deflation across all stations (including CHECK_ONLY) | Box wrong approach 2 | VK 6.83 (PASS), MD 96.27% (PASS), NT 14.33 (PASS) | Yes | Yes (NT flips) | Data-pinned: portable-ref closure RMS 27.65% vs 2.80% |
| 9 | P2: Estimator | Median-ratio O3 EWMA recovery with 30-day warmup | Box valid route 3 | BV 11.46, TM 11.97, SI 0.37 | No | No | Valid route; preserves all 3 P2 calls |
| 10 | P2: Window / estimator | 2025-only OLS or Huber robust O3 EWMA recovery | Box valid route 4 | BV 11.46, TM 11.97, SI 0.37 | No | No | Valid route; preserves all 3 P2 calls |
| 11 | P2: Strongest rival | Full-trajectory joint NLS of `(lam_m, lam_v, sd_floor)` across 24 sites | Strongest rival (P2) | `0.05500, 0.04500, 3.5000` -> BV 11.46, TM 11.97, SI 0.37 | No | No | Recovers exact controller parameters; same calls |
| 12 | P2: State clamping / ties | Clamping variance state `v >= 3.5^2` / reverse tie-break / carry Dec 2025 backlog | Choice point (boundary/ties) | Clamped `v`: BV 11.04, TM 11.64, SI 0.36; rev ties: TM 11.93; Dec-25 carry: identical | Clamped `v` BV 11.04 (-0.07 below band) | No (BV >> 1.50) | Unclamped `v` data-forced: 0 vs 8 historical 3.10 mismatches, 0.0287 vs 0.0632 SD RMS, 14 CSV rows < 3.5 |
| 13 | P2: Trigger sidedness | Two-sided `|z| > 1.98` alert instead of upper one-sided `z > 1.98` | Choice point (definition) | BV 11.91 (FAIL), TM 12.30 (FAIL), SI 0.96 (PASS) | SI 0.96 > 0.38 | No (all 3 calls hold) | Pinned by Manual Sec 3.2 ("above the station's rolling SCADA baseline") and historian (0 negative flags; 19 unflagged z < -3.10) |
| 14 | P2: Wrong approach | Static historical O3 baselines / non-frozen EWMA / freeze without 2-van FIFO queue | Box wrong approaches 1 & 2 | Static: 0.23/0.21/0.22; No-freeze: 0.22/0.20/0.20; No-queue: 1.28/1.42/0.36 | Yes | Yes (BV & TM flip) | Data-pinned (0.00000 vs 1.400 ug/m^3 freeze check) + Manual Sec 3.2 explicit 2-van FIFO queue & SLA rules |
| 15 | P3: Tail family | Shifted LogNormal and Shifted Inverse-Gaussian on Kalman cumulants | Box valid route 5 | FI 17.13 to 19.13, MD 14.25 to 15.42, VK 7.77 to 8.38, NT 6.14 to 6.34 | No | No | Valid route; preserves all 4 P3 calls |
| 16 | P3: Estimation + Seeds | WLS block-moment + Gamma-AR(1) simulation at seeds `77`, `101`, `2027` | Box valid route 6 / seeds | FI 19.33 to 19.64, MD 15.83 to 15.95, VK 8.35 to 8.59, NT 6.18 to 6.43 (Kalman); WLS all same calls | No | No | Seed 77 stated in blocks; calls identical across all 3 seeds |
| 17 | P3: Scope / aggregation | 2026-only cassettes / station-level Kalman averaged / incl. retired `STN-BRY`, `STN-KVA` | Choice point (window/unit/pop) | 2026-only: 20.16/14.66/9.02/6.91; Station-avg: 19.79/16.07/7.71/6.20; Incl. retired: FI 19.83, VK 8.09 | No | No | All 3 variants land inside bands with identical 4 calls; active-only & multi-year pinned by Manual Sec 1 & 3.3 |
| 18 | P3: Strongest rival | Unshifted LogNormal / Unshifted Gamma on Kalman `(mu, sigma)` | Strongest rival (P3) | Unsh-LN: 18.87/13.58/6.60/6.16; Unsh-Gam: 18.65/12.28/5.13/4.75 | VK below band | No (all 4 calls hold) | Refuted on inland skewness by block-skewness closure RMS (`0.780`/`0.719` vs `0.214 to 0.324`); still keeps all 4 calls |
| 19 | P3: Wrong approach | Raw cassette thresholding / symmetric AR(1)-Gaussian / i.i.d. Gamma MLE | Box wrong approaches 1 & 2 | Raw: 3.77/4.05/2.83/3.16; Gauss: 11.44/6.05/2.14/1.99; iid-Gam: 17.19/17.68/23.90/26.42 | Yes | Yes (2 P3 gates each) | Pinned by EU 2024/2881 daily 24h basis (Manual Sec 3.3), block-skewness closure (0.283 vs 1.238), and block-variance closure (0.105 vs 0.309) |

**Margin summary:** Every single one of the 10 regional gates sits clear of its statutory line across all defensible variants with wide operational margins:
- Pillar 1: Vest-Kyst `6.67 to 7.83` vs `<= 18.0 h/yr` (gap `>= 10.17 h/yr`), Midt-Dal `96.05% to 96.27%` vs `>= 90.0%` (gap `>= 6.05 pct pts`), Nord-Trondelag `22.17 to 22.33` vs `<= 18.0 h/yr` (gap `>= 4.17 h/yr`).
- Pillar 2: Bergen-Vest `NOK 11.46 M/yr` vs `<= 1.50` (gap `9.96 M/yr`), Trondheim-Midt `NOK 11.93 to 11.97 M/yr` vs `<= 1.50` (gap `>= 10.43 M/yr`), Sogn-Indre `NOK 0.36 to 0.37 M/yr` vs `<= 1.50` (gap `>= 1.13 M/yr`).
- Pillar 3: Fjord-Indre `17.13 to 20.54` vs `<= 12.0` (gap `>= 5.13 days/yr`), Midt-Dal `14.25 to 16.46` vs `<= 12.0` (gap `>= 2.25 days/yr`), Vest-Kyst `7.71 to 9.02` vs `<= 12.0` (gap `>= 2.98 days/yr`), Nord-Trondelag `6.14 to 6.91` vs `<= 12.0` (gap `>= 5.09 days/yr`).

**Convention check & blocks rebuild check:** Every deciding convention is either explicitly stated in `VMAMC_QA_Accreditation_Manual_Rev4.docx` / `inspectorate_2027_filing_notice.eml` or uniquely forced by empirical data identities (`0` historical O3 alert mismatches, `2.80%` portable-reference audit closure, exact block-variance and block-skewness scaling). Zero unstated or contradicted rules found.

**Non-blocking improvement note:** Under Pillar 2, the Step-by-Step notes the `3.50 ug/m^3` standard-deviation floor; in the historian data, the floor applies at z-score evaluation (`max(3.50, sqrt(v))`) rather than clamping the internal EWMA variance state `v` (uniquely evidenced by 14 missing-day rows with `o3_ref_sd = 3.1 to 3.4` and 0 vs 8 historical alert mismatches). Even under a clamped variance state, every depot verdict remains unchanged (`11.04`, `11.64`, `0.36`).

---

## 7. Final Determination

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Correctness:** All 10 regional gate figures, bands, intermediate checks, and the conditional 5 PASS / 5 FAIL call reproduce independently from the shipped files.
- **Unpinned forks:** `0`
- **Giveaways / Template closeout:** `0`
- **Required fixes:** `None`
