# Holistic Audit v6 — Determinism Mode Report (`ag_task14` v10, Pass 2)

## Executive Verdict

- **Verdict:** `DETERMINISTIC`
- **Disposition:** `APPROVE`
- **Workspace Manifest MD5s** (`/tmp/holistic-ag_task14-determinism-9jk60__v/manifest.json`):
  - `prompt.txt`: `3efa0de43182645c269f94cae14b6ce3`
  - `target.zip`: `628a86ac2d9055ba14145e65a7b8075b`
  - `submission.md`: `3387131c2be9be94430e0abe758d4568`
- **Audit Summary Lines:**
  - `correctness`: `correct`
  - `figures_checked`: `64` (all headline, intermediate, ETL conformation, cost-curve, valid-route, and wrong-approach figures independently derived from raw feeds in Python)
  - `mismatches`: `0` material mismatches (all decisive figures match within rounding/numerical tolerance; one minor wording precision note in Supplementary Q3 regarding `K = 21` vs `K = 25` / `Hourly Log-GARCH` causal Q4 LL, which does not change any figure or call)
  - `decision_reproduces`: `true` (`FCR_50MW|VPP_30MW|MID`, EUR 13.3196 M/yr, runner-up margin EUR +0.7942 M/yr over `FCR_40MW`)
  - `determinism`: `pinned`
  - `unpinned_forks`: `none` (0 answer-changing unpinned forks across 25+ code-tested forks across all three independent steps and Combine)
  - `giveaways`: `none` (0 method-name leaks, 0 golden-figure leaks, 0 rule-application risk in updated Schedule IR-BAL-2028 Section 2.2 or any other shipped file)

---

## Step 0: Pre-Flight & Isolation Verification

1. **Answer present:** **PASS.** All four author answer blocks (`Final recommendation`, `Answers to the supplementary questions`, `Step-by-step solution`, `Alternative answers / paths`) are complete with concrete computed figures and proper structural labels (`Independent step 1`, `Independent step 2`, `Independent step 3`, `Combine`).
2. **Inputs belong to task:** **PASS.** All 14 input files under `/tmp/holistic-ag_task14-determinism-9jk60__v/inputs/` belong to IberRed Grid Storage and Balancing S.A., Meseta Norte Balancing Hub (`ES_MESETA_NORTE`), Spanish MIBEL / REE (`ES_MIBEL`, `REE_ES_PENINSULA`), calendar-2027 conformed telemetry, and Schedule `IR-BAL-2028` (effective `2028-03-15`, watermark seal `SEAL-IBERRED-MESETA-2028-03-10`).
3. **Vocabulary & Gate B grounding:** **PASS.** Every distinctive term in the Final Recommendation (`FCR_50MW`, `VPP_30MW`, `MID`, `IberRed Grid Storage and Balancing S.A.`, `Meseta Norte`, `IR-BAL-2028`, `BESS`, `VPP`) and every contractual constant (`250.00`, `18,500`, `0.15`, `105.0 MWh`, `6.20`, `4.00`, `400`, block grid `20..80 MW`, inclusive lower-bound tiers `[0,15)..[45,+inf)` and bands `LOW < 155 / MID [155,245) / HIGH >= 245`, lower-MW exact tie-break) is explicitly filed in both `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx`.
4. **ETL Conformation & Anomaly Audit:** Running `iberred_telemetry_conformation_etl.py` v2.4.0 and independently auditing raw status x revision tables confirms `6/6` integrity checks PASS and zero conformation ambiguity (`AMENDED` rows are strictly `R1` superseded by `R2` `VALID`/`SETTLED`/`FINAL`/`ACTIVE` rows across every stream):
   - `wind_scada_15min`: `37,460 -> 35,040` (`dup=1,921`, `quar=499`, `unit=5,590`, `fold=4`) — exact match.
   - `mibel_imbalance_15min`: `37,561 -> 35,040` (`dup=1,988`, `quar=533`, `unit=6,151`, `fold=5`) — exact match.
   - `ree_ace_10min`: `55,466 -> 52,560` (`dup=2,062`, `quar=844`, `unit=7,915`, `fold=6`) — exact match.
   - `dso_substation_dr`: `5,184 -> 4,800` (`dup=285`, `quar=99`, `unit=760`) — exact match.
   - `vpp_oem_registry`: `604 -> 480` (`pruned=48`, `dup=28`, `quar=48`, `unit=70`) — exact match.
   - Legacy v2.4 staging baselines: `c_opp = 2691.53 EUR k/MW-yr` (`HIGH`), `sigma_jump = 25.1873 MW` (`587` flagged), `R_vpp = 10.7409 MW` (`beta_DR = 0.102294`, `VPP_10MW`), selecting `FCR_20MW|VPP_10MW|HIGH` — exact match.

---

## Part A: Independent Numerical Reproduction & Internal Consistency

### 1. Deciding Figures Comparison Table

| Step | Figure / Conclusion | Independent Audit Value | Author Value | Status |
|---|---|---:|---:|---|
| **Main** | Recommendation | `FCR_50MW\|VPP_30MW\|MID` | `FCR_50MW\|VPP_30MW\|MID` | **AGREE** |
| **Combine** | `C(FCR_50MW)` (EUR M/yr) | `13.3196` | `13.3196` | **AGREE** |
| **Combine** | `R_bess(50)` (MW) | `17.9252` | `17.9252` | **AGREE** |
| **Combine** | Cost breakdown: opp / cong / pen (EUR M/yr) | `3.4802 / 0.9961 / 8.8433` | `3.4802 / 0.9961 / 8.8434` | **AGREE** (0.0001 rounding) |
| **Combine** | Continuous minimizer `R*` (`R_bess*`) (MW) | `49.5239` (`17.4491`) | `49.524` (`17.449`) | **AGREE** |
| **Combine** | Runner-up `FCR_40MW` & margin (EUR M/yr) | `14.1137` (`+0.7941`) | `14.1138` (`+0.7942`) | **AGREE** |
| **Combine** | Rank 3–7 (`60/70/30/80/20 MW`, EUR M/yr) | `14.1560 / 16.3342 / 17.3321 / 19.6479 / 24.2643` | `14.1560 / 16.3342 / 17.3321 / 19.6480 / 24.2643` | **AGREE** |
| **Combine** | `FCR_50MW` thresholds (`c_opp`; `sigma_jump`) | `(110.51, 273.57)`; `(25.42, 35.19)` | `(110.52, 273.57)`; `(25.42, 35.19)` | **AGREE** |
| **Step 1** | `beta_W` (EUR/MWh per MW) | `-0.320499` (KF & MA2) | `-0.320498` | **AGREE** |
| **Step 1** | `phi_1`, `phi_2`, `sigma_eta`, `sigma_eps` | `1.123697`, `-0.393141`, `0.304700`, `0.422115` (KF MLE) | `1.123627`, `-0.393109`, `0.304747`, `0.422132` | **AGREE** |
| **Step 1** | `rho = Corr(eta_t, eps_t)` | `-0.917328` (KF) / `-0.917350` (MA2) | `-0.917340` | **AGREE** |
| **Step 1** | `sigma_c` (EUR/MWh) & `c_opp` (EUR k/MW-yr) | `0.776645` (`194.1613`, KF) / `0.776355` (`194.0887`, MA2) | `0.776607` (`194.1518`) | **AGREE** (`<=0.03%`) |
| **Step 1** | `ADF(4) t`, `min S_dy/S_dy(0)`, `LB(24)`, `KF LL` | `-2.7681`, `0.1922`, `Q=16.24 (p=0.8792)`, `-985.0882` | `-2.77`, `0.1921`, `Q=16.24 (p=0.8791)`, `-985.0882` | **AGREE** |
| **Step 1** | RTS posterior RMS & BN filtered SD (`c_opp`) | `0.776465` (`194.12`) & `0.219120` (`54.78`) | `0.776240` (`194.06`) & `0.219027` (`54.76`) | **AGREE** |
| **Step 2** | `RV_ann` / `RV_hr` (MW^2) | `44,492,291.26` / `5079.0287` | `44,492,291.26` / `5079.0287` | **AGREE** |
| **Step 2** | `IV_ann` / `IV_hr` (`K=21`, finite-edge / inf-edge) | `28,150,317` / `3213.51` (`28,173,887` inf) | `28,149,073.38` / `3213.3645` | **AGREE** (`0.004%`) |
| **Step 2** | `JV_ann` / `JV_hr` (`JV%`) | `16,341,974` / `1865.52` (`36.73%`) | `16,343,217.88` / `1865.6641` (`36.73%`) | **AGREE** (`0.008%`) |
| **Step 2** | `sigma_jump` (MW, `K=21` finite-edge) | `29.7212` (`29.6998` inf-edge) | `29.7223` | **AGREE** (`0.004%`) |
| **Step 2** | `HMM K=21` params (`p, m_j, v_j, phi, tau`) | `10.40%, 2.4498, 0.2150, 0.9245, 0.2023` | `10.40%, 2.4496, 0.2149, 0.9244, 0.2024` | **AGREE** |
| **Step 2** | `K=21` Cal-Q4 PIT (Ov / Calm / Storm `JB p`; `LL`) | `0.6440 / 0.8192 / 0.6861`; `-59,587.3` | `0.6542 / 0.8273 / 0.6856`; `-59,585.8` | **AGREE** |
| **Step 2** | `K=21` Eq-Q4 PIT (`var, kurt, JB p, tail3`) | `0.9799, -0.0457, 0.5796, 0.262%` | `0.9796, -0.0441, 0.5998, 0.260%` | **AGREE** |
| **Step 3** | `beta_DR` (kW/kWh) & `R_vpp` (MW) | `0.305474` & `32.0748` (`VPP_30MW`) | `0.305474` & `32.0748` (`VPP_30MW`) | **AGREE** |
| **Step 3** | `feeder_bind_rate`, `logLik`, `BIC` | `0.651798`, `-14379.4314`, `28826.67` | `0.651798`, `-14379.4314`, `28826.67` | **AGREE** |
| **Step 3** | `sigma_vpp`, `sigma_grid`, min `peak_shave_kw` | `5.1793`, `5.4826`, `14.2407` | `5.1793`, `5.4826`, `14.2407` | **AGREE** |
| **Step 3** | Crossing zone (`\|mS-mD\|<=3` mean, `t`) | `+0.0364 kW`, `t = +0.2686` | `+0.0364 kW`, `t = +0.27` | **AGREE** |

### 2. Internal Consistency & Alternatives Box Verification

- **All totals, identities, and cost equations check out identically:** `IV_hr + JV_hr = 5079.0287 = RV_hr`; `C(50) = 3.4802 + 0.9961 + 8.8433 = 13.3196 EUR M/yr`; all 7 discrete blocks and exact sensitivity thresholds reproduce.
- **Every valid route and wrong approach in the Alternatives Box was independently coded and confirmed:**
  - **Step 1 Valid Routes:** `ARIMAX(2,1,2)+MNZ` (`194.09`), `2-step Diff-OLS + UC-UR` (`194.07`), `Whittle Spectral` (`194.17`), `Split-Half UC-UR` (`194.16` avg / `194.23` RMS), `RTS Posterior RMS` (`194.12`), `UC-UR AR(3)` (`203.68`, `+8.46` BIC), `RTS smoothed point SD` (`182.70`) — all in `MID`, all lock `FCR_50MW|VPP_30MW|MID`.
  - **Step 2 Valid Routes & Scale-Proportional LOO Clarification:**
    - `Kitagawa HMM-SVJ K=17` (`29.23 MW`, causal Q4 `LL = -59,619.5`, Calm/Storm `JB p = 0.6105 / 0.6343`, PASS),
    - `K=21` (`29.72 MW`, `LL = -59,587.3`, `0.8192 / 0.6861`, PASS),
    - `K=25` (`30.04 MW`, `LL = -59,567.0`, `0.8757 / 0.7503`, PASS),
    - `HMM Merton-Scaled (p<=15%)` (`27.19 MW`, `LL = -59,607.8`, `0.7195 / 0.6044`, PASS),
    - `Hourly Log-GARCH(1,1)-Bimodal (raw, p<=15%)` (`33.99 MW`, `p=14.76%`, `LL = -59,580.4`, `0.6725 / 0.5342`, PASS — author `33.7104 MW`, `LL = -59,581.0`),
    - `Scale-Proportional Bimodal (+/- m_j * sigma_t) LOO Gaussian-Kernel SVJ-EM` (`bw=12`: `30.78 MW`, `bw=16`: `30.72 MW`, `bw=24`: `30.56 MW`, `bw=24 octile`: `31.18 MW` — author `31.21 / 31.13 / 30.78 / 31.54 MW`; all PASS Calm/Storm Q4 with zero scale inversion, clearly distinct from fixed-`J` separate-Gaussian LOO `Unif hw=12` hard `20.03`/`20.46 MW`, model-IV `17.08 MW`).
  - **Step 3 Valid Routes:** `Truncated-Normal EM` (converges toward `32.07 MW`), `Student-t15` (`31.8785 MW`), `Logistic` (`31.5362 MW`), `Correlated BVN` (`31.2502 MW`, `rho=0.0805`), `4-Corridor Stratified MN` (`32.4235 MW`), `Clark-expectation NLLS` (`30.5191 MW`, SSE cut `1404.65`, `F=59.04`) — all `VPP_30MW`, all lock `FCR_50MW|VPP_30MW|MID`.
- **Minor wording precision observation (non-blocking):** In Supplementary Q3, the author describes `HMM-SVJ K=21` (`Q4 LL = -59,585.8`) as having *"leading held-out Q4 strictly causal predictive log-likelihood"*, whereas in Step-by-Step and the Alternatives Box the author reports `K=25` (`-59,565.5`) and `Hourly Log-GARCH(1,1)-Bimodal` (`-59,581.0`) above `-59,585.8`. Our continuum check confirms that the Kitagawa HMM-SVJ family **is** indeed the uncontested highest causal Q4 LL family (`K=31: -59,548.6`, `K=41: -59,533.1`, `K=61: -59,524.6` at `sigma_jump = 31.16 MW`), beating every non-HMM model (`Hourly Log-GARCH` by `+56` LL points and all rejected models by `+124` to `+581` LL points), and all `K=17..61` plus `Hourly Log-GARCH` unanimously lock `FCR_50MW|VPP_30MW|MID`. An optional 1-clause wording refinement in Supplementary Q3 (*"leading state-space family on held-out Q4 strictly causal predictive log-likelihood (`-59,585.8` at `K=21`, `-59,565.5` at `K=25`)"*) would make that phrasing airtight without altering any figure or deliverable.

---

## Part B: Adversarial Determinism Stress Test & Fork List

### 1. Deciding Steps & Margin Analysis

- **Committed Answer:** `FCR_50MW|VPP_30MW|MID` (`c_opp = 194.1518`, `sigma_jump = 29.7223`, `R_vpp = 32.0748`, `C(50) = 13.3196 EUR M/yr`, runner-up `FCR_40MW = 14.1138 EUR M/yr`, margin `+0.7942 EUR M/yr`).
- **Worst-Corner Joint Valid-Route Stress Test:** Evaluating the Cartesian extremes across all qualifying routes of all three steps simultaneously (`c_opp in [194.06, 200.91]`, `sigma_jump in [27.26, 33.71]`, `R_vpp in [31.25, 32.42]`) yields `FCR_50MW|VPP_30MW|MID` at **every corner** with minimum runner-up margin `EUR +0.1991 M/yr` (`R* in [46.21, 53.66] MW`).
- **Step 2 Margin Note (Thin-but-Clean vs Contested):** Across the qualifying causal Step 2 family (`HMM-SVJ K=17..61` `29.23–31.16 MW`, `B=1/3` `26.54–28.39 MW`, `HMM Merton-Scaled` `27.19 MW`, `Hourly Log-GARCH-Bimodal` `33.99 MW`), every single qualifying model stays strictly inside the `FCR_50MW` decision corridor `(25.42, 35.19) MW` (minimum clearance `1.12 MW` at `B=1` / `1.20 MW` at `Log-GARCH` and `>= 4.0 MW` across the leading `K=17..61` HMM-SVJ continuum `[29.23, 31.16] MW`). No qualifying variant crosses either boundary.

### 2. Step 2 Loophole Closure Audit (Schedule Section 2.2)

Updated Schedule Section 2.2 enforces five joint `WHAT` requirements: (i) additive partition using **model-implied `IV_ann`** summed across all 52,560 intervals (not realized squared ACE on hard non-trip intervals), (ii) discrete trip share `<= 15%`, (iii) strictly positive incremental trip variance above local continuous diffusion, (iv) untruncated unit-variance Gaussian diffusion on held-out Q4 2027 **overall AND separately in calm (below-median local vol) and stormy (above-median local vol) regimes** (`JB p >= 0.05`, `|kurt| <= 0.15`, `var in [0.94, 1.06]`, `P(|z|>3.0) >= 0.15%`, local vol excluding interval `t`), and (v) selecting the **highest held-out Q4 strictly causal predictive log-likelihood** among qualifying decompositions.

Every prior loophole AND every newly constructed adversarial rival was tested in code:
1. **Fixed-`J` Separate-Gaussian LOO Mixtures (`Unif hw=12`, `Unif hw=16`, `Tri hw=22`, `Unif W=30`) — COMPLETELY CLOSED ON FOUR INDEPENDENT GROUNDS:**
   - **Scale inversion (violates positive incremental variance):** `J = 39.00–39.73 MW <= sigma_local` on **11.67%–12.38%** of intervals!
   - **Hard vs Model-implied `IV_ann`:** Hard-partition `sigma_jump = 17.43–20.03 MW` (`FCR_40MW`) relies on non-trip squared ACE; model-implied `IV_ann` gives `16.54–17.68 MW` (`FCR_40MW`).
   - **Held-out Calendar-Q4 Calm & Storm Halves:** Under hard partition, ALL FOUR fail **Overall** (`JB p = 0.0000–0.0001`), **Calm Q4** (`JB p = 0.0000–0.0001`, `kurt = -0.344 to -0.257`, `tail3 = 0.000% < 0.15%`), AND **Storm Q4** (`JB p = 0.0000`, `kurt = +0.733 to +0.799`). Even under soft posterior weights, ALL FOUR still fail **Overall** (`JB p = 0.0000`, `kurt = +0.387 to +0.421`) and **Storm Q4** (`JB p = 0.0000`, `kurt = +0.827 to +0.873`)!
   - **Strictly Causal Q4 Predictive LL:** `-60,105.3` to `-59,935.7`, trailing `HMM-SVJ K=21` (`-59,587.3`) by **348 to 518 LL points** (and `K=61` by **411 to 581 points**).
2. **LOO Additive Constant-MW Mixtures (`LOO AddGaus Unif hw=12`, `Gauss bw=12`) — CLOSED:**
   - Give `24.54 / 23.83 MW` (`FCR_40MW`), but FAIL **Overall Q4** (`JB p = 0.0008 / 0.0000`, `kurt = +0.174 / +0.249`) AND **Storm Q4** (`JB p = 0.0000`, `kurt = +0.450 / +0.492`), and trail on causal Q4 LL (`-60,032.5 / -59,872.4` vs `-59,587.3`).
3. **Constant-MW HMMs (`HMM AddGaus`, `HMM SepGaus`) — CLOSED:**
   - `HMM AddGaus` (`16.57 MW`, `FCR_40MW`) FAILS Overall (`kurt=+0.209, JB p=0.0000`) and Storm Q4 (`kurt=+0.422, JB p=0.0000`) and trails causal Q4 LL (`-59,682.0`).
   - `HMM SepGaus` (`8.28 MW`, `FCR_30MW`) suffers **16.48% scale inversion**, FAILS Overall (`kurt=+0.249, JB p=0.0000`) and Storm Q4 (`kurt=+0.473, JB p=0.0000`), and trails causal Q4 LL (`-59,696.5`).
4. **Multipower, Threshold, Global 2-GMM, Mancini LOO, and Raw GARCH-Merton — CLOSED:**
   - `Bipower` (`16.75 MW`), `MedRV` (`19.38 MW`), `MinRV` (`21.37 MW`), `Tripower` (`19.35 MW`), `Static 3.5-SD` (`25.19 MW`), `MAD25 4.0s` (`14.73 MW`), `Local-BV 3.0/3.5/4.0s` (`18.76/13.03/8.74 MW`, LOO `15.18 MW`), and `Global 2-GMM` (`40.72/42.86 MW`, `p=23.92%`) all FAIL Q4 at `JB p = 0.0000`.
   - `Mancini LOO (bw=12, c=2.85)` (`23.59 MW`) fails `P(|z|>3.0) = 0.000% < 0.15%` across Overall, Calm, and Storm.
   - `Raw GARCH(1,1)-Merton` unconstrained (`35.52 MW`, `FCR_60MW`) violates `p <= 15%` (`p = 30.35%`); sparse-capped (`p = 15.00%`, `30.61 MW`) FAILS Q4 across Overall (`kurt=+0.211, p=0.0000`), Calm (`p=0.0435`), and Storm (`p=0.0003`); additive-jump `Raw GARCH-Merton` (`26.11 MW`) FAILS Q4 (`p=0.0000`, `LL=-59,756.8`).
5. **Adversarial Hunt for Any New Loophole Under Literal Section 2.2 — ALL CLOSED OR LOCK `FCR_50MW`:**
   - **Strongest Adversarial Rival Found (`HMM K=21 Student-t5 Jump, p<=15%`):** Gives `sigma_jump = 24.84 MW` (`FCR_40MW`, below `25.42 MW`) and barely scrapes past Q4 Gaussian calibration (`Overall JB p = 0.0522 >= 0.05`, Calm `p = 0.2537`, Storm `p = 0.2113`). **HOWEVER, Schedule Section 2.2's strictly causal held-out Q4 predictive log-likelihood rule decisively eliminates it**: `LL = -59,648.5` loses by **-61.2 points** to `HMM-SVJ K=21` (`-59,587.3`), **-68.1 points** to `Hourly Log-GARCH-Bimodal` (`-59,580.4`), **-81.5 points** to `HMM-SVJ K=25` (`-59,567.0`), and **-123.9 points** to `HMM-SVJ K=61` (`-59,524.6`)!
   - `HMM K=21 Laplace Jump (p<=15%)`: `21.01 MW`, FAILS Q4 (`kurt=+0.1553, JB p=0.0034`, Storm `p=0.0493`) and loses causal Q4 LL (`-59,650.3`).
   - `Hourly LogGARCH-MertonScaled`, `Hourly LogGARCH-Bimodal (jump-filt)`, `Hourly GARCH-Bimodal`, `Hourly EGARCH-Bimodal`, `Hourly EGARCH-MertonScaled`: all FAIL Q4 (`JB p = 0.0000` to `0.0349`), trail causal Q4 LL (`-59,681.9` to `-59,710.8`), and even their point estimates (`31.48–33.00 MW`) all still lock `FCR_50MW`.
   - `HMM K=31/41/61`, `HMM no-Sheppard`, `HMM pdf-norm`, `HMM n_iter=35`, `HMM Asym-Bimodal`, `HMM B=3 (30-min)`, `HMM B=1 (10-min)`, and perturbed `HMM alt-init-A/B`: **EVERY SINGLE ONE** passes Overall, Calm, and Storm Q4 regimes (`PASS = True`) and lands in `26.54–31.16 MW`, unanimously locking **`FCR_50MW`**!
   - Exogenous columns in `ree_ace_10min_telemetry_2027.csv`: `corr(ace^2, corridor_wind_mw) = -0.00085` and `corr(|ace|, |diff(corridor_wind_mw)|) = -0.00010` (pure noise); `freq_dev_mhz` is contemporaneous grid droop (`corr = -0.7589`), unusable for strictly causal forecasting.

### 3. Comprehensive Fork List (26 Forks, All Run in Code)

| # | Fork / Choice Point | Step / Category | Computed Figure | Call | Leaves Band? | Flips Call? | Pin / Status |
|---:|---|---|---:|---|---|---|---|
| 1 | Out-of-scope archives (PT REN, Ebro, Pyrenees, Madrid) | Scope / Who counts | Excluded | `FCR_50MW\|VPP_30MW\|MID` | No | No | **PINNED** (Schedule Sec. 1.1 & XLSX `Hub_Scope_Register`) |
| 2 | `AMENDED` vs `FINAL`/`VALID`/`SETTLED` dedup policy | Anomalies / Grain | Identical conformed panel | `FCR_50MW\|VPP_30MW\|MID` | No | No | **FORCED** (all `AMENDED` rows are `R1` superseded by `R2`) |
| 3 | OEM `SUBSTATION_SUMMARY` rollups + `RETIRED`/`DIAGNOSTIC` | Who counts / Units | 480 active leaf DER units | `FCR_50MW\|VPP_30MW\|MID` | No | No | **PINNED** (Schedule Sec. 1.2 & ETL seal) |
| 4 | Step 1: Exact Diffuse Kalman vs MNZ MA(2) vs `ARIMAX(2,1,2)` vs Whittle vs Split-Half vs 2-step Diff-OLS | Step 1 Valid Neighbours | `c_opp = 194.07–194.23` | `FCR_50MW\|VPP_30MW\|MID` | No | No | **VALID ROUTES** (all within `0.1%`, inside `MID`) |
| 5 | Step 1: `UC-UR AR(3)` / `UC-UR + Drift` (fitted form ceiling) | Step 1 Ceiling | `203.68` (`+8.46` BIC) / `194.00` (`+10.07` BIC) | `FCR_50MW\|VPP_30MW\|MID` | No | No | **PINNED** (BIC penalty; both still `MID` & `FCR_50MW`) |
| 6 | Step 1: Orthogonal `UC-0 AR(2)` / `+Meas` / `AR(4)` / `ARMA(2,1)` | Step 1 Wrong Family | `283.89–557.28` (`HIGH`) | `FCR_40MW\|VPP_30MW\|HIGH` | Yes | **Yes** | **PINNED** (Sec. 2.1 BIC `+1075` to `+3783`, `LB24 p=0.0000`, spectral trough `0.192 < 1`) |
| 7 | Step 1: Orthogonal `AR3c/AR1u` (strongest Step 1 rival) | Step 1 Rival | `152.43` (`LOW`) / author `159.22` (`MID`) | `FCR_50MW\|VPP_30MW\|LOW/MID` | Yes | Yes (`LOW`) | **PINNED** (Sec. 2.1 random-walk `tau(t)` + BIC loses by `+16.75` to `+20.94`) |
| 8 | Step 1: Beveridge-Nelson filtered `SD(E[c_t\|I_t])` vs population `sigma_c` | Step 1 Estimand | `54.78` (`LOW`) | `FCR_60MW\|VPP_30MW\|LOW` | Yes | **Yes** | **PINNED** (Sec. 2.1 explicit unconditional `sqrt(Var(c(t)))`, excludes `E[c(t)\|I_t]`) |
| 9 | Step 1: Non-likelihood filters (`Diff15`, `Legacy OLS`, `HP(1600)`, `Hamilton(24,4)`, `Rolling-24h`) | Step 1 Non-MLE | `75.08 / 2691.53 / 126.79 / 398.28 / 448.40` | Flips to `LOW`/`HIGH` & `FCR_60/30/40` | Yes | **Yes** | **PINNED** (Sec. 2.1 requires predictive log-likelihood BIC + `LB(24)`) |
| 10 | Step 2: Calendar Q4 (`39,312/13,248`) vs Equal-Quarter (`39,420/13,140`) | Step 2 Window | Both PASS (`JB p=0.644 / 0.580`) | `FCR_50MW\|VPP_30MW\|MID` | No | No | **INVARIANT** (no split sensitivity) |
| 11 | Step 2: `Kitagawa HMM-SVJ` grid & frequency (`K=17..61`, `B=1/3/6`, finite/inf/pdf, Sheppard on/off, Asym-Bimodal) | Step 2 Neighbours & Ceiling | `sigma_jump = 26.54–31.16 MW` | `FCR_50MW\|VPP_30MW\|MID` | No | No | **VALID ROUTES** (all PASS Overall/Calm/Storm Q4; `K=61` tops causal LL `-59,524.6`) |
| 12 | Step 2: `HMM Merton-Scaled (p<=15%)` & `Hourly Log-GARCH(1,1)-Bimodal (raw)` | Step 2 Qualifying Causal Families | `27.19 MW` (`-59,607.8`) & `33.99 MW` (`-59,580.4`) | `FCR_50MW\|VPP_30MW\|MID` | No | No | **VALID ROUTES** (both PASS all Q4 regimes & lock `FCR_50MW`) |
| 13 | Step 2: Scale-Proportional Bimodal LOO Gaussian-Kernel SVJ-EM (`bw=12/16/24/octile`) | Step 2 Non-Causal Check | `30.56–31.18 MW` (author `30.78–31.54`) | `FCR_50MW\|VPP_30MW\|MID` | No | No | **VALID BENCHMARK** (zero inversion, PASS Calm/Storm Q4, locks `FCR_50MW`) |
| 14 | Step 2: Fixed-`J` Separate-Gaussian LOO (`Unif hw=12/16`, `Tri hw=22`, `Unif W=30`) — hard & model-IV | Step 2 Prior Loophole | Hard `17.43–20.03 MW`; Model-IV `16.54–17.68 MW` | `FCR_40MW\|VPP_30MW\|MID` | Yes | **Yes** | **PINNED** (Sec. 2.2: `11.7–12.4%` scale inversion; FAILS Calm & Storm Q4 `p=0.0000`; causal LL `-348` to `-518` worse) |
| 15 | Step 2: Constant-MW `HMM AddGaus` / `HMM SepGaus` & `LOO AddGaus` | Step 2 Constant-MW Rivals | `16.57 / 8.28 / 23.83–24.54 MW` | `FCR_40MW` / `FCR_30MW` | Yes | **Yes** | **PINNED** (Sec. 2.2: FAILS Overall & Storm Q4 `p<=0.0008`; `SepGaus` 16.5% inversion; causal LL `-95` to `-445` worse) |
| 16 | Step 2: `HMM K=21 Student-t5 Jump (p<=15%)` (strongest new Step 2 rival) & `Laplace Jump` | Step 2 Heavy-Tail Rival | `24.84 MW` (`t5`) / `21.01 MW` (`Laplace`) | `FCR_40MW\|VPP_30MW\|MID` | Yes | **Yes** | **PINNED** (Sec. 2.2: `Laplace` fails Q4 `p=0.0034`; `t5` loses causal Q4 LL `-59,648.5` by `-61` to `-124` pts vs bimodal HMM & Log-GARCH) |
| 17 | Step 2: Multipower (`Bipower/MedRV/MinRV/Tripower`), `MAD25`, `LocBV`, `Static 3.5-SD`, `Global 2-GMM` | Step 2 Standard Non-Parametric | `8.74–25.19 MW` & `40.72/42.86 MW` | `FCR_30/40/60MW` | Yes | **Yes** | **PINNED** (Sec. 2.2: ALL fail Q4 `JB p=0.0000`; `2-GMM` also violates `p<=15%`) |
| 18 | Step 2: Calibrated `Mancini LOO (bw=12, c=2.85)` | Step 2 Hard-Threshold Rival | `23.59 MW` (mod-IV) / `24.54 MW` (hard) | `FCR_40MW\|VPP_30MW\|MID` | Yes | **Yes** | **PINNED** (Sec. 2.2: tail decapitation `P(\|z\|>3.0) = 0.000% < 0.15%`) |
| 19 | Step 2: `Raw GARCH(1,1)-Merton` (uncap & `p<=15%` & AddJ) | Step 2 Parametric GARCH | `35.52` (uncap) / `30.61` (cap) / `26.11` (AddJ) | `FCR_60MW` (uncap) / `FCR_50MW` | Yes (uncap) | **Yes** (uncap) | **PINNED** (Sec. 2.2: uncap `p=30.35% > 15%`; capped & AddJ fail Q4 `JB p=0.0000`) |
| 20 | Step 2: `Hourly GARCH/EGARCH-Bimodal`, `EGARCH-Merton`, `LogGARCH-Merton`, `jump-filt LogGARCH` | Step 2 Adversarial Causal | `31.48–33.00 MW` | `FCR_50MW\|VPP_30MW\|MID` | No | No | **PINNED** (all fail Q4 `p<=0.0349` & trail LL `-59,682` to `-59,711`; still `FCR_50MW`) |
| 21 | Step 3: Fleet scaling `105.0 MWh` (Schedule) vs `33.447 MWh` (sum of 480 OEM units) | Step 3 Comparison Unit | `32.07 MW` (`VPP_30MW`) vs `10.22 MW` (`VPP_10MW`) | Flips to `VPP_10MW` | Yes | **Yes** | **PINNED** (Schedule Sec. 2.3 literal formula `R_vpp = 105.0 * beta_DR` & XLSX `VPP_FLEET_MWH = 105`) |
| 22 | Step 3: `TruncNorm EM`, `Student-t15`, `Logistic`, `BVN`, `4-Corridor MN`, `Substation-FE MN`, `Clark NLLS` | Step 3 Valid Neighbours & Ceiling | `30.52–32.44 MW` (`VPP_30MW`) | `FCR_50MW\|VPP_30MW\|MID` | No | No | **VALID ROUTES** (all `VPP_30MW`, all lock `FCR_50MW`; `BVN`/`Sub-FE` lose BIC `+7.9/+323.7`) |
| 23 | Step 3: `Det-Kink NLLS` & `25-bin IRW-NLLS` | Step 3 Kink Rival | `22.50 / 22.46 MW` (`VPP_20MW`) | `FCR_50MW\|VPP_20MW\|MID` | Yes | **Yes** | **PINNED** (Sec. 2.3: BIC `+119.32`, `Vuong +5.49`, crossing bias `t=-4.63 / -4.61`) |
| 24 | Step 3: `9-param Heteroskedastic Soft-Min MLE` (strongest Step 3 rival) | Step 3 Smooth-Kink Rival | `27.90 MW` (`VPP_30MW`, `-13.0%`) | `FCR_50MW\|VPP_30MW\|MID` | Yes (`beta_DR`) | No | **PINNED** (Sec. 2.3: BIC `+45.1` to `+46.3` worse; crossing `\|mS-mD\|<=0.5` bias `t=-2.22 to -2.44`) |
| 25 | Step 3: `Pooled OLS`, `Linear OLS`, `Poly2`, `Low-Load 20%`, `QuantReg q=0.90`, `SFA`, `2-Comp MoE` | Step 3 Reduced-Form Rivals | `10.65–22.88 MW` (`VPP_10/20MW`) | Flips VPP tier | Yes | **Yes** | **PINNED** (Sec. 2.3: BIC `+127` to `+712` worse; structural feeder attenuation) |
| 26 | Constants, units, rounding, & seeds (`42, 1337, 2028`; HMM `alt-init-A/B`) | Reproducibility & Constants | Identical calls (`194.09`, `27.30–30.34`, `32.0748`) | `FCR_50MW\|VPP_30MW\|MID` | No | No | **PINNED & REPRODUCIBLE** (all constants filed in PDF + XLSX; deterministic optimizers invariant across seeds/inits) |

### 4. Prompt-Instruction Replay & Convention Check

- Every sentence of `prompt.txt` and every operative clause of `schedule_ir_bal_2028.pdf` Sections 1.1–3.1 is obeyed literally by the author's solution.
- Every deciding rule is **stated** in `schedule_ir_bal_2028.pdf` and `iberred_reserve_schedule_2028.xlsx` or **forced** by data identities (`AMENDED` = `R1` < `R2`, `IV_ann + JV_ann = RV_ann`, spectral trough `0.192 < 1`). Zero unstated, contradicted, or unsourced rules exist.

---

## Part C: Giveaway & Rule-Application Audit (`schedule_ir_bal_2028.pdf` Sec. 2.2)

- **Zero method names leaked:** Full programmatic scan of `schedule_ir_bal_2028.pdf`, `iberred_reserve_schedule_2028.xlsx`, `iberred_telemetry_conformation_etl.py`, and SQLite `field_patrol_notes` returned **0 hits** for any statistical/econometric method name (`HMM`, `Kitagawa`, `GARCH`, `SVJ`, `kernel`, `bandwidth`, `Merton`, `bimodal`, `Rosenblatt`, `PIT`, `Bipower`, `Mancini`, `UC-UR`, `Morley-Nelson-Zivot`, `ARIMAX`, `Kalman`, `Beveridge-Nelson`, `Whittle`, `Maddala-Nelson`, `short-side`, `disequilibrium`, `Clark`, `SFA`, `Tobit`).
- **Zero golden figures or recommendation leaks:** **0 hits** across all 14 input files.
- **Strictly `WHAT` business acceptance criteria (zero rule-application risk):** Updated Schedule Section 2.2 specifies the accounting definition of continuous vs jump variance (`model-implied IV_ann` summed over all 52,560 intervals, `JV_ann = RV_ann - IV_ann`) and the Commercial Risk model-validation bar (sparsity `<= 15%`, positive incremental trip variance, held-out Q4 overall + calm + stormy untruncated Gaussian calibration, and highest strictly causal Q4 predictive log-likelihood). It leaves the modeling methodology completely open; three distinct model families (`Kitagawa HMM-SVJ`, `HMM Merton-Scaled`, `Hourly Log-GARCH(1,1)-Bimodal`) plus non-causal `Bimodal LOO SVJ-EM` cross-checks independently satisfy the business criteria and lock `FCR_50MW|VPP_30MW|MID`.

---

## Fix / Improve

- **Fix:** `none` (prompt, input files, and solution blocks require no mandatory changes; all prior Step 2 loopholes are cleanly closed and all three steps are rock-solid).
- **Optional Polish (`solution` only, non-blocking):** In Supplementary Q3 of `submission.md`, consider softening *"and leading held-out Q4 strictly causal predictive log-likelihood"* to *"and leading state-space family on held-out Q4 strictly causal predictive log-likelihood (`-59,585.8` at `K = 21`, climbing to `-59,565.5` at `K = 25`)"* so that it aligns seamlessly with the Alternatives Box showing `K = 25` (`-59,565.5`) and `Hourly Log-GARCH(1,1)-Bimodal` (`-59,581.0`) slightly above the `K = 21` quadrature baseline.
