## Tags

Domain: Banking, Credit & Financial Risk
Subdomain: Credit Scoring & PD Modeling
Analysis type: Forecasting & Predictive Modeling

## Final Recommendation

Fund Linkoping, Uppsala, and Malmo with equal sleeves from Svealand Kredit- och Handelsbank's 2027 SME credit-expansion budget under SKH-CRD-2027, keeping Umea as the nearest runner-up and declining Orebro, Karlstad, and Jonkoping rather than funding Orebro, Jonkoping, and Karlstad as standard single-book credit scorecards indicate. Working-capital expansion default rates separate lightly penetrated Uppsala at 2.669% from aggressively expanding Orebro at 8.339%. Deconvolved active SME term-loan default rates separate prime Linkoping at 1.952% from distressed Jonkoping at 12.378%. Parent-maturity-adjusted commercial real estate SPV default rates separate resilient Malmo at 3.289% from bond-wall-exposed Karlstad at 10.569%.

## Supplementary Questions

### regional_pd_and_spread_2027.csv
Seven-row regional forecast export listing each desk's 2027 12-month default rates by book, expected loss, risk-adjusted net credit spread, hurdle pass flag, funding decision, and SEK sleeve.

1. Projected 2027 12-month working-capital expansion default rate (%) by regional commercial desk:
a. UPP (Uppsala): 2.669% (admissible band 1.567% to 2.949%)
b. LNK (Linkoping): 6.200% (admissible band 5.452% to 6.599%)
c. MLM (Malmo): 5.401% (admissible band 5.052% to 5.771%)
d. UME (Umea): 3.025% (admissible band 2.754% to 3.267%)
e. ORB (Orebro): 8.339% (admissible band 7.423% to 8.854%)
f. JNK (Jonkoping): 10.385% (admissible band 8.751% to 11.103%)
g. KRL (Karlstad): 7.336% (admissible band 6.979% to 8.036%)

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
b. LNK (Linkoping): 5.002% (admissible band 4.616% to 5.330%)
c. MLM (Malmo): 3.289% (admissible band 2.783% to 3.688%)
d. UME (Umea): 2.159% (admissible band 1.839% to 2.558%)
e. ORB (Orebro): 7.161% (admissible band 5.978% to 7.554%)
f. JNK (Jonkoping): 7.356% (admissible band 6.911% to 7.870%)
g. KRL (Karlstad): 10.569% (admissible band 8.931% to 11.795%)

4. Combined 2027 risk-adjusted net credit spread (bps), 200.0 bps hurdle status, funding decision, and allocated SEK sleeve by regional commercial desk (ranked descending):
a. LNK (Linkoping): 268.51 bps (clears 200.0 bps hurdle; decision FUND; sleeve SEK 300.0M)
b. UPP (Uppsala): 267.73 bps (clears 200.0 bps hurdle; decision FUND; sleeve SEK 300.0M)
c. MLM (Malmo): 260.98 bps (clears 200.0 bps hurdle; decision FUND; sleeve SEK 300.0M)
d. UME (Umea): 216.13 bps (clears 200.0 bps hurdle; decision RUNNER_UP; sleeve SEK 0.0M)
e. ORB (Orebro): 190.54 bps (below 200.0 bps hurdle; decision DECLINE; sleeve SEK 0.0M)
f. KRL (Karlstad): 180.17 bps (below 200.0 bps hurdle; decision DECLINE; sleeve SEK 0.0M)
g. JNK (Jonkoping): 164.84 bps (below 200.0 bps hurdle; decision DECLINE; sleeve SEK 0.0M)

### svealand_sme_allocation_2027.xlsx
Eight-sheet calculation workbook opening on Allocation_Summary with live spread and sleeve formulas linked to three book-level analytical tabs, closed-archive falsification checks, the variant battery, rival route audits, and filing conventions.

### svealand_credit_committee_2027.pptx
Six-slide Credit Governance Board presentation opening on Slide 1 with the funding allocation call and regional spread chart, empirical evidence per book on Slides 2 to 4, sensitivity and consistency validation on Slide 5, and the regional decision schedule on Slide 6.

## Step-by-Step

### Independent step 1: 2027 working-capital expansion default rate by regional desk
1. Normalize mixed origination dates and regional aliases via REGIONAL_CROSSWALK in book_parameters_2027.xlsx and deduplicate exact batch lines in wc_origination_waves_2022_2026.csv per SKH-CRD-2027 Section 1.4, recovering 23,367 unique closed 2022 to 2026 performance_year originations (each annual expansion wave booked in Q4 of the preceding calendar year so all 12-month default windows close on or before 31 December 2026), reconciled to the 21 regional UC-tier cells in sme_deposit_universe_2022_2026.csv, 87,730 unbanked eligible SMEs in sme_unbanked_pool_2026q4.csv, WC_EXPANSION_PLAN_2027 (18,719 planned facilities), and annual macro indices in macro_credit_index_2022_2027.csv (2027 policy baseline 0.00).
2. Compute cumulative deposit-pool penetration q within every (region, UC tier) cell starting from pre_2022_banked_count plus prior 2022 to 2026 performance_year waves divided by eligible_sme_count. Across 2025 to 2026 performance years in UC tiers T1 and T2, empirical default rates are 6.95 pp higher in heavily penetrated cells than in lightly penetrated cells, proving strong finite-pool screening depletion orthogonal to region and tier fixed effects. Orebro's planned expansion drives overall pool penetration from 37.9% to 76.5% (7,390 planned facilities), whereas Uppsala remains lightly penetrated (21.4% to 29.4%).
3. Fit a deterministic BFGS probit GLM (archive seed 3404) on UC tier indicators, standardized UC score, equity ratio, annual macro index, and inverse-normal cumulative wave penetration Phi^-1(q), then integrate predicted default probabilities over each cell's 2027 forward penetration interval [q_end26, q_end27] via full-pool Gauss-Legendre quadrature across all unbanked rows in sme_unbanked_pool_2026q4.csv at the 0.00 macro baseline and weight by WC_EXPANSION_PLAN_2027 counts. Standard Basel IRB pooled scorecards (reflex) file Uppsala 3.910% and Orebro 3.459%, a region-FE plus per-region calendar-vintage scorecard (rigorous) files Uppsala 2.486% and Orebro 3.967%, and a wave-only penetration fit omitting pre-2022 legacy banked firms files Uppsala 5.589% and Orebro 7.339%; all three are ruled out by closed-archive diagnostic F1 (observed 6.95 pp vs golden 6.88 pp, error 0.071 pp, against reflex -0.46 pp, rigorous 3.36 pp, and wave-only 0.01 pp).
4. Result: Projected 2027 working-capital expansion default rates are UPP 2.669% (band 1.567% to 2.949%), LNK 6.200% (5.452% to 6.599%), MLM 5.401% (5.052% to 5.771%), UME 3.025% (2.754% to 3.267%), ORB 8.339% (7.423% to 8.854%), JNK 10.385% (8.751% to 11.103%), and KRL 7.336% (6.979% to 8.036%).

### Independent step 2: 2027 active SME term-loan default rate by regional desk
1. Map legacy regional codes via REGIONAL_CROSSWALK and deduplicate exact batch lines in tl_quarterly_ratings_2022_2025.csv and tl_quarterly_ratings_2026.csv per SKH-CRD-2027 Section 1.4, recovering 109,353 closed 2022 to 2025 loan-years with realized next-year default outcomes and 28,775 active 2026 SME term loans across quarterly grades G1 to G4.
2. Inspect 2026 quarterly grade transitions across desks: 1-step quarterly diagonal retention diag(P1) plunges from low-noise desks (ORB 82.3%, KRL 80.8%) to high-noise desks (LNK 27.4%, JNK 30.0%), while the Chapman-Kolmogorov excess 2-step diagonal return diag(P2 - P1^2) exhibits a non-monotone hump across noise regimes (5.976 pp at ORB and 6.428 pp at KRL, peaking at moderate-noise UPP 12.654 pp and MLM 12.728 pp, and compressing to 0.976 pp at LNK and 3.428 pp at JNK, averaging 2.20 pp, as extreme misclassification flattens P1), proving regionally diverging 2026 rating misclassification noise.
3. Fit a deterministic 4-state Hidden Markov Model via BFGS MLE (archive seed 3404): jointly estimate the surviving quarterly latent transition matrix T4 and latent 12-month grade default rates (0.349%, 1.293%, 5.954%, 24.806%) from the 2022 to 2025 labelled cohorts, then estimate each desk's 2026 latent state distribution and symmetric ordinal emission matrix from the 256 four-quarter path counts (fitted 2026 misclassification rates: LNK 0.5998, JNK 0.5660, UME 0.4369 vs ORB 0.0421, KRL 0.0506; symmetric emission beats Gaussian-binned emission by log-likelihood difference 271.35 across the three high-noise desks LNK, JNK, and UME, and 3807.50 across all seven desks). Applying 2022 to 2025 empirical Q4 grade PDs (reflex) overstates clean Linkoping at 4.692% and understates distressed Jonkoping at 8.806%; a 4-quarter lagged logit trained on 2022 to 2025 (rigorous) files Linkoping 3.513% and Jonkoping 7.853%; a 4-quarter rounded median grade shortcut files Linkoping 2.700% and Jonkoping 6.603%; all three predict 0.00 pp on F2 against observed 2.20 pp (HMM predicts 2.80 pp).
4. Result: Projected 2027 active SME term-loan default rates are UPP 2.859% (band 2.772% to 2.945%), LNK 1.952% (1.739% to 2.266%), MLM 3.238% (3.141% to 3.336%), UME 3.751% (3.616% to 3.910%), ORB 4.297% (4.168% to 4.426%), JNK 12.378% (11.679% to 12.761%), and KRL 4.628% (4.489% to 4.767%).

### Independent step 3: 2027 commercial real estate SPV default rate by regional desk
1. Map regional aliases and deduplicate cre_spv_history_2022_2025.csv into 34,688 closed 2022 to 2025 SPV-years and scope cre_spv_book_2026q4.csv strictly to performing year-end 2026 SPVs (8,672 exposures with performing_status = PERFORMING per SKH-CRD-2027 Section 3.3), joining consolidated assets and refinancing liquidity from parent_group_register.csv (5,883 parent-year snapshots) and summed quarterly maturities across forward quarters dq = 1 to 8 from nordic_debt_maturity_schedule.csv (51,637 entries).
2. Compare closed 2022 to 2025 SPV default realizations across parent maturity horizons: SPVs whose parent faces an unrefinanced next-year Q1 to Q3 maturity shortfall of at least 12% of consolidated assets with same-year Q1 to Q2 shortfall below 5% default at 12.27% versus only 1.67% for performing SPVs with same-year Q1 to Q2 shortfall of at least 12% and next-year Q1 to Q3 shortfall below 5% (a 10.60 pp gap), because pre-maturity refinancing failure peaks ahead of maturity while Q1 to Q2 walls on performing year-end books have already survived their cliff. On 31 December 2026, Karlstad carries 82.1% exposure to Q1 to Q3 2028 parent shortfalls versus 2.4% in Malmo (whose 61.0% wall sits in Q1 to Q2 2027).
3. Fit a deterministic joint Gaussian lead-time kernel logistic MLE (archive seed 3404) on SPV LTV, DSCR, own-SPV maturity indicator, and kernel-weighted parent refinancing shortfall applied to quarterly maturities before subtracting liquidity, max(0, sum_{q=1}^8 w(q) * mat_q - refinancing_liquidity) / consolidated_assets (unpenalized NLL 6226.84, beating per-quarter shortfall weighting sum_{q=1}^8 w(q) * max(0, mat_q - refinancing_liquidity) / consolidated_assets at NLL 6248.50, which yields MLM 3.537% and UME 2.437%, both inside Step 3 bands), then average predicted 2027 default probabilities across each desk's performing Dec-2026 SPVs. A standalone SPV LTV/DSCR scorecard (reflex) files Malmo 6.950% and Karlstad 4.484%, a parent-linked same-year 2027 shortfall scorecard (rigorous) files Malmo 6.010% and Karlstad 5.045%, and a raw 24-month parent debt-to-asset ratio shortcut files Malmo 6.064% and Karlstad 5.971%; all three are ruled out by closed-archive diagnostic F3 (observed 10.60 pp vs golden 10.45 pp, error 0.160 pp, against reflex 0.25 pp, rigorous 2.29 pp, and raw 24-month 1.31 pp).
4. Result: Projected 2027 commercial real estate SPV default rates are UPP 4.228% (band 4.060% to 4.638%), LNK 5.002% (4.616% to 5.330%), MLM 3.289% (2.783% to 3.688%), UME 2.159% (1.839% to 2.558%), ORB 7.161% (5.978% to 7.554%), JNK 7.356% (6.911% to 7.870%), and KRL 10.569% (8.931% to 11.795%).

### Combine
1. Apply the binding SKH-CRD-2027 Section 2.2 identity NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b) using APPROVED_2027 margins from book_parameters_2027.xlsx (superseding DRAFT_2026 and excluding branch_staffing_and_premises_2026.csv and retail_mortgage_arrears_benchmark_2026.xlsx per Sections 1.2 and 1.3): LNK 534.6 margin gives 268.51 bps (FUND SEK 300.0M), UPP 459.5 margin gives 267.73 bps (FUND SEK 300.0M), MLM 507.1 margin gives 260.98 bps (FUND SEK 300.0M), UME 400.0 margin gives 216.13 bps (nearest runner-up, clears 200.0 bps hurdle), ORB 590.8 margin gives 190.54 bps (DECLINE), KRL 621.8 margin gives 180.17 bps (DECLINE), and JNK 784.6 margin gives 164.84 bps (DECLINE), allocating SEK 900.0M total.
2. Step independence and two-sided verification: dropping Step 1 alone (pooled WC) flips Orebro into the funded slate (JNK, LNK, ORB, ORB 301.57 bps); dropping Step 2 alone (empirical Q4 TL) drops Linkoping and promotes Jonkoping (JNK, MLM, UPP, LNK 210.98 bps); dropping Step 3 alone (standalone SPV CRE) promotes Karlstad and drops Malmo (KRL, LNK, UPP, KRL 282.41 bps). Dropping any two steps or all three files wrong slates (reflex JNK, KRL, ORB, rigorous JNK, KRL, ORB), and over-correcting any single step also flips the call (Step 1 depletion slope scaled 3.5x gives MLM, UME, UPP; Step 2 uniform 0.66 misclassification inversion gives none clear the 200.0 bps hurdle; Step 3 shortfall slope scaled 2.2x gives none clear the 200.0 bps hurdle).
3. Margins and empirical forcing: third-ranked MLM (260.98 bps) clears fourth-ranked runner-up UME (216.13 bps) by 44.84 bps, with every desk sitting at least 2.60x its 52-variant spread clear of the line. Across all 2,197 Cartesian combinations (13 x 13 x 13 variants) there are 0 flips and minimum Top-3 clearance stays 31.97 bps; all six +/-10% channel PD perturbations preserve the identical funded slate (LNK, UPP, MLM), and composite closed-archive MAE across F1, F2, and F3 is 0.276 pp against 4.70 pp for rigorous standard scorecards and 6.66 pp for reflex scorecards.

## Alternative Answers / Paths

Valid routes:
1. Alternative binary links (logit or cloglog) or alternative penetration transforms (logit(q), piecewise hinge spline, quadratic q, or linear q) on Step 1: logit link gives UPP 2.622% and ORB 8.383%; piecewise spline gives UPP 2.683% and ORB 8.034%; linear q gives UPP 2.526% and ORB 8.615%; all land inside Step 1 bands and keep the identical funded call (LNK, MLM, UPP).
2. Firm-level penetration q_firm, region fixed effects, tier-specific depletion slopes, 4-node quadrature, or 2023 to 2026 estimation window on Step 1: region FE gives UPP 1.798% and ORB 7.661%; firm-level q gives UPP 2.660% and ORB 8.357%; 2023 to 2026 gives UPP 2.653% and ORB 8.313%; all hold the call.
3. Free 3-parameter row-equal symmetric emission, fixed decay (0.40 or 0.60), or regional marginal deconvolution (pi_Q4 @ d) on Step 2: free 3-parameter symmetric gives LNK 1.985% and JNK 12.392%; regional marginal deconvolution gives LNK 1.959% and JNK 12.344%; all stay inside Step 2 bands and hold the call.
4. Three-quarter (Q2 to Q4 2026) path likelihood or shorter historical training windows (2023 to 2025 or 2024 to 2025) on Step 2: 3-quarter posterior gives LNK 1.877% and JNK 12.220%; 2023 to 2025 history gives LNK 1.938% and JNK 12.270%; all hold the call.
5. Non-parametric horizon-bucket shortfall GLMs (4-bucket, 8-quarter, Q4 to Q7, Q3 to Q7, or quadratic bucket) or per-quarter shortfall kernel weighting on Step 3: 4-bucket logit gives MLM 2.947% and KRL 11.278%; 8-quarter logit gives MLM 3.337% and KRL 10.950%; per-quarter shortfall kernel gives MLM 3.537% and KRL 10.858%; all stay inside Step 3 bands and hold the call.
6. Kernel probit, region fixed effects, or 2023 to 2025 training window on Step 3 across all 2,197 Cartesian combinations: kernel probit gives MLM 3.297% and KRL 10.598%; every Cartesian combination clears UME by at least 31.97 bps and funds LNK, MLM, and UPP.

Tempting wrong approaches:
1. Standard IRB and rigorous single-book credit scorecards (pooled WC or region-FE plus per-region calendar vintage WC, empirical 2022 to 2025 Q4 grade PDs or 4-quarter lagged logit on TL, and standalone SPV LTV/DSCR or parent-linked same-year 2027 shortfall on CRE): reflex files ORB WC 3.459%, LNK TL 4.692%, JNK TL 8.806%, MLM CRE 6.950%, and KRL CRE 4.484% (call JNK, KRL, ORB); rigorous files ORB WC 3.967%, LNK TL 3.513%, JNK TL 7.853%, MLM CRE 6.010%, and KRL CRE 5.045% (call JNK, KRL, ORB). Both are ruled out by SKH-CRD-2027 Section 4.1 ('selected and verified on out-of-sample predictive accuracy and cross-archive empirical consistency across closed 2022 to 2026 historical periods') and closed-archive data checks F1, F2, and F3 (composite MAE 4.70 pp rigorous and 6.66 pp reflex vs 0.276 pp golden).
2. Direct raw historical close-out averages, close-out recalibration, or partial one-fact fixes (wave-only penetration omitting pre-2022 legacy banked firms giving ORB 7.339% and call JNK, LNK, MLM; 4-quarter median TL grade giving LNK 2.700% and JNK 6.603% and call JNK, MLM, UPP; raw 24-month parent debt ratio giving MLM 6.064% and KRL 5.971% and call KRL, LNK, UPP; calibrated close-out scaling giving call JNK, KRL, ORB): all invert the funded regional slate and are ruled out by SKH-CRD-2027 Section 4.1 and closed-archive data checks F1, F2, and F3 (composite MAE 6.15 pp one-fact and 4.76 pp direct vs 0.276 pp golden) plus SKH-CRD-2027 Section 4.2.
