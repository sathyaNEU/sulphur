# Holistic Audit v4 Report (Determinism Mode, Pass 2): ag_task12

## Verdict Summary

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Correctness:** `CORRECT` (0 mismatches across 122 distinct checked figures plus all 15 cross-specification bands)
- **Figures Checked:** 122 distinct figures (56 primary pool/component/channel/rank/shortfall cells, 6 portfolio/group aggregates and tightest hurdle margin, 13 Step 1 conformance counts, 26 Step 2-4 pool/benchmark sub-figures, 7 route ranges and robustness counts, 14 F1-F3 holdout RMSEs and composite error ratios; 3 critical components overlap the pool table) plus 15 cross-specification bands (30 endpoints) verified across 216 Cartesian combinations and 6 stream perturbations
- **Mismatches:** `0`
- **Decision Reproduces:** `YES` (exact 2 Internal Legal / 2 Hybrid Agency / 3 External Sale channel split and strict 7-pool descending rank order)
- **Determinism:** `PINNED`
- **Unpinned Forks:** `0`
- **Giveaway Check:** `CLEAN` (zero giveaways, zero trap leaks, zero method coaching across all 13 input files)
- **Gates A to E:** Gate A `PASS` | Gate B `PASS` | Gate C `PASS` | Gate D `PASS` | Gate E `PASS`

### Manifest MD5s

- `prompt.txt`: `22dc6c000777f3c8020475bd30663b8e`
- `target.zip`: `161bc3f293cfd105a93ba5ecea155393`
- `submission.md`: `033ed79bc7a06aff1278a2b199cd6c58`
- Workspace: `/tmp/holistic-ag_task12-determinism-fzvfr9j9` (13 input files; pre-platform pass, no model runs yet)

---

## Step 0: Pre-Flight

1. **Golden Present:** `PASS`. All four answer fields (Final Recommendation, Supplementary Questions, Critical Components, Step-by-Step Solution) contain explicit computed values, channel assignments, bands, and full derivation steps.
2. **Inputs Belong to This Task:** `PASS`. All 13 shipped files match Savo-Karjala Osuusluotto (Kuopio, Finland), reporting date `2026-10-31`, Credit Risk Standard `SKO-2027-03`, Systems Note `IT-2024-06`, the 7 active 2027 regional distressed-credit pools (`JOEN-KARJ`, `JYVA-KESK`, `KOUV-KYMI`, `KUOP-SAVO`, `PORI-SATA`, `TAMP-PIRK`, `VAAS-POHJ`), and 3 non-credit cooperative distractors (`branch_atm_cash_servicing_2026.csv`, `member_shareholder_meetings_2026.csv`, `headquarters_it_licenses_2026.json`).

---

## Part A: Solution Correctness (and Gate A)

All figures were independently derived in Python (`python3 -I`) directly from `/tmp/holistic-ag_task12-determinism-fzvfr9j9/inputs/` before comparison with the author's four answer blocks.

### A1. Primary Pool Recovery Model & Workout Channel Table (Exact Match: 7/7 Pools)

| Rank | Pool Code | Gross (%) | C1 Ours / Author (%) | C2 Ours / Author (%) | C3 Ours / Author (%) | Net Ours / Author (%) | 216-Combo Band Ours / Author (%) | Shortfall <58% Ours / Author (pp) | Channel | Status |
|---:|---|---:|---|---|---|---|---|---|---|---|
| 1 | `KOUV-KYMI` | 98.00 | 6.5140 / 6.51 | 5.4891 / 5.49 | 11.5773 / 11.58 | 74.4196 / **74.42** | 73.92-74.52 / 73.92-74.52 | 0.0000 / 0.00 | Internal Legal | MATCH |
| 2 | `VAAS-POHJ` | 91.50 | 8.2770 / 8.28 | 5.0297 / 5.03 | 12.8059 / 12.81 | 65.3874 / **65.39** | 64.98-65.80 / 64.98-65.80 | 0.0000 / 0.00 | Internal Legal | MATCH |
| 3 | `PORI-SATA` | 98.00 | 15.1751 / 15.18 | 9.5600 / 9.56 | 21.8169 / 21.82 | 51.4480 / **51.45** | 50.34-52.46 / 50.34-52.46 | 6.5520 / 6.55 | Hybrid Agency | MATCH |
| 4 | `JYVA-KESK` | 97.00 | 19.6060 / 19.61 | 11.3889 / 11.39 | 26.3034 / 26.30 | 39.7018 / **39.70** | 37.76-41.10 / 37.76-41.10 | 18.2982 / 18.30 | Hybrid Agency | MATCH |
| 5 | `TAMP-PIRK` | 98.00 | 12.8472 / 12.85 | 9.7362 / 9.74 | 45.1789 / 45.18 | 30.2376 / **30.24** | 24.67-32.78 / 24.67-32.78 | 27.7624 / 27.76 | External Sale | MATCH |
| 6 | `JOEN-KARJ` | 86.20 | 16.6286 / 16.63 | 31.0492 / 31.05 | 17.4462 / 17.45 | 21.0760 / **21.08** | 20.20-22.90 / 20.20-22.90 | 36.9240 / 36.92 | External Sale | MATCH |
| 7 | `KUOP-SAVO` | 81.50 | 39.1983 / 39.20 | 11.8316 / 11.83 | 19.7375 / 19.74 | 10.7326 / **10.73** | 9.78-15.54 / 9.78-15.54 | 47.2674 / 47.27 | External Sale | MATCH |

Note on table arithmetic: On 4 rows (`VAAS-POHJ`, `PORI-SATA`, `TAMP-PIRK`, `JOEN-KARJ`), subtracting displayed 2-decimal rounded C1/C2/C3 differs from full-precision Net Recovery by 0.01 pp due to standard unrounded intermediate computation, which is clean and exact.

### A2. Portfolio Aggregates & Critical Components (Exact Match: 8/8 Metrics)

| Metric | Recomputed Exact | Author Value | 216-Combo Band (Ours / Author) | Status |
|---|---:|---:|---|---|
| External Sale Group Mean | 20.6821% | **20.68%** | 18.38-23.59% / 18.38-23.59% | MATCH |
| Hybrid Agency Group Mean | 45.5749% | **45.57%** | 44.27-46.48% / 44.28-46.48% | MATCH (0.01 pp trim-edge) |
| Internal Legal Group Mean | 69.9035% | **69.90%** | 69.45-70.13% / 69.45-70.13% | MATCH |
| Full-Portfolio Mean Recovery | 41.8576% | **41.86%** | 40.58-43.23% / 40.58-43.23% | MATCH |
| Total Recovery Shortfall (<58% Hurdle) | 136.8040 pp | **136.80 pp** | 126.57-145.69 / 126.57-145.69 | MATCH |
| C1: `KUOP-SAVO` Collateral Lien Haircut | 39.1983% | **39.20%** | 34.89-39.50% / 34.89-39.50% | MATCH |
| C2: `JOEN-KARJ` Employer-Insolvency Loss | 31.0492% | **31.05%** | 29.88-31.17% / 29.88-31.17% | MATCH |
| C3: `TAMP-PIRK` Court Velocity Discount | 45.1789% | **45.18%** | 42.73-50.19% / 42.73-50.19% | MATCH |

Tightest hurdle margin: `JYVA-KESK` (`39.7018% - 35.00% = 4.7018 pp -> 4.70 pp`; author: `4.70 pp`, MATCH).

### A3. Secondary, Benchmark, Conformance, and Holdout Figures (Exact Match)

| Category / Figure | Recomputed Exact | Author Value | Status |
|---|---:|---:|---|
| **Step 1 Conformance Counts** | | | |
| Active 2027 pools / excluded `DRAFT_2026` rows | 7 / 4 | 7 / 4 | MATCH |
| Delinquent ledger total / active (2026-10-31) / legacy-coded rows | 25,040 / 2,504 / 10,016 | 25,040 / 2,504 / 10,016 | MATCH |
| Collateral lien filings total / legacy-coded rows | 5,446 / 4,178 | 5,446 / 4,178 | MATCH |
| Closed 2024-2025 judicial foreclosure liquidations | 1,266 | 1,266 | MATCH |
| PRH corporate employer records | 420 | 420 | MATCH |
| Ulosottolaitos payroll-garnishment advices | 1,252 | 1,252 | MATCH |
| Enforcement remittance rows total / legacy-coded rows | 22,785 / 11,737 | 22,785 / 11,737 | MATCH |
| Quarterly district-court intake/backlog observations | 161 | 161 | MATCH |
| **Step 2 (`KUOP-SAVO` C1 Sub-Figures & Benchmarks)** | | | |
| Co-obligor senior lien EAD share / empirical haircut | 59.6670% / 47.0243% | 59.67% / 47.02% | MATCH |
| Same-borrower senior lien EAD share / empirical haircut | 24.9973% / 42.6472% | 25.00% / 42.65% | MATCH |
| Clean pledge EAD share / empirical haircut | 15.3357% / 3.1279% | 15.34% / 3.13% | MATCH |
| Clean first-mortgage baseline / understatement vs C1 | 3.1279% / 36.0704 pp | 3.13% / 36.07 pp | MATCH |
| Same-borrower lien rank alone (r2=SB, r1=CLEAN) | 13.0066% | 13.01% | MATCH |
| **Step 3 (`JOEN-KARJ` C2 Sub-Figures & Benchmarks)** | | | |
| Statutory garnishment base share (`Credit_Pool_Register`) | 46.00% | 46.00% | MATCH |
| `KONKURSSI` EAD share / empirical loss rate | 36.2548% / 91.8990% | 36.25% / 91.90% | MATCH |
| `SANEERAUS` EAD share / empirical loss rate | 45.9939% / 72.1022% | 45.99% / 72.10% | MATCH |
| `SOLVENT` EAD share / empirical loss rate | 17.7513% / 5.7338% | (implied) / (implied) | CONSISTENT |
| Blended garnishment loss rate | 67.4982% | 67.50% | MATCH |
| Origination-employment solvent baseline / understatement | 2.6375% / 28.4116 pp | 2.64% / 28.41 pp | MATCH |
| `KONKURSSI` only (ignoring `SANEERAUS`, rest=SOLVENT) | 17.0075% | 17.01% | MATCH |
| **Step 4 (`TAMP-PIRK` C3 Sub-Figures & Benchmarks)** | | | |
| Court-enforcement share (`Credit_Pool_Register`) | 59.00% | 59.00% | MATCH |
| `CAR-TMP` backlog 2021-Q1 / 2026-Q3 | 334 / 778 | 334 / 778 | MATCH |
| `CAR-TMP` velocity 2021 mean / 6m-HL EWMA (per 1,000 EUR/mo) | 56.3525 / 11.8695 | 56.35 / 11.87 | MATCH |
| `CAR-TMP` 24m PV factor (EWMA6, r=0.005) | 0.234256 | 0.2343 | MATCH |
| 6-year pooled velocity C3 / understatement vs C3 | 25.6146% / 19.5643 pp | 25.61% / 19.56 pp | MATCH |
| 2023-2026 unweighted velocity C3 (dropping 2021-2022) | 31.5517% | 31.55% | MATCH |
| **Route Ranges & Robustness Claims** | | | |
| Unadjusted gross book range (all 7 Internal Legal) | 81.50% to 98.00% | 81.50% to 98.00% | MATCH |
| Standard analytical route (clean + solvent + 6y pooled) | 59.6247% to 81.8337% | 59.62% to 81.83% | MATCH |
| 216 Cartesian combos tier flips / rank swaps | 0/216 / 0/216 | 0/216 / 0/216 | MATCH |
| 6 stream perturbations (+/-10% C1, C2, C3) flips | 0/6 | 0/6 | MATCH |
| **Step 5 Out-of-Sample Holdout RMSEs & Composite Ratios** | | | |
| F1 (2025H2, n=303): Golden / Clean / Same-borrower rank only | 3.2707 / 30.0306 / 22.9868 pp | 3.27 / 30.03 / 22.99 pp | MATCH |
| F2 (2026, n=563): Golden / Solvent / `KONKURSSI` only | 3.1344 / 54.3811 / 32.7686 pp | 3.13 / 54.38 / 32.77 pp | MATCH |
| F3 (2026-05..2026-10, n=42, fixed cutoff 2026-04): EWMA6 / 6y pooled / 2023-2026 | 3.2774 / 15.7368 / 11.0202 | 3.28 / 15.74 / 11.02 | MATCH |
| Composite ratio: Golden (mean of F1/F2/F3 RMSE ratios) | 1.0000x | 1.00x | MATCH |
| Composite ratio: One-fact shortcuts (SB-rank, KONK-only, 2023-2026) | 6.9484x | 6.95x | MATCH |
| Composite ratio: Reflex standard (clean, solvent, 6y pooled) | 10.4444x | 10.44x | MATCH |
| Composite ratio: Direct gross book (0%, 0%, v=80/1000) | 14.9362x | 14.94x | MATCH |
| Composite ratio: Worst-case stress (all-COOB, all-KONK, hist min v) | 8.8415x | 8.84x | MATCH |

*Minor diagnostic clarifications (zero mismatches):*
1. F3's exact RMSEs (`3.28`, `15.74`, `11.02`) come from a fixed-origin 6-month holdout trained through `2026-04` and scored over `2026-05` to `2026-10`; expanding 1-step-ahead walk-forward gives an even sharper advantage for EWMA6 (`2.69` vs `15.16` and `10.41`).
2. Step 1-6 internal consistency passes completely: every figure matches identically across Final Recommendation, Supplementary Questions, Critical Components, and Step-by-Step Solution; the 216-combo cross-spec bands reproduce to 0.00-0.01 pp across the 6 C1 x 6 C2 x 6 C3 specification grid (`pool_eq / pool_vw / pool_med / pool_trim10 / global_eq / active_cnt_wt` x `pool_eq / pool_ow / pool_med / pool_2026 / global_eq / active_cnt_wt` x `ewma6 / ewma4 / ewma8 / win12 / win18 / wls24_hl8`).

---

## Part B: Determinism & Convention Check (and Gates B to E)

### B1. Committed Recommendation and Deciding Steps

- **Committed call:** Retain 2 pools in **Internal Legal** (`KOUV-KYMI` 74.42%, `VAAS-POHJ` 65.39%), assign 2 pools to **Hybrid Agency** (`PORI-SATA` 51.45%, `JYVA-KESK` 39.70%), and package 3 pools for **External Sale** (`TAMP-PIRK` 30.24%, `JOEN-KARJ` 21.08%, `KUOP-SAVO` 10.73%), in strict descending recovery order, with portfolio mean `41.86%`, group means `69.90% / 45.57% / 20.68%`, and total shortfall `136.80 pp`.
- **Three independent deciding steps:**
  1. **C1 (`KUOP-SAVO` 39.20% vs 3.13% / 13.01%):** Grouping `collateral_lien_registry_2024_2026.csv` by `pledged_asset_id` (equivalently `facility_group_id`, 0 symmetric difference) detects 529 active and 409 liquidated prior-dated `COOBLIGOR_MASTER_FACILITY` senior liens under sibling `borrower_id`s where Savo-Karjala's row shows `borrower_lien_rank = 1`.
  2. **C2 (`JOEN-KARJ` 31.05% vs 2.64% / 17.01%):** Joining active accounts' `employer_ytunnus` to `prh_employer_insolvency_register_2026.csv` reveals both `KONKURSSI` (bankruptcy, ~90.0% shortfall) and `SANEERAUS` (restructuring, ~67.9% shortfall) employers hidden behind `EMPLOYED_AT_ORIG`.
  3. **C3 (`TAMP-PIRK` 45.18% vs 25.61% / 31.55%):** Detecting the post-2024 judicial-enforcement slowdown and rising backlog in `enforcement_remittance_ledger_2021_2026.csv` and `district_court_case_intake_2021_2026.csv` (`CAR-TMP` velocity fell from 56.35 in 2021 to 8.90 in 2026, plateauing flat in 2026 with `p = 0.203`) rather than pooling 6 years of history.

### B2. Dedicated Pass 2 Audit of `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.2(a)

Verbatim clause in `SKO_Recovery_Valuation_Standard_2027.pdf` Section 1.2(a):
> *(a) Collateral Lien Haircut (% EAD): Expected EAD-weighted collateral liquidation haircut rate (1 - net liquidation proceeds / gross collateral) across the pool's active distressed accounts, net of prior-ranking encumbrances on pledged collateral, booked directly in % EAD without collateral-to-EAD scaling or collateral equity-cushion netting.*

1. **Fork Closure Verification:** `CLEANLY CLOSED`. In `collateral_lien_registry_2024_2026.csv`, active accounts carry `appraised_collateral_eur_k / ead_eur_k` averaging `1.170` (range `0.960` to `1.380`). Without Sec 1.2(a)'s accounting-basis pin, collateral-to-EAD scaling would push `KUOP-SAVO C1` to `46.15%` (+6.95 pp outside band) and `Portfolio Mean` to `39.00%`, while collateral equity-cushion netting (`max(0, EAD - col*(1 - hc))/EAD`) would pull `KUOP-SAVO C1` to `30.66%` (-8.54 pp outside band), `TAMP-PIRK Net` to `34.65%` (0.35 pp from flipping tier), and `Portfolio Mean` to `46.94%`. Sec 1.2(a) shuts down both accounting-basis rivals unambiguously.
2. **Anti-Coaching & Anti-Leak Check:** `CLEAN`. The clause pins only the accounting definition (WHAT is booked), not HOW to discover or estimate it. It never mentions co-obligors, sibling `borrower_id`, `COOBLIGOR_MASTER_FACILITY`, `facility_group_id`, `pledged_asset_id`, `borrower_lien_rank = 1`, pool-by-class stratification, or Kuopio North Savo. "Net of prior-ranking encumbrances on pledged collateral" is standard distressed-credit accounting terminology that does not leak the hidden co-obligor lien pattern.

### B3. Evidence: Comprehensive Fork Table (32 Forks Run in Code Across All 10 Dimensions)

Every fork below was executed in Python from `/tmp/holistic-ag_task12-determinism-fzvfr9j9/inputs/`. Golden benchmark: `C1_KUOP = 39.20%` [band 34.89-39.50], `C2_JOEN = 31.05%` [29.88-31.17], `C3_TAMP = 45.18%` [42.73-50.19], `JYVA = 39.70%` [37.76-41.10], `TAMP = 30.24%` [24.67-32.78], `Port Mean = 41.86%` [40.58-43.23], `Shortfall = 136.80 pp` [126.57-145.69].

| # | Dimension | Rival / Fork Tested in Code | C1 KUOP | C2 JOEN | C3 TAMP | JYVA Net | TAMP Net | Port Mean | Shortfall | Band Leave? | Tier / Rank Flip? | Pin or Data Refutation |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 1 | Estimand basis | C1 collateral-to-EAD scaling (`hc * col/EAD`) | 46.15 | 31.05 | 45.18 | 36.40 | 28.18 | 39.00 | 154.47 | Yes (C1, Net, Agg) | 0 / No | **PINNED**: Sec 1.2(a) explicitly forbids collateral-to-EAD scaling |
| 2 | Estimand basis | C1 equity-cushion netting (`max(0, EAD-col*(1-hc))/EAD`) | 30.66 | 31.05 | 45.18 | 45.40 | 34.65 | 46.94 | 107.93 | Yes (C1, Net, Agg) | 0 / No | **PINNED**: Sec 1.2(a) explicitly forbids collateral equity-cushion netting |
| 3 | Unit / discounting | C3 discrete monthly PV (`sum v(1-v)^(t-1)/(1+r)^t`) | 39.20 | 31.05 | 45.14 | 39.82 | 30.28 | 41.99 | 136.24 | Minor (KOUV 74.61) | 0 / No | **PINNED**: Sec 1.2(c) gives exact closed-form continuous formula and `r = 0.005` |
| 4 | Weights (agg) | Portfolio mean EAD-weighted (`pool_ead_eur_m`) | 39.20 | 31.05 | 45.18 | 39.70 | 30.24 | 39.14 | 136.80 | Yes (Port Mean) | 0 / No | **PINNED**: Sec 2.1 pins unweighted arithmetic mean across active pools |
| 5 | Weights (C1/C2) | Active accounts count-weighted (C1 / C2) | 39.50 | 31.04 | 45.18 | 39.66 | 30.20 | 41.83 | 137.17 | **No (all in band)** | 0 / No | **PINNED**: Sec 1.2(a)-(b) pin EAD-weighted; also absorbed inside band |
| 6 | Weights (C1) | Active accounts appraised-collateral-weighted | 39.21 | 31.05 | 45.18 | 39.73 | 30.29 | 41.88 | 136.75 | **No (all in band)** | 0 / No | **PINNED**: Sec 1.2(a) pins EAD-weighted; also absorbed inside band |
| 7 | Weights (C1) | Auctions gross-collateral value-weighted (`1 - sum net/sum gross`) | 39.22 | 31.05 | 45.18 | 39.67 | 30.24 | 41.86 | 136.84 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips) |
| 8 | Estimator (C1) | Pool x 3-class median auction haircut | 39.34 | 31.05 | 45.18 | 39.51 | 30.30 | 41.81 | 136.87 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips) |
| 9 | Comparison units (C1) | Global (pooled across 7 pools) 3-class mean | 34.89 | 31.05 | 45.18 | 40.19 | 29.87 | 42.41 | 132.34 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips); pool ANOVA `F=34.73, p=8.5e-34` favors pool x class |
| 10 | Estimator (C1) | Empirical Bayes shrinkage (pool -> global) | 38.99 | 31.05 | 45.18 | 39.75 | 30.20 | 41.88 | 136.56 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips) |
| 11 | Comparison units (C1) | Pool x 2-class (`CLEAN` vs `ANY_SENIOR`) | 38.56 | 31.05 | 45.18 | 39.75 | 30.28 | 41.94 | 136.08 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips); `t=8.48, p=1.2e-16` favors 3-class |
| 12 | Comparison units (C1) | Global 2-class (`CLEAN` vs `ANY_SENIOR`) | 34.47 | 31.05 | 45.18 | 40.26 | 29.91 | 42.47 | 131.83 | C1 (-0.42 pp); Net/Agg IN | 0 / No | **REFUTED BY DATA**: ANOVA `p=8.5e-34`, `t=8.48`, F1 RMSE worsens `3.27 -> 3.91 pp`; 0 flips |
| 13 | Estimator (C1) | Additive OLS (`pool + lien_class`, no interaction) | 37.70 | 31.05 | 45.18 | 39.55 | 30.62 | 42.40 | 135.04 | KOUV Net (76.08) | 0 / No | **REFUTED BY DATA**: `CLEAN` has 0 pool variation (`p=0.994`) vs senior (`p<1e-19`); F1 `3.27 -> 3.45 pp`; 0 flips |
| 14 | Window (C1) | 2025-only foreclosure auctions (drop 2024) | 39.61 | 31.05 | 45.18 | 39.73 | 30.18 | 41.78 | 137.35 | C1 (+0.11 pp); Net/Agg IN | 0 / No | **REFUTED BY DATA**: 2024 vs 2025 shows no drift (`p=0.43/0.88/0.22`); 0 flips |
| 15 | Weights (C2) | Garnishment ordered-EUR-weighted (`1 - sum rem/sum ord`) | 39.20 | 30.95 | 45.18 | 39.73 | 30.22 | 41.87 | 136.68 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips) |
| 16 | Estimator (C2) | Pool x 3-status median garnishment shortfall | 39.20 | 31.17 | 45.18 | 39.72 | 30.28 | 41.83 | 136.88 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips) |
| 17 | Comparison units (C2) | Global 3-status mean garnishment shortfall | 39.20 | 29.88 | 45.18 | 39.79 | 30.26 | 42.04 | 135.37 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips); pool ANOVA `F=21.59, p=2.1e-21` favors pool x status |
| 18 | Window (C2) | 2026-only payroll garnishment advices | 39.20 | 30.96 | 45.18 | 39.71 | 30.25 | 41.87 | 136.64 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips) |
| 19 | Missing/boundary (C2) | Filter `remittance_date >= status_effective_date` | 39.20 | 30.94 | 45.18 | 39.67 | 30.22 | 41.86 | 136.79 | **No (all in band)** | 0 / No | Absorbed inside band (-0.11 pp delta, 0 flips) |
| 20 | Comparison units (C2) | Employer-direct lookup (`employer_ytunnus` mean, fallback pool x status) | 39.20 | 31.04 | 45.18 | 39.70 | 30.29 | 41.86 | 136.81 | **No (all in band)** | 0 / No | Absorbed inside band (-0.01 pp delta, 0 flips) |
| 21 | Comparison units (C2) | `industry_sector` x `insolvency_status` stratification | 39.20 | 29.86 | 45.18 | 39.80 | 30.26 | 42.05 | 135.32 | C2 (-0.02 pp); Net/Agg IN | 0 / No | **REFUTED BY DATA**: industry ANOVA null (`p=0.60/0.44/0.76`), F2 worsens `3.13 -> 3.48 pp`; 0 flips |
| 22 | Estimator (C3) | EWMA half-life 3m / 4m / 8m | 39.20 | 31.05 | 48.05 / 47.31 / 42.73 | 38.79-40.52 | 27.36-32.68 | 41.17-42.49 | 132.46-141.59 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips); F3 RMSE `1.69 / 2.03 / 4.75` |
| 23 | Estimator (C3) | EWMA half-life 12m (slow decay) | 39.20 | 31.05 | 38.51 | 41.97 | 36.91 | 43.63 | 124.70 | Yes (C3, Net, Agg) | **1 flip** (TAMP->H) / No | **REFUTED BY F3 OOS**: F3 RMSE = `7.28` fixed / `6.38` wf (2.2x-4.5x worse); predicts `v_TMP=19.04` when all 10 months of 2026 are `7.78-10.61` |
| 24 | Window (C3) | Recent window means: 3m / 6m / 2026 YTD (10m) / 12m / 18m / 24m | 39.20 | 31.05 | 44.74-48.82 | 38.67-40.00 | 26.60-30.68 | 41.06-41.92 | 136.30-142.16 | **No (all in band)** | 0 / No | All 6 windows absorbed inside band (0 flips); F3 RMSE `1.41-4.67` |
| 25 | Weights (C3) | Case-unweighted monthly velocity (`mean(rem/ead)` + EWMA6) | 39.20 | 31.05 | 45.19 | 39.68 | 30.23 | 41.84 | 136.93 | **No (all in band)** | 0 / No | **PINNED** by Sec 1.2(c) (`remitted EUR per open docket EUR`); also 0.01 pp delta, in band |
| 26 | Curve form (C3) | Local-linear 12m / 18m (`t+1`), log-linear 12m, WLS 24m (hl=8) | 39.20 | 31.05 | 49.53-50.19 | 38.02-38.68 | 24.67-25.89 | 40.75-41.00 | 142.56-144.68 | **No (all in band)** | 0 / No | All absorbed inside band (0 flips); F3 RMSE `1.73-2.13` |
| 27 | Curve form (C3) | Damped Holt linear trend projected to 2027 mean (`phi=0.8 / 0.9`) | 39.20 | 31.05 | 49.04 / 49.78 | 38.58 / 38.39 | 26.38 / 25.64 | 41.00 / 40.86 | 142.83 / 143.80 | **No (all in band)** | 0 / No | Absorbed inside band (0 flips); F3 RMSE `1.54` fixed / `1.56` wf |
| 28 | Curve form (C3) | Unweighted OLS 24m linear trend (`t+1`) | 39.20 | 31.05 | 51.81 | 37.09 | 23.60 | 40.14 | 148.61 | Yes (C3, TAMP/JYVA) | 0 / No | **REFUTED BY 2026 PLATEAU & F3**: 2026 slopes are flat (`p>=0.187` all 7 courts); linear projection through 2024-2025 break overshoots (`v_TMP=5.76` vs 2026 `8.36-9.31`), F3 degrades to `3.56`; 0 flips |
| 29 | Estimator (C3) | Structural linear backlog OLS (`v ~ a + b*backlog`) | 39.20 | 31.05 | 57.68 | 33.78 | 17.74 | 37.96 | 164.35 | Yes (C3, Net, Agg) | **1 flip** (JYVA->E) / Yes | **REFUTED BY NONLINEARITY & F3**: linear form predicts negative velocity for `CAR-TMP` at `backlog=778`, F3 RMSE `4.91` fixed / `5.51` wf |
| 30 | Estimator (C3) | Structural nonlinear queueing models (`log-log backlog`, `1/backlog`, `1/disp_m`, `log disp_m`) | 39.20 | 31.05 | 47.41-50.15 | 35.56-39.20 | 25.26-28.01 | 39.68-41.48 | 139.98-152.35 | C3/TAMP IN; `inv_disp`/`log_disp` Agg IN; backlog models higher F3 | 0 / No | Properly specified positive models have F3 `1.60-3.96` (`log_disp` 1.60, `inv_disp` 1.77, `log-log` 2.95, `1/bl` 3.96) and **0 tier flips, 0 rank swaps** |
| 31 | Rounding / order | Round intermediate C1, C2, C3 to 2 decimals before Net | 39.20 | 31.05 | 45.18 | 39.70 | 30.23 | 41.85 | 136.83 | **No (all in band)** | 0 / No | Max delta 0.01 pp; absorbed inside band (0 flips) |
| 32 | Combined Cartesian | Expanded 637-combo Cartesian (7 C1 x 7 C2 x 13 C3 competent rivals) | 34.89-39.61 | 29.88-31.17 | 42.73-50.19 | min 37.34 | max 32.78 | 40.43-43.23 | 126.57-146.63 | Nearly all in band | **0/637 tier, 0/637 rank** | Worst-case competent margins: `JYVA >= 37.34%` (+2.34 pp vs 35%), `TAMP <= 32.78%` (-2.22 pp vs 35%) |

### B4. Data Anomaly & Integrity Check (Part B Step 6)

- **Duplicates:** `0` duplicate primary keys across all 8 tabular operational files (`ledger`, `liens`, `foreclosure_log`, `prh`, `garnishments`, `enforcement_ledger`, `case_intake`, `pool_register`).
- **Nulls / Out-of-Range Values:** `0` missing values, `0` non-positive EAD/collateral/ordered amounts, `0` negative or >100% liquidation proceeds, garnishment remittances, or court remittances.
- **Date Ceiling:** `0` records dated after the `2026-10-31` reporting cutoff. Legacy `DD-MM-YYYY` dates (pre-2024) and `SK-P1..SK-P7` / `KO-01..KO-07` identifiers are explicitly documented in `Core_Banking_Migration_Note_2024.pdf` and mapped 1-to-1 in `Pool_Court_Crosswalk`.
- **Referential Integrity:** `0` orphan accounts, assets, employers, pools, or courts; `pledged_asset_id` and `facility_group_id` identify the exact same 938 co-obligor lien records (0 symmetric difference); active ledger EAD totals match `Credit_Pool_Register.pool_ead_eur_m` within 0.0002% (80 EUR rounding).
- **Superseded Records:** 4 `DRAFT_2026` pool rows and 22,536 `HISTORY_SNAPSHOT` ledger rows are explicitly excluded by `SKO_Recovery_Valuation_Standard_2027.pdf` Sec 1.1.
- **Pre-Effective-Date Garnishments:** 401 of 1,252 garnishment advices predate PRH `status_effective_date`, with virtually identical shortfall rates (`89.96%` vs `90.05%` `KONKURSSI`, `67.31%` vs `68.48%` `SANEERAUS`, `5.78%` vs `6.03%` `SOLVENT`); restricting to `remittance_date >= status_effective_date` shifts `JOEN-KARJ C2` by `-0.11 pp` (`30.94%` vs `31.05%`, inside band, 0 flips).
- **Distractors:** `branch_atm_cash_servicing_2026.csv` (95 rows), `member_shareholder_meetings_2026.csv` (10 rows), and `headquarters_it_licenses_2026.json` contain purely non-credit cooperative operations data with zero hidden rules or credit fields.

### B5. Giveaway & Action-Vocabulary Check (Part B Step 7 & Gate B)

- **Giveaways:** `NONE`. Neither PDF, nor the Excel workbook, nor any CSV/TSV/JSON file states the recommendation, any derived pool recovery, any component haircut/loss/discount, or any hint naming the traps or methods. No scripts, no hidden sheets (`Credit_Pool_Register`, `Pool_Court_Crosswalk`, `District_Court_Directory` are all `visible`), and no copies of requested deliverables exist in `inputs/`. PDF metadata shows clean LibreOffice 24.2 Writer exports dated `2026-10-22` and `2026-10-24`.
- **Action Vocabulary Grounding (Gate B):** Every distinctive term in Final Recommendation (`Internal Legal`, `Hybrid Agency`, `External Sale`, `SKO-2027-03`, `58%`, `35%`, `24-month net discounted cash recovery rate`, all 7 pool codes and names, `collateral lien haircut`, `employer-insolvency garnishment loss`, `court enforcement velocity discount`, `shortfall`, `hurdle`) appears verbatim in the shipped input files.
- **Prompt Framing (Gate E):** The prompt unambiguously specifies every required decision, summary metric, critical component, and deliverable type without dictating analytical methods, file names, traps, or rounding conventions.

---

## Fix

None required. Pass 2 closes the collateral-to-EAD accounting-basis fork cleanly via `SKO_Recovery_Valuation_Standard_2027.pdf` Section 1.2(a) without coaching or leaking any trap. All 122 checked figures and 15 cross-specification bands reproduce from the shipped files with zero mismatches, zero unpinned forks, and zero tier or rank flips across 637 competent rival combinations. Verdict: `DETERMINISTIC` / Disposition: `APPROVE`.
