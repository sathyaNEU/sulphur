# Holistic Audit v6 - Determinism Mode Report (ag_task10, Pass 2)

In-house replay of the platform's Holistic Audit v6 (mode: determinism; Step 0, Part A, and Part B ONLY; no difficulty pricing and no Part C or Part D), 2026-12-09; workspace `/tmp/holistic-ag_task10` (`manifest.json` created `2026-12-09T02:39:16`, 18 input files); `prompt.txt` md5 `4c32a2d7b0bb9e08a523569c6ec28c0c`, `target.zip` md5 `51a231bb473fa99629fa7bfb9c252ab9`, `submission.md` md5 `33c048dc3dcf5a88adcd8313f4b5d0fc`. Earlier `determinism_check_report.md` was left unread and untouched per Contract Rules 3 and 4.

## Verdict and Summary Lines

- **Verdict**: DETERMINISTIC
- **Disposition**: FIX_NOW (answer-block edits only in `submission.md`; zero changes to `prompt.txt` or `target.zip`)
- `correctness`: correct
- `figures_checked`: 44 deciding and graded figures independently derived from `inputs/` before comparison (3-book priority admission slate, 7 Step 1 loss costs per EVY, 7 Step 2 retained EVYs, 7 Step 3 subrogation offsets per EVY, 7 Net Underwriting Margins, 7 RoAC %, deployed capital PLN 58.0M, headroom PLN 2.0M, admitted total margin PLN 18.74M, blended RoAC 32.31%, plus 3 single-step independence flips, 2 tempting wrong combinations, and all Step 1/2/3 hurried benchmarks and out-of-time validation MAEs)
- `mismatches`: 0 mismatches on any deciding or graded figure (all 21 step figures, all 7 margins/RoACs, capital deployed/headroom, and the 3-book priority slate reproduce cleanly within rounding/optimizer tolerance of 0.00 to 0.39 PLN/EVY on Step 1, 0.00 EVY on Step 2, 0.00 to 0.02 PLN/EVY on Step 3, and 0.00 pp on RoAC); 3 minor Rule 6 answer-block self-reproducibility omissions flagged under Fix (`ofs`/`cutoff`/`over` shorthand labels undefined in Combine bullet 4, exact formula omitted for `V_S1_adequacy_adj_incurred` in Alternatives Box #1, and Step 2 validation MAE scope wording `multi-unit fleets` vs `LARGE_FLEET_5_PLUS`)
- `decision_reproduces`: yes
- `determinism`: pinned
- `unpinned_forks`: none (0 of 30 defensible individual and joint forks flip the 3-book priority admission slate `#1 SLAS-HAUL, #2 POMO-PORT, #3 WIEL-AGRI`; all strongest non-author joint standard rivals stay inside every stated band; all answer-changing alternatives are ruled out by verbatim quotes in the shipped PDFs or exact control-figure reconciliations and statistical diagnostics)
- `giveaway_check`: clean (zero golden figures, zero recommendations, and zero method names appear in any of the 18 shipped input files; governing PDFs pin WHAT the estimands and allocation rules are without naming or spoon-feeding any statistical estimator)

---

## Step 0: Pre-flight

1. **Answer present**: PASS. Final Recommendation, Supplementary Questions Answers (all 21 book-by-step figures with stated bands), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives Box (6 valid routes and 2 tempting wrong approaches) are all present with computed numeric values.
2. **Inputs belong to this task**: PASS. All 18 files in `inputs/` belong to Wisla Transport Indemnity S.A. (Warsaw, Poland), covering all seven canonical Polish regional commercial road-freight fleet books (`SLAS-HAUL`, `POMO-PORT`, `WIEL-AGRI`, `MALO-COLD`, `MAZO-DIST`, `DOLN-CONS`, `LODZ-TRAN`), Q1-2024 legacy crosswalk (`WTI-R1` to `WTI-R7`), 2019-2026 history, and 2027 approved tariff and capital filings (`APPROVED_2027` vs 3 superseded `DRAFT_2026` rows).

---

## Part A: Solution Correctness (Derive, Then Compare)

### A.1 Data Hygiene and Control-Figure Reconciliations

All raw inputs were independently loaded and verified in `/tmp/holistic-ag_task10/work/` under `python3 -I`:

- `claim_lifecycle_transactions_2019_2026.csv`: 85,916 raw rows; 190 exact duplicate `txn_id` rows removed -> 85,726 clean rows across 37,888 unique claims (all 37,888 FNOL postings occur in development year 1; zero IBNR). Mapping 2,368 Q1-2024 legacy book code rows (`WTI-R1` to `WTI-R7`, dates `2024-01-02` through `2024-03-29`) via `regional_book_crosswalk.csv` yields exact 1:1 reconciliation against `quarterly_underwriting_summary_2019_2026.xlsx` (`max abs diff = 9.31e-10` PLN on both quarterly paid and quarterly incurred). Mature accident years 2019-2023 are 100.0% closed by development year 4 with `max abs(cum_paid - cum_inc) = 2.91e-11`. Zero anomalies (`paid_delta < 0`: 0; `loss_date > txn_date`: 0; cross-book or cross-AY claims: 0).
- `midterm_endorsement_ledger_2021_2026.csv`: 28,175 raw rows; 165 exact duplicate `endorsement_id` rows removed -> 28,010 clean `ADD_VEHICLE` / `REMOVE_VEHICLE` rows. Zero endorsements on non-renewed policies; zero endorsements on single-unit policies; zero unmatched `policy_id` rows against `policy_renewal_panel_2021_2026.csv` (17,640 policy-years, 2021-2026, offered rate changes spanning `-12.0%` to `+19.0%`, fully bracketing all approved 2027 tariff filings `-12%` to `+16%`).
- `expiring_fleet_roster_2026.csv`: 9,567 expiring December 2026 policies summing to 44,700 expiring vehicles (`SLAS-HAUL` 6,400; `POMO-PORT` 6,100; `WIEL-AGRI` 6,500; `MALO-COLD` 6,400; `MAZO-DIST` 6,100; `DOLN-CONS` 7,000; `LODZ-TRAN` 6,200), reconciling 1:1 to `APPROVED_2027` rows in `tariff_and_capital_plan_2027.xlsx` (`DRAFT_2026` rows `FIL-2026-D1/D2/D3` excluded per Standard Section 1.1).
- `subrogation_recovery_cases_2021_2026.csv`: 15,960 cases (zero duplicates; zero negative settled values; zero `settled_pln > claimed_pln`; zero `resolution_date < open_date`). Claimed face reconciles 1:1 (`max abs diff = 0.00` PLN) to `historical_earned_exposure_2019_2026.csv`, yielding exact 2024-2026 claimable face per EVY: `SLAS-HAUL` 1,600.00, `POMO-PORT` 3,300.00, `WIEL-AGRI` 1,550.00, `MALO-COLD` 3,100.00, `MAZO-DIST` 1,650.00, `DOLN-CONS` 1,550.00, `LODZ-TRAN` 3,500.00 PLN/EVY. All 530 `TIME_BARRED_CLOSED` cases (2021-2023 cohorts) close at exactly day 1,096 (Polish Civil Code art. 819 36-month statutory bar).

### A.2 Independent Derivation vs Author Figures

| Book | Step 1 Derived (PLN/EVY) | Step 1 Author (Band) | Step 2 Derived (EVY) | Step 2 Author (Band) | Step 3 Derived (PLN/EVY) | Step 3 Author (Band) | Combined RoAC Derived / Author | Margin Derived / Author (PLN M) | Status / Rank |
|---|---:|---|---:|---|---:|---|---:|---:|---|
| SLAS-HAUL | 3,387.59 | 3,387.56 (3,113.73-3,533.10) | 5,688.81 | 5,688.81 (5,518.14-5,859.48) | 1,049.13 | 1,049.12 (962.59-1,080.60) | +38.84% / +38.84% | +7.57 / +7.57 | #1 ADMIT (19.5M) |
| POMO-PORT | 4,195.76 | 4,195.64 (4,069.76-4,321.51) | 5,506.58 | 5,506.58 (5,341.37-5,671.78) | 1,215.74 | 1,215.72 (1,078.45-1,261.37) | +32.25% / +32.25% | +6.13 / +6.13 | #2 ADMIT (19.0M) |
| WIEL-AGRI | 3,714.85 | 3,714.74 (3,603.30-3,826.19) | 7,271.90 | 7,271.90 (6,910.14-7,490.06) | 1,056.99 | 1,057.00 (980.66-1,088.71) | +25.84% / +25.84% | +5.04 / +5.04 | #3 ADMIT (19.5M) |
| MALO-COLD | 4,125.65 | 4,125.54 (4,001.77-4,267.57) | 6,222.26 | 6,222.26 (6,035.59-6,408.93) | 1,403.86 | 1,403.85 (1,193.61-1,445.98) | +17.70% / +17.70% | +3.40 / +3.40 | #4 DEFER (cap) |
| LODZ-TRAN | 4,187.72 | 4,187.61 (4,061.97-4,313.24) | 5,508.67 | 5,508.67 (5,343.40-5,673.94) | 828.78 | 828.79 (773.41-873.72) | +10.46% / +10.46% | +1.97 / +1.97 | #5 DEFER (<12%) |
| DOLN-CONS | 4,252.75 | 4,252.63 (4,125.05-4,392.11) | 4,532.72 | 4,532.72 (4,382.08-4,668.71) | 1,006.75 | 1,006.75 (921.80-1,036.95) | +3.34% / +3.34% | +0.65 / +0.65 | #6 DEFER (<12%) |
| MAZO-DIST | 5,866.30 | 5,865.91 (5,273.37-6,082.54) | 5,343.71 | 5,343.71 (5,183.39-5,504.03) | 1,073.91 | 1,073.90 (1,002.62-1,106.13) | -11.73% / -11.72% | -2.25 / -2.25 | #7 DEFER (<12%) |

- **Capital reconciliation**: Admitted 3 books deploy `19.5 + 19.0 + 19.5 = PLN 58.0M` (headroom `PLN 2.0M` against the `PLN 60.0M` cap; admitting `#4 MALO-COLD` at `19.2M` would reach `PLN 77.2M > 60.0M`). Total admitted margin = `PLN 18.74M` (`18.7411M`), blended RoAC = `32.31%` (`32.3123%`). Exact agreement with author.
- **Step 1 note**: Unweighted NLS on the 105 mature AY 2019-2023 cells gives `gamma = 1.855324` (EVY-weighted gives `1.855269`, book-dev pooled gives `1.855126`, author states `1.8552`; at `1.85525` all 7 books match to `0.00-0.01 PLN/EVY`).
- **Step 2 note**: Exact parameter reproduction (`logit intercept = 1.7766`, `dr = -3.3197`, `log_u = 0.2668`; intensive `b0 = 0.0040`, `b1 = -1.6776`, `b2 = -7.2591`, `resid SD = 0.0517` using inclusive calendar days `(Dec 31 - eff_date + 1) / days_in_year`, matching Charter Section 2.2 verbatim). All 7 book EVYs match to `0.00 EVY`.
- **Step 3 note**: Cause-specific Weibull MLE at 36 months (`t_days / 30.4375`) with pooled 2024-2026 mean payout ratio (`0.845908`) reproduces all 7 books within `0.00-0.02 PLN/EVY` and exact CIFs (`LODZ-TRAN 27.99%`, `POMO-PORT 43.55%`, `MALO-COLD 53.54%`).

### A.3 Internal Consistency, Hurried Shortcuts, and Alternatives Box Verification

- **Step 1 hurried benchmarks & OOT validation**: Paid CL (`SLAS 6,497.97`, `MAZO 2,431.64`), Incurred CL (`SLAS 3,931.16`, `MAZO 3,641.60`), raw reported incurred (`SLAS 4,054.88`, `MAZO 3,519.64`), and 2025->2026 incremental paid MAE (`OpTime 73.45` vs `73.44`, `Paid CL 636.72` exact, `Linear 574.15` exact, `Zero-dev raw incurred 1,085.58` exact) all reproduce cleanly.
- **Step 2 hurried benchmarks & OOT validation**: Extensive-only logit (`WIEL 6,142.82`, `DOLN 6,109.51` vs author `6,142.8`, `6,109.5`) and flat 2026 volume carry-forward (`WIEL 5,650.9`, `DOLN 6,082.9` exact) reproduce cleanly. For 2025-2026 held-out 4-quartile MAE, restricting to `LARGE_FLEET_5_PLUS` reproduces `0.0135 vs 0.1103 / 0.1113 / 0.1298` (author: `0.0135 vs 0.1100 / 0.1109 / 0.1293`), whereas all multi-unit fleets (`SMALL_FLEET_2_4 + LARGE_FLEET_5_PLUS`) gives `0.0128 vs 0.1055 / 0.1065 / 0.1261` (minor wording fix noted in Fix section).
- **Step 3 hurried benchmarks & OOT validation**: 2024-2026 closed-cases-only (`LODZ 695.83`, `MALO 1,787.94` exact) and full-ledger 2021-2026 closed (`LODZ 1,658.75` exact using 2021-2026 payout ratio) reproduce exactly. Single-event KM yields `LODZ 2,535.62` (exact-day) / `2,490.71` (monthly-binned) / `2,512.02` (Nelson-Aalen) vs author `2,508.38` (~1% tie-handling tolerance, same ~3x blow-up). 2026 conditional recovery MAE reproduces cleanly (`Weibull CR 0.0343` vs `0.0304`, `KM 0.0513` vs `0.0511`, `closed-only 0.1392` vs `0.1389`, `full closed 0.2455` exact, `mature 21-23 0.2929` vs `0.2931`).
- **Independence checks & tempting wrong approaches**: All 3 single-step drops reproduce verbatim (dropping Step 1 via Paid CL drops `SLAS-HAUL` and admits `MAZO-DIST`; dropping Step 2 via extensive-only drops `WIEL-AGRI` and admits `DOLN-CONS`; dropping Step 3 via single-event KM admits `LODZ-TRAN` and drops `WIEL-AGRI`). `rigorous` (`MAZO +95.64%, POMO +70.25%, LODZ +63.27%, SLAS -43.60%, WIEL +24.74%`), `inc_cl_only` (`MAZO +50.18%, SLAS +22.98%` exact), and `direct` (`MAZO +56.38%, SLAS +17.93%, WIEL +9.49%, LODZ +31.99%`) all reproduce cleanly, as do composite arithmetic MAE ratios (`rigorous 6.17x` vs `6.16x`, `direct 10.81x` exact).
- **Rule 6 answer-block gaps found (`FIX_NOW`)**:
  1. Combine bullet 4 cites `ofs 6.86x`, `cutoff 7.00x`, and `over 12.06x`, which are never defined anywhere in the written answer blocks, nor is the composite formula (mean of per-step MAE ratios relative to golden) stated.
  2. Alternatives Box #1 (`V_S1_adequacy_adj_incurred`) states `SLAS-HAUL +46.83%, POMO-PORT +29.65%, WIEL-AGRI +27.18%, MALO-COLD +13.10%` (implying `SLAS S1 ~ 3,113.80`) without specifying the exact reserve-adequacy formula used; direct empirical triangle reserve-release efficiency (`d_paid / d_open_res_released` across all 2024-2026 transitions) gives `SLAS +37.89%, POMO +34.62%, WIEL +28.65%, MALO +21.54%` (exact same 3-book priority slate, with `DOLN 4,066.01` and `LODZ 4,322.94` sitting slightly outside their `+/- 3%` floor bands).
  3. Step 2 out-of-time validation prose says "held-out multi-unit fleets" while the quoted `0.0135` figure corresponds specifically to `LARGE_FLEET_5_PLUS`.

---

## Part B: Determinism

### B.1 Committed Answer and Deciding Steps

- **Committed call**: Admit **3** regional fleet books in strict priority order: **#1 `SLAS-HAUL`**, **#2 `POMO-PORT`**, **#3 `WIEL-AGRI`** (deploying PLN 58.0M of the PLN 60.0M economic capital cap, PLN 2.0M unallocated headroom, total margin PLN 18.74M, blended RoAC 32.31%); defer `#4 MALO-COLD` (clears 12.0% hurdle at +17.70% but breaches the PLN 60.0M cap), `#5 LODZ-TRAN` (+10.46%), `#6 DOLN-CONS` (+3.34%), and `#7 MAZO-DIST` (-11.72%).
- **Deciding steps**: Three genuinely independent analytical steps govern the call:
  1. Step 1 (Ultimate indemnity loss cost / EVY): correcting opposing 2024-2026 disposal-speed and open-case-reserve adequacy shifts in Katowice (`SLAS-HAUL`) and Warsaw (`MAZO-DIST`).
  2. Step 2 (Retained 2027 EVY): modeling intensive mid-term fleet vehicle additions/removals alongside extensive policy renewal across fleet sizes (`WIEL-AGRI` -12% rate cut vs `DOLN-CONS` +16% rate hike).
  3. Step 3 (Third-party subrogation recovery offset / EVY): accounting for competing counterparty insolvency abandonment and 36-month statutory time-bar censoring under the post-2024 regime (`LODZ-TRAN`, `POMO-PORT`, `MALO-COLD`).

### B.2 Pinning List Verification (All 5 Conventions)

1. **Solvency II capital cap (PLN 60.0M inclusive, no partial admissions, sequential priority descending RoAC >= 12.0% inclusive)**: **STATED** verbatim in `WTI_2027_Capital_Allocation_Standard.pdf` Section 2.1 ("binding group growth economic capital cap of exactly PLN 60.0 million and a minimum Return on Allocated Capital (RoAC) eligibility hurdle of 12.0% (inclusive)... ranked strictly in descending order of projected 2027 RoAC (%)... admitted sequentially from rank 1 downward while (i) projected 2027 RoAC is at least 12.0% inclusive and (ii) cumulative required economic capital does not exceed PLN 60.0 million inclusive. No partial-book admission is permitted; once admitting the next ranked book would breach PLN 60.0 million, admission stops"). Additionally, 0-1 Knapsack (maximize total Net Margin subject to cap <= 60.0M and RoAC >= 12.0%) independently selects the **exact same 3-book slate** (`SLAS-HAUL, POMO-PORT, WIEL-AGRI`, PLN 18.74M margin, PLN 58.0M capital).
2. **Valuation period & currency (Jan-Dec 2027, undiscounted PLN, per EVY)**: **STATED** verbatim in `WTI_2027_Capital_Allocation_Standard.pdf` Sections 1.1 and 1.2 (including exact `Net Underwriting Margin_2027(b)`, `Rate_2027(b)`, and `RoAC_2027(b)` formulas).
3. **Statutory subrogation limitation (36 months, Polish Civil Code art. 819)**: **STATED** verbatim in `WTI_2027_Capital_Allocation_Standard.pdf` Section 1.2(c) and `WTI_Underwriting_Charter_2026.pdf` Section 3.1, and **FORCED** in `subrogation_recovery_cases_2021_2026.csv` (all 530 `TIME_BARRED_CLOSED` files close at day 1,096). All 36-month day definitions (`1,080`, `1,095`, `1,095.75`, `1,096` days) stay inside every Step 3 band and preserve the exact 3-book priority slate.
4. **Endorsement pro-ration convention**: **STATED** in `WTI_Underwriting_Charter_2026.pdf` Section 2.2 ("initial scheduled units plus the calendar-day pro-rata exposure of all in-term vehicle additions and removals from effective date through 31 December divided by total days in the policy year"). All four reasonable day-count implementations (`actual 365/366 inclusive`, `actual exclusive`, `fixed 365 inclusive`, `fixed 365 exclusive`) differ by less than 0.15% (< 7 EVY), stay 100% inside every Step 2 band, and preserve the exact 3-book priority slate.
5. **Population & data hygiene pins**:
   - Post-2024 unified book (AY 2024-2026) for loss cost; AY 2019-2023 development experience only: **STATED** verbatim in Standard Section 1.2(a).
   - Dec-2026 expiring roster under `APPROVED_2027` filings only (`DRAFT_2026` excluded): **STATED** verbatim in Standard Sections 1.1 and 1.2(b); reconciled 1:1 (44,700 units).
   - Post-2024 counterparty recovery regime (2024-2026 opened cases) for subrogation; 2021-2023 historical context only: **STATED** verbatim in Standard Section 1.2(c).
   - Q1-2024 legacy code crosswalk (`WTI-R1` to `WTI-R7`): **STATED** in Charter Section 1.1 and **FORCED** by exact 1:1 quarterly reconciliation against `quarterly_underwriting_summary_2019_2026.xlsx`.
   - Exact primary-ID deduplication (190 `txn_id`, 165 `endorsement_id`): **STATED** in Charter Section 2.1 and **FORCED** by exact 1:1 quarterly reconciliation (`max diff < 1e-9` only after dedup).
   - Non-underwriting corporate facilities excluded (`warsaw_hq_utility_meters_2026.csv`, `company_pool_car_mileage_2026.xlsx`, `WTI_Office_Sustainability_Note_2026.pdf`): **STATED** verbatim in Standard Section 1.1 (and even if wrongly allocated into fixed overhead, total PLN 1.07M does not move the slate).

### B.3 Prompt-Instruction Replay

Every sentence of `prompt.txt` was replayed literally:

1. *"How many of Wisla Transport Indemnity's Polish regional fleet books should be admitted under the PLN 60 million 2027 capital cap, and in what priority order?"* -> Literal solver evaluates all 7 regional fleet books under `WTI_2027_Capital_Allocation_Standard.pdf` and commits to 3 books in strict descending RoAC order (`SLAS-HAUL`, `POMO-PORT`, `WIEL-AGRI`). Author follows literally.
2. *"Present the recommended 2027 admission slate and each book's projected Return on Allocated Capital in a single linked Excel workbook."* -> Literal solver delivers one linked Excel workbook (`wisla_2027_fleet_capacity_allocation.xlsx`) with live formulas for all 7 books' RoAC and admission status. Author follows literally.
3. *"Show each book's projected 2027 ultimate indemnity loss cost per vehicle-year and retained earned vehicle-years under the filed tariff revisions."* -> Literal solver reports all 7 books' Step 1 (PLN/EVY) and Step 2 (EVY) under `APPROVED_2027` filings. Author follows literally.
4. *"Also report each book's third-party subrogation recovery per vehicle-year and reconcile deployed capital against the governing standard."* -> Literal solver reports all 7 books' Step 3 (PLN/EVY) and reconciles PLN 58.0M deployed + PLN 2.0M headroom = PLN 60.0M cap. Author follows literally.

Zero prompt-instruction departures.

### B.4 Margin Analysis, Reproducibility, and Giveaways

- **Margins across all 26 in-band defensible individual and joint forks**:
  - `#1 SLAS-HAUL vs #2 POMO-PORT`: `2.48 to 8.97 pp` (baseline `6.60 pp`; strongest joint rivals `6.07 to 7.71 pp`).
  - `#2 POMO-PORT vs #3 WIEL-AGRI`: `4.89 to 8.76 pp` (baseline `6.41 pp`; strongest joint rivals `5.25 to 7.98 pp`).
  - `#3 WIEL-AGRI vs #4 Deferral`: `6.94 to 12.19 pp` (baseline `8.14 pp`; strongest joint rivals `10.21 to 10.42 pp`).
  - No defensible variant crosses the 12.0% hurdle, breaches the PLN 60.0M cap boundary, or swaps priority rank among `#1`, `#2`, and `#3`.
- **Reproducibility / Seeds**: The golden pipeline is 100% deterministic (no stochastic sampling or random splits). Stochastic ML rivals (`2-part HistGradientBoostingRegressor`) tested across three seeds (`42, 123, 777`) keep the exact 3-book priority slate and stay 100% inside every stated band at all three seeds.
- **Gate B Vocabulary & Giveaways**: Every distinctive term in Final Recommendation (`SLAS-HAUL`, `POMO-PORT`, `WIEL-AGRI`, `MALO-COLD`, `LODZ-TRAN`, `DOLN-CONS`, `MAZO-DIST`, `growth`, `capacity`, `slate`, `priority`, `capital cap`, `defer`, `60.0`, `12.0%`) appears verbatim in `WTI_2027_Capital_Allocation_Standard.pdf`. Full scan across all 18 files (including PDF text/metadata and Excel hidden sheets/comments/properties) found zero giveaways, zero golden figures, zero method names, and clean LibreOffice 24.2 metadata with distinct authors and pre-2027 timestamps (`2026-12-11`, `2026-12-16`, `2026-12-22`).

### B.5 Full Evidence Fork Table (38 Rows Run in Code)

Base slate: `EXACT` = `(#1 SLAS-HAUL, #2 POMO-PORT, #3 WIEL-AGRI)`. `SET_ONLY` = same 3 books, different priority order. `FLIP` = different admitted set.

| # | Fork / Rival Specification | Source | Priority Order (#1 > #2 > #3 > #4) | Gaps g12 / g23 / g34 (pp) | Call Flips? | Any Graded Figure Outside Band? | Pin / Ruling |
|---:|---|---|---|---|---|---|---|
| 00 | Author Baseline (Pooled NLS `c^gamma` + 2-Part Logit/Hinge + Weibull CR) | Golden | SLAS > POMO > WIEL > MALO | 6.60 / 6.41 / 8.14 | No (EXACT) | None (ALL IN) | Baseline |
| 01 | S1: Equal-weighted AY 2024-2026 average (vs EVY-weighted) | Choice point | SLAS > POMO > WIEL > MALO | 6.66 / 6.40 / 8.10 | No (EXACT) | None (ALL IN) | Admitted by band |
| 02 | S1: Book-specific `G_b(c) = c^{gamma_b}` fitted per book | Strong rival | SLAS > POMO > WIEL > MALO | 5.51 / 6.51 / 9.57 | No (EXACT) | None (ALL IN) | Admitted by band |
| 03 | S1: AY 2024-2025 subset only | Window fork | SLAS > POMO > WIEL > MALO | 7.27 / 5.64 / 7.77 | No (EXACT) | None (ALL IN) | Admitted by band |
| 04 | S1: AY 2025-2026 subset only (with `g=1.8553` vs `1.8552`) | Window fork | SLAS > POMO > WIEL > MALO | 2.48 / 7.22 / 10.61 | No (EXACT) | S1: SLAS +0.04, MAZO +0.50 (in band at `g=1.8552`) | Standard Sec 1.2(a) pins AY 2024-2026 |
| 05 | S1: Parametric Beta CDF `I_c(a,b)` operational-time curve | Model family | SLAS > POMO > WIEL > MALO | 6.34 / 6.45 / 8.14 | No (EXACT) | None (ALL IN) | Admitted by band |
| 06 | S1: Non-parametric monotone PCHIP spline (21 mature knots) | Strong rival | SLAS > POMO > WIEL > MALO | 6.96 / 4.89 / 9.04 | No (EXACT) | None (ALL IN) | Admitted by band |
| 07 | S1: Non-parametric piecewise-linear (21 knots + power tail `c<0.325`) | Box valid #2 | SLAS > POMO > WIEL > MALO | 6.21 / 6.28 / 9.06 | No (EXACT) | None (ALL IN) | Admitted by band |
| 08 | S1: Piecewise-linear (21 knots + naive linear tail from `(0,0)`) | Choice point | SLAS > POMO > WIEL > MALO | 6.21 / 6.28 / 9.06 | No (EXACT) | S1: MAZO 5,267.0 (-6.4 below lo 5,273.4) | Linear extrapolation below min mature `c=0.325` violates convex `c^1.86` curve |
| 09 | S1: Operational-Time Cape Cod (AY 2024-2026 self-consistent prior) | Strong rival | SLAS > POMO > WIEL > MALO | 7.11 / 5.93 / 7.35 | No (EXACT) | None (ALL IN) | Admitted by band |
| 10 | S1: Adequacy-Adjusted Incurred (all 2024-2026 reserve-release transitions) | Box valid #1 | SLAS > POMO > WIEL > MALO | 3.26 / 5.98 / 7.11 | No (EXACT) | S1: DOLN 4,066.0 (-1.4%), LODZ 4,322.9 (+0.2%) | Exact slate; unshrunk 3-cell noise on stable books (`DOLN`/`LODZ`); Fix #2 notes formula/band |
| 11 | S1: Berquist-Sherman Case Reserve Adj replacing open res with 2019-2023 PLN/open | Choice point | SLAS > POMO > WIEL > MALO | 6.54 / 4.75 / 8.96 | No (EXACT) | S1: MAZO 4,981.9 (below 5,273.4) | Ruled out by Standard Sec 1.2(a): imports 2019-2023 severity level into 2024-2026 |
| 12 | S2: Separate per-`fleet_segment` cubic linear-ratio models | Strong rival | SLAS > POMO > WIEL > MALO | 6.59 / 6.54 / 8.18 | No (EXACT) | None (ALL IN) | Admitted by band |
| 13 | S2: Seven completely separate per-book Logit + Quadratic models | Strong rival | SLAS > POMO > WIEL > MALO | 6.37 / 6.20 / 8.38 | No (EXACT) | None (ALL IN) | Admitted by band |
| 14 | S2: Direct 1-step total earned-ratio quadratic WLS | Box valid #3 | SLAS > POMO > WIEL > MALO | 6.65 / 8.76 / 6.94 | No (EXACT) | None (ALL IN) | Admitted by band |
| 15 | S2: 2-Part Logit + HistGradientBoostingRegressor (seed 42) | Strong ML rival | SLAS > POMO > WIEL > MALO | 5.83 / 7.44 / 7.54 | No (EXACT) | None (ALL IN) | Admitted by band |
| 16 | S2: 2-Part Logit + HistGradientBoostingRegressor (seed 123) | Seed check | SLAS > POMO > WIEL > MALO | 5.92 / 7.11 / 7.81 | No (EXACT) | None (ALL IN) | Seed invariant |
| 17 | S2: 2-Part Logit + HistGradientBoostingRegressor (seed 777) | Seed check | SLAS > POMO > WIEL > MALO | 5.84 / 7.80 / 7.39 | No (EXACT) | None (ALL IN) | Seed invariant |
| 18 | S2: Restrict Step 2 training window to post-2024 (2024-2026 only) | Window fork | SLAS > POMO > WIEL > MALO | 6.64 / 6.44 / 8.28 | No (EXACT) | None (ALL IN) | Admitted by band |
| 19 | S2: Fixed 365-day denominator, exclusive `(Dec 31 - eff_date)` pro-ration | Pin #4 check | SLAS > POMO > WIEL > MALO | 6.60 / 6.48 / 8.09 | No (EXACT) | None (ALL IN) | Admitted by band (all 4 pro-ration variants in band) |
| 20 | S3: Exact non-parametric Aalen-Johansen CIF (unweighted, 36mo) | Box valid #4 | SLAS > POMO > WIEL > MALO | 6.27 / 6.65 / 9.10 | No (EXACT) | None (ALL IN) | Admitted by band |
| 21 | S3: Face-weighted Aalen-Johansen CIF + book-specific sum payout ratio | Strong rival | SLAS > POMO > WIEL > MALO | 7.17 / 5.63 / 8.95 | No (EXACT) | None (ALL IN) | Admitted by band |
| 22 | S3: Cause-specific Gamma competing-risks CIF (both causes Gamma) | Box valid #5 | SLAS > POMO > WIEL > MALO | 7.37 / 5.74 / 9.92 | No (EXACT) | None (ALL IN) | Admitted by band |
| 23 | S3: Cause-specific Log-Normal competing-risks CIF | Model family | SLAS > POMO > WIEL > LODZ | 7.14 / 6.17 / 12.19 | No (EXACT) | None (ALL IN) | Admitted by band |
| 24 | S3: Constant-hazard Cause-specific Exponential CIF | Refuted family | SLAS > POMO > WIEL > LODZ | 8.97 / 5.04 / 13.95 | No (EXACT) | S3: All 7 books low (685-974) | Statistically refuted by LRT = 160.9-360.9 (df=2, p < 1e-35; `k1 = 1.93-2.13 >> 1`) |
| 25 | JOINT Rival A: Book-specific `gamma_b` + Seg-Sep Cubic + Face-Wt AJ w/ Book Pay | Strongest joint | SLAS > POMO > WIEL > MALO | 6.07 / 5.86 / 10.42 | No (EXACT) | None (ALL IN) | All 21 figures in band, exact slate |
| 26 | JOINT Rival B: PCHIP Spline + 2-Part GBM (seed 42) + Cause-Spec Gamma | Strongest joint | SLAS > POMO > WIEL > MALO | 6.96 / 5.25 / 10.21 | No (EXACT) | None (ALL IN) | All 21 figures in band, exact slate |
| 27 | JOINT Rival C: OpTime Cape Cod + 1-Step WLS Quad + Cause-Spec Log-Normal | Strongest joint | SLAS > POMO > WIEL > MALO | 7.71 / 7.98 / 10.32 | No (EXACT) | None (ALL IN) | All 21 figures in band, exact slate |
| 28 | JOINT Rival D: AdjInc AllTrans + Book-Sep S2 + Exact AJ | Joint rival | SLAS > POMO > WIEL > MALO | 2.70 / 6.01 / 8.30 | No (EXACT) | S1: DOLN 4,066.0, LODZ 4,322.9 | Exact slate (same S1 note as Row 10) |
| 29 | Combine: Intermediate rounding of S1/S2/S3 to 2 decimals + 0-1 Knapsack check | Rounding / Pin #1 | SLAS > POMO > WIEL > MALO | 6.60 / 6.41 / 8.14 | No (EXACT) | None (ALL IN) | Exact invariance; Knapsack = exact same 3 books |
| 30 | Pin #5 Check: Include corporate facilities distractors (PLN 1.07M / 7) in OH | Distractor check | SLAS > POMO > WIEL > MALO | 6.62 / 6.39 / 8.15 | No (EXACT) | None (ALL IN) | Excluded by Standard Sec 1.1; harmless even if added |
| 31 | Pin #5 Check: Pool all AY 2019-2026 in Step 1 (ignore post-2024 scope) | Scope error | POMO > SLAS > WIEL > MALO | 2.38 / 1.93 / 7.17 | Priority swap (#1/#2) | S1: SLAS 3,784.7 | Ruled out verbatim by Standard Sec 1.2(a) |
| 32 | Pin #5 Check: Pool all 2021-2026 subrogation cases (ignore post-2024 regime) | Scope error | POMO > SLAS > LODZ > WIEL | 5.87 / 2.98 / 9.91 | FLIP (drops WIEL) | S3: POMO 1,658.5, DOLN 1,060.9, LODZ 1,708.0 | Ruled out verbatim by Standard Sec 1.2(c) |
| 33 | Pin #5 Check: Use superseded `DRAFT_2026` tariff/capital rows | Version error | WIEL > POMO > LODZ > SLAS | 15.56 / 1.25 / 4.73 | FLIP (drops SLAS) | None (inputs differ) | Ruled out verbatim by Standard Sec 1.1 |
| 34 | Wrong Approach: Paid Chain-Ladder (Step 1 only) | Box wrong #1 | MAZO > POMO > WIEL > MALO | 51.97 / 2.31 / 15.28 | FLIP (drops SLAS) | S1: SLAS 6,498.0, MAZO 2,431.6 | Refuted by staffing/disposal shift + OOT MAE (636.72 vs 73.45) |
| 35 | Wrong Approach: Incurred Chain-Ladder (Step 1 only) | Box wrong #2 | MAZO > POMO > WIEL > SLAS | 19.02 / 4.23 / 3.94 | FLIP (drops SLAS) | S1: SLAS 3,931.2, MAZO 3,641.6, DOLN 4,099.4 | Refuted by reserve adequacy shift (SLAS 0.52x, MAZO 2.18x release eff) |
| 36 | Wrong Approach: Extensive-only renewal logit (Step 2 only) | Box wrong #1 | SLAS > POMO > DOLN > MALO | 7.63 / 7.78 / 10.57 | FLIP (drops WIEL) | S2: WIEL 6,142.8, MALO 5,838.6, MAZO 5,510.2, DOLN 6,109.5 | Ruled out by Standard Sec 1.2(b) & Charter Sec 2.2 + OOT MAE (0.110 vs 0.0135) |
| 37 | Wrong Approach: Single-event Kaplan-Meier censoring insolvencies (Step 3 only) | Box wrong #1 | POMO > LODZ > SLAS > WIEL | 9.41 / 13.30 / 11.85 | FLIP (drops WIEL) | S3: All 7 books inflated (LODZ 2,535.6) | Refuted by competing-risks survival standard + OOT MAE (0.051 vs 0.030) |

Additional tested variants also staying 100% inside every stated band with exact 3-book priority slate (`SLAS-HAUL > POMO-PORT > WIEL-AGRI`):
- Step 1: Log-OLS `c^gamma`, L1/LAD `c^gamma`, Quadratic polynomial, Quadratic-log, Quarterly operational-time (`gamma = 1.8217`).
- Step 2: No smearing, Duan smearing, Book FE pooled, Smooth quadratic `phi`, Cubic `phi`, `phi_k = 1.0 / 2.5`, `log(u)` cubic interaction, Tier cubic interaction, Linear ratio quadratic tier, Segment-separate quadratic, Natural B-spline 2-part, WLS intensive, Gamma GLM log-link, Local 2D non-parametric bin lookup, Train 2023-2026, Actual exclusive and Fixed 365 inclusive pro-ration.
- Step 3: Pooled sum payout ratio, Book-specific payout ratio, 2026-only face/EVY, 30-day month basis (`1,080` days), 1,095-day and 1,096-day horizons, Pooled-shape Weibull, Cause-specific Log-Logistic, Monthly-binned AJ, PWE-6 and PWE-12, Borrow 2021-2026 Cause-1 timing, 2025-2026 Cause-2.
- Note on Step 1 Recent Incurred CL (`AY 2024-2025` LDFs with mature `ldf34 = 0.999`): tested separately and refuted because applying mature `ldf34 = 0.999` ignores the 30% of `MAZO-DIST` AY 2024 claims still open at dev=3 carrying 0.46x under-reserved balances (`2.18x` empirical release ratio).

---

## Fix

- **Where**: `solution` (`submission.md` answer blocks ONLY). `prompt`: none. `input_files`: none.
- **Exact changes (Rule 6 self-reproducibility polish)**:
  1. In `Step-by-step solution` -> `Combine` bullet 4, either define the three shorthand route labels (`ofs`, `cutoff`, `over`) and the composite MAE-ratio formula (arithmetic mean of per-step OOT MAE ratios relative to golden), or restrict the sentence to the routes already defined in the Step-by-Step and Alternatives Box (`golden 1.00x`, `rigorous 6.16x`, `direct 10.81x`).
  2. In `Alternatives the author considered and ruled out` -> `Valid alternative routes` item 1 (`V_S1_adequacy_adj_incurred`), state the exact reserve-adequacy adjustment formula that yields `SLAS-HAUL +46.83%` (`S1 ~ 3,113.80`) and `MALO-COLD +13.10%` (`S1 ~ 4,267.57`) so an independent reviewer can reproduce those exact RoAC figures without guessing. Optionally note that direct empirical triangle reserve-release efficiency (`cum_paid + open_res * d_paid / d_open_res_released` across all 2024-2026 transitions) also preserves the exact 3-book priority slate (`SLAS +37.89%, POMO +34.62%, WIEL +28.65%`) with minor sampling noise on stable deferred books (`DOLN 4,066.01`, `LODZ 4,322.94`).
  3. In `Step-by-step solution` -> `Independent step 2` bullet 4, clarify that the quoted `0.0135` (vs `0.1100 / 0.1109 / 0.1293`) 4-quartile validation MAE is evaluated on held-out large multi-unit fleets (`LARGE_FLEET_5_PLUS`), or quote the all-multi-unit-fleet MAE (`0.0128` vs `0.1055 / 0.1065 / 0.1261`).
