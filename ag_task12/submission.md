# ag_task12: Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Valuation & Workout Allocation

## Tags

**Domain:** Finance and Economics, Quantitative Finance & Risk (credit risk and distressed-debt recovery).
**Analytical objective:** Opportunity Sizing & Decision Support.

## Final Recommendation

**Retain KOUV-KYMI and VAAS-POHJ in Internal Legal workout, assign PORI-SATA and JYVA-KESK to Hybrid Agency servicing, and sell TAMP-PIRK, JOEN-KARJ, and KUOP-SAVO via External Sale for 2027 under Credit Risk Valuation Standard SKO-2027-03.** This rejects both the pooled historical-rate reading and the linear net-equity / unclipped-garnishment / single-stage-court standard reading, which place zero pools in External Sale by overstating subordinated collateral realization in Kuopio, ignoring statutory super-priority wage garnishments in Joensuu, and missing the Stage-A docket choke in Tampere.

## How is each model stumped?

**Independent step 2: 24-month discounted payroll-garnishment recovery rate by regional pool** (honest triage note: only Response 1 missed Independent step 2, without flipping JOEN-KARJ out of External Sale, while Response 2 made all three designed steps and both responses landed the exact 7/7 recommendation; this build is Level 3 and routed to REDESIGN rather than submission).

**Where it fails.** Response 2 made Independent step 2 cleanly, fitting the four-sector nonlinear employer-batch waterfall ("Model: max(0, sector surplus rate × net wage − super-priority monthly order) × Savo claim / (Savo + other ordinary claims).") to recover 0.24 / 0.30 / 0.16 / 0.19 and filing JOEN-KARJ at 3.605214% versus golden 3.63% (band 3.61% to 3.64%). Response 1 missed Independent step 2, filing JOEN-KARJ at 5.633618% (+55.4% high) and overstating every other pool by +6.0% to +13.7% (KUOP-SAVO 13.708939% vs 12.52%). Instead of fitting sector garnishable wage shares inside the nonlinear super-priority threshold, Response 1 wrote "Statutory surplus = max(net wage/3 − super-priority, 0); every docket row had wage/3 > super-priority (minimum active surplus EUR 30.676667/mo), so the max did not bind at row level.", misdiagnosed nonlinear zero-clipping as an exogenous July 2026 capture collapse ("From Jul 2026 Joensuu breaks sharply"), and applied an outside employer capture factor that implicitly discounted super-priority deductions. Even isolated on golden collateral and court inputs, Response 1's Step 2 error still leaves JOEN-KARJ below 32.0% External Sale.

**Why it's fair.** Section 1.2(c) of `SKO_Recovery_Valuation_Standard_2027.pdf` states the statutory first-cut super-priority waterfall and the 22.6159-month annuity factor verbatim, and super-priority orders appear across all 7 pools in `employer_garnishment_batches_2024_2026.csv` (19,040 batches) joined to `ulosotto_creditor_docket_2024_2026.csv` (60,320 rows). Response 2 recovered the exact four-sector nonlinear fit unprompted across both full history and Jul-Oct 2026, confirming the step is reachable from the shipped files alone.

**Why it takes reasoning.** No file gives worker-level remittances or sector garnishable wage shares; fixing gross surplus at net wage/3 with an outside capture multiplier passes pre-July employer batches yet breaks out-of-sample when active JOEN-KARJ super-priority saturation reaches 94.59% (leaving Response 1 +55.4% high at 5.63% versus 3.63%), whereas fitting `gamma_sector` inside `max(0, gamma_sector * W - super_priority)` closes F2 bias to 0.20% versus 67.76% for unclipped OLS.

Independence summary: both Response 1 and Response 2 made Independent step 1 unprompted (KUOP-SAVO 15.805% and 15.810% versus golden 15.79%) and solved Independent step 3's two-stage stock-flow conservation and hypoexponential PV formula unprompted (closing all 406 court-months to 0 error and exact 3,169 / 1,103 Tampere stocks; their 21.18% and 21.96% figures vs 25.28% came solely from a `dayfirst=True` date-parsing bug plus an unpinned `Q_end` denominator), landing 7/7 exact workout channels on both runs and routing the task to REDESIGN.

## Supplementary Questions

### savokarjala_recovery_model_2027.xlsx

Opening sheet `Executive_Summary` states the seven-pool workout channel call and portfolio recovery metrics with live formulas linked to `Pool_Recovery_Model`, `Collateral_Settlement_Schedule`, `Payroll_Garnishment_Schedule`, `Court_Enforcement_Schedule`, and `Sensitivity_Falsification`.

1. Projected 2027 full-portfolio 24-month net discounted cash recovery metrics (216-combination band in parentheses):
   a. Full-portfolio unweighted mean 24-month net recovery rate: 39.27% (38.89% to 39.35%).
   b. Total portfolio shortfall below the 52.0% internal-legal hurdle: 107.24 pp (107.09 to 108.67 pp).

### savokarjala_recovery_review_2027.csv

Seven rows, one per active regional credit pool sorted descending by projected 24-month net recovery rate, holding gross collateral realization, 24-month judicial PV factor, 24-month garnishment PV, net recovery rate with 216-combination band, shortfall below 52.0%, and workout channel.

2. Pool-level 2027 recovery components (primary-step bands KUOP-SAVO collateral 15.61% to 15.81%, JOEN-KARJ garnishment 3.61% to 3.64%, TAMP-PIRK judicial PV 24.15% to 25.28%), net recovery rate, shortfall, and workout channel:
   a. KOUV-KYMI (Kouvola Kymenlaakso Pool): 83.39% gross collateral realization, 67.00% 24m judicial PV factor, 9.22% 24m garnishment PV, 65.09% net recovery (band 64.74% to 65.20%), 0.00 pp shortfall, Internal Legal.
   b. VAAS-POHJ (Vaasa Ostrobothnia Pool): 76.29% gross collateral realization, 63.71% 24m judicial PV factor, 8.42% 24m garnishment PV, 57.02% net recovery (band 55.62% to 58.29%), 0.00 pp shortfall, Internal Legal.
   c. PORI-SATA (Pori Satakunta Pool): 62.16% gross collateral realization, 57.77% 24m judicial PV factor, 6.50% 24m garnishment PV, 42.40% net recovery (band 41.63% to 42.97%), 9.60 pp shortfall, Hybrid Agency.
   d. JYVA-KESK (Jyvaskyla Central Finland Pool): 54.45% gross collateral realization, 54.80% 24m judicial PV factor, 9.14% 24m garnishment PV, 38.98% net recovery (band 38.56% to 39.41%), 13.02 pp shortfall, Hybrid Agency.
   e. TAMP-PIRK (Tampere Pirkanmaa Pool): 77.48% gross collateral realization, 25.28% 24m judicial PV factor, 5.78% 24m garnishment PV, 25.36% net recovery (band 24.46% to 25.39%), 26.64 pp shortfall, External Sale.
   f. JOEN-KARJ (Joensuu North Karelia Pool): 35.18% gross collateral realization, 58.35% 24m judicial PV factor, 3.63% 24m garnishment PV, 24.15% net recovery (band 23.62% to 24.38%), 27.85 pp shortfall, External Sale.
   g. KUOP-SAVO (Kuopio North Savo Pool): 15.79% gross collateral realization, 59.15% 24m judicial PV factor, 12.52% 24m garnishment PV, 21.86% net recovery (band 21.52% to 22.05%), 30.14 pp shortfall, External Sale.

## Step-by-Step

Independent step 1: Gross collateral realization rate by regional pool

1. Filter `regional_credit_pool_master.xlsx` (`Credit_Pool_Register`) to 7 active 2027 pools (dropping 4 `DRAFT_2026` rows), exclude the three non-credit distractors (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`), resolve legacy `SK-P1`..`SK-P7` codes via `Pool_Court_Crosswalk`, and sum prior bearer mortgage deeds (`deed_rank < savo_deed_rank`) per parcel in `kiinteistorekisteri_mortgage_deeds_2021_2026.csv` (40,619 deeds) across 2,600 active accounts.
2. Because `settlement_bundle_ledger_2022_2026.csv` (4,200 bundles, 25,122 loans) reports only bundle lump sums, fit the statutory parcel-level waterfall `min(EAD, max(0, alpha_class * V - P_prior)) + u * max(0, EAD - max(0, alpha_class * V - P_prior))` by nonlinear least squares, recovering `RESIDENTIAL_APT = 0.7390`, `COMMERCIAL_RETAIL = 0.5782`, `LIGHT_INDUSTRIAL = 0.4826`, `TIMBERLAND = 0.6594`, and unsecured rate `u = 0.0604`.
3. Reject pooled historical bundle averages (KUOP-SAVO `59.40%`, F1 bias `36.84 pp`) and linear net-equity OLS `alpha * max(0, V - P_prior)` (`40.62%`, F1 bias `0.65 pp`); nonlinear waterfall deconvolution matches heavily encumbered bundles to F1 bias `0.11 pp` (RMSE `4.31 pp`).
4. Result: Gross collateral realization rates are **KUOP-SAVO 15.79%** (band 15.61% to 15.81%), KOUV-KYMI 83.39%, TAMP-PIRK 77.48%, VAAS-POHJ 76.29%, PORI-SATA 62.16%, JYVA-KESK 54.45%, and JOEN-KARJ 35.18%.

Independent step 2: 24-month discounted payroll-garnishment recovery rate by regional pool

1. Join `employer_garnishment_batches_2024_2026.csv` (19,040 monthly employer lump sums) to the quarterly debtor panel in `ulosotto_creditor_docket_2024_2026.csv` (60,320 rows, `record_scope = GARNISHMENT_PANEL`) by `employer_ytunnus` and quarter.
2. Fit sector monthly garnishable wage shares `gamma_sector` by nonlinear least squares over employer-quarter sums of the Finnish Enforcement Code waterfall `max(0, gamma_sector * W - super_priority) * [Savo / (Savo + OtherOrd)]`, recovering `MANUFACTURING = 0.2401`, `TIMBER_FORESTRY = 0.1896`, `RETAIL_HOSPITALITY = 0.1598`, and `PUBLIC_SERVICES = 0.3010`.
3. Reject pooled bank garnishment rates (JOEN-KARJ `11.58%`, F2 bias `64.45%`), pro-rata super-priority (`22.53%`, F2 bias `61.27%`), and unclipped OLS (`30.98%`, F2 bias `67.76%`); the statutory first-cut model matches heavy super-priority batches to F2 bias `0.20%` and discounts `ACTIVE_BOOK` borrowers (94.59% super-priority in JOEN-KARJ) at continuous annuity factor `22.6159` months (`r = 0.005/mo`).
4. Result: 24-month discounted payroll-garnishment recovery rates are **JOEN-KARJ 3.63%** (band 3.61% to 3.64%), KUOP-SAVO 12.52%, KOUV-KYMI 9.22%, JYVA-KESK 9.14%, VAAS-POHJ 8.42%, PORI-SATA 6.50%, and TAMP-PIRK 5.78%.

Independent step 3: 24-month judicial PV realization factor by district court

1. Aggregate `court_statutory_fee_ledger_2022_2026.tsv` (3,654 invoices) by canonical court (`Pool_Court_Crosswalk`) and month across all 58 months (`2022-01` to `2026-10`), extracting `WRIT_INTAKE` (`270 EUR`) and `AUCTION_ORDER` (`540 EUR`) transition counts alongside the 406 monthly docket rows.
2. Propagate exact monthly stock-flow conservation from the 2021-12-31 baseline split in `District_Court_Census_2021` (`Q_A(t) + Q_B(t) == month_end_total_pending_dockets(t)` to zero error on all 406 court-months), exposing that Pirkanmaa District Court (`CAR-TMP`) grew Stage A from 420 to 3169 cases (`mu_A = 0.0278/mo`) while draining Stage B from 4800 to 1103 (`mu_B = 0.0701/mo`).
3. Estimate current clearing rates by 6-month half-life EWMA and evaluate the SKO-2027-03 Section 1.2(b) two-stage 24-month PV integral, rejecting 5-year pooled single-stage velocity (TAMP-PIRK `53.95%`, F3 `75.75%`) and recent single-stage EWMA (`36.83%`, F3 `3.18%` vs golden `2.30%`).
4. Result: 24-month judicial PV realization factors are **TAMP-PIRK 25.28%** (band 24.15% to 25.28%), KOUV-KYMI 67.00%, VAAS-POHJ 63.71%, KUOP-SAVO 59.15%, JOEN-KARJ 58.35%, PORI-SATA 57.77%, and JYVA-KESK 54.80%.

Combine

1. Combine `Net_Recovery_Pct(p) = Coll_Realization(p) * Court_PV_24m(p) + Garn_PV_24m(p)` from Independent steps 1, 2, and 3 to place KOUV-KYMI (65.09%) and VAAS-POHJ (57.02%) in Internal Legal (`>= 52.0%`), PORI-SATA (42.40%) and JYVA-KESK (38.98%) in Hybrid Agency (`32.0%` to `< 52.0%`), and TAMP-PIRK (25.36%), JOEN-KARJ (24.15%), and KUOP-SAVO (21.86%) in External Sale (`< 32.0%`), for portfolio mean 39.27% and total shortfall 107.24 pp.
2. Each step independently flips its own impaired pool: dropping Independent step 1 alone lifts KUOP-SAVO to 36.55% (Hybrid Agency); dropping Independent step 2 alone lifts JOEN-KARJ to 51.51% (Hybrid Agency); dropping Independent step 3 alone lifts TAMP-PIRK to 34.31% (Hybrid Agency).
3. The tightest hurdle clearance is 5.02 pp (VAAS-POHJ), all 18 single-axis variants, all 216 Cartesian combinations (`0/216` tier flips, `0/216` rank swaps), and all 6 parameter perturbations preserve the exact channel call and rank order, with total indirect falsification error 2.61 versus 71.59 (rigorous) and 177.04 (reflex).

## Alternative Answers / Paths

Valid routes that reach the same answer:
1. Huber-loss parcel-deed waterfall deconvolution (`S1_huber`): KUOP-SAVO 21.81%, JOEN-KARJ 24.12%, TAMP-PIRK 25.37%, same seven-pool call.
2. L1/LAD parcel-deed waterfall deconvolution (`S1_lad_l1`): KUOP-SAVO 21.76%, JOEN-KARJ 24.09%, TAMP-PIRK 25.38%, same seven-pool call.
3. Huber-loss employer-batch garnishment deconvolution (`S2_huber`): KUOP-SAVO 21.86%, JOEN-KARJ 24.13%, TAMP-PIRK 25.36%, same seven-pool call.
4. Recent 2025-2026 employer-batch garnishment fit (`S2_recent_2025_2026`): KUOP-SAVO 21.84%, JOEN-KARJ 24.13%, TAMP-PIRK 25.35%, same seven-pool call.
5. Four-month half-life EWMA two-stage court clearing (`S3_ewma_hl4`): KUOP-SAVO 21.76%, JOEN-KARJ 24.13%, TAMP-PIRK 24.90%, same seven-pool call.
6. Post-break 2025-2026 stationary two-stage court clearing (`S3_post_break_2025_2026`): KUOP-SAVO 22.03%, JOEN-KARJ 23.90%, TAMP-PIRK 25.00%, same seven-pool call.

Tempting wrong approaches:
1. Linear net-equity bundle OLS, unclipped employer-batch OLS, and recent single-stage court EWMA (`rigorous` route): assigns zero pools to External Sale (pools 36.94% to 66.21%); ruled out by the three indirect falsification checks (F1 `0.65 pp` vs `0.11 pp`, F2 `67.76%` vs `0.20%`, F3 `3.18%` vs `2.30%`, sum `71.59` vs `2.61`).
2. Pooled historical bundle realization, pooled historical garnishment rates, and 5-year pooled single-stage court velocity (`reflex` route): assigns zero pools to External Sale (pools 42.00% to 52.35%); ruled out by the three indirect falsification checks (F1 `36.84 pp`, F2 `64.45%`, F3 `75.75%`, sum `177.04`).
