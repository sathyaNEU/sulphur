## Tags

Domain: Product Analytics (Monetization & Subscriptions)
Analysis Type: Opportunity Sizing & Decision Support
Deliverables: bramley_flexplus_payback_model.xlsx, bramley_flexplus_payback_sizing.py

## Final Recommendation

Bramley Flex recovers its upfront Flex-Plus and drop-in pod buildout outlay in Q1 FY2028, rejecting earlier Q4 FY2027 recovery and Beyond FY2028 deferral. Reconciling the 266 scheduled FY2027-FY2028 corporate renewals requires 3,799.0 physical floorplate desks (a 1.565x physical-to-billed ratio and GBP 2,395.1 thousand per year in annualized bay-slack lease overhead). Pre-enrollment causal attribution of the 2024-2026 Flex-Plus pilot delivers +GBP 120.51 per baseline seat-month in net subscription revenue and +16.80 percentage points in 12-month seat expansion (GBP 3,936.4 thousand in cumulative two-year gross subscription revenue). Time-stratified occupancy inversion across all 64 shared drop-in pods recovers 181.45 thousand annual billable visits (2.081 visits per pod-hour at Tier-1 hubs during peak midday hours) and GBP 1,524.2 thousand per year in annualized net pod contribution.

## Supplementary Questions

### bramley_flexplus_payback_model.xlsx
Six-sheet live-formula workbook opening on the Q1 FY2028 payback trajectory with reconciled floorplate, pilot causal lift, drop-in pod demand, and capital outlay schedules.

1. Account-level physical floorplate footprint and bay-slack lease overhead across the scheduled FY2027-FY2028 renewing corporate accounts:
a. Total reconciled physical floorplate desks required: 3,799.0 desks (acceptable range 3,685 to 3,913 desks).
b. Renewing cohort physical-to-billed desk ratio: 1.565x (acceptable range 1.518x to 1.612x).
c. Annualized unbillable structural bay-slack landlord lease overhead across the full renewing cohort: GBP 2,395.1 thousand per year (acceptable range GBP 2,284.3 thousand to GBP 2,494.5 thousand per year).

2. Causal Flex-Plus corporate subscription uplift estimated on flex-eligible accounts from the 2024-2026 pilot:
a. Monthly net subscription revenue lift per baseline contracted seat: +GBP 120.51 per baseline seat-month (acceptable range +GBP 115.00 to +GBP 128.02).
b. Twelve-month corporate seat expansion rate lift: +16.80 percentage points (acceptable range +15.12 to +20.70 percentage points).
c. Cumulative two-year gross Flex-Plus subscription revenue uplift across Q1 FY2027 through Q4 FY2028 at 85.0% adoption: GBP 3,936.4 thousand (acceptable range GBP 3,747.9 thousand to GBP 4,192.3 thousand).

### bramley_flexplus_payback_sizing.py
Standalone reproducible Python script rebuilding all quarterly cash-flow figures, underlying drivers, and structural checks directly from the operating extracts.

3. Annualized billable drop-in collaboration pod demand and metered contribution across all 16 UK hubs:
a. Annualized distinct drop-in pod visits across all 64 pods: 181.45 thousand visits per year (acceptable range 174.82 thousand to 186.90 thousand visits per year).
b. Tier-1 hub peak Tuesday-Thursday midday (10:00-15:00) arrival intensity: 2.081 visits per pod-hour (acceptable range 1.934 to 2.143 visits per pod-hour).
c. Annualized metered drop-in pod net incremental contribution at GBP 8.40 per visit: GBP 1,524.2 thousand per year (acceptable range GBP 1,468.5 thousand to GBP 1,569.9 thousand per year).

## Step-by-Step

### Independent step 1: Account-level physical structural bay-module floorplate reconciliation
1. Evaluated aggregate historical desk scaling on the 464 surveyor audits in `hub_floorplate_audit_ledger_2024_2026.csv`: regressing net occupied desks on billed seats with hub fixed effects produces a near-linear slope of 0.986x (R^2 = 0.9899), and the pooled historical ratio is 1.242x. Applying either aggregate factor to the 266 renewing corporate accounts (2,427 billed seats in `fy2027_2028_renewal_schedule.csv`) projects only 2,392.7 desks (Hub-FE) or 3,015.4 desks (hub ratio), severely understating floorplate demand.
2. Derived each hub's structural bay module (desks per demisable acoustic bay) by dividing `structural_bay_sqft` by `desk_density_sqft` in `hub_property_lease_schedule.tsv` (yielding 8, 12, or 16 desks per bay across the 16 hubs) and paired that geometry with monthly tenant rosters in `tenant_contracts_2024_2026.csv` and suite partitioning conventions in `estates_and_telemetry_notes.txt`.
3. Audited physical space conservation across all 464 historical hub-month surveyor records by assigning whole indivisible bays ceil(billed_seats / bay_desks) * bay_desks to every `PRIVATE_SUITE` account and exact 1.0x desks to every `COWORKING_FLEX` account: summed exact physical desks reconcile net occupied surveyor desks across the network to 0.02% (whereas linear 0.986x scaling violates whole-bay acoustic partitioning because historical audits are dominated by large 232-account anchor leases, masking the heavier proportional bay slack of smaller 9.1-seat renewing SME suites).
4. Applied whole-bay allocation to the 199 `PRIVATE_SUITE` accounts and 1.0x allocation to the 67 `COWORKING_FLEX` accounts in `fy2027_2028_renewal_schedule.csv`, pricing unbilled physical desk overhead at each hub's monthly `landlord_desk_cost_gbp` across each renewal quarter.
Result: 3,799.0 reconciled physical floorplate desks (band 3,685 to 3,913), 1.565x physical-to-billed desk ratio (band 1.518x to 1.612x), and GBP 2,395.1 thousand per year annualized structural bay-slack lease overhead (band GBP 2,284.3 thousand to GBP 2,494.5 thousand).

### Independent step 2: Pre-enrollment longitudinal causal attribution of Flex-Plus subscription uplift
1. Standardized CRM spacing and casing across `tenant_monthly_ops_2024_2026.csv` and linked monthly billed seats from `tenant_contracts_2024_2026.csv`, filtering strictly to the 459 flex-eligible accounts active throughout the review window (193 early pilot adopters and 266 scheduled non-pilot renewals) while excluding the 232 locked post-2028 anchor leases, 23 prior exited accounts, and 23 post-2024 new signups per `bramley_flexplus_capex_memo_oct2026.docx`.
2. Tested the hurried alternatives on May-Oct 2026 vs Jul-Nov 2024 revenue and seat changes: unadjusted pilot difference-in-differences yields +GBP 172.30 per baseline seat-month due to strong positive pre-enrollment growth selection, whereas kitchen-sink regression (R^2 = 0.9537), kitchen-sink doubly-robust estimation, and 1-month lagged controls collapse the estimate to GBP -35.72, GBP -37.08, and GBP -32.14 per baseline seat-month respectively.
3. Ran an enrollment-month event-study check (comparing 3 months post-enrollment against 3 months pre-enrollment across all 193 pilot accounts): monthly Tuesday-Thursday badge utilization jumps by +13.19 percentage points, meeting-room overage billings shift by GBP -375.5 per account-month, and account NPS pulse climbs by +15.28 points immediately at enrollment. Conditioning on post-enrollment or 1-month-lagged realizations of those three metrics blocks true Flex-Plus mediated uplift and introduces collider bias.
4. Froze all adjustment covariates strictly at pre-enrollment baselines (pre-enrollment six-month growth, May 2024 initial seats and tenure, vertical, suite type, hub tier, and Jul-Nov 2024 pre-pilot badge, overage, and NPS averages) and fit doubly-robust difference-in-differences across the 459 flex-eligible accounts, then phased cumulative gross subscription revenue across Q1 FY2027-Q4 FY2028 at 85.0% adoption across `fy2027_2028_renewal_schedule.csv`.
Result: +GBP 120.51 per baseline seat-month net subscription revenue lift (band +GBP 115.00 to +GBP 128.02), +16.80 percentage points 12-month seat expansion lift (band +15.12 to +20.70 pp), and GBP 3,936.4 thousand cumulative two-year gross subscription revenue uplift (band GBP 3,747.9 thousand to GBP 4,192.3 thousand).

### Independent step 3: Time-stratified occupancy inversion for shared drop-in collaboration pods
1. Parsed all 64,031 ceiling passive infrared occupancy intervals in `pod_occupancy_episodes_2025_2026.csv` alongside each hub's pod count and annual open workday calendar in `hub_property_lease_schedule.tsv` and 08:00-18:00 operating hours in `estates_and_telemetry_notes.txt`, scaling each hub for observed sensor maintenance availability (97.5% of scheduled pod-days).
2. Checked naive visit counts against within-hub episode duration physics: raw outage-adjusted episode counting yields only 65.68 thousand visits per year (GBP 551.7 thousand), and linear division of occupied pod-hours by quiet-shoulder episode duration (54.0 minutes) yields only 94.19 thousand visits per year (GBP 791.2 thousand). Both approaches fail the non-target midday duration check: observed Tuesday-Thursday midday (10:00-15:00) mean episode duration is 105.1 minutes, more than double the quiet-shoulder episode duration because concurrent drop-in visitors merge into contiguous occupied intervals.
3. Partitioned each hub's open pod-hours into two weekday regimes (Monday/Friday shoulder vs Tuesday-Thursday peak) and three intraday blocks (08:00-10:00, 10:00-15:00, 15:00-18:00) and inverted the underlying Poisson arrival intensity from vacant time in each cell as episode starts divided by vacant pod-hours (exact for an M_t/G/infinity occupancy process). That inversion reproduces peak midday clump duration at 103.9 minutes (1.16 minutes error vs 105.1 minutes observed, whereas raw counts predict 54.0 minutes and occupied-hours division predicts 81.8 minutes).
4. Multiplied each hub's outage-adjusted annualized visits by GBP 8.40 net contribution per visit per `bramley_flexplus_capex_memo_oct2026.docx` and phased quarterly run-rates across Wave-1 (Q1 FY2027) and Wave-2 (Q2 FY2027) hubs.
Result: 181.45 thousand annualized drop-in pod visits across all 16 hubs (band 174.82 thousand to 186.90 thousand), 2.081 visits per pod-hour Tier-1 peak midday arrival intensity (band 1.934 to 2.143), and GBP 1,524.2 thousand per year annualized net pod contribution (band GBP 1,468.5 thousand to GBP 1,569.9 thousand).

### Combine
Assembling the quarterly cash-flow schedule per `bramley_flexplus_capex_memo_oct2026.docx` across Q1 FY2027 through Q4 FY2028 combines cumulative quarterly Flex-Plus subscription revenue uplift, less recurring quarterly landlord lease charges on unbilled physical bay overhead and Flex-Plus expansion seats, plus Wave-1 and Wave-2 metered drop-in pod net contribution. Undiscounted cumulative net incremental cash flow reaches GBP 1,028.3 thousand in Q3 FY2027 and GBP 1,416.9 thousand in Q4 FY2027 (still GBP 228.1 thousand short of the GBP 1,645.0 thousand upfront buildout outlay), crosses the payback threshold in Q1 FY2028 at GBP 1,805.0 thousand (+GBP 160.0 thousand above outlay), and rises to GBP 2,198.2 thousand in Q2 FY2028 and GBP 2,964.7 thousand by Q4 FY2028. Every individual analytical shortcut flips the payback quarter away from Q1 FY2028, while all defensible estimation specifications stay cleanly on Q1 FY2028.

## Alternative Answers / Paths

Valid routes:
1. Surveyor audit-calibrated bay reconciliation (scaling exact discrete bays by each hub's full-window surveyor compliance factor): 3,798.2 physical desks (1.565x, GBP 2,393.5 thousand/yr), reaching GBP 1,806.1 thousand in Q1 FY2028; same payback quarter (Q1 FY2028).
2. Multi-bay partition-flex tolerance (allowing 1-desk adjoining partition flex on multi-bay private suites): 3,735.0 physical desks (1.539x, GBP 2,284.3 thousand/yr), reaching GBP 1,905.2 thousand in Q1 FY2028; same payback quarter (Q1 FY2028).
3. Pre-enrollment regression-adjusted OLS-DiD on flex-eligible accounts: +GBP 123.79 per baseline seat-month (+17.46 pp expansion, GBP 4,043.4 thousand 2-yr gross rev), reaching GBP 1,832.2 thousand in Q1 FY2028; same payback quarter (Q1 FY2028).
4. Pre-enrollment Hajek IPW, Callaway-Sant'Anna staggered cohorts, AIPW-ATE, or DR-ATU on scheduled renewals: +GBP 119.71 (IPW-ATT), +GBP 120.51 (CS cohorts), +GBP 122.17 (AIPW-ATE), and +GBP 123.30 (DR-ATU) per baseline seat-month, reaching GBP 1,797.2 thousand, GBP 1,805.0 thousand, GBP 1,796.4 thousand, and GBP 1,789.2 thousand in Q1 FY2028; same payback quarter (Q1 FY2028).
5. Finer 1-hour intraday vacant-gap hazard stratification for drop-in pods: 181.39 thousand annual visits (GBP 1,523.6 thousand/yr), reaching GBP 1,804.5 thousand in Q1 FY2028; same payback quarter (Q1 FY2028).
6. Exact log-vacancy moment inversion (-ln(1 - occupied_fraction) / mu_hat using deconvolved solo-visit duration mu_hat = 47.1 minutes inverted from Monday/Friday shoulder vacancy and starts, rather than raw shoulder episode duration 54.0 minutes): 175.04 thousand annual visits (GBP 1,470.3 thousand/yr), reaching GBP 1,742.5 thousand in Q1 FY2028; same payback quarter (Q1 FY2028).

Tempting wrong approaches:
1. Aggregate historical floorplate scaling (hub ratio 1.242x -> 3,015.4 desks, or Hub-FE slope 0.986x at R^2 = 0.9899 -> 2,392.7 desks) or unadjusted pilot DiD (+GBP 172.30 per seat-month): each pulls payback one quarter early to Q4 FY2027 (GBP 1,959.2 thousand on floorplate ratio; GBP 1,811.3 thousand on unadjusted DiD). Ruled out by physical space conservation across the 464 historical surveyor audits (0.02% network gap for whole bays vs impossible fractional acoustic-wall partitions) and strong positive pre-enrollment pilot selection.
2. Kitchen-sink concurrent TWFE (R^2 = 0.9537, GBP -35.72 per seat-month), concurrent DR/AIPW (GBP -37.08), or 1-month lagged controls (GBP -32.14), alongside raw pod episode counting (65.68 thousand visits/yr, GBP 551.7 thousand) or linear occupied-hours divided by solo duration (94.19 thousand visits/yr, GBP 791.2 thousand): pushes payback Beyond FY2028 (GBP 15.1 thousand on kitchen-sink TWFE; GBP 673.0 thousand raw / GBP 951.9 thousand occupied-hours in Q1 FY2028). Ruled out by enrollment-month event-study shifts (+13.19 pp badge, GBP -375.5 overage, +15.28 pts NPS) and the midday pod episode duration check (105.1 minutes observed vs 103.9 minutes vacant-time inversion, 54.0 minutes raw, and 81.8 minutes linear).
