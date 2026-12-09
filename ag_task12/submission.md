## Tags

**Domain:** Banking, Credit & Financial Risk, collections and distressed-debt recovery.
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

Retain LUIK-MAAS, CHAR-SAMB, and GENT-LEIE for in-house collections in 2027 and accept the external buyer's binding bids to sell ANTW-NOORD, LEUV-BRAB, BRUG-KUST, and NAMU-ARDE. Selling the three retained portfolios or retaining the four sold books on trailing collections, stock-allocated center budgets, or cached active guarantee registers misprices true economic recovery net of direct servicing costs.

## Supplementary Questions

### bsk_recovery_valuation_2027.xlsx

Seven linked sheets (`Executive_Summary`, `Portfolio_Valuation_2027`, `S1_Cash_Reactivation`, `S2_Servicing_Turnover`, `S3_Guarantee_Staleness`, `Falsification_2026`, `Sensitivity_Variants`) ordered descending by projected 2027 net economic recovery with live Excel formulas tying each portfolio's unsecured cash, direct servicing cost, credit-guarantee recovery, retain hurdle, and disposition.

1. Projected 2027 external unsecured borrower cash collections (% of Dec-2026 face) by regional portfolio:
   a. LUIK-MAAS (Liege & Meuse Valley): 14.40% of face (band 13.96% to 14.83%).
   b. CHAR-SAMB (Charleroi & Sambre Basin): 14.46% of face (band 14.02% to 14.90%).
   c. GENT-LEIE (Ghent & Lys Corridor): 9.03% of face (band 8.76% to 9.31%).
   d. BRUG-KUST (Bruges & West Coast): 10.20% of face (band 9.89% to 10.51%).
   e. NAMU-ARDE (Namur & Ardennes): 9.67% of face (band 9.37% to 9.96%).
   f. ANTW-NOORD (Antwerp North & Port): 5.96% of face (band 5.71% to 6.15%).
   g. LEUV-BRAB (Leuven & Flemish Brabant): 9.62% of face (band 9.32% to 9.91%).

2. Projected 2027 direct servicing and legal handling cost (% of Dec-2026 face) by regional portfolio:
   a. LUIK-MAAS (Liege & Meuse Valley): 3.70% of face (band 3.59% to 3.82%).
   b. CHAR-SAMB (Charleroi & Sambre Basin): 4.06% of face (band 3.93% to 4.19%).
   c. GENT-LEIE (Ghent & Lys Corridor): 1.40% of face (band 1.31% to 1.68%).
   d. BRUG-KUST (Bruges & West Coast): 3.75% of face (band 3.64% to 3.87%).
   e. NAMU-ARDE (Namur & Ardennes): 3.70% of face (band 3.58% to 3.82%).
   f. ANTW-NOORD (Antwerp North & Port): 3.34% of face (band 3.24% to 3.45%).
   g. LEUV-BRAB (Leuven & Flemish Brabant): 10.54% of face (band 10.22% to 10.87%).

3. Projected 2027 third-party credit-guarantee payout recovery (% of Dec-2026 face) by regional portfolio:
   a. LUIK-MAAS (Liege & Meuse Valley): 3.08% of face (band 2.99% to 3.33%).
   b. CHAR-SAMB (Charleroi & Sambre Basin): 2.92% of face (band 2.82% to 3.12%).
   c. GENT-LEIE (Ghent & Lys Corridor): 4.87% of face (band 4.72% to 5.15%).
   d. BRUG-KUST (Bruges & West Coast): 3.77% of face (band 3.48% to 4.62%).
   e. NAMU-ARDE (Namur & Ardennes): 3.20% of face (band 2.86% to 4.44%).
   f. ANTW-NOORD (Antwerp North & Port): 6.02% of face (band 5.83% to 6.83%).
   g. LEUV-BRAB (Leuven & Flemish Brabant): 7.36% of face (band 7.13% to 8.20%).

## Step-by-Step

### Independent step 1: Projected 2027 external unsecured borrower cash collections

1. Conformed `borrower_credit_master_2026.csv` (4,270 active accounts, EUR 32,152,275.22 face across 7 portfolios) with `account_monthly_payment_tape_2024_2026.csv` after removing 180 exact duplicate replay rows (111,543 clean records) and mapping legacy Q1-2024 codes via `book_code_crosswalk.csv`, matching `monthly_book_cash_collections_2023_2026.csv` to EUR 0.00.
2. Reconstructed each borrower's 0-indexed completed silence months (`d = 0` after payment, advancing +1 each unpaid month) from `last_payment_date_prior_transfer` and monthly receipts, rejecting the hurried active-only absorbing roll-rate (`LUIK-MAAS` 4.70%, `CHAR-SAMB` 4.54%) and trailing-12m cash (`LUIK-MAAS` 8.43%, `CHAR-SAMB` 8.30%) because `WRITTEN_OFF_INACTIVE` accounts (`d >= 6`) reactivate strongly in months 6 to 15.
3. Fitted a log-normal silence-duration hump plus additive deep-silence tail floor (`0.0022`/month, peak at `12.59` months, log-width `0.4053`, salaried base `0.1211`, self-employed `0.0270`, reactivation lump-sum `20.60%` of face) with full empirical calendar-month seasonality on dormant accounts and damped seasonality on active payers, validated out-of-time on 2026 full-book cash (MAE 0.38 pp vs 4.90 pp active-only and 0.93 pp trailing-12m).
4. Rolled each portfolio's Dec-2026 silence-age distribution (`d = 0` to `60`) forward across Jan-Dec 2027 via exact deterministic Markov expectation (zero simulation seed variance).
5. Result: 2027 unsecured cash recovery (% of Dec-2026 face) is `LUIK-MAAS` 14.40% (band 13.96% to 14.83%), `CHAR-SAMB` 14.46% (14.02% to 14.90%), `ANTW-NOORD` 5.96% (5.71% to 6.15%), `BRUG-KUST` 10.20% (9.89% to 10.51%), `NAMU-ARDE` 9.67% (9.37% to 9.96%), `LEUV-BRAB` 9.62% (9.32% to 9.91%), and `GENT-LEIE` 9.03% (8.76% to 9.31%).

### Independent step 2: Projected 2027 direct servicing and legal handling costs

1. Deduplicated `workflow_event_log_2024_2026.csv` (140 duplicate rows dropped, 226,633 clean events across all eight serviced books including `RUNOFF-KEM` in `CC-ANTWERP` per `BSK_Collections_Operations_Charter_2026.pdf`) and mapped legacy Q1-2024 portfolio codes via `book_code_crosswalk.csv`.
2. Sorted case events chronologically by `(account_id, event_date, event_id)` to detect actual `handler_id` transfers rather than counting routine file reviews or monthly statements, reconciling monthly open stock to `collections_budget_allocation_2026.xlsx` with zero discrepancy.
3. Fitted non-negative relative-error least squares on the 144 monthly shared-center rows in `gl_collections_expense_2024_2026.csv`, recovering EUR 2.11/open account-month, EUR 194.16/legal notice, EUR 143.41/broken promise, and EUR 178.20/handler handoff (2026 held-out center GL MAPE 6.27% vs 22.44% Finance stock-allocation and 22.63% stock-only OLS).
4. Applied the fitted activity rates to each active portfolio's 2027 planned workload in `Operations_Schedule_2027` (`collections_budget_allocation_2026.xlsx`), rejecting Finance's stock-allocated cost (`LEUV-BRAB` 3.88%, `GENT-LEIE` 4.91%) and stock-only OLS (`LEUV-BRAB` 4.48%, `GENT-LEIE` 6.38%).
5. Result: 2027 direct servicing and legal cost (% of Dec-2026 face) is `LEUV-BRAB` 10.54% (band 10.22% to 10.87%), `GENT-LEIE` 1.40% (1.31% to 1.68%), `CHAR-SAMB` 4.06% (3.93% to 4.19%), `BRUG-KUST` 3.75% (3.64% to 3.87%), `LUIK-MAAS` 3.70% (3.59% to 3.82%), `NAMU-ARDE` 3.70% (3.58% to 3.82%), and `ANTW-NOORD` 3.34% (3.24% to 3.45%).

### Independent step 3: Projected 2027 third-party credit-guarantee recoveries

1. Extracted continuous refresh-to-review exposure intervals (`days / 30.4375`) across 6,800 compliance checks in `facility_review_refresh_log_2024_2026.csv` and 2,400 formal filings in `guarantee_claims_settled_2024_2026.csv` (mean approved claim payout severity 83.00% of cover cap).
2. Fitted piecewise-constant two-regime interval-censored survival per scheme on the review log by profile log-likelihood over mid-2025 candidate month-ends (months 17 to 21 since Dec 2023; selected break month `19` for `VLAIO-KMO` with hazard rising from 0.0213 to 0.0950/month, month `20` for `SOWALFIN-REG` rising from 0.0173 to 0.1016/month, and stable `FED-GARANTIE` from 0.0139 to 0.0150/month).
3. Validated survival predictions against 2026 formal claim approval rates across scheme-by-staleness bins (RMSE 4.84 pp vs 43.77 pp nominal `ACTIVE` and 20.26 pp flat scheme review-lapse), rejecting nominal cached coverage (`BRUG-KUST` 17.19%, `NAMU-ARDE` 16.57%) and flat review-lapse discounting (`BRUG-KUST` 11.91%, `NAMU-ARDE` 11.64%).
4. Integrated every Dec-2026 `ACTIVE` account's elapsed certificate staleness from `last_cert_refresh_date` through `scheduled_claim_filing_date_2027` in `loan_guarantee_register_2026.csv` (mean filing lag 5.60 months into 2027, evaluating at the mid-2025 break boundary month 19; evaluating `SOWALFIN-REG` at its own month 20 break agrees closely inside the band).
5. Result: 2027 third-party credit-guarantee recovery (% of Dec-2026 face) is `BRUG-KUST` 3.77% (band 3.48% to 4.62%), `NAMU-ARDE` 3.20% (2.86% to 4.44%), `LEUV-BRAB` 7.36% (7.13% to 8.20%), `ANTW-NOORD` 6.02% (5.83% to 6.83%), `GENT-LEIE` 4.87% (4.72% to 5.15%), `LUIK-MAAS` 3.08% (2.99% to 3.33%), and `CHAR-SAMB` 2.92% (2.82% to 3.12%).

### Combine

1. Filtered `portfolio_bids_and_schedules_2027.xlsx` to `BINDING_2027` offers (3 superseded `DRAFT_2026` rows excluded) and summed unrounded step figures under `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` (`Net = Unsecured Cash + Guarantee Recovery - Servicing Cost`, Retain iff `Net >= Bid + 2.50 pp`; rounding to 2 decimals after summing): Retain `LUIK-MAAS` (13.78% vs 11.30%), `CHAR-SAMB` (13.31% vs 10.90%), and `GENT-LEIE` (12.50% vs 10.60%); Sell `ANTW-NOORD` (8.64% vs 12.30%), `BRUG-KUST` (10.22% vs 11.70%), `NAMU-ARDE` (9.17% vs 11.05%), and `LEUV-BRAB` (6.43% vs 8.60%).
2. Independence check across the step lattice: omitting Step 1 alone flips `LUIK-MAAS` to 4.08% (Sell) and `CHAR-SAMB` to 3.39% (Sell); omitting Step 2 alone flips `LEUV-BRAB` to 12.50% (Retain) and `GENT-LEIE` to 7.52% (Sell); omitting Step 3 alone flips `BRUG-KUST` to 18.36% (Retain) and `NAMU-ARDE` to 17.60% (Retain); omitting any pair flips four portfolios, and omitting all three misclassifies six of seven portfolios.
3. Stability check: all 945 Cartesian cross-specification combinations across the 32 blind variants and all 6 component perturbations (+/-10%) produce 0 disposition flips; the thinnest boundary clearance is `BRUG-KUST` at 1.48 pp below its 11.70% hurdle.
4. No competing valuation survives `BSK_Credit_Recovery_Valuation_Policy_2027.pdf` and the three 2026 native-unit checks (`F1` cash MAE 0.38 pp, `F2` GL holdout MAPE 6.27%, `F3` claim-approval RMSE 4.84 pp; composite 1.00x against 3.27x to 14.45x across every shortcut route).

## Alternative Answers / Paths

Valid routes.
1. Non-parametric 8-bin silence-duration hazard (`V_S1_empirical_bins`): `LUIK-MAAS` cash 14.40%, `CHAR-SAMB` 14.43%, `ANTW-NOORD` 6.10%; same 7-book Retain/Sell call.
2. Gamma-kernel silence-duration hazard (`V_S1_gamma_kernel`): `LUIK-MAAS` cash 14.52%, `CHAR-SAMB` 14.56%, `ANTW-NOORD` 6.12%; same 7-book Retain/Sell call.
3. Huber-loss shared-center GL regression (`V_S2_huber`): `LEUV-BRAB` cost 10.41%, `GENT-LEIE` 1.51%; same 7-book Retain/Sell call.
4. Joint periodic-review plus settled-claims interval-censored MLE refitting per-scheme mid-2025 breaks (`V_S3_joint_rev_clm`): `BRUG-KUST` guarantee 3.89%, `NAMU-ARDE` 3.29%; same 7-book Retain/Sell call.
5. Regime-aware 2026-dated settled-claims logistic regression on elapsed staleness (`V_S3_claims_logit_2026`): `BRUG-KUST` guarantee 4.54% (net 10.99% vs 11.70% hurdle), `NAMU-ARDE` 4.24% (net 10.21% vs 11.05% hurdle); same 7-book Retain/Sell call.
6. Regime-aware 2026-dated review-log logistic (`V_S3_reviews_logit_2026`) and constant-hazard exponential (`V_S3_reviews_exp_2026`) models: `BRUG-KUST` guarantee 4.11% to 4.61% (net 10.56% to 11.06%), `NAMU-ARDE` 4.40% to 4.43% (net 10.37% to 10.40%); same 7-book Retain/Sell call.

Tempting wrong approaches.
1. Active-only absorbing Markov chain + stock-only GL OLS + raw scheme review-lapse discount: puts `LUIK-MAAS` at 3.18% (Sell), `CHAR-SAMB` 2.57% (Sell), `GENT-LEIE` 3.07% (Sell), `LEUV-BRAB` 9.13% (Retain), `BRUG-KUST` 12.05% (Retain), and `NAMU-ARDE` 11.33% (Retain), misclassifying 6 of 7 portfolios; ruled out by 2026 native-unit data checks (`F1` MAE 4.90 pp vs 0.38 pp, `F2` GL MAPE 22.63% vs 6.27%, `F3` claim RMSE 20.26 pp vs 4.84 pp, composite 6.95x).
2. Trailing-12m book cash + Finance stock-allocated center budget + nominal `ACTIVE` guarantee payout: puts `LUIK-MAAS` at 7.57% (Sell), `CHAR-SAMB` 6.79% (Sell), `GENT-LEIE` 10.47% (Sell), `LEUV-BRAB` 17.50% (Retain), `BRUG-KUST` 24.36% (Retain), and `NAMU-ARDE` 22.73% (Retain), misclassifying 6 of 7 portfolios; ruled out by 2026 native-unit data checks (`F1` MAE 0.93 pp, `F2` GL MAPE 22.44%, `F3` claim RMSE 43.77 pp, composite 5.04x).
