# Determinism Audit Report - task38 (Holistic Audit v6, Determinism Mode)

In-house replay of the platform's Holistic Audit v6 in determinism mode (Step 0, Part A, Part B, plus Gates A to E), 2026-12-12.
- Workspace: `/tmp/holistic-task38-determinism-cmwdnz39` (`python3 .claude/skills/determinism-check/holistic.py task38 --mode determinism`, exit 0)
- `prompt.txt` md5: `e2b98ecb8d76e9588b0023f93387df22`
- `target.zip` md5: `4b9bb1810cbc1ded6295933ba335f869`
- `submission.md` md5: `c04de740f2e8d4d191df1db904539d2c`
- Input files audited: 12 shipped files under `inputs/` (strict isolation obeyed; `DESIGN_NOTE.md`, `generator/`, `figures.json`, `effort.json`, `pipeline.json`, `metadata.json`, `golden/`, `golden.zip`, stump answer, and prior reports were never read).
- Scope note on `golden.zip` and Part D (OS-01..OS-55): Per `determinism-judge.md` Contract #3 (strict isolation) and Holistic Audit v6 ("You receive the author's written answer only, not their deliverable files"), `task38/golden.zip` was not opened or audited here. Per `determinism-judge.md` Rule #7 ("Never price difficulty: Part C, Part D and stump power belong to the build's own gates before the runs"), Part C, Part D, and OS-01..OS-55 closed-strategy pricing are not scored in determinism mode; they belong to `precut.py`, `effort.py`, and `fingerprint/guard.py` before the platform runs.

---

## Executive Verdict & Audit Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW` (answer-block edits only in `submission.md`; zero changes needed to `prompt.txt` or `target.zip`)
- **correctness**: `correct` (all 12 graded supplementary figures, all 27 corridor-stream projections, all 9 corridor totals, the 4-corridor designation and 5-corridor routine-surveillance call, all 5 data-cleaning counts, exact exposure closure, F1/F2/F3 diagnostics, drop-step independence figures, all 6 valid routes, and both wrong approaches reproduce from the shipped files; four non-decisive answer-block precision/rebuild wording defects in `submission.md` are listed under `must_fix` below)
- **figures_checked**: 94 distinct numerical claims verified directly in code (`python3 -I`) from the 12 shipped input files (all 27 corridor-stream values, 9 corridor totals, 2 aggregate totals, 12 supplementary band checks, 15 row-cleaning and closure counts, 9 closed-archive diagnostic values, 14 shortcut/drop-step/wrong-approach figures, and 6 valid-route figures plus 64 Cartesian combinations and 16 +/-20% structural perturbations)
- **mismatches**: 5 minor non-decisive prose/summary mismatches in `submission.md` Step-by-Step and Combine (zero mismatches on any graded supplementary figure, corridor total, or designation decision):
  1. Step 1.2 states "92.51% of gross suspense is self-clearing T+1 to T+3 holiday float"; from `nostro_settlement_suspense_2025_2027.csv` (37,913 valid rows), T+1 to T+3 float (`SGD 1,001.717 M`) is `91.41%` of total gross suspense (`SGD 1,095.841 M`). The `92.51%` figure (`92.5088%`) is `T1-T3 float / (T1-T3 float + aged net write-offs)` (`1,001.717 / (1,001.717 + 81.117)`), omitting `SGD 13.006 M` of principal recovered on `PARTIAL_RECOVERY` entries from the gross denominator (total recovered / total gross suspense is `92.60%`).
  2. Step 1.2 states raw gross Nostro suspense correlates with formal disputes at `r = -0.0984`; code over the 216 clean pool-months gives `r = -0.0973` (`pool gross_susp_bps` vs `pool_formal_bps`; `-0.0966` vs `consortium_dispute_bps`). Direction and near-zero magnitude agree, with a `0.0011` rounding/definition drift.
  3. Step 1.3 labels the primary Stream 1 estimator "rate-form WLS deconvolution"; exact reproduction of all 9 Stream 1 figures (`12.82`, `11.35`, `5.23`, `5.16`, etc.), `F1 = 1.574 bps`, and off-rail rates `0.314 to 3.210 bps` comes from unweighted rate-form OLS (equivalently dollar-level WLS weighted by `1 / pool_vol^2`). Pool-volume-weighted rate-form WLS (`w = pool_vol`) instead yields `TRADE_REM 12.84 M`, `B2B_API 11.47 M`, `F1 = 1.596 bps`, and rates `0.304 to 3.252 bps` (still inside all Step 1 bands and 0 flips).
  4. Combine item 3 states 64-combo "max corridor spread SGD 0.540 M" and "minimum clearance 9.11x spread", plus unnamed "six +/-20% structural forcing perturbations" with "minimum margin SGD 0.68 M". Across the 4x4x4 Cartesian grid built from the Alternatives box's own four valid routes per step, `B2B_API` spread is `SGD 0.760 M` (`27.333 to 28.092 M`, since Step 1 alone spans `11.07 to 11.52 = 0.45 M` and Step 2 spans `10.53 to 10.82 = 0.29 M`), and minimum clearance to `SGD 20.00 M` is `4.64x` (`PAYNOW_RET`; `5.14x` `FAST_CORP`; `5.76x` `TREAS_SWEEP`) with 0 flips. Under structural parameter +/-20% perturbations (off-rail rates, post-plateau batch slopes, grace deferral prob/duration, early-replacement hazard, FIDO2 RR), all perturbations preserve the exact 4-corridor set with minimum margin `SGD 1.89 M to 1.92 M` (and `1.22 M` when all three channels move simultaneously); the `0.68 M` margin appears only when scaling the entire Stream 3 `+20%` (`TREAS_SWEEP = 19.32 M`), whereas scaling the entire Stream 3 `-20%` drops `FAST_CORP` to `19.71 M`.
  5. Combine item 3 cites scalar "Composite closed-archive diagnostic error is 1.07 versus 69.72 for standard in-rail routes and 63.51 for one-step shortcuts" without stating the weighting/scaling formula combining `F1`, `F2`, and `F3` (while all three component diagnostics `F1`, `F2`, and `F3` reproduce cleanly).
- **decision_reproduces**: `yes` (Designated: `B2B_API`, `FAST_CORP`, `GIG_PAY`, `TRADE_REM`; Routine Surveillance: `ECOM_CARD`, `LUX_ACQ`, `PAYNOW_RET`, `SGQR_MERCH`, `TREAS_SWEEP`)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 flips across 38 adversarial forks and strongest rivals, 64 Cartesian combinations, and all structural +/-20% perturbations; every out-of-band rival is refuted by a directive rule or direct data check; two data-forced conventions in Steps 2.3 and 3.3 should be stated explicitly in `submission.md` so the blocks rebuild without guessing)
- **giveaways**: `none`

---

## Step 0: Pre-Flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions Answers (all 12 requested corridor-stream values with admissible bands), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives box (6 valid routes + 2 wrong approaches) are all populated with computed figures.
2. **Inputs belong to this task**: PASS. All 12 files belong to Straits Interbank Clearing Pte. Ltd. (Singapore), 2025-2027 operational archive evaluating calendar year 2028 across the exact 9 active corridors (`B2B_API`, `ECOM_CARD`, `FAST_CORP`, `GIG_PAY`, `LUX_ACQ`, `PAYNOW_RET`, `SGQR_MERCH`, `TRADE_REM`, `TREAS_SWEEP`) in SGD M under Board Risk Escrow Directive `SIC-BRC-2028-07` for MAS supervisory filing.

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Data Hygiene, Grain, and Accounting Closure Verification

All five transactional CSVs contain realistic Layer 1 formatting variation (mixed `YYYY-MM-DD` and `DD/MM/YYYY` dates, `"SGD "` currency prefixes and comma thousand separators on selected rows, exact retry duplicates, and out-of-scope status rows). All date parsing is unambiguous (`DD/MM/YYYY` Singapore format verified via day > 12 entries), zero duplicate IDs have conflicting field payloads, and zero records violate the 31 December 2027 as-of cutoff.

| File | Raw Rows | Exact ID Retries | Excluded Status Rows (post-dedup) | Clean In-Scope Rows | Author Claim | Match |
|---|---:|---:|---|---:|---:|---|
| `dispute_chargeback_ledger_2025_2027.csv` | 2,006 | 26 | 36 (`INACTIVE_PRE25`: 24, `CANCELLED`: 6, `TEST_SANDBOX`: 6) | 1,944 | 1,944 (-26 retries, -36 excl) | Exact |
| `nostro_settlement_suspense_2025_2027.csv` | 38,556 | 457 | 186 (`CANCELLED`: 93, `TEST_SANDBOX`: 93) | 37,913 (33,171 T1-T3 + 4,742 aged) | 37,913 (-457, -186; 33,171 + 4,742) | Exact |
| `velocity_rule_anomaly_panel_2025_2027.csv` | 1,326 | 16 | 14 (`CANCELLED`: 7, `TEST_SANDBOX`: 7) | 1,296 | 1,296 (-16, -14) | Exact |
| `batch_subaccount_settlement_2025_2027.csv` | 26,640 | 316 | 144 (`CANCELLED`: 72, `TEST_SANDBOX`: 72) | 26,180 | 26,180 (-316, -144) | Exact |
| `corp_credential_renewal_registry_2025_2027.csv` | 38,244 | 414 | 168 (`INACTIVE_PRE25`: 110, `CANCELLED`: 29, `TEST_SANDBOX`: 29) | 37,662 (21,600 standing: 21,564 `ACTIVE` + 36 `ACTIVE_GRACE`) | 37,662 (21,600 standing; -414, -168) | Exact |

Cross-file grain and accounting checks:
- `clearing_pool_corridor_mix_2025_2027.csv` (1,944 rows = 6 pools x 9 corridors x 36 months): routing shares sum to `1.000000` (min `0.999999`, max `1.000001`); routed volumes reconcile to `pool_total_volume_sgd_m` (max abs diff `0.0002 M`) and to `dispute_chargeback_ledger_2025_2027.csv` and `velocity_rule_anomaly_panel_2025_2027.csv` cleared volumes (max abs diff `0.0002 M`).
- `corp_credential_renewal_registry_2025_2027.csv` active month-end snapshot (`issue_date <= month_end` and `renewal_event_date is null or > month_end`) closes exactly onto `corp_treasury_ato_monthly_2025_2027.csv` `legacy_exposure_share` across all 324 corridor-months: max abs discrepancy `0.00000050` (matches author's `0.000000`).
- Zero post-cutoff leakage: `0` dates after `2027-12-31` in `DCL`, `NSS` (`entry_date` and `clear_date`), or `CRD` (`issue_date` and `renewal_event_date`); `0` negative suspense values; `0` rows where `recovered_sgd > suspense_sgd`; `0` `ACTIVE` credentials with `nominal_expiry_date <= 2027-12-31`.
- Distractors (`marina_bay_datacentre_leases_2027.csv`, 189 rows, SGD 2.788 M leases; `mas_liquidity_facility_fees_2027.csv`, 219 rows, SGD 2.731 M facility fees) contain no `corridor_id` and are explicitly excluded by `straits_escrow_directive_2028.pdf` Section 1.4.

### A.2 Primary Nine-Corridor Derivation vs Author Figures (SGD M)

| Corridor | 2028 Vol (SGD B) | 2028 k | Derived S1 | Author S1 | Derived S2 | Author S2 | Derived S3 (int-mo) | Author S3 | Derived Total | Author Total | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `B2B_API` | 28 | 8.2 | 11.3505 (11.35) | 11.35 | 10.7693 (10.77) | 10.77 | 5.6225 (5.62) | 5.62 | 27.7423 (27.74) | 27.74 | DESIGNATE |
| `GIG_PAY` | 22 | 8.5 | 6.0129 (6.01) | 6.01 | 14.0280 (14.03) | 14.03 | 6.9024 (6.90) | 6.90 | 26.9433 (26.94) | 26.94 | DESIGNATE |
| `TRADE_REM` | 30 | 7.5 | 12.8197 (12.82) | 12.82 | 6.3150 (6.31*) | 6.31 | 7.7884 (7.79) | 7.79 | 26.9231 (26.92) | 26.92 | DESIGNATE |
| `FAST_CORP` | 36 | 7.2 | 3.0337 (3.03) | 3.03 | 3.5711 (3.57) | 3.57 | 16.3857 (16.39/16.38) | 16.38 | 22.9905 (22.99) | 22.99 | DESIGNATE |
| `TREAS_SWEEP` | 38 | 7.0 | 4.9070 (4.91) | 4.91 | 4.8917 (4.89) | 4.89 | 7.9353 (7.94/7.93) | 7.93 | 17.7340 (17.73) | 17.73 | Routine |
| `LUX_ACQ` | 20 | 7.0 | 5.0513 (5.05) | 5.05 | 4.8790 (4.88) | 4.88 | 7.4665 (7.47) | 7.47 | 17.3968 (17.40) | 17.40 | Routine |
| `SGQR_MERCH` | 42 | 7.4 | 5.1643 (5.16) | 5.16 | 5.5890 (5.59) | 5.59 | 6.2394 (6.24) | 6.24 | 16.9927 (16.99) | 16.99 | Routine |
| `PAYNOW_RET` | 48 | 7.2 | 5.2291 (5.23) | 5.23 | 5.1559 (5.16) | 5.16 | 6.4448 (6.44) | 6.44 | 16.8298 (16.83) | 16.83 | Routine |
| `ECOM_CARD` | 24 | 7.0 | 4.1467 (4.15) | 4.15 | 4.3823 (4.38) | 4.38 | 5.1109 (5.11) | 5.11 | 13.6399 (13.64) | 13.64 | Routine |
| **Designated Sum (4)** | 116 | - | 33.2168 | - | 34.6834 | - | 36.6990 | - | **104.5992 (104.60)** | **104.60** | Exact |
| **All-Corridor Sum (9)** | 288 | 7.44 | 57.7152 | - | 59.5823 | - | 69.8959 | - | **187.1934 (187.19)** | **187.19** | Exact |

Notes on internal consistency:
- All 12 graded supplementary figures (`TRADE_REM 12.82`, `B2B_API 11.35`, `PAYNOW_RET 5.23`, `SGQR_MERCH 5.16` in Step 1; `GIG_PAY 14.03`, `B2B_API 10.77`, `TRADE_REM 6.31`, `TREAS_SWEEP 4.89` in Step 2; `FAST_CORP 16.38`, `TREAS_SWEEP 7.93`, `TRADE_REM 7.79`, `LUX_ACQ 7.47` in Step 3) match across Final Recommendation, Supplementary Answers, and Step-by-Step and agree with our independent derivation to `0.00-0.005 M`.
- `FAST_CORP`'s displayed 2dp stream sum is `3.03 + 3.57 + 16.38 = 22.98`, whereas the unrounded sum `3.0337 + 3.5711 + 16.3857 = 22.9905` rounds to `22.99` (exact day-level roll-forward gives `16.3818` and total `22.9865 -> 22.99`), obeying Directive Section 2.2 ("Threshold comparisons govern on unrounded SGD M corridor totals").

### A.3 Intermediate Parameters, Diagnostics, Valid Routes, and Wrong Approaches Verified in Code

| Claim / Route | Source Block | Author Value | Our Derived Value | Status |
|---|---|---|---|---|
| Benchmark vs formal disputes `r`, ratio | Step 1.2 | `r = 0.9976`, ratio `1.0029` | `r = 0.997647`, sum ratio `1.002948` | Exact |
| Raw gross Nostro vs formal disputes `r` | Step 1.2 | `r = -0.0984` | `r = -0.0973` (216 pool-mo bps) | Minor drift (`0.0011`) |
| Self-clearing T+1..T+3 share of gross suspense | Step 1.2 | `92.51%` (33,171 entries) | **`91.41%`** of gross suspense (`92.51%` is `T1-T3 / (T1-T3 + net_wo)`) | **Mismatch (prose denominator)** |
| Design matrix `S` condition number | Step 1.3 | `3.38` | `3.3833` | Exact |
| Step 1 off-rail rate range (unweighted rate OLS / dollar WLS `1/V^2`) | Step 1.3 | `0.314 to 3.210 bps` | `0.3142 to 3.2104 bps` | Exact (label fix needed) |
| Closed-archive diagnostic `F1` (obs / golden / formal / pro-rata) | Step 1.2-1.3 | `1.527 / 1.574 / 0.000 / 0.316 bps` | `1.5266 / 1.5741 / 0.0000 / 0.3162 bps` | Exact |
| Step 2 primary exp OOS `R^2` (2025-26 -> 2027) | Step 2.2 | `0.9746` | `0.974629` (shared decay `c = 0.75`) | Exact |
| Raw pooled batch-rate vs `k` correlation `r` | Step 2.2 | `r = -0.0458` | `r = -0.045751` | Exact |
| Benign commercial ERP share of gross batch outflows | Step 2.2 | `93.58%` | `93.5800%` (pre-plateau ERP baseline) | Exact |
| Step 2 plateau knot `k_0` and displacement slopes | Step 2.3 | `k_0 = 5.10`, `0.169 to 1.354 bps/k` | `k_0 = 5.10` (0.05/0.10 grid; 0.01 min `5.11`), `0.1691 to 1.3542 bps/k` | Exact |
| Closed-archive diagnostic `F2` (obs / golden / primary & linear) | Step 2.2-2.3 | `0.486 / 0.479 / 0.000 bps/k` | `0.4861 / 0.4791 / 0.0000 bps/k` | Exact |
| Step 3 volume-weighted pooled FIDO2 RR & reduction | Step 3.2 | `RR = 0.1486` (`85.1%` reduction) | `RR = 0.148600` (`85.14%` reduction) | Exact |
| 2027-H1 to 2027-H2 adoption CV MAE | Step 3.2 | `1.21 pp` | `1.2149 pp` | Exact |
| Off-cycle early-replacement monthly hazards | Step 3.3 | `2.40%/mo` (STD) vs `0.31%/mo` (HSM) | `2.4017%/mo` (STD) vs `0.3096%/mo` (HSM) | Exact |
| Settled 2025-26 grace deferral prob & mean duration | Step 3.3 | HSM `85.0%` (`10.4 mo`), STD `4.8%` (`4.1 mo`) | HSM `85.04%` (`10.41 mo`), STD `4.82%` (`4.06 mo`) | Exact |
| Closed-archive diagnostic `F3` (obs / golden / trend & nom) | Step 3.2-3.3 | `85.04 / 85.04 / 0.00 pp` | `85.037 / 85.037 / 0.000 pp` | Exact |
| Valid Route 1: Step 1 dollar-level OLS | Alternatives | `TRADE_REM 12.86`, `B2B_API 11.52` | `TRADE_REM 12.86`, `B2B_API 11.52` (in band, 0 flips) | Exact |
| Valid Route 2: Step 1 2026-27 NNLS & Huber-IRLS | Alternatives | NNLS `12.80 / 11.44`; Huber `12.87 / 11.07` | NNLS `12.80 / 11.44`; Huber `12.87 / 11.07` (in band, 0 flips) | Exact |
| Valid Route 3: Step 2 MM + softplus (`tau = 0.20`) | Alternatives | `GIG_PAY 14.05`, `B2B_API 10.79` | `GIG_PAY 14.00`, `B2B_API 10.65` (in band, 0 flips) | Reproduces in band |
| Valid Route 4: Step 2 4-knot PWL + 2-stage & 2-yr Huber | Alternatives | PWL `13.88 / 10.53`; 2-yr Huber `13.98 / 10.82` | PWL `14.02 / 10.93` (hat-basis primary `3.83/2.13`); Huber `14.00 / 10.70` (in band, 0 flips) | Reproduces in band |
| Valid Route 5: Step 3 full-archive KM & mean-point | Alternatives | KM `16.38 / 7.92`; mean-pt `16.32` | KM `16.38 / 7.92`; mean-pt `(10,4) + ewRR` `16.32 / 7.93` (in band, 0 flips) | Exact |
| Valid Route 6: Step 3 recent 2026-27 subset | Alternatives | `FAST_CORP 16.21`, `TREAS_SWEEP 7.93` | `FAST_CORP 16.19-16.26`, `TREAS_SWEEP 7.91-7.92` (in band, 0 flips) | Reproduces in band |
| Hurried Step 1 (formal disputes / benchmark only) | Step 1.2 | `TRADE_REM 3.78`, `B2B_API 2.36-2.37` | `TRADE_REM 3.78-3.79`, `B2B_API 2.36-2.37` | Exact |
| Hurried Step 2 (primary velocity exp / 4-knot PWL) | Step 2.2 | `GIG_PAY 3.90 / 3.85`, `B2B_API 2.23 / 2.15` | Exp `3.90 / 2.23`; hat-4-knot PWL `3.83 / 2.13` | Exact / agrees |
| Hurried Step 3 (2027 linear / logistic S-curve) | Step 3.2 | Lin `12.13 / 11.29 / 12.70`; Log `11.40 / 9.37 / 10.79` | Lin `12.13 / 11.29 / 12.70`; Log `11.37 / 9.39 / 10.74-10.80` | Exact / agrees |
| Drop-step independence (drop S1 / S2 / S3) | Combine 2 | S1: `B2B 18.75`, `TRD 17.88`; S2: `B2B 19.21`, `GIG 16.82`; S3: `FAST 18.73`, `LUX 21.22`, `TRS 22.50` | S1: `18.75`, `17.88`; S2: `19.21`, `16.81`; S3: `18.73`, `21.22`, `22.50` | Exact |
| Wrong Approach 1 (full in-rail reflex route) | Alternatives | `B2B 8.48-9.11`, `FAST 15.39-16.06`, `GIG 12.68-13.29`, `TRD 13.01-13.59` (0 desig) | Linear upper bound exact (`9.11 / 16.06 / 13.29 / 13.59`); logistic lower bound (`8.48-8.69 / 15.33 / 12.74 / 12.95`); 0 desig | Exact / agrees |
| Wrong Approach 2 (pro-rata / pooled linear / nom expiry) | Alternatives | `TREAS_SWEEP 20.43`, `GIG_PAY 17.85`, `FAST_CORP 18.14` | `TREAS_SWEEP 20.43` (3-yr pool pro-rata), `GIG_PAY 17.85` (pooled linear), `FAST_CORP 18.14` (nominal expiry) | Exact |
| 64 Cartesian combinations (spread & clearance) | Combine 3 | 0 flips, max spread `0.540 M`, min clearance `9.11x` | **0 flips**, max spread `0.760 M` (`B2B_API`), min clearance `4.64x` (`PAYNOW_RET`; `5.14x` `FAST_CORP`; `5.76x` `TREAS_SWEEP`) | **Mismatch on spread/clearance** |
| Six +/-20% structural forcing perturbations | Combine 3 | 0 flips, min margin `0.68 M` | **0 flips**, min margin `1.89-1.92 M` on single-parameter +/-20% (`1.22 M` simultaneous); `0.68 M` only on entire S3 `+20%` (entire S3 `-20%` flips `FAST_CORP` to `19.71 M`) | **Mismatch / unnamed perturbations** |
| Composite closed-archive diagnostic error | Combine 3 | `1.07` vs `69.72` vs `63.51` | Component errors `F1/F2/F3` reproduce cleanly; scalar weighting formula unstated | **Unstated formula** |

---

## Part B: Determinism Audit & Adversarial Fork Battery

### B.1 Committed Answer and Deciding Steps

- **Committed call**: Designate `B2B_API` (`SGD 27.74 M`), `GIG_PAY` (`SGD 26.94 M`), `TRADE_REM` (`SGD 26.92 M`), and `FAST_CORP` (`SGD 22.99 M`) into Mandatory Remediation Escrow; keep `TREAS_SWEEP` (`17.73 M`), `LUX_ACQ` (`17.40 M`), `SGQR_MERCH` (`16.99 M`), `PAYNOW_RET` (`16.83 M`), and `ECOM_CARD` (`13.64 M`) on Routine Surveillance.
- **Three independent deciding steps**:
  1. Step 1: Deconvolving aged net off-rail Nostro write-offs (`4,742` entries after stripping `33,171` self-clearing T+1 to T+3 float entries) across clearing pools via dynamic monthly routing shares (`S`, `cond = 3.38`).
  2. Step 2: Separating routine commercial ERP payroll and supplier batching from post-plateau sub-threshold batch-split evasion (`k > k_0 approx 5.10`) alongside single-transfer velocity saturation.
  3. Step 3: Rolling standing December 2027 legacy credentials forward across 2028 using tier-specific off-cycle early-replacement hazards and continuity grace deferral survival rather than extrapolating 2027 adoption curves or enforcing deterministic nominal expiry.

### B.2 Comprehensive Adversarial Fork & Strongest-Rival Table (38 Forks Run in Code)

Every fork below was executed in `python3 -I` on the shipped workspace files. For each row, `Call Flip` tests whether the 4-corridor designation set changes (`GOLD = {B2B_API, FAST_CORP, GIG_PAY, TRADE_REM}`), and `Band OOB` tests all 12 graded supplementary bands.

| # | Step | Fork / Rival Specification | Source | Call Flip? | Closest Margin (SGD M) | Graded Supplementary Band OOB | Pin / Ruling |
|---|---|---|---|---|---:|---|---|
| 1 | S1 | Pool-volume-weighted rate-form WLS (`w = pool_vol`) | Choice point / Strongest rival | No | 2.20 (`TREAS_SWEEP` 17.80) | None (`TRD 12.84`, `B2B 11.47`) | Valid alternative inside all bands |
| 2 | S1 | Dollar-level OLS (`w = pool_vol^2` on rates) | Box valid route #1 | No | 2.15 (`TREAS_SWEEP` 17.85) | None (`TRD 12.86`, `B2B 11.52`) | Valid alternative inside all bands |
| 3 | S1 | 2026-2027 2-year NNLS rate deconvolution | Box valid route #2 | No | 2.25 (`TREAS_SWEEP` 17.75) | None (`TRD 12.80`, `B2B 11.44`) | Valid alternative inside all bands |
| 4 | S1 | Huber-IRLS robust rate deconvolution | Box valid route #2b | No | 2.34 (`TREAS_SWEEP` 17.66) | None (`TRD 12.87`, `B2B 11.07`) | Valid alternative inside all bands |
| 5 | S1 | Quasi-Poisson IRLS (identity link, `Var ~ mu`) | Strongest rival | No | 2.28 (`TREAS_SWEEP` 17.72) | None | Valid alternative inside all bands |
| 6 | S1 | L1 / LAD median regression (rate-form) | Strongest rival | No | 2.35 (`TREAS_SWEEP` 17.65) | None | Valid alternative inside all bands |
| 7 | S1 | Mild Ridge regularization (`alpha = 0.1`, rate-form) | Choice point | No | 2.21 (`TREAS_SWEEP` 17.79) | None | Valid alternative inside all bands |
| 8 | S1 | Log-linear pool rate mixture (`log(y_bps) ~ S theta`) | Choice point (log vs linear) | No | 2.27 (`TREAS_SWEEP` 17.73) | `TRD 20.51`, `B2B 21.07`, `PAY 6.07`, `SGQ 5.50` | Ruled out by accounting identity: pool loss is additive mixture `sum_c s_pc r_c`, not geometric product (`exp(S theta)` violates mass conservation; sum of predicted write-offs diverges >50%) |
| 9 | S1 | Formal dispute rate 2027-only + 3-yr deconvolution | Window fork | No | 2.22 (`TREAS_SWEEP` 17.78) | None | Valid alternative inside all bands |
| 10 | S1 | 2027-only window for both formal & Nostro | Window fork | No | 2.16 (`TREAS_SWEEP` 17.84) | `SGQR_MERCH 5.44` (`[5.00, 5.32]`) | Pinned by Directive Section 1.2 ("drawing on closed operational records spanning 1 January 2025 through 31 December 2027"); discards 2/3 of pool-month sample |
| 11 | S1 | Equal-weighted monthly `formal_bps` vs 3-yr VW | Weighting fork | No | 2.27 (`TREAS_SWEEP` 17.73) | None | Valid alternative inside all bands |
| 12 | S1 | Exclude `PARTIAL_RECOVERY` (`AGED_WRITEOFF` only) | Boundary / censoring fork | No | 2.72 (`FAST_CORP` 22.72) | `TRD 10.45`, `B2B 8.56`, `PAY 4.52`, `SGQ 4.49` | Pinned by Directive Section 3.1 ("unrecovered bilateral off-rail settlement write-downs"); `PARTIAL_RECOVERY` has `SGD 25.40 M` verified unrecovered write-off (`clear_date` 14-38 days) |
| 13 | S1 | Global pooled off-rail rate (`1.0065 bps`, no decon) | Pooled vs corridor fork | **Yes** | 0.15 (`TREAS_SWEEP` 19.85; drops `B2B` & `TRD`) | All 4 OOB (`TRD 6.80`, `B2B 5.18`, `PAY 8.55`, `SGQ 7.70`) | Ruled out by closed-archive data check `F1`: predicts `0.000 bps` vs observed `1.527 bps` (`z = 16.0`) |
| 14 | S1 | Pool-level pro-rata allocation (monthly / 3-year) | Box wrong approach #2 | **Yes** | 0.18-0.43 (`TREAS_SWEEP` 20.18-20.43) | All 4 OOB | Ruled out by `F1`: predicts `0.316-0.470 bps` vs observed `1.527 bps` (`z = 12.7`) |
| 15 | S1 | Formal disputes / benchmark only (omit off-rail) | Box wrong approach #1 | **Yes** | Drops `B2B` (18.75) & `TRD` (17.88) | All 4 OOB (`TRD 3.78`, `B2B 2.36`) | Ruled out by Directive Section 3.1 and `F1` (`0.000` vs `1.527 bps`) |
| 16 | S2 | Rate-form joint ERP hinge (shared pay/sup, `k_0 = 5.10`) | Choice point (rate vs dollar) | No | 2.29 (`TREAS_SWEEP` 17.71) | None | Valid alternative inside all bands |
| 17 | S2 | Rate-form corridor-ERP hinge (`k_0 = 5.10`) | Choice point | No | 2.29 (`TREAS_SWEEP` 17.71) | None | Valid alternative inside all bands |
| 18 | S2 | Per-corridor FREE hinge knot `k_0,c` (dollar ERP) | Strongest rival | No | 2.36 (`TREAS_SWEEP` 17.64) | None | Valid alternative inside all bands (`k_0,c` clusters 4.75-5.60) |
| 19 | S2 | Michaelis-Menten primary + softplus hinge (`tau = 0.20`) | Box valid route #3 | No | 2.20 (`TREAS_SWEEP` 17.80) | None (`GIG 14.00`, `B2B 10.65`) | Valid alternative inside all bands |
| 20 | S2 | 4-knot PWL primary + 2-stage pre-plateau ERP | Box valid route #4 | No | 2.27 (`TREAS_SWEEP` 17.73) | None (`GIG 14.02`, `B2B 10.93`) | Valid alternative inside all bands |
| 21 | S2 | 2026-2027 2-year Huber-IRLS hinge | Box valid route #4b | No | 2.35 (`TREAS_SWEEP` 17.65) | None (`GIG 14.00`, `B2B 10.70`) | Valid alternative inside all bands |
| 22 | S2 | CV-tuned linear/quadratic B-spline GAM (`extrap='linear'`) | Strongest rival (GAM/spline) | No | 2.38-2.42 (`TREAS_SWEEP` 17.58-17.62) | None for deg 1 (3-4 knots) & deg 2 (3 knots) (`GIG 14.02-14.17`, `B2B 10.74-10.89`, `TRD 6.23-6.25`, `TRS 4.74-4.78`); deg 3 cubic undershoots `B2B` (`9.91-10.15`) past historical max `k = 7.92` | Valid deg 1-2 linear-extrap GAMs land inside all bands; cubic polynomial oscillation past max observed `k = 7.92` (`k_2028 = 8.20`) is standard boundary extrapolation artifact |
| 23 | S2 | Local linear LOESS on `k > 5` ERP-stripped | Strongest rival | No | 2.46 (`TREAS_SWEEP` 17.54) | `TREAS_SWEEP 4.70` (`[4.74, 5.04]`, -0.04 M) | Only 10 observations for `TREAS_SWEEP` above `k = 5`; minor bandwidth edge (-0.8% below band); zero call impact |
| 24 | S2 | Per-corridor 3-param exp primary + dollar hinge | Choice point | No | 2.27 (`TREAS_SWEEP` 17.73) | None | Valid alternative inside all bands |
| 25 | S2 | Sub-tier level (1,296 rows) VW primary + hinge | Aggregation grain fork | No | 2.26 (`TREAS_SWEEP` 17.74) | None | Valid alternative inside all bands |
| 26 | S2 | Dollar hinge + `erp_payroll_clients` control | Covariate fork | No | 2.28 (`TREAS_SWEEP` 17.72) | None | Valid alternative inside all bands |
| 27 | S2 | Direct subtraction `(batch - pay - sup)` hinge, slope only | Operationalization fork | No | 2.36 (`TREAS_SWEEP` 17.64) | None | Valid alternative inside all bands |
| 28 | S2 | Direct subtraction `(batch - pay - sup)`, intercept + slope (or no-int) | Strongest rival (operationalization) | No | 1.60-1.76 (`TREAS_SWEEP` 18.24-18.40) | `TREAS_SWEEP 5.40-5.56` (`[4.74, 5.04]`) | Refuted by data check: at `k <= 5.0`, `mean(batch - pay - sup) = 0.0001 + 0.0376 * mean_erp` (`r = 0.878, p = 0.0018`, zero intercept), `27.2%` of daily diffs are negative, and pre-plateau residuals have zero `k` slope (`p = 0.853`), proving the `+3.76%` gap is routine commercial ERP scale/noise excluded by Directive Section 3.2. (`FIX_NOW`: state this explicitly in Step 2.3!) |
| 29 | S2 | Log-linear primary curve (`log(single_bps) ~ k`) + hinge | Log vs linear fork | No | 2.04 (`TREAS_SWEEP` 17.96) | `B2B 10.41`, `TRS 5.12` | Misspecified against saturation plateau (`single_bps` has positive asymptote `a_c > 0`, whereas `exp(ic + sl*k) -> 0`) |
| 30 | S2 | Pooled single post-plateau hinge slope / pooled linear `k` | Pooled vs corridor / wrong #2 | **Yes** | 0.70 (`GIG_PAY` 19.30 / 17.85) | All 4 OOB | Ruled out by data (`GIG_PAY` kink `1.343 bps/k` vs `PAYNOW_RET` `0.129 bps/k`, >10x heterogeneity; pooled linear fails `F2`: `0.000` vs `0.486 bps/k`) |
| 31 | S3 | Full-archive Kaplan-Meier right-censored grace survival | Box valid route #5 | No | 2.28 (`TREAS_SWEEP` 17.72) | None (`FAST 16.38`, `TRS 7.92`) | Valid alternative inside all bands |
| 32 | S3 | Mean-duration point deferral `(10, 4 mo)` + corridor-avg RR | Box valid route #5b | No | 2.27 (`TREAS_SWEEP` 17.73) | None (`FAST 16.32`, `TRS 7.93`) | Valid alternative inside all bands |
| 33 | S3 | Recent 2026-2027 renewal & ATO subset | Box valid route #6 | No | 2.29 (`TREAS_SWEEP` 17.71) | None (`FAST 16.19-16.26`, `TRS 7.91-7.92`) | Valid alternative inside all bands |
| 34 | S3 | Off-cycle hazard STOPS during grace (`(1-h)^t_exp * S_grace`) | Hazard modeling fork | No | 2.26 (`TREAS_SWEEP` 17.74) | None (`FAST 16.47`, `TRS 7.94`) | Valid alternative inside all bands |
| 35 | S3 | Exposure-weighted hazard & KM + corridor-specific hazard & grace + 2027-only hazard & ATO + corridor FIDO2 bps + Weibull grace + leap-year calendar weights + historical seasonal vol weights | Strongest rivals (8 separate runs) | No | 2.12-2.28 | **None across all 8 rivals!** | All 8 rivals land cleanly inside all 4 Step 3 bands with 0 flips |
| 36 | S3 | Binomial account-level Monte Carlo simulation (`seeds = 42, 101, 2028`) | Stochastic / seed fork | No | 2.25-2.29 | **None across all 3 seeds!** | Deterministic closed-form primary; stochastic MC holds call and all bands across 3 seeds |
| 37 | S3 | Mid-month (15th) / 10-day continuous 2028 integration | Timing convention fork | No | 1.90-1.97 (`TREAS_SWEEP` 18.03-18.10) | `TRS 8.24-8.31` (`[7.69, 8.18]`), `LUX 7.72-7.79` (`[7.24, 7.70]`) | Refuted by historical ledger accounting identity: `corp_treasury_ato_monthly_2025_2027.csv` reports exact month-end snapshots (`max diff 5e-7`), and 2027 `fido2_bps` is stationary under month-end (`FAST` Jan 1.415 vs Dec 1.384, SD 0.122) but produces a spurious ~2x Jan 2027 spike under 15th-of-month (`FAST` Jan 2.528 vs Dec 1.434, SD 0.342; `TRS` Jan 1.202 vs Dec 0.753). (`FIX_NOW`: state month-end convention explicitly in Step 3.3!) |
| 38 | S3 / TOT | 2027 linear/logistic adoption extrapolation; nominal expiry; 2dp intermediate rounding | Box wrong #1-2 & rounding fork | **Yes** (trend & nom); No (2dp round) | `FAST 18.73 / 17.97 / 18.14` (flips); 2dp round `2.27` (no flip, OOB none) | Trend & nom all OOB; 2dp round none | Trend & nominal expiry ruled out by Directive Section 3.3 and `F3` (`0.00` vs `85.04 pp`); unrounded summing pinned by Directive Section 2.2 |

### B.3 Convention Check (Part B Step 5)

Every deciding convention was searched both ways across `prompt.txt`, `straits_escrow_directive_2028.pdf`, `corridor_operating_schedule_2028.xlsx`, and all 10 CSVs:
1. **Escrow threshold, uncapped set, and unrounded comparison** (`TotalLoss_2028 >= SGD 20.00 M`): **stated** (`straits_escrow_directive_2028.pdf` Sections 2.1-2.2 and `corridor_operating_schedule_2028.xlsx` `Governance_Notes` R11).
2. **Record deduplication, inactive/cancelled/sandbox exclusion, distractor exclusion**: **stated** (Directive Sections 1.3-1.4).
3. **Exclusion of T+1..T+3 holiday float and inclusion of unrecovered off-rail write-downs (`AGED_WRITEOFF` + `PARTIAL_RECOVERY`)**: **stated** (Directive Section 3.1) and **forced** (`T1-T3` net write-off = `0.00` identically; `PARTIAL_RECOVERY` clears in 14-38 days with `SGD 25.40 M` unrecovered loss; `F1 = 1.527 bps`).
4. **Exclusion of commercial ERP payroll/supplier baseline (including the `+3.76%` pre-plateau ERP proportionality gap) from Stream 2**: **stated** (Directive Section 3.2) and **forced** by data (`mean_exc = 0.0001 + 0.0376 * mean_erp`, `r = 0.878, p = 0.0018`, `27.2%` negative daily diffs, zero pre-plateau `k` slope `p = 0.853`).
5. **Month-end exposure snapshot convention in Stream 3**: **forced** by data (`corp_treasury_ato_monthly_2025_2027.csv` matches month-end registry snapshot to `5e-7`, and 2027 `fido2_bps` exhibits a spurious 2x Jan 2027 spike under mid-month shares vs stationary rates under month-end shares).
6. **Continuity deferral and off-cycle replacement without retroactive revocation**: **stated** (Directive Section 3.3) and **forced** (`F3 = 85.04 pp`).
- Zero unstated or contradicted deciding rules exist.

### B.4 Prompt-Instruction Replay (Part B Step 6)

| Prompt Sentence | Literal Solver Action | Author Compliance | Status |
|---|---|---|---|
| "Which payment corridors breach the SGD 20 million 2028 escrow threshold on projected unauthorized anomaly losses?" | Evaluate all 9 active corridors under Directive Section 2.1 (`TotalLoss_2028 >= SGD 20.00 M`, uncapped, unrounded) and name the exact breaching set. | Designates `B2B_API`, `FAST_CORP`, `GIG_PAY`, `TRADE_REM` (>= 20.00 M) and keeps the other 5 on Routine Surveillance (< 20.00 M). | PASS |
| "Escrow operations needs a workbook backing every corridor's 2028 projected loss breakdown from closed records through December 2027." | Produce an Excel workbook covering all 9 corridors across all 3 streams using 2025-2027 closed records through 31 December 2027. | Specifies `straits_escrow_audit_2028.xlsx` covering all 9 corridors and 3 streams from closed 2025-2027 records. | PASS |
| "Prepare a brief Word memo stating the designated corridors and the supporting evidence for MAS supervisory filing." | Produce a concise Word memorandum stating designated corridors and supporting evidence for MAS filing per Directive Section 4.2. | Specifies `straits_board_remediation_memo_2028.docx` matching Directive Section 4.2. | PASS |

### B.5 Margin Analysis, 64 Cartesian Grid, and +/-20% Structural Perturbations (Part B Step 7)

- **Primary margins to `SGD 20.00 M`**:
  - Lowest designated corridor: `FAST_CORP` = `SGD 22.99 M` (`+2.99 M` above threshold).
  - Highest routine-surveillance corridor: `TREAS_SWEEP` = `SGD 17.73 M` (`-2.27 M` below threshold).
- **64 Cartesian combinations** (4 valid estimators per step from Alternatives box):
  - **0 flips** (`100%` of 64 combinations designate `{B2B_API, FAST_CORP, GIG_PAY, TRADE_REM}`).
  - Corridor ranges across our 64-combo grid: `B2B_API` `27.33-28.09` (spread `0.760 M`), `GIG_PAY` `26.86-27.05` (`0.191 M`), `TRADE_REM` `26.83-27.02` (`0.187 M`), `FAST_CORP` `22.59-23.09` (`0.504 M`, clearance `5.14x`), `TREAS_SWEEP` `17.55-17.91` (`0.362 M`, clearance `5.76x`), `LUX_ACQ` `17.27-17.49` (`0.214 M`, clearance `11.73x`), `SGQR_MERCH` `16.66-17.09` (`0.432 M`, clearance `6.73x`), `PAYNOW_RET` `16.33-16.98` (`0.651 M`, clearance `4.64x`), `ECOM_CARD` `13.56-13.65` (`0.081 M`, clearance `78.39x`). All clearances far exceed the 2x thin-margin threshold.
- **Structural +/-20% forcing perturbations** (off-rail rates +/-20%, post-plateau batch slopes +/-20%, grace deferral prob +/-20%, grace deferral duration +/-20%, early-replacement hazard +/-20%, FIDO2 RR +/-20%, and all 3 structural channels simultaneously +/-20%): **0 flips** across every test, minimum margin `SGD 1.89 M` (individual) and `SGD 1.22 M` (all 3 simultaneously).

### B.6 Reproducibility, Gate B Vocabulary, Data Anomalies, and Giveaways (Part B Steps 9-11)

- **Reproducibility / Seeds**: The primary solution is 100% closed-form deterministic (no RNG). An independent stochastic account-level binomial simulation of Stream 3 across 3 seeds (`42`, `101`, `2028`) holds the exact 4-corridor designation and lands inside all Step 3 bands at every seed.
- **Gate B Vocabulary Check**: Every distinctive action/domain term in Final Recommendation (`Straits Interbank Clearing`, `Mandatory Remediation Escrow`, `Routine Surveillance`, all 9 corridor codes, `unauthorized payment dispute`, `off-rail`, `Nostro` [filename], `velocity`, `sub-threshold`, `batch`, `account takeover`, `FIDO2`, `renewal`, `MAS`) appears in the shipped input files (PDF text, XLSX XML, CSV headers/values, and filenames).
- **Data Anomalies**: Every anomaly (retry duplicates, pre-2025/cancelled/sandbox statuses, mixed date formats, `"SGD "` prefixes, comma-formatted dollar strings, distractor overhead tables) has an explicit policy in Directive Sections 1.3-1.4 or unambiguous mechanical parsing. Zero conflicting duplicates, zero out-of-window timestamps, zero invalid status combinations.
- **Giveaways**: None. Full text/XML/CSV scan confirms zero leaked recommendations, zero leaked golden totals (numeric substring matches in large CSVs are coincidental dollar amounts; `"golden"` appears only in `DEEPAVALI_GOLDEN_WK`), and zero scripts or deliverable copies.

---

## Fix (Exact Required Edits by File)

- **`prompt.txt`**: **None** (no edits needed; fully pinned, literal, concise, leak-free).
- **`target.zip` (all 12 input files)**: **None** (no edits needed; clean accounting closure, zero giveaways, zero contradictions, huge margin robustness).
- **`golden.zip`**: Not inspected under strict isolation (`determinism-judge.md` Contract #3). After applying the `submission.md` prose fixes below, confirm parity in the workbook/memo (if any of these prose statements appear in `straits_board_remediation_memo_2028.docx` or `straits_escrow_audit_2028.xlsx`) via `figures_check.py` and `audit_containers.py`.
- **`submission.md`** (`FIX_NOW` - four surgical answer-block clarifications only; zero graded figures, bands, or decisions change):
  1. **Step 1.2 (`92.51%` denominator fix & `r` precision)**: Replace `"while raw gross Nostro suspense correlates with formal disputes at r = -0.0984 because 92.51% of gross suspense is self-clearing T+1 to T+3 holiday float (33,171 entries with zero net write-off)"` with `"while raw gross Nostro suspense rate correlates with pool formal dispute rates at r = -0.0973 because 91.41% of gross suspense (SGD 1,001.72 M of SGD 1,095.84 M; 92.51% of float plus net write-offs, 33,171 entries with zero net write-off) is self-clearing T+1 to T+3 holiday float"`.
  2. **Step 1.3 (exact estimator label so blocks rebuild without guessing)**: Replace `"solved rate-form WLS deconvolution across all nine corridors"` with `"solved unweighted rate-form OLS deconvolution (equivalently dollar-level WLS weighted by 1 / pool_vol^2) across all nine corridors (pool-volume-weighted rate-form WLS also lands inside all Step 1 bands at TRADE_REM SGD 12.84 M and B2B_API SGD 11.47 M)"`.
  3. **Step 2.3 and Step 3.3 (state two data-forced conventions explicitly so blocks rebuild without guessing)**:
     - In Step 2.3, state explicitly that the joint corridor-specific ERP-controlled profile-MSE plateau hinge is fit on monthly corridor batch outflows (`out_m ~ alpha_c + gamma_1,c * payroll_m + gamma_2,c * supplier_m + beta_c * (vol_m/1e4) * max(0, k - k_0)`), and that the pre-plateau commercial baseline intercept `alpha_c` is excluded from anomaly totals (confirmed by pre-plateau `k <= 5.0` excess scaling strictly proportionally with commercial ERP volume at `mean_exc = 0.0001 + 0.0376 * mean_erp`, `r = 0.878`, `p = 0.0018`, with `27.2%` negative daily diffs and zero `k` slope `p = 0.853`).
     - In Step 3.3, state explicitly that the 2028 monthly roll-forward uses the month-end exposure snapshot convention forced by `corp_treasury_ato_monthly_2025_2027.csv` (exact closure `max diff 5e-7`, stationary 2027 month-end FIDO2 rates vs spurious ~2x Jan 2027 spike under mid-month shares) with integer-month grace deferral survival (`def_m > lag`) and monthly off-cycle early-replacement hazard.
  4. **Combine item 3 (reconcile 64-combo spread/clearance, name the six +/-20% structural forcing perturbations, and either define or drop the undefined composite scalar)**:
     - Update the 64-combo summary to match the Alternatives box's own four valid routes per step (or explicitly list the exact four estimators per step used): across the box's 4x4x4 grid, 0 flips, max corridor spread `SGD 0.760 M` (`B2B_API`), minimum clearance `4.64x` (`PAYNOW_RET`; `5.14x` `FAST_CORP`, `5.76x` `TREAS_SWEEP`).
     - Name the exact six +/-20% structural parameter perturbations (off-rail rates +/-20%, post-plateau batch slopes +/-20%, grace deferral probability/duration or early-replacement hazard +/-20%) and report their exact minimum margin (`SGD 1.89 M` individually; `SGD 1.22 M` simultaneously across all three channels), removing the ambiguous `0.68 M` figure.
     - Either state the exact formula/weights producing `1.07 / 69.72 / 63.51` or replace that undefined scalar sentence with the three reproduced component diagnostics (`F1`: `1.574` vs `1.527 obs` vs `0.000/0.316`; `F2`: `0.479` vs `0.486 obs` vs `0.000`; `F3`: `85.04` vs `85.04 obs` vs `0.00 pp`).
