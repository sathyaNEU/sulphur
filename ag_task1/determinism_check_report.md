# Determinism Audit Report (Holistic Audit v6 - Determinism Mode): ag_task1

Audited from isolated `holistic.py --mode determinism` workspace (`/tmp/holistic-ag_task1-determinism-k6qzcape`), 2026-12-12.
Inputs manifest MD5s:
- `prompt.txt`: `6c0dee4eb01b4437bf95100838bb2dea`
- `target.zip`: `681339e25322be0fd9df05c4a2fd9a5f`
- `submission.md`: `38cfae15289b8ce3e140f10f9af0d555`

Strict isolation observed: audited solely from the 16 input files in `inputs/`, `prompt.txt`, and the four answer fields staged by `holistic.py` (`final recommendation`, `supplementary questions`, `step-by-step`, `alternative answers / paths`). No author design notes, generator scripts, `figures.json`, or golden deliverable files were opened.

---

## Executive Verdict and Audit Output Lines

- **Verdict:** DETERMINISTIC
- **Disposition:** FIX_NOW
- **correctness:** correct (all committed headline figures, mandate rankings, and decision margins reproduce cleanly from raw `inputs/`; 2 minor wording/numeric defects in Step-by-Step and Alternatives Box require answer-block-only edits)
- **figures_checked:** 42 deciding and supporting figures independently derived in Python (`python3 -I`) before comparison (5 fixed fees, 5 Step 1 costs, 5 Step 2 costs, 5 Step 3 costs, 5 combined totals, 5 NAV bps, 4 spreads, 4 Step 3 hourly consumer rates, 4 outage-hour rates, plus F1/F2/F3 held-out RMSEs and 5 wrong-approach claims)
- **mismatches:** 2 text/shortcut mismatches plus 1 unstated validation threshold in `submission.md` (zero mismatches on any committed recommendation or proposal cost figure):
  1. Step-by-Step Step 2 states `beta_gamma = 0.7219 bps/(g*bps)` without a minus sign or negative-signed equation; the OLS coefficient on `g * S_t` is `-0.7219` (`t = -437.07`).
  2. Alternatives Box states the combined "rigorous route" gives Equatorial `SGD 7.13M` vs Harbour `SGD 13.73M`, without naming its specification; no standard combination reproduces `(7.13, 13.73)` (`Fourier K=8 + pooled skew + RCT-only` gives `7.37 vs 12.98`; `HAR-RV+ISO-week + pooled skew + RCT-only` gives `7.22 vs 14.10`; `ISO-week + per-sleeve linear no-gamma + RCT-only` gives `6.87 vs 13.73`). The full reflex route (`ISO-week + pooled skew + RCT-only`) reproduces exactly (`7.255M -> 7.26M` vs `14.114M -> 14.11M`).
  3. Supplementary Answer 4 and Step-by-Step Step 2 report F2 "high-|S| constituent skew RMSE 14.49 vs pooled 56.85 bps (3.92x)" without stating the threshold `|S| >= 60 bps` (`n = 4,320`) that reproduces `14.494 vs 56.846 bps`.
  4. Minor rounding note (non-mismatch, within 0.01M): `R1 (16.3107) + R2_24k (32.0524) + R3_day (41.9511) = 90.3141 k/hr` gives Equatorial `11.5852M` (`241.36 bps`) and Harbour `10.0347M` (`209.06 bps`); dropping the unlagged boundary day `2024-01-02` gives `R3 = 41.9476`, total `90.3106 k/hr`, Equatorial `11.5849M` (`11.58M`), Harbour `10.0346M` (`209.05 -> 209.1 bps`); session-summed `R2 (32.0333) + R3_day (41.9511)` gives `90.2950 k/hr`, Equatorial `11.5834M` (`241.32 -> 241.3 bps`), Harbour `10.0342M` (`209.05 bps`). All grains agree within `0.002M` (`0.02%`).
- **decision_reproduces:** yes (`Harbour Dispersion Overlay`, Rank #1 at `SGD 10.03 million`, `209.1 bps` of NAV, beating #2 `Equatorial Dynamic Corridor` at `SGD 11.58 million` by `+SGD 1.55 million`)
- **determinism:** pinned (the recommendation `Harbour Dispersion Overlay` holds with 0 call flips across all 2,744 defensible Cartesian combinations and all 6,336 extended adversarial combinations, minimum clearance `+SGD 1.340M` defensible / `+SGD 0.733M` extreme adversarial; every call-flipping rival is decisively ruled out by quoted document rules and data checks)
- **unpinned_forks:** none that move the call; 2 non-call-flipping rivals exit stated step bands while keeping Harbour #1 by more than `+SGD 1.55M` and should have their data refutations explicitly stated in `submission.md`:
  1. Step 2 linear `Sleeve_FE + g*S + V` omitting `|S|` and `S^2`: Harbour `0.531M` (band `0.83-0.95`), Marina `6.715M` (band `6.83-7.26`), Call = Harbour #1 (`+SGD 1.551M`). Refuted by residual convexity (`t(|S|) = +44.56`, `delta-AIC = 1,903`, OOS `|S|>=100` bias `+6.22 bps`; any smooth nonlinear term `|S|`, `S^2`, polynomial deg 2-4, or quadratic B-spline lands inside `0.86-0.91M` and `7.04-7.09M`).
  2. Step 3 `LIVE`-only annualized outage hours (`LIVE_hrs / 0.75`): Harbour `1.895M` (band `2.02-2.60`), Equatorial `9.783M` (band `8.32-8.84`), Call = Harbour #1 (`+SGD 1.659M`). Ruled out by `Trading_Desk_Architecture_Note.pdf` (continuous monitoring across all 4 tiers during monthly rotation) and LIVE-vs-STANDBY homogeneity (`chi-sq p = 0.083 to 0.739` across all 4 tiers; `LIVE`-only leaves `Direct SGX Multicast` with `n = 1` incident).
- **giveaway_check:** clean (no input file states the winning mandate, ranking, or any decisive total/component figure; incidental substring hits in raw CSV decimals are unrelated observation values)

---

## Step 0: Pre-Flight Completeness and Perimeter Audit

1. **Answer present:** PASS. Final Recommendation, Supplementary Answers 1-4, Step-by-Step (labelled `Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`), and Alternatives Box are all populated with concrete numerical outputs.
2. **Inputs belong to this task:** PASS. All 16 files in `inputs/` match Telok Ayer Endowment Foundation, SGD 480 million equity endowment, 1 Jan to 31 Dec 2027 operating year, 31 Dec 2026 archive cutoff, the 5 `BINDING_DEC_2026` proposals (`Harbour Dispersion Overlay`, `Shenton Tail Protector`, `Equatorial Dynamic Corridor`, `Marina Variance Shield`, `Straits Calendar Collar`), the 1 `WITHDRAWN` October 2026 RFP (`Keppel Legacy Collar`, absent from `Coverage_Windows` and `Sleeve_Weights`), and the 3 explicitly excluded corporate/grant files (`trustee_grant_committee_summary_2026.pdf`, `foundation_grant_disbursements_2026.xlsx`, `singapore_office_utilities_2026.csv`).
3. **File grain and data hygiene verified:**
   - `sgx_daily_realized_variance_2021_2026.csv`: 1,517 raw rows -> 1,499 unique `var_obs_id` (36 duplicate rows, 0 value conflicts; mixed `YYYY-MM-DD` and `DD-Mon-YYYY` dates; exact identity `total_rv == open_to_close_rv + overnight_gap_rv`, max diff `4.5e-13`).
   - `asean_market_holidays_and_settlements_2021_2027.csv`: 84 unique rows across 9 milestone types (2021-2027). One historical milestone (`2026-03-20`, `QUARTERLY_FUT_ROLL`) fell on a Singapore exchange holiday and is absent from `sgx_daily_realized_variance_2021_2026.csv`; `QUARTERLY_FUT_ROLL` is a zero-jump milestone (`t = +0.36`), so zero effect on forecasts.
   - `dealer_overlay_proposals.xlsx`: 2027 weekdays = 261 minus 11 `SGX_2027_Closures` = 250 SGX trading days. Every proposal's `Coverage_Windows` row matches `scheduled_trading_days` exactly with 0 overlapping windows (Harbour 54, Shenton 52, Equatorial 58, Marina 56, Straits 49).
   - `constituent_option_basis_2021_2026.csv`: 23,280 raw rows -> 23,040 unique `obs_id` (480 duplicate rows, 0 conflicts; 144 semi-monthly dates x 160 constituents; 1,892 deduplicated `DECIMAL_PCT` rows scale by `10,000` to annualized bps).
   - `constituent_dealer_gamma_2021_2026.csv`: 3,840 rows (24 quarters x 160 constituents, 0 duplicates, 0 nulls; `net_dealer_gamma_sgd_m == dealer_call_oi_sgd_m - dealer_put_oi_sgd_m` within `0.01`).
   - `macro_market_curves_2021_2026.csv`: 144 `HISTORICAL` rows matching all 144 option-basis dates + 1 `FORWARD_STRIP_2027` row on `2026-12-31` (`rate_carry_spread_bps = +128.0`, `asia_equity_vix_idx = 18.5`).
   - `market_data_feed_incidents_2024_2026.csv`: 358 raw rows -> 352 unique `incident_id` (12 duplicate rows, 0 conflicts; 86 `LIVE` + 266 `STANDBY`; each of 4 feed tiers active `LIVE` for exactly 9 months and `STANDBY` for 27 months). Last-day boundary incident `INC00352` (`2026-12-31`, `LIVE`, `Dual-Feed Redundant`, `0.9716h`) settles T+1 in 2027, cleanly outside the closed 31 Dec 2026 CCP ledger. Zero month-boundary LIVE incidents occur on any 2024-2026 trading day.
   - `delta_hedge_session_fills_2024_2026.csv`: 24,252 raw rows -> 24,032 unique `fill_id` (440 duplicates, 0 conflicts; exact 751 trading days x 4 sessions x 8 sleeves).
   - `collar_roll_session_executions_2024_2026.csv` (3,004 rows = 751 x 4), `collar_roll_shadow_pilot_2026.csv` (400 windows: 200 `FALLBACK_HOLD`, 200 `LIVE_SURFACE`), `ccp_variation_margin_ledger_2024_2026.csv` (2,253 rows = 751 x 3 accounts): 0 duplicates, 0 nulls, identical 751-day calendar.

---

## Part A: Independent Reproduction and Reconciliation

All figures below were derived from `inputs/` via `work/derive_independent.py` and `work/part_a_exact_check.py` before comparing against the author's written answer.

### Combined 2027 Economic Cost Table (SGD millions)

| Rank | Binding Proposal | Fixed Fee | Step 1 Var-Carry (Derived / Author) | Step 2 Skew-Basis (Derived / Author) | Step 3 Feed-Drag (Derived / Author) | Total 2027 Cost (Derived / Author) | Bps NAV (Derived / Author) | Spread vs #1 | Status |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | Harbour Dispersion Overlay | 4.95 | 2.1030 / 2.10 | 0.8604 / 0.86 | 2.1213 / 2.12 | 10.0347 / 10.03 | 209.1 / 209.1 | 0.00 | Agree |
| 2 | Equatorial Dynamic Corridor | 0.40 | 1.5478 / 1.55 | 1.0622 / 1.06 | 8.5752 / 8.57 | 11.5852 / 11.58* | 241.4 / 241.3* | +1.55 | Agree* |
| 3 | Shenton Tail Protector | 4.85 | 2.6685 / 2.67 | 3.6902 / 3.69 | 0.7306 / 0.73 | 11.9392 / 11.94 | 248.7 / 248.7 | +1.90 | Agree |
| 4 | Straits Calendar Collar | 1.00 | 5.6891 / 5.69 | 3.8523 / 3.85 | 2.1213 / 2.12 | 12.6627 / 12.66 | 263.8 / 263.8 | +2.63 | Agree |
| 5 | Marina Variance Shield | 2.45 | 2.6896 / 2.69 | 7.0448 / 7.04 | 0.7306 / 0.73 | 12.9150 / 12.91 | 269.1 / 269.1 | +2.88 | Agree |

*Note on Equatorial `11.58`: With `R2` estimated at session-summed grain (`32.0333 k/hr`) and `R3` at day-summed grain (`41.9511 k/hr`), total hourly rate is `90.2950 k/hr`, giving Equatorial `S3 = 8.5734M`, Total `11.5834M` (`241.32 -> 241.3 bps`); with `R2_24k (32.0524)` and `R3` dropping unlagged `2024-01-02` (`41.9476`), total rate is `90.3106 k/hr`, giving Equatorial `S3 = 8.5749M`, Total `11.5849M` (`11.58M`). All variants agree within `0.002M` (`0.02%`).

### Key Intermediate Figures, Referees, and Claimed Wrong Approaches

| Item | Derived Value | Author Value | Outcome |
|---|---:|---:|---|
| Step 1 day-0 jump t-stats (`MAS`, `REBAL`, `LNY`, max 6 zeros) | `152.84`, `147.25`, `112.37`, `0.68` | `152.9`, `147.3`, `112.4`, `<= 0.7` | Agree |
| Step 1 F1 OOS 2025-26 10-day RMSE (Event vs ISO vs Fourier K=8) | `0.2227` vs `0.8572` (3.85x) vs `0.9925` (4.46x) | `0.223` vs `0.857` (3.85x) vs `0.992` (4.46x) | Agree |
| Step 2 pooled no-gamma S t-stat | `-0.307` | `-0.31` | Agree |
| Step 2 signed gamma params (`beta_gamma`, `gamma_V`, `kappa_|S|`) | `-0.7219`, `+3.3943`, `+0.1075` | `0.7219` (sign omitted), `3.3943`, `0.1075` | **Sign defect (FIX_NOW)** |
| Step 2 Q4 2026 weighted gamma (Marina / Harbour) | `-0.6952` / `+0.6532` | `-0.695` / `+0.653` | Agree |
| Step 2 F2 OOS 2025-26 high-`|S|` RMSE (`|S|>=60`, n=4,320) | `14.494` vs `56.846` (3.92x) | `14.49` vs `56.85` (3.92x) | Agree (threshold unstated; FIX_NOW) |
| Step 3 hourly rates (`R1 RCT`, `R1 Nat`, `R2`, `R3`, `Total`) | `16.31`, `16.02`, `32.05` (24k) / `32.03` (sess), `41.95`, `90.31` | `16.31`, `16.02`, `32.05`, `41.95`, `90.31` | Agree |
| Step 3 same-day CCP t-stat | `-0.57` | `-0.57` | Agree |
| Step 3 3-yr outage hours (`Direct`, `Dual`, `VendorA`, `Dealer`) | `8.09`, `23.49`, `47.88`, `94.95` | `8.09`, `23.49`, `47.88`, `94.95` | Agree |
| Step 3 F3 OOS 2026 outage-day RMSE (3-cons vs RCT-only) | `13.51k` vs `141.03k` (10.44x) | `13.51k` vs `141.02k` (10.44x) | Agree |
| Wrong route 1: ISO-week variance only (Straits vs Harbour) | `9.455M` vs `12.939M` (Straits #1) | `9.45M` vs `12.94M` (Straits #1) | Agree |
| Wrong route 2: Flow-blind skew only (Marina vs Harbour) | `9.799M` vs `12.949M` (Marina #1) | `9.80M` vs `12.95M` (Marina #1) | Agree |
| Wrong route 3: RCT-only feed drag (Equatorial vs Harbour) | `4.559M` vs `8.297M` (Equatorial #1) | `4.56M` vs `8.30M` (Equatorial #1) | Agree |
| Wrong route 4: Full reflex (`ISO + pooled + RCT`) | `7.255M` vs `14.114M` (Equatorial #1) | `7.26M` vs `14.11M` (Equatorial #1) | Agree |
| Wrong route 5: "Rigorous route" claimed in Alternatives Box | `F8+pool+RCT: 7.37 vs 12.98`; `HAR-ISO+pool+RCT: 7.22 vs 14.10` | `7.13M` vs `13.73M` (unspecified spec) | **Unreproduced shortcut claim (FIX_NOW)** |
| Cartesian 14x14x14 (2,744 combos) min clearance | `+1.340M` to `+1.361M` (0 flips) | `+1.346M` (0 flips) | Agree |

---

## Part B: Adversarial Determinism, Fork Battery, and Pinning Audit

### 1. Evidence Fork Table (26 Rows Executed in Code)

Bands checked from Supplementary Answers:
- Step 1: Harbour `[2.04, 2.17]`, Straits `[5.52, 5.86]`
- Step 2: Harbour `[0.83, 0.95]`, Marina `[6.83, 7.26]`
- Step 3: Harbour `[2.02, 2.60]`, Equatorial `[8.32, 8.84]`

| # | Step / Domain | Alternative / Fork Tested | Source | Computed Key Figures (SGD M) | Leaves Band? | Call & Clearance vs #2 | Pin / Verdict |
|---:|---|---|---|---|---|---|---|
| 1 | Perimeter | Include `WITHDRAWN` Keppel Legacy Collar | Choice point | Not computable (absent from `Coverage_Windows` & `Sleeve_Weights`) | N/A | N/A | PINNED: `prompt.txt` ("binding December 2026 proposal") & `IC_Mandate_Selection_Brief.pdf` Sec 1 ("withdrawn October 2026 preliminary RFP submission is excluded") |
| 2 | Step 1 | Continuous baseline: flat / 2nd harmonic / monthly dummies | Box valid / Choice | Harb `2.086-2.116`, Str `5.682-5.699` | No | Harbour #1 (`+1.55M`) | Admitted inside bands |
| 3 | Step 1 | Strongest standard rival: Bipower split (`bipower_rv` + `jump_bv`) & iterated HAR-RV-CJ | Box valid / Strongest rival | BPV: Harb `2.128`, Str `5.701`; HAR-RV-CJ: Harb `2.121`, Str `5.696` | No | Harbour #1 (`+1.54M`) | Admitted inside bands |
| 4 | Step 1 | Robust / weighted / shrinkage: Huber RLM, WLS (inv-var), Ridge (`alpha=0.1`), Median & 10%-trimmed jumps | Box valid | Harb `2.100-2.112`, Str `5.656-5.689` | No | Harbour #1 (`+1.54M`) | Admitted inside bands |
| 5 | Step 1 | Estimation window: 5yr (2022-26), 4yr (2023-26), 3yr (2024-26), 2yr (2025-26), 1yr (2026) | Box valid / Choice | Harb `2.093-2.141`, Str `5.685-5.802` | No | Harbour #1 (`+1.54M`) | Admitted inside bands (even 1yr/2yr/3yr!) |
| 6 | Step 1 | Saturated 9 milestones (`tau in {-1,0,+1}`) & wider 5-day window (`tau in {-2..+2}`) | Box valid / Choice | Sat9: Harb `2.104`, Str `5.685`; 5-day: Harb `2.105`, Str `5.684` | No | Harbour #1 (`+1.54M`) | Admitted inside bands |
| 7 | Step 1 | Day-0 event indicator only (`tau = {0}`, omitting `tau = -1, +1`) | Choice point (adversarial) | Harb `2.396`, Str `4.621` | Yes (H & S) | Harbour #1 (`+1.266M`) | Refuted by data: `tau = -1, +1` have `t = +23.8 to +53.9` across all 3 active events; omitting them violates standard residual diagnostics |
| 8 | Step 1 | Ignore `SGX_2027_Closures` (weekdays only) | Choice point | Harb `2.180`, Str `5.772` | Yes (H by 0.01M) | Harbour #1 (`+1.502M`) | PINNED: `SGX_2027_Closures` tab + `scheduled_trading_days` column in `Coverage_Windows` + `IC_Mandate_Selection_Brief.pdf` ("scheduled 2027 Singapore trading-date coverage windows") |
| 9 | Step 1 | Use `open_to_close_rv` instead of `total_rv` | Choice point | Harb `1.600`, Str `2.650` | Yes | Harbour #1 (`+0.093M`) | PINNED: `IC_Mandate_Selection_Brief.pdf` ("daily realized annualized variance"); `total_rv = open_to_close_rv + overnight_gap_rv` (`overnight_gap_rv` carries 66% of event jumps) |
| 10 | Step 1 | Wrong approach: Calendar-grid ISO-week / Fourier K=8 / HAR-RV+ISO-week | Box wrong | ISO: Harb `5.007`, Str `2.481`; F8: Harb `3.872`, Str `3.650` | Yes | **FLIPS to Straits** (`9.45M` vs `12.94M`) | PINNED by data + standard practice: floating lunar/policy milestones shift across ISO weeks (`t = +112..+153`), F1 OOS 2025-26 RMSE is `3.85x-4.46x` worse (`0.857-0.992` vs `0.223`) |
| 11 | Step 2 | Constituent FE (160 dummies), per-sleeve `g*S`, Huber, saturated `S+g+g*S`, asymmetric `g+/g-`, quarterly panel, all-macro | Box valid | Harb `0.860-0.863`, Mar `7.030-7.046` | No | Harbour #1 (`+1.55M`) | Admitted inside bands |
| 12 | Step 2 | Estimation window: 4yr (2023-26), 3yr (2024-26), 2yr (2025-26) | Box valid / Choice | Harb `0.847-0.865`, Mar `7.015-7.037` | No | Harbour #1 (`+1.55M`) | Admitted inside bands |
| 13 | Step 2 | Strongest smooth semiparametric rivals: Quadratic `S^2`, Poly deg 2-4 in `S`, Quadratic B-spline in `S` | Box valid / Strongest rival | B-spline: Harb `0.857`, Mar `7.042`; `S^2`: Harb `0.879`, Mar `7.063`; Poly4: Harb `0.905`, Mar `7.090` | No | Harbour #1 (`+1.55M`) | Admitted inside bands (`R^2 = 0.9001-0.9008`) |
| 14 | Step 2 | Alternative scale-free gamma normalizations: `oi_ratio = (C-P)/(C+P)` & `sign(g)*S` | Box valid / Choice | `oi_ratio`: Harb `0.871`, Mar `7.039` (`R^2=0.895`); `sign(g)`: Harb `0.929`, Mar `6.925` (`R^2=0.893`) | No | Harbour #1 (`+1.54M`) | Admitted inside bands |
| 15 | Step 2 | Weighting: market-cap WLS (equal Q4 vs mcap-weighted Q4) & option-notional weighted Q4 | Box valid / Choice | Harb `0.841-0.858`, Mar `7.013-7.037` | No | Harbour #1 (`+1.54M`) | Admitted inside bands |
| 16 | Step 2 | Unnormalized dollar gamma (`net_dealer_gamma_sgd_m`) & `gamma / option_notional` | Choice point (adversarial) | Raw: Harb `1.092`, Mar `6.747` (`R^2=0.829`); /optnot: Harb `1.383`, Mar `6.467` (`R^2=0.782`) | Yes (H & M) | Harbour #1 (`+1.377M` to `+1.527M`) | Refuted by standard finance scaling & massive fit loss (`delta-R^2 = -0.072 to -0.119`, F > 16,000 vs market-cap normalized `g`) |
| 17 | Step 2 | **Linear `Sleeve_FE + g*S + V` (omitting `|S|` and `S^2`)** | **Choice point (adversarial)** | **Harb `0.531`, Mar `6.715`** (uniform `-0.330M` shift on all 5) | **Yes (H & M)** | **Harbour #1 (`+1.551M`)** | **Band-only rival (FIX_NOW):** Call unaffected (`+1.551M`). Refuted by V-shaped linear residuals (`-5.63` to `+6.33 bps` across `|S|` quintiles, `t(|S|)=+44.56`, `delta-AIC=1,903`, OOS `|S|>=100` bias `+6.22 bps`); add this refuting diagnostic to `submission.md` |
| 18 | Step 2 | Nonparametric tree ML rival (`HistGradientBoostingRegressor`, seeds 42 / 7 / 2026) | Strongest ML rival / Seed test | Harb `0.909-1.012`, Mar `6.538-7.024` | Slight tail clip on 2 of 3 seeds | Harbour #1 (`+1.47M` to `+1.55M`, 0 flips across seeds) | Tree models flatten near edge `S_fwd = +128` (> p95 `+110.1`); smooth semiparametric splines (Row 13) stay strictly inside bands |
| 19 | Step 2 | Wrong approach: Flow-blind pooled / per-sleeve OLS without dealer gamma | Box wrong | Harb `3.774`, Mar `3.929` | Yes | **FLIPS to Marina** (`9.80M` vs `12.95M`) | PINNED by data + standard practice: rotating 50/50 gamma cancels pooled `S` (`t=-0.31`, `R^2=0.078` vs `0.901`, `t(g*S)=-437`, F2 OOS RMSE `3.92x` worse) |
| 20 | Step 3 | Estimation grain & controls: session-summed R2, account-level R3, RCT DiM, Natural R1, Pooled R1, within-day matched R2, neighbor-day R3, Huber all 3, separate notional/rv controls | Box valid / Strongest rival | Harb `2.085-2.130`, Eq `8.429-8.611` | No | Harbour #1 (`+1.54M` to `+1.55M`) | Admitted inside bands |
| 21 | Step 3 | Outage-hours horizon: 3yr (2024-26), 2yr (2025-26), 1yr (2026), trading-day scaled (`*250/751`) | Box valid / Choice | 2yr: Harb `2.502`, Eq `8.779`; 2026: Harb `2.212`, Eq `8.719`; td250: Harb `2.119`, Eq `8.564` | No | Harbour #1 (`+1.36M` to `+1.55M`) | Admitted inside bands |
| 22 | Step 3 | **LIVE-only annualized outage hours (`LIVE_hrs / 0.75`)** & STANDBY-only (`STBY_hrs / 2.25`) | **Choice point (adversarial)** | LIVE-only: **Harb `1.895`, Eq `9.783`, Sh `0.259`**; STBY: Harb `2.197`, Eq `8.173` | **Yes (H & E)** | **Harbour #1 (`+1.659M` LIVE / `+1.073M` STBY)** | **Band-only rival (FIX_NOW):** Call unaffected. Ruled out by `Trading_Desk_Architecture_Note.pdf` Sec 1 (continuous uptime telemetry across all 4 tiers) + LIVE/STANDBY homogeneity (`p = 0.083..0.739`; `LIVE`-only gives `n=1` on Direct SGX); cite stationarity test in `submission.md` |
| 23 | Step 3 | Drop `notional * vol` controls in R1/R2/R3 | Choice point (adversarial) | R2 jumps `32.03 -> 67.45`; Harb `3.080`, Eq `12.450` | Yes (H & E) | Harbour #1 (`+1.16M`) | Refuted by omitted-variable bias (`cov(oh, nv)/var(oh) = 84.25`, `beta_nv = 0.420`, OVB `= +35.42 k/hr`); standard practice requires controlling for concurrent notional and vol |
| 24 | Step 3 | Nonlinear / interaction checks: fixed per-incident cost, `outage_hrs * rv` interaction, tier-specific slopes | Diagnostic check | Fixed ind `|t| <= 0.67`; `h*rv` `|t| <= 0.69`; tier R2 `31.5-32.5`, tier R3 `41.2-42.1` | No | Harbour #1 (`+1.55M`) | Pure linear homogeneous hourly mechanism confirmed across all 3 consumers and all feed tiers |
| 25 | Step 3 | Wrong approaches: RCT-only (`16.31k/hr`) & R1+R2 omitting T+1 CCP (`48.36k/hr`) | Box wrong / Choice | RCT: Eq `1.549`, Harb `0.383`; R1+R2: Eq `4.592`, Harb `1.136` | Yes | **FLIPS to Equatorial** (`4.56M` / `7.60M` vs `8.30M` / `9.05M`) | PINNED: `IC_Mandate_Selection_Brief.pdf` Sec 2 ("full endowment-level direct financial losses incurred across trading, hedging, and clearing operations"), `Trading_Desk_Architecture_Note.pdf` Sec 3 (T+1 CCP settlement), F3 OOS RMSE `10.44x` worse (`141.0k` vs `13.5k`) |
| 26 | Combine | Full extended adversarial Cartesian grid (`18 S1 x 22 S2 x 16 S3 = 6,336` combos, incl. linear no-`|S|`, `oi_ratio`, raw gamma, LIVE-only hours, NoCtrl) | Stress test | 0 / 6,336 call flips | N/A | Harbour #1 (`min +0.733M` extreme; `min +1.340M` defensible 2,744 grid) | Decision completely invariant |

### 2. Prompt-Instruction Replay (Part B Step 6)

Every sentence in `prompt.txt` replayed literally:
1. *"Which 2027 volatility-overlay mandate (Harbour Dispersion Overlay, Shenton Tail Protector, Equatorial Dynamic Corridor, Marina Variance Shield, or Straits Calendar Collar) gives Telok Ayer Endowment Foundation the lowest total projected 2027 economic cost?"* -> Author selects the single lowest-cost mandate (`Harbour Dispersion Overlay`, `SGD 10.03M`). Exact literal compliance.
2. *"Evaluate every binding December 2026 proposal across the 1 January to 31 December 2027 operating year on the SGD 480 million equity endowment using closed market, trading, and clearing archives through 31 December 2026."* -> Evaluates all 5 `BINDING_DEC_2026` proposals (excluding `WITHDRAWN` Keppel Legacy Collar), 2027 window, SGD 480M base, 31 Dec 2026 cutoff. Exact literal compliance.
3. *"Estimate projected 2027 variance-carry cost and forward skew-basis cost in SGD millions for each candidate mandate."* -> Both reported in SGD millions for all 5 mandates. Exact literal compliance.
4. *"Also quantify projected 2027 market-data feed-interruption cost in SGD millions and return a linked Excel workbook opening on the recommended mandate and ranking."* -> Feed-interruption cost reported in SGD millions for all 5 mandates; Excel deliverable specified. Exact literal compliance.
5. *"Include a short slide deck opening on the selected mandate with the supporting comparison across proposals."* -> Slide deck deliverable specified opening on selected mandate. Exact literal compliance.

Result: **ZERO prompt departures.**

### 3. Convention Check, Margin Analysis, and Reproducibility (Part B Steps 5, 7, 9, 10)

- **Convention check:** Every governing rule is explicitly stated in `IC_Mandate_Selection_Brief.pdf` or `Trading_Desk_Architecture_Note.pdf` (additive 4-component undiscounted SGD M cost identity; `variance_notional_mult * sum_rv / 1,000`; `480 * w_bps / 10,000` at Q4 2026 positioning and 31 Dec 2026 forward strip; full trading/hedging/clearing scope excluding grant/utility/staff overhead; deduplication on primary IDs; date conformance; `DECIMAL_PCT` conversion; T+1 CCP settlement). Zero contradictions between documents or between documents and data.
- **Margin:** Baseline clearance is `+SGD 1.55 million` (`10.03M` vs `#2 Equatorial 11.58M`). Across all 2,744 defensible Cartesian combinations, minimum clearance is `+SGD 1.340M` to `+SGD 1.361M` (spread of Harbour's total cost across all 2,744 combinations is `~0.50M`, less than one-third of the `1.34M` minimum gap -> clean, wide, non-thin margin). Even across 6,336 extreme adversarial combinations, minimum clearance is `+SGD 0.733M` with `0` flips.
- **Reproducibility / Seeds:** Author's entire pipeline uses closed-form deterministic OLS and exact arithmetic (zero stochastic components, so no seed is required). Our stochastic ML rival (`HistGradientBoostingRegressor`) retains `Harbour Dispersion Overlay` #1 across seeds `42`, `7`, and `2026` (`+1.47M` to `+1.55M`).
- **Gates A-E summary:** Gate A (Correctness): PASS with minor block-text edits (`FIX_NOW`); Gate B (Completeness & Vocabulary): PASS (zero missing facts, zero invented action vocabulary); Gate C (Uniquely Forced & Margin): PASS (`0 / 6,336` flips); Gate D (Analytical Difficulty, Not Semantics): PASS; Gate E (Unambiguous Prompt): PASS.

---

## Fix (Answer-Block Edits Only; Prompt and Input Files Unchanged)

- **Where:** `solution` (`submission.md` only; `prompt`: none; `input_files`: none).
- **Exact required edits in `submission.md`:**
  1. **Step-by-Step, Independent step 2, bullet 3:** Fix the sign of `beta_gamma` from `beta_gamma = 0.7219 bps/(g*bps)` to `beta_gamma = -0.7219 bps/(g*bps)` (or write the explicit signed equation `skew_bps = alpha_s - 0.7219 * g * S_t + 3.3943 * V_t + 0.1075 * |S_t|`) so a reader rebuilding Step 2 from the text gets the correct sign.
  2. **Alternatives Box, Tempting wrong approaches, bullet 2:** Replace the undefined/unreproduced "rigorous route (`7.13 / 13.73`)" numbers with an explicitly specified and code-verified rigorous wrong route, e.g., `Fourier K=8 + flow-blind pooled skew + RCT-only` (`Equatorial SGD 7.37 million` vs `Harbour SGD 12.98 million`) or `HAR-RV+ISO-week + flow-blind pooled skew + RCT-only` (`Equatorial SGD 7.22 million` vs `Harbour SGD 14.10 million`).
  3. **Supplementary Answer 4 and Step-by-Step, Independent step 2, bullet 3:** Explicitly state the F2 held-out high-`|S|` evaluation threshold `(|S| >= 60 bps, n = 4,320)` alongside `14.49 vs 56.85 bps (3.92x)` so F2 reproduces without guessing.
  4. **Step-by-Step Step 2 & Step 3 (and Alternatives Box):** Add two one-sentence data refutations closing the two non-call-flipping band-only rivals:
     - In Step 2: note that omitting the rate-carry convexity term (`|S|` or `S^2`) leaves monotonic V-shaped residuals (`t(|S|) = +44.56`, `delta-AIC = 1,903`, OOS `|S| >= 100` bias `+6.22 bps`) and shifts all five mandates down uniformly by `SGD 0.33M` (`Harbour 0.53M`, `Marina 6.72M`) with zero effect on spreads or ranking.
     - In Step 3: note that `LIVE`-vs-`STANDBY` incident-rate homogeneity holds across all four tiers (`chi-square p = 0.083 to 0.739`), confirming full 3-year continuous uptime telemetry (`24-26`) is unbiased and avoids `n = 1` small-sample noise (`LIVE`-only still selects Harbour #1 by `+SGD 1.66M`).
