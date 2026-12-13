# ag_task14: Torrens Valley Energy Co-operative Ltd FY2028-FY2031 Unrecovered Distribution Loss Ratio Statutory Reopener Trigger

## Stump core

```
=== ag_task14 v3 (Torrens Valley Energy Co-operative Ltd) seed=143028 ===
First Reopener Year: FY2029 | Cartesian flips: 0/216
  FY2028: golden= 7.29% truth= 7.30% | dropS1= 6.75% dropS2= 6.05% dropS3= 5.47% rig= 3.72%
  FY2029: golden= 8.77% truth= 8.79% | dropS1= 8.00% dropS2= 7.29% dropS3= 6.77% rig= 4.54%
  FY2030: golden=10.50% truth=10.52% | dropS1= 9.73% dropS2= 8.15% dropS3= 7.91% rig= 4.86%
  FY2031: golden=11.35% truth=11.37% | dropS1=10.61% dropS2= 8.89% dropS3= 8.17% rig= 5.05%
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| FY2028 | 8.5 | 7.289 | 0.171 | 3.722 | 3.067 | 3.722 | forced |
| FY2029 | 8.5 | 8.775 | 0.235 | 4.541 | 3.697 | 4.541 | S1 |
| FY2030 | 8.5 | 10.50 | 0.238 | 4.861 | 3.693 | 4.861 | S2 |
| FY2031 | 8.5 | 11.35 | 0.236 | 5.054 | 3.676 | 5.054 | S3 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_RenewalRate_yr | 1 | 0.1918 | 0.1764 to 0.2071 | moves | - | - | lost |
| S1_Evault_FY2029_GWh | 1 | 69.93 | 64.33 to 75.52 | moves | - | - | lost |
| S1_Evault_FY2031_GWh | 1 | 74.72 | 68.74 to 80.69 | moves | - | - | lost |
| S2_Ehub_FY2029_GWh | 2 | 44.63 | 43.07 to 46.19 | - | moves | - | lost |
| S2_Ehub_FY2030_GWh | 2 | 68.93 | 66.52 to 71.35 | - | moves | - | lost |
| S2_Ehub_FY2031_GWh | 2 | 75.44 | 72.80 to 78.08 | - | moves | - | lost |
| S3_Vtx_kW2 | 3 | 1222 | 1180 to 1265 | - | - | moves | lost |
| S3_Etx_FY2029_GWh | 3 | 53.50 | 51.63 to 55.38 | - | - | moves | lost |
| S3_Etx_FY2031_GWh | 3 | 99.66 | 96.17 to 103.2 | - | - | moves | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (FY2029) | 100 |
| 1 lost alone | wrong (FY2030) | 60 |
| 2 lost alone | wrong (FY2031) | 60 |
| 3 lost alone | wrong (NO_REOPENER) | 60 |
| 1 and 2 lost | wrong | 35 |
| 1 and 3 lost | wrong | 35 |
| 2 and 3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong (NO_REOPENER) | 10 |
| rigorous standard route | wrong (NO_REOPENER) | 10 |
| calibrated run route | wrong (NO_REOPENER) | 10 |
| cutoff run route | wrong (NO_REOPENER) | 10 |
| generous run route | wrong (FY2028) | 10 |
| hedge run route | wrong (NO_REOPENER) | 10 |

CORE PASS level 5 ag_task14 (5/5 consecutive seeds 143028 to 143032 pass with 0/216 Cartesian flips).

Unobserved part: The decision quantity is the first fiscal year in FY2028 to FY2031 when Torrens Valley Energy Co-operative Ltd crosses its 8.50% statutory Unrecovered Distribution Loss Ratio (ULR) reopener ceiling, defined by the non-additive ratio `ULR(y) = [E_vault(y) + E_tx(y) + E_hub(y) + 18.00] / [E_gross_sales(y) - E_hub(y)] * 100%`. Three physical quantities are never directly observed in any single table: (1) the unobserved vault soil/corrosion frailty distribution `Z_v` that drives steady-state in-vault cable-joint renewal rates under continuous socket replacement (`E_vault(y)`), (2) the causal telemetry-outage unbilled leakage rates of the two non-piloted AMI settlement engines `EMBED_NET` and `SOLAR_EXPORT` during unconfounded outages (`E_hub(y)`), and (3) the true individual distribution-transformer hourly load variance `V_tx` across 360 unmonitored pole/pad transformers (`E_tx(y)`).

Instruments:
- `mv_vault_joint_lifecycle_2016_2027.sqlite`: observes 7,200 original-cohort MV cable joints grouped into 900 vaults (8 sibling joints per vault, installed 2016 to 2021, followed through 2027-12-31). Blind spot: marginal pooling ignores vault clustering and shows attenuated Weibull shape `k_marg = 1.608`, filing `r = 0.1467/yr` (`E_vault(FY2029) = 53.50 GWh`) instead of the shared-frailty in-vault renewal rate `0.1918/yr` (`69.93 GWh`).
- `ami_hub_pilot_2026.csv` + `ami_hub_settlement_events_2025_2027.ndjson`: the 2026 randomized pilot cleanly measures `RETAIL_CIS` leakage (`5.2%`) but never paused `EMBED_NET` or `SOLAR_EXPORT`. Blind spot: applying the RCT alone files `7.38 GWh` in FY2029; transporting `5.2%` uniformly across all three engines files `15.18 GWh`; regressing unplanned `FULL_HUB_OUTAGE` events suffers `-60%` storm-blackout confounding and files `19.00 GWh` (against golden `44.63 GWh`).
- `feeder_hourly_scada_2025_2027.csv`, `lateral_recloser_telemetry_2025_2027.csv`, and `premise_ami_sample_2025_2027.csv`: observe aggregate feeder loads (30 transformers), lateral recloser loads of varying sizes `m_s in {3,4,5,5,6,7}`, and an unlinked 240-premise AMI sample (feeder ID only). Blind spot: no transformer-level meters exist; feeder scaling assumes `V_tx = 0` (`E_tx(FY2029) = 8.18 GWh`), lateral averaging takes `V_lat = 238 kW^2` (`10.94 GWh`), and 24-premise i.i.d. CLT takes `24 * Var(prem) = 132 kW^2` (`9.04 GWh`) against true `V_tx = 1,222.3 kW^2` (`53.50 GWh`).

Referee: Each step has an internal structural falsification check that never observes the FY2028 to FY2031 target: (1) within-vault vs pooled failure overdispersion and frailty likelihood-ratio test (`LRT = 6,791`, vault count variance-to-mean ratio >> 1), (2) `RETAIL_CIS` RCT benchmark (`5.2%`) refuting storm-confounded `FULL_HUB_OUTAGE` OLS (`~2.2%`, `>15 sigma` gap) while validating scheduled `ADAPTER_PATCH` windows (`~5.2%`), and (3) exact finite-population variance reconstruction across lateral sizes `m_s = 3..7` (`Var(r_sh) = (1/m_s - 1/30) * V_tx`). Composite falsification error: golden `0.0056` vs hurried `0.784`, one-fact `0.700`, rigorous `0.602`.

Strongest standard route:
- `FY2029`: marginal Weibull MLE on clean cable-joint cohort (`53.50 GWh`, ULR `8.00% < 8.50%`), refuted by vault sibling clustering (`LRT = 6,791`) in `mv_vault_joint_lifecycle_2016_2027.sqlite`.
- `FY2030`: clean 2026 RCT rate (`5.2%`) transported uniformly across all three AMI settlement engines (`20.56 GWh`, ULR `8.15% < 8.50%`), refuted by `ADAPTER_PATCH` windows in `ami_hub_settlement_events_2025_2027.ndjson`.
- `FY2031`: empirical lateral-spur variance (`238 kW^2`) plugged into Schedule quadratic/overload equation (`24.63 GWh`, ULR `8.17% < 8.50%`), refuted by `1/m_s - 1/30` variance scaling across lateral sizes `{3,4,5,5,6,7}` in `lateral_recloser_telemetry_2025_2027.csv`.

Said out loud:
- `S1`: Unobserved vault soil and corrosion frailty masks steep individual MV cable-joint wear-out behind declining marginal survival; fit a shared-frailty survival model across vault sibling clusters to compute the true in-vault renewal failure rate (4 dependent steps remain: extract conformed SQLite cohort, fit shared-frailty likelihood, evaluate Jensen expectation `E[Z^(1/k)] / (lam * Gamma(1+1/k))`, project FY2028-FY2031 fleet fault energy; one-fact marginal Burr-XII still scores 0% of Step 1).
- `S2`: The 2026 randomized telemetry pilot paused only the retail billing engine while unplanned hub outages are storm-confounded; identify embedded-network and solar-export leakage rates from unconfounded adapter-patch windows validated against the pilot (4 dependent steps remain: conform NDJSON & pilot streams, benchmark hub-outage vs patch windows on `RETAIL_CIS` RCT, estimate per-engine patch slopes with storm controls, project FY2028-FY2031 3-engine leakage; storm-confounded hub OLS still scores 0% of Step 2).
- `S3`: Distribution transformers are unmonitored and share local neighborhood load variance; deconvolve true transformer-grain variance via finite-population-corrected scaling across lateral recloser sizes rather than lateral averaging or i.i.d. premise resampling (4 dependent steps remain: align feeder and lateral SCADA, demean lateral-per-tx deviations against feeder-per-tx means, fit variance scaling against `(1/m_s - 1/30)`, integrate hourly normal-exceedance quadratic and thermal-overload loss; 24-premise i.i.d. CLT still scores 0% of Step 3).

Worth:
- `S1` on `FY2029`: worth `0.774 pp` (`3.3x` family spread `0.235 pp`), band `S1_Evault_FY2029_GWh = 64.33 to 75.52 GWh` (marginal Weibull `53.50 GWh`, outside band by `10.8 GWh`).
- `S2` on `FY2030`: worth `2.35 pp` (`9.9x` family spread `0.238 pp`), band `S2_Ehub_FY2030_GWh = 66.52 to 71.35 GWh` (uniform RCT `20.56 GWh`, outside band by `46.0 GWh`).
- `S3` on `FY2031`: worth `3.18 pp` (`13.5x` family spread `0.236 pp`), band `S3_Etx_FY2031_GWh = 96.17 to 103.2 GWh` (lateral variance `24.63 GWh`, outside band by `71.5 GWh`).

Regimes: `S1` frailty homogeneity is refuted across all 900 vaults (`LRT = 6,791`) and holds identically across all 4 SA zones (`Adelaide Hills`, `Barossa`, `Fleurieu`, `Eyre`); `S2` storm confounding is refuted on `RETAIL_CIS` where the RCT exists and transfers to `EMBED_NET` and `SOLAR_EXPORT` via the shared storm-outage mechanism (`ADAPTER_PATCH` holds across all 12 feeders); `S3` finite-population variance scaling is verified across all 6 lateral sizes `m_s in {3,4,5,5,6,7}` and all 12 feeders, while single-premise variance fails because intra-transformer correlation `rho_tx ~ 0.38` violates i.i.d. aggregation.

Sharp:
- `S1`: (1) Estimator choice (shared-frailty in-vault renewal vs marginal survival), (2) Refuted by sibling clustering in `mv_vault_joint_lifecycle_2016_2027.sqlite`, (3) Non-monotonic Jensen uplift from `k > 1` + `Z_v`, (4) Six shared-frailty variants span `0.186` to `0.203/yr`, all filing `FY2029`, (5) Over-estimation (`1.55x`) flips `FY2028` early.
- `S2`: (1) Identification choice (RCT-validated `ADAPTER_PATCH` per engine vs uniform RCT transport or storm-confounded `FULL_HUB_OUTAGE` OLS), (2) Refuted by `RETAIL_CIS` RCT calibration gap `>15 sigma`, (3) Enters BOTH numerator and denominator of `ULR(y)`, (4) Six unconfounded patch estimators agree within `<1.5%`, all filing `FY2029`, (5) Over-estimation (`1.65x`) flips `FY2028` early.
- `S3`: (1) Spatial support deconvolution (finite-population-corrected lateral variance components vs lateral averaging or i.i.d. premise CLT), (2) Refuted by `(1/m_s - 1/30)` variance proportionality across `m_s = 3..7`, (3) Drives nonlinear thermal-overload expectation `E[max(0, L - 74)^2]`, (4) Six spatial-variance estimators agree within `<1.5%`, all filing `FY2029`, (5) Over-estimation (`1.95x`) flips `FY2028` early.

Earns: Golden `100`; any 1 hard step lost `60`; any 2 hard steps lost `35` (<= 45); reflex route `10` (<= 35); rigorous standard route `10` (<= 45); calibrated `10`, cutoff `10`, generous `10`, hedge `10` (all <= 45).

## Build brief

World: Torrens Valley Energy Co-operative Ltd (South Australia member-owned electricity distribution co-operative covering Adelaide Hills, Barossa, Fleurieu, and Eyre zones; currency AUD; as-of date 2028-02-14). Operations run on `Australia/Adelaide` local time (ACST `+09:30` / ACDT `+10:30` half-hour DST offset) and conform raw SQLite, NDJSON, and CSV extracts through a 1,100-line stdlib staging ETL (`torrens_energy_balance_etl.py`).

Frozen: `SEED = 143028`; `ULR_LINE_PCT = 8.50`; `E_CORE_FIXED_GWH = 18.00`; `E_GROSS_SALES_GWH = {FY2028: 2050, FY2029: 2165, FY2030: 2295, FY2031: 2435}`; Step 1 `N_VAULTS = 900`, `SOCKETS_PER_VAULT = 8`, `S1_ALPHA_TRUE = 0.42`, `S1_K_TRUE = 3.00`, `S1_LAM_TRUE = 4.50`, `S1_MWH_PER_FAULT = 25.0`, `S1_ACTIVE_SOCKETS = {9600, 14600, 15200, 15600}`; Step 2 `S2_RATES_TRUE = {RETAIL_CIS: 0.052, EMBED_NET: 0.215, SOLAR_EXPORT: 0.290}`, `S2_EXPOSED_GWH` per year/engine; Step 3 `N_FEEDERS = 12`, `TX_PER_FEEDER = 30`, `LATERAL_SIZES = [3,4,5,5,6,7]`, `N_PREM_PER_TX = 24`, `S3_SIGMA_T = 1.42`, `S3_SIGMA_P = 1.62`, `S3_C_TX_KW = 74.0`, `S3_C_CU = 0.00110`, `S3_C_OV = 0.0720`, `S3_MEAN_KW = {44.0, 47.2, 54.0, 60.5}`, `S3_AMP_KW = 15.0`; golden estimators and all 216 variant combinations in `core.py` (0/216 flips).

Files:
1. `schedule_tvec_ulr_2028.pdf` (2-3 pages, LibreOffice Writer via `officepdf.py`, signed by Travis Chavez, 2028-02-10): governing regulatory schedule defining FY2028-FY2031 scope, 8.50% ULR ceiling, telemetry conformation conventions, and WHAT definitions for `E_vault(y)`, `E_hub(y)`, `E_tx(y)`, and `ULR(y)` (zero HOW hints or file inventories).
2. `torrens_energy_balance_etl.py` (~1,120 lines, pure Python stdlib, Jim Andrade): full operational ETL staging SQLite, NDJSON, and CSV exports, handling ACST/ACDT DST alignment, 16-bit sequence wraparound, unit scaling, diagnostic frame quarantine, and containing a subtle 1-line `EpochWatermarkGuard` whose removal exits 0 silently while triggering 4 silent data-flow failures across the 4 streams (stale backfill overwrite, dropped rollover rows, duplicated DST-fold frames, leaked superseded SQLite revisions).
3. `mv_vault_joint_lifecycle_2016_2027.sqlite` (SQLite DB): `vault_registry` (900 vaults), `mv_joint_install_events` (~7,650 raw -> 7,200 staged original-cohort joints), `vault_inspection_notes` (routine patrol logs).
4. `ami_hub_settlement_events_2025_2027.ndjson` (NDJSON): ~6,100 raw -> 5,616 staged engine-feeder-week records across `RETAIL_CIS`, `EMBED_NET`, `SOLAR_EXPORT`.
5. `ami_hub_pilot_2026.csv` (CSV): ~275 raw -> 240 staged 2026 randomized `RETAIL_CIS` pilot feeder-weeks.
6. `feeder_hourly_scada_2025_2027.csv` (large messy CSV #1): ~28,150 raw -> 26,280 staged feeder-hour SCADA intervals.
7. `lateral_recloser_telemetry_2025_2027.csv` (large messy CSV #2): ~28,050 raw -> 26,280 staged feeder-hour 6-lateral recloser telemetry rows.
8. `premise_ami_sample_2025_2027.csv` (large messy CSV #3): ~27,800 raw -> 26,400 staged unlinked premise AMI intervals (`feeder_id` only).
9. `tvec_fy2028_2031_network_outlook.xlsx` (XLSX via `postprocess.py`, Linda Palmer): FY2028-FY2031 gross sales, fixed core losses, active MV socket schedule, AMI engine exposure outlook, lateral topology (`m_s = [3,4,5,5,6,7]`, `C_tx`, `c_cu`, `c_ov`), and exact 8,760-hour mean transformer load profile `mu_h(y)` per fiscal year.
10. `sa_relay_protection_calibration_2027.csv` (unlabelled distractor #1): zone-substation overcurrent and earth-fault protection relay bench-test logs.
11. `co_op_battery_inverter_warranty_2027.csv` (unlabelled distractor #2): community battery inverter firmware and warranty dispatch register.
12. `sa_streetlighting_luminaire_schedule_2028.xlsx` (unlabelled distractor #3, Christine Clements): public unmetered streetlighting LED luminaire tariff schedule.

Never filed: Any mention of "frailty", "Gamma-Weibull", "Jensen's inequality", "Burr", "storm confounding", "adapter patch identification", "finite-population correction", "variance components", "spatial support", or "change-of-support" in any shipped file; any column holding `Z_v`, `V_tx`, true `lambda_e`, or precomputed losses; any data dictionary, readme, or file whitelist.

Goldens:
- `torrens_fy2028_ulr_reopener_model.xlsx`: Formula-linked workbook normalized via `postprocess.py` opening on `Reopener_Determination` (verdict FY2029, live ULR ratio formula, driver breakdown), with domain-native tabs `Regulatory_Parameters`, `MV_Vault_Reliability`, `AMI_Settlement_Leakage`, `Transformer_Support_Loss`, `ULR_Trajectory_FY28_31`, `ETL_Staging_Control`, and `Method_Notes` (authentic domain-native tabs only).
- `torrens_fy2028_ulr_regulatory_brief.pptx`: 6-slide trustee regulatory briefing deck normalized via `postprocess.py`, opening on Slide 1 with the single-sentence FY2029 reopener call and embedded matplotlib charts for the ULR trajectory, vault wear-out vs marginal survival, 3-engine AMI leakage calibration, and lateral-to-transformer variance scaling.
- `torrens_fy2028_ulr_pipeline.py`: Standalone Python reproduction script invoking `torrens_energy_balance_etl.py` directly on the raw exports and recomputing every FY2028-FY2031 component, ULR ratio, and the FY2029 trigger determination.

Free: Regional feeder names (South Australian geography), routine vault inspection text, benign distractor record texture, chart color palette, and slide layout polish.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Underground MV cable-joint in-vault renewal fault energy loss (FY2028-FY2031) | hard | S1 | Steady-state in-vault renewal rate `0.1918 faults/socket-yr` (`0.1764 to 0.2071`); `E_vault(FY2029) = 69.93 GWh` (`64.33 to 75.52`), `E_vault(FY2031) = 74.72 GWh` (`68.74 to 80.69`) | 25.0 |
| Independent step 2: Three-engine AMI settlement-hub outage unbilled leakage (FY2028-FY2031) | hard | S2 | `E_hub(FY2029) = 44.63 GWh` (`43.07 to 46.19`), `E_hub(FY2030) = 68.93 GWh` (`66.52 to 71.35`), `E_hub(FY2031) = 75.44 GWh` (`72.80 to 78.08`) | 25.0 |
| Independent step 3: Distribution-transformer copper and thermal-overload loss (FY2028-FY2031) | hard | S3 | Individual transformer load variance `V_tx = 1,222.3 kW^2` (`1,180 to 1,265`); `E_tx(FY2029) = 53.50 GWh` (`51.63 to 55.38`), `E_tx(FY2031) = 99.66 GWh` (`96.17 to 103.2`) | 25.0 |

Pair test: Every step reads completely disjoint evidence files (`mv_vault_joint_lifecycle_2016_2027.sqlite` vs `ami_hub_*` vs `feeder/lateral/premise` SCADA) and zero figures move when another step's stump is lost (`core.py` independence check PASS). Dropping Step 1 alone moves `FY2029` below `8.50%` (`8.00%`, call `FY2030`); dropping Step 2 alone moves `FY2030` below `8.50%` (`8.15%`, call `FY2031`); dropping Step 3 alone moves `FY2031` below `8.50%` (`8.17%`, call `NO_REOPENER`); dropping any two lands at `35/100` (`<= 45`).

Combine: The three independent loss trajectories feed `ULR(y) = [E_vault(y) + E_tx(y) + E_hub(y) + 18.00] / [E_gross_sales(y) - E_hub(y)] * 100%` across `FY2028..FY2031` (`7.29%, 8.77%, 10.50%, 11.35%`), first crossing the `8.50%` ceiling in `FY2029`. Combine figures are ungraded; only the single-sentence recommendation (`FY2029`, 15 pts) and single-step results are graded.

Points shape: Recommendation 15 pts; Step 1 25.0 pts (3 items, 8.3 pts each); Step 2 25.0 pts (3 items, 8.3 pts each); Step 3 25.0 pts (3 items, 8.3 pts each); Instruction following 10.0 pts; total 100.0 pts. Largest single item 8.3 pts (< 20). One hard step lost earns 60; any two hard steps lost earn 35; reflex route earns 10.

## Alternative paths

Valid routes:
1. Shared LogNormal-Weibull frailty MLE (48-pt Gauss-Hermite) for Step 1 (`r = 0.200/yr`, `E_vault(FY2029) = 73.0 GWh`), inside Step 1 band, files `FY2029`.
2. Empirical-Bayes vault posterior renewal integration for Step 1 (`r = 0.193/yr`, `E_vault(FY2029) = 70.3 GWh`), inside Step 1 band, files `FY2029`.
3. Semiparametric Gamma piecewise-exponential shared-frailty MLE for Step 1 (`r = 0.189/yr`, `E_vault(FY2029) = 68.8 GWh`), inside Step 1 band, files `FY2029`.
4. All-three-engine `ADAPTER_PATCH` OLS with feeder fixed effects for Step 2 (`E_hub(FY2029) = 44.6 GWh`, `FY2030 = 68.9 GWh`), inside Step 2 band, files `FY2029`.
5. Huber IRLS robust `ADAPTER_PATCH` regression for Step 2 (`E_hub(FY2029) = 44.6 GWh`, `FY2030 = 68.9 GWh`), inside Step 2 band, files `FY2029`.
6. Equal-weighted or lateral-size-weighted finite-population variance scaling across `m_s = 3..7` for Step 3 (`V_tx = 1,220 to 1,226 kW^2`, `E_tx(FY2031) = 99.4 to 100.0 GWh`), inside Step 3 band, files `FY2029`.

Wrong approaches:
1. Marginal Weibull survival on the cable-joint cohort (`r = 0.1467/yr`, `E_vault(FY2029) = 53.50 GWh`), shifting the call to `FY2030` (`ULR(FY2029) = 8.00%`): ruled out by vault sibling clustering (`LRT = 6,791`) and Schedule Section 2.1's continuous in-vault replacement estimand.
2. Uniformly transporting the 2026 `RETAIL_CIS` RCT (`5.2%`) across all three AMI engines (`E_hub(FY2030) = 20.56 GWh`, shifting the call to `FY2031`) or fitting storm-confounded `FULL_HUB_OUTAGE` OLS (`E_hub(FY2030) = 29.60 GWh`, refuted by `>15 sigma` mismatch against the `RETAIL_CIS` RCT benchmark).
3. Using empirical lateral-spur variance (`238 kW^2`, `E_tx(FY2031) = 24.63 GWh`) or 24-premise i.i.d. CLT (`132 kW^2`, `E_tx(FY2031) = 18.60 GWh`), both filing `NO_REOPENER`: ruled out by `(1/m_s - 1/30)` variance scaling across lateral sizes `{3,4,5,5,6,7}` in `lateral_recloser_telemetry_2025_2027.csv`.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed telemetry spine across SQLite vaults, NDJSON AMI events, and feeder/lateral/premise SCADA | assembly-reconciliation | Schedule TVEC-ULR-2028 Section 1.2 & `torrens_energy_balance_etl.py` | exact staged counts | narrow look: skipping staging ETL leaves duplicates, test frames, and unaligned ACST/ACDT clocks | - | Instruction following |
| R2 | MV cable-joint in-vault renewal failure rate (`faults/socket-yr`) and FY2029/FY2031 `E_vault` (GWh/yr) | modeling | Schedule Section 2.1 & `mv_vault_joint_lifecycle_2016_2027.sqlite` | `0.1764 to 0.2071 /yr`; `64.33 to 75.52 GWh` (FY2029); `68.74 to 80.69 GWh` (FY2031) | method shortcut: fits marginal Weibull or Kaplan-Meier survival ignoring vault frailty (`0.1467/yr`, `53.50 GWh`) | R1 | Step 1 result |
| R3 | Three-engine AMI settlement-hub unbilled leakage `E_hub` for FY2029, FY2030, FY2031 (GWh/yr) | missingness-measurement | Schedule Section 2.2, `ami_hub_pilot_2026.csv`, `ami_hub_settlement_events_2025_2027.ndjson` | `43.07 to 46.19`, `66.52 to 71.35`, `72.80 to 78.08 GWh` | stopped at the first story: transports the clean `RETAIL_CIS` RCT (`5.2%`) uniformly across all three engines (`15.18, 20.56, 22.14 GWh`) or runs storm-confounded hub OLS (`19.00, 29.60, 32.42 GWh`) | R1 | Step 2 result |
| R4 | Individual transformer hourly load variance `V_tx` (`kW^2`) and FY2029/FY2031 `E_tx` (GWh/yr) | uncertainty | Schedule Section 2.3, `feeder_hourly_scada_2025_2027.csv`, `lateral_recloser_telemetry_2025_2027.csv`, `premise_ami_sample_2025_2027.csv` | `1,180 to 1,265 kW^2`; `51.63 to 55.38 GWh` (FY2029); `96.17 to 103.2 GWh` (FY2031) | dismissed own evidence: treats lateral-spur variance (`238 kW^2`) or 24-premise i.i.d. CLT (`132 kW^2`) as transformer variance (`10.94 / 24.63 GWh` or `9.04 / 18.60 GWh`) | R1 | Step 3 result |
| R5 | First statutory ULR reopener trigger year in FY2028-FY2031 (`FY2029`) | synthesis | Schedule Section 3 (`ULR(y) >= 8.50%`) | exact (`FY2029`) | unfinished chain: combines biased marginal/RCT/lateral sub-estimates and files `NO_REOPENER` (`ULR = 3.72% to 5.05%`) | R2, R3, R4 | Final Recommendation |

Carry-forward: Step 1 owns `S1_RenewalRate_yr`, `S1_Evault_FY2029_GWh`, `S1_Evault_FY2031_GWh` (moved only by `S1`); Step 2 owns `S2_Ehub_FY2029_GWh`, `S2_Ehub_FY2030_GWh`, `S2_Ehub_FY2031_GWh` (moved only by `S2`); Step 3 owns `S3_Vtx_kW2`, `S3_Etx_FY2029_GWh`, `S3_Etx_FY2031_GWh` (moved only by `S3`); R5 (`FY2029`) is the 15-pt Recommendation only.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed telemetry spine | Missed | Right | Right |
| R2 MV cable-joint frailty renewal | Missed | Missed | Right |
| R3 Three-engine AMI hub leakage | Missed | Missed | Right |
| R4 Transformer spatial support variance | Missed | Missed | Right |
| R5 Statutory ULR reopener trigger year | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming shared-vault frailty for Step 1 (or adapter-patch identification for Step 2, or lateral variance scaling for Step 3) rescues at most 1 of 4 analytical results (25% <= 33%), and leaves the other two steps and the FY2029 call unresolved.
Pair estimate: 10/100 on the v6 rubric for the careful but hurried pass (and 35/100 even if one hard step is cracked while two fail; well below 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Reopener threshold inequality | `ULR(y) >= 8.50%` vs strict `> 8.50%` | `>= 8.50%` (`FY2029 = 8.77%`, `FY2028 = 7.29%`) | Schedule TVEC-ULR-2028 Section 3 pins `>= 8.50%` (`same call` under both, 0.27 pp clearance) |
| SF2 | Unrecovered Distribution Loss Ratio denominator | Net billed sales `E_gross_sales(y) - E_hub(y)` vs gross throughput `E_gross_sales(y)` | `E_gross_sales(y) - E_hub(y)` | Schedule Section 3 explicitly defines `ULR(y) = [E_vault + E_tx + E_hub + 18.00] / [E_gross_sales - E_hub] * 100%` |
| SF3 | Underground MV cable-joint renewal basis | Fleet-average in-vault continuous replacement rate `E_vault[1/E[T|vault]]` vs population-marginal survival rate `1/E_pop[T]` | Continuous in-vault replacement across vaults (`E[Z^(1/k)] / (lam * Gamma(1+1/k))`) | Schedule Section 2.1 pins continuous in-vault replacement of failed joints in their original vault environment |
| SF4 | Shared frailty family specification | Gamma-Weibull vs LogNormal-Weibull vs Empirical-Bayes vs Gamma piecewise-exponential | Gamma-Weibull MLE (`0.1918/yr`) | `same call` (`FY2029` across all 6 shared-frailty variants; all inside Step 1 band) |
| SF5 | AMI settlement engine scope | All three settlement readers (`RETAIL_CIS`, `EMBED_NET`, `SOLAR_EXPORT`) vs `RETAIL_CIS` only | All three readers | Schedule Section 2.2 explicitly defines `E_hub(y)` as the sum across `RETAIL_CIS`, `EMBED_NET`, and `SOLAR_EXPORT` |
| SF6 | AMI leakage estimation window | Unconfounded scheduled `ADAPTER_PATCH` + `RETAIL_CIS` RCT vs unplanned `FULL_HUB_OUTAGE` OLS | RCT + unconfounded `ADAPTER_PATCH` | `RETAIL_CIS` RCT (`5.2%`) refutes storm-confounded `FULL_HUB_OUTAGE` OLS (`~2.2%`) by `>15 sigma` under Schedule Section 3 accuracy criterion |
| SF7 | Distribution transformer hourly load mean profile `mu_h(y)` | Exact 8,760-hour profile filed in `tvec_fy2028_2031_network_outlook.xlsx` vs coarse annual mean | Exact 8,760-hour profile from workbook | Schedule Section 2.3 pins integrating over all 8,760 hourly intervals of the filed profile |
| SF8 | Transformer variance weighting across lateral sizes | WLS in `fpc_s = 1/m_s - 1/30` vs equal-mean vs size-weighted vs median across `m_s = 3..7` | WLS (`1,222.3 kW^2`) | `same call` (`FY2029` across all 6 spatial variance estimators; spread `< 1%`) |
| SF9 | Mean MV cable-joint fault energy `MWh_per_fault` | Empirical mean of staged archive faults (~`25.0 MWh`) vs median | Arithmetic mean | Schedule Section 2.1 pins expected fault energy using mean energy loss per confirmed MV joint fault |
| SF10 | ETL duplicate replay, test-frame quarantine, and ACST/ACDT DST alignment | Conformed tables from `torrens_energy_balance_etl.py` vs raw uncleaned CSV/SQLite/NDJSON | Conformed ETL outputs (latest valid batch/sequence in UTC, diagnostic frames quarantined) | Schedule Section 1.2 pins excluding diagnostic frames, taking latest reconciled batch/sequence, and aligning SA local time to UTC |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory ULR reopener ceiling | `8.50%` (`>= 8.50%`, FY2028-FY2031) | `schedule_tvec_ulr_2028.pdf` Section 3 & `tvec_fy2028_2031_network_outlook.xlsx` |
| Fixed core and station auxiliary loss (`E_core_fixed`) | `18.00 GWh/yr` | `schedule_tvec_ulr_2028.pdf` Section 3 & `tvec_fy2028_2031_network_outlook.xlsx` |
| Gross metered sales baseline (`E_gross_sales`) | `2050, 2165, 2295, 2435 GWh/yr` (FY28-FY31) | `tvec_fy2028_2031_network_outlook.xlsx` (`Fiscal_Sales_and_Sockets`) |
| Active underground MV cable-joint sockets (`N_active_sockets`) | `9600, 14600, 15200, 15600` (FY28-FY31) | `tvec_fy2028_2031_network_outlook.xlsx` (`Fiscal_Sales_and_Sockets`) |
| AMI outage-exposed throughput by engine (`Exposed_GWh`) | `RETAIL_CIS`, `EMBED_NET`, `SOLAR_EXPORT` table FY28-FY31 | `tvec_fy2028_2031_network_outlook.xlsx` (`AMI_Hub_Exposure_Outlook`) |
| Distribution transformer count, knee, and loss coefficients | `360` tx (`12 x 30`), `m_s = [3,4,5,5,6,7]`, `24` prem/tx, `C_tx = 74.0 kW`, `c_cu = 0.00110`, `c_ov = 0.0720` | `schedule_tvec_ulr_2028.pdf` Section 2.3 & `tvec_fy2028_2031_network_outlook.xlsx` (`Lateral_Topology_and_Load`) |
| Hourly mean transformer load profile `mu_h(y)` | 8,760 hourly kW values per year FY28-FY31 | `tvec_fy2028_2031_network_outlook.xlsx` (`Hourly_Tx_Mean_Profile`) |
| MV joint in-vault renewal rate (`r_renewal`) | `0.1918 faults/socket-yr` (`spread 0.186 to 0.203`) | Estimated from `mv_vault_joint_lifecycle_2016_2027.sqlite`, 6-variant spread in Step 1 band |
| Three-engine AMI hub leakage rates (`lambda_e`) | `~0.052, 0.215, 0.290` (`spread < 0.003`) | Estimated from `ami_hub_pilot_2026.csv` & `ami_hub_settlement_events_2025_2027.ndjson`, 6-variant spread in Step 2 band |
| Individual transformer hourly load variance (`V_tx`) | `1,222.3 kW^2` (`spread 1,218 to 1,228`) | Estimated from `feeder_hourly_scada_2025_2027.csv` & `lateral_recloser_telemetry_2025_2027.csv`, 6-variant spread in Step 3 band |

Variant battery: 216 variants across every modelled transport (6 Step 1 shared-frailty variants x 6 Step 2 unconfounded AMI patch variants x 6 Step 3 spatial-variance estimators), every variant filing one answer (`FY2029`, 0/216 flips). Internal sweep stays strictly inside `core.py` and `checks.py`, never pasted into `submission.md` or deliverables.

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: timeline
Weight: attribution
Data-native sentence: Torrens Valley Energy Co-operative Ltd must identify the first fiscal year in FY2028 to FY2031 when its statutory Unrecovered Distribution Loss Ratio breaches 8.50% by conforming heterogeneous South Australian SQLite, NDJSON, and SCADA telemetry streams and estimating underground MV cable-joint in-vault renewal losses, three-engine AMI settlement-hub unbilled leakage, and distribution-transformer spatial-support overload losses.
People: Travis Chavez, Linda Palmer, Jim Andrade, Christine Clements, Nicholas Cabrera, Dana Sullivan

## Closure table

| Axis | Closure |
|---|---|
| 1. Population | C4: Schedule Sections 1.1 & 2 pin all 900 MV vaults (7,200 original-cohort joints), all 3 AMI settlement engines across 12 feeders, and all 360 distribution transformers. |
| 2. Unit of account | C4: Annual energy in GWh/yr (and per-socket rate /yr, variance kW^2) feeding annual percentage ULR(y). |
| 3. Attribution window | C1: Historical archives close cleanly on 2027-12-31 UTC (before 2028-02-14 as-of); forward regulatory window is FY2028-FY2031. |
| 4. As-of dating | C4: Filed as-of date 2028-02-14 in Schedule Section 1.1; all historical records predate as-of. |
| 5. Version basis | C4: Schedule Section 1.2 pins latest reconciled export batch/sequence via staging ETL. |
| 6. Denominator | C4: Schedule Section 3 explicitly pins net billed sales `E_gross_sales(y) - E_hub(y)`. |
| 7. Weighting | C4: Step 1 averages in-vault renewal equally across vaults (original-cohort 8 sockets/vault); Step 2 weights by filed `Exposed_GWh(y,e)`; Step 3 sums across all 360 equal-rated transformers. |
| 8. Window length | C1: Trimming the youngest 2021 installation cohort (`v_trim_recent`) or pilot-excluded patch rows (`v_patch_only_no_pilot`) lands inside band and files `FY2029`. |
| 9. Boundary inclusivity | C1: `FY2028 = 7.29%` (-1.21 pp) and `FY2029 = 8.77%` (+0.27 pp) sit far clear of `8.50%`. |
| 10. Rounding path | C1: Unrounded floating-point combination to final ULR percentage; rounding intermediates to 2 decimals yields identical `FY2029` call. |
| 11. Tie-break | C4: Earliest fiscal year in FY2028..FY2031 with `ULR(y) >= 8.50%` (strictly ordered timeline, no tie possible). |
| 12. Maturity and censoring | C4: Right-censored original-cohort MV joints (installed 2016-2021, followed to 2027-12-31) handled via survival likelihood with censoring indicator. |
| 13. Order of operations | C4: Stage telemetry via ETL -> estimate each independent component -> evaluate `ULR(y)` formula in Schedule Section 3. |
| 14. Row order | C1: Every estimator and ETL deduplication key is strictly invariant to input row order (asserted in `checks.py`). |
| 15. Duplicate resolution | C4: Schedule Section 1.2 pins latest `(export_batch_rank, unwrapped_seq_16bit)` per natural key. |
| 16. Identity normalisation | C4: Canonical `vault_id`, `feeder_id`, `lateral_id`, and `engine_id` keys enforced across SQLite, NDJSON, CSV, and XLSX. |
| 17. Netting against gross | C4: Gross sales baseline reduced by `E_hub(y)` unbilled leakage per Schedule Section 3; no negative losses. |
| 18. Dimensional units | C4: Canonical kW, MWh, GWh/yr, and years after `UnitConformationEngine` converts mixed kVA/MVA and Wh/kWh telemetry. |
| 19. Code and status semantics | C4: Diagnostic frames (`COMMISSION_TEST`, `LOOPBACK_DRILL`, `METER_LAB_BENCH`) quarantined per Schedule Section 1.2. |
| 20. Integerisation | C1: Continuous energy and ratio quantities; trigger year is a discrete fiscal year label (`FY2029`). |
| 21. Clause scope | C4: Schedule TVEC-ULR-2028 governs FY2028-FY2031 ULR statutory reopener determination exclusively. |
| 22. Forward window contents | C4: All FY2028-FY2031 driver paths (`E_gross_sales`, `N_active_sockets`, `Exposed_GWh`, `mu_h(y)`) are filed in `tvec_fy2028_2031_network_outlook.xlsx`. |

## Literal reader

Executing `prompt.txt` together with `schedule_tvec_ulr_2028.pdf` and `tvec_fy2028_2031_network_outlook.xlsx` word for word produces: (1) conformed SQLite/NDJSON/CSV archives via `torrens_energy_balance_etl.py`, (2) Step 1 in-vault renewal rate `0.1918/yr` and `E_vault = [45.98, 69.93, 72.80, 74.72] GWh`, (3) Step 2 3-engine AMI leakage `E_hub = [37.01, 44.63, 68.93, 75.44] GWh`, (4) Step 3 transformer variance `1,222.3 kW^2` and `E_tx = [45.74, 53.50, 74.01, 99.66] GWh`, and (5) `ULR(FY2028..FY2031) = [7.29%, 8.77%, 10.50%, 11.35%]` -> first statutory reopener breach in `FY2029`. Zero alternative literal readings move the call.

## Prompt contract

Must keep on rewrite: Torrens Valley Energy Co-operative Ltd, first fiscal year crossing the 8.50 percent Unrecovered Distribution Loss Ratio reopener ceiling across FY2028 to FY2031, annual loss drivers/breakdown, and three deliverables by type tied to purpose (slide deck, workbook, Python script). Must never add: method names, sub-stream inventories, CSV/file names, column lists, stakeholder personal names/titles, rounding instructions, warnings, `&`/`&amp;`, or em dashes.

## Tried and rejected

- v2 architecture (`ag_task14/runs/v2_run1.md`, Aotearoa Distributed Flex Ltd FY2028 NZD 1.40M capital allocation across 5 remediation programmes): tested 2026-12-13 on platform Response 1, which landed `{P1, P2}` and solved all three v2 steps unprompted (`R197` 4-classifier binary Dawid-Skene EM, `R198` direct ADMS-minus-bay subtraction, `R199` clean bivariate log-log power-law drift), scoring 100/100; retired and logged to `precedents.json` (`R197..R199`).
- v3 initial draft Step 2 (`coincidental_agreement_joint_frequencies`): dropped before build because `skeleton.py check` flagged `inflight_collision` with live `task16 v4`; replaced with zero-collision `experiment_reaches_one_reader`.
- v3 initial draft Step 3 temporal change-of-support (`{5, 10, 15, 30, 60}` min -> `0 min` extrapolation): dropped on paper because OU vs Matern-3/2 kernels produced an `-18%` determinism fork at identical empirical fit; replaced with algebraic finite-population spatial support scaling (`Feeder -> Lateral(m_s) -> Transformer`, `< 1%` estimator spread).
- v3 initial draft Step 1 multi-spell recurrent archive (`core.py` first run): dropped because sampling all recurrent spells accidentally size-biased marginal Weibull toward high-frailty vaults; replaced with original-installation first-failure sibling cohort (`900 vaults x 8 joints`, `alpha = 0.42, k = 3.00, lam = 4.50`) + 48-point Gauss-Hermite quadrature, clearing `35/35 CORE PASS level 5` across `5/5` consecutive seeds (`143028..143032`) with `0/216` Cartesian flips.
