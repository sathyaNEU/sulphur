# Determinism Audit Report — `ag_task13` (Holistic Audit v6, Determinism Mode)

- **Verdict**: `DETERMINISTIC`
- **Disposition**: `FIX_NOW`
- **Workspace**: `/tmp/holistic-ag_task13-determinism-b4dxste_` (20 input files; pre-platform determinism mode)
- **Manifest MD5s**:
  - `prompt.txt`: `24ec31f1191636d38ef081071f8fe2d5`
  - `target.zip`: `76a42a4d3ff3841dff26311ad0a8cab4`
  - `submission.md`: `230e877d33d5d24833203319a31a26db`

## Audit Summary Lines
- `correctness`: `all_graded_figures_and_calls_exact; 2_answer_block_consistency_fixes`
- `figures_checked`: `29` (9 graded supplementary figures, 4 statutory ratios + 4 calls, 12 intermediate control totals & validation metrics; plus 6 valid routes, 2 wrong approaches, and 38 forks/rivals run in code)
- `mismatches`: `2` (none on any graded figure, statutory ratio, or filing call; (1) four point-margin subtractions in `Combine` prose quote worst-case sensitivity numbers `$0.897/MWh`, `0.497 pp`, `$0.584/MWh`, `0.722 pp` instead of the exact point margins `$0.942/MWh`, `0.518 pp`, `$0.618/MWh`, `0.809 pp`; (2) Valid Route 6's `next-cycle mid-H2 forfeiture lag` yields `14,017.3 MWh` — outside the `14,038–14,906 MWh` band — when applied to all 28 mid-H2 forfeitures, only matching the author's `14,048 MWh` if the July 16 forfeiture `WBMPA-DER-03179` is silently excluded, and contradicts Cause No. 46182 Section 2.2(a) & `nem_credit_bank_journal_2027.csv`; minor note: SCADA dropout rate is `99/4,416 = 2.24%` vs prose `2.3%`)
- `decision_reproduces`: `yes` (`Routine Rollover / Hold`, `Trigger IURC DER Re-Pricing`, `Invoke FERC Incremental-Loss Addendum`, `Conformed / No Audit`)
- `determinism`: `pinned`
- `unpinned_forks`: `none` (0 unpinned forks across 36 forks + 2 strongest rival designs)
- `giveaways`: `none`

---

## Step 0: Pre-flight
- **Answer present**: **PASS**. Final Recommendation, Supplementary Questions (1a–c, 2a–c, 3a–c), Step-by-Step (Independent Steps 1–3 + Combine), and Alternatives (6 valid routes, 2 tempting wrong approaches) all carry explicit computed figures.
- **Inputs belong to this task**: **PASS**. All 20 input files match Wabash Basin Municipal Power Agency (WBMPA), IURC Cause No. 46182, H2 2027 (fixed EST `2027-07-01 00:00-05:00` through `2027-12-31 23:59-05:00`, 184 days / 4,416 hours), Lafayette North 138/69 kV, Wildcat Creek Co-op, and Meadow Lake Wind IPP.

---

## Part A: Solution Correctness & Gate A (Derive, Then Compare)

All deciding figures were independently derived in Python (`python3 -I` scripts in `work/`) directly from the 20 shipped files and the binding definitions in `iurc_cause_46182_filing_order.pdf` and `wbmpa_metering_operations_memo.txt` before comparison against the answer blocks.

### A1. Independent Derivation vs. Author Answer Blocks

| Item | Independently Derived | Author Value | Stated Band | Match? |
|---|---:|---:|---|:---:|
| **Step 1 — Standard Retail Calendarization** | | | | |
| 1a. `Res_ElecHeat` boundary accrual | `182,542.48 MWh` | `182,542 MWh` | `177,066–188,019` | **Exact** |
| 1b. `Ind_ThreeShift` boundary accrual | `37,742.31 MWh` | `37,742 MWh` | `36,610–38,875` | **Exact** |
| 1c. Agency total standard boundary accrual | `300,860.48 MWh` | `300,860 MWh` | `291,835–309,886` | **Exact** |
| Interior H2 2027 standard retail sales | `546,903.74 MWh` | *(implicit: 847,764.2 − 300,860.5)* | — | **Exact** |
| `Calendarized_Retail_Sales_MWh` | `847,764.22 MWh` | `847,764.2 MWh` | — | **Exact** |
| `Calendarized_Retail_Energy_Revenue_USD` | `$93,603,509.84` | `USD 93.60 million` | — | **Exact** |
| **Step 2 — Behind-the-Meter DER Accounting** | | | | |
| Account counts (QF / forfeit / Legacy / post-22) | `19 / 153 (75/28/50) / 78 / 68` | `19 / 153 (75/28/50) / 78 / 68` | — | **Exact** |
| EDG non-export DR+PF credits stripped | `$889,511.95` | `USD 0.890 million` | — | **Exact** |
| Pure EDG export credits | `$830,894.25` | `USD 0.831 million` | — | **Exact** |
| 2a. Gross hourly EDG grid exports | `14,471.84 MWh` | `14,472 MWh` | `14,038–14,906` | **Exact** |
| 2b. Legacy NEM net rollover bank redemption | `15,382.21 MWh` | `15,382 MWh` | `14,921–15,844` | **Exact** |
| Legacy NEM redemption value (at premise rate) | `$1,760,377.84` | `USD 1.760 million` | — | **Exact** |
| 2c. `DER_Tariff_Settlement_USD` | `$2,591,272.09` | `USD 2.591 million` | `2.514–2.669 M` | **Exact** |
| `DER_Net_Grid_Delivery_MWh` | `127,953.54 MWh` | `127,953.5 MWh` | — | **Exact** |
| **Step 3 — 69 kV AC Power Flow & Wheeling** | | | | |
| 3a. `Total_69kV_Loss_MWh` | `38,185.26 MWh` | `38,185 MWh` | `37,040–39,331` | **Exact** |
| Counterfactual 69 kV loss (no Co-op) | `18,929.17 MWh` | — | — | Derived |
| 3b. FERC incremental co-op wheeling losses | `19,256.09 MWh` | `19,256 MWh` | `18,678–19,834` | **Exact** |
| 3c. `Coop_Incremental_Wheeling_Loss_Cost_USD` | `$993,011.36` | `USD 0.993 million` | `0.963–1.023 M` | **Exact** |
| Bus voltage envelope / SCADA tie MVA MAE | `0.8897–1.0250 pu` / `0.2405%` | `0.890–1.025 pu` / `0.24%` | — | **Exact** |
| **Combine — Wholesale S105 & 4 Statutory Gates** | | | | |
| `Net_Native_Wholesale_Supply_MWh` (S105) | `1,074,179.57 MWh` | `1,074,179.6 MWh` | — | **Exact** |
| `Net_Wholesale_Energy_Cost_USD` (S105) | `$43,933,252.26` | `USD 43.93 million` | — | **Exact** |
| `Certified_12kV_Loss_MWh` (`3.42%`) | `36,736.94 MWh` | `36,736.9 MWh` | — | **Exact** |
| `Metered_Coop_Wheeling_MWh` (S105) | `334,542.61 MWh` | `334,542.6 MWh` | — | **Exact** |
| Gate 1: `PCA_Tracker_Rate` | `$+0.0578/MWh` (`+$0.06`) -> **Routine Rollover / Hold** | `$+0.06/MWh` -> **Routine Rollover / Hold** | `[-$1.00, +$1.00)` | **Exact** |
| Gate 2: `DER_Cost_Shift_Ratio` | `2.7683%` (`2.77%`) -> **Trigger IURC DER Re-Pricing** | `2.77%` -> **Trigger IURC DER Re-Pricing** | `>= 2.25%` | **Exact** |
| Gate 3: `Coop_Wheeling_Loss_Surcharge` | `$2.9683/MWh` (`$2.97`) -> **Invoke FERC Addendum** | `$2.97/MWh` -> **Invoke FERC Addendum** | `>= $2.35/MWh` | **Exact** |
| Gate 4: `Agency_Native_UFE_Rate` | `2.1914%` (`23,539.60 MWh`) -> **Conformed / No Audit** | `2.19%` (`23,539.6 MWh`) -> **Conformed / No Audit** | `[1.00%, 3.00%)` | **Exact** |

### A2. Internal Consistency Findings (Part A Step 6 & Rule 6)
1. **Four misstated threshold margins in `Combine` (`FIX_NOW` in `submission.md`)**:
   - `PCA_Tracker_Rate = $+0.06/MWh` (`+0.0578`) inside `[-$1.00, +$1.00)`: prose states `(margin $0.897 per MWh)`, whereas the exact point margin to `+$1.00/MWh` is **`$0.942 per MWh`** (`1.00 - 0.0578 = 0.9422`).
   - `DER_Cost_Shift_Ratio = 2.77%` (`2.7683%`) vs `2.25%` cap: prose states `clearing the 2.25% cap by 0.497 percentage points`, whereas `2.7683% - 2.25% =` **`0.518 percentage points`** (`0.497 pp` matches VR6's `2.747% - 2.25%`, not the golden `2.77%`).
   - `Coop_Wheeling_Loss_Surcharge = $2.97/MWh` (`$2.9683`) vs `$2.35/MWh` reopener: prose states `clearing the $2.35 per MWh FERC OATT reopener by $0.584 per MWh`, whereas `$2.9683 - $2.35 =` **`$0.618 per MWh`**.
   - `Agency_Native_UFE_Rate = 2.19%` (`2.1914%`) inside `[1.00%, 3.00%)`: prose states `(margin 0.722 percentage points)`, whereas `3.00% - 2.1914% =` **`0.809 percentage points`** (`0.722 pp` appears to reflect a sensitivity lower bound, e.g., zero-fill SCADA `3.00% - 2.276% = 0.724 pp`, not the golden `2.19%`).
   - None of these affect any graded figure or decision, but the text literally asserts `2.97 - 2.35 = 0.584` and `2.77 - 2.25 = 0.497` and must be corrected.
2. **Valid Route 6 (`next-cycle mid-H2 forfeiture lag`) discrepancy & PDF conflict (`FIX_NOW` in `submission.md`)**:
   - Lagging all 28 mid-H2 forfeitures (`2027-07` through `2027-11`) by one billing cycle removes `454.58 MWh` (`$22,289.67`), giving **`14,017.3 MWh`** (`USD 2.569M`), which falls **20.7 MWh below** the `14,038–14,906 MWh` band. The author's quoted `14,048 MWh` (`USD 2.571M`) reproduces only if the lone July 2027 forfeiture (`WBMPA-DER-03179`, `2027-07-16`, `30.26 MWh`, `$2,476.22`) is silently exempted (`14,471.84 - 424.32 = 14,047.52 MWh`; `$2,591,272 - $19,813 = $2,571,459`).
   - Moreover, `iurc_cause_46182_filing_order.pdf` Section 2.2(a) explicitly pins forfeiture as *"effective in the billing month of the event"*, and both `nem_credit_bank_journal_2027.csv` (0 rows for all 28 accounts in their event month) and `der_billing_ledger_2026_2028.csv` (positive EDG credits posted in their event month; telemetry error jumps from `0.01%` to `4.48%` under lag) confirm the event-month cutoff is forced, not a valid alternative.
3. **Minor rounding note**: Step 3 prose states `2.3% organic SCADA RTU dropouts`; actual count is `99 / 4,416 = 2.242%` (`2.2%`). Step 1's `67 staggered territorial billing routes` matches the `67` unique `(route_id, rate_class)` pairs (`53` unique `route_id` prefixes, 14 serving both residential classes).

### A3. Verification of Step-by-Step Shortcuts & Alternatives Box (Rule 3)

- **Valid Routes (all 6 executed in code)**:
  1. **VR1 (Golden baseline)**: Exact reproduction on all 9 figures and 4 statutory ratios/calls (`300,860`, `182,542`, `37,742`, `14,472`, `15,382`, `$2.591M`, `38,185`, `19,256`, `$0.993M`; PCA `$+0.06`, DER `2.77%`, Co-op `$2.97`, UFE `2.19%`).
  2. **VR2 (10%-trimmed AMI + 41-site telemetry override + Z-bus AC PF)**: Reproduces exact (`300,868`, `182,551`, `37,737`, `14,472`, `15,382`, `$2.591M`, `38,185`, `19,256`, `$0.993M`; identical 4-gate call; all inside bands).
  3. **VR3 (Linear-interp AMI + 6% solar-weighted LMP blend + Fast-Decoupled BX AC PF)**: Step 1 (`300,760`, `182,452`, `37,740`) and Step 3 FDBX (`diff = 5.8e-12` vs NR -> `38,185`, `19,256`, `$0.993M`) reproduce exact; Step 2 6% solar blend (10–16 EST) gives `14,332 MWh` vs author `14,373 MWh` (exact solar-hour definition unstated, both cleanly inside `14,038–14,906 MWh`, identical 4-gate call).
  4. **VR4 (85/15 smooth AMI blend + cent-rounded EDG rates + shunt pi-model AC PF)**: Cent-rounded EDG (`14,472 MWh`, `$2.591M`) exact; 85/15 rolling-7 blend gives `300,315 MWh` (`182,014`, `37,775` vs author `300,611`, `182,296`, `37,739`) and typical 69 kV ACSR shunt pi (`b = 0.000214 pu/mi`) gives `38,102 / 19,224 MWh / $0.991M` (vs author `38,145 / 19,240 / $0.992M`); all inside bands, identical 4-gate call.
  5. **VR5 (kWh-weighted ratio AMI `sum(kwh)/sum(m_mean)` + 1.5% DR tolerance + prev-day SCADA imputation)**: Reproduces exact across all 3 steps (`300,863`, `182,552`, `37,736`; `14,249 MWh`, `$2.578M`; `38,167`, `19,243`, `$0.992M`; PCA `$+0.04`, DER `2.75%`, Co-op `$2.97`, UFE `2.17%`; identical 4-gate call; all inside bands).
  6. **VR6 (Inverse-variance AMI + next-cycle mid-H2 forfeiture lag + complete-hours scaled AC PF)**: Step 1 (`300,857`, `182,541`, `37,743`) and Step 3 (`38,133`, `19,231`, `$0.990M`) reproduce exact; Step 2 full mid-H2 lag yields **`14,017.3 MWh`** (below band `14,038`) unless July 16 is excluded (`14,047.5 MWh`), flagged as `FIX_NOW` above.
- **Tempting Wrong Approaches & Hurried Shortcuts (executed in code)**:
  1. **Wrong Approach 1 (Uniform proration + static pre-2022 unstripped DER at unweighted 6-mo avg LMP + standalone no-outage AC sums)**: Reproduces to the exact digit — Step 1 `265,784 MWh` (`147,405` ResEH, `41,054` Ind3S); Step 2 `10,704 MWh` EDG, `0 MWh` NEM, `$0.652M` settlement (`11.34%` telemetry error vs author `11.3%`); Step 3 `21,872 MWh` total, `4,912 MWh` co-op, `$0.270M`; Combined PCA `$+0.88` (Rollover), DER `0.73%` (wrong), Co-op `$0.81` (wrong), UFE `8.06%` (wrong) -> misclassifies 3 of 4 gates. Pinned by Cause No. 46182 Sections 2.1–2.3 and refuted by route-level interior billing (`0.01%` vs `11.4%`–`14.2%` adjacent-pair error), 41-site telemetry (`0.01%` vs `11.34%`), and SCADA tie monitors (`0.24%` vs `37.8%`–`45.5%` MVA MAE).
  2. **Wrong Approach 2 (Pooled daily/HDD-CDD + static DR-stripped no-NEM DER + nominal scalar contract-path)**: Step 2 reproduces exact (`3,520.2 MWh` EDG, `$0.2044M` settlement, `65.90%` telemetry error vs author `65.9%`); pooled AMI gives `292,213–292,551 MWh` (author weather-pooled `292,088 MWh`); using author's component totals reproduces all 4 statutory ratios exact (`PCA $-1.79`, `DER 0.22%`, `Co-op $1.87`, `UFE 5.51%`, missing all 4 gates). Lossless DC PF without outages gives `34.10%` SCADA tie MVA MAE (vs author `33.0%`). Pinned by Cause No. 46182 Sections 2.1–2.3 and all three empirical data checks.

---

## Part B: Determinism, Gates B–E, and Comprehensive Fork Battery

### B1. Gates B–E & Constants Grounding
- **Gate B (All decisive facts & constants grounded)**: **PASS**. Every constant used in the solution lives in a shipped file: `$53.65/MWh` embedded base power-cost rate (PDF §3.1), `3.42%` certified 12.47 kV loss factor (PDF §2.3), `1.025 pu` regulated Lafayette North slack voltage (PDF §2.3, Memo §4, `subtransmission_network_register.xlsx`), `1.25x` EDG export multiplier (PDF §2.2(c), `miso_node_lmp_monthly_2027.xml`), `$8.40/kW-mo` & `1.45/0.55` DR event-tier multipliers (PDF §2.2(c), `commercial_demand_riders_2027.xlsx`), `2022-07-01` & `> 10.0%` forfeiture cutoffs (PDF §2.2(a)), all five retail rates (`$124.50/$128.00/$114.20/$82.60/$96.40`, PDF §2.1), `69 kV / 100 MVA` and branch `r_ohm/x_ohm` (`subtransmission_network_register.xlsx`), and all four statutory threshold bands (PDF §3.1). Every action phrase in Final Recommendation matches `iurc_cause_46182_filing_order.pdf` verbatim.
- **Gate C (Uniquely forced & margin robustness)**: **PASS**. Zero defensible alternatives flip any gate or leave any band. Point margins to nearest decision thresholds are huge (`$0.942/MWh` on PCA, `0.518 pp` on DER cost-shift, `$0.618/MWh` on Co-op surcharge, `0.809 pp` on UFE — all >16x the spread across all defensible variants).
- **Gate D (Analytical difficulty, not semantics)**: **PASS**. No stakeholder-vs-policy objective conflict; every trap is genuine analytical/engineering work (seasonal-class calendarization, multi-table tariff & credit-bank reconciliation, nonlinear AC power flow + outage + FERC incremental loss attribution).
- **Gate E (Prompt unambiguous on decision & literal population/window — Rule 4)**: **PASS**. Literal replay of `prompt.txt`:
  - *"What are Wabash Basin Municipal Power Agency's reconciled H2 2027 distribution energy balance, power-cost and wheeling true-up rates, and resulting FY2028 regulatory filing determinations?"* -> Pricing the literally named entity (WBMPA integrated territory) and window (H2 2027 fixed EST, PDF §1.1) produces the exact golden figures and 4-gate determination.
  - *"requires a reproducible Python ETL script generating a unified agency conformance CSV from the wholesale, substation, metering, tariff, and billing records."* -> Matches `wbmpa_h2_2027_conformance_etl.py` and `wbmpa_h2_2027_filing_conformance.csv`.
  - *"Prepare an Excel audit workbook opening on the statutory filing determinations and reconciled control totals alongside supporting calculation worksheets."* -> Matches `wbmpa_h2_2027_rate_audit.xlsx`.

### B2. Comprehensive Fork Battery (36 Forks + 2 Strongest Rivals, Executed in Code)

| # | Fork / Design Tested | PCA ($/MWh) | DER (%) | Co-op ($/MWh) | UFE (%) | Graded Fig OOB? | Call Flip? | Pin / Status |
|---|---|---:|---:|---:|---:|---|:---:|---|
| 00 | **Golden Baseline** (S105/EST, norm-AMI, Cause 46182 DER, 7-bus AC NR) | `+0.06` | `2.77%` | `$2.97` | `2.19%` | None | No | Baseline |
| 01 | Local wall-clock EDT/EST (`4,417h`, no EST alignment) | `+0.07` | `2.77%` | `$2.97` | `2.21%` | None | No | Pinned (PDF §1.1 fixed EST 4,416h); also invariant |
| 02 | MISO `S7` preliminary vintage | `-0.47` | `2.77%` | `$3.05` | `-0.25%` | None | **YES** (Meter_Rev) | **Pinned**: PDF §1.3 & Memo §1 (`S105` governs) |
| 03 | MISO `S55` intermediate vintage | `-4.82` | `2.77%` | `$3.25` | `-7.23%` | None | **YES** (Refund/Rev) | **Pinned**: PDF §1.3 & Memo §1 (`S105` governs) |
| 04 | CIS raw `bill_post_date` in H2 (no calendarization) | `+8.97` | `3.32%` | `$2.97` | `13.42%` | ResEH/Ind3S/Tot=0 | **YES** (Surch/Aud) | **Pinned**: PDF §2.1 (*"actual physical electricity... rather than raw statement billing dates"*) |
| 05 | CIS uniform calendar-day proration | `+2.38` | `2.91%` | `$2.97` | `5.46%` | ResEH `147,405`, Ind3S `41,054`, Tot `265,784` | **YES** (Surch/Aud) | **Pinned**: PDF §2.1 + interior route billing (`11.4%` vs `0.01%` err) |
| 06 | Utility-pooled daily AMI weights (no class split) | `+0.59` | `2.81%` | `$2.97` | `2.97%` | ResEH `164,415`, Ind3S `44,390` | No | **Pinned**: PDF §2.1 (per-class attribution) + interior billing (`2.2%–12.2%` vs `0.01%`) |
| 07 | AMI linearly interpolated dropouts | `+0.06` | `2.77%` | `$2.97` | `2.20%` | None | No | Valid variant (inside all bands, same call) |
| 08 | AMI raw unnormalized class mean | `+0.06` | `2.77%` | `$2.97` | `2.20%` | None | No | Valid variant (inside all bands, same call) |
| 09 | AMI kWh-weighted ratio (`sum(kwh)/sum(m_mean)`) | `+0.06` | `2.77%` | `$2.97` | `2.19%` | None | No | Valid variant (VR5; inside all bands, same call) |
| 10 | AMI class median normalized | `+0.06` | `2.77%` | `$2.97` | `2.20%` | None | No | Valid variant (inside all bands, same call) |
| 11 | DER next-cycle lag on ALL 28 mid-H2 forfeitures | `+0.03` | `2.74%` | `$2.97` | `2.15%` | **EDG `14,017`** | No | **Pinned**: PDF §2.2(a) (*"effective in the billing month of the event"*) + NEM journal & telemetry (`4.48%` vs `0.01%`); fix VR6! |
| 12 | DER static pre-2022 date only (ignore forfeitures, keep NEM) | `-0.68` | `2.10%` | `$2.97` | `1.17%` | EDG `3,520`, DER `$1.965M` | **YES** (Std_DER) | **Pinned**: PDF §2.2(a) + telemetry (`65.9%` vs `0.01%`) |
| 13 | DER all mods trigger forfeiture (incl. `<=10%` / `N`) | `-0.62` | `2.16%` | `$2.97` | `2.66%` | NEM `10,389`, DER `$2.019M` | **YES** (Std_DER) | **Pinned**: PDF §2.2(a) (*"strictly exceeding 10.0% (> 10.0%)"*, *"non-exporting... do not trigger"*) + NEM journal exact match |
| 14 | DER exclude PURPA QF `billed_mwh` from net delivery | `+0.06` | `2.77%` | `$2.97` | `3.63%` | None | **YES** (Mand_Aud) | **Pinned**: PDF §2.2(b) (*"only their metered premise consumption enters agency net retail delivery"*) |
| 15 | DER strip DR/PF on `GS-DER` only (not 16 `RS-DER` in rider sheet) | `+0.08` | `2.78%` | `$2.97` | `2.21%` | None (`14,724`, `$2.606M`) | No | Data-refuted (`LEGACY_NEM RS-DER` exact `$0.00` resid; telemetry `3.46%` vs `0.01%`); also stays inside bands & same call |
| 16 | DER unstripped DR/PF riders (raw `total_rider_credit_usd`) | `+1.11` | `3.72%` | `$2.97` | `3.58%` | EDG `29,344`, DER `$3.481M` | **YES** (Surch/Aud) | **Pinned**: PDF §2.2(c) (*"do not reflect energy exported to the grid"*) + telemetry |
| 17 | DER invert EDG credits at `1.25x` flat H2 avg LMP | `+0.06` | `2.77%` | `$2.97` | `2.11%` | EDG `13,583` | No | **Pinned**: PDF §2.2(c) (*"1.25 x monthly CPNode LMP"*) + telemetry (`6.54%` vs `0.01%`) |
| 18 | DER invert EDG credits at `1.00x` monthly LMP | `+0.06` | `2.77%` | `$2.97` | `2.53%` | EDG `18,090` | No | **Pinned**: PDF §2.2(c) (`1.25x`) + XML `edg_export_multiplier="1.25"` + telemetry (`25.0%` vs `0.01%`) |
| 19 | DER invert EDG credits at `1.25x` solar-hour (10–16) LMP | `+0.06` | `2.77%` | `$2.97` | `2.01%` | EDG `12,478` | No | **Pinned**: PDF §2.2(c) (*"monthly average ... CPNode LMP"*) + XML `MonthlyAverages` |
| 20 | DER value Legacy NEM redemptions at `1.25x` LMP | `-0.88` | `1.92%` | `$2.97` | `2.19%` | DER `$1.795M` | **YES** (Std_DER) | **Pinned**: PDF §2.2(d) (*"valued at each premise's retail energy tariff rate ($/MWh)"*) |
| 21 | DER omit Legacy NEM rollover credit bank (`0 MWh`) | `-2.02` | `0.89%` | `$2.97` | `3.62%` | NEM `0`, DER `$0.831M` | **YES** (Ref/Std/Aud) | **Pinned**: PDF §2.2(d) + telemetry (`4.2%–8.7%` net-exchange err) |
| 22 | 69 kV shunt pi-model AC PF (`b = 0.000214 pu/mi`) | `+0.06` | `2.77%` | `$2.96` | `2.20%` | None (`38,102`, `19,224`, `$0.991M`) | No | Valid variant (inside all bands, same call) |
| 23 | 69 kV temperature-adjusted ACSR `R(T)` (ref `20°C`) | `+0.11` | `2.77%` | `$2.83` | `2.39%` | Loss `36,018`, Inc `18,398`, Cost `$0.946M` | No | **Refuted by SCADA tie monitors**: `corr(dV, T) = -0.6691`, `mean_dV = +0.0619 kV` vs constant `R` `corr(dV, T) = +0.0004`, `mean_dV = -0.00018 kV`; register gives no ref temp or `alpha` |
| 24 | 69 kV temperature-adjusted ACSR `R(T)` (ref `25°C`) | `+0.14` | `2.77%` | `$2.76` | `2.47%` | Loss `35,212`, Inc `17,985`, Cost `$0.924M` | No | **Refuted by SCADA tie monitors**: `corr(dV, T) = -0.6739`, `mean_dV = +0.0924 kV` |
| 25 | 69 kV flat slack voltage `V = 1.00 pu` | `-0.01` | `2.77%` | `$3.15` | `1.99%` | Loss `40,397`, Inc `20,422`, Cost `$1.053M` | No | **Pinned**: PDF §2.3, Memo §4 & `Bus_Register` (`regulated_v_pu = 1.025`) |
| 26 | 69 kV omit `BR-01` & `BR-06` outages (static topology) | `+0.20` | `2.77%` | `$2.61` | `2.75%` | Loss `32,159`, Inc `15,199`, Cost `$0.872M` | No | **Pinned**: PDF §2.3 (*"scheduled 69 kV line breaker maintenance outages"*) + SCADA tie MAE |
| 27 | 69 kV omit Meadow Lake Wind IPP counter-flow | `-0.16` | `2.77%` | `$3.51` | `1.55%` | Loss `45,088`, Inc `23,131`, Cost `$1.174M` | No | **Pinned**: PDF §2.3 (*"third-party boundary wheeling transfers at Wildcat Creek and Meadow Lake"*) |
| 28 | 69 kV lossless DC power flow + `I^2 R` (with outages) | `+0.47` | `2.77%` | `$1.91` | `3.30%` | Loss `26,225`, Inc `12,347`, Cost `$0.640M` | **YES** (Base/Aud) | **Pinned**: PDF §2.3 (*"active and reactive bus loads"*) + SCADA tie MAE `19.75%` (`34.10%` no-outage) vs `0.24%` |
| 29 | 69 kV standalone sums (no cross-term, no outages) | `+0.91` | `2.77%` | `$0.81` | `3.71%` | Loss `21,872`, Inc `4,912`, Cost `$0.270M` | **YES** (Base/Aud) | **Pinned**: PDF §2.3 (`Loss_Full - Loss_Without_Coop`) + AC physics |
| 30 | 69 kV Shapley 50/50 incremental order | `+0.46` | `2.77%` | `$1.94` | `2.19%` | Inc `12,651`, Cost `$0.650M` | **YES** (Base_OATT) | **Pinned**: PDF §2.3 explicit formula `Loss_69kV_Full(t) - Loss_69kV_Without_Coop(t)` |
| 31 | 69 kV value incremental losses at monthly avg LMP | `+0.12` | `2.77%` | `$2.82` | `2.19%` | Cost `$0.944M` | No | **Pinned**: PDF §2.3 (*"valued hour by hour at the hourly MISO Lafayette North CPNode LMP"*) |
| 32 | 69 kV SCADA `ffill`/`bfill` (no linear interp) | `+0.06` | `2.77%` | `$2.97` | `2.19%` | None | No | Valid variant (inside all bands, same call) |
| 33 | 69 kV SCADA zero-fill missing hours | `+0.09` | `2.77%` | `$2.89` | `2.28%` | None (`37,278`, `18,800`, `$0.968M`) | No | Invariant (inside bands, same call); Memo §2 notes dropouts are omitted, not zero-filled |
| 34 | 69 kV SCADA complete-hours scaled (`* 4416/4317`) | `+0.06` | `2.77%` | `$2.96` | `2.20%` | None (`38,133`, `19,231`, `$0.990M`) | No | Valid variant (VR6; inside all bands, same call) |
| 35 | 69 kV use MISO `metered_coop_wheeling_mwh` P/Q in PF | `+0.06` | `2.77%` | `$2.97` | `2.19%` | None (`38,192`, `19,263`, `$0.993M`) | No | Valid variant (inside all bands, same call) |
| 36 | Statutory ratios computed from rounded headline totals | `+0.05` | `2.77%` | `$2.97` | `2.19%` | None | No | Invariant (all 4 calls identical) |
| **RA** | **Strongest Rival A**: Linear-interp kWh-wt AMI + 41-site telemetry override + cent-rounded 1.25x LMP + shunt pi AC PF (`0.000214/mi`) + prev-day SCADA + MISO metered co-op P/Q | `+0.07` | `2.77%` | `$2.96` | `2.21%` | **None** | **No** | **Strongest standard rival reaches exact same 4-gate call & all 9 figures in band** |
| **RB** | **Aggressive Rival B**: Median AMI + GS-only DR strip + telemetry override + shunt pi AC PF + complete-hours scaled SCADA | `+0.08` | `2.78%` | `$2.95` | `2.23%` | **None** | **No** | **Even aggressive stacked rival reaches exact same 4-gate call & all 9 figures in band** |

### B3. Reproducibility, Data Anomalies, Giveaways & Rules 8–10
- **Reproducibility / Seeds (Part B §9, Rule 3)**: Zero stochastic steps; purely deterministic accounting and power-flow physics (`NR`, `Z-bus`, and `FDBX` agree to `< 1e-10`).
- **Data Anomalies (Part B §10)**: All resolved cleanly — MISO S7/S55 vs S105 (PDF §1.3); Nov 7 DST fallback repeated hour represented cleanly with `-04:00`/`-05:00` offsets (4,416 exact EST hours); missing hour 0 (`2027-07-01 00:00-05:00`) and 98 other SCADA RTU dropouts (`99/4,416 = 2.24%`) plus `2.35%–2.43%` AMI dropouts all invariant across imputation methods; 16 `RS-DER` accounts in `commercial_demand_riders_2027.xlsx` (`Tier-B Commercial`) empirically verified by `$0.0000` residual on `LEGACY_NEM RS-DER` rows and 41-site telemetry (and invariant even if unstripped); 12.47 kV entries & H1 outages in `subtransmission_breaker_outages_2027.csv` explicitly excluded by `voltage_kv == 69.0` and H2 window; 3 out-of-scope distractor files (`wbmpa_pole_attachment_joint_use_2027.tsv`, `wbmpa_substation_oil_dga_lab_tests_2027.xlsx`, `miso_zone6_ancillary_regulation_clearing_2027.json`) cleanly excluded.
- **Giveaways (Part B §11)**: **None**. Full scan of all 20 files (including PDF extracted text and XLSX internal XML) returned zero hits for golden totals, recommendations, or solver-handout phrasing.
- **Rule 8 (Zero template closeout)**: **PASS**. No `F1`/`F2`/`F3`, "drop-one lattice", "Cartesian method grid", or "0/N flips" boilerplate in `submission.md`.
- **Rule 9 (Zero planted model-selection contests)**: **PASS**. Neither `iurc_cause_46182_filing_order.pdf` nor `wbmpa_metering_operations_memo.txt` mentions any holdout, RMSE, MAPE, Brier, deviance, BIC, CV, or model-selection race. All three validation checks in the Step-by-Step are physical measurement checks (interior route billing, 41-site inverter telemetry, and 69 kV SCADA tie-line P/Q/V monitors) validating regulatory rules and AC Kirchhoff physics.
- **Rule 10 (Real-world mirroring & mixed step kinds)**: **PASS**. The pack mirrors one unified physical municipal power agency (`corr(daily AMI mean kWh, daily 69 kV native load MW) = 0.9814` across 184 days; Midwest evening-peak/midday-solar diurnal load curve `195–298 MW`; realistic bus power factors `0.85–0.90`; Dec 11–31 polar vortex temperature drop `41°F -> 1.6°F` synchronized with `Res_ElecHeat` AMI surge; route-level CIS billing conservation within `0.3%` across 6x seasonal swings; non-round entity counts across 20 files in 7 native formats). The three independent steps use three distinct `step_kinds` (temporal calendarization/attribution, multi-table tariff linkage & credit-bank decomposition, and nonlinear AC power flow physics & FERC counterfactual loss attribution).

---

## Fix (`FIX_NOW` — `submission.md` only; zero changes to `prompt.txt` or `target/`)

1. **Correct the four misstated point-estimate threshold margins in `Step-by-Step` -> `Combine`**:
   - Replace `(margin $0.897 per MWh)` with `(margin $0.942 per MWh to the +$1.00/MWh ceiling)`.
   - Replace `clearing the 2.25% cap by 0.497 percentage points` with `clearing the 2.25% cap by 0.518 percentage points`.
   - Replace `clearing the $2.35 per MWh FERC OATT reopener by $0.584 per MWh` with `clearing the $2.35 per MWh FERC OATT reopener by $0.618 per MWh`.
   - Replace `(margin 0.722 percentage points)` with `(margin 0.809 percentage points to the 3.00% audit cap)`.
   *(If you also wish to report minimum margins across valid routes, label them explicitly as worst-case sensitivity margins rather than point subtractions.)*
2. **Replace `next-cycle mid-H2 forfeiture lag` in `Alternative Answers / Paths` -> Valid Route 6**:
   - Next-cycle lag on all 28 mid-H2 forfeitures produces `14,017 MWh` (below the `14,038 MWh` band floor) and contradicts Cause No. 46182 Section 2.2(a) (*"effective in the billing month of the event"*), `nem_credit_bank_journal_2027.csv`, and `der_billing_ledger_2026_2028.csv`.
   - Replace that Step 2 component in Valid Route 6 with a PDF-compliant valid route inside band (e.g., `S105-recomputed monthly average 1.25x LMP inversion` giving `14,472 MWh` / `USD 2.591 million`, or `1.0% DR tolerance` giving `14,323 MWh` / `USD 2.582 million`), and update Valid Route 6's resulting DER, PCA, and UFE figures accordingly.
3. **Optional polish (non-blocking)**:
   - Update `2.3% organic SCADA RTU dropouts` in Step 3 item 1 to `2.2% organic SCADA RTU dropouts` (`99 / 4,416 = 2.24%`).
   - Optionally echo the four headline statutory ratios (`PCA $+0.06/MWh`, `DER cost-shift 2.77%`, `co-op surcharge $2.97/MWh`, `native UFE 2.19%`) directly in `Final Recommendation` alongside the four determinations (they are already present in `Combine`).
