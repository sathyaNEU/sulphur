# Determinism Check Report — `ag_task13` (Pass 2, Pre-Platform Holistic Audit v6)

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Workspace:** `/tmp/holistic-ag_task13-determinism-4js4f_uf` (`holistic.py ag_task13 --mode determinism`, exit 0, 20 input files)
- **Stamped Manifest MD5s (`manifest.json`):**
  - `prompt.txt`: `24ec31f1191636d38ef081071f8fe2d5`
  - `target.zip`: `9bf64ad7e214fbb8bc772d050f18b9b7`
  - `submission.md`: `8a863c2d8925b781040c8db436b8b94f`

## Audit Summary Lines

- **correctness:** `correct`
- **figures_checked:** `21` core deciding/control figures (9 graded supplementary figures, 4 statutory ratios, 4 threshold margins, 4 wholesale/step control totals), plus all `6` valid routes (`54` route-level graded figures), `2` tempting wrong approaches, and `24` fork rows run in code (`python3 -I` under `work/`).
- **mismatches:** `0` on all deciding, graded, wholesale control, and valid-route figures (all match to reported rounding precision; two minor non-graded heuristic-shortcut specification notes are recorded in Part A §6).
- **decision_reproduces:** `yes` (all four FY2028 regulatory filing determinations reproduce identically from independent derivation).
- **determinism:** `pinned`
- **unpinned_forks:** `none` (`0` unpinned forks; every answer-changing or band-exiting fork has an explicit statutory, register, or physical-telemetry pin).
- **giveaways:** `none` (all 20 inputs swept across text, XML, XLSX, and PDF; zero golden figures, scripts, or deliverables present).
- **rules 8–10 checks:** Rule 8 (zero template closeout boilerplate) **PASS**; Rule 9 (zero planted model-selection contests in governing docs or Step-by-Step) **PASS**; Rule 10 (real-world mirroring, unified cross-table conservation, mixed step kinds, zero Gen-2/toy-grid drift) **PASS**.

---

## Step 0: Pre-Flight

1. **Answer present:** **PASS.** `Final recommendation`, `Answers to the supplementary questions` (deliverables + 9 graded figures with ±3% bands), `Step-by-step solution` (explicitly labeled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and `Alternatives` box (6 valid routes + 2 tempting wrong approaches) are complete with concrete computed figures.
2. **Inputs belong to this task:** **PASS.** All 20 files belong to Wabash Basin Municipal Power Agency (WBMPA, Tippecanoe/Carroll/Clinton counties, IN), IURC Cause No. 46182, MISO Zone 6 Lafayette North CPNode (`MISO.WBMPA.LAFNORTH`), Wildcat Creek Co-op, Meadow Lake Wind IPP, and the H2 2027 compliance window (`2027-07-01` to `2027-12-31` EST).

---

## Part A: Solution Correctness & Gate A / Gate B

All deciding figures were derived independently from the 20 shipped files (`work/derive_all.py`) using only the definitions in `prompt.txt`, `iurc_cause_46182_filing_order.pdf` (verified in both standard and layout extraction modes — zero dropped tables), `wbmpa_metering_operations_memo.txt`, and the structured registers before comparing against the author's written answer.

### 1–4. Independent Derivation vs. Author's Written Answer

| Scope | Metric / Determination | Independent Derivation | Author Written Value (Band) | Agreement |
|---|---|---|---|---|
| **Wholesale (S105, 4,416 EST hrs)** | Net Native Wholesale Supply | `1,074,179.5687 MWh` | `1,074,179.6 MWh` | Exact |
| Wholesale | Net Wholesale Energy Cost | `$43,933,252.26` (`$43.9333M`) | `USD 43.93 million` | Exact |
| Wholesale | Certified 12.47 kV Feeder Losses (`3.42%`) | `36,736.9413 MWh` | `36,736.9 MWh` | Exact |
| Wholesale | Metered Wildcat Creek Co-op Wheeling | `334,542.6063 MWh` | `334,542.6 MWh` | Exact |
| **Step 1 (Q1a)** | `Res_ElecHeat` boundary accrual | `182,542.48 MWh` | `182,542 MWh` (`177,066–188,019`) | Exact |
| **Step 1 (Q1b)** | `Ind_ThreeShift` boundary accrual | `37,742.31 MWh` | `37,742 MWh` (`36,610–38,875`) | Exact |
| **Step 1 (Q1c)** | Agency total standard boundary accrual (5 classes) | `300,860.48 MWh` | `300,860 MWh` (`291,835–309,886`) | Exact |
| Step 1 Control | Calendarized H2 Retail Sales / Revenue | `847,764.22 MWh` / `$93,603,509.84` | `847,764.2 MWh` / `USD 93.60 million` | Exact |
| **Step 2 (Q2a)** | Gross hourly EDG grid exports | `14,471.84 MWh` | `14,472 MWh` (`14,038–14,906`) | Exact |
| **Step 2 (Q2b)** | Legacy NEM net rollover credit-bank redemption | `15,382.21 MWh` | `15,382 MWh` (`14,921–15,844`) | Exact |
| **Step 2 (Q2c)** | DER tariff settlement liability | `$2,591,272.09` (`$2.5913M`) | `USD 2.591 million` (`2.514–2.669`) | Exact |
| Step 2 Control | EDG stripped DR/PF / pure EDG / NEM val / Net Delivery | `$0.8895M` / `$0.8309M` / `$1.7604M` / `127,953.54 MWh` | `$0.890M` / `$0.831M` / `$1.760M` / `127,953.5 MWh` | Exact |
| **Step 3 (Q3a)** | Total 69 kV subtransmission physical AC losses | `38,185.26 MWh` | `38,185 MWh` (`37,040–39,331`) | Exact |
| **Step 3 (Q3b)** | FERC incremental co-op wheeling losses | `19,256.09 MWh` | `19,256 MWh` (`18,678–19,834`) | Exact |
| **Step 3 (Q3c)** | Hourly-LMP incremental co-op wheeling loss cost | `$993,011.36` (`$0.9930M`) | `USD 0.993 million` (`0.963–1.023`) | Exact |
| Step 3 Control | Bus voltage envelope (full case) | `0.8897–1.0250 pu` | `0.890–1.025 pu` | Exact |
| **Combine Ratio 1** | `PCA_Tracker_Rate` (margin to `+$1.00`) | `$+0.0578/MWh` (`$0.9422`) | `$+0.06/MWh` (`$0.942`) -> **Routine Rollover / Hold** | Exact |
| **Combine Ratio 2** | `DER_Cost_Shift_Ratio` (margin above `2.25%`) | `2.7683%` (`+0.5183 pp`) | `2.77%` (`0.518 pp`) -> **Trigger IURC DER Re-Pricing** | Exact |
| **Combine Ratio 3** | `Coop_Wheeling_Loss_Surcharge` (margin above `$2.35`) | `$2.9683/MWh` (`+$0.6183`) | `$2.97/MWh` (`$0.618`) -> **Invoke FERC Incremental-Loss Addendum** | Exact |
| **Combine Ratio 4** | `Agency_Native_UFE_Rate` (MWh; margin to `3.00%`) | `2.1914%` (`23,539.60 MWh`; `0.8086 pp`) | `2.19%` (`23,539.6 MWh`; `0.809 pp`) -> **Conformed / No Audit** | Exact |

### 5–6. Grain Audit, Internal Consistency, Valid Routes, & Wrong-Approach Sub-Claims

- **File-grain & identity checks (Gate A):**
  - `cis_standard_billing_2026_2028.csv`: 22,744 rows, 0 duplicates, 67 routes / 1,890 meter-book zones, `(end - start + 1) == service_days` everywhere, 0 gaps or overlaps across all 184 H2 days.
  - `ami_class_interval_reads_2026_2028.ndjson`: 151,708 rows across 268 meters and 580 dates (`2026-07-01` to `2028-01-31`), 0 duplicates, 2.35%–2.43% overall dropouts (3.00% in Dec 2027), 0 dates missing across any rate class.
  - `der_interconnection_permits.tsv` (318 accounts) + `der_account_transfers_and_modifications.tsv` (186 events, 0 multi-event accounts): exact counts verified — 19 PURPA QF, 153 pre-2022 forfeitures (75 inverter `>10.0%`, 28 exporting storage, 50 account-holder transfers; plus 7 post-2022 exporting storage records), 78 retained Legacy NEM, 68 post-2022 EDG (`19+153+78+68=318`).
  - `der_billing_ledger_2026_2028.csv`: exact 1,908 H2 rows (`318 x 6`), 0 duplicates. Stripping DR+PF from `total_rider_credit_usd` leaves **exact `$0.0000`** residual (max abs `$5.1e-5`) on all 524 `LEGACY_NEM` rows, all 114 `PURPA_QF` rows, all 26 non-disqualifying modification accounts, and all 56 pre-forfeiture months of H2-forfeiting accounts — proving the ledger unbundling identity algebraically.
  - `nem_credit_bank_journal_2027.csv`: 1,154 rows, `opening + deposit - redemption == closing` holds to `<1e-5` on all rows; H2 contains 524 rows exclusively on `LEGACY_NEM` account-months (`0.0000` H2 deposits, `15,382.21 MWh` redemptions; all H2-forfeiting accounts close their bank to `0.0000` before forfeiture month).
  - `miso_wholesale_settlements_2027.csv`: filtering `S105` in fixed EST (`UTC-5`) gives exactly 4,416 hours, 0 duplicates, 0 nulls; hourly LMP matches `miso_node_lmp_monthly_2027.xml` to `0.000000` max diff, and monthly XML averages match exact hourly arithmetic means to `<5e-7`.
  - `substation_69kv_bus_loads_2027.csv`, `wheeling_interchange_2027.csv`, `scada_69kv_tie_monitors_2027.csv`: identical 4,317 observed fixed-EST hours (99 missing storm/cold-snap RTU hours = `2.24%`, documented in `wbmpa_metering_operations_memo.txt`).
- **Cross-block consistency & Gate B vocabulary:** Every figure agrees across Final Recommendation, Supplementary Answers, Step-by-Step, and Alternatives Route 1. Every statutory term (`Routine Rollover / Hold`, `Trigger IURC DER Re-Pricing`, `Invoke FERC Incremental-Loss Addendum`, `Conformed / No Audit`, all four ratio names, and all constants: `3.42%`, `$53.65/MWh`, `1.25x`, `$8.40/kW-mo`, `1.45`/`0.55`, `>10.0%`, `2022-07-01`, `1.025 pu`, `100 MVA`, `69 kV`, five retail tariff rates, and all four trigger bands) appears verbatim in the shipped files (`iurc_cause_46182_filing_order.pdf`, `commercial_demand_riders_2027.xlsx`, `subtransmission_network_register.xlsx`).
- **All 6 Valid Routes (reproduced in `work/verify_exact_details.py`):**

| Valid Route | Step 1 Bnd (`ResEH` / `Ind3S` / `Tot`) | Step 2 (`EDG` / `NEM` / `Sett`) | Step 3 (`L69` / `Inc` / `Cost`) | Combine (`PCA` / `DER` / `Coop` / `UFE`) | All 9 In Band & Same 4 Calls? |
|---|---|---|---|---|---|
| 1. Meter-norm AMI + exact LMP + AC NR | `182,542` / `37,742` / `300,860` | `14,472` / `15,382` / `$2.591M` | `38,185` / `19,256` / `$0.993M` | `+$0.06` / `2.77%` / `$2.97` / `2.19%` | **YES** (Exact) |
| 2. 10%-trimmed AMI + 41-site telem + Z-bus | `182,551` / `37,737` / `300,868` | `14,472` / `15,382` / `$2.591M` | `38,185` / `19,256` / `$0.993M` | `+$0.06` / `2.77%` / `$2.97` / `2.19%` | **YES** (Exact) |
| 3. Linear-interp AMI + 6% solar LMP + FDBX | `182,452` / `37,740` / `300,760` | `14,359–14,384` / `15,382` / `$2.591M` | `38,185` / `19,256` / `$0.993M` | `+$0.06` / `2.77%` / `$2.97` / `2.19%` | **YES** (Author `14,373` inside range) |
| 4. 85/15 AMI-smooth + cent-rnd EDG + Pi AC | `182,184–182,296` / `37,739–37,754` / `300,472–300,611` | `14,472` / `15,382` / `$2.591M` | `38,083–38,145` / `19,217–19,240` / `$0.991–0.992M` | `+$0.07–0.08` / `2.77%` / `$2.97` / `2.22–2.23%` | **YES** (All inside bands) |
| 5. kWh-weighted AMI + `+1.5%` DR + `t-24h` SCADA | `182,552` / `37,736` / `300,863` | `14,249` / `15,382` / `$2.578M` | `38,167` / `19,243` / `$0.992M` | `+$0.04` / `2.75%` / `$2.97` / `2.17%` | **YES** (Exact) |
| 6. Inv-var AMI + `-1.5%` DR + 4,317-hr scaled AC | `182,541` / `37,743` / `300,857` | `14,695` / `15,382` / `$2.605M` | `38,133` / `19,231` / `$0.990M` | `+$0.08` / `2.78%` / `$2.96` / `2.22%` | **YES** (Exact; 0.7 MWh rounding on Tot) |

- **Hurried figures & Wrong Approaches verification:**
  - **Wrong Approach 1 (hurried reflex):** Step 1 uniform proration = `265,784 MWh` (`147,405` Res_ElecHeat, `41,054` Ind_ThreeShift); Step 2 static post-2022 unstripped + flat monthly LMP + no NEM = `10,704 MWh`, `$0.652M`; Step 3 standalone additive omitting outages = `21,872 MWh` total (`16,960 + 4,912`), `4,912 MWh` co-op, `$0.270M`; Combine = `PCA +$0.88/MWh` (Rollover), `DER 0.73%` (wrong), `Co-op $0.81/MWh` (wrong), `UFE 8.06%` (wrong) — **ALL EXACT.**
  - **Single-step omission claim in Combine:** Verified in code — omitting Step 1 alone flips PCA (`+$2.38`, Surcharge) & UFE (`5.46%`, Audit); omitting Step 2 alone flips PCA (`-$2.23`, Refund), DER (`0.70%`, Standard), & UFE (`3.27%`, Audit); omitting Step 3 alone flips Co-op (`$0.81`, Base) & UFE (`3.71%`, Audit).
  - **Operational validation checks:** Step 1 `2027-11-15` to `2027-12-15` window error (`7.93%` uniform vs author `7.94%`, `3.09%` pooled, and `0.0103%` aggregate / `0.11%` WAPE for class AMI on route-level consecutive pairs split in Nov 15–Dec 15 vs `20.26%` uniform and `16.52%` pooled); Step 2 41-site inverter telemetry error (`0.009%` reconciled vs `11.34%` hurried static vs `65.90%` static DR-stripped — **exact**); Step 3 8,634-row SCADA tie-monitor (`BR-02`, `BR-05`) MVA WAPE (`0.2405%` full AC NR vs `34.1%` / `32.6%` DC static, `41.3%` flat split, `27.4%–53.4%` scalar contract-path).
  - *Minor non-graded note on Wrong Approach 2 heuristics:* Step 2 static DR-stripped reproduces exactly (`3,520 MWh`, `$0.204M`), and combining pooled AMI (`292,550 MWh`) + W2 DER + W2 scalar contract-path reproduces `PCA -$1.82` (author `-$1.79`), `DER 0.22%`, `Co-op $1.87`, `UFE 5.46%` (author `5.51%`) — flipping all 4 calls identically. The exact heuristic scalar contract-path resistance (`15,785 / 11,124 / $0.627M`) and utility-wide HDD/CDD regression (`292,088`) depend on the specific naive proxy formulation; every standard radial/Thevenin scalar MW proxy (`13,736–25,832 MWh`) and pooled proxy (`270,884–292,550 MWh`) fails the same physical checks and flips all four calls.

---

## Part B: Determinism & Gates C–E

### 1–2. Committed Answer & Deciding Steps
Committed 4-gate FY2028 call: **Routine Rollover / Hold** (`PCA +$0.06/MWh`), **Trigger IURC DER Re-Pricing** (`DER 2.77%`), **Invoke FERC Incremental-Loss Addendum** (`Co-op $2.97/MWh`), **Conformed / No Audit** (`UFE 2.19%`). Three independent deciding steps feed the four non-additive statutory ratios: (1) rate-class AMI retail calendarization, (2) SEA 309 DER eligibility/unbundling/NEM bank settlement, and (3) coupled 7-bus 69 kV AC Newton-Raphson power flow with outages and FERC incremental co-op attribution.

### 3–4. Comprehensive Fork List (24 Rows Run in Code) & Strongest Rival

| # | Fork / Choice Point | Category | Computed Figure(s) | Leaves Band? | Call Flip? | Pin (Quoted Rule or Shipped-Data Refutation) |
|---|---|---|---|---|---|---|
| 1 | **Strongest Rival: Temp-adjusted ACSR resistance** `R(T)=R_ref[1+0.00403(T-T_ref)]` using `substation_temp_f` (`T_ref=20°C`, `25°C`, `50°C+25`, `75°C+25`) | Estimator / physics rival (Step 3) | `20°C`: `35,930 / 18,348 / $0.942M`; `25°C`: `35,125 / 17,935 / $0.921M`; `75°C`: `31,125 / 15,890 / $0.815M` | **Yes** (Step 3) | **No** (all 4 calls hold even at `75°C`: CWS `$2.44 >= $2.35`, PCA `+$0.26`, UFE `2.85%`) | **PINNED (Data + Register):** `subtransmission_network_register.xlsx` provides only fixed `r_ohm`/`r_pu` (no `T_ref` or `alpha`). Decisively refuted by `scada_69kv_tie_monitors_2027.csv` (8,634 rows) even under noisy `substation_temp_f` (`0.88°F` cross-bus std): constant `r_ohm` gives `V_MAE=0.0794 kV`, `Dec V_bias=+0.0032 kV`, `Dec P_bias=+0.024 MW`, **`corr(V_err, T)=+0.000`**; `R(T)` at `20°C` blows up `corr(V_err, T)` to **`-0.667`** (`|t|>83`), `Dec V_bias` **67×** to `+0.2140 kV`, `Dec P_bias` **17×** to `-0.406 MW`, and `V_MAE` `+51%` to `0.1197 kV` (`+69%` at `25°C`, `+218%` at `75°C`). |
| 2 | Flat `1.00 pu` slack voltage instead of `1.025 pu` | Constant (Step 3) | `40,397 / 20,422 / $1.053M` | **Yes** | **No** | **PINNED (Register + Data):** `subtransmission_network_register.xlsx` `Bus_Register` explicitly sets Bus 0 `Lafayette_North_138_69` `regulated_v_pu = 1.025`. Confirmed by `scada_69kv_tie_monitors_2027.csv`: `1.00 pu` produces `-1.8276 kV` voltage bias (`V_MAE=1.8276 kV`, **23× worse** than `0.0794 kV` at `1.025 pu`). |
| 3 | Uniform calendar-day proration of straddling CIS routes | Estimator (Step 1; Box Wrong 1) | `265,784` (`147,405` / `41,054`), sales `812,687` | **Yes** | **Yes** (PCA `+$2.38` Surcharge, UFE `5.46%` Audit) | **PINNED (Order + Data):** PDF §2.1 requires attributing straddling cycles to `"actual H2 2027 calendar-period consumption"`. Refuted by CIS Nov 15–Dec 15 route pairs (`20.26%` WAPE vs `0.11%` class AMI; `36.44%` on `Res_ElecHeat`). |
| 4 | Utility-wide pooled AMI daily profile (ignoring rate-class stratification) | Aggregation (Step 1) | `292,550` (`164,415` / `44,390`), sales `839,454` | **Yes** (`ResEH`, `Ind3S`) | **No** (solo PCA `+$0.59`, UFE `2.97%`; combined w/ W2 flips all 4) | **PINNED (Order + Data):** PDF §2.1 requires `"each rate class's reconciled H2 2027 calendar-period MWh"`. Refuted by CIS route pairs (`16.52%` WAPE vs `0.11%` class AMI; `21.70%` `Res_ElecHeat`, `18.74%` `Ind_ThreeShift`). |
| 5 | Pure class-specific seasonal/HDD/CDD+DOW regression (discarding AMI) | Fitted form (Step 1) | `269,356`–`275,186` (`147,489`–`154,740` / `40,843`–`41,101`) | **Yes** | **Yes** (PCA `+$1.74` Surcharge, UFE `4.58%` Audit) | **PINNED (Data):** No temperature data exists outside H2 (Jun 2027 / Jan 2028 straddling days); misses Dec cold snap & industrial shutdown (`9.07%` route-pair WAPE vs `0.11%` for 580-day class AMI). |
| 6 | No calendarization (`bill_post_date` in H2 2027) | Window / basis (Step 1) | Sales `727,154 MWh`, rev `$78.09M` | **Yes** | **Yes** (PCA `+$8.97` Surcharge, UFE `13.42%` Audit) | **PINNED (Order):** PDF §2.1 explicitly states `"actual physical electricity delivered ... during the H2 2027 calendar window (2027-07-01 through 2027-12-31 inclusive), rather than raw statement billing dates."` |
| 7 | AMI class-weighting / dropout neighbors (10%-trimmed, linear-interp, kWh-weighted, inv-var, median, H2-norm, raw sum, 85/15 smooth) | Weights & missingness (Step 1; Box Routes 2–6) | Tot `300,472–300,868`, `ResEH` `182,184–182,552`, `Ind3S` `37,695–37,754` | **No** (all within `0.15%`, vs ±3% band) | **No** | Valid neighborhood — all land cleanly inside Step 1 bands and preserve all 4 calls. |
| 8 | Static pre-`2022-07-01` DER split (ignoring forfeitures) + unstripped credits + flat LMP + omit NEM | Population & definition (Step 2; Box Wrong 1) | `10,704` EDG, `0` NEM, `$0.652M` | **Yes** | **Yes** (PCA `-$2.23`, DER `0.70%`, UFE `3.27%`) | **PINNED (Order + Data):** PDF §2.2(a),(c),(d) mandate forfeiture adjudication, DR/PF stripping, `1.25x` monthly LMP, and NEM bank recognition. Refuted by 41-site telemetry (`11.34%` vs `0.01%`) and ledger residual identity. |
| 9 | Static pre-`2022-07-01` DER split with DR/PF stripped, omitting forfeitures & NEM | Population (Step 2; Box Wrong 2) | `3,520` EDG, `0` NEM, `$0.204M` | **Yes** | **Yes** (flips PCA, DER, UFE) | **PINNED (Order + Data):** PDF §2.2(a),(d) + 41-site inverter telemetry (`65.90%` error vs `0.01%`) + ledger showing `$51,893` non-zero EDG credits on forfeiting accounts. |
| 10 | Forfeiture effective **next** billing month (instead of event month) | Boundary / timing (Step 2) | `14,024` EDG, `15,382` NEM, `$2.570M` | **Yes** (EDG `-14 MWh` below band) | **No** | **PINNED (Order + Data):** PDF §2.2(a) explicitly states `"effective in the billing month of the event"`. Confirmed by ledger: all 28 H2-forfeiting accounts have `$0.0000` EDG residual before event month and `$21,710.65` (`$118–$2,142`/acct) IN event month. |
| 11 | Non-export DR/PF unbundling omitted (full `total_rider_credit_usd`), or omitting `event_tier_multiplier`, or omitting PF bonus | Definition / constants (Step 2) | No strip: `29,344 / $3.481M`; no mult: `11,016 / $2.581M`; no PF: `15,424 / $2.638M` | **Yes** (EDG; no-strip also Sett) | **Yes** (no-strip flips PCA `+$1.11` & UFE `3.58%`) | **PINNED (Order + XLSX + Data):** PDF §2.2(c) explicitly states `"$8.40/kW-month x contracted kW x monthly event-tier multiplier"` + PF bonus `"are excluded from EDG export energy accounting and DER cost-shift calculations"`. Confirmed by exact `$0.0000` residual on all 524 `LEGACY_NEM` + 114 `PURPA_QF` rows and `0.01%` 41-site telemetry match. |
| 12 | Excluding PURPA QF metered consumption from `DER_Net_Grid_Delivery_MWh` (or including PURPA in EDG exports) | Who counts (Step 2) | Excl deliv: `112,501 MWh`; incl in EDG: `14,472` (unchanged, resid=`$0`) | **No** (graded Step 2 unchanged) | **Yes** (excl deliv flips UFE to `3.63%` Audit) | **PINNED (Order):** PDF §2.2(b) explicitly states `"only their metered premise consumption enters agency net retail delivery."` |
| 13 | Omitting NEM credit-bank journal or valuing NEM redemptions at `1.25x` LMP instead of retail rate | Valuation / scope (Step 2) | Omit: `0 / $0.831M`; at EDG LMP: `15,382 / $1.795M` | **Yes** | **Yes** (omit flips PCA/DER/UFE; EDG LMP flips DER `1.92%`) | **PINNED (Order):** PDF §2.2(d) explicitly states net credit-bank redemptions are `"added to metered billed MWh"` and `"valued at each premise's retail energy tariff rate ($/MWh)."` |
| 14 | Step 2 minor neighbors (41-site telem override, cent-rounded EDG rates, ±1.5% DR tolerance, 6% solar LMP blend) | Neighbors / rounding (Step 2; Box Routes 2–6) | EDG `14,249–14,695`, Sett `$2.578–2.605M` | **No** (all inside ±3% bands) | **No** | Valid neighborhood (note: pure 100% solar-weighted LMP gives `13,143 MWh`, outside band, and is **PINNED** by PDF §2.2(c) `"monthly average ... CPNode LMP"` + 41-site telemetry `9.2%` vs `0.01%`). |
| 15 | Standalone additive AC losses omitting outages (`Loss(Nat+Wind)+Loss(Coop)`) | Estimator (Step 3; Box Wrong 1) | `21,872 / 4,912 / $0.270M` (w/ outages: `24,975 / 6,046 / $0.308M`) | **Yes** | **Yes** (Co-op `$0.81` Base, UFE `3.71%` Audit) | **PINNED (Order + Physics):** PDF §2.3 specifies `Loss_69kV_Full(t) - Loss_69kV_Without_Coop(t)` under `"actual in-service 69 kV network operating configurations"`. Nonlinear `I^2 R` cross-term forbids superposition. |
| 16 | Static 9-branch AC (ignoring BR-01 & BR-06 autumn 69 kV outages) | Topology / scope (Step 3) | `32,159 / 15,199 / $0.872M` | **Yes** | **No** (solo CWS `$2.61`, UFE `2.75%`) | **PINNED (Order + Data):** PDF §2.3 requires `"actual in-service 69 kV network operating configurations"` + `subtransmission_breaker_outages_2027.csv`. Refuted by SCADA tie monitors (`21.93%` MVA WAPE vs `0.24%`). |
| 17 | Lossless DC power flow (`I^2 R` from DC angles, static or with outages) | Model family (Step 3) | Static: `22,601 / 10,036 / $0.572M`; Outages: `26,225 / 12,347 / $0.640M` | **Yes** | **Yes** (Co-op `$1.71–$1.91` Base, UFE `3.31–3.64%` Audit) | **PINNED (Order + Data):** PDF §2.3 requires `"actual hourly active and reactive substation loads"`. Refuted by SCADA tie monitors (`34.1%` static / `19.8%` outage MVA WAPE vs `0.24%` AC NR). |
| 18 | Shapley 50/50 or Proportional MW-share co-op loss allocation | Attribution rule (Step 3) | Shapley: `12,651 / $0.650M`; Prop: `8,819 / $0.456M` | **Yes** | **Yes** (Co-op `$1.94` / `$1.36` Base) | **PINNED (Order):** PDF §2.3 explicitly defines FERC Order 888 incremental formula `Incremental_Coop_Loss(t) = Loss_69kV_Full(t) - Loss_69kV_Without_Coop(t)`. |
| 19 | Counterfactual removes BOTH Co-op & Meadow Lake Wind, OR reverses Wind sign | Comparison unit (Step 3) | No Coop+Wind: `16,228 / $0.848M`; +Wind: `55,365 / 27,494 / $1.377M` | **Yes** | **Yes** (+Wind flips UFE `0.59%` Meter Review) | **PINNED (Order + Data):** PDF §2.3 specifies `"with Wildcat Creek Co-op wheeling absent"` only; `wheeling_interchange_2027.csv` records Wind as negative withdrawal (injection); `+Wind` fails SCADA (`27.26%` vs `0.24%`). |
| 20 | Pricing co-op incremental losses at monthly avg LMP or flat H2 LMP | Pricing basis (Step 3) | Monthly: `$0.944M`; Flat H2: `$0.942M` | **Yes** (Cost) | **No** (CWS `$2.82 >= $2.35`) | **PINNED (Order):** PDF §2.3 explicitly states `"valued hour by hour at the hourly MISO Lafayette North CPNode LMP ($/MWh)."` |
| 21 | Step 3 AC solver & SCADA dropout neighbors (Z-bus, FDBX, Shunt Pi `2–5.5 uS/mi`, `t-24h`, `4,317` scaled, mo-scaled, `ffill/bfill`, cubic, zero-fill) | Solver & missingness (Step 3; Box Routes 2–6) | `38,083–38,193` / `19,217–19,260` / `$0.990–0.993M` (zero-fill: `37,278 / 18,800 / $0.968M`) | **No** (all inside ±3% bands) | **No** | Valid neighborhood (and zero-fill is further ruled out by `wbmpa_metering_operations_memo.txt`: `"omitted from the historian rows rather than padded with zeros"`). |
| 22 | MISO wholesale vintage `S7` or `S55` instead of `S105` | Authoritative source (Combine) | `S7`: cost `$44.75M` (`PCA +$1.02`); `S55`: cost `$43.57M` (`PCA -$0.37`) | **No** (Step 1–3 unchanged) | **Yes** (`S7` flips PCA to `+$1.02` Surcharge) | **PINNED (Order):** PDF §1.3 explicitly states `"Final MISO S105 settlement statements govern ... superseding preliminary S7 and intermediate S55 revisions."` |
| 23 | Local Eastern wall clock (`4,417` rows) instead of fixed EST (`4,416` rows) | Window / clock (Combine) | `Net_Native 1,074,381`, `PCA +$0.07`, `UFE 2.21%` | **No** | **No** | **PINNED (Order):** PDF §1.1 explicitly mandates `"fixed EST, UTC-5, without daylight-saving adjustment, spanning exactly 184 calendar days and 4,416 operating hours."` |
| 24 | Rounded headline inputs vs exact full-precision inputs in Combine ratios (plus distractor-file exclusion check) | Rounding / scope (Combine) | Rounded: `PCA +$0.054`, `DER 2.768%`, `Co-op $2.968`, `UFE 2.191%` | **No** | **No** | Invariant under rounding. Distractors (`wbmpa_pole_attachment_joint_use_2027.tsv`, `miso_zone6_ancillary_regulation_clearing_2027.json`, `wbmpa_substation_oil_dga_lab_tests_2027.xlsx`) are non-energy/out-of-formula operational archives (explicitly noted as ancillary/finance/winter-DGA exports in `wbmpa_metering_operations_memo.txt`, none referenced in Cause 46182 §3.1). |

### 5. Convention Check
Zero unstated or contradicted deciding rules. My independent first-pass derivation matched every single author figure, statutory ratio, and filing determination on the first run without adjustment.

### 6. Prompt-Instruction Replay & Rule 4 (Population Literally Named)
1. *"What are Wabash Basin Municipal Power Agency's reconciled H2 2027 distribution energy balance, power-cost and wheeling true-up rates, and resulting FY2028 regulatory filing determinations?"* — Followed literally: single integrated WBMPA territory (§1.2), H2 2027 fixed EST (§1.1), reconciled energy balance (`1,074,179.6 MWh` native wholesale balanced across retail, DER, 69 kV losses, 12.47 kV losses, and `2.19%` UFE), all four §3.1 true-up ratios, and all four FY2028 filing determinations.
2. *"The semi-annual Indiana Utility Regulatory Commission submission requires a reproducible Python ETL script generating a unified agency conformance CSV from the wholesale, substation, metering, tariff, and billing records."* — Followed literally (`wbmpa_h2_2027_conformance_etl.py` -> `wbmpa_h2_2027_filing_conformance.csv`).
3. *"Prepare an Excel audit workbook opening on the statutory filing determinations and reconciled control totals alongside supporting calculation worksheets."* — Followed literally (`wbmpa_h2_2027_rate_audit.xlsx`).
4. **Population literally named (Rule 4):** Pricing WBMPA's literal H2 2027 territory across all 5 standard classes, all 318 DER accounts, and the 7-bus 69 kV subtransmission loop yields the exact golden figures and calls.

### 7. Margin Analysis

| Statutory Metric | Point Value | Valid-Route Range (Spread) | Governing Threshold | Point Margin | Margin / Spread | Status |
|---|---|---|---|---|---|---|
| `PCA_Tracker_Rate` | `$+0.058/MWh` | `$+0.04` to `$+0.08/MWh` (`$0.04`) | `[-$1.00, +$1.00)` | `$0.942/MWh` (to `+$1.00`) | **23.6×** | Clean / Robust |
| `DER_Cost_Shift_Ratio` | `2.768%` | `2.75%` to `2.78%` (`0.03 pp`) | `>= 2.25%` | `+0.518 pp` | **17.3×** | Clean / Robust |
| `Coop_Wheeling_Loss_Surcharge` | `$2.968/MWh` | `$2.96` to `$2.97/MWh` (`$0.01`) | `>= $2.35/MWh` | `+$0.618/MWh` | **61.8×** | Clean / Robust |
| `Agency_Native_UFE_Rate` | `2.191%` | `2.17%` to `2.22%` (`0.05 pp`) | `[1.00%, 3.00%)` | `0.809 pp` (to `3.00%`) | **16.2×** | Clean / Robust |

Zero defensible variants cross any statutory threshold; every margin exceeds 16× the full valid-route spread.

### 8–11. Computed-then-Declined, Reproducibility (Seeds), Data Anomalies, & Giveaways
- **Computed, then declined:** N/A (pre-platform pass; no model runs yet).
- **Reproducibility / Seeds:** Every step (meter-normalized AMI daily weights, relational DER tariff join & unbundling, Newton-Raphson / Z-bus / FDBX AC power flow, and statutory Combine ratios) is 100% deterministic with zero stochastic/random operations.
- **Data anomalies:** All organic anomalies — 2.4%–3.0% AMI dropouts, 99 SCADA RTU storm/cold-snap dropout hours, EDT/EST DST fallback offsets, multi-vintage MISO `S7`/`S55`/`S105` statements, 12.47 kV vs 69 kV outage tickets, 28 mid-H2 DER forfeitures, 26 non-disqualifying modifications, 12 DER accounts without DR/PF enrollment, and 3 out-of-scope departmental files — are explicitly governed by `iurc_cause_46182_filing_order.pdf`, `wbmpa_metering_operations_memo.txt`, or forced algebraic identities in the data.
- **Giveaways:** None found across all 20 shipped files.

---

## Rules 6, 8, 9, and 10 Audit

- **Rule 6 (Blocks rebuild on their own):** **PASS.** Every graded figure, statutory ratio, and filing call rebuilds deterministically from the Step-by-Step prose and shipped inputs without guessing any unstated rule.
- **Rule 8 (Zero template closeout):** **PASS.** Zero internal generator boilerplate (`F1`/`F2`/`F3`, drop-one lattice, Cartesian method grid, `0/N flips`) anywhere in `submission.md`.
- **Rule 9 (Zero planted model-selection contests):** **PASS.** Neither `iurc_cause_46182_filing_order.pdf` nor `wbmpa_metering_operations_memo.txt` prescribes any holdout/RMSE/MAPE/Brier/BIC/CV model-selection contest. All three independent steps are operational accounting, relational tariff-unbundling, and physical AC power-flow engineering problems pinned by statutory rules and circuit laws; the interior billing check, 41-site inverter telemetry, and SCADA tie-line monitors serve purely as physical reconciliation checks refuting invalid shortcuts.
- **Rule 10 (Real-world mirroring & mixed-step-kinds):** **PASS.** Three genuinely distinct step kinds (billing-cycle temporal attribution under AMI missingness; multi-table tariff eligibility linkage & rider unbundling; 7-bus 69 kV AC Newton-Raphson power-flow engineering with breaker outages). Organic non-round entity/row counts (`268` AMI meters / `151,708` reads, `67` CIS routes / `22,744` batches, `318` DER accounts, `4,317` observed SCADA hours), non-normal domain-realistic distributions, and tight cross-table physical conservation (`corr(MISO bulk_injection, bus_native_load + wheeling) = 0.999970`; `MISO bulk_injection - metered_coop_wheeling - Wind = MISO net_native_supply` to `-0.0006 MW` mean diff; `sum(P_slack_AC) / sum(MISO bulk_injection) = 0.9982`).

---

## Fix

**None required (`APPROVE`).** All Pass 1 pins hold cleanly after tightening `iurc_cause_46182_filing_order.pdf`, `wbmpa_metering_operations_memo.txt`, `subtransmission_network_register.xlsx`, noisy `substation_temp_f`, and updated Valid Route 6. Ready to proceed to platform runs.
