## Final Recommendation

Lock in **FCR_50MW** (50 MW) for IberRed Grid Storage and Balancing S.A.'s 2028/29 Meseta Norte fast-reserve obligation, paired with **VPP_30MW** virtual power plant accreditation and the **MID** merchant opportunity shadow band (**`FCR_50MW|VPP_30MW|MID`**).

Under Schedule IR-BAL-2028 Section 3.1, FCR_50MW achieves the lowest expected annual net reserve cost across the seven contractual 10 MW blocks at **EUR 12.9162 million/yr** (continuous optimum 49.035 MW; grid-scale BESS lock-up 18.6106 MW after 31.3894 MW of accredited VPP cover). It saves **EUR 0.7082 million/yr** (EUR 708.2 k/yr) against runner-up FCR_40MW (EUR 13.6244 million/yr) and EUR 0.9079 million/yr against third-place FCR_60MW (EUR 13.8241 million/yr). Alternative asynchronous covariation, stochastic-volatility jump deconvolution, and bipartite record-linkage estimators all support the same `FCR_50MW|VPP_30MW|MID` schedule.

## Supplementary Questions

**1. Optimal 2028/29 fast-reserve block, VPP accreditation tier, and annual cost curve.**
Locking `FCR_50MW|VPP_30MW|MID` requires 18.6106 MW of dedicated BESS capacity and incurs EUR 3.4871 million in merchant opportunity cost, EUR 1.0737 million in convex BESS lock-up congestion, and EUR 8.3554 million in expected unserved contingency penalties (total EUR 12.9162 million/yr). Full discrete block ranking across Schedule IR-BAL-2028:
- **FCR_50MW (Rank 1, Selected):** EUR 12.9162 million/yr (BESS lock-up 18.6106 MW).
- **FCR_40MW (Rank 2, Runner-Up):** EUR 13.6244 million/yr (+EUR 0.7082 million/yr; shortfall penalty rises to EUR 11.7812 million).
- **FCR_60MW (Rank 3):** EUR 13.8241 million/yr (BESS lock-up 28.6106 MW; congestion jumps to EUR 2.5376 million).
- **FCR_70MW (Rank 4):** EUR 16.0585 million/yr.
- **FCR_30MW (Rank 5):** EUR 16.6116 million/yr.
- **FCR_80MW (Rank 6):** EUR 19.4140 million/yr.
- **FCR_20MW (Rank 7):** EUR 23.4224 million/yr.

**2. What drives the merchant opportunity cost rate (`c_opp`)?**
Instantaneous negative coupling between asynchronous wind-farm SCADA output and MIBEL imbalance clearing prices over the 432.0 active high-wind hours yields continuous-time covariation **Sigma_WP = -113.5570 MW * EUR/MWh per hr** (magnitude **113.5570**, wind quadratic variation 98.7837 MW^2/hr, hedge ratio **beta_imb = 1.1496 EUR/MWh per MW**). Applying Schedule Section 2.1's 1.65 multiplier produces **c_opp = EUR 187.3690 k/MW-yr**, placing IberRed squarely inside the **MID** band (155.0 to 245.0 EUR k/MW-yr). Regular-grid resampling severely understates this foregone spread due to asynchronous clock attenuation at short grids (30s forward-fill collapses to -36.8653; 30s linear interpolation collapses to -34.4053) and sub-hourly mean reversion plus opposite-signed diurnal drift at coarse bars (15m bars -65.8329; 60m bars flips positive to +43.1060).

**3. What drives contingency jump risk (`sigma_jump`)?**
Total realized 10-minute REE Area Control Error variation over calendar 2027 (52,560 intervals, 8,760 hours) is 39,196,799.66 MW^2/yr (4474.5205 MW^2/hr). Smooth synoptic Atlantic weather fronts generate time-varying continuous ramp diffusion (**IV_hr = 2768.1940 MW^2/hr**, 24,249,379.76 MW^2/yr), while discrete storm-coupled contingency trips carry posterior expected jump variance **JV_hr = 1721.1696 MW^2/hr** (15,077,446.06 MW^2/yr, **38.47%** of total ACE variance). Because `JV_hr` aggregates posterior expected squared jumps `E[J^2 | r]` and `IV_hr` aggregates kernel-smoothed diffusion variance `sigma_t^2`, their sum (4489.3637 MW^2/hr) sits +0.33% above realized `RV_hr` (4474.5205 MW^2/hr), whereas the exact additive difference `RV - IV` yields 1706.3265 MW^2/hr and `sigma_jump = 28.9783 MW`. Scaling by Schedule Section 2.2's 17,800 divisor yields **sigma_jump = 29.1041 MW**. Because storm-coupled trips scale with elevated synoptic volatility, fixed thresholds over-count continuous wind fronts (37.8501 MW), while rolling 3-sigma Z-scores miss submerged trips (15.9783 MW) and leave heavy non-Gaussian excess kurtosis (0.3889) in the unflagged series.

**4. What drives distributed VPP firm storage yield (`beta_DR` and `R_vpp`)?**
Across the 480 anonymized Meseta Norte substations (2,400 active premises), GDPR UUID stripping leaves three noisy premise linkage keys whose discrepancy standard deviations (recovered without an audit sample at 2.7381 MWh/yr, 2.3637 kW, and 2.1069 kW) induce an irreducible **26.16%** mismatch rate (0.2616) even under optimal 1-to-1 Hungarian assignment. Accounting for exact within-block permutation posteriors while sweeping out substation fixed effects yields **beta_DR = 0.298947 kW/kWh**, accrediting **R_vpp = 31.3894 MW** over the 105.0 MWh VPP fleet — squarely inside **VPP_30MW** (25.0 to 35.0 MW). Hard 1-to-1 matching attenuates the slope to 0.197807 kW/kWh (refuted at t = 14.87 on peer-leakage testing), whereas substation-mean between-block OLS inflates it to 0.441696 kW/kWh via substation baseline confounding.

**5. Telemetry conformation accounting and deliverables.**
Running the sealed production conformation rules (`SEAL-IBERRED-MESETA-2028-03-10`, 6 of 6 structural checks passing) conformed wind SCADA (50,002 raw to 45,417; 3,769 duplicates, 816 quarantined, 8,245 kW-to-MW conversions, 98 autumn folds), MIBEL price ticks (43,300 to 39,133; 3,460 duplicates, 707 quarantined, 7,773 cEUR-to-EUR conversions, 91 folds), REE 10-min ACE (55,457 to 52,560 continuous UTC ticks; 2,057 duplicates, 840 quarantined, 7,964 kW conversions, 6 October fold alignments), DSO peak-shaving ledger (2,599 to 2,400; 142 duplicates, 57 quarantined, 650 W-to-kW conversions), and OEM battery registry (3,089 to 2,400; 480 parent `SUBSTATION_SUMMARY` roll-ups pruned, 155 duplicates, 54 retired/diagnostic quarantined, 370 Wh-to-kWh conversions). Four out-of-scope archives (Portugal REN imbalance, Ebro sister BESS benchmark, Pyrenees snowpack, Madrid municipal tariffs) were excluded per Schedule Section 1.1. Deliverables: `iberred_2028_reserve_dial.csv`, formula-driven 8-sheet `iberred_2028_reserve_model.xlsx` opening on `00_Reserve_Dial`, and upgraded production `iberred_telemetry_conformation_etl.py` v3.0.0 (`--input <archive_or_zip> --check` passing).

## Step-by-Step

### Independent step 1: Asynchronous wind-price covariation and merchant opportunity cost

1. Conform `wind_scada_async_events_2027.jsonl` and `mibel_imbalance_price_ticks_2027.csv` under watermark seal `SEAL-IBERRED-MESETA-2028-03-10` (highest export batch revision, active statuses only, kW to MW and cEUR/MWh to EUR/MWh scaling, mixed ISO and Spanish local dates aligned to UTC including October autumn DST folds) to obtain 45,417 wind SCADA packets and 39,133 MIBEL imbalance price ticks across the 36 active 12-hour sessions (432.0 operating hours). Exclude `portugal_ren_imbalance_archive_2027.csv` per Schedule Section 1.1.
2. Diagnose regular-grid resampling across 10s to 3,600s grids: 30s ASOF forward-fill yields -36.8653, 30s linear interpolation yields -34.4053, 15-minute bars yield -65.8329, and 60-minute bars reverse sign to +43.1060. Under deterministic 50% random tick thinning (NumPy PCG64 seed 20280315), 30s forward-fill collapses further by 43.44%, proving asynchronous Epps attenuation at fine grids and OU mean reversion plus opposite-signed diurnal drift at coarse bars.
3. Compute the exact continuous-time Hayashi-Yoshida overlapping-interval covariation across all 36 sessions directly on the irregular UTC arrival clocks without regular resampling, summing every product `dW_i * dP_j` whose arrival intervals overlap and dividing by 432.0 operating hours.
4. Verify clock-frequency invariance via 50% random tick thinning (NumPy PCG64 seed 20280315; -105.3944, drift 7.19%) and cross-check against five independent asynchronous estimators (high-pass Malliavin-Mancino M=75 at -117.3653, M=60 at -117.9795, refresh-time realized kernel at -110.7372, detrended 10s multi-lag at -103.9376, and 75%-subsampled HY using seed 20280315 at -110.5579).
5. Convert to the Schedule Section 2.1 annualized opportunity shadow rate `c_opp = 1.65 * (-Sigma_WP)` and classify against inclusive lower bounds 155.0 and 245.0 EUR k/MW-yr.

Result: `|Sigma_WP| = 113.5570 MW * EUR/MWh per hr` (signed `-113.5570`), `beta_imb = 1.1496 EUR/MWh per MW`, `c_opp = EUR 187.3690 k/MW-yr` (**MID** band).

### Independent step 2: Smooth stochastic-volatility ACE jump deconvolution

1. Conform `ree_ace_10min_telemetry_2027.csv` under watermark seal `SEAL-IBERRED-MESETA-2028-03-10` (quarantining 840 diagnostic/loopback/retracted rows, superseding 2,057 batch revisions, scaling 7,964 kW records to MW, and aligning all 6 October 31 Madrid DST fold intervals) to construct the gap-free 52,560-interval calendar-2027 UTC spine (8,760.0 hours; total realized squared ACE variation 39,196,799.66 MW^2/yr, 4474.5205 MW^2/hr).
2. Inspect local volatility and residual normality: rolling local scale spans calm to storm weather fronts smoothly with no discrete regime gap, while standardized ACE returns surviving a rolling 16h 3-sigma Z-score cut still exhibit excess kurtosis 0.3889, proving discrete contingency trips remain submerged below standard 3-sigma alarm cuts and scale proportionally with local synoptic wind volatility.
3. Fit the nonparametric smooth Gaussian-kernel joint stochastic-volatility-with-jumps (SVJ) EM deconvolution: Gaussian kernel bandwidth 32 ticks (5.3 h), 8 volatility-octile jump probabilities `p_t`, and a symmetric bimodal jump-magnitude likelihood whose jump scale is proportional to local synoptic volatility `sigma_t` (`r_t = r_diff,t + J_t` with `r_diff,t ~ N(0, sigma_t^2)` and conditional jump magnitude proportional to `sigma_t`). At each M-step, update local diffusion variance `sigma_t^2` by Gaussian-kernel smoothing of the posterior expected squared diffusion component `E[r_diff,t^2 | r_t]`, and aggregate `IV_ann = sum(sigma_t^2)` alongside posterior expected discrete jump variance `JV_ann = sum(E[J_t^2 | r_t])` (with `IV_hr + JV_hr = 4489.3637 MW^2/hr`, +0.33% vs `RV_hr`).
4. Confirm stability across five alternative non-threshold deconvolution estimators: Gaussian-kernel RV-minus-IV (28.9783 MW, 0.43% in `sigma_jump` and 0.86% in `JV` from posterior; `JV_hr = 1706.3265 MW^2/hr`), bidirectional-EWMA SVJ-EM (28.9719 MW), volatility-quartile stratified MAD SVJ-EM (30.0412 MW), volatility-quartile empirical characteristic function deconvolution (30.3878 MW), and stratified RMS SVJ-EM (29.4913 MW).
5. Apply Schedule Section 2.2 scaling `sigma_jump = sqrt(JV_ann / 17,800)` and compute hourly variance rates `JV_hr = JV_ann / 8,760` and `IV_hr = IV_ann / 8,760`.

Result: `JV_hr = 1721.1696 MW^2/hr` (15,077,446.06 MW^2/yr, 38.47% share), `IV_hr = 2768.1940 MW^2/hr` (24,249,379.76 MW^2/yr), and `sigma_jump = 29.1041 MW`.

### Independent step 3: GDPR-anonymized DSO-to-VPP bipartite record-linkage yield

1. Conform `dso_substation_dr_events_2027.csv` and nested `vpp_oem_battery_registry_2027.json` under watermark seal `SEAL-IBERRED-MESETA-2028-03-10` (pruning 480 parent `SUBSTATION_SUMMARY` roll-ups, quarantining 57 DSO and 54 OEM tombstones, superseding 142 DSO and 155 OEM revisions, and scaling W to kW and Wh to kWh) to recover exact block parity across all 480 substations (2,400 active DSO premises and 2,400 active OEM battery assets, block sizes 4, 5, and 6).
2. Recover the 3-key DSO-to-OEM premise discrepancy variance vector directly from the within-block pairwise squared distances via unsupervised bipartite-permutation EM over `S_m` (no audit subsample needed), converging to linkage discrepancy SDs 2.7381 MWh/yr, 2.3637 kW, and 2.1069 kW.
3. Compute each block's exact permanent posterior match matrix `P_b` over all `m!` permutations; evaluating the implied mismatch rate of optimal 1-to-1 Hungarian matching yields 26.16% (0.2616), and an added-variable peer-leakage regression of DSO response on `(P_b @ X_oem - X_hung)` rejects hard 1-to-1 matching at `t = 14.87`.
4. Estimate the within-substation marginal peak-shaving slope via exact Lahiri-Larsen fixed-effects regression of demeaned `Y_dso` on demeaned expected design `P_b @ X_oem` (sweeping out substation fixed effects that confound between-block OLS up to 0.441696 kW/kWh), and cross-check against Joint Bipartite EM MLE (0.291746), Block-Size-Stratified LL (0.300224), Chambers bias-corrected Hungarian FE (0.293333), Feasible-GLS LL (0.303403), and Seeded Gibbs LL (NumPy PCG64 seed 20280315; 0.298312).
5. Scale by Schedule Section 2.3's 105.0 MWh VPP fleet (`R_vpp = 105.0 * beta_DR`) and assign the inclusive lower-bound 10 MW tier.

Result: `beta_DR = 0.298947 kW/kWh`, `R_vpp = 31.3894 MW` (**VPP_30MW** tier), and `hung_mismatch = 0.2616` (26.16%).

### Combine

Substitute `c_opp = 187.3690` EUR k/MW-yr, `sigma_jump = 29.1041` MW, and `R_vpp = 31.3894` MW into Schedule IR-BAL-2028 Section 3.1's convex annual reserve cost objective `C(R) = [c_opp * R_bess(R) + 0.5 * 6.20 * R_bess(R)^2 + 1,600 * sigma_jump * exp(-R / sigma_jump)] / 1,000` with `R_bess(R) = max(0, R - R_vpp)`. Bounded continuous minimization returns `R* = 49.035 MW` (`R_bess = 17.645 MW`). Evaluating the seven contractual 10 MW blocks (20 to 80 MW) selects **FCR_50MW** at **EUR 12.9162 million/yr**, beating runner-up FCR_40MW (EUR 13.6244 million/yr) by **EUR 0.7082 million/yr**. Substituting any valid alternative estimator across the three stages keeps `R*` within [48.171, 51.535] MW and preserves the identical **`FCR_50MW|VPP_30MW|MID`** commitment.

## Alternative Answers / Paths

### Valid routes

- **High-Pass Malliavin-Mancino Fourier Covariation (M=75, k>=14):** yields `|Sigma_WP| = 117.3653`, `c_opp = EUR 193.6527 k/MW-yr` (MID band), keeping `FCR_50MW|VPP_30MW|MID` unchanged.
- **Refresh-Time Realized Kernel (Lag 0+1):** yields `|Sigma_WP| = 110.7372`, `c_opp = EUR 182.7164 k/MW-yr` (MID band), keeping `FCR_50MW|VPP_30MW|MID` unchanged.
- **Bidirectional-EWMA Smooth SVJ-EM Deconvolution:** yields `JV_hr = 1705.5698 MW^2/hr`, `sigma_jump = 28.9719 MW`, keeping `FCR_50MW|VPP_30MW|MID` unchanged.
- **Volatility-Quartile Stratified ECF Deconvolution:** yields `JV_hr = 1876.3552 MW^2/hr`, `sigma_jump = 30.3878 MW`, keeping `FCR_50MW|VPP_30MW|MID` unchanged.
- **Joint Bipartite-Permutation EM MLE:** yields `beta_DR = 0.291746 kW/kWh`, `R_vpp = 30.6333 MW` (VPP_30MW), keeping `FCR_50MW|VPP_30MW|MID` unchanged.
- **Chambers Analytical Bias-Corrected Hungarian FE:** yields `beta_DR = 0.293333 kW/kWh`, `R_vpp = 30.8000 MW` (VPP_30MW), keeping `FCR_50MW|VPP_30MW|MID` unchanged.

### Tempting wrong approaches

1. **Adopting the shipped v2.4 legacy staging outputs directly (30s ASOF forward-fill + static 2.4*MAD ACE tagger + greedy 1-to-1 block matcher):** produces `c_opp = EUR 60.8277 k/MW-yr` (LOW), `sigma_jump = 37.8501 MW`, and `R_vpp = 16.5941 MW` (from shipped ETL greedy within-FE slope 0.158039 kW/kWh; VPP_20MW), selecting the wrong commitment **`FCR_60MW|VPP_20MW|LOW`** (continuous optimum 59.86 MW). A direct data check rules it out on all three feeds: 50% random tick thinning collapses 30s forward-fill by 43.44%, the static 42.94 MW threshold conflates storm wind ramps with trips, and row-order greedy matching induces severe within-block attenuation.
2. **Textbook data-engineering replacements (30s linear interpolation + rolling 16h 3-sigma Z-score + optimal 1-to-1 Hungarian matching):** produces `c_opp = EUR 56.7688 k/MW-yr` (LOW), `sigma_jump = 15.9783 MW`, and `R_vpp = 20.7697 MW` (VPP_20MW), selecting the wrong commitment **`FCR_40MW|VPP_20MW|LOW`** (continuous optimum 37.03 MW). Three direct data checks rule it out: linear interpolation suffers the same asynchronous Epps collapse (standard practice requires overlapping-interval or spectral estimators on irregular ticks), surviving 3-sigma ACE residuals retain non-Gaussian excess kurtosis of 0.3889 from submerged storm trips, and the within-block peer-leakage test rejects hard 1-to-1 Hungarian matching at `t = 14.87`.
