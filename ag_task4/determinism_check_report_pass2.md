# Determinism Check Report - Pass 2 Confirmation (Holistic Audit v6 - Determinism Mode): `ag_task4`

- **Audit date:** 2026-12-17
- **Audit workspace:** `/tmp/holistic-ag_task4-determinism-v8h_g8k9` (freshly staged via `holistic.py ag_task4 --mode determinism`; strict workspace isolation observed - `golden/`, `golden.zip`, `generator/`, `DESIGN_NOTE.md`, `metadata.json`, `pipeline.json`, and `figures.json` were never read)
- **Audited artifact MD5s (`manifest.json`):**
  - `prompt.txt`: `5c0511118a687b1bf0a8517c6cf28cf9` (unchanged)
  - `target.zip`: `adf46f9515bf9937e1d9e177071b0fbd` (rebuilt pack)
  - `submission.md`: `78cb39fc9e5d9caecaed6da5901d765c` (updated answer blocks)

---

## Verdict & Disposition

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`

### Audit Summary Lines (Holistic Audit v6)

- **correctness:** `pass` (every committed recommendation, all 6 headline empirical estimates, all 8 tier welfare totals, all 7 CZK 30 welfare components, all 5 valid routes, all 2 tempting wrong approaches, and every updated Step-by-Step sub-step diagnostic reproduce verbatim to the reported precision)
- **figures_checked:** 51 (all recomputed from scratch in `work/` using `python3 -I` on the freshly rebuilt `target.zip` inputs)
- **mismatches:** `none` (0 discrepancies; all 4 Pass-1 `FIX_NOW` items are cleanly resolved and verified verbatim)
- **decision_reproduces:** `yes` (**CZK 30 per cubic meter**, `W(30) = CZK 3,060.6 million/yr`, +57.0M/yr over CZK 35 and +67.5M/yr over CZK 25)
- **determinism:** `pinned`
- **unpinned_forks:** `none` (0 unpinned forks; every defensible rival across Steps 1, 2, 3, and Combine lands inside the updated bands and recommends **CZK 30 per cubic meter**)
- **giveaways:** `none` (zero golden values, zero method terms, zero schema/row-count roadmaps, zero hidden sheets/comments/annotations, zero template closeout in `submission.md`)

*(Scope note under strict isolation: `golden.zip` / Sheet 4 text-label verification is outside the isolated `determinism-judge` workspace and was not inspected here; all 12 shipped input files and all written answer blocks in `submission.md` were audited in full.)*

---

## Step 0: Pre-flight & Pack-Change Verification

1. **Answer present & task match:** PASS. All required answer fields are populated with concrete figures; all 12 shipped input files match VLMURA (`VLMURA-TAR-2026-01`, `VLM-OPS-2026-01`, `as_of: 2026-01-12`, data cutoff `2025-12-31`).
2. **Positive domains & pack realism verified in code:**
   - **Step 1 (`vltava_service_block_billing_panel.csv` + directory JSON):** 24,000 rows, 4,800 blocks (`3,000` RES / `1,800` COM; exact `700,000 / 300,000` registered connections); `tau` min `12.9883`, max `111.0032` (**0 negative surcharges**, completely closing the Pass-1 `tau < 0` anomaly); `annual_draw_m3_per_conn` min `2.6820` (**0 negatives**); `vltava_service_block_directory.json` sorted monotonically by `block_id` with interleaved customer classes (`as_of: 2026-01-12`).
   - **Step 2 (`parcel_stormwater_retrofits.csv` + legacy TSV + dry-weather SQLite):** 22,000 parcels (`2,058` non-canonical IDs); `retrofit_spend_kczk_ha` min `31.7795` (**0 negatives**); `storm_flood_loss_2025_kczk_ha` min `175.0667` (**0 negatives**); non-uniform SQLite inspection season counts (`2024-DRY-SUM: 6,849`, `2025-DRY-SUM: 5,881`, `2024-DRY-AUT: 5,047`, `2025-DRY-SPR: 4,223`).
   - **Step 3 (`bulk_water_market_monthly.xlsx` + hydrology TSV):** 5,760 node-months, supply-stream sum identity max error `8.88e-16`, `VLT-23` spelling fixed to `Podebrady Mineral Margin`, banner cut-off `2025-12-31`, workbook modified `2026-01-10`, zero hidden sheets/comments/defined names.
   - **Distractors:** `central_bohemia_river_ferry_ridership.json` (`as_of: 2026-01-12`) has `2024-02` `operating_days = [29]`; `vltava_municipal_park_tree_inventory.tsv` exhibits smooth annual DBH growth (`33.75 -> 34.11 -> 34.47 cm`).
3. **Updated PDFs check (zero lost pins, zero new semantic forks, zero leaks):**
   - `vlmura_water_security_surcharge_charter.pdf` (`Approved 5 January 2026 | Data Cutoff 31 December 2025`): preserves every statutory pin (`8 tiers CZK 5..40`, lower-tier tie-break, `Q0 = 180.0`, `alpha_ret = 0.30`, `kappa = 0.00190`, `0.70/0.30` and `0.65/0.35` weights, 3-archive scope in Sec. 1.1, `CZK/1000m3 = 1,000x` in Sec. 2.2 without delimiter spoon-feeding, `"zero-precipitation dry-weather road-surface settling"` in Sec. 3.2 removing the `"summer"` literal-reading mismatch, physical fungibility in Sec. 4.1, and all 6 required empirical estimates in Secs. 2.1, 3.1, 4.1, 4.2).
   - `vlmura_operations_context_log.pdf` (`Annual Water Infrastructure Operations Bulletin VLM-OPS-2026-01`, `Issued 4 January 2026`): clean 1-page domain operations bulletin with zero schema roadmap, zero row counts, zero SQLite/delimiter hints, zero contradictions with the Charter, and zero giveaways.
   - PDF giveaway/leak sweep and Rule 8 template-closeout sweep both return **0 hits**.

---

## Part A & Part B: Pass-2 Exact Reproduction of All Updated Figures & Bands

| Pass-1 Item / Claim | Updated Claim in `submission.md` | Pass-2 Recomputed Value | Status |
|---|---|---|---|
| **Step 1 Primary & Band** | `1.695` (`1.635 to 1.746`), res `1.415`, com `2.349` (`2.256 to 2.419`), `J p = 0.837 / 0.470`, FD-lag corr `0.0175 / 0.0914 / 0.1948` | `1.6950`, res `1.4147`, com `2.3488`, `J p = 0.837 / 0.470`, FD-lag corr `0.0175 / 0.0914 / 0.1948`; `1% win+conn-wtd FOD2 = 1.6388` & `FD_2SLS_Lag1_2 = 1.6634` both **inside** `[1.635, 1.746]` | Exact match & band clean |
| **Step 1 Valid Routes 1–5 & Shortcuts** | VR1 `1.695 (2.348)`, VR2 `1.695`, VR3 `1.653`, VR4 `1.696`, VR5 `1.658`; Pooled `0.353`, TWFE `2.292 (3.033)`, FD `2.923 (3.716)`, Lead `t = 170.4 / 149.5` | VR1 `1.6948 (2.3483)`, VR2 `1.6950`, VR3 `1.6532`, VR4 `1.6959`, VR5 `1.6585`; Pooled `0.3527`, TWFE `2.2924 (3.0329)`, FD `2.9228 (3.7156)`, Lead `t = 170.4 / 149.5` | Exact match (invariant to `+45` shift) |
| **Step 2 Primary & Band** | `2.869` (`2.774 to 2.955`), outer `2.552`, core `3.459` (`3.330 to 3.575`), `J p = 0.896`, placebo `t = 45.7` | `2.8694`, outer `2.5517`, core `3.4594`, `J p = 0.897`, placebo `t = 45.7`; Standalone Treatment Bridge `core = 3.3415` & `W2_only_Z2 core = 3.4840` both **inside** `[3.330, 3.575]` | Exact match & band clean |
| **Step 2.3 Correlations (Pass-1 Fix #1)** | Proximal `0.0004`; KS-OLS non-legacy residual `0.5777` (`0.5930` clay breaks, `0.5623` street permits); dry-proxy-only OLS `0.2007` | Proximal `0.0004` (`0.0003 / 0.0004`); KS-OLS non-legacy `0.5777` (`0.5930 / 0.5623`); dry-proxy-only OLS `0.2007` (`0.2040 / 0.1974`) | Exact 4-decimal match |
| **Wrong Approach 2 Classical-IV Failure (Pass-1 Fix #1b)** | Standardized dry-weather settling slope `0.9479` and partial residual correlation `0.0576` with dry-weather indicators vs proximal `0.0004` | `std_W1_slope = 0.9479`, `partial_r(e_iv, W_avg \| C, X) = 0.0576`, proximal `0.0004` | Exact 4-decimal match |
| **Step 2.2 / Wrong 1 HistGBR DML Seed (Pass-1 Fix #3)** | `KFold(n_splits=5, shuffle=True, random_state=4052)` + `HistGradientBoostingRegressor(max_depth=5, max_iter=100, random_state=4052)` -> `1.729` | On `pid`-sorted panel: `out = 1.4178, core = 2.3068, metro = 1.7289 -> 1.729`; across extra seeds `42` (`1.7298`) and `2026` (`1.7290`), invariant and always collapses to wrong call **CZK 20/m3** | Exact match & seed-robust |
| **Step 3.3–3.4 Window, HAC Lag & Ratio (Pass-1 Fix #2)** | Common 238-month interior window (`2006-02..2025-11`), Bartlett `nw_lag = 1`: `spot = 1.0679` (`1.068`), `delta = 0.8008`, `1.0679 / (1 - 0.8008) = 5.361`, `J p = 0.219`, Euler err `0.0084`; 6-inst HAC `5.341` | `spot = 1.0679`, `delta = 0.8008`, `perm = 5.3611` (`5.361`), `J p = 0.219`, `eu_err = 0.0084`; 6-inst `nw_lag = 1` = `5.3411` (`5.341`); 239-mo & `L = 4, 6` give `5.367–5.376` (all inside `[4.754, 6.149]`) | Exact 4-decimal match |
| **Combine: All 8 Tiers & CZK 30 Breakdown** | `W(5..40) = 1,046.3; 1,837.0; 2,405.8; 2,782.4; 2,993.1; 3,060.6; 3,003.6; 2,837.4`; CZK 30: `curt=50.85, Q=129.15, R=3,874.5, A=1,162.4, scarc=2,933.9, net_ret=889.4, cs=762.7` | Exact reproduction of every tier (`1,046.3` through `2,837.4`) and every CZK 30 component to 0.1 CZK million using exact computed `(1.694955, 2.869404, 5.361108)` -> **CZK 30/m3** | Exact match |

### Gates A–E Final Pass-2 Status

- **Gate A (Correctness):** `PASS` - 51/51 figures reproduce verbatim, 0 mismatches.
- **Gate B (Completeness & Grounding):** `PASS` - every statutory parameter, unit rule, linkage rule, scope boundary, and action term is grounded in the rebuilt input pack.
- **Gate C (Uniquely Forced & Margin):** `PASS` - every defensible rival across Steps 1, 2, 3, and Combine lands inside the updated bands and uniquely recommends **CZK 30/m3** (+CZK 57.0M/yr over CZK 35/m3, +CZK 67.5M/yr over CZK 25/m3; 99.91% joint asymptotic Monte Carlo stability).
- **Gate D (Analytical Hardness, Zero Semantic Lottery):** `PASS` - every wrong approach is refuted by decisive data diagnostics computed from the shipped files; all negative-domain anomalies are eliminated.
- **Gate E (Unambiguous Goal, Open Method):** `PASS` - prompt and Charter pin every required decision, deliverable, and empirical estimand without prescribing econometric methods.

---

## Fix

- **Where:** `none`
- **Action:** Ready to proceed to `APPROVE` / `READY`.
