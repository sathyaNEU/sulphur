# task34: Svealand Kredit- och Handelsbank 2027 SEK 900M SME Credit Expansion Allocation (Architecture 5)

- **Task:** `task34` (Architecture 5, surgical Step-1-only legal upgrade on 2026-12-12 after Architecture 4 passed Holistic Audit v6 at 5/5 and stumped Response 1 at 22.5/100 / 0.08 holistic, replacing Step 1's closed OS-02/OS-27 mechanism with genuinely open `uncounted_state_rebuilt_from_own_cycle` while preserving proven 0/25 open Steps 2 and 3 100% byte-for-byte)
- **Domain / Subdomain:** `banking-credit-financial-risk` / `credit-scoring-pd-modeling`
- **Analysis type / Answer shape / Weight:** `forecasting` / `allocation-sensitivity` (shape 05) / `synthesis`
- **World:** Svealand Kredit- och Handelsbank AB (Sweden, SEK), seven regional SME commercial desks: Uppsala (`UPP`), Linkoping (`LNK`), Malmo (`MLM`), Umea (`UME`), Orebro (`ORB`), Jonkoping (`JNK`), and Karlstad (`KRL`)
- **Decision:** Allocate the SEK 900 million 2027 SME credit-expansion budget in three equal SEK 300 million sleeves to the top three regional desks clearing the 200 bps minimum 2027 risk-adjusted net credit spread screen under `SKH-2027-CAF`, naming the closest runner-up
- **Golden call:** Fund **Uppsala (`UPP`, 267.97 bps)**, **Linkoping (`LNK`, 263.98 bps)**, and **Malmo (`MLM`, 260.04 bps)**; closest runner-up **Umea (`UME`, 216.04 bps)**
- **Core proof:** `task34/generator/core.py` (`SEED = 3404`), `CORE PASS level 5` (37/37 checks pass; 0/2,535 Cartesian variant flips; 5/5 multi-seed call stability across seeds 3404 to 3408 with frozen margins; SHA256 of Steps 2 and 3 lines 100% byte-identical to Architecture 4: `3efba4d97bca8e06c1e9c2bf6f3c8cb060a6d69d376d7fa8bccbca27ed4995fd`)

## Stump core

### core.py printed tables (`SEED = 3404`)

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| JNK | top-k | 176.00 | 10.88 | 355.59 | 428.4 | 328.1 | forced |
| KRL | top-k | 182.03 | 22.37 | 311.11 | 298.6 | 282.3 | S3 |
| LNK | top-k | 263.98 | 7.06 | 165.45 | 165.6 | 207.7 | S2 |
| MLM | top-k | 260.04 | 8.97 | 193.17 | 178.1 | 212.7 | forced |
| ORB | top-k | 183.96 | 15.44 | 374.58 | 296.9 | 310.9 | S1 |
| UME | top-k | 216.04 | 5.15 | 83.92 | 67.41 | 159.7 | forced |
| UPP | top-k | 267.97 | 6.05 | 158.35 | 124.0 | 205.6 | forced |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_ORB | step1 | 10.053 | 9.680 to 10.720 | moves | - | - | lost |
| F1_UPP | step1 | 2.183 | 2.142 to 2.390 | moves | - | - | lost |
| F2_JNK | step2 | 12.378 | 11.679 to 12.761 | - | moves | - | lost |
| F2_LNK | step2 | 1.952 | 1.739 to 2.266 | - | moves | - | lost |
| F3_KRL | step3 | 10.569 | 8.932 to 11.795 | - | - | moves | lost |
| F3_MLM | step3 | 3.289 | 2.814 to 3.536 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (`LNK`, `MLM`, `UPP`) | 100 |
| step1 lost alone | wrong (`JNK`, `MLM`, `ORB`) | 60 |
| step2 lost alone | wrong (`JNK`, `MLM`, `UPP`) | 60 |
| step3 lost alone | wrong (`KRL`, `LNK`, `UPP`) | 60 |
| step1 and step2 lost | wrong (`JNK`, `MLM`, `ORB`) | 35 |
| step1 and step3 lost | wrong (`JNK`, `KRL`, `ORB`) | 35 |
| step2 and step3 lost | wrong (`JNK`, `KRL`, `UPP`) | 35 |
| S1 fixed alone | wrong (`JNK`, `KRL`, `UPP`) | 35 |
| S2 fixed alone | wrong (`JNK`, `KRL`, `ORB`) | 35 |
| S3 fixed alone | wrong (`JNK`, `MLM`, `ORB`) | 35 |
| reflex route (every stump lost) | wrong (`JNK`, `KRL`, `ORB`) | 10 |
| rigorous standard route | wrong (`JNK`, `KRL`, `ORB`) | 10 |
| calibrated run route | wrong (`JNK`, `KRL`, `ORB`) | 10 |
| cutoff run route | wrong (`JNK`, `KRL`, `ORB`) | 22.5 |
| generous run route | wrong (`LNK`, `MLM`, `UME`) | 10 |
| hedge run route | wrong (`JNK`, `KRL`, `ORB`) | 10 |

Last line of `python3 task34/generator/core.py`: `CORE PASS level 5  task34`

Unobserved part: Three strictly independent latent quantities across three disjoint credit archives determine each regional desk's 2027 risk-adjusted net credit spread: (1) S1 (`axis=unit`, Archive 1, SME Working-Capital Overdraft book, open lesson `uncounted_state_rebuilt_from_own_cycle`): each SME's year-end 31 December operating-account overdraft balance (`u_snap = net_drawn_sek / committed_limit_sek`) omits off-ledger accrued trade-supplier batch payables and Skatteverket VAT/payroll tax liabilities accumulated since the borrower's own recurring clearing dates (`a_sup = r_sup * s_sup / L` and `a_tax = r_tax * s_tax / L`); because customer receipts steadily pay down the overdraft between clearings while off-ledger payables accrue one-for-one (`d(u_snap)/d(a_accrued) = -1.001`), late-December clearers (`UPP`) appear heavily utilized (`u_snap ~ 0.65`) despite low true peak leverage (`0.72`), whereas mid-October clearers with high clearing turnover (`ORB`) appear lightly utilized (`u_snap ~ 0.40`) despite stretched peak leverage (`1.08`). (2) S2 (`axis=what`, Archive 2, Active SME Term-Loan book, open lesson `transitions_inflated_by_response_error`, frozen byte-for-byte from Arch 4): true quarterly latent credit state `Z_q in {G1..G4}` is masked by symmetric ordinal rating misclassification noise that was uniformly low in 2022-2025 (`eps_0 = 0.035`) and diverged sharply across regions in 2026 (`LNK = 0.59`, `JNK = 0.56`, `UME = 0.44` vs `ORB = 0.04`, `KRL = 0.05`). (3) S3 (`axis=when`, Archive 3, Commercial Real Estate SPV book, open lesson `response_before_the_trigger`, frozen byte-for-byte from Arch 4): true SPV cross-default risk is driven by parent holding-group consolidated unrefinanced debt maturity walls peaking 3 to 15 months ahead (`dq = 5..7`, `2028 Q1-Q3`), whereas `2027 Q1-Q2` walls on performing year-end 2026 SPVs have already survived their pre-maturity cliff.

Instruments: (1) S1: `wc_closed_book_2022_2025.csv` (22,280 closed loan-year snapshots with 31 December net overdraft draw, committed limit, UC score, equity ratio, and realized next-12-month 2023-2026 default) and `wc_active_book_2026q4.csv` (7,510 active 31 Dec 2026 SME overdraft lines with no 2027 default labels) paired with transaction-grain `wc_clearing_flows_2022_2026.csv` (dated `SUPPLIER_SETTLEMENT`, `TAX_REMITTANCE`, and `OPERATING_RECEIPT` bank clearing entries) plus `macro_credit_index_2022_2027.csv` (`M_2027 = 0.00`). Read raw, `wc_closed_book_2022_2025.csv` files `UPP = 5.188%`, `ORB = 2.836%` (reflex) and raw historical means file `('JNK', 'KRL', 'ORB')`. (2) S2: `tl_quarterly_ratings_2022_2025.csv` (109,353 labelled loan-years identifying latent `T4` and `d_latent`) paired with `tl_quarterly_ratings_2026.csv` (28,775 active 4-quarter grade paths without 2027 labels); read raw, Q4 empirical grade PDs file `LNK = 4.692%`, `JNK = 8.806%`. (3) S3: `cre_spv_history_2022_2025.csv` (34,688 SPV-years) and `cre_spv_book_2026q4.csv` (8,672 active SPVs) linked via `parent_group_register.csv` and `nordic_debt_maturity_schedule.csv` (`dq = 1..8`); read raw, standalone SPV metrics file `MLM = 6.950%`, `KRL = 4.484%`.

Referee: Three native historical archive falsification diagnostics (`observes_target = False`), combined as composite mean absolute error (truth `0.000 pp`; golden `0.314 pp` vs direct `6.15 pp` [19.6x], reflex `6.91 pp` [22.0x], rigorous `4.45 pp` [14.2x], one_fact `5.67 pp` [18.1x], generous `16.6 pp` [52.9x]). Individually: F1 (WC 2022-2025 closed book, matched inside `0.20 <= u_snap <= 0.80`, high-accrual `a_tot >= 0.50` vs low-accrual `a_tot <= 0.15` default gap): observed `5.65 pp`, golden `5.47 pp` (err `0.184 pp`) vs reflex `-2.53 pp` (`44.5x`), rigorous `2.81 pp` (`15.4x`), one_fact `0.14 pp` (`30.0x`), plus closed-book conservation slope `d(u_snap)/d(a_accrued) = -1.001` (theory `-1.000`). F2 (TL 2026 Chapman-Kolmogorov 2-step excess diagonal return on `LNK`/`JNK`): observed `2.20 pp`, golden `2.80 pp` (err `0.597 pp`) vs reflex/rigorous/one_fact `0.00 pp` (`3.7x`). F3 (CRE 2022-2025 next-year-Q1Q3 vs same-year-Q1Q2 parent shortfall default gap): observed `10.60 pp`, golden `10.44 pp` (err `0.160 pp`) vs reflex `0.25 pp` (`64.8x`), rigorous `2.29 pp` (`52.1x`), one_fact `1.31 pp` (`58.2x`).

Strongest standard route: Rigorous standard design combines (1) a region-FE working-capital logistic scorecard adding full annual clearing-flow ratios (`ann_sup_L`, `ann_tax_L`), settlement counts (`n_sup`, `n_tax`), mean batch sizes (`mb_sup_L`, `mb_tax_L`), and trailing December 30-day clearing outflows (`dec_out_L`) (`UPP = 3.445%`, `ORB = 5.458%`), (2) a 4-quarter lagged logistic scorecard on `(Y_Q1..Y_Q4)` trained on 2022-2025 TL cohorts (`LNK = 3.513%`, `JNK = 7.853%`), and (3) a parent-joined same-year (`Q1-Q4 2027`) refinancing-shortfall logistic scorecard on CRE (`MLM = 6.010%`, `KRL = 5.045%`). It passes historical regional calibration cleanly, yet misses ALL 6 graded step figures, files the inverted call `('JNK', 'KRL', 'ORB')`, is refuted by F1/F2/F3 (composite MAE `4.45 pp` vs `0.314 pp`), and earns **10/100** on the v6 rubric.

Said out loud: (1) S1: even told "year-end SME working-capital overdraft snapshots omit off-ledger accrued trade-supplier and Skatteverket VAT liabilities accumulated since each borrower's own recurring clearing dates", four dependent steps remain (parse multi-rail transaction dates per borrower, estimate firm-specific daily accrual run-rates normalized by committed limit for both supplier and VAT rails, reconstruct `u_rebuilt = u_snap + a_sup + a_tax`, and estimate the 2027 PD model); the obvious one-step fix (adding raw elapsed days `s_sup, s_tax` to the scorecard) fails because low-turnover `UME` also has long elapsed days while high-turnover `ORB` carries 5x higher accrued debt per day, filing `UPP = 2.632%`, `ORB = 4.605%`, wrong call `('MLM', 'ORB', 'UPP')`, and `0%` of step 1; rebuilding supplier accruals while omitting VAT also fails (`UPP = 3.745%`, `ORB = 4.696%`). (2) S2: even told about diverging 2026 symmetric rating noise, 4-quarter rounded median grade suffers inward boundary truncation on `G1`/`G4` and files `LNK = 2.700%`, `JNK = 6.603%`, wrong call `('JNK', 'MLM', 'UPP')`, and `0%` of step 2. (3) S3: even told about parent-group debt walls, raw 24-month parent maturities over assets lump survived `Q1-Q2 2027` walls with lethal `Q1-Q3 2028` walls and file `MLM = 6.064%`, `KRL = 5.971%`, wrong call `('KRL', 'LNK', 'UPP')`, and `0%` of step 3.

Worth: All three stumps clear 4.5x their member's full 54-variant family spread and open three distinct open members: S1 opens `ORB` (worth **164.2 bps**, **10.6x** `ORB` family spread `15.44 bps`; flips `ORB` from `183.96` OUT to `348.15` IN; `F1_ORB` band `9.680 to 10.720%`); S2 opens `LNK` (worth **57.5 bps**, **8.2x** `LNK` family spread `7.06 bps`; flips `LNK` from `263.98` IN to `206.44` OUT; `F2_LNK` band `1.739 to 2.266%`); S3 opens `KRL` (worth **102.2 bps**, **4.6x** `KRL` family spread `22.37 bps`; flips `KRL` from `182.03` OUT to `284.26` IN; `F3_KRL` band `8.932 to 11.795%`).

Regimes: Second stump structure with two-sided error behavior on all three hard steps: S1 lost alone calls `('JNK', 'MLM', 'ORB')` while S1 over-corrected alone (adding full cycle batch sizes onto `u_snap`, double-counting already-settled balances on `UPP`) calls `('MLM', 'ORB', 'UME')`; S2 lost alone calls `('JNK', 'MLM', 'UPP')` while S2 over-corrected alone (uniform `eps = 0.66` inversion) calls `('JNK', 'MLM', 'UPP')`; S3 lost alone calls `('KRL', 'LNK', 'UPP')` while S3 over-corrected alone (`b_gap x 2.20`) calls `('MLM', 'UME', 'UPP')`.

Sharp: (S1) Wrong route passes 2022-2025 regional calibration and uses full annual clearing aggregates + Dec 30d outflows; right route commits to exact cycle-accrual conservation (`d(u_snap)/d(a) = -1.001`) checked by F1; evidence sits in transaction-grain clearing ledger; correction flips sign between `UPP` (overstated by +3.0 pp) and `ORB` (understated by -7.2 pp); owns `F1_UPP`, `F1_ORB` in Step 1. (S2) Wrong route gets 0.857 AUC on 2022-2025 LOO CV; right route fits desk-specific 4-state HMM symmetric emissions checked by F2 (`delta LL = 3,807.50` over Gaussian-binned); evidence sits in 256 4-quarter paths across 2026; flips sign between `LNK` and `JNK`; owns `F2_LNK`, `F2_JNK` in Step 2. (S3) Wrong route improves OOS log-loss on `Q1-Q4` bullets; right route fits 8-quarter lead-time shortfall hazard checked by F3 (`LR gain = 1,451.86`); evidence sits in parent register + Nordic maturity schedule; flips sign between `MLM` and `KRL`; owns `F3_MLM`, `F3_KRL` in Step 3. Across all `15 x 13 x 13 = 2,535` Cartesian variant combinations, there are **0 call flips**, minimum 3rd-vs-4th clearance is **37.43 bps** (golden gap `44.00 bps`), nearest member margin/spread ratio is **3.49x** (`KRL` 3.49x, `MLM` 4.90x, `ORB` 4.93x, `LNK` 6.79x, `JNK` 7.72x, `UME` 8.55x, `UPP` 8.59x), and **5/5** seeds (`3404..3408`) with frozen margins call `('LNK', 'MLM', 'UPP')`.

Earns: v6 rubric pricing (`15 REC + 25 step1 + 25 step2 + 25 step3 + 10 IF = 100`): golden **100**; each single hard step lost alone **60**; every pair of two hard steps lost **35** (<= 45 bar); each single stump fixed alone on reflex **35**; reflex route **10** (<= 35 bar); rigorous standard route **10**; calibrated route **10**; cutoff route **22.5**; generous route **10**; hedge route **10**.

### Frozen regional table (`SEED = 3404`, Architecture 5)

| Region | Margin (bps) | WC PD (%) | TL PD (%) | CRE PD (%) | Golden Net Spread (bps) | Family Spread (bps) | Reflex (bps) | Rigorous (bps) | Calibrated (bps) | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| UPP (Uppsala) | 448.7 | 2.183 | 2.859 | 4.228 | 267.97 | 6.05 | 158.35 | 205.6 | 78.45 | Fund (SEK 300M) |
| LNK (Linkoping) | 491.1 | 4.488 | 1.952 | 5.002 | 263.98 | 7.06 | 165.45 | 207.7 | 215.7 | Fund (SEK 300M) |
| MLM (Malmo) | 505.0 | 5.350 | 3.238 | 3.289 | 260.04 | 8.97 | 193.17 | 212.7 | 215.9 | Fund (SEK 300M) |
| UME (Umea) | 391.2 | 2.642 | 3.751 | 2.159 | 216.04 | 5.15 | 83.92 | 159.7 | 104.5 | Runner-up |
| ORB (Orebro) | 623.2 | 10.053 | 4.297 | 7.161 | 183.96 | 15.44 | 374.58 | 310.9 | 359.0 | Decline |
| KRL (Karlstad) | 603.9 | 6.467 | 4.628 | 10.569 | 182.03 | 22.37 | 311.11 | 282.3 | 310.4 | Decline |
| JNK (Jonkoping) | 753.7 | 8.536 | 12.378 | 7.356 | 176.00 | 10.88 | 355.59 | 328.1 | 425.9 | Decline |

## Build brief

World: Svealand Kredit- och Handelsbank AB (Sweden, SEK), preparing for its annual 2027 capital-allocation Board decision placing a SEK 900 million 2027 SME credit-expansion budget across three equal SEK 300 million regional sleeves. Personas (all vetted via `guard.py names` with 0 issues): Oscar Berg (Chief Credit Risk Officer), Marie Stromberg (Head of Commercial Credit Modelling), Malte Lindqvist (Regional Corporate Banking Director, replacing Arch 4's Kenneth Larsson), and Dagmar Hansson (Head of Credit Risk Validation). Setting date: January 2027 (no timestamps or references after January 2027).

Frozen: Stage 3 MUST import `world_wc(SEED, return_events=True)`, `world_tl(SEED)`, `world_cre(SEED)`, `SEED = 3404`, `W_WC = 0.35`, `W_TL = 0.35`, `W_CRE = 0.30`, `LGD_WC = 0.65`, `LGD_TL = 0.60`, `LGD_CRE = 0.56`, `HURDLE_BPS = 200.0`, `BUDGET_SEKM = 900.0`, `SLEEVE_SEKM = 300.0`, `TOP_K = 3`, and the exact filed margins (`UPP 448.7, LNK 491.1, MLM 505.0, UME 391.2, ORB 623.2, JNK 753.7, KRL 603.9` bps) directly from `task34/generator/core.py`. Do NOT redraw any random stream, alter any parameter, or shift any graded figure or band (`F1_UPP` 2.183% [2.142 to 2.390], `F1_ORB` 10.053% [9.680 to 10.720], `F2_LNK` 1.952% [1.739 to 2.266], `F2_JNK` 12.378% [11.679 to 12.761], `F3_MLM` 3.289% [2.814 to 3.536], `F3_KRL` 10.569% [8.932 to 11.795]). Steps 2 and 3 MUST remain 100% byte-identical in simulation logic and data outputs to Architecture 4.

Files: Cut 13+ usable input files across 4+ categories under `target/`, deliberately keeping `0/6` house-template tells (`guard.py surface`: NO `standard/charter/manual/policy/protocol` in PDF filename, NO `REGIONAL_CROSSWALK` tab/file, NO `DRAFT_2026` boilerplate plan workbook, NO hyphenated regional codes):
1. `SKH_2027_SME_Credit_Allocation_Brief.pdf` (governing Board allocation brief, Word/LibreOffice PDF, pinning the SEK 900M / three SEK 300M equal-sleeve rule, the 200 bps minimum net credit spread screen, the `NetSpread_b = Margin_b - 100 * (0.35*0.65*PD_WC + 0.35*0.60*PD_TL + 0.30*0.56*PD_CRE)` identity, the 12-month 90-dpd default definition on performing year-end exposures, and exact data-field definitions including operating-account `net_drawn_sek = drawn_overdraft_sek - operating_cash_sek`, without naming any statistical method).
2. `book_parameters_2027.xlsx` (tabs `DESK_MARGINS`, `SLEEVE_WEIGHTS_LGD`, `MACRO_BASELINE_2027` with `M_2027 = 0.00`; NO `REGIONAL_CROSSWALK` sheet and NO `DRAFT_2026` rows).
3. `portfolio_review_2026.pdf` (prior-period 2025-2026 operational review memo from Malte Lindqvist summarizing raw historical regional default averages as operational context, explicitly NOT endorsing them as 2027 forecasts).
4. `wc_closed_book_2022_2025.csv` (large messy CSV, 22,280 deduplicated rows + ~1.2% Layer 1 duplicate export rows and case/whitespace region aliases: `facility_id`, `firm_id`, `region_desk`, `snapshot_year` 2022-2025, `performance_year` 2023-2026, `snapshot_date` `YYYY-12-31`, `committed_limit_sek`, `net_drawn_sek`, `uc_score_z`, `equity_ratio_z`, `default_12m`).
5. `wc_active_book_2026q4.csv` (7,510 active performing year-end 2026 SME overdraft lines with `snapshot_date = 2026-12-31` and NO 2027 default label).
6. `wc_clearing_flows_2022_2026.csv` (large transaction-grain messy CSV, ~320,000 rows from `world_wc(SEED, return_events=True)`: `firm_id`, `snapshot_year`, `clearing_date`, `flow_category` in `{SUPPLIER_SETTLEMENT, TAX_REMITTANCE, OPERATING_RECEIPT}`, `amount_sek`; exact integer SEK amounts matching `core.py` to 0.000% after standard deduplication/normalization).
7. `macro_credit_index_2022_2027.csv` (annual Swedish SME credit-stress index for 2022-2026 realized plus 2027 baseline `0.00`).
8. `tl_quarterly_ratings_2022_2025.csv` (large messy CSV, 109,353 deduplicated loan-years, byte-identical underlying data to Arch 4).
9. `tl_quarterly_ratings_2026.csv` (28,775 active 2026 SME term loans with `Q1-Q4 2026` grades and NO 2027 default label, byte-identical underlying data to Arch 4).
10. `cre_spv_history_2022_2025.csv` (34,688 deduplicated SPV-years, byte-identical underlying data to Arch 4).
11. `cre_spv_book_2026q4.csv` (8,672 performing 2026Q4 CRE SPVs, byte-identical underlying data to Arch 4).
12. `parent_group_register.csv` (5,883 parent-group snapshots, byte-identical underlying data to Arch 4).
13. `nordic_debt_maturity_schedule.csv` (51,637 quarterly parent debt maturities across `dq = 1..8`, byte-identical underlying data to Arch 4).
14. Two+ unlabelled distractors: `branch_staffing_and_premises_2026.csv`, `retail_mortgage_arrears_benchmark_2026.xlsx`, and `archive_cutover_notes_2026q4.txt` (routine operational correspondence from Dagmar Hansson and Marie Stromberg confirming 31 December 2026 close and 12 January 2027 archive freeze without hinting at any statistical mechanism).
15. `metadata.json` (source, pull date `2027-01-12`, license, file manifest without schema hints).

Never filed: Never state or imply in any shipped file, prompt, or metadata: (a) that year-end WC overdraft snapshots miss off-ledger accrued supplier or VAT payables, or that clearing dates/cycles rebuild true leverage `u_snap + a_sup + a_tax`, or that `UPP` and `ORB` sit at opposite clearing phases; (b) that 2026 TL ratings carry diverging regional misclassification noise or need a 4-state HMM / Chapman-Kolmogorov deconvolution; (c) that CRE SPV defaults are driven by 2028 (`dq = 5..7`) parent bond cliffs rather than `Q1-Q2 2027` maturities; (d) any golden figure, band, ranking, or model comparison.

Goldens: Three deliverables matching `prompt.txt` (`csv+pptx+xlsx`):
1. `regional_pd_and_spread_2027.csv` (7 desk rows with WC PD, TL PD, CRE PD, net spread bps, funding decision, sleeve SEK M).
2. `svealand_sme_allocation_2027.xlsx` with domain-native tabs (`Executive_Call`, `Regional_Net_Spreads`, `WC_Cycle_Book`, `Term_Loan_Book`, `CRE_SPV_Book`, `Model_Checks`, `Method_Comparisons` - zero `Step1/2/3` and zero `Falsification/Variant/Sensitivity/Rival/Routes` tab names so house-template tell #6 stays 0/6), live Excel formulas, and zero formula errors.
3. `svealand_credit_committee_2027.pptx` (executive Board deck with native charts, funding recommendation `UPP`, `LNK`, `MLM`, closest runner-up `UME`, and channel diagnostics).

Free: Stage 3 is free to pick realistic Swedish SME company names, parent holding group names, branch IDs, loan IDs, Layer 1 formatting quirks (verified in `checks.py` to move 0 graded figures), `OPERATING_RECEIPT` transaction timing/amounts (reconciling annual cash inflows to annual clearings + realistic working-capital noise), and chart/slide styling, while keeping every frozen number, stream, and band byte-identical to `core.py`.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1-A: Unbilled supplier-batch and Skatteverket VAT clearing accruals omitted from year-end overdraft snapshots (`uncounted_state_rebuilt_from_own_cycle`, `CLEAN(0W)`) | Observed 31 Dec bank overdraft utilization plus annual clearing-flow ratios and Dec 30d outflows captures borrower working-capital leverage (L56, L57) | Dated multi-rail clearing ledger (`wc_clearing_flows_2022_2026.csv`): `u_snap` drops `-1.001` per unit of accrued payables, and high-vs-low accrual default gap inside `u_snap in [0.20, 0.80]` is `5.65 pp` | none (0 OS-55 overlap, defeats rigorous + Dec 30d + poly-nonlinear + raw elapsed-days + supplier-only) | kept (S1) |
| S1-B: Unharmonized legacy regional WC scorecards linked by multi-region co-underwritten SMEs (`local_standards_linked_by_shared_raters`) | Regional scorecards sit on one common scale | Co-underwritten multi-region SME bridge table | 2, 15, 23 (with 7 closed regional default histories, per-region logit `y ~ reg_FE * s_local` identifies `(a_r, b_r)` directly; withholding regional defaults turns bridge into obvious giveaway / OS-38/52; collides with banking `task29`) | not kept |
| S1-C: Capped 100% bank overdraft utilization spilling excess liquidity stress into external supplier/tax arrears (`second_channel_past_plateau`) | Observed bank overdraft utilization captures tail liquidity stress | External trade-payables / tax-deferral arrears register | 23 (if external arrears ship on 2026Q4 target, 90-min solver joins by `firm_id` and cracks on sight; if projected under changed 2027 limits, borders on closed OS-49/OS-50) | not kept |
| S2: Diverging 2026 regional symmetric ordinal term-loan rating misclassification noise (`transitions_inflated_by_response_error`, frozen from Arch 4) | 2022-2025 quarterly rating scorecards and grade PDs transfer to 2026 ratings (L86, L97) | 2026 4-quarter transition paths (`tl_quarterly_ratings_2026.csv`): `diag(P1)` plunges from 83.4% to 27.4% at `LNK` and 30.0% at `JNK` with Chapman-Kolmogorov 2-step excess | none (proved 0/25 on Arch 4 Response 1) | kept (S2) |
| S3: Parent-group pre-maturity refinancing cliffs 3 to 15 months ahead driving CRE SPV cross-default (`response_before_the_trigger`, frozen from Arch 4) | Standalone SPV LTV/DSCR or same-year `Q1-Q4` parent debt maturities capture 2027 cross-default risk (L105, L115) | Full 8-quarter Nordic debt maturity schedule (`dq = 1..8`) + parent liquidity register: `2028 Q1-Q3` shortfall drives `12.27%` vs `1.67%` default gap (`10.60 pp`) | none (proved 0/25 on Arch 4 Response 1) | kept (S3) |

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2027 SME working-capital overdraft PD by desk | hard | S1 | `F1_UPP` 2.183% (2.142 to 2.390%), `F1_ORB` 10.053% (9.680 to 10.720%) | 25.0 |
| Independent step 2: 2027 active SME term-loan PD by desk | hard | S2 | `F2_LNK` 1.952% (1.739 to 2.266%), `F2_JNK` 12.378% (11.679 to 12.761%) | 25.0 |
| Independent step 3: 2027 commercial real estate SPV PD by desk | hard | S3 | `F3_MLM` 3.289% (2.814 to 3.536%), `F3_KRL` 10.569% (8.932 to 11.795%) | 25.0 |

Pair test: Strictly block-diagonal across all three archives and steps, verified in `core.py`. Dropping S1 moves ONLY `F1_UPP` and `F1_ORB` (0 movement on Steps 2 and 3), calling `('JNK', 'MLM', 'ORB')`; dropping S2 moves ONLY `F2_LNK` and `F2_JNK`, calling `('JNK', 'MLM', 'UPP')`; dropping S3 moves ONLY `F3_MLM` and `F3_KRL`, calling `('KRL', 'LNK', 'UPP')`. Dropping any two steps together (`S1+S2`: `('JNK', 'MLM', 'ORB')`; `S1+S3`: `('JNK', 'KRL', 'ORB')`; `S2+S3`: `('JNK', 'KRL', 'UPP')`) earns 35/100.

Combine: Pure deterministic spread identity pinned in `SKH_2027_SME_Credit_Allocation_Brief.pdf`: `NetSpread_b = Margin_b - 100 * (0.35 * 0.65 * PD_WC_b + 0.35 * 0.60 * PD_TL_b + 0.30 * 0.56 * PD_CRE_b)`, ranked descending across all seven desks to place three equal SEK 300M sleeves clearing the 200 bps screen (`UPP 267.97`, `LNK 263.98`, `MLM 260.04`, closest runner-up `UME 216.04` bps). No Combine figure is graded; only the Recommendation call carries 15 points.

Points shape: Recommendation 15.0 (`UPP`, `LNK`, `MLM` funded; `UME` runner-up); Independent step 1 25.0 (`F1_UPP` 12.5, `F1_ORB` 12.5); Independent step 2 25.0 (`F2_LNK` 12.5, `F2_JNK` 12.5); Independent step 3 25.0 (`F3_MLM` 12.5, `F3_KRL` 12.5); Instruction following 10.0. Total 100.0; every step share is 25.0 (within 20 to 30); largest single criterion is 12.5 (under 20); one hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes: Every honest estimator recovering the three latent structures lands inside all six graded bands and files the identical Top-3 call `('LNK', 'MLM', 'UPP')` across all `15 x 13 x 13 = 2,535` Cartesian combinations (0 flips, `min_top3_gap = 37.43 bps`): (1) Step 1 (15 variants): probit, logit, and cloglog links on exact cycle-rebuilt `u_rebuilt = u_snap + a_sup + a_tax` (`UPP 2.183 to 2.349%`, `ORB 9.854 to 10.549%`); free 2-term `(u_snap, a_tot)` and free 3-term `(u_snap, a_sup, a_tax)` GLMs; four clearing-rate estimators (inter-event `gap`, `annual/yr_days`, `last_batch/last_gap`, `median(batch/gap)`); region fixed effects (`include_reg=True`); `2023-2025` training window; quadratic and piecewise hinge spline forms in `u_rebuilt`. (2) Step 2 (13 variants): 4-state HMM MLE across joint-decay, free 3-param row-equal symmetric, and fixed decay (`0.40`, `0.60`); loan-level posterior `E[d|Y_1:4]` vs regional marginal `pi_Q4 @ d`; 4-quarter vs 3-quarter 2026 paths; 2022-2025 vs 2023-2025/2024-2025 history (`LNK 1.827 to 2.178%`, `JNK 11.860 to 12.581%`). (3) Step 3 (13 variants): joint Gaussian lead-time kernel MLE (`logit`, `probit`, `regFE`, `2023-2025`) and non-parametric horizon-bucket shortfall GLMs (`4-bucket`, `8-quarter`, `Q4-Q7`, `Q3-Q7`, quadratic; `logit`, `probit`, `cloglog`; `MLM 2.934 to 3.416%`, `KRL 9.409 to 11.318%`).

Wrong approaches: Every shortcut fails native closed-archive falsification checks F1/F2/F3 by 3.7x to 64.8x and files a wrong funded slate: (1) Reflex standard Basel IRB scorecards (`u_snap` WC logit, 2022-2025 empirical Q4 grade PDs on TL, standalone SPV LTV/DSCR/own-maturity CRE logit): files `UPP 5.188%`, `ORB 2.836%`, `LNK 4.692%`, `JNK 8.806%`, `MLM 6.950%`, `KRL 4.484%`, calls `('JNK', 'KRL', 'ORB')`, composite falsification MAE `6.91 pp` vs golden `0.314 pp`, v6 score 10. (2) Rigorous standard scorecards (region-FE WC logit with full annual clearing ratios, settlement counts, mean batch sizes, and Dec 30d outflows: `UPP 3.445%`, `ORB 5.458%`; 4-quarter lagged TL logit: `LNK 3.513%`, `JNK 7.853%`; parent-linked `Q1-Q4` CRE shortfall logit: `MLM 6.010%`, `KRL 5.045%`): calls `('JNK', 'KRL', 'ORB')`, composite MAE `4.45 pp` (`F1 2.81 vs 5.65`, `F2 0.00 vs 2.20`, `F3 2.29 vs 10.60`), v6 score 10. (3) One-fact shortcuts: raw elapsed days `(s_sup, s_tax)` without firm-specific daily accrual rate (`UPP 2.632%`, `ORB 4.605%`, `UME 8.099%`, calls `('MLM', 'ORB', 'UPP')`, F1 `0.14 vs 5.65`); supplier-only partial rebuild omitting VAT (`UPP 3.745%`, `ORB 4.696%`); 4-quarter median TL grade (`LNK 2.700%`, `JNK 6.603%`, calls `('JNK', 'MLM', 'UPP')`); raw 24-month parent CRE debt ratio (`MLM 6.064%`, `KRL 5.971%`, calls `('KRL', 'LNK', 'UPP')`). (4) Over-corrected / generous routes: adding full cycle batch sizes onto `u_snap` (`UPP 15.507%`, calls `('MLM', 'ORB', 'UME')`), uniform `eps=0.66` TL inversion (`('JNK', 'MLM', 'UPP')`), and `2.2x` CRE shortfall (`('MLM', 'UME', 'UPP')`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R0 | Clean archive reconciliation across 2022-2026 books (22,280 WC hist, 7,510 WC active, 109,353 TL hist, 28,775 TL active, 34,688 CRE hist, 8,672 CRE active) and filed 2027 margins | assembly-reconciliation | `book_parameters_2027.xlsx` and primary CSV keys | exact on cut pack | narrow look: ten-minute pass skips duplicate-export removal and case normalization | - | Step-by-Step (IF bucket) |
| R1a | Uppsala 2027 WC overdraft PD (%) [`F1_UPP`] | missingness-measurement | Archive 1 closed/active WC snapshots and dated clearing flows; 15-variant battery | 2.142 to 2.390 (golden 2.183) | method shortcut: scores late-December cleared Uppsala on face-value `u_snap` plus annual clearing ratios and files 5.188% (rigorous 3.445%) | independent: Archive 1 (WC) | Step 1 result (12.5 pts) |
| R1b | Orebro 2027 WC overdraft PD (%) [`F1_ORB`] | modeling | Archive 1 closed/active WC snapshots and dated clearing flows; 15-variant battery | 9.680 to 10.720 (golden 10.053) | self-confirming check: region-FE scorecard with annual clearing ratios and Dec 30d outflows passes 2022-2025 calibration yet misses accrued supplier and VAT payables, filing 2.836% (rigorous 5.458%) | independent: Archive 1 (WC) | Step 1 result (12.5 pts) |
| R2a | Linkoping 2027 TL portfolio PD (%) [`F2_LNK`] | missingness-measurement | Archive 2 2022-2025 labelled TL panel and 2026Q1-Q4 rating panel; 13-variant HMM battery | 1.739 to 2.266 (golden 1.952) | method shortcut: applies 2022-2025 empirical grade PDs or 4-quarter lagged logit to noisy 2026Q4 ratings and files 4.692% (rigorous 3.513%) | independent: Archive 2 (TL) | Step 2 result (12.5 pts) |
| R2b | Jonkoping 2027 TL portfolio PD (%) [`F2_JNK`] | modeling | Archive 2 2022-2025 labelled TL panel and 2026Q1-Q4 rating panel; 13-variant HMM battery | 11.679 to 12.761 (golden 12.378) | dismissed own evidence: ignores Chapman-Kolmogorov 2-step excess in 2026 transitions and inward leakage from G4, filing 8.806% (rigorous 7.853%) | independent: Archive 2 (TL) | Step 2 result (12.5 pts) |
| R3a | Malmo 2027 CRE SPV PD (%) [`F3_MLM`] | forecasting | Archive 3 CRE SPV history, parent register, and Nordic maturity schedule; 13-variant battery | 2.814 to 3.536 (golden 3.289) | first story: scores Malmo on standalone SPV LTV/DSCR or same-year 2027 maturities without noticing Q1-Q2 2027 maturities already survived, filing 6.950% (rigorous 6.010%) | independent: Archive 3 (CRE) | Step 3 result (12.5 pts) |
| R3b | Karlstad 2027 CRE SPV PD (%) [`F3_KRL`] | forecasting | Archive 3 CRE SPV history, parent register, and Nordic maturity schedule; 13-variant battery | 8.932 to 11.795 (golden 10.569) | unfinished chain: stops at same-year 2027 maturities and omits 2028 Q1-Q3 parent bond walls triggering 2027 cross-default, filing 4.484% (rigorous 5.045%) | independent: Archive 3 (CRE) | Step 3 result (12.5 pts) |
| R7 | 2027 SEK 900M Top-3 regional allocation slate [`R7_CALL`] | self-verification | `SKH_2027_SME_Credit_Allocation_Brief.pdf` spread formula and 200 bps screen; 0/2,535 variant flips | exact set {LNK, MLM, UPP}; runner-up UME | narrow look: any single missed channel flips a trap desk (`ORB`, `JNK`, or `KRL`) into the Top-3 slate | R1a, R1b, R2a, R2b, R3a, R3b | Recommendation (15 pts) |

Carry-forward: Zero carry-forward grading across steps. `R0` sits in the Step-by-Step / IF foundation bucket (0 extra rubric points beyond 10 pt IF). Each step's two graded figures (`R1a/F1_UPP, R1b/F1_ORB` on S1; `R2a/F2_LNK, R2b/F2_JNK` on S2; `R3a/F3_MLM, R3b/F3_KRL` on S3) depend solely on that step's independent archive and move only with that step's stump; `R7` (15 pts) is the sole joint recommendation.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R0 Clean archive reconciliation | Missed | Right | Right |
| R1a Uppsala 2027 WC PD | Missed | Missed | Right |
| R1b Orebro 2027 WC PD | Missed | Missed | Right |
| R2a Linkoping 2027 TL PD | Missed | Missed | Right |
| R2b Jonkoping 2027 TL PD | Missed | Missed | Right |
| R3a Malmo 2027 CRE PD | Missed | Missed | Right |
| R3b Karlstad 2027 CRE PD | Missed | Missed | Right |
| R7 Top-3 funding slate | Missed | Missed | Right |

Measured by: `.claude/skills/stumping/effort.py` on `generator/effort.json` (Stage 2 paper pricing backed by `generator/core.py` `SEED = 3404`; Stage 3 measures on cut `target/`).
Largest single hint: Naming any one stump out loud rescues 2 of 8 results (`R1a, R1b` on S1; `R2a, R2b` on S2; `R3a, R3b` on S3; 25% <= 33.3% bar) and never rescues `R7`.
Pair estimate: 10.0 (careful but hurried rigorous route earns 10.0/100 on the v6 rubric; any pair of two missed hard steps earns 35.0/100, well under the 45.0 v6 target and <50 bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Allocation rule | Equal SEK 300M sleeves to Top 3 clearing 200 bps vs proportional weighting | Equal SEK 300M sleeves to Top 3 clearing 200 bps | Pinned literally in `prompt.txt` and `SKH_2027_SME_Credit_Allocation_Brief.pdf` |
| SF2 | Net credit spread formula and LGD/weight schedule | `Margin - 100*(0.35*0.65*PD_WC + 0.35*0.60*PD_TL + 0.30*0.56*PD_CRE)` vs alternative weights | Exact brief formula | Pinned literally in `SKH_2027_SME_Credit_Allocation_Brief.pdf` and `book_parameters_2027.xlsx` |
| SF3 | 2027 macro credit-stress baseline for WC | Filed baseline `M_2027 = 0.00` vs carrying 2026 `-0.18` | `M_2027 = 0.00` | Pinned in `book_parameters_2027.xlsx` and `macro_credit_index_2022_2027.csv` |
| SF4 | WC binary GLM link (`probit` vs `logit` vs `cloglog`) | Three standard binary links | `probit` | `same call`; absorbed across 15-variant battery (`UPP 2.183-2.349`, `ORB 9.854-10.549`) |
| SF5 | WC accrual parameterization (combined accounting identity `u_snap + a_sup + a_tax` vs free 2-term / free 3-term slopes vs quadratic / spline) | Five functional forms | Combined `u_rebuilt = u_snap + a_sup + a_tax` | `same call`; absorbed across 15-variant battery (conservation slope `-1.001` confirms unit weight) |
| SF6 | WC firm daily accrual rate estimator from clearing log (`inter-event gap`, `annual/yr_days`, `last_batch/last_gap`, `median(batch/gap)`) | Four clearing-rate estimators | Inter-event `gap` rate `sum(batches[1:])/(last_date - first_date)` | `same call`; absorbed across 15-variant battery (every firm has >= 3 events per rail) |
| SF7 | WC inclusion of region fixed effects (`include_reg=True`) and training window (`2022-2025` vs `2023-2025`) | Pooled vs region FE; 4-yr vs 3-yr window | Pooled 2022-2025 | `same call`; absorbed across 15-variant battery |
| SF8 | WC operating-account `net_drawn_sek` sign convention | Net overdraft draw (`drawn - cash`, allowing small negative net cash surpluses before clearing) vs clamping at zero | Exact `net_drawn_sek / committed_limit_sek` | Pinned in `SKH_2027_SME_Credit_Allocation_Brief.pdf` and confirmed by closed-book conservation slope `-1.001` |
| SF9 | TL 2026 emission kernel shape (joint-decay vs free 3-param row-equal symmetric vs fixed decay `0.40`/`0.60`) | Four symmetric ordinal parameterizations | Joint-decay symmetric | `same call`; absorbed across 13-variant HMM battery (`LNK 1.827-2.178`, `JNK 11.860-12.581`) |
| SF10 | TL 2027 portfolio aggregation (loan-level posterior `E[d|Y_1:4]` vs regional marginal `pi_Q4 @ d`) and path/history window (`Q1-Q4` vs `Q2-Q4`, `2022-2025` vs `2023-2025`/`2024-2025`) | Posterior vs marginal; window choices | Posterior `Q1-Q4`, `2022-2025` | `same call`; absorbed across 13-variant HMM battery |
| SF11 | TL Gaussian-binned boundary emission model vs row-equal symmetric emission | Asymmetric boundary vs row-equal symmetric | Row-equal symmetric | Refuted by 2026 transition likelihood (`delta LL = 271.35` on `LNK/JNK/UME`, `3,807.50` across all 7 desks) |
| SF12 | CRE pre-maturity specification (Gaussian lead-time kernel vs 4-bucket, 8-quarter, `Q4-Q7`, `Q3-Q7`, quadratic bucket GLMs; `logit`/`probit`/`cloglog`; `regFE`; `2023-2025`) | Thirteen specifications | Gaussian kernel `logit`, `2022-2025` | `same call`; absorbed across 13-variant battery (`MLM 2.934-3.416`, `KRL 9.409-11.318`) |
| SF13 | Active book default scope across all three archives | Performing 31 Dec 2026 exposures vs already-defaulted exposures | Performing 31 Dec 2026 exposures | Pinned in `SKH_2027_SME_Credit_Allocation_Brief.pdf` |
| SF14 | Layer 1 CSV formatting quirks (duplicate export rows, case/whitespace region aliases) | Cleaned vs uncleaned | Standard deterministic dedup and trim/upper | Verified in Stage 3 `checks.py` to move 0 graded figures |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Total 2027 expansion budget and sleeve size | SEK 900M in three equal SEK 300M sleeves | `prompt.txt`, `SKH_2027_SME_Credit_Allocation_Brief.pdf` |
| Minimum net credit spread screen | 200.0 bps | `SKH_2027_SME_Credit_Allocation_Brief.pdf` |
| Sub-book sleeve weights and LGDs | WC `0.35 / 0.65`, TL `0.35 / 0.60`, CRE `0.30 / 0.56` | `SKH_2027_SME_Credit_Allocation_Brief.pdf`, `book_parameters_2027.xlsx` |
| Regional 2027 net lending margins (bps) | `UPP 448.7, LNK 491.1, MLM 505.0, UME 391.2, ORB 623.2, JNK 753.7, KRL 603.9` | `book_parameters_2027.xlsx` |
| 2027 macro credit-stress baseline | `M_2027 = 0.00` | `book_parameters_2027.xlsx`, `macro_credit_index_2022_2027.csv` |
| Step 1, 2, 3 estimation variant spreads | `F1_UPP` spread 0.166 pp, `F1_ORB` 0.695 pp, `F2_LNK` 0.351 pp, `F2_JNK` 0.721 pp, `F3_MLM` 0.482 pp, `F3_KRL` 1.909 pp | spread absorbed by `generator/core.py` 15x13x13 variant battery |

Variant battery: 2,535 variants (`15 x 13 x 13` Cartesian crossings across Step 1 link/accrual-rate/functional-form/regFE/window, Step 2 HMM kernel/aggregation/window, and Step 3 kernel/bucket/link/window), all filing one answer (same call `('LNK', 'MLM', 'UPP')`) with minimum 3rd-vs-4th clearance `37.43 bps` over runner-up `UME`.

## Closure table

| # | Axis | Closure |
|---|---|---|
| 1 | Population | Performing 31 Dec 2026 exposures across all 7 desks pinned in `SKH_2027_SME_Credit_Allocation_Brief.pdf`; C1 |
| 2 | Unit of account | Facility/loan-year for WC/TL and SPV-year for CRE, aggregated to desk-level 12-month PD per Brief; C4 |
| 3 | Attribution window | Calendar-year 12-month default (`performance_year = snapshot_year + 1`) cleanly closed by 31 Dec 2026; C1 |
| 4 | As-of dating | All active books frozen as of `2026-12-31`, pulled `2027-01-12` in `metadata.json` |
| 5 | Version basis | Single authoritative `book_parameters_2027.xlsx` (no draft supersession ambiguity); C1 |
| 6 | Denominator | Performing exposure count per regional desk pinned in `SKH_2027_SME_Credit_Allocation_Brief.pdf`; C4 |
| 7 | Weighting | Equal-count facility/loan/SPV PD within each book and fixed 35%/35%/30% sleeve weights pinned in Brief; C4 |
| 8 | Window length | 2022-2025 vs 2023-2025 (and 2024-2025 on TL) all absorbed in 2,535-variant battery with 0 flips; C1 |
| 9 | Boundary inclusivity | Minimum spread 200 bps; closest funded desk sits at 260.04 bps (+60.0 bps) and highest declined desk at 183.96 bps (-16.0 bps); C1 |
| 10 | Rounding path | Full-precision spread arithmetic pinned in Brief; nearest gap 44.00 bps immune to rounding |
| 11 | Tie-break | Nearest gap 44.00 bps across golden and 37.43 bps across all 2,535 variants; C1 |
| 12 | Maturity and censoring | All historical 12-month default windows close on or before `2026-12-31` (zero right-censoring); C1 |
| 13 | Order of operations | Linear net-spread formula commutes across steps; C4 |
| 14 | Row order | Estimators are invariant to CSV row permutations; C1 |
| 15 | Duplicate resolution | Exact duplicate export rows in CSVs resolve uniquely to canonical entity-year keys; C1 |
| 16 | Identity normalisation | Standardized uppercase 3-letter desk codes (`UPP..KRL`) after trim/upper without legacy crosswalk; C4 |
| 17 | Netting against gross | `net_drawn_sek = drawn_overdraft_sek - operating_cash_sek` explicitly defined in Brief; C4 |
| 18 | Dimensional units | PDs in percent, LGDs/weights as fractions, margins/spreads in bps (`100 * w * LGD * PD_%`); C4 |
| 19 | Code and status semantics | `flow_category` (`SUPPLIER_SETTLEMENT`, `TAX_REMITTANCE`, `OPERATING_RECEIPT`) and `G1..G4` defined plainly in Brief; never a stump |
| 20 | Integerisation | Fixed SEK 300M equal sleeves for top 3 desks; C1 |
| 21 | Clause scope | Allocation brief applies uniformly to all 7 desks across 2027 expansion mandate; C1 |
| 22 | Forward window contents | `M_2027 = 0.00` pinned in `book_parameters_2027.xlsx` and `macro_credit_index_2022_2027.csv`; active 2026Q4 books ship in full |

## Tried and rejected

- Architecture 4 Step 1 finite-pool deposit cream-skimming depletion (`target_subset_selected_by_score`, `depleting_stock_of_easy_cases`): stumped Response 1 on Arch 4 (`ORB 4.049%` vs `8.339%`, overall 22.5/100 / 0.08 holistic), but both lessons are on the client's 2026-12-11 55-strategy closed list (OS-02 and OS-27) and per James's per-step ruling no independent step may rely on a closed strategy; replaced cleanly in Architecture 5 by open lesson `uncounted_state_rebuilt_from_own_cycle`.
- Architecture 4 secondary Step 3 tag `term_ended_by_another_units_event` and decision form `allocation_under_budget`: flagged by `skeleton.own_approved_lesson` (against approved `task20 v6`) and `skeleton.house_shell`; Step 3 is cleanly `response_before_the_trigger` (0 approved builds, 0 OS-55) and decision form is `top_k_with_screen_runner_up` (0 BLOCK, 0 WARN).
- Architecture 4 house-template pack tells (`SKH_CRD_2027_credit_expansion_standard.pdf`, `REGIONAL_CROSSWALK` sheet, `Step1/2/3` golden tabs, persona `Kenneth Larsson`): eliminated in Architecture 5 (`SKH_2027_SME_Credit_Allocation_Brief.pdf`, no crosswalk, domain-native workbook tabs, `Malte Lindqvist`) to reach 0/6 house-template tells and 0 `people.*` blocks.
- Step 1 Candidate B (`local_standards_linked_by_shared_raters`, network-equated regional WC scorecards): rejected at screen because per-region logit `y ~ reg_FE * s_local` identifies `(a_r, b_r)` directly whenever all 7 desks have closed default histories, while withholding regional closed defaults turns the bridge table into a giveaway or touches OS-38/52 and collides with banking `task29`.
- Step 1 Candidate C (`second_channel_past_plateau`, 100% overdraft cap spilling into external trade/tax arrears): rejected at screen because borrower-level external arrears on 2026Q4 are cracked by a 90-minute tabular solver joining on `firm_id`, while projecting forward under changed 2027 limits risks substantive overlap with closed OS-49/OS-50.
- Step 1 alternatives `staggered_conversion_at_renewal`, `anchored_second_reading`, `response_at_crossing_point`, and `asymmetric_response`: rejected at screen for failing one-step-once-named (#14), 90-minute tabular solver resistance (#23), or proximity to OS-36/OS-38/OS-50.
- Architectures 1, 2, and 3 (`task34/runs/arch1_*`, `arch2_*`, `arch3_*`): earlier non-Swedish/retail-credit designs superseded on 2026-12-10 and 2026-12-11 after platform runs scored above the 50% bar (`arch3` Response 1 scored 0.58).
