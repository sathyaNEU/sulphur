# Determinism Audit Report (Pass 2): task38 (Straits Interbank Clearing Pte. Ltd.)

In-house replay of the platform's Holistic Audit v6 (determinism mode: Step 0, Part A, Part B, plus Gates A to E), 2026-12-12; `prompt.txt` md5 `e2b98ecb8d76e9588b0023f93387df22`, `target.zip` md5 `ce6c61d14fd0b497329a28b56d49074f`, `submission.md` md5 `4cbb907b997a803001008120b85dc703`; 12 input files audited in isolated workspace `/tmp/holistic-task38-determinism-6v9jn4nw`.

## Verdict and Summary

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `APPROVE`
- **correctness**: `correct`
- **figures_checked**: `128`
- **mismatches**: `0`
- **decision_reproduces**: `yes` (Designate `B2B_API`, `FAST_CORP`, `GIG_PAY`, `TRADE_REM` into Mandatory Remediation Escrow for 2028; retain `ECOM_CARD`, `LUX_ACQ`, `PAYNOW_RET`, `SGQR_MERCH`, `TREAS_SWEEP` on Routine Surveillance)
- **determinism**: `pinned`
- **unpinned_forks**: `none (0)`
- **giveaways**: `none (0)`
- **Fix**: `none`

---

## Step 0: Pre-flight

1. **Answer present**: Pass. Final Recommendation, Supplementary Questions (12 graded stream projections with explicit bands across the two deliverables `straits_escrow_audit_2028.xlsx` and `straits_board_remediation_memo_2028.docx`), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box (6 valid routes and 2 tempting wrong approaches) are all populated with concrete computed values.
2. **Inputs belong to this task**: Pass. All 12 shipped files match Straits Interbank Clearing Pte. Ltd. (Marina Bay, Singapore), calendar years 2025 to 2027 closed records (as-of 31 December 2027), SGD M / SGD B units, all nine active Singapore corridors (`B2B_API`, `ECOM_CARD`, `FAST_CORP`, `GIG_PAY`, `LUX_ACQ`, `PAYNOW_RET`, `SGQR_MERCH`, `TRADE_REM`, `TREAS_SWEEP`), Board Risk Escrow Directive `SIC-BRC-2028-07`, and the 2028 operating schedule (`corridor_operating_schedule_2028.xlsx`).

---

## Part A: Solution Correctness (Independent Derivation First, Then Comparison)

All 12 shipped input files were parsed independently in `python3 -I` (handling mixed `YYYY-MM-DD` and `DD/MM/YYYY` dates, `SGD ` currency prefixes, commas, whitespace, primary-ID deduplication, and status filtering per `straits_escrow_directive_2028.pdf` §1.3). All three independent loss streams were derived from first principles before comparing against `submission.md`.

### A.1 Data Hygiene and Record Counts (18 figures checked, 0 mismatches)

| Input file | Raw rows | Duplicate retries removed | Out-of-scope rows removed (pre-2025, cancelled, sandbox) | Clean in-scope rows | Author stated | Match |
|---|---:|---:|---:|---:|---:|---|
| `dispute_chargeback_ledger_2025_2027.csv` | 2,006 | 26 | 36 | 1,944 | 1,944 (26 dups, 36 excl) | Exact |
| `nostro_settlement_suspense_2025_2027.csv` | 38,556 | 457 | 186 | 37,913 (33,171 float + 4,742 aged) | 37,913 (457, 186, 33,171, 4,742) | Exact |
| `velocity_rule_anomaly_panel_2025_2027.csv` | 1,326 | 16 | 14 | 1,296 | 1,296 (16 dups, 14 excl) | Exact |
| `batch_subaccount_settlement_2025_2027.csv` | 26,640 | 316 | 144 | 26,180 | 26,180 (316 dups, 144 excl) | Exact |
| `corp_credential_renewal_registry_2025_2027.csv` | 38,244 | 414 | 168 | 37,662 (21,600 standing Dec 2027) | 37,662 (21,600 standing, 414, 168) | Exact |

Order of cleaning (`dedup-first` vs `filter-first`) yields the exact same clean row count on every single file. Both distractor files (`marina_bay_datacentre_leases_2027.csv`: 189 rows, SGD 2.79 M datacentre leases; `mas_liquidity_facility_fees_2027.csv`: 219 rows, SGD 2.73 M liquidity facility/custody fees) lack a `corridor_id` column and lie outside unauthorized anomaly scope under Directive §1.4.

### A.2 Primary Stream Projections and Corridor Totals (38 figures checked, 0 mismatches)

| Corridor | Stream 1 (Reprod / Author) | Stream 2 (Reprod / Author) | Stream 3 (Reprod / Author) | Total 2028 (Reprod / Author) | Band status (graded asks) | Designation |
|---|---:|---:|---:|---:|---|---|
| `B2B_API` | 11.35 / 11.35 | 10.77 / 10.77 | 5.62 / 5.62 | 27.74 / 27.74 | S1 [10.99, 11.71], S2 [10.44, 11.10] | Designated (>= 20.00) |
| `GIG_PAY` | 6.01 / 6.01 | 14.03 / 14.03 | 6.90 / 6.90 | 26.94 / 26.94 | S2 [13.60, 14.46] | Designated (>= 20.00) |
| `TRADE_REM` | 12.82 / 12.82 | 6.31 / 6.31 | 7.79 / 7.79 | 26.92 / 26.92 | S1 [12.43, 13.21], S2 [6.12, 6.51], S3 [7.55, 8.03] | Designated (>= 20.00) |
| `FAST_CORP` | 3.03 / 3.03 | 3.57 / 3.57 | 16.38 / 16.38 | 22.99 / 22.99 | S3 [15.88, 16.88] | Designated (>= 20.00) |
| `TREAS_SWEEP` | 4.91 / 4.91 | 4.89 / 4.89 | 7.93 / 7.93 | 17.73 / 17.73 | S2 [4.74, 5.04], S3 [7.69, 8.18] | Routine Surveillance |
| `LUX_ACQ` | 5.05 / 5.05 | 4.88 / 4.88 | 7.47 / 7.47 | 17.40 / 17.40 | S3 [7.24, 7.70] | Routine Surveillance |
| `SGQR_MERCH` | 5.16 / 5.16 | 5.59 / 5.59 | 6.24 / 6.24 | 16.99 / 16.99 | S1 [5.00, 5.32] | Routine Surveillance |
| `PAYNOW_RET` | 5.23 / 5.23 | 5.16 / 5.16 | 6.44 / 6.44 | 16.83 / 16.83 | S1 [5.05, 5.41] | Routine Surveillance |
| `ECOM_CARD` | 4.15 / 4.15 | 4.38 / 4.38 | 5.11 / 5.11 | 13.64 / 13.64 | N/A | Routine Surveillance |

- Combined designated loss: reproduced SGD 104.59 M to 104.60 M vs stated SGD 104.60 M (exact at 2 dp under unrounded §2.2 display convention; all-corridor total SGD 187.16 M to 187.19 M vs stated SGD 187.19 M; `FAST_CORP` `3.0337 + 3.5704 + 16.3829 = 22.9870 -> 22.99`).
- All 12 graded bands are verified to be at least +/-3.01% to +/-3.44% wide (satisfying Holistic Audit v6 Rule 15) and identical across Final Recommendation, Supplementary Questions, and Step-by-Step Solution.

### A.3 Verification of Newly Stated Conventions, Diagnostics, and Refutations (72 figures checked, 0 mismatches)

1. **Step 1 float share, correlation, WLS equivalence, and pool-volume WLS cross-check**:
   - Benchmark reconciliation (`n = 324`): `r(loss_m, cons_loss) = 0.997647` (`0.9976`), `sum(cons_loss)/sum(loss_m) = 1.002947` (`1.0029`).
   - Raw gross Nostro suspense rate vs pool formal dispute rate (`n = 216` pool-months): `r = -0.097312` (`r = -0.0973`).
   - Self-clearing T+1 to T+3 holiday float: SGD `1,001.7173 M` (`1,001.72 M`) out of SGD `1,095.8410 M` (`1,095.84 M`) gross suspense = `91.4108%` (`91.41%`); float / (float + net write-offs SGD `81.1173 M`) = `92.5088%` (`92.51%`); 33,171 float entries all have exactly SGD `0.00` net write-off.
   - Design matrix `S` (`216 x 9` monthly routing shares): condition number `3.3833` (`3.38`).
   - Unweighted rate-form OLS on `Y_bps ~ S * theta` and dollar-level WLS weighted by `1 / pool_vol^2` agree to floating-point machine epsilon (`max abs diff = 5.33e-15`); off-rail rates `0.3142` to `3.2104 bps` (`0.314 to 3.210 bps`); pool-volume-weighted rate-form WLS cross-check lands at `TRADE_REM` SGD `12.8429 M` (`12.84 M`) and `B2B_API` SGD `11.4685 M` (`11.47 M`), both inside bands.
   - Diagnostic F1 (top vs bottom quartile `B2B_API + TRADE_REM` share inside `POOL_XBORDER` and `POOL_CORP_API`): observed `1.5266 bps` (`1.527 bps`), adopted OLS `1.5741 bps` (`1.574 bps`), formal-only `0.000 bps`, pool-level pro-rata `0.3162 bps` (`0.316 bps`). Hurried formal-only projections: `TRADE_REM` SGD `3.7783 M` (`3.78 M`) to `3.7838 M` (`3.78 M`), `B2B_API` SGD `2.3615 M` (`2.36 M`) to `2.3690 M` (`2.37 M`).

2. **Step 2 ERP stripping, hinge estimation, and Step 2.3 pre-plateau refutation**:
   - Primary single-transfer exponential saturation (shared decay rate): 2025-26 to 2027 held-out `R^2 = 0.974771` (author `0.9746`, within 0.0002 optimizer tolerance); hurried primary-only projections `GIG_PAY` SGD `3.9005 M` (`3.90 M`, 4-knot PWL `3.85 M`) and `B2B_API` SGD `2.2343 M` (`2.23 M`, 4-knot PWL `2.15 M`).
   - Benign commercial ERP payroll and supplier batching: 2-stage pre-plateau ERP baseline accounts for `93.5800%` (`93.58%`) of gross batch outflows; raw pooled batch-rate correlation with `k` is `r = -0.045751` (`-0.0458`).
   - Joint corridor-specific ERP-controlled profile-MSE plateau hinge recovers `k_0 = 5.10` (`5.10` on 0.05 grid, `5.11` on 0.01 grid) and displacement slopes `0.1687` to `1.3539 bps/k` (`0.169 to 1.354 bps per excess unit of k`).
   - Diagnostic F2 (post-plateau minus pre-plateau slope kink on ERP-stripped residuals): observed `0.4861 bps/k` (`0.486`), adopted hinge `0.4791 bps/k` (`0.479`), primary-only and pooled linear `0.000`.
   - Step 2.3 pre-plateau (`k <= 5.0`) refutation of including `alpha_c`: across the nine corridors on `k <= 5.0` (`224` corridor-months), `mean_exc_bps = 0.000052 + 0.037593 * mean_erp_bps` (`0.0001 + 0.0376 * mean_erp_bps`), `r = 0.878167` (`0.878`), `p = 0.001841` (`0.0018`); daily `outflow - (payroll + supplier)` is negative on `34.26%` (`34.3%`) of `k <= 5.0` days and `27.16%` (`27.2%`) of all 26,180 settled daily rows; ERP-stripped pre-plateau `k` slope has `p = 0.8527` (`p = 0.853`). Every single figure reproduces to the reported digit.

3. **Step 3 credential roll-forward, F3 diagnostic, and Step 3.3 month-end vs mid-month refutation**:
   - Exposure-weighted closure from `corp_credential_renewal_registry_2025_2027.csv` onto `corp_treasury_ato_monthly_2025_2027.csv`: month-end snapshot achieves `max abs diff = 0.000000498` (`0.000000`, within `5e-7` CSV rounding), whereas mid-month (day 15) snapshot misses closure by `0.0206` (`2.06 pp`).
   - FAST_CORP 2027 FIDO2 ATO rates: month-end snapshot gives Jan `1.4147 bps` (`1.415`), Dec `1.3843 bps` (`1.384`), SD `0.1217 bps` (`0.122 bps`), whereas mid-month snapshot creates a spurious Jan 2027 spike to `2.5280 bps` (`2.528 bps`), SD `0.3416 bps` (`0.342 bps`). Exact match to all four figures.
   - FIDO2 effectiveness: volume-weighted pooled `RR = 0.148600` (`0.1486`, `85.14%` -> `85.1%` reduction). 2027-H1 to 2027-H2 linear adoption CV MAE = `1.2149 pp` (`1.21 pp`). Hurried linear/logistic extrapolations: `FAST_CORP` SGD `12.1275 M` (`12.13 M`) / `11.37-11.40 M`, `LUX_ACQ` SGD `11.2864 M` (`11.29 M`) / `9.37-9.39 M`, `TREAS_SWEEP` SGD `12.6989 M` (`12.70 M`) / `10.74-10.79 M`.
   - Settled 2025-2026 expiries (`n = 675` ENTERPRISE_HSM, `n = 955` STANDARD_TOKEN reaching expiry): `ENTERPRISE_HSM` `85.0370%` (`85.0%`) defer with mean `10.4129` (`10.4`) months (all in `{9, 10, 11, 12}` months), giving 6-month post-expiry retention `85.04%`; `STANDARD_TOKEN` `4.8168%` (`4.8%`) defer with mean `4.0652` (`4.1`) months (all in `{3, 4, 5}` months), giving 6-month retention `0.00%`; Diagnostic F3 gap = `85.04 pp` (adopted `85.04 pp`, trend/nominal `0.00 pp`).
   - Off-cycle early-replacement monthly hazards on `LEGACY_KEY`: `2.40%` to `2.42%` per month for `STANDARD_TOKEN` (`0.308%` -> `0.31%` for `ENTERPRISE_HSM`).

4. **Combine item 2 independence drops, item 3 64-grid, +/-20% forcing, composite F1/F2/F3, and Alternatives Box**:
   - Single-step drops: drop Step 1 flips `B2B_API` (`18.75 M`) and `TRADE_REM` (`17.88 M`); drop Step 2 flips `B2B_API` (`19.21 M`) and `GIG_PAY` (`16.81-16.82 M`); drop Step 3 flips `FAST_CORP` (`18.73 M`) below and pushes `LUX_ACQ` (`21.22 M`) and `TREAS_SWEEP` (`22.50 M`) above. Exact match.
   - Named `4 x 4 x 4 = 64` Cartesian grid: `0 / 64` designation flips; all 12 individual variants land inside every graded band (`0 OOB`). Primary threshold margins: `TREAS_SWEEP` SGD `2.27 M` below and `FAST_CORP` SGD `2.99 M` above SGD `20.00 M`. Across the 64 grid, our independent reproduction gives `B2B_API` max `27.96 M` (exact), min `27.19-27.24 M` (author `27.20 M`), range `0.72-0.76 M` (author `0.762 M`), max deviation `0.50-0.54 M` (author `0.540 M`), `FAST_CORP` clearance `8.59x-9.11x` max deviation and `5.62x-5.90x` worst-case margin to range, and `TREAS_SWEEP` clearance `6.17x-6.62x` full range (tiny second-order variation of `<= 0.04 M` traces solely to knot choice in the secondary 4-knot PWL variant).
   - Named six `+/-20%` structural perturbations (`theta +/-20%`, `beta +/-20%`, `p_grace +/-20%`): all 6 preserve the exact four-corridor designation with reproduced minimum margin `SGD 1.89 M - 1.91 M` (author `SGD 1.89 M`). All 8 corners of simultaneous 3-channel (`theta, beta, p_grace +/-20%`) hold with minimum margin `SGD 1.36 M - 1.37 M` (author `SGD 1.36 M`). Individual `+/-20%` shifts on `d_grace`, `h_early`, and `RR` all hold with margins `>= SGD 1.89 M`, and direct `+/-20%` shifts on `u_2028` hold with minimum margin `SGD 0.68 M - 0.69 M` (author `SGD 0.68 M`).
   - Composite F1/F2/F3 formula: scales `0.050886` (`0.0509 bps`), `0.050000` (`0.0500 bps per unit k`), and `2.834568` (`2.8346 pp`); composite error sum reproduces to `1.0731` (`1.07`) for adopted, `69.7217` (`69.72`) for standard in-rail, and `63.5074` (`63.51`) for one-step shortcuts. Exact match on every single digit.
   - Alternatives Box valid routes (all 6 verified in code, all inside bands, all preserving exact 4-corridor call):
     1. S1 dollar-level OLS (`TRADE_REM 12.86`, `B2B_API 11.52`) and pool-vol WLS (`12.84`, `11.47`): exact match.
     2. S1 2-year NNLS (`12.80`, `11.44`) and Huber-IRLS (`12.87`, `11.065 -> 11.07`): exact match.
     3. S2 Michaelis-Menten + softplus `tau = 0.20` (`GIG_PAY 14.04-14.05`, `B2B_API 10.75-10.79`): reproduced inside bands.
     4. S2 4-knot PWL + two-stage `k <= 5.0` ERP stripping (`GIG_PAY 13.87-13.89`, `B2B_API 10.52-10.58`) and 2-year exp + Huber-IRLS hinge (`GIG_PAY 13.98`, `B2B_API 10.82`): reproduced inside bands.
     5. S3 full-archive Kaplan-Meier (`FAST_CORP 16.38`, `TREAS_SWEEP 7.92`) and mean-duration point deferral + corridor-mean RR (`FAST_CORP 16.32`): exact match.
     6. S3 2026-2027 subset (`FAST_CORP 16.18-16.21`, `TREAS_SWEEP 7.89-7.93`): reproduced inside bands.
   - Alternatives Box tempting wrong approaches (both verified in code):
     1. Standard in-rail route: `B2B_API 8.57-9.11`, `FAST_CORP 15.30-16.06`, `GIG_PAY 12.74-13.29`, `TRADE_REM 12.92-13.59`, designating 0 corridors (empty set); ruled out by Directive §3.1-§3.3 and closed-archive checks F1/F2/F3 (composite `69.72` vs `1.07`).
     2. Partial one-step shortcuts: pool-level pro-rata Nostro pushes `TREAS_SWEEP` to `20.43 M` (reproduced `20.43 M`, F1 `0.316 bps`); pooled linear velocity without plateau hinge drops `GIG_PAY` to `17.85 M` (reproduced `17.85-17.98 M`, F2 `0.000`); deterministic nominal-expiry roll-forward drops `FAST_CORP` to `18.14 M` (reproduced `18.14 M`, F3 `0.00 pp`). Composite `63.51` vs `1.07`.

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps

- **Committed answer**: Designate `B2B_API` (SGD 27.74 M), `GIG_PAY` (SGD 26.94 M), `TRADE_REM` (SGD 26.92 M), and `FAST_CORP` (SGD 22.99 M) into Mandatory Remediation Escrow; keep `TREAS_SWEEP` (SGD 17.73 M), `LUX_ACQ` (SGD 17.40 M), `SGQR_MERCH` (SGD 16.99 M), `PAYNOW_RET` (SGD 16.83 M), and `ECOM_CARD` (SGD 13.64 M) on Routine Surveillance.
- **Three independent deciding steps**:
  1. Stream 1: Stripping T+1 to T+3 self-clearing holiday float from `nostro_settlement_suspense_2025_2027.csv` and deconvolving aged off-rail write-offs across dynamic monthly clearing-pool routing shares.
  2. Stream 2: Separating benign commercial ERP payroll/supplier batching from post-plateau sub-threshold batch-split evasion above `k_0 ~ 5.1` alongside the saturating single-transfer velocity curve.
  3. Stream 3: Rolling standing December 2027 credentials forward through 2028 on the data-forced month-end snapshot basis using tier-specific off-cycle early-replacement hazards and continuity grace deferral survival.

### B.2 Verification of Updated `straits_escrow_directive_2028.pdf` (§1.4 and §4.1)

- **§1.4 ("Operating Schedules Outside Anomaly Scope. General corporate facilities overheads and balance-sheet liquidity funding schedules lie outside unauthorized anomaly loss scope.")**: Clean and unambiguous. Pins out both distractor CSVs (`marina_bay_datacentre_leases_2027.csv` and `mas_liquidity_facility_fees_2027.csv`) by functional category without leaking filenames or introducing any scope ambiguity.
- **§4.1 ("Record Grounding and Documentation. Forward calendar year 2028 loss projections are grounded in the closed 2025 through 2027 operational records and tied to the Bank's published 2028 corridor operating schedule, with all source selections and material assumptions documented for MAS supervisory review.")**: Clean and unambiguous. Pins full 2025-2027 record grounding and 2028 schedule alignment without leaking any statistical method or contradicting §1.2, §2.1, §2.2, §3.1-§3.3, or `prompt.txt`.

### B.3 Prompt-Instruction Replay and Population as Named

- Prompt sentence 1 ("Which payment corridors breach the SGD 20 million 2028 escrow threshold on projected unauthorized anomaly losses?"): Literal solver prices all 9 active corridors in Directive §1.1 and `corridor_operating_schedule_2028.xlsx` on `TotalLoss_2028 >= SGD 20.00 M` (§2.1, unrounded) across Streams 1 to 3 (§3.1-§3.3), yielding the exact 4-corridor set `B2B_API, FAST_CORP, GIG_PAY, TRADE_REM`. Author follows literally.
- Prompt sentence 2 ("Escrow operations needs a workbook backing every corridor's 2028 projected loss breakdown from closed records through December 2027."): Matches `straits_escrow_audit_2028.xlsx`. Author follows literally.
- Prompt sentence 3 ("Prepare a brief Word memo stating the designated corridors and the supporting evidence for MAS supervisory filing."): Matches `straits_board_remediation_memo_2028.docx`. Author follows literally.
- Population as literally named (all 9 active corridors, full 2025-2027 closed records): matches golden identically.

### B.4 Fork List (18 Rows Run in Code) and Strongest Rival

| # | Fork / Choice Point | Source | Call Reproduced | Call Flips? | Any Graded Figure Outside Band? | Pin / Status |
|---|---|---|---|---|---|---|
| F01 | S1 Feasible GLS (`1/sigma_p^2` heteroskedastic pool variance weights) | Choice point / rival | 4-corridor golden (`min_margin +2.40 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F02 | S1 Pool-volume-weighted rate-form WLS | Box valid route #1 | 4-corridor golden (`min_margin +2.18 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F03 | S1 2027-only window (disputes + Nostro OLS) | Choice point (window) | 4-corridor golden (`min_margin +2.14 M`) | No | 1 OOB (`S1:SGQR_MERCH = 5.44` vs `5.00-5.32`) | Pinned out by Directive §1.2 & §4.1 ("closed operational records spanning 1 January 2025 through 31 December 2027") |
| F04 | S1 Consortium benchmark formal rates + Nostro OLS | Choice point (source) | 4-corridor golden (`min_margin +2.23 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F05 | S1 Gross Nostro suspense including T+1 to T+3 float | Choice point (scope) | All 9 corridors (`flip`) | Yes | 4 OOB (`52.92-62.73 M`) | Explicitly pinned out by Directive §3.1 ("Self-clearing operational holiday float ... produces zero net anomaly write-off and is excluded") |
| F06 | S1 Uncleaned raw CSVs (duplicates + cancelled/sandbox/pre-2025) | Choice point (hygiene) | 4-corridor golden (`min_margin +0.48 M`) | No | 3 OOB (`TRADE_REM 14.25`, `PAYNOW_RET 6.75`, `SGQR_MERCH 4.89`) | Explicitly pinned out by Directive §1.3 (deduplication and active-record scope) |
| F07 | S2 Free-c corridor-specific exponential + rate-form hinge (`k_0 = 5.10`) | Choice point (model family) | 4-corridor golden (`min_margin +2.27 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F08 | S2 Daily-level panel regression (26,180 daily rows) | Choice point (aggregation) | 4-corridor golden (`min_margin +2.22 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F09 | S2 Fixed hinge `k_0 = 5.00` (no profile-MSE search) | Choice point (constant) | 4-corridor golden (`min_margin +2.22 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F10 | S2 Wide softplus hinge (`tau = 0.50`) | Choice point (smoothing) | 4-corridor golden (`min_margin +2.24 M`) | No | 2 OOB (`GIG_PAY 14.463`, `B2B_API 11.17`) | Refuted by closed-archive pre-plateau data fit: leaks positive slope below `k <= 5.0` and degrades SSE from `0.2398` (`tau=0`) / `0.2419` (`tau=0.20`) to `0.2577` (`+7.5%`) |
| F11 | S2 Simple `out - payroll - supplier` difference, pre-plateau baseline stripped | Choice point (ERP control) | 4-corridor golden (`min_margin +2.35 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F12 | S2 Simple `out - payroll - supplier` INCLUDING `+3.76%` pre-plateau ERP baseline | Notes / Step 2.3 | 4-corridor golden (`min_margin +1.59 M`) | No | 1 OOB (`S2:TREAS_SWEEP = 5.55` vs `4.74-5.04`) | Refuted by Directive §3.2 and `k <= 5.0` data identity (`mean_exc_bps = 0.0001 + 0.0376 * mean_erp_bps`, `r = 0.878`, `p = 0.0018`, `34.3%` negative daily diffs, zero `k` slope `p = 0.853`) |
| F13 | S3 Stop off-cycle early-replacement hazard upon entering grace (`cont_h = False`) | Choice point (competing risk) | 4-corridor golden (`min_margin +2.24 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F14 | S3 Exposure-weighted grace PMF + corridor-specific FIDO2 RR | Choice point (weights) | 4-corridor golden (`min_margin +2.17 M`) | No | No (0 of 12 OOB) | Admitted inside bands; same call |
| F15 | S3 Mid-month exposure snapshot (`day 15`) | Notes / Step 3.3 | 4-corridor golden (`min_margin +2.19 M`) | No | No (0 of 12 OOB on roll-forward) | Also refuted by exact registry-to-ATO closure (`max diff 5e-7` month-end vs `0.0206` mid-month) and spurious Jan 2027 FIDO2 spike (`2.528 bps`, SD `0.342` vs stationary `1.415 -> 1.384 bps`, SD `0.122`) |
| F16 | S3 Stochastic Monte Carlo microsimulation across 3 seeds (`42, 101, 2028`) | Reproducibility check | 4-corridor golden on all 3 seeds (`+2.22` to `+2.24 M`) | No (0/3) | No (0 of 12 OOB on all 3 seeds) | Primary analytical roll-forward is exact and deterministic (no RNG); stochastic microsimulation agrees across all seeds |
| F17 | Rounding order (2-dp rounded streams vs unrounded) and threshold (`>` vs `>=`) | Choice point (rounding/boundary) | 4-corridor golden | No | No | Explicitly pinned by Directive §2.1 (`>= SGD 20.00 M`) and §2.2 (unrounded comparison); both yield identical call |
| F18 | Simultaneous 2-year (`2026-2027`) window across all 3 streams (unweighted OLS) | Choice point (window) | 4-corridor golden (`min_margin +2.54 M`) | No | 1 minor OOB (`S2:TREAS_SWEEP = 4.69` vs `4.74-5.04`, 0.05 M) | Pinned by Directive §1.2 & §4.1 (full 2025-2027 closed records); note 2-year Huber variant lands inside band at `4.74-4.83 M` |
| **RIVAL** | **Strongest Rival (Combined 3-Stream Independent Pipeline)**: S1 Feasible GLS (`1/sigma_p^2`) + S2 Daily-level (26,180 rows) ERP-controlled softplus (`tau = 0.20`) hinge & free-c corridor exp + S3 Full-archive exposure-weighted Kaplan-Meier, pre-expiry-only `h_early`, corridor-specific RR | Strongest non-author standard design | **4-corridor golden** (`B2B_API 27.78`, `TRADE_REM 27.14`, `GIG_PAY 27.08`, `FAST_CORP 23.14` vs `TREAS_SWEEP 17.70`, `LUX_ACQ 17.51`, `PAYNOW_RET 16.74`, `SGQR_MERCH 16.74`, `ECOM_CARD 13.61`; `min_margin +2.30 M`) | **No** | **No (0 of 12 OOB)** | Every single graded figure lands inside the author's stated bands and the four-corridor call is identical |

Additional verified wrong approaches from Alternatives Box (all pinned out by Directive §3.1-§3.3 and closed-archive diagnostics F1/F2/F3):
- Standard in-rail route (formal disputes + primary velocity + 2027 linear/logistic FIDO2 adoption trend): designates `0` corridors (`empty set`), composite F1/F2/F3 discrepancy `69.72` vs `1.07`.
- Pro-rata pool-volume Nostro allocation: pushes `TREAS_SWEEP` to `SGD 20.43 M` (flips to 5 corridors), F1 `0.316` vs `1.527 bps`.
- Pooled linear velocity slope without plateau hinge: drops `GIG_PAY` to `SGD 17.85 M` (flips to 3 corridors), F2 `0.000` vs `0.486 bps/k`.
- Deterministic nominal-expiry credential roll-forward: drops `FAST_CORP` to `SGD 18.14 M` (flips to 3 corridors), F3 `0.00` vs `85.04 pp`.

### B.5 Convention Check, Margin, Reproducibility, Giveaways, and Gates A to E

- **Convention check**: Every deciding rule is either **stated** verbatim in `straits_escrow_directive_2028.pdf` (§1.1-§1.4, §2.1-§2.2, §3.1-§3.3, §4.1) and `corridor_operating_schedule_2028.xlsx`, or **forced** by exact closed-archive data identities (month-end exposure closure `5e-7` and stationary 2027 FIDO2 rates; pre-plateau `k <= 5.0` ERP proportionality `r = 0.878`, `p = 0.0018`, `34.3%` negative daily diffs, zero `k` slope `p = 0.853`; closed-archive F1/F2/F3 controls). Zero unstated or contradicted deciding rules.
- **Margin**: Primary margins around the `SGD 20.00 M` threshold are `SGD 2.27 M` below (`TREAS_SWEEP 17.73 M`) and `SGD 2.99 M` above (`FAST_CORP 22.99 M`). Across the 64-variant grid, worst-case clearance-to-range exceeds `5.6x` on every corridor (well above the 2.0x thin-margin criterion), and every `+/-20%` structural perturbation preserves the call (`>= SGD 1.89 M` individual, `>= SGD 1.36 M` simultaneous 3-channel).
- **Reproducibility**: The adopted pipeline is fully analytical and deterministic (no RNG). Independent discrete-event Monte Carlo microsimulation of Stream 3 across three seeds (`42, 101, 2028`) matches every graded figure inside band with zero call flips.
- **Giveaways and Gate B vocabulary**: Zero giveaways across all 12 input files (no input file states the recommendation, graded figures, or method names; raw numeric substrings appearing in 38,556-row currency CSVs are coincidental dollar amounts). Every action and domain term in Final Recommendation (`Mandatory Remediation Escrow`, `Routine Surveillance`, all nine corridor codes, `SGD 20.00 M`, `MAS`, `FIDO2`, `off-rail`, `sub-threshold`, `account takeover`) is grounded verbatim in the shipped PDF, XLSX, and CSVs.
- **Gates A to E**: Gate A PASS (all 128 figures reproduced, 0 mismatches, file grains honored); Gate B PASS (all decisive facts and action vocabulary grounded in shipped files); Gate C PASS (all 64 variants, 18 forks, +/-20% forcing checks, and Strongest Rival preserve the exact call and bands); Gate D PASS (difficulty is purely analytical across three independent streams, zero semantic lottery); Gate E PASS (prompt pins decision, threshold, horizon, and deliverables cleanly while leaving method open).

---

## Fix

`none` (Pass-2 audit clean: `DETERMINISTIC`, `APPROVE`).
