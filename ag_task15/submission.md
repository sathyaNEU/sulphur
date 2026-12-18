## Tags

Domain: Product Analytics (Churn, Propensity & Uplift Modeling)
Task Type: Opportunity Sizing & Decision Support
Analysis Type: Opportunity Sizing & Decision Support

## Final Recommendation

Fund Commuter_Audio_Companion for FY2027 and reject Podcast_AdFree_Club, Rollover_Credit_Plus, Frontlist_Spotlight_Shelf, and Unlimited_Backlist_Pass. Under post-transfer User-Centric settlement with contractual per-hour minimums, Unlimited_Backlist_Pass triggers EUR 547.8 thousand in incremental publisher royalties and drops to a 40.23% incremental gross contribution margin, disqualifying it below the binding 42.0% floor, while post-transfer annualized Major_Frontlist payout sits at EUR 801.0 thousand. Accounting for top-to-bottom cascading shelf click-stopping lowers Frontlist_Spotlight_Shelf conversion lift to +17.74 pp at 87.66% Major_Frontlist start share against +8.64 pp for Commuter_Audio_Companion. Replaying stockout-reconstructed bursty credit demand at periodic steady state from a 3-month to a 9-month FIFO expiry cap lowers expiry to 24.33%, unlocking 45.07 thousand paid credits per year and EUR 290.7 thousand in incremental publisher credit royalties on Rollover_Credit_Plus.

## Supplementary Questions

### klangwerk_fy2027_unit_economics.csv
Tidy unit-economics schedule listing all five FY2027 option P&Ls alongside the nine independent royalty, shelf, and credit-wallet figures.

1. Reconciled post-transfer publisher royalty settlement and Unlimited_Backlist_Pass unit economics (ex-10.0% Austrian VAT):
   a. FY2026 post-transfer annualized Major_Frontlist royalty run-rate: EUR 801.0 thousand (acceptable band EUR 776.9 thousand to EUR 825.0 thousand).
   b. Unlimited_Backlist_Pass FY2027 incremental publisher royalty cost: EUR 547.8 thousand (acceptable band EUR 531.4 thousand to EUR 566.4 thousand).
   c. Unlimited_Backlist_Pass FY2027 incremental gross contribution margin: 40.23% (acceptable band 38.65% to 41.44%, violating the binding 42.0% board floor).

### klangwerk_fy2027_option_sizing.xlsx
Five-tab live-formula Excel workbook opening on Roadmap Decision and backing every option with dedicated royalty, shelf, wallet, and contract sheets.

2. Projected FY2027 Home-Shelf start conversion lifts and publisher mix under cascading top-to-bottom shelf examination:
   a. Commuter_Audio_Companion incremental start lift versus baseline 6-slot shelf: +8.64 pp (acceptable band +8.38 pp to +8.90 pp).
   b. Frontlist_Spotlight_Shelf incremental start lift versus baseline 6-slot shelf: +17.74 pp (acceptable band +17.20 pp to +18.28 pp).
   c. Frontlist_Spotlight_Shelf share of starts captured by Major_Frontlist titles: 87.66% (acceptable band 85.03% to 90.29%).

### klangwerk_fy2027_roadmap_brief.html
Self-contained executive HTML brief opening on the Commuter_Audio_Companion call with a five-option comparison chart and commercial trade-offs.

3. Projected periodic steady-state STANDARD_AT FIFO credit-wallet rollover economics when raising the expiry cap from 3 to 9 months:
   a. Periodic steady-state 9-month cap credit expiry rate: 24.33% (acceptable band 23.32% to 27.39%).
   b. Annualized additional paid credits unlocked across the active STANDARD_AT subscriber base: 45.07 thousand credits per year (acceptable band 39.40 thousand to 46.43 thousand credits per year).
   c. Rollover_Credit_Plus annualized incremental publisher credit-redemption royalty at EUR 6.45 per credit: EUR 290.7 thousand (acceptable band EUR 254.2 thousand to EUR 299.4 thousand).

## Step-by-Step

### Independent step 1: Bipartite User-Centric publisher royalty settlement and Greater-Of floor valuation

1. Loaded `listening_sessions_2025_2026.csv` (1,411,332 rows), `subscribers_2025_2026.csv` (18,420 active paid accounts), `catalog_titles.csv` (2,400 titles), and `imprint_transfers_2026.tsv` (28 acquired imprints transferred from Indie_Audio to Major_Frontlist effective 2026-04-01). Per `publisher_licensing_agreement.pdf`, collapsed 59,315 mobile offline-sync duplicate `session_id` retries, removed 18,427 preview skips below 30 seconds, and converted Austrian retail prices (EUR 11.99 Standard, EUR 16.99 Plus) ex-10.0% VAT to EUR 10.90 and EUR 15.4455.
2. Constructed the monthly subscriber-by-publisher qualifying listening matrix across the six closed post-transfer months (2026-04 through 2026-09) and settled each month via subscriber-level User-Centric allocation (62.0% of each subscriber's ex-VAT fee distributed in proportion to that subscriber's own listening shares, including Original_Studio in the denominator) subject to publisher-level Greater-Of per-hour minimums (EUR 0.52 per hour Major_Frontlist, EUR 0.36 per hour Major_Backlist, EUR 0.00 Original_Studio). Against the post-transfer remittances in `publisher_royalty_statements_2025_2026.csv`, this closes to EUR 0.31 thousand per month RMSE.
3. The hurried platform-aggregate pro-rata shortcut skips subscriber-level allocation and contractual per-hour floors, estimating post-transfer annualized Major_Frontlist payout at EUR 490.7 thousand and Unlimited_Backlist_Pass incremental royalties at EUR 218.4 thousand (76.17% gross margin), which misses the Apr-Sep 2026 monthly statements by EUR 17.32 thousand per month RMSE (and ignoring the 28-imprint transfer misses by EUR 13.00 thousand per month RMSE).
4. Evaluated Unlimited_Backlist_Pass (EUR 4.50 per month ex-VAT add-on and EUR 670.0 thousand retained base revenue, exact expected-value settlement across 65.0% opting-in and 35.0% non-opting-in shares of subscribers averaging at least 12.0 hours per month, +205.0% Major_Backlist and Indie_Audio listening uplift, +6.0% Major_Frontlist uplift) through the bipartite User-Centric and Greater-Of engine: Major_Backlist hits its binding EUR 0.36 per hour minimum while light commuters stay concentrated on Major_Frontlist, pushing incremental royalties to EUR 547.8 thousand against EUR 916.5 thousand ex-VAT gross revenue and compressing gross contribution margin to 40.23% (below the binding 42.0% floor).
5. Result: FY2026 post-transfer annualized Major_Frontlist payout EUR 801.0 thousand (band EUR 776.9 thousand to EUR 825.0 thousand), Unlimited_Backlist_Pass incremental royalty EUR 547.8 thousand (band EUR 531.4 thousand to EUR 566.4 thousand), and gross contribution margin 40.23% (band 38.65% to 41.44%).

### Independent step 2: Cascading Home-Shelf examination and top-slot stopping attribution

1. Aggregated `home_shelf_slot_metrics_2026.csv` (30,437 weekly layout-slot-title rows collapsing 58,195 organic FY2026 sessions) with `home_shelf_layouts_2026.tsv` across all 14 editorial layouts (including four historical promo-boosted layouts) and 6 slots (84 observed layout-slot cells).
2. Tested whether lower-slot conversion is invariant to upstream slot content before choosing an attribution model: across unboosted historical layouts, Slot-2 Original_Studio start conversion falls 19.3% when Slot 1 features Major_Frontlist instead of Indie_Audio (observed ratio 0.807 versus fixed-position invariance of 1.000).
3. The hurried Fixed-Position PBM fit achieves an apparent R^2 of 0.9855 across the 84 cells yet ignores top-slot click-stopping, projecting Frontlist_Spotlight_Shelf at +32.65 pp incremental starts (82.44% Frontlist share) and Commuter_Audio_Companion at +13.63 pp, directly contradicted by the 0.807 Slot-2 drop ratio.
4. Estimated the globally identifiable top-to-bottom Cascading Home-Shelf model (group appeal with multiplicative linear-probability boost capped at 0.95, player-launch stopping upon start, and scroll continuation q = 0.770) via exact Binomial MLE across all 84 layout-slot cells and evaluated the baseline, Commuter_Audio_Companion (1.16x lift on Slots 1 and 2), and Frontlist_Spotlight_Shelf (1.22x lift on Slots 1 through 3) 6-slot lineups pinned in `home_shelf_layouts_2026.tsv`.
5. Result: Commuter_Audio_Companion incremental start lift +8.64 pp (band +8.38 pp to +8.90 pp), Frontlist_Spotlight_Shelf incremental start lift +17.74 pp (band +17.20 pp to +18.28 pp), and Frontlist_Spotlight_Shelf Major_Frontlist start share 87.66% (band 85.03% to 90.29%).

### Independent step 3: Stateful bursty FIFO credit-wallet rollover inventory trade-off

1. Joined the 24-month Standard-plan credit ledger in `credit_wallet_monthly_2024_2026.csv` (356,568 rows covering 14,857 active STANDARD_AT subscribers, 178,284 annual credit grants) with `catalog_entitlement_log_2024_2026.csv` (278,728 rows, verifying exact reconciliation of GRANTED_CREDIT rows with `credits_redeemed` and isolating DENIED_ZERO_BALANCE requests occurring when `ending_balance` equals 0).
2. Reconstructed each subscriber's uncensored 24-month monthly unlock demand sequence by summing `credits_redeemed` and `DENIED_ZERO_BALANCE` requests per `(user_id, year_month)` and measured individual demand dispersion: observed periodic 3-month cap expiry is 49.81% and median user-level variance-to-mean ratio (Fano factor) is 4.12, confirming severe multi-month burst-and-drought clustering.
3. Both standard shortcuts fail these empirical checks at periodic steady state: replaying `credits_redeemed` alone without zero-balance denials projects only 0.67 thousand unlocked credits per year (EUR 4.3 thousand royalty, 49.81% cap=9 expiry), while a stateful FIFO queue driven by stationary per-user Poisson draws (Fano 1.00) predicts only 23.33% expiry under the current 3-month cap (less than half the observed 49.81%) and understates unlocked credits at 6.70 thousand per year (EUR 43.2 thousand royalty).
4. Replayed all 14,857 reconstructed burst-and-drought user demand traces through the exact FIFO monthly credit-lot sequence pinned in `wallet_rollover_addendum.txt` (expire aged lots, grant 1 credit, redeem oldest first) at exact periodic steady state (72-month circular burn-in so ending-balance drift equals 0.00 and unlocked redemptions equal avoided expiries; seed 20260930 for bootstrap checks) at both 3-month and 9-month caps, and priced incremental unlocked redemptions at EUR 6.45 per credit per `publisher_licensing_agreement.pdf`.
5. Result: periodic steady-state 9-month cap expiry rate 24.33% (band 23.32% to 27.39%), annualized unlocked credits 45.07 thousand per year (band 39.40 thousand to 46.43 thousand), and Rollover_Credit_Plus incremental publisher royalty EUR 290.7 thousand (band EUR 254.2 thousand to EUR 299.4 thousand).

### Combine

Applying the closed FY2027 incremental contribution-pool formulas and binding governance covenants pinned in `fy2027_product_proposals_email.txt` (upfront spend at most EUR 240.0 thousand allowing at most one option, binding incremental gross contribution margin at least 42.0%, and no double-charge of base-budget 62.0% streaming pools against retained base revenue):
1. Commuter_Audio_Companion generates EUR 264.5 thousand in Home-Shelf revenue (900,000 sessions at +8.64 pp and EUR 3.40 per start) plus EUR 412.0 thousand in retained Standard revenue (37,800 subscriber-months at EUR 10.90 ex-VAT) = EUR 676.5 thousand gross ex-VAT revenue, less EUR 46.7 thousand incremental shelf royalties and EUR 122.9 thousand retained Standard credit royalties (50.39% cap=3 redemption rate at EUR 6.45) = EUR 169.6 thousand royalties (74.9% gross margin), less EUR 165.0 thousand upfront = +EUR 341.9 thousand net incremental contribution (Rank 1 Eligible — FUND).
2. Podcast_AdFree_Club generates EUR 540.0 thousand gross ex-VAT revenue less 24.0% creator share (EUR 129.6 thousand, 76.0% gross margin) less EUR 120.0 thousand upfront = +EUR 290.4 thousand net incremental contribution (Rank 2 Eligible, trailing Commuter_Audio_Companion by EUR 51.5 thousand).
3. Rollover_Credit_Plus generates EUR 680.0 thousand retained revenue less EUR 290.7 thousand incremental credit royalties (57.2% gross margin) less EUR 135.0 thousand upfront = +EUR 254.3 thousand net incremental contribution (Rank 3 Eligible).
4. Frontlist_Spotlight_Shelf generates EUR 542.9 thousand shelf revenue (900,000 sessions at +17.74 pp) less EUR 233.8 thousand shelf royalties (56.9% gross margin) less EUR 145.0 thousand upfront = +EUR 164.1 thousand net incremental contribution (Rank 4 Eligible).
5. Unlimited_Backlist_Pass generates EUR 916.5 thousand gross revenue less EUR 547.8 thousand incremental royalties (40.23% gross margin < 42.0% binding floor) less EUR 150.0 thousand upfront = +EUR 218.7 thousand and is disqualified by the binding 42.0% gross contribution margin covenant.

## Alternative Answers / Paths

Valid routes:
1. Evaluating Unlimited_Backlist_Pass with blended per-user 65.0% uptake scaling inside the subscriber matrix rather than exact 65.0%/35.0% expected-value mixture gives EUR 801.0 thousand annualized Major_Frontlist payout, EUR 545.7 thousand backlist incremental royalty, and 40.46% gross margin (still disqualifying Unlimited_Backlist_Pass below 42.0% and funding Commuter_Audio_Companion).
2. Winsorizing extreme monthly listening hours at the 99.5th percentile before User-Centric and Greater-Of settlement gives EUR 801.0 thousand Major_Frontlist payout, EUR 545.9 thousand backlist incremental royalty, and 40.44% gross margin, selecting Commuter_Audio_Companion.
3. Fitting the Cascading Home-Shelf model across the 84 aggregated cells via impression-weighted nonlinear least squares instead of Binomial MLE gives +8.70 pp Companion lift, +17.82 pp Spotlight lift, and 87.66% Spotlight Frontlist share, selecting Commuter_Audio_Companion.
4. Estimating the unrestricted 9-parameter DBN Cascade specification (free group stopping probabilities identified by the four promo-boosted historical layouts) via Binomial MLE gives +8.78 pp Companion lift, +17.94 pp Spotlight lift, and 87.60% Spotlight Frontlist share, selecting Commuter_Audio_Companion.
5. Extending the periodic steady-state FIFO credit-wallet burn-in from 72 months to 96 months gives 24.33% cap=9 expiry, 45.07 thousand unlocked credits per year, and EUR 290.7 thousand incremental royalty, selecting Commuter_Audio_Companion.
6. Estimating periodic steady-state cap=9 wallet rollover via 12-month seasonal block-bootstrap (72-month burn-in across 10 consecutive seasonal blocks) gives 26.71% cap=9 expiry, 40.57 thousand unlocked credits per year, and EUR 261.7 thousand incremental royalty, selecting Commuter_Audio_Companion.

Tempting wrong approaches:
1. Rigorous standard product-analytics workflow (platform-aggregate pro-rata royalty pooling giving EUR 218.4 thousand backlist royalty and 76.17% margin, Fixed-Position PBM across all 84 shelf cells at R^2 = 0.9855 giving +32.65 pp Spotlight lift, and stationary per-user Poisson FIFO wallet replay at steady state giving 6.70 thousand unlocked credits and EUR 43.2 thousand royalty): ranks Frontlist_Spotlight_Shelf first at +EUR 548.4 thousand ahead of Unlimited_Backlist_Pass (+EUR 548.1 thousand), Rollover_Credit_Plus (+EUR 501.8 thousand), and Commuter_Audio_Companion (+EUR 421.0 thousand). Ruled out by three direct empirical data checks in the shipped pack: pro-rata pooling misses Apr-Sep 2026 publisher statements by EUR 17.32 thousand per month RMSE (versus EUR 0.31 thousand under the contract's pinned User-Centric and Greater-Of terms in `publisher_licensing_agreement.pdf`), Fixed-Position PBM predicts Slot-2 invariance of 1.000 against the observed 0.807 Slot-2 Original_Studio drop ratio beneath Major_Frontlist versus Indie_Audio, and stationary Poisson predicts 23.33% cap=3 credit expiry against 49.81% observed expiry (median Fano 4.12).
2. Direct shortcut using flat blended royalty share, raw unadjusted slot CTR (valuing Frontlist_Spotlight_Shelf at +EUR 755.1 thousand), and direct periodic FIFO replay on `credits_redeemed` alone without linking `DENIED_ZERO_BALANCE` events in `catalog_entitlement_log_2024_2026.csv` (0.67 thousand unlocked credits, EUR 4.3 thousand royalty, valuing Rollover_Credit_Plus at +EUR 540.7 thousand): wrongly picks Frontlist_Spotlight_Shelf (or Rollover_Credit_Plus once shelf position decay is handled). Ruled out by the pinned User-Centric Greater-Of clauses in `publisher_licensing_agreement.pdf`, top-to-bottom Slot-2 drop evidence in `home_shelf_slot_metrics_2026.csv`, and logged zero-balance entitlement denials in `catalog_entitlement_log_2024_2026.csv`.
