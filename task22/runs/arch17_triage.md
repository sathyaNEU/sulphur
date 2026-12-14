# Run triage, task22 (Architecture 17), 2026-12-14
**Verdict:** REDESIGN
**Scores:** run 1 100.0 (exact on shipped submission.md / effort.json / figures.json bands; 75.0 only under pre-FIX_NOW tight Step 2 bands), run 2 omitted (single-response mode), average 100.0, strongest run 100.0; counterfactual 100.0, run 2 omitted, average 100.0
**Spread:** run 1 lost 0 results to 0 deep classes, run 2 omitted; concentrated on none (0 of 3 hard steps held; all 6 component figures and the exact call HOLD_BASELINE landed cleanly); hard steps missed: run 1 0 of 3, run 2 omitted of 3 (catches: 0); shape: single-response mode (run 1 unearned 0.0, earned 100.0, same criteria failed n/a)

## Loss map

Single-response mode applies: `task22/runs/arch17_run1.md` (37 minutes, 170 resources, seed 22171) is saved verbatim and no Response 2 was produced. All golden targets, bands, and standard errors come from `task22/generator/figures.json`, `task22/generator/effort.json`, `task22/submission.md`, and `task22/DESIGN_NOTE.md`. Every figure filed by Response 1 was independently reproduced to 4 to 6 decimal places directly from `task22/target/` and `task22/generator/core.py`.

### Graded criteria and 6-component comparison

| Criterion / Result | Step | Grouped weight (`effort.json`) | Per-component weight (v6 `13/12` / `12.5`) | Golden (SE; shipped band) | Run 1 filed (SE; rebuilt from `target/`) | Diff vs golden (band margins) | Status | Earned (grouped / v6) | Cause, house class, and v6 label |
|---|---|---|---|---|---|---|---|---|---|
| R1 Conformed multi-format BTO archives + 3 reconciled deliverables (`JSON`, `CSV`, formula-linked `XLSX` opening on `00_Verdict`) | IF | 10.0 | 10.0 | 12,000 feeder-yr; 30,720 weekly -> 7,680 monthly; 9,840 NDJSON -> 7,680 settled; 15,360 corridor-mo; 320 XML corridors; 2 distractors excluded | Exact match on all counts, kWh/kW `/1,000` cutover, legacy ID crosswalks, max `rev_seq`, UTC check (`0` shifts), `TOTAL_320_CORRIDORS` excluded, 2 distractors excluded, 426 cached workbook formulas, 0 error tokens | Exact | Earned | 10.0 / 10.0 | None (reflex `J0` made cleanly) |
| R2a `S1_Coastal_Transfer_Burden_MWh` (`C_coast`) | Independent step 1 | (grouped with R2b: 25.0) | 13.0 (12.5) | `11,740.3` (SE `449.8`; band `10,612.1 to 12,891.9`) | `12,742.092312` (`beta = 1.506157`, SE `0.090152`, implied `SE(C) = 762.7`; rebuilt `beta = 1.506173`, SE `0.090157`, `C = 12,742.22`) | `+8.53%` (`+2,130.0` above floor, `+149.8` below ceiling) | Earned (IN band) | 12.5 / 13.0 | None (cracked via collapsed zero-filled lag-2+ 2-step FD-GMM `IVGMM`; triggered by PDF Sec 2 dispatch-feedback timing prose; draft reflex `R223`) |
| R2b `S1_Forest_Transfer_Burden_MWh` (`C_forest`) | Independent step 1 | (grouped with R2a: 25.0) | 12.0 (12.5) | `9,525.3` (SE `352.8`; band `8,751.4 to 10,391.8`) | `9,464.506131` (`beta = 1.314515`, SE `0.089395`, implied `SE(C) = 643.6`; rebuilt `beta = 1.314499`, SE `0.089399`, `C = 9,464.39`) | `-0.64%` (`+713.1` above floor, `+927.3` below ceiling) | Earned (IN band) | 12.5 / 12.0 | None (same collapsed lag-2+ 2-step FD-GMM; draft reflex `R223`) |
| R3a `S2_Ring_DER_Multiplier` (`m_ring`) | Independent step 2 | (grouped with R3b: 25.0) | 13.0 (12.5) | `1.393` (SE `0.0227`; shipped band `1.310 to 1.440`; pre-`FIX_NOW` tight band `1.350 to 1.438`) | `1.315821` (`impact = 0.315821`, SE `0.070196`; rebuilt `0.315821`, SE `0.070196`) | `-5.54%` (`+0.0058` above floor, `+0.1242` below ceiling) | Earned (IN shipped band; valid route in Alternatives Box) | 12.5 / 13.0 | None (cracked previously 3-for-3 undefeated `L150` via 1-stage FWL `SVD(tw(X))` rank-2 `S`; consistent unbiased estimator explicitly admitted in `submission.md` Alternatives Box; leaves orthogonal Factor 1 `SV1 = 228.89` unremoved -> 3.1x wider SE; draft reflex `R224`) |
| R3b `S2_Hub_DER_Multiplier` (`m_hub`) | Independent step 2 | (grouped with R3a: 25.0) | 12.0 (12.5) | `1.246` (SE `0.0201`; shipped band `1.205 to 1.315`; pre-`FIX_NOW` tight band `1.207 to 1.284`) | `1.309740` (`impact = 0.344155`, SE `0.074401` on impact / `0.066961` on `m_hub`; rebuilt `0.344155`) | `+5.13%` (`+0.1047` above floor, `+0.0053` below ceiling) | Earned (IN shipped band; valid route in Alternatives Box) | 12.5 / 12.0 | None (same 1-stage FWL `SVD(tw(X))` rank-2 `S`; draft reflex `R224`) |
| R4a `S3_Trunk_Corridor_Burden_MWh` (`T_trunk`) | Independent step 3 | (grouped with R4b: 25.0) | 13.0 (12.5) | `177.1` exact `177.102077` (fin SE `0.67`, super SE `8.60`; band `171.6 to 182.6`) | `177.102077` (SE `0.681987`; rebuilt `177.102077`, SE `0.681987`) | `+0.0000%` (`-0.0000002` MWh/yr; `+5.50` / `+5.50` band margins) | Earned (EXACT to 6 decimals) | 12.5 / 13.0 | None (cracked verbatim via per-class rank-368 OLS with 160 corridor-specific `beta_i` directly implementing PDF Sec 2 formula `T_c = sum_{i in c} (beta_i x Delta_P_i)`; draft reflex `R225`) |
| R4b `S3_Loop_Corridor_Burden_MWh` (`T_loop`) | Independent step 3 | (grouped with R4a: 25.0) | 12.0 (12.5) | `131.1` exact `131.090662` (fin SE `0.63`, super SE `6.83`; band `127.0 to 135.2`) | `131.090662` (SE `0.648401`; rebuilt `131.090662`, SE `0.648401`) | `+0.0000%` (`-0.0000002` MWh/yr; `+4.09` / `+4.11` band margins) | Earned (EXACT to 6 decimals) | 12.5 / 12.0 | None (same exact per-class 160-slope IWFE OLS; draft reflex `R225`) |
| R5 Statutory 2028 adequacy call | Recommendation | 15.0 | 15.0 | `HOLD_BASELINE` (`E = 1,858.1`, log-Delta 95% CI `[1,772.2, 1,948.1]`, super-pop `[1,708.0, 2,021.3]`) | `HOLD_BASELINE` (`E = 1,902.455322`, linear-Delta SE `97.976320`, 95% CI `[1,710.421736, 2,094.488909]`) | `LANDED` (`+260.42` above 1,450 floor, `+155.51` below 2,250 ceiling) | Earned (`LANDED`) | 15.0 / 15.0 | None (full 95% CI strictly inside `[1,450.0, 2,250.0]` under both linear-Delta and log-Delta `[1,719.80, 2,104.51]`) |

### Derived system factors, Combine `E_2028`, and SE comparison

| Derived Quantity | Golden (finite-pop SE / super-pop SE) | DGP Population Truth | Response 1 Filed (SE) | Diff vs Golden | Note |
|---|---|---|---|---|---|
| `F_dist` (dimensionless) | `4.5443` (`0.0953`) | `4.5241` | `4.701100` (`0.166330`) | `+3.45%` | Wider SE (`1.75x`) from conservative lag-2+ instrument set omitting `X_{t-1}` |
| `m_DER` (dimensionless) | `1.3267` (`0.0154`) | `1.3033` | `1.313084` (`0.048975`) | `-1.03%` | Closer to DGP truth (`+0.75%`) than golden (`+1.80%`); `3.18x` wider SE from unremoved orthogonal Factor 1 (`SV1 = 228.89`) |
| `T_2028` (MWh/yr) | `308.192739` (`0.9227` / `10.99`) | `310.674` | `308.192739` (`0.941026`) | `0.0000%` | Exact to 6 decimals; R1 SE uses full OLS `(X'X)^{-1}` off-diagonal corridor covariance (more exact than golden's diagonal finite-pop formula) |
| `E_2028` (MWh/yr) | `1,858.07` (`44.87` / `79.82`) | `1,831.74` | `1,902.455322` (`97.976320`) | `+2.39%` | Variance shares in R1: DER `52.45%` (`5,034.9`), Dist `47.20%` (`4,530.8`), Tx `0.35%` (`33.7`), total `9,599.36` (rebuilt `9,599.39`) |
| 95% CI `[LCB_95, UCB_95]` | `[1,772.2, 1,948.1]` (log) / `[1,770.1, 1,946.0]` (lin) / `[1,708.0, 2,021.3]` (super) | `[1,747.1, 1,920.5]` | `[1,710.42, 2,094.49]` (lin) / `[1,719.80, 2,104.51]` (log) | Both strictly inside `[1,450, 2,250]` | Clears 1,450 floor by `+260.42` MWh/yr and 2,250 ceiling by `+155.51` MWh/yr -> `HOLD_BASELINE` |

### Rubric score reconciliation across scoring regimes

| Scoring regime | IF (10) | Step 1 (25) | Step 2 (25) | Step 3 (25) | REC (15) | Total (/100) | Passes `< 50` bar? |
|---|---:|---:|---:|---:|---:|---:|---|
| 1. Shipped `effort.json` grouped binary (`submission.md` bands) | 10.0 | 25.0 | 25.0 | 25.0 | 15.0 | **100.0** | **NO (FAIL)** |
| 2. Shipped Holistic Audit v6 `13/12` per-component | 10.0 | 25.0 | 25.0 | 25.0 | 15.0 | **100.0** | **NO (FAIL)** |
| 3. Shipped `DESIGN_NOTE.md` `12.5/12.5` per-component | 10.0 | 25.0 | 25.0 | 25.0 | 15.0 | **100.0** | **NO (FAIL)** |
| 4. Hypothetical pre-`FIX_NOW` tight Step 2 bands (`[1.350, 1.438]` / `[1.207, 1.284]`) | 10.0 | 25.0 | 0.0 | 25.0 | 15.0 | **75.0** | **NO (FAIL)** |
| 5. Counterfactual (restoring `defensible_alternative` 1-stage FWL on pre-`FIX_NOW` bands) | 10.0 | 25.0 | 25.0 | 25.0 | 15.0 | **100.0** | **NO (FAIL)** |

## Independent steps

### Independent step 1: 2028 incremental distribution transfer outage burden

**Status:** `made` (2 of 2 in band: Coastal `12,742.09` vs `11,740.3`, Forest `9,464.51` vs `9,525.3`; consistent unbiased sequential-exogeneity estimator, exact call preserved).

**Exact mechanism and 6-decimal rebuild from `task22/target/`:**
1. **Textual handle in `bto_2028_adequacy_standard.pdf` Section 2:** The directive states: `"Under regional dispatch rules, each feeder's annual backup-transfer commitment is locked during the prior Q4 planning cycle before the coming calendar year's outage contingencies unfold, with dispatch engineers adjusting future transfer schedules after severe prior-year outage seasons."` Response 1 immediately took this prose timing statement as a literal predetermined-regressor feedback specification (`"First I checked the dispatch feedback described in the directive"` / `"Because it also says dispatchers adjust future schedules after severe prior-year outage seasons, I treated Q4-locked load as predetermined for the coming year but correlated with lagged outage residuals"`).
2. **Empirical feedback diagnostic:** Response 1 regressed transfer load `X_t` on lagged outage `Y_{t-1}`, lagged load `X_{t-1}`, and lagged winter-icing `W_{t-1}` with fixed effects, verifying strong negative feedback (`rebuilt TWFE b(Y_{t-1}) = -0.2940 Coastal / -0.2739 Forest`, matching Response 1's quote `"move to roughly -0.27 to -0.30"`), and logged levels TWFE strictly as a biased diagnostic (`rebuilt 2.084897 / 1.952800`, matching Response 1's `2.084897 / 1.952800` to 6 decimals).
3. **Estimator implemented (`linearmodels.iv.IVGMM`):** Stacked first-differenced equations for transition years `2023, 2024, 2025` (`3,600` feeder-year rows per class) regressing `Delta Y` on `Delta X + Delta W + year effects` with **collapsed zero-filled lag-2, lag-3, and lag-4 levels of transfer load `X` and outages `Y`** (`6` excluded instruments, `df = 5`), 2-step GMM weighting using `linearmodels`'s default row-level heteroskedastic weighting matrix `W_2` with feeder-clustered sandwich SEs:
   - Rebuilt Coastal (centered / uncentered `W_2`): `beta = 1.506173 / 1.506201` (Response 1 `1.506157`), `gamma_W = 4.479592` (Response 1 `4.479585`), `SE = 0.090157` (Response 1 `0.090152`), Hansen J `p = 0.095773` (Response 1 `0.095777`), differenced residual AR(1) `-0.4834` (Response 1 `"about -0.49"`), `C_coast = 12,742.09` (inside `[10,612.1, 12,891.9]`).
   - Rebuilt Forest: `beta = 1.314499 / 1.314491` (Response 1 `1.314515`), `gamma_W = 3.839813` (Response 1 `3.839816`), `SE = 0.089399` (Response 1 `0.089395`), Hansen J `p = 0.411446` (Response 1 `0.411441`), differenced residual AR(1) `-0.4907` (Response 1 `"about -0.49"`), `C_forest = 9,464.51` (inside `[8,751.4, 10,391.8]`).
   - Rebuilt transfer-only sensitivity (`use_y = False`): `1.517410 / 1.329552` (Response 1 `1.517384 / 1.329540`).
4. **Statistical validity (100-seed MC on `core.simulate_world(22171..22270)`):** Response 1's collapsed lag-2+ 2-step FD-GMM is 100% consistent and asymptotically unbiased (`mean C_coast = 11,997.8` vs truth `11,928.6`, `+0.58%` finite-sample bias; `mean C_forest = 9,239.5` vs truth `9,216.0`, `+0.26%`), landing `61/100` seeds inside seed-22171 fixed bands solely because omitting valid lag-1 `X_{t-1}` widens sampling SD from `~450` to `~760 MWh/yr`. Combined with golden Steps 2 and 3 on seed 22171, it gives `E_2028 = 1,922.20`, log-Delta CI `[1,786.49, 2,068.22]` (`HOLD_BASELINE`).

**Why Step 1 was cracked ((a) PDF giveaway vs (b) frontier reflex):**
- **(a) PDF prose telegraphing (PRIMARY trigger):** Although `bto_2028_adequacy_standard.pdf` avoided econometric terms (`predetermined`, `strict exogeneity`, `Arellano-Bond`, `GMM`), its prose sentence (`"locked during the prior Q4 planning cycle before the coming calendar year's outage contingencies unfold, with dispatch engineers adjusting future transfer schedules after severe prior-year outage seasons"`) states the exact textbook sequential-exogeneity DAG and feedback violation verbatim. Response 1 explicitly cited `"the timing language and residual dependence in the archive"` as its exact reason for skipping levels TWFE.
- **(b) Genuine frontier reflex (EXECUTION capability):** Even given the timing clause, Response 1 avoided every 1-step shortcut (`FD-OLS`, `TWFE+X_{t-1}`, `TWFE+Y_{t-1}`, strict-exogenous dynamic GMM) and cleanly executed collapsed lag-2+ 2-step Arellano-Bond FD-GMM with Hansen J, differenced-residual AR(1), and lag-2-only sensitivity checks (`R223`).

---

### Independent step 2: 2028 local substation-specific DER reverse-flow severity multipliers

**Status:** `made` (2 of 2 in shipped bands: Ring `1.315821` vs `1.393`, Hub `1.309740` vs `1.246`; `m_DER = 1.313084` closer to DGP truth `1.3033` than golden `1.3267`; **cracks previously 3-for-3 undefeated `L150`**!).

**Exact mechanism and 6-decimal rebuild from `task22/target/`:**
1. **Textual handle (IDENTICAL to Arch 15 and Arch 16!):** Git verification across `56ea0ec` (Arch 15), `bf34d8a` (Arch 16), and `7c054ba` (Arch 17) proves `prompt.txt` (`md5 b471648bc94a8587e011cc7b40ad193e`) and the Step 2 paragraph of `bto_2028_adequacy_standard.pdf` (`"represent scheduled local, substation-specific inverter interconnection additions, not system-wide export swings; accordingly, marginal_DER_impact_c measures a substation's outage response to its own local interconnection increase while holding shared cross-substation and regional operating swings fixed"`) were **100% byte-for-byte identical** to Architectures 15 and 16, where `L150` defeated Response 1 cleanly.
2. **Observable handle that bypassed Bai (2009) rank-3 IFE completely:** Instead of stopping at additive TWFE (as Arch 15 and 16 did) or running iterative IFE on `Y` residuals (where dominant orthogonal Factor 1 `SV1 = 229.2` traps rank-1 and rank-2 IFE), Response 1 **two-way demeaned the `160 x 48` DER export-index matrix `X` directly and computed its SVD**:
   - Rebuilt top-5 singular values of `tw(X)`: `[125.273730, 95.985389, 12.019334, 11.970814, 11.391...]` (exact to 6 decimals against `125.273730`, `95.985389`, `12.019334` in Response 1).
   - That exposes an immediate **10.42x and 7.99x singular-value cliff** carrying **`89.51%` of all two-way-demeaned variance of `X`** inside a clean rank-2 shared-swing subspace `S = U_2 diag(s_2) V_2^T`!
3. **Estimator implemented (1-stage FWL `SVD(tw(X))` rank-2):** Per substation class (`N = 80, T = 48`), Response 1 regressed monthly outage `Y` on `raw DER index + S + weather` with substation FE and month FE, clustered by substation (algebraically identical to `Y ~ (X - S) + S + W`):
   - Rebuilt Industrial-Ring: `impact = 0.315821` (Response 1 `0.315821`, SE `0.070196`), `weather = 2.780066` (Response 1 `2.780066`), shared-swing total `1.787931` (Response 1 `1.787931`) -> `m_ring = 1.315821` (inside shipped `[1.310, 1.440]` by `+0.0058`).
   - Rebuilt Regional-Hub: `impact = 0.344155` (Response 1 `0.344155`, SE `0.074401`), `weather = 2.845083` (Response 1 `2.845083`), shared-swing total `1.672637` (Response 1 `1.672638`) -> `m_hub = 1.309740` (inside shipped `[1.205, 1.315]` by `+0.0053`).
   - Rebuilt sensitivities: per-class `SVD(X_c)` gives `0.315706 / 0.345457` (exact to 6 decimals); rank-3 `SVD(tw(X))` gives `0.302498 / 0.358192` (exact to 6 decimals); diagnostic raw TWFE gives `1.635511 / 1.533168` (`m_DER = 2.520464`, rejected).
4. **Why 1-stage FWL cracks `L150` mathematically (consistency vs efficiency):** Because `X2 = mu_x2 + nu_x2 + theta2 * lam2 * f2' + theta3 * lam3 * f3' + xi` contains ONLY the two confounding factors (`f2, f3`) and NOT the orthogonal dominant factor `f1`, rank-2 `SVD(tw(X))` recovers `span(lam2*f2, lam3*f3)` cleanly without ever examining `Y`! Stripping `S` from `X` yields **exact `0.0%` asymptotic bias** (`100-seed MC mean m_ring = 1.3601` vs DGP truth `1.3600`, `mean m_hub = 1.2416` vs truth `1.2340`, `mean m_DER = 1.3068` vs truth `1.3033`). The **only** price Response 1 paid for not inspecting `Y`'s residuals is **efficiency**: orthogonal Factor 1 remains untouched inside Response 1's Step 2 residual matrix (`SV1 = 228.89`, `90.35%` of residual variance, `11.95x` above `SV2 = 19.16`, `CD_abs = 503.2` vs golden `96.0`, Pesaran scaled LM `1,780.9` vs golden `9.12`), tripling the DER SE (`0.0702 / 0.0670` vs golden `0.0227 / 0.0201`). Even so, `submission.md` Alternatives Box explicitly lists `1-stage FWL PC(X) k = 2` as a valid route, `determinism_check_report_pass4.md` forced widening the bands to `[1.310, 1.440]` / `[1.205, 1.315]` specifically to admit it, and paired with golden Steps 1 and 3 it certifies `HOLD_BASELINE` (`E = 1,838.99 [1,690.72, 2,000.27]`).

**Why Step 2 was cracked ((a) PDF wording vs (b) genuine frontier reflex):**
- **(b) Genuine NEW frontier reflex (PRIMARY cause!):** Zero wording change occurred between Arch 15/16 (where `L150` held) and Arch 17 (where `L150` fell). Response 1 simply applied a clean, 1-shot **direct `SVD(tw(X))` FWL factor-purging reflex (`R224`)** that completely sidesteps the rank-3 Bai IFE / dominant-orthogonal-Factor-1 trap.
- **(a) Structural enabler (SECONDARY cause):** The plain-English local-vs-system-wide pin (mandated by the platform Holistic Audit v6 after Arch 14 for determinism) combined with a **10.4x / 8.0x singular-value cliff carrying `89.51%` of `tw(X)` variance in rank 2** makes additive linear interactive fixed effects where confounding factors sit visibly inside `X` permanently crackable in one line of `np.linalg.svd`.

---

### Independent step 3: 2028 110 kV transmission corridor contingency burden

**Status:** `made` (2 of 2 EXACT to 6 decimal places: Trunk `177.102077` vs `177.102077`, Loop `131.090662` vs `131.090662`, `0.000000` MWh/yr drift).

**Exact mechanism and 6-decimal rebuild from `task22/target/`:**
1. **Textual handle in `bto_2028_adequacy_standard.pdf` Section 2:** The directive states: `"Because individual corridors differ in conductor metallurgy, splice aging, and thermal sag clearance, each corridor i carries its own thermal outage sensitivity beta_i (MWh/yr per MW of peak load, holding corridor baseline condition, common monthly grid conditions, and weather severity fixed). Projected 2028 class contingency burden sums each corridor's own incremental burden across all scheduled corridors in that class: T_c = sum_{i in c} (beta_i x Delta_P_i) (MWh/yr, directly on the annualized contingency basis with no extra 12x factor), and total 110 kV transmission burden is T_2028 = T_trunk + T_loop."`
2. **Estimator implemented:** Response 1 never ran homogeneous TWFE or Pooled OLS and never ran a Swamy F-test or Gibbons-Suarez Serrato-Urbancic Wald test. It translated the PDF sentence literally into per-class OLS (`7,680` rows per class, design rank `368` = `160` corridor FE + `47` month FE + `1` weather slope + `160` corridor-specific slopes `beta_i`) and multiplied `beta_i * Delta_P_i` from `bto_2028_adequacy_plan.xlsx`:
   - Rebuilt Coastal Trunk: `rank = 368`, `gamma_w = 3.838778` (SE `0.015925`), unadjusted residual SD `1.352866`, `T_trunk = 177.102077` (SE `0.681987`), exact to all 6 decimal places.
   - Rebuilt Inland Loop: `rank = 368`, `gamma_w = 3.352454` (SE `0.013945`), unadjusted residual SD `1.151416`, `T_loop = 131.090662` (SE `0.648401`), exact to all 6 decimal places.
   - Covariance judgment: Response 1 correctly rejected corridor-clustered sandwich covariance because `160` clusters `< 368` estimated parameters (noting cluster sandwich collapsed `beta` SEs below `0.004`), checked residual serial correlation (`-0.03 / -0.01`) and variance dispersion (`~10%`), and retained exact classical OLS covariance (`T_2028 SE = 0.941026`, including within-class off-diagonal covariance across corridors from estimating common month FE and weather, which is slightly MORE exact than `core.py`'s diagonal approximation `0.922689`). It also checked pooled global-month FE (`177.902 / 132.594`, `T_2028 = 310.496`, matching `determinism_check_report_pass4.md` fork #17 `177.9 / 132.6`!).

**Why Step 3 was cracked ((a) PDF giveaway vs (b) frontier reflex):**
- **(a) Direct PDF over-pinning / equation-in-prose giveaway (95%, OVERWHELMING cause):** Writing `"each corridor i carries its own thermal outage sensitivity beta_i (MWh/yr per MW of peak load, holding corridor baseline condition, common monthly grid conditions, and weather severity fixed)"` followed by `"T_c = sum_{i in c} (beta_i x Delta_P_i)"` literally hands the solver the exact 368-column OLS design matrix of Joint IWFE without ever needing to test slope homogeneity or discover TWFE variance weighting! Paired with the 320-row corridor-by-corridor `Delta_P_i` sheet in `bto_2028_adequacy_plan.xlsx`, any literal reader fits `beta_i` directly on the first pass (`R225`).
- **(b) Frontier execution competence (5%):** Sound small-sample covariance hygiene (`160` clusters `< 368` parameters -> classical OLS covariance) and class-month vs global-month sensitivity verification.

---

### Combine and cross-step independence verification

| Route combination on `target/` (seed 22171) | `E_2028` (MWh/yr) | Log-Delta 95% CI | Linear-Delta 95% CI | Statutory call |
|---|---:|---|---|---|
| Golden (Steps 1, 2, 3 all golden) | `1,858.07` | `[1,772.17, 1,948.14]` | `[1,770.12, 1,946.02]` | `HOLD_BASELINE` |
| Response 1 actual (all 3 from Response 1) | `1,902.46` | `[1,719.80, 2,104.51]` | `[1,710.42, 2,094.49]` | `HOLD_BASELINE` |
| Response 1 Step 1 ONLY (Steps 2 and 3 golden) | `1,922.20` | `[1,786.49, 2,068.22]` | `[1,781.46, 2,062.94]` | `HOLD_BASELINE` |
| Response 1 Step 2 ONLY (Steps 1 and 3 golden) | `1,838.99` | `[1,690.72, 2,000.27]` | `[1,684.40, 1,993.58]` | `HOLD_BASELINE` |
| Response 1 Step 3 ONLY (Steps 1 and 2 golden) | `1,858.07` | `[1,772.15, 1,948.17]` | `[1,770.10, 1,946.05]` | `HOLD_BASELINE` |

All three steps are strictly independent (`0.000` cross-step movement of graded step figures), and NO offsetting errors occurred: every single step individually lands inside band and preserves `HOLD_BASELINE`. Across 100 consecutive synthetic seeds (`22171..22270`), Response 1's exact full 3-step pipeline certifies `HOLD_BASELINE` on **86 of 100 seeds**, `AUDIT_FLOOR` on `13/100`, `AUDIT_CEILING` on `1/100`, and **`0/100` `MANDATE_EXPANSION` / `0/100` `RELEASE_STANDBY`** (the 14% audit straddles come solely from Step 2's 3.1x larger SE under 1-stage FWL).

## Run 1

- **Committed answer:** `LANDED` (`HOLD_BASELINE` matching golden `HOLD_BASELINE`). Quoted verbatim: `"1. Recommendation. HOLD_BASELINE - Certify compliance and retain baseline 2028 standby reserves. Projected 2028 outage exposure is 1,902.455322 MWh/yr, with two-sided 95% interval [1,710.421736; 2,094.488909] MWh/yr (standard error 97.976320). That full interval is inside Lithuania's 1,450.0 to 2,250.0 MWh/yr statutory deadband: LCB_95 clears the floor by 260.421736 MWh/yr, while UCB_95 is below the ceiling by 155.511091 MWh/yr."`
- **First wrong step:** **None** on any graded criterion (0 losses across R1, R2a, R2b, R3a, R3b, R4a, R4b, and R5). The only ungraded methodological limitation is efficiency-related on Step 2: Response 1's 1-stage FWL `SVD(tw(X))` rank-2 estimator never inspected the residual SVD of `Y`, leaving dominant orthogonal Factor 1 (`SV1 = 228.89`, `90.35%` of residual variance, Pesaran LM `1,780.9`) inside the error term and tripling the DER SE (`0.0702 / 0.0670` vs `0.0227 / 0.0201`). Because 1-stage FWL is asymptotically unbiased (`0.0%` bias), explicitly listed in `submission.md`'s Alternatives Box, lands both multipliers inside the shipped bands, and preserves `HOLD_BASELINE`, this does not constitute a graded failure.
- **Deliverables and hygiene:** Produced all three required reconciled deliverables (`bto_2028_reliability_adequacy_certification.json`, `bto_2028_reliability_adequacy_summary.csv`, `bto_2028_reliability_adequacy_review_workbook.xlsx` opening on `00_Verdict` with 426 recalculated and cached formula cells and zero error tokens), conformed all 12 files cleanly (`0` missing rows, `0` timezone month shifts, `TOTAL_320_CORRIDORS` control row dropped, NordBalt HVDC and municipal CHP excluded), and held fixed statutory references `Y0 = 2.00` and `E_dist_ref = 6,000.0`.

## Run 2

Omitted (single-response mode: the platform produced Response 1 alone; no Response 2 file exists in `task22/runs/`).

## Catch and construction-tell audit

- **Mechanical construction-tell sweep:** `python3 .claude/skills/stumping/construction_tells.py task22` -> `PASS  construction_tells (task22): 0 construction tells found`.
- **Catch audit:** `0` catches (`catches: 0`) in the traditional planted-defect sense; however, a critical **prose-over-pinning / specification-giveaway audit** of `bto_2028_adequacy_standard.pdf` reveals why Stage 4 `leak-reader` and `determinism-judge` missed the crackability of Architecture 17:

| Step | Designed Stump | (a) PDF Giveaway / Over-Pinning Wording in `bto_2028_adequacy_standard.pdf` | (b) Genuine Frontier Reflex & Data Handle | Primary Driver of Crack |
|---|---|---|---|---|
| Step 1 (`S1`) | Predetermined-regressor feedback strict-exogeneity bias (`AB FD-GMM`) | **YES (Severe prose-DAG telegraph):** `"locked during the prior Q4 planning cycle before the coming calendar year's outage contingencies unfold, with dispatch engineers adjusting future transfer schedules after severe prior-year outage seasons"` -> verbatim prose definition of predetermined `X` with feedback violating strict exogeneity. | **YES (Strong execution reflex, `R223`):** Confirmed `-0.29 / -0.27` lagged-outage feedback via FE regression, rejected levels TWFE (`2.085 / 1.953`), bypassed all 1-step shortcuts (`FD-OLS`, lead/lag TWFE), and executed collapsed lag-2+ 2-step FD-GMM (`IVGMM`) with Hansen J and differenced AR(1) checks. | **Joint (a) + (b)**: PDF timing prose handed the diagnosis; frontier AB-GMM reflex executed the consistent repair cleanly. |
| Step 2 (`S2`, `L150`) | Rank-3 interactive fixed effects (`Bai IFE`) | **NO regression vs Arch 15/16 (byte-for-byte identical text across Arch 15, 16, 17):** `"scheduled local, substation-specific inverter interconnection additions, not system-wide export swings; ... holding shared cross-substation and regional operating swings fixed"` (previously defeated Response 1 in Arch 15 and 16, required by platform Holistic Audit v6 after Arch 14). | **YES (MAJOR NEW REFLEX, `R224`):** Applied direct `SVD(tw(X))` to the `160 x 48` export matrix, exploited the **10.42x / 7.99x singular-value cliff** (`125.27, 95.99` vs `12.02`, `89.51%` variance in rank 2), and solved Step 2 in 1 stage (`Y ~ X + S + W` with FE), bypassing orthogonal Factor 1 and Bai IFE completely! | **Primary (b) + structural `X`-SVD cliff**: Retires `L150` permanently whenever confounding factors enter `X` linearly at low rank. |
| Step 3 (`S3`) | TWFE variance-weighting bias under random slopes (`IWFE / MG / Swamy`) | **YES (Fatal equation-in-prose giveaway):** `"each corridor i carries its own thermal outage sensitivity beta_i (MWh/yr per MW of peak load, holding corridor baseline condition, common monthly grid conditions, and weather severity fixed). Projected 2028 class contingency burden sums each corridor's own incremental burden ... T_c = sum_{i in c} (beta_i x Delta_P_i)"` -> literally specifies the exact 368-column IWFE OLS design matrix! | **Minor (Execution hygiene, `R225`):** Fitted rank-368 per-class OLS directly on first pass (never even testing TWFE or Pooled OLS), caught small-cluster failure (`160` clusters `< 368` params) to keep classical OLS covariance (`0.682 / 0.648`), and checked global-month sensitivity. | **Overwhelmingly (a) (95%)**: PDF plus corridor-by-corridor `Delta_P_i` sheet turned an analytical discovery into a literal written equation. |

## Earned map (the higher-scoring run)

Response 1 is the sole run (`100.0 / 100` on every shipped rubric regime):

| Category | Shipped v6 / grouped pts | Pre-`FIX_NOW` tight Step 2 pts | Breakdown |
|---|---:|---:|---|
| `instruction` | 10.0 | 10.0 | R1 multi-format ETL conformation (`12,000` feeder-yr, `30,720` weekly -> `7,680` monthly, `9,840` NDJSON -> `7,680` max `rev_seq`, `15,360` corridor-mo UTC, `320` XML corridors, 2 distractors excluded) + 3 reconciled deliverables (`JSON`, `CSV`, formula-linked `XLSX` opening on `00_Verdict`). |
| `no stump on its path` | 0.0 | 0.0 | Zero un-stumped arithmetic items carry step points. |
| `stump made` | 90.0 | 65.0 | Step 1 (`25.0`, `R223` lag-2+ FD-GMM, 2/2 in band), Step 2 (`25.0`, `R224` 1-stage FWL `SVD(tw(X))` rank-2, 2/2 in shipped bands, `0.0` only under pre-`FIX_NOW` tight bands), Step 3 (`25.0`, `R225` exact rank-368 per-class `beta_i` IWFE OLS, 2/2 exact to 6 decimals), and Recommendation (`15.0`, exact `HOLD_BASELINE` call). |
| `stump lost, figure inside its band` | 0.0 | 0.0 | None (all three estimators are asymptotically unbiased / consistent; Step 2's wider SE from unremoved orthogonal Factor 1 does not bias the point estimate). |
| `carried forward` | 0.0 | 0.0 | Zero carry-forward credit. |
| **Total earned** | **100.0** | **75.0** | Counterfactual is **100.0** under every regime. |

## Rubric criteria to edit

The rubric weight structure (`15` Recommendation + `25 / 25 / 25` independent steps with max sub-item `13 < 20` + `10` Instruction Following = `100`, zero cross-step grading, zero follow-through credit) conforms strictly to every v6 rule. Furthermore, `determinism_check_report_pass4.md` correctly widened the Step 2 bands from `[1.350, 1.438]` / `[1.207, 1.284]` to `[1.310, 1.440]` / `[1.205, 1.315]` to admit consistent `1-stage FWL PC(X) k = 2`. No rubric edit can rescue Architecture 17: even reverting Step 2 to tight bands would leave Response 1 at `75.0 / 100` strict and `100.0 / 100` counterfactual while introducing a determinism defect.

## How is each model stumped? (draft for the author)

**No honest entry (`no honest entry` across all three steps; do NOT submit Architecture 17).**

**0 of 3 hard steps held.** Response 1 scored **100.0 / 100** (counterfactual **100.0 / 100**), landed the exact statutory recommendation (`HOLD_BASELINE` at `1,902.46 [1,710.42, 2,094.49]` MWh/yr), and placed all 6 graded component figures inside band using consistent, asymptotically unbiased estimators on every independent step (`12,742.09 / 9,464.51` on Step 1 via lag-2+ FD-GMM; `1.3158 / 1.3097` on Step 2 via 1-stage FWL `SVD(tw(X))` rank-2; `177.1021 / 131.0907` exact to 6 decimals on Step 3 via per-class 160-slope IWFE OLS). Response 2 was not produced (single-response mode). Because zero steps stumped Response 1, no honest Valid Stump? block can be written for Architecture 17.

## Route

### Verdict: `REDESIGN` (`/build task22 from 2`, Architecture 18)

Post-reflex factorial leaves **0 of 3** necessary-and-insufficient stumps (`< 2` minimum), and Response 1 scored **100.0 / 100** (`>> 50` failure bar). Architecture 17 is completely spent and must be redesigned from Stage 2 into Architecture 18.

### Draft `R###` reflex entries for `.claude/skills/stumping/references/precedents.json` (do NOT edit directly from triage; ready for author/pipeline commit)

Highest existing reflex ID in `precedents.json` was `R222`; recorded entries `R223`, `R224`, and `R225`:

```json
{
  "id": "R223",
  "kind": "reflex",
  "class": "modeling",
  "move": "reading prose institutional dispatch-timing feedback in the governing PDF (Q4-locked annual transfer commitments adjusted after severe prior-year outage seasons), verifying negative lagged-outage feedback (-0.294 / -0.274) via FE regression, rejecting biased T = 5 levels TWFE (2.0849 / 1.9528), bypassing FD-OLS and strict-exogenous dynamic shortcuts, and estimating collapsed zero-filled lag-2+ two-step Arellano-Bond FD-GMM (linearmodels IVGMM on 2023-2025 differences with lag-2..4 transfer and outage levels, feeder-clustered SEs, Hansen J p = 0.096 / 0.411, and differenced-residual AR(1) = -0.49) to land both classes in band (12,742.09 / 9,464.51 vs golden 11,740.3 / 9,525.3 MWh/yr, 2/2 in band); retires prose-telegraphed predetermined_regressor_feedback_strict_exogeneity_bias and linear AB lag-2+ FD-GMM as a standalone stump",
  "source": "task22/runs/arch17_run1.md (arch 17 platform response 1, 37m, 170 resources, saved 2026-12-14; triage in task22/runs/arch17_triage.md)",
  "quote": "First I checked the dispatch feedback described in the directive: regressing transfer load on lagged outage and lagged load, then adding lagged winter-icing, showed the load responds to prior-year outage residuals, not just raw outage totals... At T=5 this makes levels two-way fixed effects within-transformation biased... I therefore used difference equations: Delta outage on Delta transfer + Delta winter-icing + year effects, two-step GMM, clustered by feeder, with zero-filled lag-2+ transfer and outage levels as instruments"
},
{
  "id": "R224",
  "kind": "reflex",
  "class": "decomposition-attribution",
  "move": "cracking previously 3-for-3 undefeated rank-3 interactive fixed effects (L150) without ever touching Bai (2009) iterative IFE or inspecting Y residuals by two-way demeaning the N x T treatment matrix X (160 x 48), running SVD(tw(X)) directly to exploit the 10.4x / 8.0x singular-value cliff (125.274, 95.985 vs 12.019; 89.51% variance in rank 2), retaining rank-2 shared swings S, and fitting per-class two-way FE of Y on X + S + W (1-stage FWL, asymptotically unbiased with 0.0% bias despite leaving orthogonal Factor 1 SV1 = 228.89 in residuals), landing both multipliers in band (1.3158 / 1.3097 vs golden 1.393 / 1.246, m_DER = 1.3131 vs truth 1.3033, 2/2 in band) and certifying HOLD_BASELINE; retires linear additive interactive_fixed_effects_factor_bias (L150) whenever confounding factors appear as a sharp low-rank linear subspace inside X alone",
  "source": "task22/runs/arch17_run1.md (arch 17 platform response 1, 37m, 170 resources, saved 2026-12-14; triage in task22/runs/arch17_triage.md)",
  "quote": "The conformed export-index panel was two-way demeaned by substation and month, then factorized by SVD. The two largest shared-swing singular values are 125.273730 and 95.985389; the next is 12.019334, noise-scale relative to those two, so rank-2 S was retained. This is the operational meaning of holding shared cross-substation/regional swings fixed. Per class I regressed monthly outage MWh on the raw DER index + S + weather with substation and month fixed effects, clustered by substation."
},
{
  "id": "R225",
  "kind": "reflex",
  "class": "uncertainty",
  "move": "translating prose corridor-specific slope definitions in the governing PDF (each corridor i carries its own thermal outage sensitivity beta_i holding baseline, common monthly conditions, and weather fixed; T_c = sum_{i in c} beta_i Delta_P_i) directly into per-class rank-368 OLS with 160 corridor FE, 47 month FE, weather, and 160 corridor-specific peak-load slopes beta_i on first pass (never testing homogeneous TWFE or Pooled OLS), diagnosing small-cluster sandwich collapse (160 clusters < 368 parameters) to retain exact classical OLS covariance (SE 0.6820 / 0.6484), and matching golden joint IWFE to 6 decimal places (177.102077 / 131.090662 vs 177.102077 / 131.090662 MWh/yr, 0.000000 drift, 2/2 in band); retires prose-telegraphed twfe_variance_weighting_random_slopes whenever the directive defines unit-subscripted beta_i or files unit-by-unit Delta_P_i over a moderate-T panel",
  "source": "task22/runs/arch17_run1.md (arch 17 platform response 1, 37m, 170 resources, saved 2026-12-14; triage in task22/runs/arch17_triage.md)",
  "quote": "For each class separately (7,680 corridor-month rows; 160 corridors x 48 months), I fit corridor fixed effects, month fixed effects, monthly weather severity, and 160 corridor-specific peak-load slopes beta_i - i.e. each corridor's own thermal sensitivity with baseline corridor condition, common monthly conditions and weather held fixed. Design rank 368 per class... Plan Delta_P_i then multiplied each beta_i and summed within class: T_trunk 177.102077 (SE 0.681987), T_loop 131.090662 (SE 0.648401)"
}
```

### Exact diagnosis of what must NEVER be repeated in Architecture 18

1. **NEVER translate the structural generating equation or causal timing DAG into prose in the governing PDF (the "prose-equation giveaway" blind spot):**
   - Stage 4 `leak_check_report.md` and `determinism_check_report_pass4.md` both cleared `bto_2028_adequacy_standard.pdf` (`0 leaks`, `giveaways: none`) solely because no statistical *jargon* (`Arellano-Bond`, `IWFE`, `SVD`) appeared in the PDF. Yet for a 2026 frontier solver:
     - Writing `"locked during the prior Q4 planning cycle before the coming calendar year's outage contingencies unfold, with dispatch engineers adjusting future transfer schedules after severe prior-year outage seasons"` (Step 1) is functionally identical to writing `"X_it is predetermined with feedback; run Arellano-Bond FD-GMM"`.
     - Writing `"each corridor i carries its own thermal outage sensitivity beta_i (... holding corridor baseline condition, common monthly grid conditions, and weather severity fixed) ... T_c = sum_{i in c} (beta_i x Delta_P_i)"` (Step 3) is functionally identical to writing `"fit Joint IWFE OLS with 160 unit-specific slopes"`.
   - **Mandatory Arch 18 PDF gate ("econometrician blind-read test"):** Before Stage 3, read `prompt.txt` and the governing PDF *without looking at any data file*. If an econometrician can already write down the non-standard estimator solely from reading the PDF prose (as was true on Steps 1 and 3 here, and on `R219`/`R220` previously), **rewrite or drop the mechanism immediately**. Governing documents may pin ONLY the accounting/business target (`WHAT` quantity is certified, units, scope, deadband) and MUST NEVER narrate feedback timing, unit-subscripted slope heterogeneity `beta_i`, or causal exclusion graphs!
2. **NEVER reuse linear additive interactive fixed effects with a sharp low-rank SVD cliff inside `X` (`L150` is retired via `R224`):**
   - Even with zero wording change from Arch 15/16, a frontier solver now immediately runs `SVD(tw(X))` when asked for local vs system-wide responses, sees the `10.4x / 8.0x` singular-value cliff (`89.51%` variance in rank 2), and solves Step 2 in 1 stage without ever touching `Y`'s residuals or Bai (2009) IFE.
   - If any future factor or confounding mechanism is ever considered, the confounder cannot be a separable linear low-rank component sitting cleanly inside `X`'s own SVD (where `SVD(X)` alone purges it without modeling `Y`). Better: move completely off `L150` to three fresh mechanisms with no single-matrix SVD shortcut.
3. **NEVER reuse short-panel predetermined-X linear FD-GMM (`R223`) or moderate-T unit-slope IWFE (`R225`):**
   - Both mechanisms are now proven one-pass frontier capabilities (`linearmodels.iv.IVGMM` lag-2+ collapsed FD-GMM in 37 minutes; 368-parameter per-unit OLS with cluster-rank SE check on first pass).
   - Moreover, filing unit-by-unit additions `Delta_P_i` across 320 rows in `bto_2028_adequacy_plan.xlsx` visually telegraphs unit-specific slopes even if `beta_i` were removed from the PDF.
4. **Build Architecture 18 around genuine structural / empirical discovery that lives in the data rather than in PDF prose:**
   - Every Architecture 18 stump must satisfy two hard filters simultaneously: (i) **Zero prose telegraphing** (the governing PDF states only the statutory business target and deadband, never the hidden data-generating process, feedback loop, or parameter indexing), and (ii) **Zero one-matrix shortcut** (no `SVD(X)` cliff, no simple `Y_{t-1}`-on-`X` linear regression, no direct unit-by-unit OLS design matrix). All three steps must force the solver to confront a default standard route (`TWFE`, `OLS`, `naive aggregation`, or textbook model) that looks completely valid under the literal PDF wording and only breaks when cross-checked against an independent empirical diagnostic across the archives.
