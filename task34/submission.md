## Tags

Domain: Banking, Credit & Financial Risk
Subdomain: Credit Scoring & PD Modeling
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation

Fund Uppsala, Linkoping, and Malmo with equal sleeves from Svealand Kredit- och Handelsbank's 2027 SME credit-expansion budget under SKH-2027-CAF, keeping Umea as the closest runner-up and declining Orebro, Karlstad, and Jonkoping rather than funding Jonkoping, Karlstad, and Orebro as standard single-book credit scorecards indicate. Cycle-rebuilt working-capital overdraft default rates separate late-December cleared Uppsala at 2.183% from stretched high-turnover Orebro at 10.053%. Deconvolved active SME term-loan default rates separate prime Linkoping at 1.952% from distressed Jonkoping at 12.378%. Parent-maturity-adjusted commercial real estate SPV default rates separate resilient Malmo at 3.289% from bond-wall-exposed Karlstad at 10.569%.

## Supplementary Questions

### regional_pd_and_spread_2027.csv
Seven-row regional forecast export listing each desk's 2027 12-month default rates by sub-book, expected loss, risk-adjusted net credit spread, screen pass flag, funding decision, and SEK sleeve.

1. Projected 2027 12-month SME working-capital overdraft default rate (%) by regional commercial desk:
a. UPP (Uppsala): 2.183% (admissible band 2.117% to 2.391%)
b. LNK (Linkoping): 4.488% (admissible band 4.353% to 4.623%)
c. MLM (Malmo): 5.350% (admissible band 4.914% to 5.511%)
d. UME (Umea): 2.642% (admissible band 2.542% to 2.805%)
e. ORB (Orebro): 10.053% (admissible band 9.680% to 10.723%)
f. JNK (Jonkoping): 8.536% (admissible band 8.279% to 8.793%)
g. KRL (Karlstad): 6.467% (admissible band 6.273% to 6.662%)

2. Projected 2027 12-month active SME term-loan portfolio default rate (%) by regional commercial desk:
a. UPP (Uppsala): 2.859% (admissible band 2.772% to 2.945%)
b. LNK (Linkoping): 1.952% (admissible band 1.739% to 2.266%)
c. MLM (Malmo): 3.238% (admissible band 3.141% to 3.336%)
d. UME (Umea): 3.751% (admissible band 3.616% to 3.910%)
e. ORB (Orebro): 4.297% (admissible band 4.168% to 4.426%)
f. JNK (Jonkoping): 12.378% (admissible band 11.679% to 12.761%)
g. KRL (Karlstad): 4.628% (admissible band 4.489% to 4.767%)

3. Projected 2027 12-month commercial real estate SPV portfolio default rate (%) by regional commercial desk:
a. UPP (Uppsala): 4.228% (admissible band 4.060% to 4.638%)
b. LNK (Linkoping): 5.002% (admissible band 4.635% to 5.233%)
c. MLM (Malmo): 3.289% (admissible band 2.813% to 3.536%)
d. UME (Umea): 2.159% (admissible band 1.878% to 2.363%)
e. ORB (Orebro): 7.161% (admissible band 5.989% to 7.503%)
f. JNK (Jonkoping): 7.356% (admissible band 6.911% to 7.870%)
g. KRL (Karlstad): 10.569% (admissible band 8.931% to 11.795%)

4. Combined 2027 risk-adjusted net credit spread (bps), 200.0 bps screen status, funding decision, and allocated SEK sleeve by regional commercial desk (ranked descending):
a. UPP (Uppsala): 267.97 bps (clears 200.0 bps screen; decision FUND; sleeve SEK 300.0M)
b. LNK (Linkoping): 263.98 bps (clears 200.0 bps screen; decision FUND; sleeve SEK 300.0M)
c. MLM (Malmo): 260.04 bps (clears 200.0 bps screen; decision FUND; sleeve SEK 300.0M)
d. UME (Umea): 216.04 bps (clears 200.0 bps screen; decision RUNNER_UP; sleeve SEK 0.0M)
e. ORB (Orebro): 183.96 bps (below 200.0 bps screen; decision DECLINE; sleeve SEK 0.0M)
f. KRL (Karlstad): 182.03 bps (below 200.0 bps screen; decision DECLINE; sleeve SEK 0.0M)
g. JNK (Jonkoping): 176.00 bps (below 200.0 bps screen; decision DECLINE; sleeve SEK 0.0M)

### svealand_sme_allocation_2027.xlsx
Seven-sheet calculation workbook opening on Executive_Call and linking Regional_Net_Spreads live to WC_Cycle_Book, Term_Loan_Book, CRE_SPV_Book, Model_Checks, and Method_Comparisons.

### svealand_credit_committee_2027.pptx
Six-slide Board of Directors briefing opening on Slide 1 with the funding recommendation and spread chart, book-level empirical risk cases on Slides 2 to 4, archive consistency and specification stability on Slide 5, and the final regional schedule on Slide 6.

## Step-by-Step

### Independent step 1: 2027 SME working-capital overdraft default rate by regional desk
1. Normalize whitespace and case variations in regional desk codes, parse mixed ISO and DD/MM/YYYY dates, and deduplicate exact batch re-runs across wc_closed_book_2022_2025.csv (22,280 unique closed 2022 to 2025 snapshots covering 2023 to 2026 performance years), wc_active_book_2026q4.csv (7,510 performing year-end 2026 lines), wc_clearing_flows_2022_2026.csv (343,674 unique dated operating-account clearing transactions), and macro_credit_index_2022_2027.csv (2027 neutral baseline 0.00 per SKH-2027-CAF Section 3.1). Compute unclipped net overdraft utilization u_snap = net_drawn_sek / committed_limit_sek directly per SKH-2027-CAF Section 3.1.
2. For each borrower-year, parse recurring SUPPLIER_SETTLEMENT and TAX_REMITTANCE clearing dates and positive integer SEK batch amounts from wc_clearing_flows_2022_2026.csv to obtain elapsed days since each rail's last clearing before 31 December (s_sup, s_tax) and inter-event daily accrual run-rates normalized by committed limit (sum of batches after the first clearing divided by the day span from first to last clearing and committed_limit_sek). Reconstruct off-ledger accrued payables a_sup = r_sup * s_sup and a_tax = r_tax * s_tax and peak working-capital utilization u_rebuilt = u_snap + a_sup + a_tax. Across the closed 2022 to 2025 book, u_snap moves one-for-one against accrued off-ledger payables with conservation slope -1.001 (theory -1.000), and within the matched utilization band 0.20 to 0.80, high-accrual borrowers (a_tot >= 0.50) defaulted at 7.97% vs 2.32% for low-accrual borrowers (a_tot <= 0.15), an observed gap of 5.65 percentage points.
3. Compare hurried scorecards against the cycle-rebuilt model on the active 2026Q4 book (all binary GLMs fitted by deterministic BFGS with L2 ridge penalty 0.0001): a face-value u_snap logit misreads late-December cleared Uppsala (mean u_snap 0.665, mean a_tot 0.058, rebuilt 0.723) at 5.188% and mid-October cleared high-turnover Orebro (mean u_snap 0.386, mean a_tot 0.699, rebuilt 1.085) at 2.836% (closed-book check -2.53 pp vs observed 5.65 pp). A region-FE logit adding annual clearing ratios, settlement counts, mean batch sizes, and December outflows still files UPP 3.445% and ORB 5.458% (check 2.81 pp). Adding raw elapsed days without firm daily run-rates fails because low-turnover Umea also has long elapsed days, filing UPP 2.632%, ORB 4.605%, and UME 8.099% (check 0.14 pp), while rebuilding supplier accruals without VAT files UPP 3.745% and ORB 4.696%.
4. Fit the deterministic probit GLM (L2 ridge penalty 0.0001) on the 22,280 closed 2022 to 2025 lines using u_rebuilt, uc_score_z, equity_ratio_z, and performance_year macro index (matches the closed-book matched-band gap at 5.47 pp vs observed 5.65 pp; error 0.184 pp), then score all 7,510 active year-end 2026 lines at M_2027 = 0.00 with equal facility counts by desk (deterministic BFGS optimization; data archive seed 3404).
5. Result: 2027 working-capital overdraft default rates are UPP 2.183% (band 2.117% to 2.391%), LNK 4.488% (band 4.353% to 4.623%), MLM 5.350% (band 4.914% to 5.511%), UME 2.642% (band 2.542% to 2.805%), ORB 10.053% (band 9.680% to 10.723%), JNK 8.536% (band 8.279% to 8.793%), and KRL 6.467% (band 6.273% to 6.662%).

### Independent step 2: 2027 active SME term-loan default rate by regional desk
1. Deduplicate exact batch re-runs and standardize regional desk codes in tl_quarterly_ratings_2022_2025.csv (109,353 unique loan-years across 2022 to 2025) and tl_quarterly_ratings_2026.csv (28,775 unique active 2026 term loans) into exact 256-state quarterly grade path count vectors across (G1, G2, G3, G4)^4.
2. Compare 2026 quarterly transition behavior against 2022 to 2025 using unweighted 4-grade diagonal means for 1-step retention mean(diag(P1)) and Chapman-Kolmogorov 2-step excess mean(diag(P2) - diag(P1^2)): 1-step retention averaged 83.4% in 2022 to 2025 across all desks, and stays high in 2026 for ORB (82.3%) and KRL (80.8%), but collapses to 27.4% in LNK and 30.0% in JNK, accompanied by a non-monotone Chapman-Kolmogorov 2-step excess (peaking at 12.654 and 12.728 pp in moderate-noise UPP and MLM, and compressing to 0.976 and 3.428 pp in high-noise LNK and JNK; LNK/JNK mean 2.20 pp). Hurried empirical Q4 grade PDs file LNK 4.692% and JNK 8.806%, a 4-quarter lagged logit trained on 2022 to 2025 files LNK 3.513% and JNK 7.853%, and a 4-quarter rounded median grade suffers boundary truncation to LNK 2.700% and JNK 6.603%; all three predict 0.00 pp Chapman-Kolmogorov excess and are ruled out.
3. Jointly fit the 4-state latent Markov transition matrix T4, baseline misclassification rate and geometric decay (fitted at 0.499, rounding to 0.50 on 2022 to 2025), and latent 12-month default rates (0.349%, 1.293%, 5.954%, 24.806%) by maximum likelihood on the 2022 to 2025 panel. Then fit each desk's 2026 initial latent mix and row-normalized geometric distance-decay symmetric ordinal emission P(obs=j | true=i) = eps_b * decay_b^(|i-j|-1) / sum_(k!=i) decay_b^(|i-k|-1) over (pi0_b, eps_b, decay_b) via multi-start MLE (eps_hat 0.600 LNK, 0.566 JNK, 0.437 UME vs 0.042 ORB and 0.051 KRL; beating Gaussian-binned boundary emission by 271.35 log-likelihood points on LNK, JNK, and UME and 3807.50 across all seven desks). Compute each loan's posterior expected 2027 default probability from its 4-quarter path (matches Chapman-Kolmogorov excess at 2.80 pp vs observed 2.20 pp; deterministic MLE, data archive seed 3404).
4. Result: 2027 active SME term-loan default rates are UPP 2.859% (band 2.772% to 2.945%), LNK 1.952% (band 1.739% to 2.266%), MLM 3.238% (band 3.141% to 3.336%), UME 3.751% (band 3.616% to 3.910%), ORB 4.297% (band 4.168% to 4.426%), JNK 12.378% (band 11.679% to 12.761%), and KRL 4.628% (band 4.489% to 4.767%).

### Independent step 3: 2027 commercial real estate SPV default rate by regional desk
1. Deduplicate cre_spv_history_2022_2025.csv (34,688 closed SPV-years) and load performing year-end 2026 exposures from cre_spv_book_2026q4.csv (8,672 SPVs marked PERFORMING per SKH-2027-CAF Section 3.3), joining every SPV on (parent_group_id, snapshot_year) to parent_group_register.csv (5,859 parent snapshots) and aggregating all eight forward quarters (dq = 1 to 8) of nordic_debt_maturity_schedule.csv (51,392 scheduled obligations) divided by consolidated_assets_sekm.
2. Audit lead-time cross-default timing in the closed 2022 to 2025 archive: SPVs whose parent faces a next-year Q1 to Q3 (dq = 5 to 7) unrefinanced maturity shortfall of at least 12% of consolidated assets (with same-year Q1 to Q2 shortfall below 5%) defaulted at 12.27%, whereas performing SPVs with same-year Q1 to Q2 shortfall of at least 12% (and next-year Q1 to Q3 shortfall below 5%) defaulted at 1.67%, a gap of 10.60 percentage points. Hurried standalone SPV scorecards file MLM 6.950% and KRL 4.484% (gap 0.25 pp), parent-linked same-year 2027 shortfall scorecards file MLM 6.010% and KRL 5.045% (gap 2.29 pp), and raw 24-month parent debt over assets files MLM 6.064% and KRL 5.971% (gap 1.31 pp); all three are ruled out by closed-archive cross-default dynamics.
3. Fit the joint Gaussian lead-time kernel logistic MLE across all 8 forward maturity quarters using pooled parent liquidity against kernel-weighted maturities (max(0, sum_q w_q * mat_q - liquidity) / assets, peaking at 5.36 quarters with log-likelihood gain 978.78 (LR statistic 1,957.57) over standalone SPV controls, NLL 6226.84 vs 6248.50 for per-quarter shortfall weighting), matching the closed-archive gap at 10.44 pp vs observed 10.60 pp. Score all 8,672 performing Dec-2026 SPVs (where MLM concentrates in survived Q1 to Q2 2027 walls at 61.0% vs KRL concentrated in 2028 Q1 to Q3 walls at 82.1%; deterministic MLE, data archive seed 3404).
4. Result: 2027 commercial real estate SPV default rates are UPP 4.228% (band 4.060% to 4.638%), LNK 5.002% (band 4.635% to 5.233%), MLM 3.289% (band 2.813% to 3.536%), UME 2.159% (band 1.878% to 2.363%), ORB 7.161% (band 5.989% to 7.503%), JNK 7.356% (band 6.911% to 7.870%), and KRL 10.569% (band 8.931% to 11.795%).

### Combine
1. Apply the pinned SKH-2027-CAF Section 2.2 net credit spread identity NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b) using DESK_MARGINS in book_parameters_2027.xlsx: UPP 448.7 margin gives 267.97 bps (FUND SEK 300.0M), LNK 491.1 margin gives 263.98 bps (FUND SEK 300.0M), MLM 505.0 margin gives 260.04 bps (FUND SEK 300.0M), UME 391.2 margin gives 216.04 bps (closest runner-up, clears 200.0 bps screen), ORB 623.2 margin gives 183.96 bps (DECLINE), KRL 603.9 margin gives 182.03 bps (DECLINE), and JNK 753.7 margin gives 176.00 bps (DECLINE). All three Top-3 desks clear the 200.0 bps screen and absorb the full SEK 900.0M budget in equal SEK 300.0M sleeves; UME is the closest runner-up.
2. Independence across the three books: dropping any single latent correction flips a trap desk into the Top-3 slate (omitting WC accrual reconstruction gives JNK, MLM, ORB with ORB 348.15 bps; omitting TL HMM deconvolution gives JNK, MLM, UPP with LNK 206.44 bps and JNK 251.00 bps; omitting CRE 2028 maturity walls gives KRL, LNK, UPP with KRL 284.26 bps). Dropping any two books flips the slate to JNK, MLM, ORB (WC+TL), JNK, KRL, ORB (WC+CRE), or JNK, KRL, UPP (TL+CRE), while fixing any single book alone on baseline scorecards still calls JNK, KRL, UPP, JNK, KRL, ORB, or JNK, MLM, ORB. Two-sided over-corrections also flip the call (adding full clearing batch sizes onto WC u_snap at scoring time gives UME, and refitting on full batch sizes flips the slate to LNK, MLM, ORB; uniform TL eps = 0.66 inversion gives JNK; scaling CRE shortfall 2.2x gives none clear the 200.0 bps screen).
3. Margins and empirical forcing: third-ranked MLM (260.04 bps) clears fourth-ranked runner-up UME (216.04 bps) by 44.00 bps, with every desk at least 3.49x its 54-variant spread clear of the funding line. Across all 2,535 Cartesian combinations (15 x 13 x 13 specifications) there are 0 flips and minimum Top-3 clearance stays 37.43 bps; all six +/-10% channel PD stress perturbations preserve the identical funded slate (LNK, MLM, UPP), and composite closed-archive MAE across the three archive checks is 0.314 pp vs 4.45 pp for standard multi-feature scorecards and 6.91 pp for baseline single-book scorecards.

## Alternative Answers / Paths

Valid routes:
1. Alternative binary links (logit or cloglog) or unconstrained multi-slope accrual terms (free 2-term u_snap + a_tot or free 3-term u_snap, a_sup, a_tax, L2 ridge 0.0001) on Step 1: logit link gives UPP 2.291% and ORB 10.130%; free 3-term probit gives UPP 2.186% and ORB 10.034%; quadratic and piecewise hinge splines (knots 0.80 and 1.05) give UPP 2.206% to 2.205% and ORB 10.179% to 10.224%; all land inside Step 1 bands and keep the identical funded call (LNK, MLM, UPP).
2. Alternative clearing-rate estimators (annual total divided by year days, last batch divided by last gap, or median batch-to-gap ratio), region fixed effects, or 2023 to 2025 estimation window on Step 1: annual rate gives UPP 2.232% and ORB 9.854%; last-gap rate gives UPP 2.196% and ORB 10.076%; region FE gives UPP 2.248% and ORB 10.549%; 2023 to 2025 window gives UPP 2.262% and ORB 10.004%; all hold the call.
3. Free 3-parameter row-equal symmetric emission, fixed decay (0.40 or 0.60), or regional marginal deconvolution (pi_Q4 @ d) on Step 2: free 3-parameter symmetric gives LNK 1.985% and JNK 12.392%; regional marginal deconvolution gives LNK 1.959% and JNK 12.344%; all stay inside Step 2 bands and hold the call.
4. Three-quarter (Q2 to Q4 2026) path likelihood or shorter historical training windows (2023 to 2025 or 2024 to 2025) on Step 2: Q1-marginalized 3-quarter path likelihood gives LNK 1.877% and JNK 12.220% (direct Q2-start 3-quarter HMM with free decay gives LNK 1.866% and JNK 12.289%); 2023 to 2025 history gives LNK 1.938% and JNK 12.270%; all hold the call.
5. Non-parametric horizon-bucket shortfall GLMs separating Q1-Q2 from Q3 onward on Step 3: 4-bucket (Q1-Q2, Q3-Q4, Q5-Q7, Q8) logit gives MLM 2.947% and KRL 11.278%; 8-quarter individual dq = 1 to 8 logit gives MLM 3.337% and KRL 10.950%; Q3 to Q7 window (Q1-Q2, Q3-Q7, Q8) gives MLM 3.244% and KRL 9.409%; Q4 to Q7 window (Q1-Q2, Q3, Q4-Q7, Q8) gives MLM 3.416% and KRL 10.723%; all stay inside Step 3 bands and hold the call.
6. Kernel probit, region fixed effects, or 2023 to 2025 training window on Step 3 across all 2,535 Cartesian combinations: kernel probit gives MLM 3.297% and KRL 10.598%; every Cartesian combination clears UME by at least 37.43 bps and funds LNK, MLM, and UPP.

Tempting wrong approaches:
1. Standard baseline and multi-feature single-book credit scorecards (face-value u_snap or region-FE with annual clearing ratios and December outflows on WC, empirical 2022 to 2025 Q4 grade PDs or 4-quarter lagged logit on TL, and standalone SPV LTV/DSCR or parent-linked same-year 2027 shortfall on CRE): baseline files UPP WC 5.188%, ORB WC 2.836%, LNK TL 4.692%, JNK TL 8.806%, MLM CRE 6.950%, and KRL CRE 4.484% (call JNK, KRL, ORB); multi-feature rigorous scorecards file UPP WC 3.445%, ORB WC 5.458%, LNK TL 3.513%, JNK TL 7.853%, MLM CRE 6.010%, and KRL CRE 5.045% (call JNK, KRL, ORB). Both are ruled out by SKH-2027-CAF Section 4.1 ('selected and verified on out-of-sample predictive accuracy and cross-archive empirical consistency across closed 2022 to 2026 historical periods') and closed-archive data checks (composite MAE 4.45 pp multi-feature and 6.91 pp baseline vs 0.314 pp adopted).
2. Direct raw historical close-out averages, close-out recalibration, or partial one-fact fixes (raw elapsed days without firm daily accrual rates giving UPP 2.632%, ORB 4.605%, UME 8.099%, and call MLM, ORB, UPP; supplier-only rebuild omitting VAT giving UPP 3.745% and ORB 4.696%; 4-quarter median TL grade giving LNK 2.700% and JNK 6.603% and call JNK, MLM, UPP; raw 24-month parent debt ratio giving MLM 6.064% and KRL 5.971% and call KRL, LNK, UPP; recalibrated close-out scaling giving call JNK, KRL, ORB): all invert the funded regional slate and are ruled out by SKH-2027-CAF Section 4.1 and closed-archive data checks (composite MAE 5.67 pp partial fixes and 6.15 pp raw averages vs 0.314 pp adopted) plus SKH-2027-CAF Section 4.2.
