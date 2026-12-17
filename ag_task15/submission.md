## Tags

Domain: Product Analytics (product-analytics)
Subdomain: Churn, Propensity & Uplift Modeling (churn-propensity-uplift-modeling)
Analysis type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)

## Final Recommendation

Hearthline Market should issue HOLD (Staged Regional Pilot) for the FY2027 Hearthline Plus relaunch, rejecting both GO (Full National Launch) and STOP (Cancel Relaunch). Under active-choice onboarding at the FY2027 four-tier menu, paid membership enrollment reaches 74.82% (expected annual subscription fee revenue of CAD 130.77 per registered buyer, with 32.78% selecting Plus_Annual). Checkout basket demand exhibits a 43.80% optimization-friction share and a structural basket price elasticity of 0.4285, yielding a 19.71% member-discount margin offset ratio on the everyday 15.0% discount. Expanding Verified Artisan merchant capacity by 175.0% across the twelve Canadian target launch metros adds 56.25 thousand net equilibrium matched orders (+156.45 thousand Verified Artisan orders offset by -55.52 thousand Standard Catalog displacement and Curated Boutique substitution), clearing both standalone financial hurdles while placing integrated program contribution inside the staged pilot corridor.

## Supplementary Questions

### hearthline_fy2027_relaunch_model.xlsx

Five-tab executive workbook opening on `Board Authorization` with live Charter gate formulas and P&L bridge chart, supported by `Membership Enrollment`, `Basket Elasticity`, `Market Clearing`, and `Charter Inputs`.

1. Active-choice FY2027 membership enrollment and expected annual subscription fee revenue per buyer across the four-tier menu:
   a. Active-choice paid membership share (Plus_Monthly, Plus_Annual, and Household_Pro combined): 74.82% (acceptable band: 71.30% to 78.26%).
   b. Expected annual subscription fee revenue per active buyer: CAD 130.77 (acceptable band: CAD 124.66 to CAD 136.73).
   c. Plus_Annual active-choice tier share: 32.78% (acceptable band: 30.78% to 34.77%).

2. Checkout basket optimization friction, structural basket price elasticity, and FY2027 15.0%-member-discount margin offset ratio:
   a. Checkout optimization-friction share inside the CAD 88.00 to CAD 100.00 shipping-threshold zone: 43.80% (acceptable band: 42.27% to 45.33%).
   b. Structural basket price elasticity: 0.4285 (acceptable band: 0.4021 to 0.4544).
   c. Member-discount basket-expansion margin offset ratio: 19.71% (acceptable band: 18.46% to 20.95%).

3. Twelve-metro FY2027 equilibrium matched-order impact under the 2.75x Verified Artisan supply expansion:
   a. Total net incremental matched orders across the twelve Canadian target launch metros: +56.25 thousand orders (acceptable band: +54.28 thousand to +58.22 thousand).
   b. Verified Artisan incremental matched orders across the twelve target metros: +156.45 thousand orders (acceptable band: +150.98 thousand to +161.93 thousand).
   c. Standard Catalog net matched-order displacement across the twelve target metros: -55.52 thousand orders (acceptable band: -57.47 thousand to -53.58 thousand).

### hearthline_fy2027_metro_equilibrium.csv

Twelve-row Operations export reporting baseline FY2026 matched orders, projected FY2027 matched orders, net incremental matched orders, Verified Artisan incremental orders, Curated Boutique net change, and Standard Catalog displacement for each target Canadian launch metro.

4. Baseline and projected FY2027 equilibrium matched orders by target Canadian launch metro (annual orders, model-fitted Choo-Siow equilibrium baseline -> projected, within 0.6% of observed FY2026 integer matched orders per metro; acceptable per-metro bands: plus or minus 1% on baseline/projected and plus or minus 4% on net incremental; net incremental, Verified Artisan incremental, Standard Catalog displacement):
   a. Toronto (ON): 127,928.9 -> 136,095.5 (+8,166.6 net; +23,319.7 Artisan; -9,083.1 Standard).
   b. Montreal (QC): 108,262.6 -> 115,805.3 (+7,542.7 net; +20,609.7 Artisan; -7,312.2 Standard).
   c. Vancouver (BC): 106,572.4 -> 120,685.0 (+14,112.6 net; +23,993.2 Artisan; -5,823.5 Standard).
   d. Calgary (AB): 80,680.4 -> 83,336.4 (+2,656.0 net; +12,373.9 Artisan; -5,809.0 Standard).
   e. Ottawa (ON): 75,360.0 -> 79,619.7 (+4,259.7 net; +13,563.8 Artisan; -5,011.9 Standard).
   f. Edmonton (AB): 66,592.3 -> 69,660.3 (+3,068.0 net; +10,630.4 Artisan; -4,053.1 Standard).
   g. Winnipeg (MB): 62,744.9 -> 65,220.4 (+2,475.5 net; +9,994.3 Artisan; -4,295.8 Standard).
   h. Quebec City (QC): 60,482.7 -> 64,051.4 (+3,568.7 net; +10,704.6 Artisan; -3,749.8 Standard).
   i. Hamilton (ON): 60,325.2 -> 63,768.1 (+3,442.9 net; +9,895.6 Artisan; -2,685.1 Standard).
   j. Kitchener (ON): 52,934.3 -> 54,096.7 (+1,162.5 net; +7,533.4 Artisan; -3,560.4 Standard).
   k. Halifax (NS): 47,524.1 -> 51,597.0 (+4,072.9 net; +9,071.1 Artisan; -2,414.5 Standard).
   l. Victoria (BC): 30,436.8 -> 32,155.4 (+1,718.6 net; +4,764.6 Artisan; -1,724.6 Standard).

## Step-by-Step

### Independent step 1: Active-choice FY2027 membership enrollment and subscription fee revenue

1. Loaded all 64,000 randomized checkout sessions from `checkout_plan_menu_experiments_2025_2026.csv`, normalizing currency-prefixed mobile price strings to numeric CAD values and confirming independent randomized assignment with pre-selected Basic auto-enrollment in `checkout_experiment_waves_2025_2026.json`.
2. Tested Slutsky cross-price symmetry directly on the randomized pricing surface: the observed proportional default cross-price asymmetry averages 0.1225 across the three paid plans (0.1256 for Plus_Monthly, 0.1222 for Plus_Annual, and 0.1197 for Household_Pro), rejecting standard full-attention Nested Logit (26.21% paid share, CAD 45.87 fee revenue, likelihood-ratio chi-squared 1,422.7), Multinomial Logit (26.48% paid share, chi-squared 1,449.0), and constant-inattention mixtures (27.02% paid share, chi-squared 1,447.7), all of which impose zero Slutsky asymmetry and conflate passive default retention with preference for Basic.
3. Estimated a price-dependent Default-Specific Consideration maximum-likelihood model using a logistic consideration link in default price `p_0` paired with linear-price active multinomial logit utilities, separating default-driven consideration from active tier preferences and matching the observed asymmetry (0.1122 predicted) without ad-hoc adjustments.
4. Evaluated the recovered active-choice utilities at 100% active consideration per Charter Section 2 at the FY2027 menu schedule in `fy2027_relaunch_parameters.xlsx` (CAD 8.00 Basic, CAD 12.00 Plus_Monthly, CAD 14.00 Plus_Annual, and CAD 20.00 Household_Pro monthly-equivalent; annual paid fees CAD 144.00, CAD 168.00, and CAD 240.00), obtaining active shares of 25.18% Basic, 26.25% Plus_Monthly, 32.78% Plus_Annual, and 15.79% Household_Pro.
5. Result: Active-choice paid membership share 74.82% (band 71.30% to 78.26%), expected annual subscription fee revenue per buyer CAD 130.77 (band CAD 124.66 to CAD 136.73), and Plus_Annual tier share 32.78% (band 30.78% to 34.77%).

### Independent step 2: Checkout basket optimization friction, structural elasticity, and member-discount margin offset

1. Loaded all 120,000 FY2026 non-member checkout transactions from `nonmember_checkout_baskets_2026.csv` and verified the CAD 100.00 free-shipping threshold and CAD 12.00 below-threshold flat fee on tax-exclusive pre-shipping merchandise subtotals against `fulfillment_cost_schedule.db` (`shipping_tariff_history`) and Charter Section 3.
2. Constructed CAD 1.00 merchandise-subtotal bins across the core fitting support CAD 35.00 to CAD 180.00 (excluding sparse tails and the 180 top-coded CAD 260.00 orders) and fitted a degree-6 log-polynomial counterfactual density outside the excluded response window CAD 62.00 to CAD 112.00, rescaling counterfactual counts inside CAD 62.00 to CAD 112.00 to conserve observed window mass and recovering 21,137.0 excess bunching orders above CAD 100.00.
3. Measured strictly dominated-region mass between CAD 88.00 and CAD 100.00 (where paying CAD 12.00 shipping costs more than adding merchandise to reach CAD 100.00): 4,631 observed orders remain against 10,573.1 counterfactual orders, directly refuting frictionless bunching (which sets friction to 0.0% and collapses elasticity to 0.1259 and offset ratio to 5.65%).
4. Adjusted excess bunching for the 43.80% optimization-friction share to recover the marginal responder width of CAD 32.71 and inverted the exact iso-elastic notch indifference condition for structural basket price elasticity (ruling out linear kink elasticity, which ignores the discrete shipping jump and inflates elasticity to 2.7254 and offset to 152.32%), then applied the Charter Section 3 constant-elasticity 15.0%-discount formula on the CAD 104.00 organic order value and 56.0% gross margin (-CAD 12.53 net margin change per member order).
5. Result: Optimization-friction share 43.80% (band 42.27% to 45.33%), structural basket price elasticity 0.4285 (band 0.4021 to 0.4544), and member-discount margin offset ratio 19.71% (band 18.46% to 20.95%).

### Independent step 3: Equilibrium incremental matched orders across the twelve target Canadian launch metros

1. Joined all 5,184 monthly bilateral match rows in `regional_marketplace_matches_2026.csv` with the 576 monthly participant rosters in `metro_active_participants_2026.ndjson` across all 48 North American metros using the canonical name-to-slug mapping in `metro_directory_2026.tsv`, computing unmatched buyer and merchant outside-option pools for every buyer segment and merchant tier.
2. Verified the bilateral clearing structure across the 48-metro cross-section: log-match regressions on unmatched buyer and merchant outside-option pools recover elasticities of 0.4965 and 0.4952 (matching the exact 0.5000 / 0.5000 transferable-utility Choo-Siow clearing identity), ruling out unconstrained multi-tier log-linear matching regressions (which achieve R^2 of 0.9888 yet violate bilateral capacity conservation and overstate expansion at +258.53 thousand orders), Cobb-Douglas regressions (+228.15 thousand, R^2 0.9566), fixed-margin raking (+203.63 thousand), and one-sided buyer logit (+65.11 thousand total, +328.34 thousand Artisan, -149.38 thousand Standard).
3. Estimated the invariant 3-by-3 buyer-segment by merchant-tier matching surplus matrix via match-weighted pooling across all 48 metros and solved the two-sided equilibrium fixed-point system for each of the twelve designated Canadian launch metros in `fy2027_relaunch_parameters.xlsx` (`Target_Launch_Metros`) at baseline FY2026 capacity (879.84 thousand total matched orders) and under the planned 2.75x (+175.0%) Verified Artisan supply expansion (936.09 thousand total matched orders).
4. Aggregated equilibrium changes across the twelve target Canadian metros, capturing both direct Verified Artisan growth and endogenous displacement of Curated Boutique and Standard Catalog matches as finite buyer pools re-sort.
5. Result: Total net incremental matched orders +56.25 thousand (band +54.28 thousand to +58.22 thousand), Verified Artisan incremental matched orders +156.45 thousand (band +150.98 thousand to +161.93 thousand), and Standard Catalog net displacement -55.52 thousand (band -57.47 thousand to -53.58 thousand).

### Combine

Under Charter HL-FIN-2027-02 (`hearthline_fy2027_relaunch_charter.pdf` Section 1 and `fy2027_relaunch_parameters.xlsx` `Charter_Hurdles`), the three independent analyses assemble on unrounded intermediates into the three binding Board authorization gates across the 120,000 target Canadian buyers (excluding corporate overhead outside the Charter's defined revenue, merchandise margin, and fixed-cost lines):
- Annual active-choice subscription fee revenue equals 120,000 buyers multiplied by CAD 130.77, or CAD 15.69 million.
- Equilibrium incremental matched-order gross margin equals 56.25 thousand incremental matched orders multiplied by CAD 58.24 (CAD 104.00 at 56.0% gross margin), or CAD 3.28 million.
- Member 15.0%-discount net margin impact equals 936.09 thousand projected FY2027 matched orders multiplied by 74.82% paid membership share and -CAD 12.53 net margin per member order, or -CAD 8.77 million.
- Gate 1 (Membership Net Contribution) equals CAD 15.69 million minus CAD 8.77 million minus CAD 2.00 million membership platform fixed cost = +CAD 4.92 million, clearing the CAD 2.80 million floor by CAD 2.12 million (PASS).
- Gate 2 (Member-Discount Basket Offset Ratio) equals 19.71%, clearing the 14.0% to 40.0% corridor comfortably (PASS).
- Gate 3 (Integrated Program Net Contribution) equals CAD 15.69 million plus CAD 3.28 million minus CAD 8.77 million minus CAD 3.80 million total annual relaunch fixed cost = +CAD 6.40 million, sitting inside the CAD 4.50 million to CAD 8.20 million pilot corridor (+CAD 1.90 million above STOP and CAD 1.80 million below GO).

Because Gate 1 and Gate 2 pass while Gate 3 lands solidly inside the pilot corridor across every valid estimation variant (Gate 1 minimum CAD 4.61 million, Gate 2 range 18.87% to 20.53%, Gate 3 range CAD 6.07 million to CAD 6.69 million), the Charter directs HOLD (Staged Regional Pilot). Missing any single behavioral or equilibrium mechanism flips the authorization call: ignoring checkout default inattention drops Gate 1 to +CAD 0.43 million and Gate 3 to +CAD 1.91 million (STOP), ignoring dominated-zone shipping friction drops Gate 2 to 5.65% (STOP), and ignoring two-sided matching displacement pushes Gate 3 to +CAD 16.28 million (false GO).

## Alternative Answers / Paths

Valid routes:
1. Adding the customer engagement covariate to active utilities (74.86% paid share, CAD 130.83 fee revenue, 32.80% Plus_Annual), switching the default-consideration link to Probit (75.11%, CAD 131.27), adding a quadratic default-price term (75.20%), or calibrating separately on 2025 vs 2026 experiment waves (72.46% to 77.10%): every specification lands inside the membership enrollment bands and preserves HOLD.
2. Varying the mass-conserving counterfactual basket density to log-polynomial degrees 5, 7, or 8 (structural elasticity 0.4113 to 0.4322, offset ratio 18.90% to 19.89%), counts polynomials of degree 6 or 7 (0.4108 to 0.4238), bin widths of CAD 0.50 or CAD 2.00 (0.4279 to 0.4324), or a wider excluded window (0.4221): every specification lands inside the basket elasticity bands and preserves HOLD.
3. Applying the reduced-form quadratic notch elasticity approximation instead of exact iso-elastic utility inversion yields structural elasticity 0.4457 and discount offset ratio 20.53%, inside the bands and preserving HOLD.
4. Estimating the Choo-Siow surplus matrix by unweighted metro mean (+56.23 thousand incremental orders), metro median (+56.18 thousand), monthly pooled average (+56.05 thousand), month-by-month 12-cycle equilibrium replay (+56.26 thousand), first-half vs second-half calibration (+55.99 thousand to +56.11 thousand), or 12-launch-metro-only calibration (+56.09 thousand): all listed estimators agree within 1% and preserve HOLD.

Tempting wrong approaches:
1. Fitting standard full-attention Nested Logit on the checkout pricing experiment (26.21% paid share, CAD 45.87 fee revenue), running frictionless polynomial bunching ignoring the dominated CAD 88.00 to CAD 100.00 shipping zone (elasticity 0.1259, 5.65% offset ratio), and projecting artisan expansion with unconstrained multi-tier log-linear regressions (R^2 0.9888, +258.53 thousand incremental orders) yields Gate 1 of -CAD 0.89 million (FAIL), Gate 2 of 5.65% (FAIL), and Gate 3 of +CAD 12.37 million (false GO band), calling STOP on the membership and discount gates while misstating program surplus. Ruled out by three direct data checks: observed proportional Slutsky cross-price asymmetry is 0.1225 across paid plans (likelihood-ratio chi-squared 1,422.7 against Nested Logit), 4,631 non-member orders sit inside the strictly dominated CAD 88.00 to CAD 100.00 zone (43.80% friction vs 0.0% frictionless), and the 48-metro outside-option log-match regression recovers exact 0.4965 / 0.4952 bilateral elasticities rather than unconstrained log-linear scaling.
2. Taking raw empirical paid shares near FY2027 prices (30.11% paid share, CAD 52.69 fee revenue), applying a symmetric mirror or linear kink elasticity around CAD 100.00 (elasticity 1.1502 and 56.18% offset under direct mirror, or 2.7254 and 152.32% under linear kink), and scaling Verified Artisan orders at constant historical match rates (+407.25 thousand incremental orders) yields Gate 1 of +CAD 1.67 million (FAIL), Gate 2 of 56.18% (FAIL), and Gate 3 of +CAD 23.59 million, calling STOP on Gates 1 and 2 while vastly overstating launch contribution. Ruled out by the Charter active-choice scope (which removes passive Basic default inattention), the discrete shipping-fee notch structure in `fulfillment_cost_schedule.db`, and bilateral buyer-pool conservation in `metro_active_participants_2026.ndjson`.
