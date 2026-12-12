# ag_task12: Laurentian Commercial Factoring Inc. FY2027/28 Portfolio Buyout Selection

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| CORE_DISC | top-k | 8.653 | 0.518 | 1.868 | 11.88 | -10.66 | S3 |
| INDL_CONF | top-k | 3.582 | 1.25 | 31.06 | 44.84 | 22.34 | S2 |
| PASS | top-k | 5 | 0 | 5 | 5 | 5 | forced |
| XBDR_EXPT | top-k | 4.804 | 1.16 | 18.72 | 32.75 | 11.56 | S1 |

| Run route | Call | CORE_DISC | INDL_CONF | PASS | XBDR_EXPT |
|---|---|---|---|---|---|
| cutoff | wrong | 8.512 | 38.3 | 5 | 25.65 |
| generous | wrong | -7.162 | 25.37 | 5 | 15.85 |
| hedge | wrong | -0.8131 | 24.23 | 5 | 15.58 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_CORE_DISC | Step1 | 40.29 | 40.07 to 40.49 | moves | - | - | lost |
| F1_INDL_CONF | Step1 | 65.18 | 64.51 to 65.71 | moves | - | - | lost |
| F1_XBDR_EXPT | Step1 | 49.71 | 49.06 to 50.15 | moves | - | - | lost |
| F2_CORE_DISC | Step2 | 6.987 | 6.96 to 7.001 | - | moves | - | lost |
| F2_INDL_CONF | Step2 | 33.76 | 33.68 to 34.01 | - | moves | - | lost |
| F2_XBDR_EXPT | Step2 | 17.67 | 17.65 to 17.68 | - | moves | - | lost |
| F3_CORE_DISC | Step3 | 21.25 | 21.1 to 21.72 | - | - | moves | lost |
| F3_INDL_CONF | Step3 | 24.03 | 23.79 to 24.78 | - | - | moves | lost |
| F3_XBDR_EXPT | Step3 | 23.63 | 23.4 to 24.5 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 25.0 |
| Step2 | S2 | 25.0 |
| Step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 18 |

CORE PASS level 5  ag_task12
```

Unobserved part: The FY2027/28 (1 July 2027 to 30 June 2028) net risk-adjusted economic contribution (CAD M) of three commercial trade-receivables portfolio buyout structures (Core Invoice Discounting `CORE_DISC`, Cross-Border Export Factoring `XBDR_EXPT`, Industrial Supply-Chain Confirming `INDL_CONF`) against Laurentian's CAD 5.00M hurdle (`Pass`). No archive file observes FY2027/28 usable facility headroom under planned import letters of credit (Step 1), FY2027/28 average funded receivables EAD after each buyout's billing-lot restructuring (Step 2), or FY2027/28 quarterly stop-loss tranche loss distributions at contractual tranche block sizes `m_s = 120, 180, 160` obligors (Step 3).

Instruments: Three disjoint operational archive pairs each observe one partial footprint: (1) `facility_daily_balances.csv` (27,000 facility-business-day rows across 18 facilities, May 2021 to Apr 2027) logs daily drawn balances and credit limits without flagging LC ceiling hits, while `import_lc_schedules.csv` logs off-balance-sheet documentary LC contracts by issue and expiry date; read raw (ignoring LC lockup, `phi = 0`), Step 1 fee revenue prints CAD 43.684M (`CORE_DISC`), CAD 63.327M (`XBDR_EXPT`), CAD 78.439M (`INDL_CONF`), flipping the call to `XBDR_EXPT` (CAD 18.419M vs CAD 12.045M). (2) `monthly_funded_balances.csv` (1,728 program-months across 24 historical programs) records monthly funded EAD and daily throughput without billing-lot granularity (mean within-program `r(EAD, V) = 0.939 to 0.963`), while `shipment_lot_billings.csv` (36,000+ discrete billing-lot records) carries lane IDs and lot face values; read raw via DSO/throughput scaling, Step 2 carry prints CAD 11.979M (`CORE_DISC`), CAD 14.377M (`XBDR_EXPT`), CAD 16.738M (`INDL_CONF`), flipping the call to `INDL_CONF` (CAD 20.608M vs CAD 3.661M). (3) `obligor_loss_records.csv` (33,120 obligor-quarter rows across 2,400 small underwriting pool-quarters per sector of sizes `v in {2, 3, 4, 6, 8}`) records point-support and small-pool loss rates; read raw at obligor grain (`v = 1`), Step 3 retained ECL collapses to CAD 16.425M, CAD 12.599M, CAD 13.060M (`XBDR_EXPT` wins at CAD 15.840M), while naive i.i.d. CLT rescaling (`Var/m`) inflates retained ECL to CAD 26.437M, CAD 26.627M, CAD 26.838M (`Pass` wins at CAD 5.00M vs `CORE_DISC` CAD 3.468M).

Referee: No referee slice observes any target quantity or structural parameter; forcing rests on three native-unit archive falsification checks (composite error `0.0819` golden vs `0.363` pooled-all-steps `4.4x`, `0.433` rigorous `5.3x`, `0.616` reflex `7.5x`, `0.958` unrescaled-pure-lot `11.7x`). Individually: F1 (top-quartile active-LC P97 utilization MAE across sectors) golden `0.0328` vs `0.3069` raw headroom (`9.4x`), `0.1242` 1-to-1 LC subtraction (`3.8x`), `0.2013` pooled frontier (`6.1x`); F2 (out-of-regime post-ERP-migration relative EAD MAE on programs 6 and 7 after month 36) golden `0.0236` vs `0.2445` DSO throughput (`10.3x`), `0.1291` pooled `c0,c1` (`5.5x`), `0.6507` pure 1x lot (`27.5x`); F3 (held-out `v=8` pool block-SD MAE trained strictly on `v <= 6`) golden `0.00255` vs `0.00645` i.i.d. CLT (`2.5x`), `0.01826` unrescaled pool (`7.2x`), `0.00323` pooled VC (`1.3x`).

Strongest standard route: A rigorous commercial banking analyst who applies standard 1-to-1 banking LC subtraction (`phi = 1.00`, Step 1: CAD 30.981M, 56.148M, 69.701M), fits a program-fixed-effects throughput-and-DSO panel regression on `monthly_funded_balances.csv` (Step 2: CAD 11.806M, 14.361M, 16.727M), and rescales obligor loss variance to `m_s` via i.i.d. CLT (Step 3: CAD 26.437M, 26.627M, 26.838M) selects `Industrial Supply-Chain Confirming` (CAD 22.336M) over `Cross-Border Export Factoring` (CAD 11.560M) and rejects `Core Invoice Discounting` (-CAD 10.662M), earning 10/100 on v6. Refuted on every step by `import_lc_schedules.csv` + `facility_daily_balances.csv` (F1), `shipment_lot_billings.csv` post-migration episodes (F2), and `obligor_loss_records.csv` multi-support variance scaling (F3).

Said out loud: S1 ("Scheduled seasonal import letters of credit in the trade-finance commitment register ring-fence revolving factoring facility headroom at sector-specific capacity lock rates") still leaves 4 dependent steps (reconstruct daily concurrent active LC balance from contract intervals, join to daily credit limits, fit sector-specific upper-envelope frontier regressions to recover both `alpha_s` and `phi_s`, integrate monthly capped deployable fee revenue across FY2027/28); the 1-step post-hint shortcut (`phi = 1.0`) misses the call (`XBDR_EXPT` wins) and keeps 0% of Step 1. S2 ("Funded receivables EAD stock scales with discrete shipment billing-lot size and active trade lanes from the shipment billing log rather than proportionally with factored invoice throughput") still leaves 4 dependent steps (aggregate discrete lot billings to monthly active lanes and mean lot size per program, verify accounting identity against monthly volume, fit sector-specific two-component cycle-stock plus clearing-float models, project FY2027/28 EAD and carry); the 1-step post-hint shortcut (pure 1-lot cycle stock `c0=1, c1=0`) misses the call (`INDL_CONF` wins) and keeps 0% of Step 2. S3 ("Stop-loss credit insurance attaches on aggregated quarterly obligor-pool tranches whose block variance obeys a sector-specific systematic-plus-idiosyncratic dispersion law rather than obligor-grain or i.i.d. CLT scaling") still leaves 4 dependent steps (group obligor-quarters into underwriting pool-quarters by sector, decompose between-pool systematic variance `tau_s^2` and within-pool idiosyncratic variance `se_s^2`, rescale block SD to `m_s`, integrate concave `E[min(L, D)]`); the 1-step post-hint shortcut (pooled global `tau, se`) keeps only 33% of Step 3 (fails 2 of 3 sectors).

Worth: S1 worth CAD 13.615M on `XBDR_EXPT` (11.8x Cartesian half-spread CAD 1.16M; F1 bands `+/- 0.37%` to `+/- 0.95%`, 3% floor binds); S2 worth CAD 17.026M on `INDL_CONF` (13.7x Cartesian half-spread CAD 1.25M; F2 bands `+/- 0.09%` to `+/- 0.57%`, 3% floor binds); S3 worth CAD 5.185M on `CORE_DISC` (10.0x Cartesian half-spread CAD 0.518M; F3 bands `+/- 1.71%` to `+/- 2.89%`, 3% floor binds). Overall clearance CAD 3.653M (`CORE_DISC` CAD 8.653M vs `Pass` CAD 5.000M, `XBDR_EXPT` CAD 4.804M, `INDL_CONF` CAD 3.582M) is 2.93x worst-case Cartesian half-spread (CAD 1.247M) across 0/640 flips and 5/5 multi-seed PASS.

Regimes: Second stump structure across three disjoint axes (`what`, `against`, `unit`): S1 opens `XBDR_EXPT` via opposing cross-collateralized (`phi = 0.36`) vs FX-haircut (`phi = 1.48`) and milestone (`phi = 1.32`) lock ratios; S2 opens `INDL_CONF` via opposing FY2027/28 lot fragmentation (`CORE_DISC`, `-52%` lot size) vs milestone lot consolidation (`INDL_CONF`, `+177%` lot size); S3 opens `CORE_DISC` via opposing regional-wholesale systematic dispersion (`tau = 0.0365`) vs lower-correlation export/confirming books (`tau = 0.0195 / 0.0200`) under concave stop-loss deductibles.

Sharp: (1) Attractive wrong routes: OLS mean utilization slope on `CORE_DISC` is positive (`+0.171`), reassuring raw headroom; within-program `r(EAD, V)` is `0.939 to 0.963`, reassuring DSO/throughput GLM; i.i.d. CLT is textbook credit-portfolio diversification. (2) Identifying commitment: S1 commits to sector-specific upper-envelope capacity frontier; S2 commits to cross-program and ERP-migration lot-cycle decomposition; S3 commits to random-effects dispersion variance scaling across nested pool supports, each enforced by F1-F3. (3) Second record at another grain: `import_lc_schedules.csv` (LC contracts), `shipment_lot_billings.csv` (discrete shipment lots), and `obligor_loss_records.csv` (obligor-level nested inside small underwriting pool-quarters). (4) Non-constant sector-varying corrections: `phi_s in {0.331, 1.459, 1.288}`, `(c0_s, c1_s) in {(1.849, 9.02), (1.352, 23.00), (2.376, 12.78)}`, `tau_s in {0.0342, 0.0229, 0.0220}`. (5) Dedicated graded figures per step: `F1_*`, `F2_*`, `F3_*`, zero cross-step leakage.

Earns: Golden 100; any single hard step lost alone 60 (Step 1, Step 2, Step 3); any two hard steps lost 35 (Step1+Step2, Step1+Step3, Step2+Step3); any single stump fixed alone on reflex 35 (`+25`, strictly under one-third ceiling); reflex route 10; rigorous standard route 10; cutoff run route 10; generous run route 10; hedge run route 18.

## Build brief

World: Laurentian Commercial Factoring Inc., a member-owned Canadian commercial trade-receivables factoring cooperative operating in Montreal and Toronto (currency: CAD, fiscal year FY2027/28 from 1 July 2027 to 30 June 2028, historical archive 1 May 2021 to 30 April 2027). Personas (use only in internal memos, emails, and term sheet; never in prompt.txt): Matthew Tucker, Justin French, Laura Pineda, Megan Hamilton, John Zavala. Strictly ZERO house-template pack tells (0/6): three named portfolio buyout options (`CORE_DISC`, `XBDR_EXPT`, `INDL_CONF`) plus `Pass` (no 6-8 hyphenated regional codes, no 3-unit cap, no `2027` Standard/Charter PDF, no legacy code crosswalk, no `DRAFT_2026` plan XLSX, no `Step1/2/3` workbook tabs).

Frozen: Exact `core.py` seed (`20270514`), DGP parameters (`S1_TRUE`, `S1_FY28_PLAN`, `S2_TRUE`, `S2_FY28_PLAN`, `S3_TRUE`, `S3_POOL_SIZES`, `FIXED_ACQ_AMORT`, `HURDLE_CAD_M = 5.00`), golden estimators (`tau=0.97` linear QR frontier for Step 1; no-intercept sector OLS `EAD ~ cycle_exp + daily_v` for Step 2; unbalanced one-way random-effects ANOVA variance components + Gamma `E[min(L, D)]` for Step 3), and all graded figures/bands (`F1_*`, `F2_*`, `F3_*` and Net Economic Contribution `CORE_DISC CAD 8.653M`, `XBDR_EXPT CAD 4.804M`, `INDL_CONF CAD 3.582M`, `Pass CAD 5.000M`). In Stage 3, the pack generator imports and derives its CSVs directly from the exact `core.py` stochastic arrays so shipped-pack figures match `core.py` to `< 0.5%` (or exact parity).

Files: Ship 11-13 realistic files in 3+ formats (CSV, XLSX, PDF, TXT/EML) under `target/` (NO legacy crosswalk, NO data dictionary or readme, NO `DRAFT_2026` rows, NO `2027` Charter/Standard PDF):
1. `Laurentian_FY28_Buyout_Term_Sheet.pdf` (governing acquisition term sheet / Investment Committee Mandate Memo dated 14 May 2027, built via LibreOffice/officepdf.py): pins the WHAT only (FY2027/28 window 1 Jul 2027 to 30 Jun 2028, as-of 30 Apr 2027 archive close, CAD M reporting, Net Economic Contribution identity `Fee_Rev - Funding_Carry - Retained_ECL - Fixed_Acq_Amort`, CAD 5.00M minimum hurdle and Pass rule, single-option tie-break, contracted fee rates `16.8% / 18.4% / 17.8%`, funding carry rates `7.2% / 7.8% / 7.5%`, fixed acquisition amortizations `CAD 3.40M / 3.60M / 3.80M`, quarterly stop-loss deductible attachment rules, and business-word precision criterion "as tight as the historical records support"; NEVER hints at quantile frontiers, lot-size cycle stock, or variance-component decomposition).
2. `facility_daily_balances.csv` (~27,000+ rows, large messy CSV #1): daily revolving factoring facility balances (`facility_id`, `sector`, `obs_date`, `credit_limit_cad_m`, `drawn_balance_cad_m`, `daily_fee_accrual_cad_k`) with realistic Layer 1 mess (exact duplicate export rows, mixed ISO/Canadian date strings, trailing whitespace, `CAD` suffixes) and NO `cap_hit` or `lc_reserved` column.
3. `import_lc_schedules.csv` (~2,800-3,500 rows): documentary import letter-of-credit contracts (`lc_id`, `facility_id`, `sector`, `issue_date`, `expiry_date`, `lc_face_cad_m`, `settlement_currency`, `status` with clean `ISSUED`/`SETTLED` vs `CANCELLED_PRE_ISSUE` voided drafts to clean). Reconstructing active overlapping LCs per facility-day recovers the exact `lc_ratio` array of `core.py`.
4. `fy28_facility_lc_plan.csv` (36 rows: 3 buyouts x 12 months Jul 2027 to Jun 2028): `buyout_option`, `fiscal_month`, `planned_limit_cad_m`, `scheduled_lc_face_cad_m`, `pipeline_demand_cad_m`, `contracted_annual_fee_rate`.
5. `monthly_funded_balances.csv` (1,728 rows: 24 programs x 72 months): `program_id`, `sector`, `month`, `monthly_factored_volume_cad_m`, `daily_throughput_cad_m`, `avg_funded_ead_cad_m`, `contractual_dso_days`, `active_buyers_count` (NO `mean_lot_size` or `active_lanes` column!).
6. `shipment_lot_billings.csv` (~36,900+ rows, large messy CSV #2): daily program shipment billing settlement batches (`settlement_batch_id`, `program_id`, `sector`, `billing_date`, `active_lanes`, `lots_billed`, `batch_face_cad_k`, `invoice_count`) aggregating cleanly to `monthly_factored_volume_cad_m`, `active_lanes`, and `mean_lot_size` per `(program_id, month)`, with realistic Layer 1 mess (duplicate batch exports, whitespace, mixed currency formatting).
7. `fy28_lane_lot_plan.csv` (3 rows): each buyout's contracted FY2027/28 `active_lanes`, `mean_lot_size_cad_m`, `daily_throughput_cad_m`, `annual_carry_rate`.
8. `obligor_loss_records.csv` (34,000+ rows, large messy CSV #3): individual obligor-quarter realized loss rates (`obligor_qtr_id`, `sector`, `quarter`, `pool_id`, `obligor_id`, `insured_exposure_cad_k`, `realized_loss_rate`, `record_status`) across 2,400 pool-quarters/sector (`v in {2, 3, 4, 6, 8}`), with Layer 1 mess (duplicate exports, `VOID_REVERSED` blank settlement rows).
9. `fy28_tranche_treaty_terms.csv` (3 rows): contractual FY2027/28 stop-loss credit-insurance treaty terms (`buyout_option`, `annual_insured_exposure_cad_m`, `quarterly_tranche_obligors`, `stop_loss_deductible_rate`).
10. `ic_sourcing_thread_may2027.txt` (internal planning email thread among Matthew Tucker, Justin French, Laura Pineda, Megan Hamilton, John Zavala discussing the upcoming FY2027/28 acquisition vote, timeline, and high-level commercial context; ZERO hints at any mechanism, never ranks candidates).
11. `buyout_pro_forma_summary_fy28.xlsx` (authentic deal-team commercial summary workbook holding the fixed acquisition amortization schedule, contracted fee/carry rate tables, and FY2027/28 planned schedules across tabs; NO `DRAFT_2026` rows, NO incumbent ranking!).
12. Distractor #1: `boc_corra_cad_yield_curve_2021_2027.csv` (historical Bank of Canada CORRA and GoC benchmark rate table, realistic macro context, unused in calculation).
13. Distractor #2: `montreal_toronto_backoffice_staffing_2024_2027.csv` (internal operations headcount & SLA ticket log, unused in calculation).

Never filed: Never state `phi_s` values, LC haircut schedules, `cap_hit` or `queued_demand` flags, `cycle_exposure` formulas, `c0_s` or `c1_s`, ERP migration flag columns (`shifted` must NOT appear in shipped CSVs!), `tau_s` or `se_s` variance components, Krige/ANOVA/quantile-regression method instructions, or any document ranking the three buyout structures. Never ship a crosswalk, data dictionary, manifest, or `2027` Charter/Standard PDF.

Goldens: Single Excel workbook `golden/laurentian_buyout_valuation_fy28.xlsx` (scrubbed via `writers/postprocess.py`, zero formula errors, authentic domain-native tabs: `Buyout Recommendation` opening with the call `Acquire Core Invoice Discounting` and the Net Economic Contribution summary table, `LC Headroom Frontier` for Step 1 + F1, `Lot Cycle EAD` for Step 2 + F2, `Stop-Loss Tranche ECL` for Step 3 + F3, and `Sensitivity & Rivals` showing the 640-variant robustness envelope and rival/shortcut comparisons; NEVER name tabs `Step1`, `Step2`, `Step3`, `Falsification`, or `Variant`). Every number driven by `generator/figures.json` and asserted identically in `submission.md`.

Free: Exact facility/program/pool/obligor synthetic identifiers (avoid hyphenated `XXXX-YYYY` region codes; use plain banking IDs like `FAC_CD_01`, `PRG_104`, `PL_0812`), realistic Canadian mid-market trade context (Montreal/Toronto wholesale, Quebec/Ontario cross-border exporters, Canadian aerospace/rail/equipment suppliers), authentic email prose, and visual formatting of the golden workbook.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: FY2027/28 Deployable Factoring Fee Revenue | hard | S1 | FY2027/28 deployable factoring fee revenue per buyout (CAD M): `CORE_DISC` 40.292 (band 40.07 to 40.49, 3% floor 39.08 to 41.50), `XBDR_EXPT` 49.712 (band 49.06 to 50.15, 3% floor 48.22 to 51.20), `INDL_CONF` 65.177 (band 64.51 to 65.71, 3% floor 63.22 to 67.13) | 25.0 |
| Independent step 2: FY2027/28 Funded Working-Capital & EAD Carrying Charge | hard | S2 | FY2027/28 funded working-capital and IFRS 9 EAD carrying charge per buyout (CAD M): `CORE_DISC` 6.987 (band 6.96 to 7.00, 3% floor 6.78 to 7.20), `XBDR_EXPT` 17.673 (band 17.65 to 17.68, 3% floor 17.14 to 18.20), `INDL_CONF` 33.763 (band 33.68 to 34.01, 3% floor 32.75 to 34.78) | 25.0 |
| Independent step 3: FY2027/28 Expected Retained Stop-Loss Tranche ECL | hard | S3 | FY2027/28 expected retained first-loss tranche ECL per buyout (CAD M): `CORE_DISC` 21.252 (band 21.10 to 21.72, 3% floor 20.61 to 21.89), `XBDR_EXPT` 23.635 (band 23.40 to 24.50, 3% floor 22.93 to 24.34), `INDL_CONF` 24.031 (band 23.79 to 24.78, 3% floor 23.31 to 24.75) | 25.0 |

Pair test: Verified in `generator/core.py` (0/6 cross-stump movements): Step 1 figures (`F1_*`) depend exclusively on `facility_daily_balances.csv`, `import_lc_schedules.csv`, and `fy28_facility_lc_plan.csv` (unmoved when S2 or S3 is lost); Step 2 figures (`F2_*`) depend exclusively on `monthly_funded_balances.csv`, `shipment_lot_billings.csv`, and `fy28_lane_lot_plan.csv` (unmoved when S1 or S3 is lost); Step 3 figures (`F3_*`) depend exclusively on `obligor_loss_records.csv` and `fy28_tranche_treaty_terms.csv` (unmoved when S1 or S2 is lost). Single drops each flip to a distinct wrong call: S1 alone flips to `XBDR_EXPT` (CAD 18.419M vs `CORE_DISC` CAD 12.045M); S2 alone flips to `INDL_CONF` (CAD 20.608M vs `CORE_DISC` CAD 3.661M); S3 alone flips to `Pass` (`CORE_DISC` CAD 3.468M < CAD 5.00M). Pair drops all fail: S1+S2 -> `INDL_CONF` (CAD 33.870M), S1+S3 -> `XBDR_EXPT` (CAD 15.426M), S2+S3 -> `INDL_CONF` (CAD 17.801M).

Combine: For each buyout option `b`, `Net Economic Contribution_b = Step1_Fee_Rev_b - Step2_Funding_Carry_b - Step3_Retained_ECL_b - Fixed_Acq_Amort_b` (`CORE_DISC` = 40.292 - 6.987 - 21.252 - 3.400 = CAD 8.653M; `XBDR_EXPT` = 49.712 - 17.673 - 23.635 - 3.600 = CAD 4.804M; `INDL_CONF` = 65.177 - 33.763 - 24.031 - 3.800 = CAD 3.582M). Only `Core Invoice Discounting` clears Laurentian's CAD 5.00M hurdle. Combine figures are never graded; only the 15-point recommendation call is graded on the combine.

Points shape: Recommendation 15.0 (call only); Step 1 share 25.0 (3 items at 8.33 each); Step 2 share 25.0 (3 items at 8.33 each); Step 3 share 25.0 (3 items at 8.33 each); Instruction following 10.0; step total 75.0, largest single item 8.33 (under 20). One hard step lost alone earns 60; any two hard steps lost earn 35; reflex, rigorous, cutoff, and generous routes each earn 10; hedge earns 18.

## Alternative paths

Valid routes: Across 640 Cartesian combinations of 10 Step 1 frontier specs (`tau = 0.95` to `0.985` QR, 16-to-24-bin de-attenuated upper-percentile OLS, 4-year window QR, limit-weighted QR: `F1_CORE` 40.144 to 40.421M, `F1_XBDR` 49.241 to 49.966M, `F1_INDL` 64.706 to 65.506M), 8 Step 2 cycle-stock specs (OLS no-intercept, OLS with intercept, WLS `1/V^2`, WLS with intercept, Huber robust, Ridge, 4-year window: `F2_CORE` 6.966 to 6.994M, `F2_XBDR` 17.657 to 17.679M, `F2_INDL` 33.737 to 33.957M), and 8 Step 3 change-of-support specs (ANOVA+Gamma, REML+Gamma, ANOVA+Lognormal, ANOVA+Beta, ANOVA+Clipped-Normal, ANOVA+Inverse-Gaussian, WLS+Gamma, 4-year ANOVA+Gamma: `F3_CORE` 21.200 to 21.615M, `F3_XBDR` 23.585 to 24.317M, `F3_INDL` 23.958 to 24.613M), all 640 of 640 combinations select `Core Invoice Discounting` (`CORE_DISC` CAD 8.135M to 9.171M vs `Pass` CAD 5.000M, `XBDR_EXPT` CAD 3.644M to 5.964M, `INDL_CONF` CAD 2.335M to 4.832M; 0/640 flips).

Wrong approaches: (1) Rigorous Standard Route (1-to-1 banking LC subtraction `phi = 1.00`, program-FE throughput-DSO panel regression, i.i.d. CLT stop-loss rescaling): files `F1 = (30.981, 56.148, 69.701)`, `F2 = (11.806, 14.361, 16.727)`, `F3 = (26.437, 26.627, 26.838)` and selects `Industrial Supply-Chain Confirming` (+CAD 22.336M vs `CORE_DISC` -CAD 10.662M); ruled out by F1 (high-LC P97 util MAE `0.1242` vs `0.0328`, `3.8x`), F2 (post-ERP-shift relative EAD MAE `0.2445` vs `0.0236`, `10.3x`), and F3 (held-out `v=8` SD MAE `0.00645` vs `0.00255`, `2.5x`). (2) Reflex Raw/DSO/CLT Route (`phi = 0` raw headroom, DSO scaling, i.i.d. CLT): files `F1 = (43.684, 63.327, 78.439)`, `F2 = (11.979, 14.377, 16.738)`, `F3 = (26.437, 26.627, 26.838)` and selects `Industrial Supply-Chain Confirming` (+CAD 31.063M vs `CORE_DISC` +CAD 1.868M); ruled out by composite falsification error `0.616` vs `0.0819` (`7.5x`). (3) Direct Unrescaled Obligor Route (`phi = 0`, DSO scaling, obligor-grain empirical `min(L_i, D)`): files `F3 = (16.425, 12.599, 13.060)` and selects `Industrial Supply-Chain Confirming` (+CAD 44.841M); ruled out by F3 (`0.01826` unrescaled SD error vs `0.00255`, `7.2x`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | FY2027/28 deployable factoring fee revenue per buyout (CAD M: 40.292, 49.712, 65.177) | missingness-measurement | Term Sheet fee rates and `fy28_facility_lc_plan.csv`; `phi_s` identified by `facility_daily_balances.csv` + `import_lc_schedules.csv` | `+/- 3.0%` floor (40.07-40.49, 49.06-50.15, 64.51-65.71 across 10 frontier variants) | method shortcut: uses raw headroom (`phi=0`) or textbook 1-to-1 LC subtraction (`phi=1.0`) after OLS mean utilization slope appears positive/flat | - | Step 1 result |
| R2 | FY2027/28 funded working-capital & EAD carrying charge per buyout (CAD M: 6.987, 17.673, 33.763) | modeling | Term Sheet carry rates and `fy28_lane_lot_plan.csv`; `(c0_s, c1_s)` identified by `monthly_funded_balances.csv` + `shipment_lot_billings.csv` | `+/- 3.0%` floor (6.96-7.00, 17.65-17.68, 33.68-34.01 across 8 cycle-stock variants) | self-confirming check: relies on high within-program `r(EAD, V) = 0.94-0.96` to run linear DSO/throughput scaling or panel-FE GLM, ignoring shipment billing-lot consolidation | independent: monthly_funded_balances.csv, shipment_lot_billings.csv, fy28_lane_lot_plan.csv | Step 2 result |
| R3 | Archive falsification diagnostics F1 (0.0328), F2 (0.0236), F3 (0.00255) refuting all naive, pooled, and i.i.d. shortcuts | validation | Observed historical top-quartile LC P97 ceilings, post-ERP-shift programs, and held-out `v=8` pool standard deviations | Composite error <= 0.12 (rivals 0.363 to 0.958, 4.4x to 11.7x higher) | dismissed own evidence: inspects summary metrics without testing high-LC ceiling violations, ERP lot-shift residuals, or nested pool-size variance decay | independent: historical operational archives only (no FY2027/28 target files) | Step-by-Step |
| R4 | FY2027/28 expected retained first-loss stop-loss tranche ECL per buyout (CAD M: 21.252, 23.635, 24.031) | uncertainty | Term Sheet stop-loss attachment `D_b` and `fy28_tranche_treaty_terms.csv`; `(tau_s, se_s)` identified by `obligor_loss_records.csv` | `+/- 3.0%` floor (21.10-21.72, 23.40-24.50, 23.79-24.78 across 8 change-of-support variants) | method shortcut: evaluates `min(L, D)` on raw obligor/small-pool samples or rescales variance via i.i.d. CLT (`Var/m`), erasing systematic tranche dispersion | independent: obligor_loss_records.csv, fy28_tranche_treaty_terms.csv | Step 3 result |
| R5 | FY2027/28 portfolio buyout recommendation: Acquire `Core Invoice Discounting` (CAD 8.653M > CAD 5.00M hurdle; reject `XBDR_EXPT` 4.804M, `INDL_CONF` 3.582M, `Pass`) | synthesis | Term Sheet Net Economic Contribution identity and CAD 5.00M hurdle rule | Exact option (`Core Invoice Discounting`, 0/640 Cartesian flips, 2.93x clearance/spread) | unfinished chain: combines distorted Step 1-3 figures to acquire `Industrial Supply-Chain Confirming` (+CAD 22.34M rigorous / +CAD 31.06M reflex) | R1, R2, R4 | Final Recommendation |

Carry-forward: Step 1 owns `R1` (`F1_CORE_DISC`, `F1_XBDR_EXPT`, `F1_INDL_CONF`), moved exclusively by S1; Step 2 owns `R2` (`F2_CORE_DISC`, `F2_XBDR_EXPT`, `F2_INDL_CONF`), moved exclusively by S2; Step 3 owns `R4` (`F3_CORE_DISC`, `F3_XBDR_EXPT`, `F3_INDL_CONF`), moved exclusively by S3; `R3` is Step-by-Step validation (zero rubric share); `R5` is Final Recommendation (15 points, call only; no Combine figure is graded).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 FY2027/28 deployable factoring fee revenue | Missed | Missed | Right |
| R2 FY2027/28 funded working-capital & EAD carry | Missed | Missed | Right |
| R3 Archive falsification checks F1-F3 | Missed | Partly | Right |
| R4 FY2027/28 expected retained stop-loss tranche ECL | Missed | Missed | Right |
| R5 FY2027/28 portfolio buyout recommendation | Missed | Missed | Right |
| Roughly | 0 of 5 | 0.5 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Reconstructing concurrent active import LCs from the trade-finance contract schedule to fit sector-specific upper-envelope utilization ceilings recovers Step 1 fee revenue; rescues 1 of 5 results
Pair estimate: 10 (reflex and rigorous standard routes both score 10/100 on v6; even if a frontier run cracks one hard step unprompted, missing the remaining two hard steps and the call lands at 35/100, strictly under the 40 house target and 50 platform bar)

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Evaluation window | Calendar year 2027 vs Fiscal Year FY2027/28 (1 Jul 2027 to 30 Jun 2028) | FY2027/28 (1 July 2027 to 30 June 2028) | Pinned verbatim in `prompt.txt` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 1.1 |
| SF2 | Archive cutoff / as-of date | Dec 2026 calendar close vs 30 April 2027 archive close | All archived records through 30 April 2027 | Pinned verbatim in `prompt.txt` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 1.2 |
| SF3 | Reporting currency and unit | CAD thousands vs CAD millions vs USD | CAD millions (CAD M) | Pinned verbatim in `prompt.txt` and Term Sheet Section 1.3 |
| SF4 | Decision rule and hurdle | Highest positive contribution (> 0) vs highest strictly above CAD 5.00M hurdle (else Pass) | Single option with highest Net Economic Contribution strictly above CAD 5.00M, else Pass | Pinned verbatim in `prompt.txt` and Term Sheet Section 2.1 |
| SF5 | Multi-option acquisition | Acquire all options clearing CAD 5.00M vs acquire exactly one structure | Acquire at most one single buyout structure (`pick_one_of_n`) | Pinned verbatim in `prompt.txt` ("Acquiring a single structure") and Term Sheet Section 2.1 |
| SF6 | Net Economic Contribution identity | Gross margin before fixed amortization vs net of fixed acquisition amortization | `Fee_Rev - Funding_Carry - Retained_ECL - Fixed_Acq_Amort` | Pinned verbatim in Term Sheet Section 2.2 (`FIXED_ACQ_AMORT` CAD 3.40M, 3.60M, 3.80M) |
| SF7 | Cancelled pre-issue LC rows | Include `CANCELLED_PRE_ISSUE` drafts vs exclude voided drafts from active LC schedules | Exclude `CANCELLED_PRE_ISSUE` rows; include active issued/settled LCs overlapping each business day (`issue_date <= obs_date <= expiry_date`) | Term Sheet Section 3.1 defines active LC commitments strictly as issued contracts in force on the business day |
| SF8 | Step 1 monthly capacity capping | Annual average demand vs month-by-month `min(Demand_m, Effective_Cap_m)` | Month-by-month sum over the 12 fiscal months of FY2027/28 | Pinned verbatim in Term Sheet Section 3.2 |
| SF9 | Step 1 frontier quantile and window | `tau in [0.95, 0.985]`, binned P96-P98, 4-year window, limit-weighted QR | `tau = 0.97` full-archive sector QR | `same call` across all 10 Step 1 variants (`F1` spread `<= 0.95%`, all inside 3% band) |
| SF10 | Step 2 intercept and regression weighting | OLS no-intercept vs OLS with intercept vs WLS `1/V^2` vs Huber vs Ridge vs 4-year window | Sector OLS through origin `EAD ~ c0*(lanes*lot) + c1*V` | `same call` across all 8 Step 2 variants (`F2` spread `<= 0.57%`, all inside 3% band) |
| SF11 | Step 2 ERP lot-migration programs | Exclude programs 6 and 7 as outliers vs include all 24 active programs | Include all 24 historical programs across 72 months | Term Sheet Section 4.1 defines full historical program ledger as in-scope; F2 proves programs 6 and 7 follow the exact same structural lot-cycle law (`2.36%` out-of-regime MAE) |
| SF12 | Step 3 stop-loss tranche distribution family | Gamma vs Lognormal vs Beta vs Clipped-Normal vs Inverse-Gaussian | Gamma matched to `(mu_s, sd_s(m_s))` | `same call` across all 5 parametric families (`F3` spread `<= 1.71%` on CORE, `<= 0.35%` on XBDR/INDL) |
| SF13 | Step 3 variance-component estimator | Unbalanced ANOVA vs iterative REML vs Fisher-weighted WLS vs 4-year ANOVA | Unbalanced one-way random-effects ANOVA | `same call` across all 8 Step 3 variants (`F3` spread `<= 2.89%`, 0/640 Cartesian flips) |
| SF14 | Tie-break and rounding path | Round intermediate monthly values vs full floating-point arithmetic, rounded at display | Full floating-point precision through combination; tie-break favors lower retained ECL | Pinned in Term Sheet Section 2.3; nearest rival is CAD 3.653M away (no tie possible) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Minimum economic contribution hurdle (`HURDLE_CAD_M`) | CAD 5.00M | `prompt.txt` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 2.1 |
| Fixed acquisition amortization (`FIXED_ACQ_AMORT`) | CORE 3.40M, XBDR 3.60M, INDL 3.80M (CAD) | `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 2.2 and `buyout_pro_forma_summary_fy28.xlsx` |
| Contracted annualized factoring fee rates | CORE 16.8%, XBDR 18.4%, INDL 17.8% | `fy28_facility_lc_plan.csv` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 3.2 |
| FY2027/28 monthly limits, LC schedules, and demand | 36 monthly rows (`S1_FY28_PLAN`) | `fy28_facility_lc_plan.csv` |
| Wholesale funding + IFRS 9 EAD carry rates | CORE 7.2%, XBDR 7.8%, INDL 7.5% | `fy28_lane_lot_plan.csv` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 4.2 |
| FY2027/28 contracted lanes, mean lot sizes, daily throughput | CORE (375, 0.070M, 5.38M/d), XBDR (226, 0.362M, 5.04M/d), INDL (244, 0.665M, 5.06M/d) | `fy28_lane_lot_plan.csv` |
| FY2027/28 insured exposure, tranche size `m_s`, deductible `D_s` | E = 475.0M each; m = (120, 180, 160) obligors; D = 5.90% | `fy28_tranche_treaty_terms.csv` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` Section 5.1 |
| Step 1 frontier parameters `(alpha_s, phi_s)` | CORE (0.972, 0.331), XBDR (0.981, 1.459), INDL (0.975, 1.288) | Estimated from `facility_daily_balances.csv` + `import_lc_schedules.csv`; measured spread `+/- 0.37% to +/- 0.95%` on fee revenue across 10 frontier variants |
| Step 2 lot-cycle and float parameters `(c0_s, c1_s)` | CORE (1.849, 9.02d), XBDR (1.352, 23.00d), INDL (2.376, 12.78d) | Estimated from `monthly_funded_balances.csv` + `shipment_lot_billings.csv`; measured spread `+/- 0.09% to +/- 0.57%` on carry across 8 variants |
| Step 3 dispersion parameters `(mu_s, tau_s, se_s)` | CORE (0.0576, 0.0342, 0.0610), XBDR (0.0595, 0.0229, 0.1054), INDL (0.0605, 0.0220, 0.0992) | Estimated from `obligor_loss_records.csv`; measured spread `+/- 1.71% to +/- 2.89%` on retained ECL across 8 variants |

Variant battery: 640 variants (10 Step 1 frontier models x 8 Step 2 cycle-stock models x 8 Step 3 change-of-support models) all filing one answer (`Core Invoice Discounting`, 0/640 call flips, min clearance CAD 3.653M = 2.93x worst-case Cartesian half-spread CAD 1.247M, 5/5 multi-seed PASS).

## Tried and rejected

- Architecture v2 (2026-12-08): Spent on platform runs (`runs/arch2_run1.md`, `runs/arch2_run2.md`, Holistic Audit v6 mean 0.68); both runs solved parcel-deed waterfall NLS, employer super-priority NLS, and court stock-flow queues (reflexes R107-R109).
- Architecture v3 (2026-12-09): Spent on reship platform run (`runs/arch3_reship_run1.md`, score 0.60); Run 1 cracked shared-center GL turnover via OLS and dormant reactivation via 120-state Markov chain, missing only stale guarantee survival and recommendation.
- Architecture v4 (2026-12-10): Spent on Waitemata Mutual Bank NZ SME world (`runs/arch4_run1.md`, score 0.60); Run 1 cracked adverse-selection spread mixture MLE (R126) and logistic-ramp spillover NLS (R127), missing only Crown buyout route pre-emption (L121).
- Architecture v5 (2026-12-11): Passed Stumped (reward 36), Determinism, and Solution on platform, but returned on Duplicate because it reused the `ag_task10`/`ag_task5` regional-books-under-cap house-template frame and rested Steps 1 and 2 on closed strategies (OS-21 immortal time, OS-03 survivorship). Rebuilt from scratch as Architecture v6 with 0/6 house-template tells and three genuinely open lessons.
- Architecture v6 initial prototype (2026-12-12): Initial calibration using `v in {3, 5, 8, 12, 18}` historical obligor pool sizes and coarse 8-to-12 quantile bins for Step 1 allowed `v=18` cutoff to land within `-1.6%` on `CORE_DISC` and caused bin-width attenuation of `1.8%` on `XBDR_EXPT`; rejected and replaced with smaller historical underwriting pools `v in {2, 3, 4, 6, 8}` (2,400 pool-quarters/sector) and de-attenuated 16-to-24-bin frontier estimation, achieving 10/100 on reflex/rigorous/cutoff/generous, 35/100 on every 2-step loss, 2.93x clearance/spread, and 5/5 multi-seed Level 5 PASS.

## Draw

Analysis type: Opportunity Sizing & Decision Support (`opportunity-sizing-decision`)
Answer shape: Scenarios with the flip point (`scenarios-flip`, prompt shape `09`, `pick_one_of_few_options`)
Weight: Allocation (`allocation`)
Data-native sentence: Selecting one FY2027/28 commercial trade-receivables portfolio buyout for Laurentian Commercial Factoring Inc. is data-native because no static contract schedule states the effective LC capacity lock ratios, discrete shipment-lot working-capital cycle multipliers, or obligor-pool systematic dispersion variances that govern fee headroom, funded EAD carry, and stop-loss tranche retentions.
People: Matthew Tucker, Justin French, Laura Pineda, Megan Hamilton, John Zavala

## Deep reasoning

Task type: `expected-credit-loss-provisioning` inside `banking-credit-financial-risk`, serving `opportunity-sizing-decision`.
Domain test: Every independent step requires commercial banking trade-receivables factoring and IFRS 9 credit-risk modeling (revolving credit-line compression under FX-haircut documentary import LCs, shipment billing-lot working-capital cycle stock vs SWIFT clearing float on funded EAD, and quarterly aggregate stop-loss credit-insurance first-loss tranche valuation under obligor-pool systematic dispersion).
Swap: Swapping banking nouns for retail stores or hospital clinics breaks every step because documentary import LC FX haircuts, shipment-lot funded EAD clearing float, and quarterly stop-loss deductible attachment on obligor credit tranches exist only in commercial credit factoring and trade credit insurance.
Where the weight sits: Allocation across candidate portfolio acquisition structures under binding credit-facility capacity, working-capital carry, and nonlinear credit-insurance risk retentions.
Layer 1: Realistic operational mess (duplicate export rows, mixed Canadian/ISO date formats, `CAD` currency suffixes, trailing whitespace, voided `CANCELLED_PRE_ISSUE` LC drafts); cleaned identically by every careful run and never deciding any step.
Not one thing: Three strictly independent all-hard steps on disjoint files and axes (`what`, `against`, `unit`); single drops flip to three different wrong calls (`XBDR_EXPT`, `INDL_CONF`, `Pass`), and no single hint rescues more than 1 of 5 results.
One-fact test: Handing a run the best single sentence (reconstructing active import LCs to fit sector-specific utilization frontiers) rescues only 1 of 5 results (`+25` pts on v6 rubric, strictly under the one-third ceiling) and leaves the buyout call wrong (`INDL_CONF`).
Not semantics: Every term, window, population, currency, identity, and threshold is pinned verbatim in `prompt.txt` and `Laurentian_FY28_Buyout_Term_Sheet.pdf`; zero steps turn on interpreting an ambiguous field or clause.
Not rule application: No document files `phi_s`, `(c0_s, c1_s)`, `(tau_s, se_s)`, or any estimation procedure; every step requires structural cross-file estimation.
Estimand: Forward FY2027/28 (1 July 2027 to 30 June 2028) deployable factoring fee revenue, funded working-capital EAD carry, expected retained stop-loss tranche ECL, and resulting single buyout structure selection above CAD 5.00M.
No decoy: No planted decoy figure, no official-looking wrong rule, and no file ranking the three buyout options.
No replay: All figures are forward-looking FY2027/28 estimates from simulated multi-system Canadian factoring records, never a replay of any published figure.
Pinned: Every WHAT definition (window, as-of date, currency, hurdle, combination identity, fee/carry/amortization schedules, stop-loss attachment rules) is pinned once at authority in `prompt.txt` and `Laurentian_FY28_Buyout_Term_Sheet.pdf`; every HOW method remains open.
Run forecast: Frontier runs fail via method shortcut (1-to-1 LC subtraction or raw headroom on Step 1; i.i.d. CLT or unrescaled support on Step 3), self-confirming check (within-program `r = 0.94-0.96` DSO/throughput GLM on Step 2), and unfinished chain (selecting `INDL_CONF` on distorted components).
Strategy label: Open analytical binding-constraint and structural estimation (`capacity_held_for_planned_use`, `lot_size_cycle_stock`, `support_effect`; zero closed strategies from OS-01..OS-55).
Lesson: Combining three open lessons across disjoint files yields a Level 5 task where strong standard modeling earns 10/100 and even cracking one hard step unprompted leaves the run at 35/100.
Depth level: 5 (three strictly independent all-hard open steps at 25/25/25 + 15 REC + 10 IF).

## Hidden factor record

No hidden factor: Every mechanism is a structural property of Laurentian's real commercial factoring process present uniformly across all 18 facilities, 24 historical programs, and 7,200 historical underwriting pool-quarters in all three sectors (never planted only in the deciding buyout structure).

## Data provenance

Source: Synthetic records generated by `ag_task12/generator/core.py` and the Stage 3 pack generator simulating Laurentian Commercial Factoring Inc.'s three operational systems across May 2021 to April 2027.
Behaves like the real thing: Daily revolving balances follow seasonal trade cycles, billing-week waves, and noisy operational capacity ceilings (`sigma = 0.012`); monthly working-capital stocks combine discrete shipment billing lots with clearing float and realistic 2.6% relative balance noise; obligor credit losses follow multiplicative Gamma systematic-plus-idiosyncratic portfolio dynamics across varying underwriting pool sizes.
Genuine patterns: (1) Seasonal co-movement between trade-receivables demand and documentary import LC issuance; (2) Cross-sector divergence between domestic cross-collateralized pools, FX-haircut export lines, and industrial confirming holdbacks; (3) Cross-program ERP billing-cadence diversity plus mid-archive lot-consolidation/fragmentation migrations; (4) Multi-scale obligor-pool variance decay following Krige's dispersion-volume law across support sizes `v in {2, 3, 4, 6, 8}`.
Problems by process: Off-balance-sheet LC commitments live in a trade-finance contract ledger rather than treasury cash balance exports; ERP shipment lot billings live in a billing-lot subledger rather than monthly GL funding reports; historical underwriting books operated at smaller regional pool supports (`2 to 8` obligors) than the large FY2027/28 acquired stop-loss tranches (`120 to 180` obligors).
Breadth: 13 files spanning 3+ categories (CSV, XLSX, PDF, TXT), including three large messy operational CSVs (27,000+ facility-days, 36,000+ shipment lots, 33,120+ obligor-quarters) and two unlabelled distractors.

## Template check

Chain signature: `missingness-measurement -> modeling -> validation -> uncertainty -> synthesis`
Question form: `what` (second-sentence opener `acquiring`, single deliverable `xlsx`)
Nearest build: Zero structural collisions (`skeleton.py check`: PASS, severity `none` against every card, lineage entry, approved build, and client example; `guard.py check`: PASS, 0 BLOCK, 0 WARN, max driver similarity `0.05` vs `task39`).

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C1 / filed: All 3 candidate FY2027/28 buyout structures (`CORE_DISC`, `XBDR_EXPT`, `INDL_CONF`) plus `Pass`; all active historical facilities (18), programs (24), and underwriting pools (7,200 pool-quarters) in scope. |
| 2. Unit of account | C4: Candidate buyout structure (CAD M annual net risk-adjusted economic contribution). |
| 3. Attribution window | C1: Historical archive 1 May 2021 to 30 April 2027; forward decision window FY2027/28 (1 July 2027 to 30 June 2028), zero boundary-straddling contracts. |
| 4. As-of dating | Filed in `prompt.txt` and Term Sheet Section 1.2: archive close 30 April 2027, decision memo 14 May 2027. |
| 5. Version basis | C1: Final settled historical balances and active issued LC contracts (`CANCELLED_PRE_ISSUE` drafts explicitly excluded). |
| 6. Denominator | C4: Facility credit limit for LC ratio; 21 business days/month for daily throughput; tranche insured exposure for loss rate. |
| 7. Weighting | C1 / variant-tested: Unweighted vs limit-weighted QR (Step 1), OLS vs WLS `1/V^2` (Step 2), ANOVA vs REML vs WLS (Step 3) all file `Core Invoice Discounting`. |
| 8. Window length | C1: Full 6-year archive (May 2021 to Apr 2027) vs recent 4-year archive (May 2023 to Apr 2027) agree within `< 0.5%` on Steps 1-2 and `< 2.5%` on Step 3 (`same call`). |
| 9. Boundary inclusivity | C1: `CORE_DISC` CAD 8.653M clears CAD 5.00M hurdle by CAD 3.653M; `XBDR_EXPT` (CAD 4.804M) and `INDL_CONF` (CAD 3.582M) sit well below CAD 5.00M; zero boundary edges. |
| 10. Rounding path | Filed in Term Sheet Section 2.3: full floating-point arithmetic throughout, rounded only at presentation. |
| 11. Tie-break | Filed in Term Sheet Section 2.3: lower expected retained stop-loss ECL breaks ties; inert given CAD 3.653M clearance. |
| 12. Maturity and censoring | C1: All historical archive records through 30 April 2027 are closed and settled; no open/censored outcomes decide any step. |
| 13. Order of operations | C4 / filed: Monthly capping `min(Demand_m, Effective_Cap_m)` before annual fee sum (Step 1); linear stock decomposition before carry multiplication (Step 2); variance rescaling to `m_s` before nonlinear `E[min(L, D)]` integration (Step 3). |
| 14. Row order | C1: All estimators are strictly invariant to CSV row permutations. |
| 15. Duplicate resolution | C1: Exact duplicate export rows removed on primary keys (`facility_id+obs_date`, `lot_id`, `obligor_qtr_id`). |
| 16. Identity normalisation | C4: Native clean identifiers (`facility_id`, `program_id`, `pool_id`, `sector`) with zero legacy crosswalk re-keying. |
| 17. Netting against gross | C4 / filed: Net Economic Contribution equals deployable fee revenue less funding carry, retained stop-loss ECL, and fixed acquisition amortization. |
| 18. Dimensional units | C4: All graded outputs in CAD millions (`CAD M`); daily throughput in CAD M/day, lot values converted from CAD thousands (`CAD k / 1,000`). |
| 19. Code and status semantics | Filed in Term Sheet Section 3.1: `ISSUED`/`SETTLED` LC contracts active; `CANCELLED_PRE_ISSUE` excluded; never the stump. |
| 20. Integerisation | C1: Continuous CAD M amounts; single named buyout option selected. |
| 21. Clause scope | C1 / filed: FY2027/28 single-buyout mandate covers all 4 fiscal quarters Q1-Q4 FY28 identically across options. |
| 22. Forward window contents | Filed in `fy28_facility_lc_plan.csv`, `fy28_lane_lot_plan.csv`, and `fy28_tranche_treaty_terms.csv` for all 12 months / 4 quarters of FY2027/28. |

## Literal reader

Executing `prompt.txt` and `Laurentian_FY28_Buyout_Term_Sheet.pdf` word for word produces: (1) FY2027/28 deployable factoring fee revenue per option (Step 1: CAD 40.292M, 49.712M, 65.177M), (2) FY2027/28 funded working-capital and EAD carrying charge per option (Step 2: CAD 6.987M, 17.673M, 33.763M), (3) FY2027/28 expected retained first-loss stop-loss tranche ECL per option (Step 3: CAD 21.252M, 23.635M, 24.031M), and (4) Net Economic Contribution net of pinned fixed acquisition amortization (CAD 8.653M, 4.804M, 3.582M), selecting `Core Invoice Discounting` as the sole buyout clearing Laurentian's CAD 5.00M hurdle. Zero alternative literal readings flip the call.

## Prompt contract

A voice rewrite of `prompt.txt` must keep: the opening `What ...?` buyout selection question naming the four options (`Core Invoice Discounting`, `Cross-Border Export Factoring`, `Industrial Supply-Chain Confirming`, `Pass`), the CAD 5.00M hurdle and Pass rule, the single-structure FY2027/28 (1 July 2027 to 30 June 2028) window and 30 April 2027 archive close, the three step asks in plain business words with CAD millions units (deployable factoring fee revenue, funded working-capital carrying charges, expected retained first-loss credit-insurance losses under quarterly stop-loss terms), and the single Excel workbook deliverable asked by type. It may never add a method, step name, file name, persona, role, rounding instruction, warning, em dash, or data count.

## Frontier check

Precedents: Step 1 cites `L09` (pooled figure carried to decision), `L28` (self-confirming check on mean utilization), `N38` (scheduled commitments ring-fencing shared capacity left out); Step 2 cites `N01` (enlarged book assumed to scale linearly with throughput), `N04` (transfer to new operating regime untested), `L102` (stock driver misattributed); Step 3 cites `L35` (independence assumption where units share shocks), `L114` (wrong measurement grain defended), `L22` (textbook formula contradicted by data dispersion).
Shallow path checks: Step 1 naive OLS mean utilization regression yields a positive slope (`+0.171`) on `CORE_DISC`, reassuring raw headroom, while 1-to-1 banking accounting (`phi = 1.0`) passes superficial policy sanity; both are refuted by F1 (high-LC quartile P97 utilization MAE `0.3069` and `0.1242` vs golden `0.0328`). Step 2 throughput-DSO regression and panel-FE GLM achieve within-program `r = 0.939 to 0.963`, passing standard in-file holdout checks; refuted by F2 (post-ERP lot-migration relative EAD MAE `0.2445` vs golden `0.0236`). Step 3 i.i.d. CLT and obligor-grain plug-ins pass standard sample-mean checks; refuted by F3 (held-out `v=8` block-SD MAE `0.00645` and `0.01826` vs golden `0.00255`).
Assumption made false: (1) Off-balance-sheet import LCs either do not reduce usable revolving headroom or reduce it uniformly 1-to-1 across sectors, refuted by `facility_daily_balances.csv` + `import_lc_schedules.csv`; (2) Funded receivables EAD scales proportionally with daily factored throughput regardless of shipment billing-lot consolidation, refuted by `monthly_funded_balances.csv` + `shipment_lot_billings.csv`; (3) Quarterly stop-loss tranche loss variance either equals small-sample variance or scales as `Var/m` under i.i.d. obligors, refuted by `obligor_loss_records.csv` multi-size pool dispersion.
Forcing: All 640 Cartesian golden variants select `Core Invoice Discounting` (min clearance CAD 3.653M = 2.93x worst-case half-spread CAD 1.247M); all single drops, pair drops, reflex, rigorous, cutoff, generous, and hedge routes select wrong calls (`XBDR_EXPT`, `INDL_CONF`, or `Pass`); all 5 random seeds achieve `CORE PASS level 5` with 0/640 flips.
Noun swap: Nearest skeleton on file is `task9 arch 3` (spent, severity `none`, different decision form, answer pattern, and mechanisms); swapping Laurentian's factoring nouns into any other card fails immediately because LC FX-haircut capacity lockup, shipment-lot working-capital cycle stock, and quarterly obligor stop-loss tranche valuation are specific to commercial trade-receivables factoring.
Run routes: Implemented in `generator/core.py` `run_routes`: `generous` (`INDL_CONF` CAD 25.374M, earns 10/100), `calibrated` (none: no archive observes any target or structural parameter), `hedge` (`INDL_CONF` CAD 24.229M, earns 18/100; `hedge:20pct` and `hedge:50pct` both select `INDL_CONF`), `cutoff` (`INDL_CONF` CAD 38.299M, earns 10/100; `cutoff:strict` selects `INDL_CONF`).
Validation handles: None. No shipped file contains `cap_hit` flags, LC lock ratios, `cycle_exposure` or ERP migration flags, true `tau_s`/`se_s`, or any FY2027/28 realized target slice; identification relies solely on cross-file structural estimation verified by archive falsification checks F1-F3.
Forward window: FY2027/28 differs structurally from 2021-2027 historical means on all three axes (higher peak-quarter scheduled LC ratios in `fy28_facility_lc_plan.csv`, opposite-direction lot fragmentation vs consolidation in `fy28_lane_lot_plan.csv`, and much larger contractual quarterly tranche sizes `m = 120, 180, 160` vs historical `v in {2..8}` in `fy28_tranche_treaty_terms.csv`); historical-mean projection selects `INDL_CONF` instead of `CORE_DISC`.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Revolving limit capacity silently ring-fenced by scheduled import LCs at sector-specific lock ratios (`capacity_held_for_planned_use`) | Contingent import LCs either do not cap factoring headroom or subtract uniformly 1-to-1 (`L09`, `L28`, `N38`) | `import_lc_schedules.csv` interval overlaps against `facility_daily_balances.csv` upper-envelope ceilings (F1) | None (0/23) | Kept |
| S2: Funded receivables EAD driven by discrete shipment lot-size cycle stock plus clearing float (`lot_size_cycle_stock`) | Standing funded EAD scales linearly with daily factored throughput (`N01`, `N04`, `L102`) | `shipment_lot_billings.csv` discrete billing-lot sizes & lane counts against `monthly_funded_balances.csv` across ERP cadence migrations (F2) | None (0/23) | Kept |
| S3: Concave quarterly stop-loss tranche ECL under change-of-support dispersion scaling (`support_effect`) | Stop-loss tranche loss variance either equals sample-support variance or decays as `Var/m` i.i.d. (`L35`, `L114`, `L22`) | `obligor_loss_records.csv` nested multi-size underwriting pool-quarters `v in {2..8}` against held-out `v=8` block SD (F3) | None (0/23) | Kept |
| C4 (screened out): Late-reporting receivables dilution lag (`reporting_lag_nowcast`) | Recent monthly dilution looks artificially low | Closed strategy OS-16 (`reporting_lag_nowcast`) | Closed strategy ban | Not kept |

## Stump factorial

Reflex route: Cleans all Layer 1 duplicates, dates, whitespace, and `CANCELLED_PRE_ISSUE` drafts, applies pinned Term Sheet formulas, uses raw revolving headroom (`phi=0`, Step 1), linear DSO/throughput EAD scaling (Step 2), and i.i.d. CLT stop-loss rescaling (Step 3), filing `Industrial Supply-Chain Confirming` (+CAD 31.063M vs `XBDR_EXPT` +CAD 18.723M, `Pass` +CAD 5.000M, `CORE_DISC` +CAD 1.868M) and earning 10/100 on v6.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 LC capacity lock frontier | stump | Raw headroom (`phi=0`) or 1-to-1 LC subtraction (`phi=1.0`) | L09, L28, N38 | `XBDR_EXPT` (CAD 18.419M vs `CORE_DISC` CAD 12.045M) | `INDL_CONF` (CAD 17.801M; earns 35/100) | No: 1-to-1 LC subtraction still flips to `XBDR_EXPT` and keeps 0% of Step 1 |
| S2 Lot-size cycle-stock EAD | stump | Linear DSO/throughput scaling or panel-FE GLM | N01, N04, L102 | `INDL_CONF` (CAD 20.608M vs `CORE_DISC` CAD 3.661M) | `XBDR_EXPT` (CAD 15.426M; earns 35/100) | No: pure 1-lot cycle stock still flips to `INDL_CONF` and keeps 0% of Step 2 |
| S3 Support-effect stop-loss ECL | stump | i.i.d. CLT `Var/m` rescaling or obligor/small-pool plug-in | L35, L114, L22 | `Pass` (`CORE_DISC` CAD 3.468M < CAD 5.00M hurdle) | `INDL_CONF` (CAD 33.870M; earns 35/100) | No: pooled global dispersion misses 2 of 3 sectors (keeps only 33% of Step 3) |
| R_HYG Layer 1 cleaning & void exclusion | reflex | Raw uncleaned files | R01, R02 | Same call (cleaned by every careful run) | `INDL_CONF` (no change) | Yes (hygiene reflex, priced 0) |

## Open members

Direct route: Reading each archive raw (raw headroom `phi=0` on `facility_daily_balances.csv`, historical DSO throughput ratio on `monthly_funded_balances.csv`, and raw obligor-grain `min(L_i, D)` on `obligor_loss_records.csv`) files `INDL_CONF` CAD 44.841M, `XBDR_EXPT` CAD 32.751M, `CORE_DISC` CAD 11.880M, `Pass` CAD 5.000M, selecting `Industrial Supply-Chain Confirming` (wrong on both open members `CORE_DISC` and `INDL_CONF`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| CORE_DISC | +CAD 3.653M above hurdle (rank #1) | CAD 0.518M | CAD 1.868M (wrong, rank #4) | CAD 11.880M (wrong, rank #3) | S3 |
| INDL_CONF | -CAD 5.071M below leader (rank #4) | CAD 1.247M | CAD 31.063M (wrong, rank #1) | CAD 44.841M (wrong, rank #1) | S2 |
| XBDR_EXPT | -CAD 3.849M below leader (rank #3) | CAD 1.158M | CAD 18.723M (wrong, rank #2) | CAD 32.751M (wrong, rank #2) | S1 |
| PASS | Hurdle benchmark CAD 5.000M (rank #2) | CAD 0.000M | CAD 5.000M | CAD 5.000M | forced |
