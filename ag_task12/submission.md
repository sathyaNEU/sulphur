# ag_task12: Savo-Karjala Osuusluotto 2027 Distressed-Credit Recovery Valuation & Workout Allocation

## Final Recommendation

Do not retain all seven regional distressed-credit pools for internal legal or hybrid agency workout. Under Credit Risk Standard SKO-2027-03 (Internal Legal >= 58%, Hybrid Agency 35% to < 58%, External Sale < 35%), retain exactly two pools in **Internal Legal**: **KOUV-KYMI** (Kouvola Kymenlaakso Pool, **74.42%**, band 73.92% to 74.52%) and **VAAS-POHJ** (Vaasa Ostrobothnia Pool, **65.39%**, band 64.98% to 65.80%). Assign two pools to **Hybrid Agency** placement: **PORI-SATA** (Pori Satakunta Pool, **51.45%**, band 50.34% to 52.46%) and **JYVA-KESK** (Jyvaskyla Central Finland Pool, **39.70%**, band 37.76% to 41.10%). Package three impaired pools for immediate 2027 **External Sale**: **TAMP-PIRK** (Tampere Pirkanmaa Pool, **30.24%**, band 24.67% to 32.78%), **JOEN-KARJ** (Joensuu North Karelia Pool, **21.08%**, band 20.20% to 22.90%), and **KUOP-SAVO** (Kuopio North Savo Pool, **10.73%**, band 9.78% to 15.54%). Book a full-portfolio unweighted mean 24-month net discounted cash recovery rate of **41.86%** (band 40.58% to 43.23%), with an Internal Legal group mean of **69.90%**, a Hybrid Agency group mean of **45.57%**, an External Sale group mean of **20.68%**, and a total recovery shortfall below the 58% internal-legal hurdle of **136.80 pp** (band 126.57 to 145.69 pp).

This allocation rejects both the unadjusted gross book route (which places all seven pools in Internal Legal at 81.50% to 98.00%) and the standard analytical route combining the clean first-mortgage auction baseline (skipping lien-registry stratification), origination-employment solvent baseline garnishment loss (skipping PRH insolvency matching), and 6-year pooled district-court enforcement velocity (which places all seven pools in Internal Legal at 59.62% to 81.83%). Across all 18 specification variants, all 216 Cartesian combinations (0/216 tier flips, 0/216 rank swaps), and all 6 stream perturbations (0/6 flips), every pool holds its exact workout channel and descending recovery rank.

## How is each model stumped?

(Pre-platform design expectation; to be updated from saved platform runs after `/triage-runs`.)

Three independent analytical judgments across six interlinked Finnish distressed-credit datasets defeat both direct and standard pooled routes while remaining completely pinned by production data and F1-F3 audits:

1. **Cross-collateralized co-obligor senior lien inheritance (S1, opens KUOP-SAVO):** Checking only standalone borrower liens misses cross-collateralized co-obligor master facilities holding rank-1 senior mortgages on the same `pledged_asset_id` (59.67% of `KUOP-SAVO` EAD, empirical liquidation haircut 47.02%). Dropping S1 alone lifts `KUOP-SAVO` from 10.73% (External Sale) to 46.80% (Hybrid Agency), misses C1 (39.20%), and degrades F1 liquidated haircut RMSE from 3.27 pp to 30.03 pp.

2. **Linked employer bankruptcy (`KONKURSSI`) and restructuring (`SANEERAUS`) garnishment loss (S2, opens JOEN-KARJ):** Origination employment shows every borrower employed, but joining `employer_ytunnus` to the PRH insolvency docket exposes 36.25% `KONKURSSI` (loss rate 91.90%) and 45.99% `SANEERAUS` (loss rate 72.10%) EAD in `JOEN-KARJ`. Dropping S2 alone lifts `JOEN-KARJ` from 21.08% (External Sale) to 49.49% (Hybrid Agency), misses C2 (31.05%), and degrades F2 garnishment RMSE from 3.13 pp to 54.38 pp.

3. **Recency-weighted post-reform district-court enforcement velocity drift (S3, opens TAMP-PIRK):** Pooling 2021-2026 remittances masks Pirkanmaa District Court's post-2024 slowdown from 56.35 to 11.87 per 1,000 EUR/month (6-year pooled mean 37.68). Dropping S3 alone lifts `TAMP-PIRK` from 30.24% (External Sale) to 49.80% (Hybrid Agency), misses C3 (45.18%), and degrades F3 closed court velocity RMSE from 3.28 to 15.74 per 1,000 EUR/month.

## Supplementary Questions

### 1. Projected 2027 24-Month Net Discounted Cash Recovery Rate and Workout Channel by Credit Pool

| Rank | Pool Code | Regional Credit Pool | Gross Book (%) | C1 Lien Haircut (%) | C2 Insolvency Loss (%) | C3 Velocity Discount (%) | Net Recovery (%) | Cross-Spec Band (%) | Shortfall < 58% (pp) | Workout Channel |
|---:|---|---|---:|---:|---:|---:|---:|---|---:|---|
| 1 | KOUV-KYMI | Kouvola Kymenlaakso Pool | 98.00 | 6.51 | 5.49 | 11.58 | **74.42** | 73.92 to 74.52 | 0.00 | **Internal Legal** |
| 2 | VAAS-POHJ | Vaasa Ostrobothnia Pool | 91.50 | 8.28 | 5.03 | 12.81 | **65.39** | 64.98 to 65.80 | 0.00 | **Internal Legal** |
| 3 | PORI-SATA | Pori Satakunta Pool | 98.00 | 15.18 | 9.56 | 21.82 | **51.45** | 50.34 to 52.46 | 6.55 | **Hybrid Agency** |
| 4 | JYVA-KESK | Jyvaskyla Central Finland Pool | 97.00 | 19.61 | 11.39 | 26.30 | **39.70** | 37.76 to 41.10 | 18.30 | **Hybrid Agency** |
| 5 | TAMP-PIRK | Tampere Pirkanmaa Pool | 98.00 | 12.85 | 9.74 | 45.18 | **30.24** | 24.67 to 32.78 | 27.76 | **External Sale** |
| 6 | JOEN-KARJ | Joensuu North Karelia Pool | 86.20 | 16.63 | 31.05 | 17.45 | **21.08** | 20.20 to 22.90 | 36.92 | **External Sale** |
| 7 | KUOP-SAVO | Kuopio North Savo Pool | 81.50 | 39.20 | 11.83 | 19.74 | **10.73** | 9.78 to 15.54 | 47.27 | **External Sale** |

### 2. Channel Averages, Full-Portfolio Mean Recovery, and Total Shortfall Below 58% Hurdle

| Summary Metric | Golden Value | 216-Combo Cross-Spec Band | Definition / Scope |
|---|---:|---|---|
| External Sale Group Mean | **20.68%** | 18.38% to 23.59% | Unweighted mean of TAMP-PIRK, JOEN-KARJ, KUOP-SAVO |
| Hybrid Agency Group Mean | **45.57%** | 44.28% to 46.48% | Unweighted mean of PORI-SATA, JYVA-KESK |
| Internal Legal Group Mean | **69.90%** | 69.45% to 70.13% | Unweighted mean of KOUV-KYMI, VAAS-POHJ |
| Full-Portfolio Mean Recovery | **41.86%** | 40.58% to 43.23% | Unweighted mean across all 7 active credit pools |
| Total Recovery Shortfall (< 58% Hurdle) | **136.80 pp** | 126.57 to 145.69 pp | Sum of max(0, 58 - Net Recovery) across all 7 active pools |

## Critical Components

1. **Kuopio North Savo Collateral Lien Haircut (`KUOP-SAVO`, C1):** **39.20%** (216-combo band 34.89% to 39.50%), reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` (`Executive_Summary`, `Pool_Recovery_Model`, `CoObligor_Lien_Audit`).
2. **Joensuu North Karelia Employer-Insolvency Garnishment Loss (`JOEN-KARJ`, C2):** **31.05%** (216-combo band 29.88% to 31.17%), reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` (`Executive_Summary`, `Pool_Recovery_Model`, `Employer_Insolvency_Audit`).
3. **Tampere Pirkanmaa Court Enforcement Velocity Discount (`TAMP-PIRK`, C3):** **45.18%** (216-combo band 42.73% to 50.19%), reported in `savokarjala_recovery_review_2027.csv` and `savokarjala_recovery_model_2027.xlsx` (`Executive_Summary`, `Pool_Recovery_Model`, `Court_Velocity_Model`).

## Step-by-Step Solution

### Step 1: Six-Table Conformance, Legacy Identifier Crosswalk, and Version Hygiene (R1)

Parse all ten operational and governance files as of 2026-10-31 while excluding the three non-credit cooperative distractors (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, and `headquarters_it_licenses_2026.json`). Filter `regional_credit_pool_master.xlsx` (`Credit_Pool_Register`) to `register_status = ACTIVE`, retaining 7 active 2027 pools and excluding 4 superseded `DRAFT_2026` rows. Resolve legacy pre-2024 pool codes (`SK-P1` to `SK-P7`) and legacy court codes (`KO-01` to `KO-07`) via `Pool_Court_Crosswalk`, and normalize pre-cutover `DD-MM-YYYY` and post-cutover `YYYY-MM-DD` date strings uniformly. This yields 25,040 delinquent ledger rows (2,504 active distressed accounts as of 2026-10-31, 10,016 legacy-coded historical rows), 5,446 collateral lien filings (4,178 legacy-coded), 1,266 closed 2024-2025 judicial foreclosure auction realizations, 420 PRH corporate employer records, 1,252 Ulosottolaitos payroll-garnishment remittance advices, 22,785 monthly district-court remittance rows (11,737 legacy-coded), and 161 quarterly district-court caseload and backlog observations.

### Step 2: Cross-Collateralized Co-Obligor Senior Lien Haircut (R2, S1 -> C1)

Group `collateral_lien_registry_2024_2026.csv` by `pledged_asset_id` to detect every prior-dated senior mortgage held outside Savo-Karjala. On co-obligor cross-collateralized loans, Savo-Karjala's own borrower record shows `borrower_lien_rank = 1`, yet an earlier-registered `COOBLIGOR_MASTER_FACILITY` senior mortgage under a sibling `borrower_id` encumbers the exact same `pledged_asset_id`. Join `foreclosure_liquidation_log_2024_2026.tsv` on `pledged_asset_id` to estimate empirical liquidation haircuts `1 - net_liquidation_proceeds / gross_collateral` across clean pledges, same-borrower senior liens, and co-obligor senior liens, then weight by active distressed `ead_eur_k`. In `KUOP-SAVO`, cross-collateralized co-obligor senior liens encumber 59.67% of EAD (haircut 47.02%), alongside 25.00% same-borrower senior liens (42.65%) and 15.34% clean pledges (3.13%), producing C1 = **39.20%** (band 34.89% to 39.50%), versus `3.13%` under the clean first-mortgage baseline (understatement of `36.07 pp`) and `13.01%` when checking borrower-level lien rank alone without sibling co-obligor encumbrances.

### Step 3: Linked Employer-Insolvency Payroll-Garnishment Loss (R3, S2 -> C2)

Join each active distressed account's `employer_ytunnus` to `prh_employer_insolvency_register_2026.csv` to recover current PRH legal standing (`SOLVENT`, `KONKURSSI`, `SANEERAUS`), and join `payroll_garnishment_remittances_2025_2026.csv` on `employer_ytunnus` to estimate empirical garnishment shortfall rates `1 - remitted / ordered` by employer insolvency status. Multiply each pool's EAD-weighted garnishment shortfall rate by `garnishment_base_share_pct` from `Credit_Pool_Register`. In `JOEN-KARJ` (garnishment base share 46.00%), 36.25% of EAD links to `KONKURSSI` bankrupt employers (loss rate 91.90%) and 45.99% links to `SANEERAUS` restructuring employers (loss rate 72.10%), driving blended garnishment loss rate 67.50% and C2 = **31.05%** (band 29.88% to 31.17%), versus `2.64%` under the origination-employment solvent baseline (understatement of `28.41 pp`) and `17.01%` when flagging `KONKURSSI` alone while ignoring `SANEERAUS`.

### Step 4: Recency-Weighted Post-Reform District-Court Velocity Discount (R4, S3 -> C3)

Aggregate `enforcement_remittance_ledger_2021_2026.csv` by canonical district court and calendar month across all 70 months (2021-01 to 2026-10) to measure monthly enforcement hazard `v_t = sum(monthly_remitted) / sum(open_docket_ead)`, cross-checked against rising docket backlogs in `district_court_case_intake_2021_2026.csv`. Fit exponentially recency-weighted velocity (6-month half-life EWMA; confirmed across 4m/8m half-lives, 12m/18m recent windows, and 24m local-linear trend) and apply Standard SKO-2027-03 Section 1.2(c) with `r = 0.005` per month over 24 months: `C3_p = court_share_pct * (1 - (v / (v + r)) * (1 - exp(-24 * (v + r))))`. In `TAMP-PIRK` (`CAR-TMP`, court share 59.00%), Pirkanmaa's pending docket backlog rose from 334 in 2021-Q1 to 778 in 2026-Q3 while remittance velocity slowed from 56.35 to 11.87 per 1,000 EUR/month (24m PV factor 0.2343), producing C3 = **45.18%** (band 42.73% to 50.19%), versus `25.61%` under the 6-year pooled velocity (understatement of `19.56 pp`) and `31.55%` when only dropping 2021-2022.

### Step 5: Out-of-Sample Empirical Falsification Diagnostics (R5: F1, F2, F3)

All three blind models are validated out-of-sample on native-unit transaction holdouts: **F1** (2025H2 closed judicial auctions in `foreclosure_liquidation_log_2024_2026.tsv`) yields lot-level RMSE **3.27 pp** vs `30.03 pp` (clean first-mortgage baseline) and `22.99 pp` (same-borrower lien rank only); **F2** (2026 remittance advices in `payroll_garnishment_remittances_2025_2026.csv`) yields case-level RMSE **3.13 pp** vs `54.38 pp` (origination-employment solvent baseline) and `32.77 pp` (`KONKURSSI` only); **F3** (walk-forward 2026-05 to 2026-10 monthly velocities in `enforcement_remittance_ledger_2021_2026.csv`) yields RMSE **3.28** vs `15.74` (6-year pooled) and `11.02` (2023-2026 unweighted) per 1,000 EUR/month. Composite out-of-sample error is **1.00 times** for the golden specification versus **6.95 times** (one-fact shortcuts), **10.44 times** (reflex standard), **14.94 times** (direct gross book), and **8.84 times** (worst-case stress over-correction).

### Step 6: Net Recovery Assembly, Robustness Verification, and Exclusion of Rival Conclusions (R6-R8)

Combining `Net_Recovery_Pct_p = Gross_Book_Potential_p - C1_p - C2_p - C3_p` orders the seven Finnish credit pools strictly from **KOUV-KYMI (74.42%)** and **VAAS-POHJ (65.39%)** [Internal Legal], through **PORI-SATA (51.45%)** and **JYVA-KESK (39.70%)** [Hybrid Agency], down to **TAMP-PIRK (30.24%)**, **JOEN-KARJ (21.08%)**, and **KUOP-SAVO (10.73%)** [External Sale]. The tightest hurdle margin is `4.70 pp` (`JYVA-KESK`). Across all 18 variants, all 216 Cartesian combinations (`0/216` tier flips, `0/216` rank swaps), and all 6 stream perturbations (`0/6` flips), no alternative channel designation or pool ranking survives both Standard SKO-2027-03 and the F1-F3 out-of-sample transaction holdouts.
