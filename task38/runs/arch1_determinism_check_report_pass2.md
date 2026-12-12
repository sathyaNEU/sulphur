# Holistic Audit v6 Determinism Report (Pass 2): task38

In-house pre-platform replay of Holistic Audit v6 (`guidelines/client/quality-checks/holistic-audit-v6-2026-12-07.md`, Step 0, Part A, and Part B, supplemented by Gates A to E of `guidelines/determinism_judge_system_prompt.md`), 2026-12-10; `prompt.txt` `190229a66ed6733d1bdefe60e92b65c5`, `target.zip` `0075ead04e3ff1bcc790c20328c15f27`, `submission.md` `31f3771a08fff052a1cf6d855c8ab0bb`; 17 input files audited from isolated workspace `/tmp/holistic-task38-determinism-l51c0v5j`.

## Executive Verdict and Audit Lines

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: `98` (all 21 hub-channel point estimates and bands, 7 unrounded hub totals, Top-3 #3-vs-#4 margin, 11 conformed record counts and diagnostics, 10 fitted Weibull and MMPP parameters, 3 native falsification checks F1/F2/F3 and 5 composite RMSEs, 12 Step-by-Step and Combine hurried/shortcut figures, 6 Valid Routes with 18 quoted route figures, 2 Tempting Wrong Approaches with 12 quoted totals, 64-variant sensitivity statistics, and ETL shard b5 omission delta)
- **mismatches**: `none` (every deciding figure, all 21 hub-channel rates, all 7 totals, all hurried/shortcut figures, all 5 RMSEs, and both wrong approaches reproduce to 0.00 bps; minor 0.01 bps / 0.0008 rounding tolerances on three illustrative diagnostic/route figures are documented under Part A and affect no graded figure or band)
- **decision_reproduces**: `yes` (exact Top-3 mandatory onsite examination slate `{ODE-FYN, AAR-OST, ESB-VST}` and routine-monitoring remainder `{ROS-SJL, KOL-SYD, CPH-MTR, AAL-NRD}` reproduced independently from `inputs/`, invariant across 1,224 of 1,224 defensible multi-channel rival combinations)
- **determinism**: `pinned`
- **unpinned_forks**: `none`
- **giveaways**: `none`
- **Gates A to E**: Gate A `PASS` | Gate B `PASS` | Gate C `PASS` | Gate D `PASS` | Gate E `PASS`

---

## Step 0: Pre-flight

1. **Answer present**: `PASS`. The author's written answer supplies a concrete Final Recommendation committing to the exact 3-hub examination slate and 4 routine-monitoring hubs, complete Supplementary Questions with all 21 hub-channel bps rates and admissible bands, a labeled Step-by-Step solution (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`) with all computed outputs, and a populated Alternatives box (6 valid routes and 2 tempting wrong approaches).
2. **Inputs belong to this task**: `PASS`. All 17 files in `inputs/` match Kattegat PayRail A/S, Internal Audit Examination Standard `KPR-AML-2027`, the 7 canonical Danish regional clearing hubs (`AAL-NRD`, `AAR-OST`, `CPH-MTR`, `ESB-VST`, `KOL-SYD`, `ODE-FYN`, `ROS-SJL`), legacy pre-2025 identifiers (`DK-NJL-01` through `DK-SJL-07`), and closed clearing books through 31 December 2026.

---

## Part A: Solution Correctness (Gate A)

Every figure below was independently derived in Python (`python3 -I`) directly from the 17 shipped files in `inputs/` before comparing against `submission.md`.

### 1. Primary Hub-Channel Rates, Unrounded Totals, and Examination Call

| Hub | 2027 Vol (DKK bn) | Ch1 Auth (Band) | Ch1 Judge | Ch2 Auth (Band) | Ch2 Judge | Ch3 Auth (Band) | Ch3 Judge | Total Auth | Total Judge (Unrounded) | Status | Match |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| ODE-FYN | 38 | 14.17 (13.05-14.60) | 14.17 | 11.68 (11.15-12.19) | 11.68 | 31.49 (30.55-32.44) | 31.49 | 57.34 (#1) | 57.3400 (#1) | MANDATORY_ONSITE_EXAM | Exact |
| AAR-OST | 58 | 15.20 (14.20-15.65) | 15.20 | 30.34 (28.70-31.28) | 30.34 | 10.62 (10.30-10.94) | 10.62 | 56.15 (#2) | 56.1512 (#2) | MANDATORY_ONSITE_EXAM | Exact |
| ESB-VST | 44 | 34.74 (33.70-35.79) | 34.74 | 7.80 (7.34-8.15) | 7.80 | 12.62 (12.24-13.00) | 12.62 | 55.16 (#3) | 55.1616 (#3) | MANDATORY_ONSITE_EXAM | Exact |
| ROS-SJL | 48 | 22.96 (22.27-24.87) | 22.96 | 13.79 (11.98-14.78) | 13.79 | 9.75 (9.46-10.05) | 9.75 | 46.50 (#4) | 46.5012 (#4) | ROUTINE_MONITORING | Exact |
| KOL-SYD | 40 | 15.22 (14.76-15.68) | 15.22 | 14.53 (13.81-15.59) | 14.53 | 11.36 (11.02-11.70) | 11.36 | 41.11 (#5) | 41.1147 (#5) | ROUTINE_MONITORING | Exact |
| CPH-MTR | 86 | 12.61 (12.23-13.38) | 12.61 | 15.74 (14.94-17.63) | 15.74 | 10.94 (10.61-11.26) | 10.94 | 39.28 (#6) | 39.2800 (#6) | ROUTINE_MONITORING | Exact |
| AAL-NRD | 34 | 12.34 (11.44-12.71) | 12.34 | 8.61 (8.03-9.70) | 8.61 | 7.64 (7.42-7.87) | 7.64 | 28.59 (#7) | 28.5941 (#7) | ROUTINE_MONITORING | Exact |

- **Completeness**: All 21 asked hub-channel rates, all 7 totals, the Top-3 examination slate, and the 3 deliverable descriptions are present and internally consistent across Final Recommendation, Supplementary Questions, Step-by-Step, and Combine.
- **Boundary margin**: `#3 ESB-VST (55.1616) - #4 ROS-SJL (46.5012) = 8.6604 bps` (author: `8.66 bps`). Exact.
- **Grain and reconciliation audit**:
  - Ch1: Deduplicated `tm_structuring_alerts_2024_2026.csv` (`47,388` unique `episode_ref` out of `48,051` rows; `663` duplicate keys with zero value disagreements) plus reconciled companion drop `clearing_drop_b5_20261218.csv` (`33` unique rows paired 1-to-1 with `clearing_drop_a1_20261218.csv`, adding `17` confirmed alerts, of which `8` overlap FIU) gives `16,228` TM confirmed alerts; deduplicated `fiu_correspondent_inquiries_2024_2026.csv` (`26,698` unique `episode_ref` out of `27,045` rows; `347` duplicate keys with zero disagreements) gives `12,879` FIU confirmed inquiries; cross-channel overlap is `8,436` (zero hub, date, disposition, or DKK disagreements on overlapping keys). Calendar `2024-01-01` to `2026-12-31` has `1,096` days (`180` `STATUTORY_CLOSE_FREEZE` days across 12 quarterly 15-day blocks, `916` normal days). ESB-VST daily TM confirmed volume is `2010/916 = 2.1943` normal vs `447/180 = 2.4833` freeze (author: `2.194 vs 2.483`). System regime capture probabilities: normal `pA = 0.7153`, `pB = 0.5556`; freeze `pA = 0.1447`, `pB = 0.1409` (author: exact). All other operational calendar events (`SWIFT_KEY_ROLL`, `ISO20022_PATCH`, `CERT_ROTATION`, `DR_FAILOVER_DRILL`) have capture overlap `m11/nA = 0.535 to 0.577` and `m11/nB = 0.706 to 0.727`, indistinguishable from normal days.
  - Ch2: Deduplicated `app_dispute_cases_2023_2026.csv` yields `38,400` unique `case_id` (`518` duplicate keys with zero disagreements), opened `2023-01-02` through `2026-07-08` and all resolved by `2026-09-15` (max `resolution_business_days = 75.8694 <= 120`). Clawback shares: AAR-OST `65.20%` (`65.2%`), CPH-MTR `77.96%` (`78.0%`). AAR-OST mean ticket size: clawback `0.1254 DKK M` vs non-clawback `0.1242 DKK M` (exact). Cause-specific Weibull MLE parameters: AAR-OST `kF = 2.6415, etaF = 42.280, kC = 0.8272, etaC = 56.926` (author: `2.641, 42.28, 0.827, 56.93`); CPH-MTR `kF = 0.7836, etaF = 92.855, kC = 2.9449, etaC = 32.5347` (author: `0.784, 92.86, 2.945, 32.53`). All exact. Under fitted Weibull hazards, unresolved survival at day 120 is `S(120) <= 0.00014` across all 7 hubs, so unconditional and conditional 120-day CIFs agree to 0.00 bps.
  - Ch3: `pkyc_monitored_wallet_roster_2024_2026.csv` has `34,562` unique wallets: `31,500` `ACTIVE_2024_2026` (`4,500` per hub, all onboarded on or before `2023-12-26`) and `3,062` `CLOSED_PRE_2024` (zero reviews). Deduplicated `pkyc_wallet_reviews_2024_2026.csv` yields `181,612` unique `review_id` (`1,417` duplicate keys with zero disagreements) across `31,289` active wallets (`211` active wallets have zero reviews over 2024 to 2026 and are properly retained in the zero-review MMPP likelihood term). Zero hub or tier mismatches vs roster, zero duplicate `(wallet_id, review_timestamp)`, zero missing flow on `ILLICIT_MULE`. Fitted 4-parameter 2-state MMPP MLE (in 3-year normalized time units `1096/3` days/year; occupancy `pi1` is strictly time-unit invariant): ODE-FYN `q01 = 1.2140, q10 = 3.0607, nu0 = 2.9500, nu1 = 0.6556, pi1 = 0.2840` (author: `1.214, 3.061, 2.950, 0.656, 0.2840`); KOL-SYD `nu0 = 1.1632, nu1 = 4.8088, pi1 = 0.1004` (author: `1.163, 4.809, 0.1004`). All exact.

### 2. Falsification Checks, Hurried Shortcuts, Valid Routes, and Wrong Approaches Audit

| Claimed Item in `submission.md` | Author Value | Judge Code Value | Status |
|---|---:|---:|---|
| F1 freeze overlap `m11/nA` (obs / golden vs pooled) | `0.1409` / `0.1409` vs `0.5198` | `0.140916` / `0.140916` vs `0.519842` | Exact |
| F2 late(>35d) minus early(<=15d) fraud contrast (obs / golden) | `+1.4940` / `+1.4020` | `+1.493996` / `+1.402751` (exact Weibull F,C,B; `+1.3997` at obs nc times) | Match (0.0008 quadrature/weighting tolerance) |
| F3 90-day next-review contrast KOL-SYD minus ODE-FYN (obs / golden) | `+0.4962` / `+0.5135` | `+0.496221` (3-yr norm `90/365`; `+0.4968` on raw 90d) / `+0.513458` | Exact |
| Composite normalized RMSE: Golden / PoolChap / DelCB / NonInfCTMC / All3 | `2.46 / 19.10 / 37.36 / 24.92 / 48.68` | `2.46 / 19.10 / 37.36 / 24.92 / 48.68` | All 5 Exact |
| Step 1 hurried: pooled Chapman ESB-VST / raw annualized ESB-VST | `20.26` / `16.27` | `20.26` / `16.27` | Exact |
| Step 2 hurried: delete clawbacks AAR-OST / CPH-MTR / raw AAR-OST | `15.22` / `33.04` / `5.30` | `15.22` / `33.04` / `5.30` | Exact |
| Step 3 hurried: non-inf CTMC ODE-FYN / KOL-SYD; LOCF ODE / KOL; raw ODE / KOL | `10.44 / 27.98`; `11.75 / 26.43`; `8.97 / 35.78` | `10.44 / 27.98`; `11.75 / 26.43`; `8.97 / 35.78` | All 6 Exact |
| Combine drop Step 1 alone (pooled Chapman): ESB-VST total & Top-3 | `40.68`; ODE, AAR, ROS | `40.68`; ODE (53.81), AAR (52.08), ROS (44.43) | Exact |
| Combine drop Step 2 alone (delete CB): AAR / CPH totals & Top-3 | `41.04` / `56.58`; CPH, ROS, ODE | `41.04` / `56.58`; CPH (56.58), ROS (54.69), ODE (53.13) | Exact |
| Combine drop Step 3 alone (non-inf CTMC): ODE / KOL totals & Top-3 | `36.29` / `57.74`; KOL, ROS, AAR | `36.29` / `57.74`; KOL (57.74), ROS (52.86), AAR (51.44) | Exact |
| Omit ETL shard b5 max delta (unrounded / rounded) | `<= 0.015` / `0.01` | `0.0147` (ESB-VST) / `0.01` | Exact |
| Valid Route 1 (unpooled hub-regime Chapman): ESB / AAR / ODE | `35.21 / 14.20 / 13.05` | `35.21 / 14.20 / 13.05` | Exact |
| Valid Route 2 (2025-2026 sys-regime MLE): ESB / AAR / ODE | `34.40 / 15.60 / 14.44` | `34.40 / 15.60 / 14.44` (24-26 DKK; `34.55 / 15.56 / 14.42` own DKK) | Exact |
| Valid Route 3a (daily NA Y>=5 normalized): AAR / CPH / ODE | `31.28 / 17.01 / 11.86` | `31.28 / 17.01 / 11.86` | Exact |
| Valid Route 3b (exact continuous-time AJ untruncated): AAR / CPH / ODE | `29.44 / 15.41 / 12.04` | `29.44 / 15.41 / 12.04` | Exact |
| Valid Route 4a (8-knot conditional PWE): AAR / CPH / ODE | `28.82 / 17.63 / 11.23` | `28.82 / 17.63 / 11.23` | Exact |
| Valid Route 4b (Gamma AAR/ODE; Log-logistic AAL/ESB; DKK-wt Weibull AAR) | `28.70 / 11.15`; `9.25 / 8.15`; `30.82` | `28.70 / 11.15`; `9.25 / 8.15`; `30.82` (all-dispute DKK; `30.32` fraud DKK) | Exact |
| Valid Route 5 (conditional MMPP ODE/KOL/ESB; 7-day grid ODE) | `31.50 / 11.33 / 12.68`; `31.39` | `31.50 / 11.33 / 12.68`; `31.39` | Exact |
| Valid Route 6 (2025-2026 MMPP ODE/KOL/ESB; 64-combo min margin / max dev) | `31.60 / 11.51 / 12.82`; `3.92` / `3.15` (ROS) | `31.60 / 11.51 / 12.83` (24-26 DKK, `12.86` own DKK); `3.92` / `3.15` (ROS) | Match (0.01 bps rounding on ESB-VST route note) |
| Wrong Approach 1 (PoolChap + DelCB + Midpoint LOCF): 6 hub totals | `CPH 62.51, KOL 58.70, ROS 58.13; ODE 29.86, AAR 32.64, ESB 32.24` | `CPH 62.51, KOL 58.70, ROS 58.13; ODE 29.86, AAR 32.64, ESB 32.24` | All 6 Exact |
| Wrong Approach 2 (Raw union + raw APP + raw pKYC): 6 hub totals | `KOL 52.88, ROS 41.16, CPH 39.07; ESB 24.44, ODE 21.63, AAR 19.92` | `KOL 52.88, ROS 41.16, CPH 39.07; ESB 24.44, ODE 21.63, AAR 19.92` | All 6 Exact |

- **Self-contained rebuildability (House Rule 6)**: Every deciding figure rebuilds directly from the Step-by-Step and shipped files. One minor clarifying note (non-blocking): Step 1 refers to "each hub's mean confirmed chain DKK value", which equals the deduplicated TM+FIU union mean (`34.74` etc.); substituting TM-only (`34.66`) or regime-stratified union DKK (`35.06`) moves rates by at most 0.32 bps and stays strictly inside all 7 bands.

---

## Part B: Determinism (Gates B, C, D, E)

### 1. Committed Answer and Deciding Steps

- **Committed call**: Place three mandatory 2027 onsite examinations on `{ODE-FYN, AAR-OST, ESB-VST}` (`57.34`, `56.15`, `55.16` bps) and leave `{ROS-SJL, KOL-SYD, CPH-MTR, AAL-NRD}` (`46.50`, `41.11`, `39.28`, `28.59` bps) on routine monitoring.
- **Three independent deciding steps**:
  1. **Step 1 (Channel 1)**: Accounting for operational-regime capture collapse during `STATUTORY_CLOSE_FREEZE` blocks (F1: `m11/nA = 0.1409` vs `0.5198` pooled) and projecting onto 2027's expanded 90-day bi-monthly freeze schedule; failing this step drops `ESB-VST` from `34.74` to `20.26` bps and flips `#3` from `ESB-VST` to `ROS-SJL`.
  2. **Step 2 (Channel 2)**: Accounting for duration-dependent competing-risk right-censoring from the expiring `PILOT_BILATERAL_CLAWBACK` mechanism (F2: `+1.4940` late-minus-early contrast vs `0.0000` under deletion); failing this step drops `AAR-OST` from `30.34` to `15.22` bps and lifts `CPH-MTR` to `33.04` bps, flipping `AAR-OST` out of the Top 3.
  3. **Step 3 (Channel 3)**: Accounting for state-dependent review arrivals (informative observation, F3: `+0.4962` 90-day next-review contrast vs `0.0000` under state-independent reviews); failing this step drops `ODE-FYN` from `31.49` to `10.44` / `11.75` bps and lifts `KOL-SYD` to `27.98` / `26.43` bps, flipping `ODE-FYN` out of the Top 3.

### 2. Pinning-List Conventions Verification and Gate B Vocabulary Check

All 10 Pinning-list conventions were checked directly against `prompt.txt`, `KPR_AML_2027_audit_standard.pdf`, `clearing_hub_crosswalk_and_2027_plan.xlsx`, `clearing_etl_ingest_pipeline.py`, and all CSVs:

| # | Pinning-List Convention | Grounded Shipped Source & Quote | Empirical Verification in Data |
|---|---|---|---|
| 1 | Books close 31 Dec 2026 | `prompt.txt` ("working off books closed 31 December 2026"); PDF Sec 1.2 ("covering historical records through 31 December 2026 inclusive") | Zero post-2026 dates in TM, FIU (`inquiry_received_date <= 2026-12-31`), APP (`open_date <= 2026-07-08`, `resolution_date <= 2026-09-15`), and pKYC reviews (`<= 2026-12-31T23:51:02Z`). |
| 2 | 3-hub examination cap & tie-break | `prompt.txt` ("three mandatory 2027 onsite AML and fraud examinations, or none if projected exposure is zero"); PDF Sec 2.1 ("accommodates exactly three regional clearing hubs... In the event of an exact bps tie, higher projected 2027 gross DKK illicit exposure takes priority. Ranking uses unrounded totals.") | All 7 hubs have strictly positive exposure (`28.59` to `57.34` bps); zero ties (`#3 - #4 = 8.6604` bps). |
| 3 | `APPROVED_2027` vs `DRAFT_2026` | PDF Sec 2.2 ("Binding 2027 cleared DKK volumes, planned push-payment dispute counts, active monitored wallet counts, and 2027 statutory close-freeze dates... are those marked APPROVED_2027 in the 2027 planning workbook; earlier DRAFT_2026 rows are superseded.") | `clearing_plan_2027` and `ops_schedule_2027` clearly flag `APPROVED_2027` (`90` freeze days, `275` normal days) vs `DRAFT_2026` (`60` freeze days). |
| 4 | Legacy pre-2025 hub crosswalk | PDF Sec 1.4 ("legacy regional identifiers (DK-NJL-01 through DK-SJL-07) corresponding one-to-one with canonical hub codes in the hub code crosswalk"); XLSX `hub_code_crosswalk`; ETL `LEGACY_HUB_CODE_MAP` | Exact 1-to-1 map applied across TM, FIU, APP, and pKYC reviews; zero unmapped codes after crosswalk. |
| 5 | Primary-key deduplication | PDF Sec 1.5 ("Each unique structuring alert episode (episode_ref), push-payment dispute case (case_id), and perpetual-KYC wallet review (review_id) enters the audit record once; automated retransmission duplicates carry the same primary key.") | `663` TM, `347` FIU, `518` APP, and `1,417` pKYC duplicate keys; max attribute disagreement across duplicate keys = `0` in every table. |
| 6 | Commercial instant-rail perimeter | PDF Sec 1.3 ("Internal treasury nostro accounts (INTERNAL_TREASURY_NOSTRO), legacy custody sandboxes (LEGACY_CUSTODY_SANDBOX), retail card issuance fee ledgers, and branch ATM cash logistics sit outside the instant-rail audit perimeter."); ETL `EXCLUDED_RAIL_SCOPES` | `b7` (`112` rows, `INTERNAL_TREASURY_NOSTRO`), `b8` (`86` rows, `LEGACY_CUSTODY_SANDBOX`), `retail_card_issuance_fees_2025_2026.csv` (`RETAIL_CARD_ISSUANCE`), and `branch_atm_cash_logistics_2026.csv` (`BRANCH_ATM_SETTLEMENT`) are cleanly excluded. |
| 7 | ETL shard `b5` dwell-buffer neutrality | `s3_landing_audit_log_2026q4.csv` (`DRP-20261218-B5`, `COMMERCIAL_INSTANT_RAIL`, `dwell_seconds=160`, `SKIPPED_DWELL_BUFFER`); ETL `FILE_SETTLE_BUFFER_MINUTES = 5`; `clearing_drop_a1_20261218.csv` pairs all 33 `b5` rows (`+17` confirmed) | Including vs omitting `b5` shifts Ch1 by at most `0.0147` bps unrounded (`0.01` bps rounded on ESB-VST/ROS-SJL), keeps every hub inside band, and leaves the Top-3 call completely unchanged. |
| 8 | Confirmed vs cleared structuring alerts | PDF Sec 3.1 ("confirmed illicit split-transfer chains, excluding cleared benign commercial alerts... CONFIRMED_AML_STRUCTURING") | Filtering out `CLEARED_BENIGN_COMMERCIAL` retains `16,228` TM + `12,879` FIU confirmed records (`8,436` overlap, zero disposition conflicts). |
| 9 | 120-business-day horizon & clawback sunset | `prompt.txt` ("after the bilateral clawback pilot ends on 31 December 2026"); PDF Sec 3.2 ("evaluated within the standard 120-business-day adjudication horizon... Temporary Bilateral Clawback Pilot (PILOT_BILATERAL_CLAWBACK), which terminated permanently on 31 December 2026... matured cohorts opened through 8 July 2026") | All `38,400` cases opened through `2026-07-08` and resolved within `<= 75.87` business days; post-sunset CIF removes clawback hazard over `[0, 120]`. |
| 10 | `ACTIVE_2024_2026` vs `CLOSED_PRE_2024` panel | PDF Sec 3.3 ("comprises all accounts carrying status ACTIVE_2024_2026 in the monitored wallet roster; accounts with status CLOSED_PRE_2024 had no active monitoring exposure during 2024 to 2026.") | `31,500` active wallets (`4,500` per hub, `211` with zero reviews); `3,062` closed wallets have `0` reviews and are excluded. |

- **Gate B vocabulary grep**: Every distinctive term in Final Recommendation (`ODE-FYN`..`AAL-NRD`, `Group Internal Audit`, `onsite`, `KPR-AML-2027`, `1 January 2027`, `cutover`, `MANDATORY_ONSITE_EXAM`, `ROUTINE_MONITORING`, `cross-border structuring leakage`, `post-sunset`, `APP/BEC`, `push-payment fraud loss`, `perpetual-KYC`, `mule-wallet illicit flow`) appears verbatim in `prompt.txt`, `KPR_AML_2027_audit_standard.pdf`, or `clearing_hub_crosswalk_and_2027_plan.xlsx`. No invented action vocabulary.

### 3. Strongest Rivals, Alternatives Table, and 1,224-Combination Stress Test

We ran every valid route, both wrong approaches, and every strong defensible rival across all three channels (including rivals not listed in `submission.md`, such as Empirical-Bayes capture shrinkage, unpooled Lincoln-Petersen, Gamma, Log-logistic, Log-normal, Gompertz, 6/8/10/12-knot and fixed-knot piecewise-exponential, DKK-weighted Weibull, DKK-weighted exact Aalen-Johansen, integer business-day Weibull, channel-type stratified Weibull, free-initial-distribution MMPP, tier-stratified MMPP, and wallet-level DKK mean).

- **Channel 1**: All 9 defensible rivals (`sys_regime_mle_union`, `sys_regime_mle_regdkk`, `sys_regime_mle_tm_dkk`, `hub_regime_chapman`, `hub_regime_lp`, `eb_shrinkage_mom`, `eb_shrinkage_k100`, `sys_regime_2025_2026`, `sys_regime_no_b5`, plus 365.25-day scaling) land **100% inside all 7 hub bands** and preserve the exact Top-3 slate. Chi-square homogeneity across hubs within each regime (`norm`: `pA p=0.754`, `pB p=0.054`; `frz`: `pA p=0.435`, `pB p=0.419`) confirms system-regime pooling is empirically supported, while unpooled Chapman/LP and EB shrinkage all stay inside the stated bands.
- **Channel 2**: Every well-specified competing-risks rival (`weibull_uncond`, `weibull_cond`, `weibull_2426`, `weibull_dkk_w` under both fraud-ticket and all-dispute DKK, `weibull_busdays_int`, `weibull_chan_strat`, `aj_exact_uncond`, `aj_exact_cond`, `na_daily_Y5_norm`, `pl_daily_Y1_norm`, `dkk_aj`, `pwe8_uncond`, `pwe8_cond`, `pwe10_uncond`, `pwe12_uncond`, `pwe12_cond`, `fixed_knot_pwe`, `gamma_uncond`, `gamma_cond`, `loglog_uncond`) lands **100% inside all 7 hub bands** and preserves the exact Top-3 slate.
  - *Parametric fit diagnostics across all 7 hubs*: Weibull wins every hub (`total dAIC = 0.0`), followed by Gamma (`+57.0`) and Log-logistic (`+148.8`). Log-normal (`dAIC = +1,125.0`, `> 115` on every hub) and Gompertz (`dAIC = +8,304.5`) are severely mis-specified for monotone decreasing `k < 1` power-law hazards (Log-normal forces `h(0) = 0`), yet even Log-normal (`margin = 10.05 bps`) and Gompertz (`margin = 7.21 bps`) still select the exact same Top-3 slate `{ODE-FYN, AAR-OST, ESB-VST}`.
  - *Sub-0.11 bps boundary observations (non-blocking)*: Conditioning Log-logistic on resolution by 120d (`loglog_c`) gives `ESB-VST = 8.26` vs band `7.34 to 8.15` (`+0.11 bps`) solely due to Log-logistic's heavy polynomial tail (Section 3.2 defines unconditional 120d incidence, where `loglog_u = 8.15` sits inside band); truncating discrete daily product-limit at `Y >= 5` (`pl_daily_Y5`) gives `ESB-VST = 7.32` vs `7.34` (`-0.02 bps`, whereas untruncated daily PL `7.59`, exact continuous AJ `7.55`, and daily NA `Y >= 5` `7.37` are all inside); conditional 10-bin PWE gives `ROS-SJL = 14.80` vs `14.78` (`+0.02 bps`, whereas unconditional 10-bin `14.73`, 8-bin `14.72`/`14.77`, and 12-bin `14.67`/`14.73` are all inside). None moves the call or reflects an unaccommodated primary rival.
- **Channel 3**: All 8 defensible MMPP rivals (`mmpp_full_36525`, `mmpp_full_3yr`, `mmpp_cond`, `mmpp_free_stat`, `mmpp_free_avgocc`, `mmpp_tier_strat`, `mmpp_grid7d`, `mmpp_2526`, `mmpp_wal_mean_dkk`) land **100% inside all 7 hub bands** and preserve the exact Top-3 slate. Naive inverse-intensity weighting ignoring inter-review state transitions (`ODE-FYN 13.50`, `KOL-SYD 23.00`) is biased by state-switching attenuation (naive `r1 = 1.543` vs true `nu1 = 0.656` on ODE-FYN) and fails F3.
- **Full 1,224-combination Cartesian stress test** (`9 Ch1 x 17 Ch2 x 8 Ch3`): **1,224 / 1,224 (100.0%)** produce the exact Top-3 examination slate `{ODE-FYN, AAR-OST, ESB-VST}`. Worst-case #3-vs-#4 margin across all 1,224 combinations is **3.86 bps** (`AAR-OST 53.45` vs `ROS-SJL 49.59` at `hub_lp + pwe8_u + mmpp_cond`). Across the author's 64-variant sensitivity (`4 x 4 x 4`), minimum #3-vs-#4 margin is **3.92 bps** and maximum single-hub deviation is **3.15 bps** (`ROS-SJL`).

### 4. Fork List Run in Code (37 Rows)

Every row below was executed in code (`work/full_audit_checks.py` and `work/derive_*.py`), holding the other channels at the golden baseline unless noted.

| # | Fork / Choice Point | Source / Category | Top-3 Slate | Call Flips? | #3-#4 Margin (bps) | Any Hub Leaves Band? | Pin / Verdict |
|---|---|---|---|---|---:|---|---|
| F01 | Golden baseline (Sys-regime MLE + Weibull + Full MMPP) | Author baseline | ODE, AAR, ESB | No | 8.66 | None | Baseline |
| F02 | Ch1: Unpooled hub-by-regime Chapman | Box valid route 1 | ODE, ESB, AAR | No | 7.14 | None | Admitted in band |
| F03 | Ch1: Unpooled hub-by-regime Lincoln-Petersen | Strong rival | ODE, ESB, AAR | No | 6.86 | None | Admitted in band |
| F04 | Ch1: Empirical-Bayes capture shrinkage (MoM) | Strong rival | ODE, AAR, ESB | No | 8.60 | None | Admitted in band |
| F05 | Ch1: Empirical-Bayes capture shrinkage (`kappa=100`) | Strong rival | ODE, ESB, AAR | No | 8.06 | None | Admitted in band |
| F06 | Ch1: 2025-2026 2-year window (own DKK / 24-26 DKK) | Box valid route 2 | ODE, AAR, ESB | No | 7.95 | None | Admitted in band |
| F07 | Ch1: Regime-stratified mean chain DKK | Choice point (weights) | ODE, AAR, ESB | No | 8.99 | None | Admitted in band |
| F08 | Ch1: Omit ETL dwell-skipped drop `b5` | Data anomaly check | ODE, AAR, ESB | No | 8.65 | None (`<=0.015 bps`) | Neutral (pinned by ETL + band) |
| F09 | Ch1: Include out-of-scope drops `b7` and `b8` | Scope / perimeter | ESB, ODE, AAR | No | 10.18 | Yes (6 hubs) | Pinned out: PDF Sec 1.3 |
| F10 | Ch1: Include `CLEARED_BENIGN_COMMERCIAL` alerts | Population filter | ESB, ROS, ODE | **Yes** | 12.97 | Yes (all 7 hubs) | Pinned out: PDF Sec 3.1 |
| F11 | Ch1: Omit `episode_ref` deduplication | Data anomaly | ODE, AAR, ESB | No | 9.02 | Yes (AAL, AAR) | Pinned out: PDF Sec 1.5 |
| F12 | Ch1: Drop unmapped pre-2025 legacy hub codes | Crosswalk / window | ODE, AAR, ESB | No | 4.02 | Yes (all 7 hubs) | Pinned out: PDF Sec 1.4 |
| F13 | Ch1: Use `DRAFT_2026` 60-day freeze schedule | Superseded version | ODE, AAR, ESB | No | 2.69 | Yes (5 hubs) | Pinned out: PDF Sec 2.2 |
| F14 | Ch1: Pooled Chapman ignoring freeze regime | Box wrong approach 1 / notes | ODE, AAR, ROS | **Yes** | 3.74 | Yes (all 7 hubs) | Pinned out: F1 (`0.1409` vs `0.5198`) + 2027 90d schedule + PDF Sec 4.1 |
| F15 | Ch1: 365.25-day 2027 annualizing convention | Constant / unit | ODE, AAR, ESB | No | 8.66 | None | Admitted in band |
| F16 | Ch2: Exact continuous-time Aalen-Johansen (uncond/cond) | Box valid route 3b / strong rival | ODE, AAR, ESB | No | 9.88 | None | Admitted in band |
| F17 | Ch2: Daily Nelson-Aalen `Y >= 5` normalized | Box valid route 3a | ODE, AAR, ESB | No | 7.76 | None | Admitted in band |
| F18 | Ch2: 8-bin quantile piecewise-exponential (uncond) | Box valid route 4 / strong rival | ODE, ESB, AAR | No | 7.09 | None | Admitted in band |
| F19 | Ch2: 8-bin quantile piecewise-exponential (cond) | Box valid route 4a | ODE, ESB, AAR | No | 7.15 | None | Admitted in band |
| F20 | Ch2: Gamma cause-specific MLE (uncond/cond) | Box valid route 4b / strong rival | ODE, ESB, AAR | No | 7.10 | None | Admitted in band |
| F21 | Ch2: Log-logistic cause-specific MLE (uncond) | Box valid route 4b / strong rival | ODE, AAR, ESB | No | 9.10 | None | Admitted in band |
| F22 | Ch2: DKK-weighted Weibull MLE (fraud / all DKK) | Box valid route 4b / weights | ODE, AAR, ESB | No | 8.58 | None | Admitted in band |
| F23 | Ch2: Integer business-day Weibull MLE | Choice point (time grid) | ODE, ESB, AAR | No | 7.37 | None | Admitted in band |
| F24 | Ch2: 2024-2026 3-year window Weibull MLE | Choice point (window) | ODE, AAR, ESB | No | 8.78 | None | Admitted in band |
| F25 | Ch2: All-disputes mean ticket DKK (not fraud mean) | Choice point (severity) | ODE, AAR, ESB | No | 8.69 | None | Pinned: PDF Sec 3.2 ("hub mean confirmed fraud ticket DKK") |
| F26 | Ch2: Delete `PILOT_BILATERAL_CLAWBACK` rows | Box wrong approach 1 / notes | CPH, ROS, ODE | **Yes** | 0.39 | Yes (all 7 hubs) | Pinned out: F2 (`+1.4940` vs `0.0000`) + PDF Sec 3.2 & 4.1 + survival standard |
| F27 | Ch3: Conditional-on-first-review MMPP MLE | Box valid route 5 / strong rival | ODE, AAR, ESB | No | 8.46 | None | Admitted in band |
| F28 | Ch3: Free-initial-distribution MMPP MLE (stat & avg occ) | Strong rival | ODE, AAR, ESB | No | 8.66 | None | Admitted in band |
| F29 | Ch3: Tier-stratified MMPP MLE | Strong rival | ODE, AAR, ESB | No | 8.63 | None | Admitted in band |
| F30 | Ch3: 7-day-grid discrete MMPP MLE | Box valid route 5 | ODE, AAR, ESB | No | 8.61 | None | Admitted in band |
| F31 | Ch3: 2025-2026 2-year window MMPP MLE | Box valid route 6 | ODE, AAR, ESB | No | 8.72 | None | Admitted in band |
| F32 | Ch3: Wallet-level mean illicit flow DKK | Choice point (aggregation) | ODE, AAR, ESB | No | 8.67 | None | Admitted in band |
| F33 | Ch3: Include `CLOSED_PRE_2024` wallets in panel | Population filter | ODE, AAR, ESB | No | 16.19 | Yes (all 7 hubs) | Pinned out: PDF Sec 3.3 |
| F34 | Ch3: Non-informative CTMC (transitions only) | Box wrong approach 1 / notes | KOL, ROS, AAR | **Yes** | 2.63 | Yes (all 7 hubs) | Pinned out: F3 (`+0.4962` vs `0.0000`) + PDF Sec 3.3 & 4.1 + informative-visit standard |
| F35 | Plan: Use `DRAFT_2026` volumes/counts across all 3 | Superseded version | ESB, ODE, AAR | No | 8.29 | Yes (Ch1:3, Ch2:2, Ch3:3) | Pinned out: PDF Sec 2.2 |
| F36 | Unit: Rank by Gross DKK M instead of bps | Ranking metric | CPH, AAR, ESB | **Yes** | 19.51 (M) | N/A | Pinned out: `prompt.txt` & PDF Sec 2.1 ("in basis points of 2027 cleared DKK volume") |
| F37 | Rounding: Sum 2dp rounded channel rates before ranking | Rounding order | ODE, AAR, ESB | No | 8.66 | None | Pinned: PDF Sec 2.1 ("Ranking uses unrounded totals"); also call-invariant |

### 5. Convention Check, Prompt-Instruction Replay, and Literal Population Pricing

- **Convention check**: No deciding rule is unstated or contradicted. Every perimeter, cutoff, version precedence, deduplication, crosswalk, horizon, ticket-size, and ranking rule is **stated** verbatim in `prompt.txt` or `KPR_AML_2027_audit_standard.pdf`; every statistical adjustment (regime-stratified capture, competing-risk hazard modeling, state-dependent review arrivals) is **forced** by observable data checks F1, F2, and F3 and standard statistical practice.
- **Prompt-instruction replay**: Every sentence in `prompt.txt` (closed books 31 Dec 2026; 3 mandatory onsite examinations or none if zero; rank by projected 2027 total unmitigated illicit exposure in bps of 2027 cleared DKK under KPR-AML-2027; estimates as accurate as the historical clearing record supports; commit to each hub's 2027 Ch1, Ch2 post-sunset, and Ch3 bps rates; CSV, workbook with call on sheet 1, short deck) is obeyed literally by the author's answer. Zero departures.
- **Literal population pricing (House Rule 4)**: Pricing the exact literal population named in the prompt and `KPR-AML-2027` (all 7 commercial instant-rail hubs, closed books through 31 Dec 2026, `APPROVED_2027` plan and schedule, `20,671` unique confirmed structuring episodes, `38,400` unique matured disputes, `31,500` `ACTIVE_2024_2026` wallets) reproduces all 21 hub-channel rates to 0.00 bps and the exact Top-3 examination call `{ODE-FYN, AAR-OST, ESB-VST}`.

### 6. Margin, Internal Ordering Note, Seeds, Anomalies, and Giveaways

- **Margin**: Golden `#3 ESB-VST (55.16)` minus `#4 ROS-SJL (46.50)` is **8.66 bps**, which is `2.75x` the max single-hub deviation (`3.15 bps`) and `2.03x` the max hub spread (`4.28 bps`) across the 64-variant table, and never drops below **3.86 bps** across all 1,224 defensible rival combinations.
  - *Note on internal ordering*: While the 3-hub examination slate `{ODE-FYN, AAR-OST, ESB-VST}` vs routine monitoring `{ROS-SJL, KOL-SYD, CPH-MTR, AAL-NRD}` is 100.0% invariant across all 1,224 combinations, `#2 AAR-OST (56.15)` and `#3 ESB-VST (55.16)` (gap `0.99 bps`) can swap positions inside the Top 3 under valid rivals (e.g., F02, F03, F18, F19, F20, F23), and `#5 KOL-SYD` and `#6 CPH-MTR` can swap by `0.03 bps` at the extreme corner (`hub_lp + pwe8_u + mmpp_cond`). Because the binding decision is binary examination placement (`MANDATORY_ONSITE_EXAM` vs `ROUTINE_MONITORING`), the call never flips; the downstream holistic rubric should grade Top-3 slate membership rather than internal `#2/#3` or `#5/#6` order.
- **Reproducibility / Seeds**: Ch1 (closed-form MLE) and Ch2 (deterministic Weibull MLE + quadrature) have no random steps. Ch3 (4-parameter MMPP MLE) explicitly documents deterministic optimization invariant to starting values; tested independently across 5 random starting seeds (`11, 42, 101, 2027, 9999`), yielding max $|\hat{\pi}_{1,\text{seed}} - \hat{\pi}_{1,\text{ref}}| = 1.40 \times 10^{-7}$ across all 7 hubs (`0.0000 bps` shift, identical call).
- **Data anomalies**: All anomalies (retransmission duplicates, pre-2025 legacy hub codes, mixed ISO/Danish dates, superseded `DRAFT_2026` rows, out-of-scope `b7`/`b8`/card/ATM files, dwell-skipped `b5` shard, `CLOSED_PRE_2024` accounts, `211` zero-review active wallets) have explicit governing rules in `KPR-AML-2027` or ETL neutralization verified in code.
- **Giveaways**: None across all 17 input files (PDF, XLSX, Python ETL daemon, and all 14 CSVs).

---

## Fix

- **Where**: `none` (Disposition: `APPROVE`; no prompt, input-pack, or answer-block defect blocks determinism or correctness).
- **Optional non-blocking notes**: (1) In Step 1 item 3, "mean confirmed chain DKK value" refers to the deduplicated TM+FIU union mean (already exact; TM-only and regime-stratified means also stay well inside all bands). (2) In Valid Route 6, 2025-2026 MMPP on ESB-VST evaluates to `12.83 bps` under 2024-2026 mean DKK (`12.86 bps` under 2025-2026 mean DKK) vs `12.82 bps` quoted (`0.01 bps` rounding, well inside band `12.24-13.00`). (3) Downstream holistic rubric grading should grade the Top-3 examination slate `{ODE-FYN, AAR-OST, ESB-VST}` as a set, not internal `#2/#3` ordering within the Top 3.
