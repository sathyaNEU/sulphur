## Tags

Domain: Quantitative Finance (strategy backtesting evaluation)
Task type: Strategy Backtesting & Evaluation
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation

Approve `OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL` for Nordhavn Systematic Capital live production deployment while holding `BALT-CAR`, `NORD-MOM`, and `SKAG-REV` in research. Across the three independent component models, the approved sleeves preserve strong selection-adjusted gross active returns (`OREN-VAL` 9.89%, `KATT-VOL` 11.38%, `JYLL-QUAL` 8.21% versus `NORD-MOM` 4.54%), manageable production execution costs (`OREN-VAL` 0.84%, `KATT-VOL` 3.25%, `JYLL-QUAL` 0.55% versus `SKAG-REV` 8.32%), and low post-footprint short-leg financing costs (`OREN-VAL` 1.07%, `KATT-VOL` 1.10%, `JYLL-QUAL` 1.27% versus `BALT-CAR` 6.25%).

## Supplementary Questions

### nsc_sleeve_deployment_review_2027.xlsx

Linked seven-tab valuation workbook connecting independent sleeve schedules for selection-adjusted gross active return, causal EUR 250 million execution cost, and post-footprint short-leg financing cost into the 2027 launch decision table, comparison chart, variant battery, and falsification diagnostics.

1. **Expected 2027 annualized gross active return (% per year) across all six sleeves:**
   a. OREN-VAL (Oresund Value Equity): 9.89% (band 9.00% to 10.25%).
   b. KATT-VOL (Kattegat Volatility Dispersion): 11.38% (band 10.79% to 12.06%).
   c. JYLL-QUAL (Jutland Quality Compounders): 8.21% (band 7.37% to 8.53%).
   d. BALT-CAR (Baltic Dividend & Carry Neutral): 9.46% (band 9.08% to 10.59%).
   e. NORD-MOM (Nordic Cross-Sectional Momentum): 4.54% (band 3.77% to 5.03%).
   f. SKAG-REV (Skagerrak Short-Term Reversal): 10.35% (band 10.02% to 11.40%).

2. **Expected 2027 annualized execution and market-impact cost (% per year at EUR 250 million sleeve capital) across all six sleeves:**
   a. OREN-VAL (Oresund Value Equity): 0.84% (band 0.62% to 1.04%).
   b. KATT-VOL (Kattegat Volatility Dispersion): 3.25% (band 2.80% to 3.46%).
   c. JYLL-QUAL (Jutland Quality Compounders): 0.55% (band 0.33% to 0.76%).
   d. BALT-CAR (Baltic Dividend & Carry Neutral): 0.77% (band 0.55% to 0.98%).
   e. NORD-MOM (Nordic Cross-Sectional Momentum): 0.99% (band 0.75% to 1.22%).
   f. SKAG-REV (Skagerrak Short-Term Reversal): 8.32% (band 7.69% to 8.52%).

3. **Expected 2027 annualized short-leg stock-loan and mandatory recall financing cost (% per year across the EUR 250 million target short basket) across all six sleeves (six-sleeve equal-weight mean 1.98%, band 1.88% to 2.11%):**
   a. OREN-VAL (Oresund Value Equity): 1.07% (band 0.89% to 1.23%).
   b. KATT-VOL (Kattegat Volatility Dispersion): 1.10% (band 0.88% to 1.26%).
   c. JYLL-QUAL (Jutland Quality Compounders): 1.27% (band 0.86% to 1.46%).
   d. BALT-CAR (Baltic Dividend & Carry Neutral): 6.25% (band 5.91% to 6.95%).
   e. NORD-MOM (Nordic Cross-Sectional Momentum): 1.12% (band 0.88% to 1.29%).
   f. SKAG-REV (Skagerrak Short-Term Reversal): 1.09% (band 0.88% to 1.26%).

### nsc_sleeve_deployment_manifest_2027.json

Order-management JSON deployment manifest listing the approved and held sleeve sets alongside each sleeve's approval status, expected 2027 gross active return, execution cost, short-leg financing cost, net active return, margin versus the 4.50 percent hurdle, and component sensitivity bands.

## Step-by-Step

### Independent step 1: Selection-adjusted 2027 expected gross active return

1. Load `sleeve_deployment_plan_2027.xlsx` (`Production_Deployment_2027`) and filter strictly on `status = PROPOSED_2027` to retain the 6 eligible sleeves while excluding 2 superseded `DRAFT_2026` rows per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 1.1; set aside the three firm-wide overhead distractors (`office_facilities_sustainability_2026.pdf`, `copenhagen_vendor_market_data_invoices_2026.csv`, and `research_compute_cluster_usage_2026.xlsx`) per Section 1.2.
2. Load `research_backtest_trials_2017_2026.csv` (55,920 trial-months across 466 candidate configurations and 120 monthly observations from January 2017 through December 2026) and `sleeve_champion_registry_2026.csv`, mapping 11,778 pre-2024 legacy codes (`NSC-S1` through `NSC-S6`) through `sleeve_code_crosswalk.csv` per `NSC_Trading_Operations_Handbook_2026.pdf` Section 1.1.
3. For each sleeve's 120-month by M configuration return panel, separate the common monthly sleeve factor from idiosyncratic trial-level noise to estimate each sleeve's annualized idiosyncratic mean-error variance and true cross-configuration alpha dispersion (`NORD-MOM` spans 200 nearly orthogonal configurations with mean cross-trial correlation 0.089 and Empirical Bayes shrinkage factor 0.076, pulling its raw champion from 10.36% down to 4.54%; `OREN-VAL` spans 120 tightly correlated configurations with mean correlation 0.932 and shrinkage factor 0.538, preserving 9.89% from its 11.02% champion). By contrast, taking raw or 2%-Winsorized champion returns leaves `NORD-MOM` inflated at 10.36% to 10.41%, whereas applying a naive independent-trial multiple-testing haircut on raw M and total champion volatility crushes `OREN-VAL` down to 5.10% (or 3.62% at full extreme-value scaling).
4. Validate on five-block out-of-sample selected-champion excess return over the sleeve cross-sectional mean (selecting the winner on four contiguous two-year blocks and scoring its excess return on the held-out two-year block): covariance-aware Empirical Bayes reaches 1.768 pp MAE versus 2.627 pp direct, 2.714 pp Winsorized champion, 2.491 pp top-5 trial average, 3.326 pp raw-M independent haircut, and 3.989 pp full independent extreme-value haircut.

Result: Expected 2027 annualized gross active returns are `OREN-VAL` 9.89% (band 9.00% to 10.25%), `KATT-VOL` 11.38% (band 10.79% to 12.06%), `JYLL-QUAL` 8.21% (band 7.37% to 8.53%), `BALT-CAR` 9.46% (band 9.08% to 10.59%), `NORD-MOM` 4.54% (band 3.77% to 5.03%), and `SKAG-REV` 10.35% (band 10.02% to 11.40%).

### Independent step 2: Causal EUR 250 million 2027 execution and market-impact cost

1. Load `execution_parent_orders_2024_2026.csv` (33,820 raw rows), remove 220 exact duplicate `order_id` export replays to retain 33,600 unique parent orders, standardize 7,585 European slash (`DD/MM/YYYY`) trade dates to ISO format, and map 1,455 Q1 2024 legacy sleeve codes via `sleeve_code_crosswalk.csv`.
2. Join `fund_capital_flows_2024_2026.csv` (756 daily commingled-fund subscription and redemption records) one-to-one on standardized `trade_date` to compute daily exogenous external LP flow intensity (`abs(net_flow_eur_m) / fund_nav_eur_m`) alongside each order's participation rate (`order_notional_eur / adv_eur`), daily volatility, and quoted half-spread.
3. Fit the nonlinear Control Function execution impact model using linear, square-root, and quadratic daily external LP flow intensity (`abs(net_flow_eur_m) / fund_nav_eur_m`, its square root, and its square), `log(adv_eur)`, `log(daily_vol_bps)`, and sleeve indicators in the `log(pov)` first stage to isolate smart-router toxicity throttling (`v_hat`), then estimate second-stage arrival implementation shortfall with a volatility-scaled toxicity control term (`IS = c0 * half_spread + Y * daily_vol * pov^delta + gamma * daily_vol * v_hat`, equivalently volatility-normalized `IS / daily_vol`, giving `c0 = 0.883`, structural impact coefficient `Y = 0.501`, concave exponent `delta = 0.515`). By contrast, observational nonlinear least squares without LP-flow identification (fixing concave exponent `delta = 0.52`, as unconstrained three-parameter observational NLS collapses under smart-router throttling) yields an attenuated yet realistic positive slope (`Y_ols = 0.081`), projecting `SKAG-REV` at only 3.31% (and pilot carry at 2.99%), whereas instrumenting linearly in participation (`delta = 1.0`) extrapolates `KATT-VOL`'s 10.0x capital scale-up linearly and explodes its execution cost to 8.78% under linear-in-POV GMM (or 8.13% under linear-in-POV 2SLS).
4. Scale each sleeve's historical parent order notionals proportionally from pilot capital to EUR 250.0 million (`target_aum_eur_m / pilot_aum_eur_m`), weight predicted 2027 implementation shortfall in basis points by 2027 scaled order notional, multiply by `planned_annual_turnover_2027` converting basis points to annualized percentage points per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.2, and verify on five held-out 2026 exogenous LP-flow quantile bins with cutpoints at 0, 50, 70, 85, 94, and 100 percent of 2026 flow intensity (F2 MAE 0.570 bps versus 4.271 bps pilot carry, 3.470 bps constrained observational NLS, 3.132 bps equal-weight observational NLS, 1.047 bps linear-in-POV GMM IV, and 0.997 bps linear-in-POV 2SLS).

Result: Expected 2027 annualized execution and market-impact costs are `OREN-VAL` 0.84% (band 0.62% to 1.04%), `KATT-VOL` 3.25% (band 2.80% to 3.46%), `JYLL-QUAL` 0.55% (band 0.33% to 0.76%), `BALT-CAR` 0.77% (band 0.55% to 0.98%), `NORD-MOM` 0.99% (band 0.75% to 1.22%), and `SKAG-REV` 8.32% (band 7.69% to 8.52%).

### Independent step 3: Post-footprint 2027 short-leg stock-loan and mandatory recall financing cost

1. Load `prime_broker_borrow_invoices_2024_2026.csv` (21,740 raw rows), deduplicate 140 exact `invoice_id` replays to keep 21,600 unique monthly short-position records, and map 771 Q1 2024 legacy sleeve codes via `sleeve_code_crosswalk.csv`.
2. Left-join `prime_broker_recall_notices_2024_2026.csv` (1,519 mandatory recall and forced buy-in notices) one-to-one on `invoice_id` so every position-month records both ongoing annualized borrow fee (`12 * invoiced_borrow_fee_eur / short_notional_eur`, expressed as an annualized percentage) and forced recall buy-in cost (`12 * buyin_cost_eur / short_notional_eur`, expressed as an annualized percentage) per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.3.
3. Fit the two-part specialness-boundary model across the dense historical utilization support (22.0% to 95.5%): a piecewise spline for ongoing invoiced borrow fees plus a kinked-logit monthly mandatory recall probability model paired with conditional buy-in penalty severity, showing sharp escalation past roughly 78% stock-loan utilization where mid-month recalls censor ongoing borrow invoices. Compute each target equity's 2027 post-footprint market utilization from `stock_loan_availability_2026.csv` and `target_short_baskets_2027.csv` (`(market_borrowed_ex_nsc_eur_m + target_short_notional_eur_m) / lendable_supply_eur_m`): `BALT-CAR` shifts from 70.7% pilot utilization to 88.4% post-footprint utilization (ongoing borrow fee 2.09% plus recall buy-in drag 4.15% equals 6.25% under unrounded component arithmetic), while `JYLL-QUAL` moves from 67.9% to 71.8% (safely below the specialness boundary at 1.27%). By contrast, pilot utilization carry leaves `BALT-CAR` at 1.25%, fitting ongoing borrow invoices alone puts `BALT-CAR` at 2.09% (adding the pooled general-collateral average recall drag below 75% utilization gives 2.15%), and linear utilization OLS on total cost puts `BALT-CAR` at 4.65%.
4. Weight stock-level predicted 2027 total financing rates by `short_weight` across all 30 equities per sleeve and validate on held-out 2026 high-utilization bins (utilization >= 75%, F3 MAE 0.320 pp versus 4.146 pp pilot carry, 3.406 pp invoice-only spline, 3.351 pp flat-recall spline, and 2.999 pp linear utilization).

Result: Expected 2027 annualized short-leg financing costs are `OREN-VAL` 1.07% (band 0.89% to 1.23%), `KATT-VOL` 1.10% (band 0.88% to 1.26%), `JYLL-QUAL` 1.27% (band 0.86% to 1.46%), `BALT-CAR` 6.25% (band 5.91% to 6.95%), `NORD-MOM` 1.12% (band 0.88% to 1.29%), and `SKAG-REV` 1.09% (band 0.88% to 1.26%) (six-sleeve equal-weight mean 1.98%, band 1.88% to 2.11%).

### Combine

Subtract each sleeve's Step 2 execution cost and Step 3 short-leg financing cost from its Step 1 gross active return using unrounded component arithmetic per `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2 (`Net = Gross_Alpha - Execution_Cost - Short_Financing_Cost`) and compare against the inclusive 4.50% launch hurdle: `OREN-VAL` +7.98% per year (gross 9.89%, execution 0.84%, short financing 1.07%, margin +3.48 pp), `KATT-VOL` +7.03% per year (gross 11.38%, execution 3.25%, short financing 1.10%, margin +2.53 pp), `JYLL-QUAL` +6.40% per year (gross 8.21%, execution 0.55%, short financing 1.27%, margin +1.90 pp), `BALT-CAR` +2.44% per year (gross 9.46%, execution 0.77%, short financing 6.25%, margin -2.06 pp), `NORD-MOM` +2.44% per year (gross 4.54%, execution 0.99%, short financing 1.12%, margin -2.06 pp), `SKAG-REV` +0.94% per year (gross 10.35%, execution 8.32%, short financing 1.09%, margin -3.56 pp). Three sleeves (`OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL`) clear 4.50% by at least +1.90 pp and are approved for 2027 live production deployment; three sleeves (`NORD-MOM`, `SKAG-REV`, and `BALT-CAR`) fall below 4.50% by at least 2.06 pp and remain held in research. Across all 3,600 Cartesian combinations of the 16 Step 1, 15 Step 2, and 15 Step 3 blind estimators, 0 flip any sleeve's deployment call (minimum Cartesian clearance 0.99 pp).

## Alternative Answers / Paths

Valid routes:
- REML Normal-Normal hierarchical Empirical Bayes for Step 1 (`V_S1_eb_reml`): places `NORD-MOM` at 4.54% and `OREN-VAL` at 10.00%, approving the same three sleeves (`OREN-VAL`, `KATT-VOL`, `JYLL-QUAL`).
- Ten-block Combinatorial Purged Cross-Validation re-selection for Step 1 (`V_S1_cv_cpcv10_5`): places `NORD-MOM` at 4.40% and `OREN-VAL` at 9.32%, keeping the exact same approval set.
- Empirical-Bayes-recentered three-month circular multivariate block bootstrap Winner's Curse debiasing for Step 1 (`V_S1_boot_mbb3`, centering simulated candidate means at `mu_bar + sqrt(B_shrink) * (ann - mu_bar)` across 300 resamples with fixed seed `17 + len(sleeve_code)`, invariant across alternative seeds): places `NORD-MOM` at 4.22% and `OREN-VAL` at 9.81%, keeping the exact same approval set.
- Two-step nonlinear GMM using separate LP subscription and redemption flow instruments for Step 2 (`V_S2_gmm_subred`): places `SKAG-REV` at 7.94% and `KATT-VOL` at 3.01%, keeping the exact same approval set.
- Nonparametric 20-bin exogenous LP-flow Wald estimator for Step 2 (`V_S2_wald_bins20`): places `SKAG-REV` at 7.89% and `KATT-VOL` at 3.00%, keeping the exact same approval set.
- Joint piecewise-hinge total short-financing regression on invoice plus recall cost for Step 3 (`V_S3_joint_profile_hinge`, matching the joint robust corner `V_JOINT_robust` across all 3,600 Cartesian combinations with zero flips): places `BALT-CAR` at 6.27% and `JYLL-QUAL` at 1.30%, approving `OREN-VAL`, `KATT-VOL`, and `JYLL-QUAL`.

Tempting wrong approaches:
- Standard rigorous workflow using 2%-Winsorized full-sample champion gross returns, constrained observational square-root nonlinear least squares on parent execution orders (`delta = 0.52`, yielding a realistic positive attenuated impact slope), and a post-footprint nonlinear borrow-invoice spline omitting forced recall buy-ins: approves all six sleeves (`NORD-MOM` 8.83%, `SKAG-REV` 8.35%, `BALT-CAR` 8.96%). Ruled out by standard multiple-testing practice on `NORD-MOM` (`M = 200`, mean correlation 0.089, where 92.4% of cross-model variance is sampling noise), strong smart-router endogeneity in parent execution orders (`excluded-IV F = 9,063.2`, Control Function Hausman `t = -122.4`), and `NSC_Sleeve_Deployment_Policy_2027.pdf` Section 2.3 explicitly requiring both ongoing stock-loan borrow fees and forced mandatory recall buy-in charges, corroborated by composite out-of-time falsification F1-F3 (6.09x versus 1.00x golden; `F1` 2.714 vs 1.768 pp, `F2` 3.470 vs 0.570 bps, `F3` 3.406 vs 0.320 pp).
- Over-simplified multiple-testing and linear-impact correction applying a raw-M independent-trial haircut without cross-trial correlation alongside causal linear-in-participation 2SLS (`delta = 1.0`, holding Step 3 at golden): falsely holds `OREN-VAL` (1.71% net under Step 1 over-correction) and `KATT-VOL` (2.15% net under Step 2 linear-in-POV 2SLS). Ruled out by standard correlation-adjusted multiple-testing practice (`OREN-VAL` spans 120 highly collinear trials at mean correlation 0.932, not independent draws) and direct rejection of linear market impact (`delta = 0.515`, rejecting `delta = 1.0` at `t = -43.6`), corroborated by `F1` (3.989 vs 1.768 pp) and `F2` (0.997 vs 0.570 bps across the five 2026 exogenous LP-flow quantile bins at 0, 50, 70, 85, 94, and 100 percent, two-step mean 2.00x versus 1.00x golden).
