## Tags

**Domain:** Actuarial Science & Insurance, pricing ratemaking and credibility.
**Analytical objective:** Opportunity Sizing / Decision.

## Final Recommendation

Admit three Polish regional commercial fleet books to the 2027 growth capacity slate in strict priority order: SLAS-HAUL first, POMO-PORT second, and WIEL-AGRI third, while deferring MALO-COLD, LODZ-TRAN, DOLN-CONS, and MAZO-DIST outside the group economic capital cap. Relying on calendar-lag Paid or Incurred Chain-Ladder triangles, extensive-only policy retention models, or single-event Kaplan-Meier and closed-case subrogation ratios misranks the regional books and admits lower-return portfolios under the binding capital cap.

## Supplementary Questions

### wisla_2027_fleet_capacity_allocation.xlsx

Seven linked sheets (`00_Executive_Slate`, `01_Inputs_And_Scope`, `02_Step1_Disposal_Dev`, `03_Step2_Fleet_Exposure`, `04_Step3_Subrogation_CIF`, `05_Variant_Sensitivity`, `06_Falsification_And_Notes`) ordered by priority rank with live Excel formulas connecting approved 2027 tariff and capital inputs, operational-time ultimate loss costs, two-part retained earned vehicle-years, competing-risks subrogation offsets, net underwriting margins, Return on Allocated Capital, sequential admission status, and deployed economic capital headroom; combined 2027 RoAC figures and capital reconciliation appear in Combine below and on `00_Executive_Slate`, while the three numbered asks below report each independent step's figures separately.

1. Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year (PLN/EVY) by regional book:
   a. SLAS-HAUL (Silesia Heavy Freight & Cross-Border Haulage): 3,387.56 PLN per EVY (band 3,113.73 to 3,533.10).
   b. POMO-PORT (Pomerania Port & Intermodal Container Fleet): 4,195.64 PLN per EVY (band 4,069.76 to 4,321.51).
   c. WIEL-AGRI (Greater Poland Agri-Logistics & Regional Fleet): 3,714.74 PLN per EVY (band 3,603.30 to 3,826.19).
   d. MALO-COLD (Lesser Poland Cold-Chain & Pharma Fleet): 4,125.54 PLN per EVY (band 4,001.77 to 4,267.57).
   e. LODZ-TRAN (Lodz Central Transit & Charter Fleet): 4,187.61 PLN per EVY (band 4,061.97 to 4,313.24).
   f. DOLN-CONS (Lower Silesia Construction & Tipper Fleet): 4,252.63 PLN per EVY (band 4,125.05 to 4,392.11).
   g. MAZO-DIST (Mazovia Metro Distribution & Express Vans): 5,865.91 PLN per EVY (band 5,273.37 to 6,082.54).

2. Projected 2027 retained earned vehicle-years (EVY) under the filed 2027 tariff revisions by regional book:
   a. SLAS-HAUL (Silesia Heavy Freight & Cross-Border Haulage): 5,688.81 EVY (band 5,518.14 to 5,859.48).
   b. POMO-PORT (Pomerania Port & Intermodal Container Fleet): 5,506.58 EVY (band 5,341.37 to 5,671.78).
   c. WIEL-AGRI (Greater Poland Agri-Logistics & Regional Fleet): 7,271.90 EVY (band 6,910.14 to 7,490.06).
   d. MALO-COLD (Lesser Poland Cold-Chain & Pharma Fleet): 6,222.26 EVY (band 6,035.59 to 6,408.93).
   e. LODZ-TRAN (Lodz Central Transit & Charter Fleet): 5,508.67 EVY (band 5,343.40 to 5,673.94).
   f. DOLN-CONS (Lower Silesia Construction & Tipper Fleet): 4,532.72 EVY (band 4,382.08 to 4,668.71).
   g. MAZO-DIST (Mazovia Metro Distribution & Express Vans): 5,343.71 EVY (band 5,183.39 to 5,504.03).

3. Projected 2027 ultimate third-party subrogation recovery offset per earned vehicle-year (PLN/EVY) by regional book:
   a. SLAS-HAUL (Silesia Heavy Freight & Cross-Border Haulage): 1,049.12 PLN per EVY (band 962.59 to 1,080.60).
   b. POMO-PORT (Pomerania Port & Intermodal Container Fleet): 1,215.72 PLN per EVY (band 1,078.45 to 1,261.37).
   c. WIEL-AGRI (Greater Poland Agri-Logistics & Regional Fleet): 1,057.00 PLN per EVY (band 980.66 to 1,088.71).
   d. MALO-COLD (Lesser Poland Cold-Chain & Pharma Fleet): 1,403.85 PLN per EVY (band 1,193.61 to 1,445.98).
   e. LODZ-TRAN (Lodz Central Transit & Charter Fleet): 828.79 PLN per EVY (band 773.41 to 873.72).
   f. DOLN-CONS (Lower Silesia Construction & Tipper Fleet): 1,006.75 PLN per EVY (band 921.80 to 1,036.95).
   g. MAZO-DIST (Mazovia Metro Distribution & Express Vans): 1,073.90 PLN per EVY (band 1,002.62 to 1,106.13).

## Step-by-Step

### Independent step 1: Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year

1. Conformed `claim_lifecycle_transactions_2019_2026.csv` (190 exact duplicate replay rows dropped, 85,726 clean incremental payment, reserve-revision, and closure entries), mapped the seven Q1-2024 legacy numeric regional book codes via `regional_book_crosswalk.csv`, reconciled annual paid and reported incurred sums against `quarterly_underwriting_summary_2019_2026.xlsx`, and joined annual earned vehicle-years from `historical_earned_exposure_2019_2026.csv`.
2. Assembled accident-year 2019 through 2026 development triangles by paid loss, open case reserves, reported claim count, and closed claim count, documenting opposing 2024-2026 operational shifts corroborated by `claims_office_staffing_2019_2026.csv`: `SLAS-HAUL` accelerated first-year claim disposal while strengthening open case reserves, whereas `MAZO-DIST` accumulated an adjuster backlog with weakened open case reserves.
3. Rejected standard calendar-lag Paid Chain-Ladder (`SLAS-HAUL` 6,497.97, `MAZO-DIST` 2,431.64 PLN/EVY), Incurred Chain-Ladder (`SLAS-HAUL` 3,931.16, `MAZO-DIST` 3,641.60), and raw reported incurred (`SLAS-HAUL` 4,054.88, `MAZO-DIST` 3,519.64) because calendar-lag factors break when settlement speed and reserve adequacy shift simultaneously.
4. Fitted the universal Berquist-Sherman operational-time cumulative payout curve `G(c) = c^gamma` on mature accident years 2019 through 2023 across all seven books (`gamma = 1.8552`, reflecting smaller claims closing first), validated out-of-time on 2025-to-2026 incremental paid development across accident years 2024 and 2025 (MAE 73.44 PLN/EVY vs 636.72 Paid CL, 574.15 linear closed-claim completion, and 1085.58 zero-development raw incurred), and developed the post-2024 unified underwriting book (accident years 2024 through 2026) per `WTI_2027_Capital_Allocation_Standard.pdf` Section 1.2(a) (equal-weighted AYs, AY 2025-2026, AY 2024-2025, log-OLS, L1/LAD, quadratic polynomial, Beta CDF, piecewise-linear interpolation, quadratic-log, and adequacy-adjusted Incurred development all sit inside every band).
5. Result: Projected 2027 ultimate indemnity loss cost per EVY is `SLAS-HAUL` 3,387.56 (band 3,113.73 to 3,533.10), `WIEL-AGRI` 3,714.74 (3,603.30 to 3,826.19), `MALO-COLD` 4,125.54 (4,001.77 to 4,267.57), `LODZ-TRAN` 4,187.61 (4,061.97 to 4,313.24), `POMO-PORT` 4,195.64 (4,069.76 to 4,321.51), `DOLN-CONS` 4,252.63 (4,125.05 to 4,392.11), and `MAZO-DIST` 5,865.91 (5,273.37 to 6,082.54) PLN/EVY.

### Independent step 2: Projected 2027 retained earned vehicle-years under filed tariff revisions

1. Conformed `midterm_endorsement_ledger_2021_2026.csv` (165 exact duplicate replay rows removed, 28,010 clean mid-term `ADD_VEHICLE` and `REMOVE_VEHICLE` endorsements) and `policy_renewal_panel_2021_2026.csv` (17,640 policy-year renewal offers), mapping Q1-2024 legacy book codes via `regional_book_crosswalk.csv`, and verified the 9,567 expiring December 2026 fleet policies in `expiring_fleet_roster_2026.csv` reconcile 1:1 to 44,700 total expiring vehicles in `tariff_and_capital_plan_2027.xlsx` (`APPROVED_2027` rows only, dropping 3 superseded `DRAFT_2026` rows).
2. Pro-rated every mid-term vehicle addition and removal from its effective date through 31 December divided by policy term days per `WTI_Underwriting_Charter_2026.pdf` Section 2.2 to reconstruct each renewing policy's true annual earned vehicle-years, observing that multi-unit commercial fleets expand vehicles mid-term after tariff cuts and shed vehicles mid-term after steep hikes while single-vehicle operators cannot adjust mid-term fleet count.
3. Fitted a two-part exposure response model: an extensive policy renewal logit (`intercept = 1.7766`, `rate_change = -3.3197`, `log_units = 0.2668`) paired with an intensive log earned-ratio model on renewing multi-unit policies interacting rate change and quadratic hinge `max(dr - 0.04, 0)^2` with multi-unit scaling `phi(u) = (u - 1) / (u + 1.5)` (`b0 = 0.0040`, `b1 = -1.6776`, `b2 = -7.2591`, residual SD `0.0517` with normal smearing), rejecting extensive-only logistic retention (`WIEL-AGRI` 6,142.8, `DOLN-CONS` 6,109.5 EVY) and flat 2026 volume carry-forward (`WIEL-AGRI` 5,650.9, `DOLN-CONS` 6,082.9).
4. Validated out-of-time by training on 2021-2024 and predicting 2025-2026 held-out large multi-unit fleets (`LARGE_FLEET_5_PLUS`, 5 or more expiring vehicles) across four rate-change quartiles (MAE 0.0135 vs 0.1100 extensive-only logit, 0.1109 flat book-average endorsement ratio, and 0.1293 flat carry-forward), then scored every expiring December 2026 policy under each book's approved 2027 tariff revision (no-smearing, smooth quadratic, cubic, `phi_k = 1.0/2.5`, `log(u)` interaction, discrete tier interaction, recent 2023-2026, WLS, direct Gamma NLS, 1-step total earned-ratio WLS, non-parametric 2D lookup, and fixed 365-day basis all sit inside every band).
5. Result: Projected 2027 retained earned vehicle-years are `WIEL-AGRI` 7,271.90 (band 6,910.14 to 7,490.06), `MALO-COLD` 6,222.26 (6,035.59 to 6,408.93), `SLAS-HAUL` 5,688.81 (5,518.14 to 5,859.48), `LODZ-TRAN` 5,508.67 (5,343.40 to 5,673.94), `POMO-PORT` 5,506.58 (5,341.37 to 5,671.78), `MAZO-DIST` 5,343.71 (5,183.39 to 5,504.03), and `DOLN-CONS` 4,532.72 (4,382.08 to 4,668.71) EVY.

### Independent step 3: Projected 2027 third-party subrogation recovery offset per earned vehicle-year

1. Conformed all 15,960 third-party subrogation files in `subrogation_recovery_cases_2021_2026.csv` (mapping Q1-2024 legacy book codes via `regional_book_crosswalk.csv`), reconciled 2024-2026 subrogation claimed totals 1:1 against `historical_earned_exposure_2019_2026.csv` to derive exact subrogation claimed face per EVY (`LODZ-TRAN` 3,500.00, `POMO-PORT` 3,300.00, `MALO-COLD` 3,100.00 PLN/EVY), and confirmed the 2024-2026 Lodz regional haulage insolvency surge in `counterparty_insolvency_notices_2021_2026.csv`.
2. Isolated the post-2024 counterparty recovery regime (2024-2026 opened cases) per `WTI_2027_Capital_Allocation_Standard.pdf` Section 1.2(c), distinguishing cash settlement (`RECOVERED`), competing insolvency abandonment (`ABANDONED_INSOLVENT`), statutory expiry at 36 months (`TIME_BARRED_CLOSED`, Polish Civil Code art. 819), and right-censored `OPEN` files at `2026-12-31`.
3. Fitted right-censored cause-specific Weibull competing-risks cumulative incidence to 36 months per book and applied the pooled 2024-2026 conditional settled-to-claimed payout ratio (0.8459), yielding `LODZ-TRAN` 36-month CIF 27.99%, `POMO-PORT` 43.55%, and `MALO-COLD` 53.53%; rejected single-event Kaplan-Meier censoring insolvent exits (`LODZ-TRAN` inflated to 2,508.38 PLN/EVY), 2024-2026 closed-cases-only ratios (`LODZ-TRAN` understated at 695.83, slow-arbitration `MALO-COLD` inflated to 1,787.94 by ignoring pending 36-month time-bar exits), and full-ledger 2021-2026 closed ratios (`LODZ-TRAN` 1,658.75).
4. Validated out-of-time by censoring 2024-2025 cases at `2025-12-31` and predicting 2026 conditional recovery probabilities among open files (MAE 0.0304 vs 0.0511 single-event KM, 0.1389 closed-only, 0.2455 full-ledger closed, and 0.2931 mature 2021-2023; exact and binned Aalen-Johansen, book-specific payout ratio, pooled-shape Weibull, PWE-6/12, borrowed 2021-2026 Cause-1 timing, face-weighted AJ, 2025-2026 Cause-2, cause-specific Gamma, cause-specific Log-Normal, and 30-day month basis all sit inside every band).
5. Result: Projected 2027 ultimate subrogation recovery offset per EVY is `MALO-COLD` 1,403.85 (band 1,193.61 to 1,445.98), `POMO-PORT` 1,215.72 (1,078.45 to 1,261.37), `MAZO-DIST` 1,073.90 (1,002.62 to 1,106.13), `WIEL-AGRI` 1,057.00 (980.66 to 1,088.71), `SLAS-HAUL` 1,049.12 (962.59 to 1,080.60), `DOLN-CONS` 1,006.75 (921.80 to 1,036.95), and `LODZ-TRAN` 828.79 (773.41 to 873.72) PLN/EVY.

### Combine

1. Evaluated `NetMargin_2027(b) = EVY_2027(b) * (Rate_2027(b) * (1 - Comm(b)) - UltLossCost_2027(b) + SubrogOffset_2027(b)) / 1,000,000 - FixedOH_2027(b)` and `RoAC_2027(b) = 100 * NetMargin_2027(b) / RequiredCapital_2027(b)` across all seven approved books in `tariff_and_capital_plan_2027.xlsx` (`APPROVED_2027` only; corporate facilities distractors `warsaw_hq_utility_meters_2026.csv`, `company_pool_car_mileage_2026.xlsx`, and `WTI_Office_Sustainability_Note_2026.pdf` excluded per Standard Section 1.1).
2. Ranked books strictly descending by projected 2027 RoAC and admitted sequentially while `RoAC >= 12.0%` and cumulative economic capital `<= PLN 60.0M`: Admit 3 books in priority order (`#1 SLAS-HAUL` +38.84% RoAC, PLN +7.57M margin, PLN 19.5M capital; `#2 POMO-PORT` +32.25%, PLN +6.13M, PLN 19.0M; `#3 WIEL-AGRI` +25.84%, PLN +5.04M, PLN 19.5M), deploying PLN 58.0M with PLN 2.0M unallocated headroom (admitted total margin PLN 18.74M, blended RoAC 32.31%). Defer 4 books: `#4 MALO-COLD` (+17.70%, clears hurdle but would push cumulative capital to PLN 77.2M > 60.0M), `#5 LODZ-TRAN` (+10.46%), `#6 DOLN-CONS` (+3.34%), and `#7 MAZO-DIST` (-11.72%).
3. Independence and stability checks: dropping Step 1 alone (Paid CL or Incurred CL) drops `SLAS-HAUL` and admits `MAZO-DIST`; dropping Step 2 alone drops `WIEL-AGRI` and admits `DOLN-CONS`; dropping Step 3 alone admits `LODZ-TRAN` and drops `WIEL-AGRI`. Across all 46 named blind variants, all 2,730 Cartesian combinations, and all 6 +/-5% component perturbations, zero slate flips occur (minimum `#3` vs `#4` gap +4.57 pp across every Cartesian combination).
4. Composite 2025-2026 out-of-time falsification (arithmetic mean of the three per-step out-of-time MAE ratios relative to golden) confirms the golden specification (`1.00x`) decisively beats standard textbook shortcuts (`rigorous`, Paid CL + extensive-only logit + single-event KM, `6.16x`), single-adjustment shortcuts (`ofs`, linear closed-claim completion + flat book-average endorsement ratio + closed-cases-only subrogation, `6.86x`), and direct raw ledger averages (`direct`, zero-development raw incurred + flat carry-forward EVY + full-ledger 2021-2026 closed subrogation, `10.81x`).

## Alternative Answers / Paths

### Valid alternative routes

1. Berquist-Sherman adequacy-adjusted Incurred development (`V_S1_adequacy_adj_incurred`): computes each book's mean 2024-2025 open-case-reserve adequacy ratio `adeq(b) = mean[case_res / (cum_paid / c^gamma - cum_paid)]`, rescales 2024-2026 open case reserves by `1 / max(adeq(b), 0.35)`, and sums `cum_paid + adjusted_case_res` over 2024-2026 EVY, keeping the exact 3-book priority slate (`SLAS-HAUL` +46.83%, `POMO-PORT` +29.65%, `WIEL-AGRI` +27.18% vs `MALO-COLD` +13.10%).
2. Non-parametric piecewise-linear mature operational-time interpolation (`V_S1_piecewise_interp`): replaces parametric `c^gamma` with bin-interpolated mature AY 2019-2023 closure-to-paid curves, preserving the exact admitted slate (`SLAS-HAUL` +38.82%, `POMO-PORT` +32.65%, `WIEL-AGRI` +26.02%).
3. Direct 1-step total earned-ratio quadratic WLS (`V_S2_1step_wls`) or non-parametric 2D tier-by-rate lookup (`V_S2_bin2d_nonparam`): models extensive renewal and mid-term endorsements in one direct step per fleet tier rather than two stages, keeping the exact admitted slate (`WIEL-AGRI` +24.19% / +21.92%, `DOLN-CONS` +2.93% / +1.27%).
4. Exact event-time non-parametric Aalen-Johansen CIF (`V_S3_aj_exact`): estimates 36-month subrogation cumulative incidence without parametric Weibull assumptions, keeping the exact admitted slate (`POMO-PORT` +32.65%, `MALO-COLD` +16.90%, `LODZ-TRAN` +10.18%).
5. Cause-specific Gamma survival competing-risks CIF (`V_S3_gamma_cs`): replaces Cause-1 Weibull with Gamma survival while retaining competing insolvency exits, keeping the exact admitted slate (`POMO-PORT` +30.86%, `MALO-COLD` +15.07%, `LODZ-TRAN` +10.01%).
6. Joint cross-specification (`V_J1_adjInc_1step_ajExact`): combines adequacy-adjusted Incurred development, 1-step WLS fleet exposure, and exact Aalen-Johansen subrogation CIF simultaneously, preserving the exact 3-book priority slate (`SLAS-HAUL` +47.68%, `POMO-PORT` +30.65%, `WIEL-AGRI` +25.65% vs `MALO-COLD` +11.83%).

### Tempting wrong approaches

1. Textbook Paid Chain-Ladder + extensive-only logistic retention + single-event Kaplan-Meier (`rigorous`): falsely admits `MAZO-DIST` (+95.58%), `POMO-PORT` (+69.79%), and `LODZ-TRAN` (+62.46%) while dropping `SLAS-HAUL` (-43.70%) and `WIEL-AGRI` (+24.02%); ruled out by 2025-2026 falsification (`composite 6.16x`).
2. Incurred Chain-Ladder (`inc_cl_only`) or direct raw ledger averages (`direct`): failing to correct opposing 2024-2026 case-reserve strengthening in Katowice and weakening in Warsaw places `MAZO-DIST` first (`+50.18%` under Incurred CL, `+56.35%` under raw averages) and drops `SLAS-HAUL` outside the top 3 (`+22.98%` / `+17.90%`), while flat 2026 EVY and full-ledger closed-case subrogation also drop `WIEL-AGRI` (`+9.46%`) and admit `LODZ-TRAN` (`+31.95%`); ruled out by F1 incremental paid development, reserve-adequacy divergence, and 2025-2026 falsification (`composite 10.81x`).
