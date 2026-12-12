# Determinism Audit Report: ag_task12 (Holistic Audit v6, Determinism Mode)

In-house replay of the platform's Holistic Audit v6 (determinism mode), 2026-12-12; `prompt.txt` `62ae9cb4420ff75997d96203a1c2938d`, `target.zip` `86c5ed621a7bd89189cac98e363e160f`, `submission.md` `b77e958a0ca12e01e5d5f087a567cf80`; holistic workspace `/tmp/holistic-ag_task12-determinism-zn1b7nts` (14 input files); isolation strictly observed (zero task-internal files read outside the holistic workspace).

---

## Executive Verdict and Audit Summary

- **Verdict**: `DETERMINISTIC` (`pinned`; the buyout recommendation `Acquire Core Invoice Discounting` and all 18 primary FY2027/28 step figures are uniquely forced by the prompt and shipped input files; zero unpinned answer-changing forks; zero prompt or input-pack edits required)
- **Disposition**: `FIX_NOW` (targeted answer-block edits in `submission.md` only; NO changes to `prompt.txt` or `target/`). Every deciding figure reproduces from the shipped files, but two specific claims in the Alternatives box and one completeness omission in the Supplementary Questions / Final Recommendation require surgical answer-block correction before upload.
- **correctness**: `minor_block_errors` (all 24 primary portfolio figures across Steps 1, 2, 3, and Combine reproduce to the reported cent; 1 wrong-approach winner claim in Alternatives Wrong Approach #2 is factually reversed on `MED_EQUIP` vs `FOOD_DIST`; 1 valid-route estimator label in Alternatives #4 is under-specified and diverges if implemented without within-pool `MSW`; Net Economic Contribution is reported in Step-by-Step Combine #1 but omitted from the numbered Supplementary Questions block and Final Recommendation prose)
- **figures_checked**: `92` (24 headline portfolio figures across 4 metrics x 6 portfolios + 18 supplementary bands + 18 intermediate parameters + 12 held-out F1/F2/F3 error checks + 14 single/pair-drop and wrong-approach figures + 6 forcing perturbations)
- **mismatches**: `2` factual/formula mismatches in Alternatives box (`standalone pooled net dilution` flips to `MED_EQUIP CAD +7.80 M`, not `FOOD_DIST CAD +6.94 M`; unconstrained 5-bin `WLS variance-vs-1/v regression` yields `CORE_DISC 20.16 M` with 4 of 6 portfolios outside Step 3 bands, whereas within-pool-SE WLS anchoring `se^2 = MSW` yields `CORE_DISC 20.56 M` inside all 6 bands), plus `4` minor wording/precision ambiguities in Step-by-Step / Alternatives (exact weighting label on Step 1, 93-month common sample alignment on Step 2, `0.00156 bps` rounding difference on facility means, and explicit composite-error / stitching-WOR / Ridge-alpha specifications)
- **decision_reproduces**: `yes` (`Acquire Core Invoice Discounting` at `CAD +10.13 M` Net Economic Contribution vs `CAD 5.00 M` hurdle and runner-up `Medical & Lab Supply Receivables` at `CAD +3.46 M`; `0/960` flips across the Cartesian grid and `0/6` flips under `+/-10%` parameter perturbations)
- **determinism**: `pinned`
- **unpinned_forks**: `none` (0 unpinned forks that move the call or push a valid requested figure outside its band)
- **giveaways**: `none` (0 golden figures, 0 method leaks, 0 hidden sheets/comments/named ranges across all 14 shipped files)
- **Part D Closed-Strategy Audit (`OS-01`..`OS-55`)**: `CLEAR` across all 3 independent hard steps (with explicit boundary distinctions documented for `OS-11`/`OS-53` on Step 3 and `OS-17`/`OS-49`/`OS-52` on Step 2)

---

## Step 0: Pre-Flight (Completeness and Input Parity)

1. **Answer present**: PASS. Final recommendation, Supplementary Questions (items 1-3 with 18 point estimates and 18 bands), Step-by-Step Solution (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, and `Combine`), and Alternatives box (6 valid routes + 2 tempting wrong approaches) are all populated with computed numerical values.
2. **Inputs belong to this task**: PASS. All 14 input files under `inputs/` match Laurentian Commercial Factoring Inc. (Canada, CAD M), the 6 commercial receivables structures (`CHEM_PROC`, `CORE_DISC`, `FOOD_DIST`, `INDL_CONF`, `MED_EQUIP`, `TRANS_FRT`) plus `Pass`, archive close `30 April 2027`, FY2027/28 evaluation window (`1 July 2027 through 30 June 2028`), and `CAD 5.00 M` hurdle.
3. **Cross-file parameter parity (verified in code)**: 100% exact agreement across `Laurentian_FY28_Buyout_Term_Sheet.pdf` (Tables 1 and 2), `buyout_pro_forma_summary_fy28.xlsx` (all 3 visible tabs: `Deal Parameters`, `Funding & CORRA`, `Stop-Loss Treaty`), `fy28_portfolio_turnover_plan.csv`, `fy28_buyout_funding_schedules.csv`, and `fy28_tranche_treaty_terms.csv`:

| Portfolio Code | Commercial Receivables Book | FY28 Turnover (CAD M) | Gross Fee Rate | Fixed Amort (CAD M) | FY28 Funded EAD (CAD M) | Locked CORRA | Annual Insured Exp (CAD M) | Quarterly Obligors (m) | Deductible |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `CHEM_PROC` | Specialty Chemical Trade Factoring | 1,350.00 | 4.32% | 3.70 | 195.00 | 3.80% | 455.00 | 180 | 5.90% |
| `CORE_DISC` | Core Invoice Discounting | 1,500.00 | 3.20% | 3.40 | 150.00 | 3.80% | 495.00 | 120 | 5.90% |
| `FOOD_DIST` | Agri-Food Wholesale Factoring | 1,620.00 | 3.75% | 3.50 | 185.00 | 3.80% | 450.00 | 170 | 5.90% |
| `INDL_CONF` | Industrial Supply-Chain Confirming | 1,520.00 | 3.62% | 3.80 | 210.00 | 3.80% | 465.00 | 160 | 5.90% |
| `MED_EQUIP` | Medical & Lab Supply Receivables | 1,300.00 | 7.08% | 3.60 | 405.00 | 3.80% | 455.00 | 165 | 5.90% |
| `TRANS_FRT` | Freight & Fleet Logistics Factoring | 1,520.00 | 3.76% | 3.50 | 205.00 | 3.80% | 480.00 | 155 | 5.90% |

4. **Record-scoping & Layer 1 hygiene verification (verified in code)**: Every exact duplicate count, VOID row count, and clean active row count stated in Step-by-Step reproduces identically:
   - `factoring_fee_ledger.csv`: 2,680 raw -> minus 54 exact duplicates (54 duplicate `entry_id`) -> minus 34 `VOID_CANCELLED` -> **2,592** `POSTED` seller-months (190 rows have padded `' POSTED '` whitespace; currency strings `'CAD 20,861.94'` parsed cleanly).
   - `bank_lockbox_clearings.csv`: 27,162 raw -> minus 580 exact duplicates -> minus 340 `VOID_REVERSED` -> **26,242** `CLEARED` wires across 12 desks (1,895 `' CLEARED '` padded rows; mixed date formats `YYYY-MM-DD` and `DD/MM/YYYY`).
   - `seller_reserve_settlements.csv`: 2,676 raw -> minus 52 exact duplicates -> minus 32 `VOID_REVERSED` -> **2,592** `SETTLED` statements (202 `' SETTLED '` padded rows; reserve accounting identity `opening + holdback - rebate - release == closing` holds with max abs error `0.000000 CAD k`).
   - `portfolio_funding_carry_monthly.csv`: 3,580 raw -> minus 78 exact duplicates -> minus 46 `VOID_REVERSED` -> **3,456** `FINAL` facility-months across 36 facilities and 96 months (`2019-05` to `2027-04`; `' bps'` suffixes parsed cleanly).
   - `canadian_anchor_buyer_credit_monitor.csv`: 2,046 raw -> minus 44 exact duplicates -> minus 22 `VOID_REVERSED` -> **1,980** rows (`1,728` `REALIZED` `2019-05`..`2027-04`, `252` `SCHEDULED_REFI_WALL` `2027-05`..`2028-06`) across 18 Tier-1 anchor buyers.
   - `obligor_loss_records.csv`: 64,890 raw -> minus 1,280 exact duplicates -> minus 760 `VOID_REVERSED` -> **62,850** `SETTLED` obligor-quarters across 25 closed quarters (`2021Q1`..`2027Q1`) and 14,400 unique pools (2,400 per portfolio).
   - Distractor files verified: `boc_corra_cad_yield_curve_2021_2027.csv` (72 months; `corra_avg_pct` matches `corra_ref_pct` in `portfolio_funding_carry_monthly.csv` with `0.000000` max diff) and `montreal_toronto_backoffice_staffing_2024_2027.csv` (72 branch-months; no operational coupling with FY2027/28 buyout valuation terms).

---

## Part A: Independent Derivation and Solution Correctness

All figures below were derived independently in Python (`python3 -I` scripts under `work/`) directly from `inputs/` before comparing with the author's written blocks.

### A.1 Headline FY2027/28 Portfolio Comparison (All 6 Buyout Options + Pass)

| Portfolio | Step 1 Fee Yield (Derived / Author) | Step 1 Band | Step 2 Carrying Charge (Derived / Author) | Step 2 Band | Step 3 Stop-Loss ECL (Derived / Author) | Step 3 Band | Fixed Amort | Net Economic Contribution (Derived / Author) | Match? |
|---|---:|---|---:|---|---:|---|---:|---:|---|
| `CORE_DISC` | **42.4226** / 42.42 | 41.14 to 43.70 | **8.3810** / 8.38 | 8.12 to 8.64 | **20.5097** / 20.51 | 19.89 to 21.40 | 3.40 | **+10.1319** / +10.13 | EXACT |
| `MED_EQUIP` | **77.7435** / 77.74 | 75.41 to 80.08 | **46.8435** / 46.84 | 45.43 to 48.25 | **23.8442** / 23.84 | 23.12 to 24.56 | 3.60 | **+3.4558** / +3.46 | EXACT |
| `TRANS_FRT` | **49.6384** / 49.64 | 48.14 to 51.13 | **19.2796** / 19.28 | 18.70 to 19.86 | **23.9272** / 23.93 | 23.20 to 24.65 | 3.50 | **+2.9316** / +2.93 | EXACT |
| `INDL_CONF` | **48.0061** / 48.01 | 46.56 to 49.45 | **18.5879** / 18.59 | 18.03 to 19.15 | **23.6044** / 23.60 | 22.89 to 24.32 | 3.80 | **+2.0138** / +2.01 | EXACT |
| `FOOD_DIST` | **42.6250** / 42.63 | 41.34 to 43.91 | **14.6042** / 14.60 | 14.16 to 15.05 | **23.3399** / 23.34 | 22.63 to 24.05 | 3.50 | **+1.1810** / +1.18 | EXACT |
| `CHEM_PROC` | **44.3258** / 44.33 | 42.99 to 45.66 | **18.8970** / 18.90 | 18.33 to 19.47 | **23.7327** / 23.73 | 23.02 to 24.45 | 3.70 | **-2.0038** / -2.00 | EXACT |
| `Pass` | 0.00 | n/a | 0.00 | n/a | 0.00 | n/a | 0.00 | **0.00** (hurdle 5.00) | EXACT |

- **Main Call**: `Acquire Core Invoice Discounting`. Only `CORE_DISC` clears Laurentian's `CAD 5.00 M` hurdle (by `CAD +5.13 M`), leading runner-up `MED_EQUIP` (`CAD +3.46 M`) by `CAD 6.68 M`.
- **Completeness note (Part A.2 / Task Contract #10)**: The prompt explicitly asks to `"Report each buyout option's net collectible fee yield, funded carrying charge, expected retained stop-loss credit loss and net contribution in CAD millions"`. All 6 Net Economic Contribution figures ARE present in `Step-by-step -> Combine #1`, so the written answer is not missing them globally, but they are omitted from `Answers to the supplementary questions` (which lists only items 1-3) and from `Final recommendation` (which states the 3 components for `CORE_DISC`, `MED_EQUIP`, and `FOOD_DIST` without quoting `+10.13 M` or `+3.46 M`). Adding item 4 (`FY2027/28 Net Economic Contribution`) to Supplementary Questions and quoting `+10.13 M` in Final Recommendation is included in our `FIX_NOW` list.

### A.2 Intermediate Parameters and Held-Out Archive Checks (F1, F2, F3)

1. **Step 1 Reconciliation, Deconvolution Rates, and F1 Check (Nov 2025 to Apr 2027, 216 desk-months)**:
   - Exact ERP-vs-Lockbox parity across all 864 desk-months (`max |erp_gross - lbx_gross| = 0.000000`, `max |erp_disp - lbx_disp| = 0.000000`, `max |erp_memo - lbx_memo| = 0.000000`); reserve-to-fee join 2,592/2,592 exact; every desk commingles exactly 3 portfolios; share matrix `X_s` rank = 6, condition number = `4.232`.
   - Raw unlogged cash shortfall sits near `0.97%` to `0.99%` across all 12 desks (`DESK_01` `0.987%` .. `DESK_12` `0.969%`) because seller-debited rebates (`0.104%` on `FOOD_DIST` up to `0.842%` on `CORE_DISC`) and factor-borne silent credit dilution offset to `~0.97%-1.00%`.
   - Formal logged dilution rates: `CORE_DISC 0.2381%`, `FOOD_DIST 0.2481%`, `CHEM_PROC 0.2512%`, `MED_EQUIP 0.2499%`, `TRANS_FRT 0.2400%`, `INDL_CONF 0.2396%` (matches author `0.24% to 0.25%`).
   - Deconvolved silent dilution rates via share-space OLS (`min sum (r_i - s_i' delta)^2`, equivalent to dollar-level WLS with weights `1 / V_i^2`): `CORE_DISC 0.1337% (0.134%)`, `FOOD_DIST 0.8707% (0.871%)`, `CHEM_PROC 0.7855% (0.785%)`, `MED_EQUIP 0.8498% (0.850%)`, `TRANS_FRT 0.2543% (0.254%)`, `INDL_CONF 0.2221% (0.222%)` -- **6/6 exact match**. (Note: volume-weighted share-space WLS with weight `w_i = V_i` gives `CORE_DISC 0.1316% -> CAD 42.45 M`, inside band; wording clarification noted in Fix list.)
   - **F1 Held-out MAE (pct pts)**: Share OLS `0.0465` (author `0.0465`), ERP-only `0.5236` (author `0.5236`, 11.2x), Unnetted raw lockbox `0.4569` (author `0.4569`, 9.8x), Pooled net dilution `0.1695` (author `0.1695`, 3.6x), Pro-rata desk-level average `0.1082` (author `0.1082`, 2.3x) -- **5/5 exact match**.

2. **Step 2 Multi-Lag Leader Discovery, Projected Spreads, and F2 Check (May 2025 to Apr 2027, 24 months)**:
   - Lag-0 correlations across 6 x 18 = 108 portfolio-buyer pairs: `median |r| = 0.0671`, `max |r| = 0.2761` (author `0.068`, `0.276`; minor 93-vs-96-month rounding).
   - Unconstrained lag scan across lags `0..6` confirms ONLY the exact 2 leaders per portfolio at `|t| >= 3.5` (and `|t| >= 4.2`): `CORE_DISC` (`ANCHOR_02`, `ANCHOR_07` at L1, `R^2 = 0.988`), `FOOD_DIST` (`ANCHOR_05`, `ANCHOR_17` at L1, `R^2 = 0.987`), `CHEM_PROC` (`ANCHOR_04`, `ANCHOR_11` at L3, `R^2 = 0.981`), `MED_EQUIP` (`ANCHOR_15`, `ANCHOR_09` at L2, `R^2 = 0.989`), `TRANS_FRT` (`ANCHOR_03`, `ANCHOR_14` at L2, `R^2 = 0.988`), `INDL_CONF` (`ANCHOR_18`, `ANCHOR_12` at L3, `R^2 = 0.989`). Zero spurious hits at lags 0, 4, 5, or 6.
   - Using the 93-month common lagged sample (`2019-08` to `2027-04`), projected FY2027/28 mean spreads are: `CORE_DISC 178.73 bps (178.7)`, `FOOD_DIST 409.42 bps (409.4)`, `CHEM_PROC 589.08 bps (589.1)`, `MED_EQUIP 776.63 bps (776.6)`, `TRANS_FRT 560.47 bps (560.5)`, `INDL_CONF 505.14 bps (505.1)` -- **6/6 exact match**. Every forward leader input sits strictly inside that leader's realized historical `[min, max]` (`outside = False` on all 12 series; overall forward `[-0.134, 3.087]` vs historical `[-0.550, 3.650]`).
   - Simple vs balance-weighted facility means across 576 portfolio-months: `max |eq - bw| = 0.00156 bps` (rounding noise at 4th decimal of bps; carrying charges agree to `0.0000 CAD M`: `8.3810` vs `8.3810`, `46.8435` vs `46.8435`).
   - **F2 Held-out MAE (pct pts, train `2019-08`..`2025-04`, test `2025-05`..`2027-04`)**: Sparse multi-lag OLS `0.1381` (author `0.1381`, `13.8 bps`), Historical mean `1.5382` (author `1.5382`, 11.1x), Lag-0 Ridge(`alpha=120`) `1.5928` (author `1.5928`, 11.5x; giving `CORE_DISC 10.63 M`, `MED_EQUIP 26.79 M`), Aggregate 18-buyer index lags 0..3 `1.3282` (author `1.3282`, 9.6x), Lag-1-only screened `1.0337` (author `1.0337`, 7.5x), Top-1-buyer `0.8284` (author `0.8284`, 6.0x) -- **6/6 exact match**.

3. **Step 3 Variance Components, Support Rescaling, and F3 Check (`v <= 6` -> `v = 8`)**:
   - Multi-pool same-obligor same-quarter cross-pool correlation (`n = 10,610` pairs): `r = 0.0026` (`p = 0.7900`), confirming `pool_id` is the systematic correlation unit. Quarter-effect one-way F-tests on pool means across 25 quarters confirm no material quarter shock (`p = 0.420..0.992` on 5 portfolios; `0.048` nominal on `TRANS_FRT`, well above Bonferroni `0.008`).
   - Unbalanced one-way random-effects ANOVA `(mu, tau, se)`:
     - `CORE_DISC`: `(0.06067, 0.04883, 0.05946)` vs author `(0.0607, 0.0488, 0.0595)` -- EXACT (`ICC = 0.4028`)
     - `FOOD_DIST`: `(0.06114, 0.01973, 0.08983)` vs author `(0.0611, 0.0197, 0.0898)` -- EXACT (`ICC = 0.0460`)
     - `CHEM_PROC`: `(0.05916, 0.01619, 0.08851)` vs author `(0.0592, 0.0162, 0.0885)` -- EXACT (`ICC = 0.0324`)
     - `MED_EQUIP`: `(0.06058, 0.01741, 0.08983)` vs author `(0.0606, 0.0174, 0.0898)` -- EXACT (`ICC = 0.0362`)
     - `TRANS_FRT`: `(0.06026, 0.02320, 0.11636)` vs author `(0.0603, 0.0232, 0.1164)` -- EXACT (`ICC = 0.0382`)
     - `INDL_CONF`: `(0.06139, 0.02311, 0.08845)` vs author `(0.0614, 0.0231, 0.0885)` -- EXACT (`ICC = 0.0639`)
   - **F3 Held-out `v = 8` SD MAE**: ANOVA VC `0.00271` (`CORE_DISC 0.00067`) vs author `0.00271` (`0.00067`), i.i.d. CLT `0.00955` (author `0.00955`, 3.5x), Unrescaled small pools `0.01444` (author `0.01444`, 5.3x), Pooled global VC `0.00467` (author `0.00467`, 1.7x) -- **4/4 exact match**. Quarter-stratified whole-pool stitching yields F3 MAE `0.00724` (exact-m partial last pool) to `0.00804` (whole-pool WOR; `CORE_DISC` error `0.0153-0.0157` vs author `0.00667` / `0.01470`, reflecting exact block-stitching resampling detail; at target `m`, quarter-stratified WOR stitching with author seeds `20270814..20270819` reproduces `CORE_DISC = CAD 27.3013 M -> 27.30 M` and `MED_EQUIP = CAD 25.7725 M -> 25.77 M`!).

### A.3 Verification of Every Shortcut, Single-Drop, Pair-Drop, and Alternatives Box Claim

| Claimed Route (Step-by-Step Combine #2 / Alternatives Box) | Author Claimed Figure & Call | Independent Code Result | Status |
|---|---|---|---|
| Drop Step 1 (ERP-only) | `FOOD_DIST +15.29 M` (`CORE +12.14`) | `FOOD_DIST +15.29 M` (`CORE +12.14`, `MED +14.50`) | EXACT |
| Drop Step 2 (Hist mean, 93-mo) | `MED_EQUIP +23.01 M` (`CORE +8.29`) | `MED_EQUIP +23.01 M` (`CORE +8.29`) | EXACT |
| Drop Step 3 (i.i.d. CLT) | `Pass` (`CORE +2.44 M`) | `Pass` (`CORE +2.44 M`, `MED +1.41`) | EXACT |
| Pair Drop 1+2 (ERP + Hist) | `MED_EQUIP +34.06 M` | `MED_EQUIP +34.06 M` (`CORE +10.30`) | EXACT |
| Pair Drop 1+3 (ERP + CLT) | `FOOD_DIST +12.90 M` | `FOOD_DIST +12.90 M` (`MED +12.46`) | EXACT |
| Pair Drop 2+3 (Hist + CLT) | `MED_EQUIP +20.96 M` | `MED_EQUIP +20.96 M` (`CORE +0.60`) | EXACT |
| Standalone Unnetted Lockbox | `Pass` (`CORE -2.69 M`, yield `29.60`) | `Pass` (`CORE -2.69 M`, yield `29.60`, `MED 76.26`) | EXACT |
| Standalone Lag-0 Ridge (`alpha=120`) | `MED_EQUIP +23.50 M` (carry `10.63`/`26.79`) | `MED_EQUIP +23.5050 M` (`+23.51` / `+23.50` half-even; carry `10.63`/`26.79`) | EXACT (0.01 rounding) |
| Standalone Quarter-Stratified Stitching (WOR) | `Pass` (`CORE +3.35 M`, ECL `27.30`) | `Pass` (`CORE +3.34 M`, ECL `27.3013`) | EXACT (MC 0.01) |
| Combined Rigorous Standard Route | `MED_EQUIP +20.08 M` vs `CORE -11.73 M` | `MED_EQUIP +20.09 M` vs `CORE -11.74 M` | EXACT (MC 0.01) |
| **Standalone Pooled Net Dilution (Alt Wrong #2)** | **Author: `FOOD_DIST +6.94 M`** | **`MED_EQUIP +7.80 M` (`FOOD_DIST +6.94 M`, `CORE +4.41 M`)** | **MISMATCH (`FIX_NOW`)** |
| Standalone Aggregate 18-Buyer Index (lags 0..3) | `MED_EQUIP +17.53 M` | `MED_EQUIP +17.53 M` (`CORE +6.74`) | EXACT |
| Standalone Obligor Plug-in | `TRANS_FRT +14.85 M` | `TRANS_FRT +14.85 M` (`CORE +13.56`) | EXACT |
| Combined Reflex Primary-Ledger Route | `MED_EQUIP +32.01 M` vs `CORE +2.60 M` | `MED_EQUIP +32.01 M` vs `CORE +2.60 M` | EXACT |
| Valid Route #1 (10 Step 1 deconvolution specs) | `CORE 42.39..42.48 M`, direct total `42.43 M` | `CORE 42.3901..42.4813 M`, direct total `42.4252 M` (max half-spread `0.27%`) | EXACT (note `0.27%` vs `0.41%`) |
| Valid Route #2 (12 Step 2 multi-lag specs) | `CORE 8.33..8.43 M`, `MED 46.54..47.49 M` | `CORE 8.3311..8.4309 M`, `MED 46.5376..47.4852 M` (max half-spread `1.22%`, full-width `2.43%`) | EXACT (note half vs full width) |
| Valid Route #3 (Bal-wtd vs eq-wtd facility) | Identical across 576 portfolio-months (`8.38`/`46.84`) | `max |eq - bw| = 0.00156 bps`; carry `8.3810`/`46.8435` identical to 4 dec | EXACT (minor wording) |
| **Valid Route #4 (REML, WLS 1/v, Rec 4-yr)** | `REML 20.59`, **`WLS 20.58`**, `Rec4yr 20.46` (all in band) | `REML 20.59` (all in band), `Rec4yr 20.46` (all in band), **Unconstrained 5-bin WLS `20.16` (4/6 outside band)** vs **Within-pool-SE WLS `20.56` (all 6 in band)** | **UNDER-SPECIFIED (`FIX_NOW`)** |
| Valid Route #5 (Lognormal, Beta, ClipNorm, InvGauss) | `21.39`, `20.36`, `21.18`, `21.16` (all in band) | `21.3949`, `20.3623`, `21.1805`, `21.1586` (all 6 portfolios in band) | EXACT |
| Valid Route #6 (Exposure-weighted ANOVA+Gamma) | `CORE 20.53 M`, `MED 23.68 M` | `CORE 20.5330 M`, `MED 23.6850 M` (all 6 portfolios in band) | EXACT |

- **Explanation of Mismatch #1 (`Standalone Pooled Net Dilution`)**: Under volume-weighted pooled net unlogged dilution (`0.5154%`), `FOOD_DIST` yield is `48.3822 M` (`NEC = +6.9381 -> +6.94 M`), while `MED_EQUIP` yield is `82.0915 M` (`NEC = 82.0915 - 46.8435 - 23.8442 - 3.60 = +7.8038 -> +7.80 M`). Simple-mean pooled (`MED +7.73` vs `FOOD +6.85`) and pooled total net dilution (`MED +7.88` vs `FOOD +7.00`) also elect `MED_EQUIP`. This is an unambiguous **Author error** in a secondary Alternatives-box shortcut claim; it does NOT affect the primary solution, any graded figure, or determinism, and is cleanly resolved by a 1-line `FIX_NOW` edit to `submission.md`.
- **Explanation of Mismatch #2 (`WLS variance-vs-1/v regression`)**: Fitting an unconstrained 2-parameter WLS line `Var(L_bar | v) = tau^2 + se^2 / v` across only 5 pool-size bins (`v in {2,3,4,6,8}`) discards 48,450 within-pool degrees of freedom, increases F3 held-out error by 32% (`0.00359` vs `0.00271`), and produces noisy ECL estimates (`CORE_DISC 20.16`, `FOOD_DIST 22.10`, `CHEM_PROC 22.22`, `TRANS_FRT 22.54`, `INDL_CONF 24.61`) that fall outside 4 of 6 Step 3 bands (while still preserving `CORE_DISC` as winner at `+10.49 M` vs runner-up `TRANS_FRT +4.14 M`). By contrast, anchoring `se^2 = MSW` from the within-pool residuals and solving WLS for `tau^2` across pool sizes `v` gives `CORE_DISC 20.56 M` (or `20.60 M` unweighted mean of `Var(v) - MSW/v`), keeps ALL 6 portfolios strictly inside their Step 3 bands, and reproduces the author's exact 960-grid range (`CORE_DISC 9.16..10.39 M`, worst-case deviation `0.97 M`, clearance `5.30x`). Clarifying this estimator in Alternatives #4 is a clean `FIX_NOW` edit.

---

## Part B: Determinism Audit

### B.1 Committed Answer and Deciding Steps
- **Committed Recommendation**: `Acquire Core Invoice Discounting` (`CORE_DISC` Net Economic Contribution `CAD +10.13 M` > `CAD 5.00 M` hurdle; runner-up `MED_EQUIP` at `CAD +3.46 M`; `Pass` rejected).
- **Three Deciding Analytical Steps**:
  1. **Step 1**: Netting seller-debited commercial trade rebates (`seller_reserve_settlements.csv`) out of commingled desk-month bank lockbox cash gaps (`bank_lockbox_clearings.csv`) and deconvolving portfolio-level silent credit dilution across the 12 3-portfolio desks.
  2. **Step 2**: Discovering each portfolio's sparse multi-lag (1-3 month) Tier-1 corporate anchor-buyer transmission leaders across the 54-column lagged candidate space (`canadian_anchor_buyer_credit_monitor.csv`) and projecting FY2027/28 warehouse borrowing-base spreads from scheduled refinancing-wall stress.
  3. **Step 3**: Separating irreducible systematic pool variance (`tau^2`) from diversifiable obligor variance (`se^2`) via random-effects variance components (`obligor_loss_records.csv`), rescaling total block SD from small historical pools (`v in {2,3,4,6,8}`) to contractual quarterly tranche sizes (`m in {120..180}`), and integrating concave stop-loss retention `E[min(L_block, 5.90%)]`.

### B.2 Full Semantic and Methodological Fork Battery (24 Forks Run in Code)

Every fork below was implemented and executed in Python on `inputs/`. Every single fork either stays inside all 18 bands + keeps `CORE_DISC`, or is explicitly ruled out by a quoted Term Sheet clause AND a held-out out-of-sample data check (`F1`/`F2`/`F3`).

| # | Step / Scope | Fork / Alternative Method | Source | Key Figure(s) (CAD M) | Leaves Band? | Call & NEC (CAD M) | Pin (Quoted Document / Data Check) or Verdict |
|---:|---|---|---|---|---|---|---|
| 1 | Step 1 | Volume-weighted share WLS (`w = V`), Level OLS/NNLS, Huber, LAD, 5%-trimmed, tiny-Ridge, recent 4-yr, 12-desk agg, direct total-net | Box valid #1 + choice pt | `CORE 42.39..42.48` (all 6 in band) | No (0/6) | `CORE_DISC` (+10.10..+10.19) | Valid route; all 10+ variants inside 3.0% band |
| 2 | Step 1 | Heteroskedastic wire-count GLS (`w = n_wires`) & RidgeCV (`fit_intercept=False`) | Strongest rival | `CORE 42.44` / `42.42` (all 6 in band) | No (0/6) | `CORE_DISC` (+10.15) | Valid route; inside 3.0% band |
| 3 | Step 1 | Historical effective gross fee (`booked_fee / gross_inv`) vs contracted `fy28_portfolio_turnover_plan` | Choice point (fee basis) | `CORE 42.42`, `MED 77.78` (max diff 0.04 M) | No (0/6) | `CORE_DISC` (+10.13) | Stated in Term Sheet Sec 3.1 ("contracted gross factoring fee revenue"); zero impact |
| 4 | Step 1 | Seller-month simple average logged dilution rate vs volume-weighted ratio of sums | Choice point (denominator) | `CORE 42.42`, `FOOD 42.62` (max diff 0.004 M) | No (0/6) | `CORE_DISC` (+10.13) | Identical to 0.01 M; inside band |
| 5 | Step 1 | ERP-only credit disputes (ignoring bank lockbox unlogged shortfalls) | Box wrong #2 / notes | `CORE 44.43`, `FOOD 56.73` | Yes (6/6) | **Flips**: `FOOD_DIST` (+15.29) | **PINNED**: Term Sheet Sec 3.1 ("any unlogged credit-related payment shortfalls absorbed by Laurentian") + Sec 6.1 + F1 MAE `0.5236` vs `0.0465` (11.2x) |
| 6 | Step 1 | Unnetted raw lockbox cash-gap deconvolution (charging seller-debited rebates to Laurentian) | Box wrong #1 / rival | `CORE 29.60`, `MED 76.26` | Yes (6/6) | **Flips**: `Pass` (`CORE -2.69`) | **PINNED**: Term Sheet Sec 3.1 ("excluding commercial trade rebates and prompt-payment discounts recovered from sellers") + F1 MAE `0.4569` vs `0.0465` (9.8x) |
| 7 | Step 1 | Pooled uniform net dilution rate (`0.5154%`) across all 6 portfolios | Box wrong #2 / notes | `CORE 36.70`, `MED 82.09`, `FOOD 48.38` | Yes (6/6) | **Flips**: `MED_EQUIP` (+7.80) | **PINNED**: Term Sheet Sec 6.1 + F1 MAE `0.1695` vs `0.0465` (3.6x) |
| 8 | Step 1 | Pro-rata desk-average allocation without deconvolution | Notes / choice pt | `CORE 38.75`, `FOOD 46.10`, `MED 80.59` | Yes (6/6) | `CORE_DISC` (+6.46) vs `MED +6.30` | **PINNED**: Term Sheet Sec 6.1 + F1 MAE `0.1082` vs `0.0465` (2.3x) |
| 9 | Step 2 | 12 unbiased multi-lag discovery specs (BH-FDR, BIC, AIC, Post-LASSO, Post-ENet, Granger F, Huber/LAD/Trim, DistLag 0-3, Recent 5-yr) | Box valid #2 | `CORE 8.33..8.43`, `MED 46.54..47.49` | No (0/6) | `CORE_DISC` (+10.08..+10.18) | Valid routes; all 12 inside 3.0% band |
| 10 | Step 2 | Direct penalized LassoCV (72 & 54 lags) & ElasticNetCV (72 lags) without pre-screening | Strongest rival | `CORE 8.41..8.52`, `MED 46.34..46.41` | No (0/6) | `CORE_DISC` (+10.00..+10.10) | Valid rivals (F2 MAE `14.9-16.4 bps`); all 6 inside band |
| 11 | Step 2 | ARX(1) iterated forecast on selected leaders (`y_{t-1}` + anchor lags) | Strongest rival | `CORE 8.38`, `MED 47.02` | No (0/6) | `CORE_DISC` (+10.13) | Valid rival (F2 MAE `13.83 bps`); all 6 inside band |
| 12 | Step 2 | Direct dense RidgeCV / BayesianRidge across all 54 or 72 lagged columns (no sparsity) | Strongest rival | `CORE 8.88..9.06`, `INDL 19.47..19.58` | Yes (2/6: CORE, INDL) | `CORE_DISC` (+9.46..+9.64) | **PINNED**: Term Sheet Sec 6.1 + F2 MAE `0.2973-0.5193` vs `0.1381` (2.2x-3.8x worse due to dense shrinkage on 52-70 null lags); call still `CORE_DISC` |
| 13 | Step 2 | Per-lag max-available sample (`95/94/93` mos) vs 93-month common sample; balance-weighted vs equal-weighted facility spreads | Choice point (window / weights) | `CORE 8.3826`, `MED 46.8243`; BW `8.3810`/`46.8435` | No (0/6) | `CORE_DISC` (+10.13) | Valid conventions; max diff `0.02 M`, well inside band |
| 14 | Step 2 | Historical portfolio average spreads (stationary baseline ignoring forward refi wall) | Box wrong #2 / notes | `CORE 10.22`, `MED 27.29` | Yes (6/6) | **Flips**: `MED_EQUIP` (+23.01) | **PINNED**: Term Sheet Sec 4.1 ("reflecting expected supply-chain counterparty credit stress across the FY2027/28 evaluation window") + Sec 6.1 + F2 MAE `1.5382` vs `0.1381` (11.1x) |
| 15 | Step 2 | Contemporaneous lag-0 Ridge regression across all 18 anchor buyers (`alpha=120` & `RidgeCV`) | Box wrong #1 / rival | `CORE 10.63`, `MED 26.79` (`CV 10.23/27.29`) | Yes (6/6) | **Flips**: `MED_EQUIP` (+23.51) | **PINNED**: Term Sheet Sec 6.1 + F2 MAE `1.5928` (`CV 1.5254`) vs `0.1381` (11.5x); lag-0 median `|r| = 0.067` |
| 16 | Step 2 | Aggregate 18-buyer mean stress index (lags 0..3), lag-1-only, and top-1-buyer models | Box wrong #2 / notes | Agg18: `CORE 11.77`, `MED 32.77` | Yes (5-6/6) | **Flips**: `MED_EQUIP` (+17.53) | **PINNED**: Term Sheet Sec 6.1 + F2 MAE `1.3282` (9.6x), `1.0337` (7.5x), `0.8284` (6.0x) vs `0.1381` |
| 17 | Step 2 | BoC April 2027 CORRA (`3.77%`) or 6-yr mean CORRA (`3.33%`) instead of locked `3.80%` | Distractor / choice pt | `3.77%`: `CORE 8.34`; `3.33%`: `CORE 7.68`, `MED 44.94` | `3.77%` No; `3.33%` Yes | `CORE_DISC` (+10.18 / +10.83) | **PINNED**: Term Sheet Sec 4.1 & Table 2 ("locked 3.80% FY2027/28 CORRA benchmark"); even `3.33%` keeps `CORE_DISC` |
| 18 | Step 3 | REML, within-pool-SE WLS, DerSimonian-Laird, recent 4-yr ANOVA, exposure-weighted ANOVA; Lognormal, Beta, Clipped-Normal, Inverse-Gaussian | Box valid #4-#6 | `CORE 20.36..21.39` (all 6 in band) | No (0/6) | `CORE_DISC` (+9.25..+10.28) | Valid routes; all inside Step 3 bands |
| 19 | Step 3 | Non-parametric Empirical Hierarchical Bootstrap (shrunk pool shocks + resampled within-pool residuals, 3 seeds) | Strongest rival (non-parametric) | `CORE 21.04..21.15`, `MED 24.22..24.26` | No (0/6) | `CORE_DISC` (+9.49..+9.60) | Valid non-parametric rival; all 6 portfolios inside Step 3 bands across all 3 seeds |
| 20 | Step 3 | Clipping 24 rows with `realized_loss_rate > 1.0` at `1.0`; or using unweighted pool-mean grand `mu_pool` instead of `mu_obs` | Choice point (outliers / grand mean) | Clip1: `CORE 20.51`, `FOOD 23.29`; `mu_pool`: `CORE 20.57`, `FOOD 23.19` | No (0/6) | `CORE_DISC` (+10.13 / +10.07) | Valid minor conventions; max shift `0.15 M`, all 6 inside bands |
| 21 | Step 3 | Unconstrained 2-parameter 5-bin regression `Var(L_bar | v) ~ 1 + 1/v` (ignoring within-pool `MSW`) | Strongest rival (box #4 literal) | `CORE 20.16`, `FOOD 22.10`, `CHEM 22.22`, `INDL 24.61` | Yes (4/6) | `CORE_DISC` (+10.49 vs `TRANS +4.14`) | **PINNED**: Term Sheet Sec 6.1 + F3 MAE `0.00359` vs `0.00271` (32% worse; discards 48,450 within-pool df); call still `CORE_DISC` |
| 22 | Step 3 | i.i.d. CLT scaling (`Var / m`) or `obligor_id` random effects instead of `pool_id` | Box wrong #2 / choice pt | `CORE 28.21` (`obligor_id` `28.20`) | Yes (6/6) | **Flips**: `Pass` (`CORE +2.44`) | **PINNED**: Term Sheet Sec 5.1 ("quarterly obligor-pool tranche") + Sec 6.1 + F3 MAE `0.00955` vs `0.00271` (3.5x) + cross-pool `r = 0.0026` |
| 23 | Step 3 | Quarter-stratified independent whole-pool block stitching (4,000 draws, 3 seed sets) | Box wrong #1 / strongest rival | `CORE 27.03..27.31` (WOR `27.30`) | Yes (6/6) | **Flips**: `Pass` (`CORE +3.34`) | **PINNED**: Term Sheet Sec 6.1 + F3 MAE `0.0072-0.0080` vs `0.00271` (`22x` worse on `CORE_DISC`); averages out single-tranche `tau^2` |
| 24 | Step 3 / Combine | Obligor-grain plug-in `E[min(L_i, 5.90%)]`, unrescaled small pools (`v <= 8`), pooled global VC; or intermediate 2-dec rounding | Box wrong #2 / rounding | Plug-in `CORE 17.08`; Unresc `19.44`; Global `24.17`; Interm-round `INDL +2.02` | Yes (3 wrong); No (rounding) | Plug-in **Flips**: `TRANS_FRT` (+14.85); Global `CORE +6.48`; Interm-round `CORE +10.13` | **PINNED**: Term Sheet Sec 5.1 ("contractual FY2027/28 quarterly tranche block size"), Sec 6.1 + F3 MAE `0.01444` (5.3x) / `0.00467` (1.7x); Sec 2.3 pins full float precision |

### B.3 Margin, 960-Variant Cartesian Grid, and +/-10% Forcing Perturbations

- **Primary clearance**: `CORE_DISC = CAD +10.1319 M` vs `CAD 5.00 M` hurdle -> clearance `CAD +5.1319 M` (vs runner-up `MED_EQUIP CAD +3.4558 M` -> lead `CAD +6.6761 M`).
- **960-Variant Cartesian Grid (`10 Step 1 x 12 Step 2 x 8 Step 3` with within-pool-SE WLS)**:
  - **Call flips**: **`0 / 960`** (`100%` select `Acquire Core Invoice Discounting`).
  - `CORE_DISC` NEC span: `CAD +9.1643 M` to `CAD +10.3879 M` (matches author `9.16` to `10.39 M`; worst-case deviation from primary `0.9676 M` -> author `0.97 M`; clearance-to-deviation ratio **`5.30x`** -> author `5.30x`, far above Holistic Audit v6's `2.0x` thin-margin threshold).
  - `MED_EQUIP` NEC span: `CAD +2.6952 M` to `CAD +4.0867 M` (always strictly below `CAD 5.00 M`).
  - Even expanding the grid to include `Direct_LassoCV_72`, `Direct_ENetCV_72`, `ARX1_selected`, `HierBoot` (3 seeds), `ExpWtd_ANOVA`, `Clip1_ANOVA`, `PoolMeanMu_ANOVA`, `WLS_2param_5bin`, and `Direct_RidgeCV_54`: **0 flips** (`CORE_DISC` minimum remains `> CAD +8.40 M`, runner-up maximum remains `< CAD +4.50 M`).
- **Six `+/-10%` Forcing Perturbations (reproduced identically)**:
  - `delta_p -10% / +10%`: `CORE_DISC +10.33 M / +9.93 M` (`MED_EQUIP +4.56 / +2.35`) -> `CORE_DISC` (author `+10.33 / +9.93`)
  - `beta_p -10% / +10%`: `CORE_DISC +10.15 M / +10.11 M` (`MED_EQUIP +5.93 / +0.98`) -> `CORE_DISC` (author `+10.15 / +10.11`)
  - `tau_p -10% / +10%`: `CORE_DISC +9.32 M / +10.92 M` (`MED_EQUIP +3.17 / +3.74`) -> `CORE_DISC` (author `+9.32 / +10.92`)

### B.4 Prompt-Instruction Replay, Convention Check, Seeds, Anomalies, and Giveaways

1. **Prompt-instruction literal replay (Part B.6)**:
   - `"What FY2027/28 commercial trade-receivables buyout option produces the highest net economic contribution above Laurentian Commercial Factoring's CAD 5.00M hurdle?"` -> Literal solver evaluates all 6 buyout structures + Pass for FY2027/28 (`1 July 2027..30 June 2028`) against `CAD 5.00 M` per Term Sheet Sections 1-2. Author matches literally.
   - `"Report each buyout option's net collectible fee yield, funded carrying charge, expected retained stop-loss credit loss and net contribution in CAD millions from the archived operational and credit books through April 2027."` -> Literal solver computes all 4 metrics in CAD millions for all 6 options using archives closed 30 April 2027 (plus scheduled corporate refi calendars through June 2028 per Term Sheet Sec 1.2 & 4.2). Author matches literally (see completeness fix item to also mirror Net Economic Contribution in Supplementary Questions).
   - `"Deliver an Excel workbook opening on the buyout call with supporting tabs tracing every FY2027/28 figure back to historical records."` -> Author's deliverable spec matches literally (`laurentian_buyout_valuation_fy28.xlsx`, 6 linked tabs opening on the buyout call).
   - **Result**: Zero literal-reading departures that alter the solver's call or any figure.
2. **Convention check (Part B.5)**: Every deciding rule is explicitly **stated** in `Laurentian_FY28_Buyout_Term_Sheet.pdf` (Sections 1.1-6.1) or **forced** by accounting identities (`erp == lockbox` to `0.0000`, `reserve opening + holdback - rebate - release == closing` to `0.0000`) and held-out F1/F2/F3 accuracy checks. Zero unstated or contradicted conventions.
3. **Reproducibility & seeds (Part B.9)**: The primary golden pipeline (Step 1 share-space OLS/WLS, Step 2 Bonferroni+OLS, Step 3 ANOVA+Gamma closed-form integration) is 100% deterministic with zero stochasticity. The stochastic wrong approach (quarter-stratified block stitching) states exact seeds `20270814..20270819` and reproduces the identical flip-to-Pass outcome at two independent alternative seed sets (`+1000`, `+99999`). The valid stochastic rival (empirical hierarchical bootstrap) preserves `CORE_DISC` and keeps all 6 portfolios inside Step 3 bands across 3 seeds (`20270814`, `11111`, `99999`).
4. **Data anomalies (Part B.10)**: Exact duplicate rows and `VOID_CANCELLED` / `VOID_REVERSED` rows are explicitly scoped out by Term Sheet Sections 3.2, 4.2, 5.2 and corroborated by `ic_closeout_brief_may2027.txt` ("Standard nightly re-exports and reversed draft postings remain visible in the raw extracts per IT retention rules"). Status whitespace padding (`' POSTED '`, `' CLEARED '`, `' SETTLED '`, `' FINAL '`, `' REALIZED '`, `' SCHEDULED_REFI_WALL '`) and currency/`bps` string formatting are standard Layer 1 export hygiene; failing to strip status whitespace drops 4 desk-months and breaks exact ERP-lockbox parity. Skipping dedup or retaining VOID rows shifts Step 1 yields by up to `0.43 M` (still keeping `CORE_DISC` as winner). Twenty-four obligor loss records (`0.038%`) exceed `1.0` (max `2.445`); clipping at `1.0` changes ECL by `<= 0.045 M` (zero impact on call or bands).
5. **Giveaways & Gate B vocabulary (Part B.11 / Gate B)**:
   - Programmatic scan across `Laurentian_FY28_Buyout_Term_Sheet.pdf`, `ic_closeout_brief_may2027.txt`, and every XML member of `buyout_pro_forma_summary_fy28.xlsx`: **0** golden figures, **0** hidden sheets, **0** comments/defined names, **0** method leaks (`ic_closeout_brief_may2027.txt` contains only the neutral governance phrase `"no preliminary deal-team preference"`).
   - Gate B distinctive action vocabulary check: 100% of names and metrics in `Final recommendation` (`Core Invoice Discounting`, all 5 rejected book names, `Pass`, `net collectible fee yield`, `funded carrying charge`, `expected retained stop-loss`, `hurdle`, `5.00`) appear verbatim in the shipped documents.

---

## Part C (Caller-Requested Check): 3 Independent Hard Steps and v6 Rubric Pricing

1. **Structural Independence Verification (Pair Test)**:
   - **Disjoint data files**: Step 1 uses `{factoring_fee_ledger.csv, bank_lockbox_clearings.csv, seller_reserve_settlements.csv, fy28_portfolio_turnover_plan.csv}`; Step 2 uses `{portfolio_funding_carry_monthly.csv, canadian_anchor_buyer_credit_monitor.csv, fy28_buyout_funding_schedules.csv}`; Step 3 uses `{obligor_loss_records.csv, fy28_tranche_treaty_terms.csv}`. **Zero file overlap across the three steps.**
   - **Pairwise failure independence**: A solver who misses Step 1 (ERP-only -> `FOOD_DIST +15.29`) still computes exact Step 2 and Step 3 numbers; a solver who misses Step 2 (historical mean / lag-0 Ridge -> `MED_EQUIP +23.01/+23.51`) still computes exact Step 1 and Step 3 numbers; a solver who misses Step 3 (i.i.d. CLT / stitching -> `Pass`) still computes exact Step 1 and Step 2 numbers. Every single-step drop and every pair drop flips the buyout call to a different wrong decision (`FOOD_DIST`, `MED_EQUIP`, or `Pass`).
   - **No single-insight collapse**: Knowing any one step's trap gives zero guidance toward the other two steps (inverse linear mixing deconvolution vs sparse multi-lag external counterparty discovery vs random-effects variance-component change-of-support inside a concave stop-loss cap).

2. **Holistic Audit v6 Compliant Rubric Structure (100 Points Total; Built from Independent Derivation)**:

| Group | Item | Weight (%) | Band / Grading Criterion | v6 Cap Compliance |
|---|---|---:|---|---|
| Recommendation | R1: Buyout Call | 15% | Commits to `Acquire Core Invoice Discounting` (rejecting all 5 rivals and `Pass`) strictly above CAD 5.00M hurdle | 15% < 20% single-item cap |
| Step 1 (25%) | S1a: Decisive Fee Yields (`CORE_DISC`, `FOOD_DIST`) | 12% | `CORE_DISC` in `[41.14, 43.70]` AND `FOOD_DIST` in `[41.34, 43.91]` CAD M | Step 1 total = 25% <= 30% |
| Step 1 (25%) | S1b: Remaining 4 Portfolio Fee Yields | 13% | At least 3 of 4 within band: `CHEM [42.99, 45.66]`, `MED [75.41, 80.08]`, `TRANS [48.14, 51.13]`, `INDL [46.56, 49.45]` | Each item < 20% |
| Step 2 (25%) | S2a: Decisive Carrying Charges (`CORE_DISC`, `MED_EQUIP`) | 12% | `CORE_DISC` in `[8.12, 8.64]` AND `MED_EQUIP` in `[45.43, 48.25]` CAD M | Step 2 total = 25% <= 30% |
| Step 2 (25%) | S2b: Remaining 4 Portfolio Carrying Charges | 13% | At least 3 of 4 within band: `FOOD [14.16, 15.05]`, `CHEM [18.33, 19.47]`, `TRANS [18.70, 19.86]`, `INDL [18.03, 19.15]` | Each item < 20% |
| Step 3 (25%) | S3a: Decisive Stop-Loss ECL (`CORE_DISC`) | 13% | `CORE_DISC` in `[19.89, 21.40]` CAD M | Step 3 total = 25% <= 30% |
| Step 3 (25%) | S3b: Remaining 5 Portfolio Stop-Loss ECLs | 12% | At least 4 of 5 within band: `FOOD [22.63, 24.05]`, `CHEM [23.02, 24.45]`, `MED [23.12, 24.56]`, `TRANS [23.20, 24.65]`, `INDL [22.89, 24.32]` | Each item < 20% |
| IF & Supporting (10%) | IF1-IF6 (1 pt each) + Sup1-Sup2 (2 pts each) | 10% | `.xlsx` workbook, opens on call, linked supporting tabs tracing to April 2027 archives, all 6 options + Pass, CAD M units, clean record scoping + 3.80% CORRA + fixed acquisition amortizations (`3.40..3.80 M`) & 5.00M hurdle formula (zero cross-step grading) | 10% total; IF items 1 pt each |

- **Score Profile Verification**: Miss 1 hard step + flip call -> `0.60` (matches v6 0.60-0.75 band); miss 2 hard steps + flip call -> `0.35` (`< 0.50`); miss all 3 hard steps (Reflex Primary-Ledger or Rigorous Standard Route) -> `0.10` (`< 0.50`).

---

## Part D (Caller-Requested Check): Overused Strategies (`OS-01`..`OS-55`) and Zero-Method-Leak Audit

Audited against all 55 cards in `guidelines/client/overused-stumping-strategies-2026-12-11.md` under the client rule ("same mechanism and same kind of fix counts as the same lesson; none of the three independent hard steps may rely on a closed strategy to decide that step").

### D.1 Step-by-Step Screening Against `OS-01`..`OS-55`

1. **Step 1 (`unmetered_component`: commingled bank lockbox deconvolution minus seller-debited commercial rebates) -> CLEAR of `OS-01`..`OS-55`**
   - **Mechanism & Fix**: The ERP ledger is exact on every logged figure (`0.0000` discrepancy vs bank lockbox on face value, logged disputes, and credit memos). The missing factor-borne silent credit dilution is an unmetered cash residual commingled across 12 clearing desks, EVERY ONE of which mixes exactly 3 portfolios (`min = 3, max = 3`; zero single-portfolio calibration subset) and is further masked to a near-uniform `~0.98%` raw gap by offsetting seller-debited commercial rebates. The deciding fix is subtracting seller-debited reserve chargebacks and solving a 6-unknown inverse linear mixing system (share-space deconvolution).
   - **Closest cards ruled out**:
     - `OS-36` (*source reads systematically high or low; calibrate on checked cases*): **CLEAR.** No biased source and no checked-case subset co-observing truth and source at portfolio grain; every desk mixes 3 portfolios.
     - `OS-37` (*some groups recorded far less completely; gross up by recording completeness*): **CLEAR.** Formal logged dilution is flat (`0.24%-0.25%`) across all portfolios; no completeness ratio or gross-up multiplier is estimated or applied.
     - `OS-42` (*billed where headquarters sits*), `OS-43` (*co-occurring change tangled with treatment*), `OS-44` (*recording drops as measured value rises*), `OS-46` (*dependent capture-recapture*): **ALL CLEAR.**

2. **Step 2 (`leader_follower_spillover`: sparse multi-lag external anchor-buyer lead discovery + scheduled refi-wall projection inside support) -> CLEAR of `OS-01`..`OS-55`**
   - **Mechanism & Fix**: Historical warehouse spreads appear stationary and lag-0 correlations across 18 anchor buyers are noise (`median |r| = 0.067`). Each portfolio's spread is driven at a sharp lag (`L in {1, 2, 3}`) by a distinct sparse pair of external Tier-1 corporate supply-chain anchor buyers whose refinancing-stress series have near-zero autocorrelation (`median lag-1 acf = -0.004`, no accumulated stock or decay). Forward FY2027/28 spreads are projected from exogenous scheduled corporate refinancing-wall calendars whose values lie strictly inside every leader's historical range.
   - **Closest cards ruled out**:
     - `OS-17` (*outcome follows accumulated past exposure; model build-up and decay / stock*): **CLEAR (notable boundary distinction).** `OS-17` addresses a single treatment/harm whose cumulative stock builds up and decays over time; here there is zero buildup/decay stock (`lag-1 acf = -0.004`) and the deciding work is sparse cross-entity leader discovery across 18 external supply-chain counterparties x 3 lags.
     - `OS-30` (*controls partly treated; spillover*): **CLEAR.** No experimental arms or control contamination.
     - `OS-49` (*projection holds fixed something the change will move*): **CLEAR.** Anchor-buyer refinancing walls are exogenous contractual maturity schedules unaffected by Laurentian's buyout decision.
     - `OS-52` (*extrapolating past observed range*): **CLEAR (verified in code).** All 12 leader series have `outside = False` (every forward scheduled stress reading sits strictly inside that buyer's own historical `[min, max]`).
     - `OS-18` (*baseline already moved*), `OS-54` (*scored on selection data*): **CLEAR.**

3. **Step 3 (`support_effect`: variance-component change-of-support from small pools `v in {2..8}` to contractual tranche block size `m in {120..180}` inside concave stop-loss retention) -> CLEAR of `OS-01`..`OS-55`**
   - **Mechanism & Fix**: Historical underwriting pools contain `v in {2, 3, 4, 6, 8}` obligors, whereas FY2027/28 stop-loss treaties attach per quarterly obligor-pool tranche at `m in {120, 155, 160, 165, 170, 180}` obligors with concave retention `E[min(L_block, 5.90%)]`. Estimating `(tau, se)` via random-effects variance components and rescaling block dispersion via `sqrt(tau^2 + se^2 / m)` separates irreducible systematic pool variance (`tau^2`) from diversifiable obligor noise (`se^2 / m`), preserving `CORE_DISC`'s large systematic dispersion (`tau = 0.0488`) and lowering its retained ECL from `28.21 M` (i.i.d. CLT) / `27.30 M` (whole-pool stitching) to `20.51 M`.
   - **Closest cards ruled out**:
     - `OS-11` (*outcomes cluster, so item-level intervals are far too narrow; resample or cluster on the unit*): **CLEAR (notable boundary distinction).** Applying `OS-11`'s exact fix (whole-pool block resampling / quarter-stratified stitching on `pool_id`) **FAILS COMPLETELY** (`CORE_DISC 27.30 M`, flips call to `Pass`, F3 error 22x worse on `CORE_DISC`) because stitching multiple historical small pools averages out the single-tranche systematic shock `tau^2`. Moreover, Step 3 values a point expectation of a concave option payoff under aggregation-support change (`v <= 8` -> `m = 120..180`), not a clustered confidence interval.
     - `OS-53` (*things assumed independent move together; measure joint correlation or interaction of two quantities*): **CLEAR (notable boundary distinction).** `OS-53` models joint covariance/interaction between two distinct variables, risks, or treatments. Step 3 models a single loss variable under a change of aggregation support (`v` -> `m`): even preserving within-pool correlation without rescaling (`unrescaled small pools`, `v <= 8`) fails F3 by `5.3x` (`0.01444` vs `0.00271`) and misprices every peer portfolio by CAD 4-6 M (`FOOD_DIST 18.88` vs `23.34`, `TRANS_FRT 18.01` vs `23.93`).
     - `OS-50` (*straight line/average misprices margin*), `OS-52` (*extrapolating past observed range*), `OS-10` (*shrinkage*), `OS-12` (*overdispersion alert bars*), `OS-35` (*fixed-count rescaled*): **ALL CLEAR.**

### D.2 Document Audit (`Laurentian_FY28_Buyout_Term_Sheet.pdf` and `ic_closeout_brief_may2027.txt`)

- **WHAT cleanly pinned**: Evaluation window (`FY2027/28`, 1 July 2027 - 30 June 2028), archive close (`30 April 2027`), CAD M units, `CAD 5.00 M` single-option hurdle and Pass fallback, Combination Identity (`Net Economic Contribution = Fee Yield - Carrying Charge - Stop-Loss ECL - Fixed Acq. Amort.`), full floating-point precision, tie-break rule, record status scoping (`POSTED`/`CLEARED`/`SETTLED`/`FINAL`/`REALIZED`/`SCHEDULED_REFI_WALL` vs `VOID_*` and exact duplicates), exclusion of seller-debited commercial rebates/discounts (Sec 3.1), locked `3.80%` CORRA + forward counterparty credit stress (Sec 4.1), quarterly obligor-pool tranche stop-loss attachment at `5.90%` and contractual `m` obligors (Sec 5.1), and empirical out-of-sample selection governance (Sec 6.1).
- **Method leak check**: **ZERO method leaks.** Neither document mentions deconvolution, WLS, OLS, NNLS, Huber, cross-correlation, Bonferroni, lags 1/2/3, LASSO, Ridge, ANOVA, REML, variance components, `tau`, `ICC`, Gamma, Lognormal, change of support, commingled desks, silent dilution, or cluster stitching.

---

## Exact Fix List (`FIX_NOW`, Answer-Block Edits Only)

- **prompt**: `none` (no edit required; prompt is unambiguous, leak-free, and obeyed literally)
- **input_files**: `none` (no edit required; all 14 files reconcile cleanly with zero giveaways or contradictions)
- **solution (`submission.md` only)**:
  1. **Alternatives -> Tempting wrong approaches #2 (Factual correction)**: Change `"standalone pooled net dilution flips to Agri-Food Wholesale Factoring at CAD +6.94 M"` to `"standalone pooled net dilution flips to Medical & Lab Supply Receivables at CAD +7.80 M (with Agri-Food Wholesale Factoring second at CAD +6.94 M and Core Invoice Discounting at CAD +4.41 M)"`.
  2. **Alternatives -> Valid routes #4 (Estimator precision)**: Clarify `"WLS variance-vs-1/v regression ... CAD 20.58 M (WLS)"` to specify `"within-pool-SE WLS across pool sizes v (anchoring se^2 at within-pool MSW and solving WLS for tau^2), giving CAD 20.56 M on Core Invoice Discounting"` (or replace with the exact verified within-pool-SE WLS / DerSimonian-Laird formula), so a reviewer implementing a literal 5-bin unconstrained 2-parameter regression does not obtain `20.16 M` with 4 band misses.
  3. **Supplementary Questions & Final Recommendation (Completeness polish)**: Add item `4. FY2027/28 Net Economic Contribution by buyout option (CAD millions)` listing all 6 portfolios (`CORE_DISC +10.13`, `MED_EQUIP +3.46`, `TRANS_FRT +2.93`, `INDL_CONF +2.01`, `FOOD_DIST +1.18`, `CHEM_PROC -2.00`) and `Pass (0.00; hurdle CAD 5.00 M)`, and explicitly quote `CORE_DISC CAD +10.13 M` (vs `MED_EQUIP CAD +3.46 M`) in `Final recommendation` so the asked metric is visible in every written block, not only in `Combine #1`.
  4. **Step-by-Step & Alternatives (Reproducibility wording polish)**:
     - Step 1.3: Specify `"share-space least squares (dollar-level WLS with inverse-volume-squared weights 1/V^2)"` so an independent rebuilder reproduces `42.42 M` (`0.134%`) directly rather than volume-weighted share WLS (`42.45 M`, `0.132%`).
     - Step 2.2-2.3: State the 93-month common lagged sample (`August 2019 to April 2027`) used across OLS, historical mean (`10.22 M` / `27.29 M`), and lag-0 `Ridge(alpha=120)` (`10.63 M` / `26.79 M`), and soften `"identical across all 576 portfolio-months"` to `"identical to within 0.002 bps across all 576 portfolio-months (zero impact at CAD 0.01 M)"`.
     - Step 3.2: Specify `"quarter-stratified whole-pool stitching without replacement within each sampled quarter (4,000 draws per portfolio at seeds 20270814 to 20270819)"` to reproduce `CORE_DISC CAD 27.30 M` cleanly.
     - Alternatives #1, #2, and Wrong Approach #2: Align `"max family half-spread"` (`0.27%` on Step 1; `1.22%` half-spread / `2.43%` full-width on Step 2) and state the exact component F1/F2/F3 errors (or define the `2.25 vs 0.24` composite formula `F1_pp + F2_pp + 20 * F3_sd`).
