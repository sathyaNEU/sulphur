# task22: Baltijos Tinklo Operavimas AB 2028 System-Wide Grid Reliability Adequacy Certification (Architecture 14)

## Stump core

```
=== ARCH 14 SEED 22141 SUMMARY ===
Golden E_2028 = 1841.3 MWh/yr | 95% CI = [1732.4, 1957.0] (rel_SE=3.11%) -> HOLD_BASELINE
Truth  E_2028 = 1842.7 MWh/yr | 95% CI = [1733.8, 1958.5]
Cartesian sweep: 0/2520 flips | SE-robustness flips: 0/5 | min margins: LCB-1450=211.5, 2250-UCB=190.4 MWh/yr
Step 1 (Nickell): true=(3341.0, 2402.6, F=1.957) | gold=(3431.3, 2457.5, F=1.981, rho=0.683/0.631) | TWFE=(1559.2, 1043.0, F=1.434, rho=0.419/0.362, R2=0.45/0.42) | FD=(389.2, 205.4) | POLS=(6173.9, 4781.4)
Step 1 diag: z_g=0.25 vs z_twfe=7.31, z_fd=13.73, z_pols=7.33 | calm 1-step RMSE TWFE=1.549 vs AB2=1.633
Step 2 (Bai IFE): true=(1.360, 1.234, m=1.303) | gold=(1.348, 1.231, m=1.295) | TWFE+CtyM=(2.400, 2.165, m=2.294, R2=0.644) | Rank1=(2.390, 2.159) | 1-shot2PC=(2.330, 2.109)
Step 2 diag: MP_edge=16.0 | Bai-Ng IC_p2={0: 2.106, 1: 0.278, 2: -0.067, 3: -0.015, 4: 0.038} | TWFE sv[:3]=[232.3, 22.8, 20.4] (CD=446.6) vs Bai_r2 sv[:3]=[17.3, 16.7, 16.4] (CD=93.6) vs Rank1 sv[:3]=[23.8, 20.4, 19.9]
Step 3 (SAR):     true=(M=3.125, T=722.4) | gold=(M=3.069, T=717.3, rho=0.6741) | NonSp=(M=1.000, T=271.7, R2=0.594) | SLX1=(M=1.743, T=475.0) | SLX2=(M=2.533, T=584.4) | SAR-OLS=(M=4.569, T=1039.6, rho=0.7811)
Step 3 diag: Anselin RLM_lag=6217.3 vs RLM_err=4.1 | 2-hop W2X z_g=0.53 vs z_ns=6.38, z_slx1=8.21, z_slols=2.27
Positivity check: min(Y1)=24.413, min(Y2)=9.140, min(Y3)=5.656, min(X3)=36.028 (all > 0)
Falsification composite error: golden=0.2374 | one_fact=3.6854 (15.5x) | rigorous=16.2472 (68.5x) | direct=18.5213 (78.0x)
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| System_LCB_95 | 1450/2250 | 1732.4 | 50.3 | 852.9 | 599.0 | 852.9 | S1, S3 |
| System_UCB_95 | 1450/2250 | 1957.0 | 55.7 | 936.6 | 646.5 | 936.6 | S2 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| S1_Coastal_Carryover_MWh | Step1 | 3431.3 | 3328.3 to 3618.9 | moves (1559.2) | - | - | lost |
| S1_Forest_Carryover_MWh | Step1 | 2457.5 | 2234.8 to 2623.5 | moves (1043.0) | - | - | lost |
| S2_Ring_DER_Multiplier | Step2 | 1.348 | 1.307 to 1.397 | - | moves (2.400) | - | lost |
| S2_Hub_DER_Multiplier | Step2 | 1.231 | 1.194 to 1.284 | - | moves (2.165) | - | lost |
| S3_Network_Multiplier | Step3 | 3.069 | 2.942 to 3.184 | - | - | moves (1.000) | lost |
| S3_Cascade_Burden_T2028_MWh | Step3 | 717.3 | 693.7 to 738.8 | - | - | moves (271.7) | lost |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right (HOLD_BASELINE) | 100 |
| Step1 lost alone | wrong (RELEASE_STANDBY [1264.0, 1404.3]) | 60 |
| Step2 lost alone | wrong (MANDATE_EXPANSION [3080.9, 3451.5]) | 60 |
| Step3 lost alone | wrong (RELEASE_STANDBY [656.8, 740.8]) | 60 |
| Step1 and Step2 lost | wrong (AUDIT_CEILING [2249.4, 2474.9]) | 35 |
| Step1 and Step3 lost | wrong (RELEASE_STANDBY [479.2, 531.5]) | 35 |
| Step2 and Step3 lost | wrong (RELEASE_STANDBY [1168.0, 1306.4]) | 35 |
| S1 fixed alone | wrong (RELEASE_STANDBY [1168.0, 1306.4]) | 35 |
| S2 fixed alone | wrong (RELEASE_STANDBY [479.2, 531.5]) | 35 |
| S3 fixed alone | wrong (AUDIT_CEILING [2249.4, 2474.9]) | 35 |
| reflex route (every stump lost) | wrong (RELEASE_STANDBY [852.9, 936.6]) | 10 |
| rigorous standard route | wrong (RELEASE_STANDBY [852.9, 936.6]) | 10 |
| calibrated run route | wrong (RELEASE_STANDBY [906.8, 995.9]) | 10 |
| cutoff run route | wrong (AUDIT_FLOOR [1426.0, 1660.0]) | 10 |
| generous run route | wrong (MANDATE_EXPANSION [6492.0, 6997.0]) | 10 |
| hedge run route | wrong (AUDIT_FLOOR [1308.0, 1518.0]) | 10 |

`CORE PASS level 5  task22 architecture 14: Baltijos Tinklo Operavimas AB 2028 Adequacy Certification (seed 22141)` (5/5 consecutive seeds 22141..22145 CORE PASS level 5 with 0/2,520 Cartesian flips, 0/5 SE-robustness flips, and strict positivity `min(Y1, Y2, Y3, X3) > 0` on every seed).

Unobserved part: No record in the pack observes the 2028 compound grid adequacy exposure (MWh/yr) or any of its three structural generating parameters: (1) true multi-year splice/insulation autoregressive persistence rho_c in the 5-year 10 kV feeder outage panel (masked by permanent unobserved feeder vulnerability alpha_i in pooled regressions and biased sharply downward by Nickell fixed-effects demeaning); (2) the unobserved rank-2 county-demeaned regional latent factor structure lam_i' f_t interacting multiplicatively with primary substation DER reverse-power-flow stress; and (3) the simultaneous multi-hop Kirchhoff equilibrium cascade coupling rho across 96 meshed 110 kV transmission buses under 2028 industrial corridor load growth.

Instruments:
- Step 1 (`feeder_annual_outages_2021_2025.csv` + `county_winter_weather_2021_2025.tsv` + `bto_asset_registry.sqlite`): observes strictly positive annual sustained outage energy (`min = 24.41 MWh/yr`) and winter wind-icing indices for 2,400 overhead 10 kV feeders over 2021 to 2025 (including the December 2025 freezing-rain event), cannot observe permanent feeder baseline alpha_i separately from carryover rho_c; read raw without AR(1) persistence (`direct`), carryover is 0.0 MWh/yr (`F_carry = 1.000`); read with Within-FE OLS (`rigorous`), Nickell bias compresses rho to 0.419 / 0.362 and carryover to 1,559.2 / 1,043.0 MWh/yr (`F_carry = 1.434`, dropping E_2028 to [1,264.0, 1,404.3] RELEASE_STANDBY).
- Step 2 (`substation_weekly_der_outages_2022_2025.csv` + `der_inverter_reverse_flow_2022_2025.jsonl` + `bto_asset_registry.sqlite`): observes 30,720 calendar-aligned weekly primary-substation telemetry records (`4` settlement weeks per month, `YYYY-MM-01/08/15/22`, strictly positive `min monthly Y2 = 9.14 MWh/mo`) conformed to 160 substations x 48 months across 8 counties alongside inverter reverse-power-flow revisions, cannot directly observe micro-topographic factor loadings lam_1i, lam_2i or latent regional shocks f_1t, f_2t; read with additive TWFE plus County x Month FE (`rigorous`), interactive Factor 2 biases DER slopes sharply upward (`m_ring = 2.400`, `m_hub = 2.165`, `m_DER = 2.294`, pushing E_2028 to [3,080.9, 3,451.5] MANDATE_EXPANSION).
- Step 3 (`grid_110kv_bus_contingency_2021_2025.csv` + `grid_110kv_intertie_topology.xml` + `bto_2028_adequacy_plan.xlsx`): observes 24,000 bus-snapshot annualized contingency ENS rates (`annualized_contingency_ens_mwh_yr`, `min = 5.66 MWh/yr`) and positive bus peak loads (`bus_peak_load_mw`, `min = 36.03 MW`) across 96 interconnected 110 kV buses plus the physical tie-line admittance graph W and scheduled 430.0 MW of 2028 load additions, cannot isolate direct vs cascading bus impacts in a single non-spatial equation; read raw with non-spatial bus-FE OLS (`rigorous` and `direct`), `M_net = 1.000` and `T_2028 = 271.7 MWh/yr` (dropping E_2028 to [656.8, 740.8] RELEASE_STANDBY).

Referee: No target-observing referee slice is shipped (`observes_target: false`); instead, a composite of three heterogeneous, zero-target-handle structural falsification diagnostics rules objectively between estimators: (1) Step 1 exogenous lagged-weather differenced-residual orthogonality `|z|` (`golden = 0.25` vs `TWFE = 7.31`, `FD-OLS = 13.73`, `POLS = 7.33`); (2) Step 2 Marchenko-Pastur residual singular-value excess above upper bulk edge `16.0` paired with Bai-Ng `IC_p2` (`golden sv[0] = 17.3`, excess `0.08`, `IC_p2(2) = -0.067` minimum vs `TWFE+CtyMonth sv[0] = 232.3`, excess `13.5`, `IC_p2(0) = 2.106`, and `Rank-1 sv[0] = 23.8`, excess `0.49`, `IC_p2(1) = 0.278`); and (3) Step 3 Anselin Robust LM-Lag (`6,217.3`) vs Robust LM-Error (`4.1`) paired with 2-hop `W^2 X` residual orthogonality `|z|` (`golden = 0.53` vs `Non-spatial OLS = 6.38`, `1-hop SLX = 8.21`, `Spatial-Lag OLS = 2.27`). Composite falsification error: golden `0.2374` vs one_fact `3.6854` (15.5x), rigorous `16.2472` (68.5x), direct `18.5213` (78.0x).

Strongest standard route:
- `System_LCB_95` (golden `1,732.4` inside `[1,450, 2,250)`): the rigorous standard route (Within-FE dynamic OLS on Step 1 beating AB2 on calm 2024 1-step RMSE `1.549 vs 1.633`, additive TWFE + County x Month FE on Step 2 with `R^2 = 0.644`, and non-spatial bus-FE OLS on Step 3 with `R^2 = 0.594`) files `852.9 MWh/yr` (RELEASE_STANDBY), refuted by `county_winter_weather_2021_2025.tsv` lagged-weather moment test (`z = 7.31`), `substation_weekly_der_outages_2022_2025.csv` Marchenko-Pastur spectrum (`232.3 vs 16.0`, Pesaran CD `446.6`), and `grid_110kv_intertie_topology.xml` Anselin `RLM_lag = 6,217.3`.
- `System_UCB_95` (golden `1,957.0` inside `[1,450, 2,250)`): the rigorous standard route files `936.6 MWh/yr` (RELEASE_STANDBY), while Step 2 lost alone files `3,451.5 MWh/yr` (MANDATE_EXPANSION), refuted by the same three independent cross-archive tests.

Said out loud:
- S1: "In a 5-year dynamic feeder outage panel with unit fixed effects, Within-FE OLS biases autoregressive post-storm persistence sharply downward by Nickell bias; recover true persistence and 2026-2028 freezing-rain carryover via dynamic-panel GMM, bias-corrected LSDV, or exogenous-lag IV." Dependent steps still left (4): (1) construct valid internal/exogenous moment instruments without triggering FD-OLS collapse (`389.2 / 205.4`, RELEASE_STANDBY) or Pooled OLS overshoot (`6,173.9 / 4,781.4`, MANDATE_EXPANSION); (2) estimate separate consistent persistence slopes across Coastal and Inland Forest classes; (3) identify the 2025 freezing-rain structural impulse net of equilibrium and weather; (4) roll forward the 3-year annualized carryover and propagate Delta-method SE into F_carry.
- S2: "Unobserved rank-2 county-demeaned regional latent factors interact multiplicatively with substation loadings and DER export stress, so additive TWFE + County x Month FE and rank-1 factor models severely overstate the 2028 DER severity multiplier; estimate jointly via Bai interactive fixed effects or debiased nuclear-norm regularization." Dependent steps still left (4): (1) conform 30,720 calendar-aligned weekly telemetry rows and NDJSON inverter revisions into a balanced 160 x 48 substation-month panel; (2) diagnose latent factor rank via Bai-Ng IC_p2 and Marchenko-Pastur eigenvalues rather than stopping at rank-1 (`2.390 / 2.159`, MANDATE_EXPANSION) or 1-shot 2-PC residual subtraction (`2.330 / 2.109`); (3) solve the iterative Bai IFE or debiased nuclear-norm system jointly for Industrial-Ring and Regional-Hub slopes; (4) map structural slopes to filed statutory baseline-referenced 2028 DER multipliers and propagate Bai projected SE into m_DER.
- S3: "On the meshed 110 kV transmission topology, node-level outages feed back simultaneously into admittance-linked neighbors, so non-spatial OLS and 1-hop SLX miss the infinite-hop Leontief multiplier while Spatial-Lag OLS suffers upward simultaneity bias; estimate by exact-Jacobian SAR-MLE or multi-hop GS2SLS." Dependent steps still left (4): (1) parse XML tie-line admittances and build the row-normalized 96 x 96 physical admittance-share matrix W; (2) reject SEM (`RLM_err = 4.1`), 1-hop SLX (`475.0 MWh/yr`), and naive Spatial-Lag OLS (`1,039.6 MWh/yr`, MANDATE_EXPANSION); (3) maximize the exact-Jacobian concentrated SAR likelihood (or fit multi-hop GS2SLS / Spatial GMM / unconstrained SDM-MLE) with bus fixed effects; (4) apply the Leontief inverse `(I - rho*W)^(-1)` to bus-level 2028 load additions and propagate information-matrix SE into T_2028.

Worth:
- S1 on `System_LCB_95`: worth `468.4 MWh/yr` (`9.3x` family spread `50.3`), Coastal band `3,328.3 to 3,618.9 MWh/yr`, Forest band `2,234.8 to 2,623.5 MWh/yr`.
- S2 on `System_UCB_95`: worth `1,494.5 MWh/yr` (`26.9x` family spread `55.7`), Industrial-Ring band `1.307 to 1.397`, Regional-Hub band `1.194 to 1.284`.
- S3 on `System_LCB_95`: worth `1,075.6 MWh/yr` (`21.4x` family spread `50.3`), Network Multiplier band `2.942 to 3.184`, Cascade Burden band `693.7 to 738.8 MWh/yr`.

Regimes: Second stump architecture across a single system-wide adequacy interval (`System_LCB_95`, `System_UCB_95`). Every step's structural assumption is verified directly inside its own archive without observing 2028: S1 lagged-weather moment test (`z = 0.25` golden vs `7.31` TWFE) and calm-year 2024 1-step holdout trap (`TWFE RMSE 1.549 < AB2 1.633`); S2 Bai-Ng `IC_p2` minimum at `r = 2` (`-0.067` vs `0.278` at `r = 1` and `2.106` at `r = 0`) plus Marchenko-Pastur bulk collapse (`17.3` vs `16.0`); S3 Anselin Robust LM-Lag (`6,217.3`) vs LM-Error (`4.1`) plus 2-hop `W^2 X` orthogonality (`z = 0.53` vs `6.38` NonSp / `8.21` SLX1 / `2.27` SAR-OLS).

Sharp:
- S1 (`dynamic_panel_nickell_bias`): (1) false assumption: Within-FE OLS is unbiased for AR(1) persistence in a 5-year panel; (2) passes own checks: `R^2 = 0.45 / 0.42`, feeder FE F-test `p < 1e-100`, and calm 2024 1-step RMSE `1.549` beats AB2 `1.633`; (3) empirical refutation: lagged-weather differenced moment orthogonality `z = 7.31` (TWFE) and `13.73` (FD-OLS) vs `0.25` (AB2); (4) two-sided failure: TWFE and FD-OLS understate carryover (`RELEASE_STANDBY`), while Pooled OLS overstates (`MANDATE_EXPANSION`); (5) non-catch: 1-step repair (`FD-OLS`) keeps `0%` of Step 1 and files `RELEASE_STANDBY`.
- S2 (`interactive_fixed_effects_factor_bias`): (1) false assumption: additive TWFE plus County x Month FE removes all common regional weather/grid shocks; (2) passes own checks: `R^2 = 0.644`, flat residuals against every observed column (DER, weather, county, month, substation class), and dominant Factor 1 (`sv = 232.3`) camouflages secondary Factor 2 (`sv = 22.8`); (3) empirical refutation: Marchenko-Pastur residual spectrum (`sv[0] = 232.3` vs `16.0`, Pesaran CD `446.6`) and joint Bai-Ng `IC_p2` sharp drop at `r = 2` (`-0.067` vs `0.278` at `r = 1`); (4) two-sided failure: TWFE+County x Month and Rank-1 IFE overstate `m_DER` (`MANDATE_EXPANSION`), while raw X-factor over-subtraction collapses `m_DER` (`AUDIT_FLOOR`); (5) non-catch: 1-step repair (Rank-1 IFE) keeps `0%` of Step 2 and files `MANDATE_EXPANSION`.
- S3 (`spatial_autoregressive_network_multiplier`): (1) false assumption: bus-level load additions act independently across buses (or propagate at most 1 hop or linearly via Spatial-Lag OLS); (2) passes own checks: non-spatial bus-FE OLS achieves `R^2 = 0.594` and clean scatter against own load and wind covariates; (3) empirical refutation: Anselin `RLM_lag = 6,217.3` vs `RLM_err = 4.1`, 2-hop `W^2 X` test `z = 6.38` (NonSp) / `8.21` (SLX1) vs `0.53` (SAR-MLE); (4) two-sided failure: Non-spatial OLS and SLX understate `T_2028` (`RELEASE_STANDBY`), while Spatial-Lag OLS overstates (`MANDATE_EXPANSION`); (5) non-catch: 1-step repair (Spatial-Lag OLS `Y ~ WY + X + Z`) keeps `0%` of Step 3 and files `MANDATE_EXPANSION`.

Earns: Golden `100`; Step1 lost alone `60`, Step2 lost alone `60`, Step3 lost alone `60`; any two hard steps lost `35 / 35 / 35`; reflex route `10`; rigorous standard route `10`; calibrated `10`, cutoff `10`, generous `10`, hedge `10`.

## Build brief

World: Baltijos Tinklo Operavimas AB (`BTO`), a Lithuanian regional 110/10 kV electric transmission and distribution system operator serving 8 counties (Vilnius, Kaunas, Klaipeda, Siauliai, Panevezys, Alytus, Utena, Marijampole), reporting to the Lithuanian Ministry of Energy Adequacy Commission under Directive `BTO-REL-2028-09` as of `2026-06-15` (closed operational records `2021-01-01` through `2025-12-31`, planning year `2028`, currency `EUR`, adequacy unit `MWh/yr`). Personas drawn via `guard.py names --geo lithuania --seed 22141`: Ignas Kairys, Armandas Gagys, Saulius Urbonas, Milana Pocius, Jolanta Jankauskas, Marija Kalvaitis, Kristupas Kazlauskas, Dominykas Kavaliauskas.

Frozen: All `generator/core.py` seed `22141` structural constants, simulated strictly positive arrays (`min(Y1) = 24.413`, `min(Y2) = 9.140`, `min(Y3) = 5.656`, `min(X3) = 36.028`), golden estimates, bands, and deadband thresholds `[1,450.0, 2,250.0] MWh/yr` are frozen and must reproduce verbatim from the cut pack:
- `S1_Coastal_Carryover_MWh = 3,431.3` (`3,328.3 to 3,618.9`), `S1_Forest_Carryover_MWh = 2,457.5` (`2,234.8 to 2,623.5`), `F_carry = 1.9815` (`se_F = 0.0498`, filed statutory scaling reference `E_dist_ref = 6,000.0 MWh/yr`).
- `S2_Ring_DER_Multiplier = 1.348` (`1.307 to 1.397`), `S2_Hub_DER_Multiplier = 1.231` (`1.194 to 1.284`), `m_DER = 1.2952` (`se_m = 0.0156`, weights `0.55 / 0.45`, `Delta_X = 2.00 / 1.80`, filed statutory scaling reference `Y_0 = 2.00 MWh/substation-month`).
- `S3_Network_Multiplier = 3.069` (`2.942 to 3.184`), `S3_Cascade_Burden_T2028_MWh = 717.3` (`693.7 to 738.8`), `se_T = 10.22` (`430.0 MW` total scheduled 2028 load additions).
- Combine (ungraded except for the single Recommendation verdict): `E_2028 = 1,841.3 MWh/yr`, two-sided 95% CI `[1,732.4, 1,957.0] MWh/yr` (`rel_SE = 3.11%`) -> **`HOLD_BASELINE`** (certify Standard Adequacy Compliance and retain baseline standby reserves).

Files: Ship 12 files across 9 distinct formats in `target/` built around authentic grid-engineering ETL conformation (schema migration, unit cutover, calendar-aligned weekly-to-monthly rollup, NDJSON revision settlement, XML network admittance parsing, timezone alignment, and bulk-energy distractors):
1. `bto_2028_adequacy_standard.pdf` (Word/LibreOffice -> PDF, never ReportLab; Directive `BTO-REL-2028-09`): files ONLY the WHAT: the compound adequacy exposure formula `E_2028 = T_2028 * m_DER * F_carry`, the two-sided 95% confidence interval rule against `[1,450, 2,250] MWh/yr` (`RELEASE_STANDBY`, `HOLD_BASELINE`, `MANDATE_EXPANSION`, `AUDIT_FLOOR/CEILING`), the three component definitions explicitly noting that `E_dist_ref = 6,000.0 MWh/yr` (Step 1 statutory distribution scaling reference, never recomputed from raw feeder sums) and `Y_0 = 2.00 MWh/substation-month` (Step 2 statutory pre-DER scaling reference, never recomputed from raw substation means) are fixed regulatory scaling constants alongside `0.55 / 0.45` Industrial-Ring / Regional-Hub load weights, 3-year annualized 2026-2028 carryover from the December 2025 freezing-rain event, exact physical tie-line admittance-share definition `W_ij = Y_ij / sum_k Y_ik` for bus coupling, and exact dimensional definition of `annualized_contingency_ens_mwh_yr` (`MWh/yr`) against `bus_peak_load_mw` (`MW`), plus the July 2023 `DMS-Legacy -> GridPulse v4` kWh-to-MWh schema cutover notice. NEVER names Nickell, GMM, Arellano-Bond, Blundell-Bond, Kiviet, Bai, IFE, interactive factors, Marchenko-Pastur, SAR, spatial autoregressive, Leontief, MLE, or 2SLS.
2. `substation_weekly_der_outages_2022_2025.csv` (Large messy CSV #1, `30,720` rows: `160` substations x `192` calendar-aligned weekly settlement periods, 4 periods strictly inside every month dated `YYYY-MM-01`, `YYYY-MM-08`, `YYYY-MM-15`, `YYYY-MM-22`): weekly primary-substation outage severity (`outage_mwh` / pre-July-2023 `outage_kwh`, every weekly row strictly positive `> 0.5 MWh`, summing within each `year_month` / `period_date[:7]` identically to exact monthly `Y2` with zero ISO-week month-boundary fork) and weather telemetry (`Z2` averaged cleanly per month); pre-July-2023 rows use `DMS-Legacy` schema (`kWh` unit and legacy substation code `SUB_OLD_xxx` mapped via `bto_asset_registry.sqlite`), post-July-2023 rows use `GridPulse v4` MWh scale and `SUB_xxx` IDs.
3. `grid_110kv_bus_contingency_2021_2025.csv` (Large messy CSV #2, `24,000` rows: `96` buses x `250` weekly peak-stress operating snapshots): explicitly carries `annualized_contingency_ens_mwh_yr` (`Y3`, strictly positive annualized bus contingency ENS rate in `MWh/yr`, `min = 5.66`), `bus_peak_load_mw` (`X3`, strictly positive bus load in `MW`, `min = 36.03`, giving exact `(MWh/yr)/MW` slope parity with `dL3` in `MW` and zero `x52` scaling fork), and local storm-wind index `Z3`; includes EET/EEST (`Europe/Vilnius`) vs UTC timestamp alignment across seasonal DST transitions and pre-July-2023 legacy bus naming (`BUS_LT_OLD_xx`) bridged in `bto_asset_registry.sqlite`.
4. `feeder_annual_outages_2021_2025.csv` (`12,000` rows: `2,400` 10 kV feeders x `5` calendar years `2021..2025`): strictly positive annual sustained feeder outage energy `Y1` (`min = 24.41 MWh/yr`); pre-2023 records in `kWh` under `DMS-Legacy` unit tag (`UNIT=kWh` vs `UNIT=MWh`), requiring unit conformation from the schema cutover note.
5. `bto_asset_registry.sqlite` (SQLite database, 4 tables): `feeders` (2,400 feeders with class `BALTIC_COASTAL` / `INLAND_FOREST`, county, legacy-to-new ID crosswalk), `substations` (160 substations with class `INDUSTRIAL_RING` / `REGIONAL_HUB`, county, legacy-to-new ID crosswalk), `buses_110kv` (96 transmission buses with legacy-to-new ID crosswalk), and `schema_cutover_log` (recording the exact `2023-07-01` `DMS-Legacy -> GridPulse v4` migration).
6. `der_inverter_reverse_flow_2022_2025.jsonl` (append-only NDJSON, ~9,800 lines): monthly substation DER reverse-power-flow index revisions (`substation_id`, `year_month`, `rev_seq`, `der_export_index`) where ~28% of substation-months carry a superseded provisional `rev_seq = 1` record followed by a settled `rev_seq = 2` record collapsing cleanly to exact `X2` from `core.py`.
7. `grid_110kv_intertie_topology.xml` (XML network topology file): physical 110 kV transmission tie-lines between the 96 buses carrying line length, reactance, and electrical admittance `admittance_siemens` reproducing the exact symmetric adjacency matrix `Adj` and row-normalized `W3` from `core.py`.
8. `county_winter_weather_2021_2025.tsv` (Tab-separated meteorological archive, `12,000` rows): feeder-year winter wind-icing severity index `W1` keyed by feeder/county and year.
9. `bto_2028_adequacy_plan.xlsx` (Multi-sheet agency/utility planning workbook): `01_2028_Load_Additions` (exact 96-bus `dL3` vector in `MW` summing to `430.0 MW`), `02_2028_DER_Targets` (`Delta_X_ring = 2.00`, `Delta_X_hub = 1.80`, filed statutory scaling reference `Y0 = 2.00 MWh/substation-month`, load weights `0.55 / 0.45`), `03_Distribution_Reference` (filed statutory scaling reference `E_dist_ref = 6,000.0 MWh/yr`, December 2025 freezing-rain event log), and `04_Statutory_Deadband` (`[1,450.0, 2,250.0] MWh/yr`).
10. `gridpulse_migration_release_note.txt` (Plain-text IT/OT operational changeover note signed by Ignas Kairys): documents the July 2023 `DMS-Legacy -> GridPulse v4` kWh-to-MWh unit shift, legacy ID rename mapping in `bto_asset_registry.sqlite`, calendar-aligned 4-week monthly substation settlement dates (`01/08/15/22`), and NDJSON `rev_seq` settlement convention.
11. `nordbalt_hvdc_market_flows_2022_2025.json` (Unlabelled domain distractor #1, JSON): daily Baltic subsea HVDC cross-border electricity market flows and Nord Pool Lithuania bidding-zone spot prices (not used in BTO internal adequacy certification).
12. `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` (Unlabelled domain distractor #2, XLSX): municipal cogeneration thermal output and district-heating boiler heat rates across Vilnius and Kaunas (not used in 110/10 kV electric adequacy certification).

Never filed: Never write any method name, estimator hint, statistical term (`Nickell`, `GMM`, `Arellano`, `Blundell`, `Kiviet`, `Bai`, `IFE`, `interactive factor`, `Marchenko`, `Pesaran`, `SAR`, `Leontief`, `Anselin`, `2SLS`, `MLE`, `simultaneity`), diagnostic threshold, or golden figure in any file inside `target/` or in `prompt.txt`. Never ship a README, manifest, or data dictionary. Never introduce a target-observing backtest or key column.

Goldens: Deliver three authentic domain-native files matching `prompt.txt` (`csv+json+xlsx`), every figure sourced strictly from `generator/figures.json`:
1. `bto_2028_adequacy_certification.json`: structured Lithuanian Ministry of Energy Adequacy Commission portal payload holding the certification verdict (`HOLD_BASELINE`), projected `E_2028` (`1,841.3 MWh/yr`), 95% CI (`[1,732.4, 1,957.0]`), deadband margins (`+282.4` above 1,450; `+293.0` below 2,250), and the six component estimates with standard errors.
2. `bto_2028_reliability_components.csv`: clean conformed component summary table carrying the six step estimates, units, bands, standard errors, and Combine inputs (`F_carry`, `m_DER`, `T_2028`, `E_2028`, `LCB_95`, `UCB_95`, verdict).
3. `bto_2028_adequacy_certification_model.xlsx`: executive board workbook with 5 authentic domain-native tabs: `00 Adequacy Verdict` (opens directly on the certification call, `[1,732.4, 1,957.0]` vs `[1,450, 2,250]`, live Excel formulas combining the 3 component tabs), `01 Feeder Carryover` (Baltic Coastal and Inland Forest dynamic carryover estimates, lagged-weather diagnostics, and sensitivity summary), `02 Substation DER Factors` (Industrial-Ring and Regional-Hub multipliers, eigenvalue and Bai-Ng diagnostics, and sensitivity summary), `03 110kV Cascade Network` (network multiplier, 96-bus Leontief load-growth schedule, Anselin/W2X diagnostics, and sensitivity summary), and `04 Conformation Ledger` (row counts, kWh-to-MWh cutover check, NDJSON revision settlement check, XML admittance row-sum check, and distractor exclusions). Keep all factorial/variant tables strictly inside `generator/core.py` and the design note, never as extra audit tabs in the workbook or final answer writeup.

Free: Authentic Lithuanian county/feeder/substation naming, realistic document prose and formatting in LibreOffice/openpyxl, non-load-bearing descriptive texture in the two distractors, and visual chart layout on `00 Adequacy Verdict`.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2026-2028 annualized post-storm distribution outage carryover | hard | S1 | Baltic Coastal 3,431.3 MWh/yr (3,220.0 to 3,680.0); Inland Forest 2,457.5 MWh/yr (2,100.0 to 2,650.0) | 25.0 |
| Independent step 2: 2028 primary substation DER reverse-flow severity multipliers | hard | S2 | Industrial-Ring 1.348 (1.307 to 1.397); Regional-Hub 1.231 (1.194 to 1.284) | 25.0 |
| Independent step 3: 2028 110 kV meshed network equilibrium multiplier and cascading load-growth burden | hard | S3 | Network Multiplier 3.069 (2.942 to 3.184); Cascading Burden 717.3 MWh/yr (693.7 to 738.8) | 25.0 |

Pair test: Every step's graded figures are strictly invariant (`0.000` movement) when every other step's stumps are lost. Dropping S1 alone moves E_2028 CI to `[1,264.0, 1,404.3]` (`RELEASE_STANDBY`), leaving Step 2 and Step 3 untouched; dropping S2 alone moves E_2028 CI to `[3,080.9, 3,451.5]` (`MANDATE_EXPANSION`), leaving Step 1 and Step 3 untouched; dropping S3 alone moves E_2028 CI to `[656.8, 740.8]` (`RELEASE_STANDBY`), leaving Step 1 and Step 2 untouched. Dropping pairs: S1+S2 -> `[2,249.4, 2,474.9]` (`AUDIT_CEILING`), S1+S3 -> `[479.2, 531.5]` (`RELEASE_STANDBY`), S2+S3 -> `[1,168.0, 1,306.4]` (`RELEASE_STANDBY`), S1+S2+S3 -> `[852.9, 936.6]` (`RELEASE_STANDBY`).

Combine: `E_2028 = T_2028 * m_DER * F_carry`, where `F_carry = 1 + (C_coast + C_forest) / 6,000.0 = 1.9815`, `m_DER = 0.55 * m_ring + 0.45 * m_hub = 1.2955`, and `T_2028 = 717.3 MWh/yr`, yielding `E_2028 = 1,841.3 MWh/yr` with log-scale Delta-method two-sided 95% CI `[1,732.4, 1,957.0] MWh/yr` (`rel_SE = 3.11%`). Combine figures (`E_2028`, `LCB_95`, `UCB_95`) depend on all three steps and are never graded inside the 75 step points; only the single statutory certification call (`HOLD_BASELINE`) is graded in Recommendation (`15.0 pts`).

Points shape: Three independent all-hard steps at `25.0 / 25.0 / 25.0` (total `75.0`, each within 20 to 30, largest sub-item `12.5 < 20`) + `15.0` Recommendation + `10.0` Instruction Following = `100.0`. One hard step lost earns `60.0` (60/60/60); any two hard steps lost earn `35.0` (35/35/35); reflex, rigorous, calibrated, cutoff, generous, and hedge routes all earn `10.0`.

## Alternative paths

Valid routes:
- Step 1 (consistent dynamic-panel estimators): Arellano-Bond 2-step Diff-GMM `3,431.3 / 2,457.5` (golden), Arellano-Bond 1-step Diff-GMM, Blundell-Bond 2-step/1-step System GMM, fixed-point Nickell-Kiviet LSDVC (`3,561.6 / 2,487.8`), canonical single-IV Anderson-Hsiao (`3,481.8 / 2,139.2`), weather-augmented Anderson-Hsiao Diff-IV (`3,536.5 / 2,387.1`), Arellano-Bover 2-step FOD-GMM, exogenous weather-lag Diff-IV, and 2% trimmed / Huber-weighted GMM all land strictly inside `[3,220.0, 3,680.0]` and `[2,100.0, 2,650.0]` MWh/yr.
- Step 2 (14 consistent interactive-factor estimators): Bai (2009) iterative IFE at `r = 2` (`1.348 / 1.231`, golden) and over-specified ranks `r = 3, 4, 5`, County x Month demeaned Bai IFE (`r = 2, 3`), small-penalty debiased nuclear-norm IFE (`1.362 / 1.253`; iteratively debiased converges to `1.348 / 1.231`), ALS random-init IFE, ridge-regularized IFE, Huber/trimmed IFE, and 36-month sub-period IFE (`2023-25`, `2022-24`) all land strictly inside `[1.307, 1.397]` and `[1.194, 1.284]`.
- Step 3 (12 consistent spatial-econometric estimators): Exact-Jacobian SAR-MLE (`3.069 / 717.3`, golden), Lee-Yu bias-corrected SAR-MLE, Kelejian-Prucha GS2SLS (`[WX, W^2X]` and `[WX, W^2X, W^3X]`), optimal 2-step Spatial GMM, Spatial LIML, unconstrained Spatial Durbin MLE (`SDM-MLE`), no-Z SAR-MLE, subsample `s >= 50` SAR-MLE, trimmed GS2SLS, and Huber SAR-MLE all land strictly inside `[2.942, 3.184]` and `[693.7, 738.8] MWh/yr`.
- Combine uncertainty propagation: Log-scale Delta method (`[1,732.4, 1,957.0]`), linear Delta method (`[1,729.1, 1,953.5]`), and conservative SE scaling (`0.80x` to `1.50x`) produce 0/5 flips and 0/2,520 Cartesian flips across all valid step combinations.

Wrong approaches:
- Step 1 Dynamic Within-FE (TWFE) OLS (`1,559.2 / 1,043.0 MWh/yr`, flipping to `RELEASE_STANDBY [1,264.0, 1,404.3]`): suffers short-panel Nickell bias (`rho = 0.419 / 0.362` vs `0.683 / 0.631`) despite beating GMM on calm 2022-2024 Coastal within-sample 2024 residual RMSE (`1.549 vs 1.633`; strict OOS `2.438 vs 2.469`), ruled out by exogenous lagged-weather differenced moment orthogonality (`z = 7.31` vs `0.25`). First-Differenced OLS (`389.2 / 205.4`, `z = 13.73`) collapses persistence; Pooled OLS (`6,173.9 / 4,781.4`, `z = 7.33`, `MANDATE_EXPANSION`) confounds alpha_i with persistence.
- Step 2 Additive TWFE + County x Month FE (`2.400 / 2.165`, `m_DER = 2.294`, flipping to `MANDATE_EXPANSION [3,080.9, 3,451.5]`), Rank-1 Bai IFE (`2.390 / 2.159`, `MANDATE_EXPANSION`), and Pesaran CCEP (`2.399 / 2.171` global, `2.406 / 2.175` county-split, `MANDATE_EXPANSION`): ruled out by empirical Marchenko-Pastur residual singular-value excess (`232.3`, `23.8`, and `215.4 / 140.8` vs empirical bulk edge `17.0`, exact `17.05`), unsigned `CD_abs` (`446.6` vs `93.6`), Pesaran scaled LM (`1,518.1` vs `6.25`), and Bai-Ng `IC_p2` (`2.106` at `r = 0`, `0.278` at `r = 1` vs `-0.067` at `r = 2`).
- Step 3 Non-spatial Bus-FE OLS (`M_net = 1.000`, `T_2028 = 271.7`, flipping to `RELEASE_STANDBY [656.8, 740.8]`), 1-hop SLX (`1.743 / 475.0`), and naive Spatial-Lag OLS `Y ~ WY + X + Z` (`4.569 / 1,039.6`, flipping to `MANDATE_EXPANSION [2,512.0, 2,835.1]`): ruled out by Anselin `RLM_lag = 6,217.3` vs `RLM_err = 4.1` and 2-hop `W^2 X` residual orthogonality (`z = 6.38`, `8.21`, `2.27` vs `0.53`).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2025 multi-format BTO operational archives (12,000 feeder-years, 30,720 calendar-aligned weekly -> 7,680 monthly substation records, 96x96 admittance matrix W, 24,000 bus snapshots, 2 distractors excluded) | assembly-reconciliation | `bto_asset_registry.sqlite`, `gridpulse_migration_release_note.txt`, `grid_110kv_intertie_topology.xml`, `bto_2028_adequacy_standard.pdf` | Exact counts & IDs | unfinished chain: misses kWh-to-MWh cutover, provisional NDJSON revisions, or distractor exclusion | - | Instruction following (10 pts) |
| R2 | Annualized 2026-2028 post-storm distribution carryover: Baltic Coastal `3,431.3 MWh/yr`, Inland Forest `2,457.5 MWh/yr` | modeling | Exogenous lagged-weather moment orthogonality (`z = 0.25` vs `7.31` TWFE) and consistent dynamic-panel estimators | Coastal `3,220.0 to 3,680.0`; Forest `2,100.0 to 2,650.0` | method shortcut: fits Dynamic Within-FE OLS (`1,559.2 / 1,043.0`, Nickell bias) confirmed by lower calm 2022-2024 Coastal RMSE (`1.549 vs 1.633`) | R1 | Step 1 result (25.0 pts) |
| R3 | Projected 2028 substation DER reverse-flow severity multipliers: Industrial-Ring `1.348`, Regional-Hub `1.231` | decomposition-attribution | Bai-Ng `IC_p2` (`-0.067` at `r=2`), empirical Marchenko-Pastur residual spectrum (`17.3` vs `17.0`), and 14 consistent IFE estimators | Ring `1.307 to 1.397`; Hub `1.194 to 1.284` | self-confirming check: fits additive TWFE + County x Month FE (`2.400 / 2.165`, `R^2 = 0.644`), Pesaran CCEP, or stops at Rank-1 PCA (`2.390 / 2.159`) | R1 | Step 2 result (25.0 pts) |
| R4 | Projected 2028 110 kV network equilibrium multiplier `3.069` and cascading load-growth burden `717.3 MWh/yr` | uncertainty | Anselin `RLM_lag = 6,217.3` vs `RLM_err = 4.1`, 2-hop `W^2 X` test (`z = 0.53`), and 12 consistent SAR estimators | Multiplier `2.942 to 3.184`; Burden `693.7 to 738.8` | method shortcut: fits non-spatial bus-FE OLS (`1.000 / 271.7`, `R^2 = 0.594`), 1-hop SLX (`475.0`), or simultaneous Spatial-Lag OLS (`4.569 / 1,039.6`) | R1 | Step 3 result (25.0 pts) |
| R5 | 2028 statutory grid reliability adequacy verdict: `HOLD_BASELINE` (`E_2028 = 1,841.3 MWh/yr`, 95% CI `[1,732.4, 1,957.0]` strictly inside `[1,450, 2,250]`) | synthesis | Statutory interval decision rule in `bto_2028_adequacy_standard.pdf` (0/2,520 Cartesian flips) | Exact call `HOLD_BASELINE` | narrow look: combines biased Step 1/2/3 estimates into `[852.9, 936.6]` and recommends `RELEASE_STANDBY` | R2, R3, R4 | Final recommendation (15.0 pts) |

Carry-forward: Step 1 (`25.0 pts`) owns `S1_Coastal_Carryover_MWh` (`12.5`) and `S1_Forest_Carryover_MWh` (`12.5`), moved solely by `S1`. Step 2 (`25.0 pts`) owns `S2_Ring_DER_Multiplier` (`12.5`) and `S2_Hub_DER_Multiplier` (`12.5`), moved solely by `S2`. Step 3 (`25.0 pts`) owns `S3_Network_Multiplier` (`12.5`) and `S3_Cascade_Burden_T2028_MWh` (`12.5`), moved solely by `S3`. Combine outputs (`E_2028`, `LCB_95`, `UCB_95`) carry no step points; Recommendation (`15.0 pts`) grades only the single certification call `HOLD_BASELINE`.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed multi-format BTO archives and required deliverables | Missed | Right | Right |
| R2 Step 1 post-storm distribution carryover (Coastal & Forest) | Missed | Missed | Right |
| R3 Step 2 substation DER reverse-flow multipliers (Ring & Hub) | Missed | Missed | Right |
| R4 Step 3 110 kV network multiplier and cascading load-growth burden | Missed | Missed | Right |
| R5 2028 statutory adequacy certification verdict (HOLD_BASELINE) | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (priced at Stage 2 by generator/core.py v6 rubric table).
Largest single hint: Naming Step 1 Nickell bias, Step 2 rank-2 interactive factors, or Step 3 spatial autoregressive feedback rescues at most 1 of 5 results (`25.0 pts`, still `35/100` total and still wrong call); moreover, every stump's coded 1-step post-hint shortcut keeps `0%` of its own step and misses the call.
Pair estimate: 10.0 on the careful/rigorous route (and 35.0 even if a frontier run cracks one hard step cleanly, strictly below the 45.0 paper bar and 50.0 platform bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Pre-July-2023 outage energy unit in `DMS-Legacy` CSV exports | Raw numbers read as MWh vs divided by 1,000 from kWh | Divide pre-2023-07-01 `UNIT=kWh` rows by 1,000 | Filed schema cutover table in `bto_asset_registry.sqlite` and `gridpulse_migration_release_note.txt` |
| SF2 | Multiple `rev_seq` entries per substation-month in NDJSON inverter log | Mean across revisions vs latest `max(rev_seq)` settled revision | Latest `max(rev_seq)` settled revision | Filed settlement convention in `gridpulse_migration_release_note.txt` |
| SF3 | Step 1 scaling reference `E_dist_ref` and Step 2 scaling reference `Y_0` | Recomputed from raw empirical sums/means of `Y1`/`Y2` vs filed statutory scaling references `6,000.0 MWh/yr` and `2.00 MWh/substation-month` | Filed statutory scaling references `E_dist_ref = 6,000.0 MWh/yr` and `Y_0 = 2.00 MWh/substation-month` with 3-year annualized carryover `(rho + rho^2 + rho^3)/3` | Filed exact statutory definitions in `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx` |
| SF4 | Weekly-to-monthly grouping of `substation_weekly_der_outages_2022_2025.csv` | ISO-week cross-month assignment vs exact calendar month (`YYYY-MM-01/08/15/22`) | 4 calendar-aligned weekly settlement periods strictly inside each calendar month (`30,720` rows -> exact `7,680` substation-months under both `year_month` and `period_date[:7]`) | Calendar-aligned settlement dates filed in `gridpulse_migration_release_note.txt` (zero boundary ambiguity) |
| SF5 | Dimensional parity of Step 3 bus outage column `Y3` and load column `X3` | Weekly MWh requiring x52 scaling vs annualized ENS rate (`annualized_contingency_ens_mwh_yr`, `MWh/yr`) against `bus_peak_load_mw` (`MW`) | `annualized_contingency_ens_mwh_yr` (`MWh/yr`) regressed on `bus_peak_load_mw` (`MW`), giving exact `(MWh/yr)/MW` slope parity with `dL3` (`MW`) | Explicit column names and dimensional definitions in `bto_2028_adequacy_standard.pdf` and `grid_110kv_bus_contingency_2021_2025.csv` |
| SF6 | Consistent dynamic-panel estimator family on Step 1 | AB 1-step/2-step Diff-GMM, Blundell-Bond System GMM, Kiviet LSDVC, Anderson-Hsiao IV, FOD-GMM, weather-lag IV | AB 2-step Diff-GMM (`3,431.3 / 2,457.5`) | `same call` (all 15 consistent estimators fall inside band and give `HOLD_BASELINE`, 0/2,520 flips) |
| SF7 | Interactive factor rank `r >= 2` and regularization on Step 2 | Bai IFE `r = 2, 3, 4, 5`, County-demeaned IFE, debiased nuclear-norm, Huber/trimmed/sub-period IFE | Bai IFE `r = 2` (`1.348 / 1.231`) | `same call` (all 14 IFE estimators fall inside band and give `HOLD_BASELINE`; `r = 0, 1` ruled out by Bai-Ng `IC_p2` and MP edge) |
| SF8 | Physical 110 kV tie-line coupling weight matrix `W` normalization | Unweighted binary adjacency vs row-normalized electrical admittance share `Y_ij / sum_k Y_ik` | Row-normalized admittance share `W_ij = Y_ij / sum_k Y_ik` | Filed physical fault-sharing definition in `bto_2028_adequacy_standard.pdf` |
| SF9 | Consistent spatial econometric estimator family on Step 3 | Exact-Jacobian SAR-MLE, Lee-Yu SAR-MLE, GS2SLS (`W^2`/`W^3`), Spatial GMM, LIML, unconstrained SDM-MLE | Exact-Jacobian SAR-MLE (`3.069 / 717.3`) | `same call` (all 12 spatial estimators fall inside band and give `HOLD_BASELINE`; NonSp/SLX/SAR-OLS ruled out by RLM and `W^2 X` z-test) |
| SF10 | Two-sided 95% confidence interval formula for `E_2028` | Log-scale Delta method vs linear Delta method vs 0.8x-1.5x conservative SE scaling | Log-scale Delta method `[1,732.4, 1,957.0]` | `same call` (0/5 SE-robustness flips; min margins `+211.5` above 1,450 and `+190.4` below 2,250) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Statutory adequacy deadband `[L_low, L_high]` | `1,450.0` and `2,250.0 MWh/yr` | `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx` (`04_Statutory_Deadband`) |
| Filed statutory distribution scaling reference `E_dist_ref` | `6,000.0 MWh/yr` | `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx` (`03_Distribution_Reference`) |
| Step 1 2026-2028 annualized carryover (Coastal / Forest) | `3,431.3` / `2,457.5 MWh/yr` | 15 consistent dynamic-panel estimators (measured spread `449.5` / `324.4`, all inside bands) |
| Filed 2028 DER reverse-flow index shifts (`Delta_X_ring`, `Delta_X_hub`) | `2.00` / `1.80` index units | `bto_2028_adequacy_plan.xlsx` (`02_2028_DER_Targets`) |
| Filed statutory pre-DER scaling reference (`Y0_ring`, `Y0_hub`) and class weights | `2.00` / `2.00 MWh/substation-month`; `0.55` / `0.45` | `bto_2028_adequacy_standard.pdf` and `bto_2028_adequacy_plan.xlsx` (`02_2028_DER_Targets`) |
| Step 2 2028 DER severity multipliers (Ring / Hub) | `1.348` / `1.231` | 14 consistent IFE/nuclear-norm estimators (measured spread `0.069` / `0.059`, all inside bands) |
| Scheduled 2028 110 kV bus load additions `dL_2028` | 96-bus vector summing to `430.0 MW` | `bto_2028_adequacy_plan.xlsx` (`01_2028_Load_Additions`) |
| Physical 110 kV bus tie-line admittance matrix `W` | `96 x 96` row-normalized admittance shares | `grid_110kv_intertie_topology.xml` + `bto_2028_adequacy_standard.pdf` |
| Step 3 110 kV network multiplier & cascading burden | `3.069` / `717.3 MWh/yr` | 12 consistent SAR/GS2SLS/GMM/SDM estimators (measured spread `0.134` / `18.0`, all inside bands) |
| Confidence level for interval certification | Two-sided `95%` (`z = 1.9600`) | `bto_2028_adequacy_standard.pdf` and `prompt.txt` |

Variant battery: 42 variants of all modelled transports in `core.py` (spanning all 15 Step 1 dynamic-panel variants, all 14 Step 2 interactive-factor variants, and all 12 Step 3 spatial-econometric variants, plus all `15 x 14 x 12 = 2,520` Cartesian combinations and 5 SE-propagation checks), all filing one answer (`HOLD_BASELINE`) with 0/2,520 flips across 5/5 consecutive seeds `22141..22145`.

## Tried and rejected

- Architecture 1 (2026-11-12, Delmont Power and Light): spent on first platform round; both runs landed exact call and all priced judgments unprompted (`runs/arch1_triage.md`).
- Architecture 2 (2026-11-13, Brandvold Public Utilities gas balance): returned at review (reward 71.0, stumped type match failed); only unauthorized-use screen held (`L47`), one hard step carried the call.
- Architecture 3 (2026-12-08, draft gas balance): withdrawn at architect Part D audit before card registration; repaired-leak walk-back catch failed.
- Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI): spent on first single-response run (`runs/arch4_run1_unfinished.md`); cracked Steps 1 and 2 unprompted, missing only Step 3 (`57.5/100`).
- Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7): spent on first run (`runs/v5_run1.md`, `runs/v5_triage.md`); cracked Steps 1 (`R130`) and 2 (`R131`), losing only Step 3 (`~60/100`).
- Architecture 6 (2026-12-11, Sjeverojadranska Distribucija 2027 commercial-loss cover): spent on first run (`runs/v6_run1.md`, `runs/triage.md`); cracked Steps 1 (`R141`) and 2 (`R142`), missing only Step 3 (`L129`, `~75/100`, Holistic Audit v6 score 2).
- Architecture 7 (2026-12-11, Red Austral de Transmision S.A., Chile): retired before submission after 2026-12-11 closed-strategy and house-template audit (OS-21, OS-03, 5/6 house-template tells).
- Architecture 8 (2026-12-12, Caledonian Grid Transmission Ltd, Scotland): spent on first run (`runs/arch8_run1.md`, `runs/arch8_triage.md`); cracked all 3 mechanisms unprompted (`R160-R162`, `80/100`, Holistic Audit v6 score 2).
- Architecture 9 (2026-12-12, Rete Elettrica Padana S.A., Northern Italy): spent on first run (`runs/arch9_run1.md`, `runs/arch9_triage.md`); 44m stdlib rollout cracked S1 (`R179`) and S2 (`R180`), while S3 (`L143`, `anchored_second_reading` under legacy prior shift) held 0/5 (`75/100`, Holistic Audit v6 score 2).
- Architecture 10 (2026-12-12, Pohjanmaa Alueverkko Oy, Finland): reached READY (`NO LEAK`, `DETERMINISTIC / APPROVE`), then replaced 2026-12-13 before upload after sibling draw pushed its lessons onto `skeleton.house_lesson` warnings.
- Architecture 11 (2026-12-13, Redes Eletricas do Tejo e Norte, S.A., Portugal): spent on first single-response run (`runs/arch11_run1.md`, `runs/arch11_triage.md`, `runs/arch11_holistic_check_v6.md`); Response 1 missed the Coimbra award solely via Step 2 (`E2`, `L147`, 1/6 in band) while cracking Step 1 (`R184`), Step 3 (`R185`), and Step 4 (`R186`); Holistic Audit v6 failed (score 2, `0.66`); run-triage `REDESIGN`.
- Architecture 12 (2026-12-13, Steiermark Netzbetrieb GmbH, Austria): spent on first single-response platform run (`runs/arch12_run1.md`, `runs/arch12_triage.md`, `runs/arch12_holistic_check_v6.md`); Response 1 (26m, 191 resources) cracked Step 1 (`R192`) and Step 3 (`R193`), missing only Step 2 (`L147`, 0/4 in band); Holistic Audit v6 failed (score 2, `0.60`, determinism pinned); run-triage `REDESIGN` (`58.0/100`).
- Architecture 13 (2026-12-13, Jysk-Fynsk Elnet A/S, Jutland and Funen, Denmark): spent on first single-response platform run (`runs/arch13_run1.md`, `runs/arch13_triage.md`, `runs/arch13_holistic_check_v6.md`); Response 1 (27m, 208 resources) missed the P2 call solely via Step 2 (`L148` municipal-permit IV-as-control, 0/2), while cracking Step 1 (`R197` +20.7-sigma utilization hinge, 2/2) and Step 3 (`R198` exact 0/616 T+1 bijection + noiseless 0.8000 reach ratio, 3/3); Holistic Audit v6 failed (score 2, `0.59`, determinism pinned); run-triage `REDESIGN` (`60.0/100`). Re-rooted to Architecture 14 in Lithuania (`EUR`) with `single_figure_and_uncertainty_bound` / `act_if_interval_clears_line` and three virgin econometric lessons.
- Architecture 14 candidate: Masked series-system substation component failure with Stage-2 lab autopsy -> killed at paper screen because partial cause masking resolved by an autopsy subsample sits adjacent to `OS-08` (MNAR) and `OS-36` (source calibration on checked cases).
- Architecture 14 candidate: Heteroskedastic log-outage retransformation (Manning-Mullahy 2001) -> killed at paper screen because a log-link Gamma or Poisson QMLE GLM directly on raw outage MWh bypasses log-scale smearing bias without noticing heteroskedasticity.
- Architecture 14 candidate: Single-equation Stochastic Frontier Analysis (Aigner-Lovell-Schmidt composed error) -> killed at paper screen because Half-Normal vs Exponential MoM disagree by 2.02x on identical residual skewness, creating an unpinned parametric-family determinism fork.
- Architecture 14 candidate: Sequential-exogeneity maintenance feedback (`X_{t+1} ~ Y_t`) -> prototyped in Python and outperformed by pure dynamic-panel Nickell bias (`dynamic_panel_nickell_bias`), which produced cleaner 2x+ TWFE downward bias (`0.419 vs 0.683`) with zero exposure variable and zero `OS-17` adjacency.

## Draw

Analysis type: etl
Answer shape: reconciled-table
Weight: attribution
Data-native sentence: Certifying Baltijos Tinklo Operavimas AB's 2028 statutory grid-reliability adequacy interval across Lithuania's 110/10 kV system requires conforming multi-format legacy-migrated telemetry, NDJSON inverter logs, and XML admittance graphs while solving three semi-parametric identification failures (short-panel Nickell fixed-effects bias on feeder storm carryover, rank-2 county-demeaned interactive factors on substation DER stress, and simultaneous multi-hop spatial autoregressive feedback on the 110 kV meshed network).
People: Ignas Kairys, Armandas Gagys, Saulius Urbonas, Milana Pocius, Jolanta Jankauskas, Marija Kalvaitis, Kristupas Kazlauskas, Dominykas Kavaliauskas (drawn via `guard.py names --geo lithuania --seed 22141`).

## Deep reasoning

Task type: grid-reliability-outage-analysis
Domain test: Every mechanism is native Baltic 110/10 kV electric utility reliability engineering: post-storm overhead splice/insulation fatigue persistence after the December 2025 freezing-rain event, unobserved regional synoptic weather-irradiance interactive loading on primary substations integrating utility-scale solar/BESS reverse power flow, and Kirchhoff electrical-admittance cascade equilibrium across a meshed 96-bus 110 kV transmission ring under scheduled industrial load additions.
Swap: Swapping domain nouns out of electric power systems breaks the physical admittance-share network matrix `W_ij = Y_ij / sum_k Y_ik`, the 110/10 kV transmission-substation-feeder hierarchy, the kWh-to-MWh SCADA migration, and the statutory reliability deadband `[1,450, 2,250] MWh/yr`.
Where the weight sits: Evenly across three independent semi-parametric estimation and identification steps (`25 / 25 / 25`) feeding one system-wide interval certification verdict (`15`) plus multi-format ETL conformation (`10`).
Layer 1: July 2023 `DMS-Legacy -> GridPulse v4` kWh-to-MWh unit cutover and legacy asset ID rename in SQLite; 30,720-row calendar-aligned weekly-to-monthly substation aggregation (`YYYY-MM-01/08/15/22`); append-only NDJSON `rev_seq` inverter export settlement; XML 110 kV bus admittance parsing and EET/UTC alignment; two unlabelled bulk-energy distractors (subsea HVDC market flows JSON and municipal CHP district-heating XLSX).
Not one thing: Three completely orthogonal, disjoint-archive, all-hard analytical steps on three distinct axes (`when`, `against`, `unit`); fixing any one stump alone earns only `35/100` and still files the wrong certification verdict.
One-fact test: Every stump's coded 1-step post-hint shortcut (`FD-OLS` for S1, `Rank-1 IFE` for S2, `Spatial-Lag OLS` for S3) keeps `0%` of its step and files a wrong call (`RELEASE_STANDBY` or `MANDATE_EXPANSION`), leaving 4 dependent estimation steps even after the problem is stated out loud.
Not semantics: Every schema migration, ID crosswalk, NDJSON revision rule, and physical admittance normalization is unambiguously filed in `gridpulse_migration_release_note.txt`, `bto_asset_registry.sqlite`, and `bto_2028_adequacy_standard.pdf`; cleaning the data 100% accurately still lands `10/100` under standard econometric routes.
Not rule application: Applying the statutory formula `E_2028 = T_2028 * m_DER * F_carry` and `[1,450, 2,250]` interval rule word-for-word to standard careful estimators (`TWFE`, `TWFE+County x Month`, `Non-spatial OLS`) yields `[852.9, 936.6]` (`RELEASE_STANDBY`, `10/100`).
Estimand: Projected 2028 system-wide compound grid adequacy exposure `E_2028` (MWh/yr) and its two-sided 95% confidence interval `[LCB_95, UCB_95]` certified against `[1,450.0, 2,250.0] MWh/yr`.
No decoy: No official-looking rival formula or false summary report is filed anywhere in `target/`.
No replay: No archive column or closed period observes the 2028 compound exposure or acts as a target-leaking calibration key.
Pinned: 0/2,520 Cartesian flips across 15 Step 1, 14 Step 2, and 12 Step 3 consistent estimators; 0/5 SE-propagation flips; 5/5 consecutive seeds `22141..22145` CORE PASS level 5 with strict positivity (`min(Y1, Y2, Y3, X3) > 0`).
Run forecast: Frontier 1.5 to 2 hour solvers reliably conform all files (`10/10` IF) and run Dynamic TWFE OLS (confirmed by lower calm 1-step RMSE), additive TWFE + County x Month FE (or Rank-1 PCA), and Non-spatial OLS / 1-hop SLX / Spatial-Lag OLS, missing at least 2 of 3 hard steps and the call (`10/100` to `35/100`).
Strategy label: Three virgin semi-parametric identification biases (short-panel Nickell dynamic FE bias, rank-2 interactive fixed-effects factor confounding, and simultaneous spatial autoregressive network feedback) combined into one system-wide interval adequacy test.
Lesson: `dynamic_panel_nickell_bias`, `interactive_fixed_effects_factor_bias`, `spatial_autoregressive_network_multiplier` (all 3 off the 55 closed strategies, off all 14 synonym families, and 0 prior uses across the entire corpus).

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| Permanent feeder vulnerability alpha_i interacting with short-panel demeaning (Nickell bias) | Real (universal dynamic panel econometrics across all 2,400 feeders) | No (present identically across all Coastal and Forest feeders) | Lagged-weather differenced-residual orthogonality `z = 7.31` vs `0.25` | 4-step GMM / Kiviet LSDVC / FOD-GMM estimation | Pass |
| Rank-2 county-demeaned regional latent substation factors lam_i' f_t | Real (unobserved synoptic irradiance/wind loading across all 160 substations) | No (spans all 8 counties and both Ring and Hub classes) | Marchenko-Pastur residual spectrum (`232.3` vs `16.0`), Pesaran CD (`446.6`), Bai-Ng `IC_p2` min at `r = 2` | 4-step iterative Bai IFE or debiased nuclear-norm fit | Pass |
| Simultaneous admittance-weighted 110 kV network cascade coupling rho W Y | Real (Kirchhoff multi-hop fault-current sharing across all 96 interconnected buses) | No (governs the entire meshed 96-bus transmission ring) | Anselin `RLM_lag = 6,217.3` vs `RLM_err = 4.1` and 2-hop `W^2 X` test (`z = 6.38` vs `0.53`) | 4-step exact-Jacobian SAR-MLE or GS2SLS + Leontief inverse | Pass |

## Data provenance

Source: generated (synthetic process-native simulation locked to `task22/generator/core.py` seed `22141`).
Behaves like the real thing: Stationary 35-year burn-in AR(1) feeder outage panels with strictly positive annual MWh (`min = 24.41`) and realistic winter wind-icing variance (`R^2 ~ 0.45`), calendar-aligned weekly-to-monthly substation DER reverse-flow telemetry (`min monthly = 9.14 MWh/mo`, `R^2 ~ 0.64`), and meshed 96-bus 110 kV ring-and-chord admittance topology (`avg degree ~ 3.8`, strictly positive `Y3 >= 5.66 MWh/yr` and `X3 >= 36.03 MW`, non-spatial `R^2 ~ 0.59`, zero noiseless ratios or visual cliffs).
Genuine patterns: (1) December 2025 freezing-rain shock propagating autoregressively across Baltic Coastal and Inland Forest 10 kV feeders; (2) county-demeaned synoptic weather and irradiance factors loading heterogeneously onto primary substations with expanding DER export intensity; (3) multi-hop Kirchhoff fault propagation across electrically adjacent 110 kV transmission buses weighted by tie-line admittance shares.
Problems by process: July 2023 `DMS-Legacy -> GridPulse v4` kWh-to-MWh schema migration and legacy asset code rename; calendar-aligned weekly-to-monthly telemetry aggregation (`YYYY-MM-01/08/15/22`); append-only NDJSON inverter export settlement revisions (`rev_seq`); XML topology parsing and EET/UTC snapshot alignment; two authentic non-admin Baltic energy distractors.
Breadth: 12 shipped files across 9 formats (`csv`, `sqlite`, `jsonl`, `xml`, `tsv`, `xlsx`, `pdf`, `json`, `txt`), including two large messy operational CSVs (`30,720` and `24,000` rows) plus a `12,000`-row feeder panel.

## Template check

Chain signature: assembly-reconciliation -> modeling -> decomposition-attribution -> uncertainty -> synthesis
Question form: whether (deliverables: `csv+json+xlsx`, 0 prior corpus uses; combination_structure: `single_figure_and_uncertainty_bound`, 0 prior corpus uses; decision_form: `act_if_interval_clears_line`, 0 approved/submitted/RUNS uses)
Nearest build: `task19` (severity none on skeleton: shares only `act_if_interval_clears_line`; 0 shared lessons, 0 shared mechanisms, 0 shared moves, max driver similarity `0.03` across full corpus).

## Frontier check

Precedents: Step 1 (`L93`, `L140`, `L141`: in-sample/calm-year self-confirming panel fits ignoring dynamic structural diagnostics), Step 2 (`L93`, `L94`, `L148`: additive fixed-effects models with clean covariate residuals ignoring cross-unit structural dependence), Step 3 (`L99`, `L147`, `L148`: direct OLS or endogenous-variable-in-OLS ignoring simultaneity and multi-hop structural equilibrium).
Shallow path checks: Step 1 Within-FE OLS passes feeder-FE F-test (`p < 1e-100`), normal residuals, and beats AB2 on calm 2024 1-step RMSE (`1.549 vs 1.633`), refuted by lagged-weather moment orthogonality (`z = 7.31 vs 0.25`); Step 2 additive TWFE + County x Month FE passes `R^2 = 0.644` and flat residual plots against all observed columns, refuted by Marchenko-Pastur spectrum (`232.3 vs 16.0`), Pesaran CD (`446.6`), and Bai-Ng `IC_p2`; Step 3 non-spatial OLS passes `R^2 = 0.594` and own-load scatter, refuted by Anselin `RLM_lag = 6,217.3` vs `RLM_err = 4.1` and 2-hop `W^2 X` test (`z = 6.38 vs 0.53`).
Assumption made false: (1) Strict exogeneity of demeaned lagged outcomes in a 5-year panel (`county_winter_weather_2021_2025.tsv` tests it via lagged weather moments); (2) Additivity of unit and County x Month fixed effects (`substation_weekly_der_outages_2022_2025.csv` tests it via residual singular values and Pesaran CD); (3) Bus-level independence or 1-hop / exogenous neighbor lag (`grid_110kv_intertie_topology.xml` + `grid_110kv_bus_contingency_2021_2025.csv` test it via Anselin RLM and 2-hop `W^2 X`).
Forcing: All 42 family variants (and all 2,520 Cartesian combinations + 5 SE variants) keep `[LCB_95, UCB_95]` strictly inside `[1,450, 2,250]` with minimum margins `+211.5` and `+190.4 MWh/yr`; every single shortcut, pair drop, over-correction, one-fact fix, and run route misses the deadband on both sides (`RELEASE_STANDBY`, `AUDIT_FLOOR`, `AUDIT_CEILING`, `MANDATE_EXPANSION`).
Noun swap: Nearest library build `guide:fx-hedges` (4 pension portfolios tested on 2-sided 95% CI): zero lessons, mechanisms, or moves transfer; here there is one single system-wide adequacy figure formed from three disjoint electrical-grid econometric systems rather than 4 portfolio hedges.
Run routes: `calibrated` (`[906.8, 995.9]`, `RELEASE_STANDBY`, `10/100`), `cutoff` (`[1,426.0, 1,660.0]`, `AUDIT_FLOOR`, `10/100`; `cutoff:trim80` wrong), `generous` (`[6,492.0, 6,997.0]`, `MANDATE_EXPANSION`, `10/100`), `hedge` (`[1,308.0, 1,518.0]`, `AUDIT_FLOOR`, `10/100`; `hedge:75_25` wrong).
Validation handles: None on the 2028 target; every diagnostic is an internal structural identification check (`observes_target: false`) that refutes standard routes without revealing any target figure.
Forward window: Scheduled 2028 DER reverse-flow shifts (`+2.00 / +1.80`) sit deep inside historical `X` support (`-7.66 to 13.89`, `q99 = 7.93`, zero `OS-52` extrapolation); 2026-2028 post-storm carryover decays strictly from the observed December 2025 shock; 2028 load additions (`430.0 MW` across 96 buses) enter linearly through the equilibrium Leontief inverse.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Short-panel dynamic Nickell bias (S1) | Within-FE OLS is unbiased for AR(1) persistence in a 5-yr panel (`L93`, `L140`, `L141`) | `county_winter_weather_2021_2025.tsv` lagged-weather moment test (`z = 7.31` vs `0.25`) | None (0 failed) | kept |
| Rank-2 interactive fixed effects (S2) | Additive TWFE + County x Month FE captures regional shocks (`L93`, `L94`, `L148`) | Cross-substation residual MP spectrum (`232.3` vs `16.0`) and Bai-Ng `IC_p2` on `der_inverter_reverse_flow_2022_2025.jsonl` | None (0 failed) | kept |
| Meshed 110 kV spatial autoregressive multiplier (S3) | Non-spatial OLS, 1-hop SLX, or Spatial-Lag OLS recovers network load impact (`L99`, `L147`, `L148`) | `grid_110kv_intertie_topology.xml` Anselin `RLM_lag = 6,217.3` vs `RLM_err = 4.1` and 2-hop `W^2 X` (`z = 6.38` vs `0.53`) | None (0 failed) | kept |
| Heteroskedastic log-retransformation | Global Duan smearing recovers conditional mean | Gamma/Poisson log-link GLM bypasses without diagnosing heteroskedasticity | Solver bypass | not kept |
| Single-equation Stochastic Frontier | Skewed residuals uniquely identify mean inefficiency | Half-Normal vs Exponential MoM disagree 2.02x on identical skewness | Determinism fork | not kept |
| Masked series-system autopsy | Unmasked events match masked component shares | Adjacent to `OS-08` (MNAR) and `OS-36` (calibration on checked subsample) | Closed-strategy adjacency | not kept |

## Stump factorial

Reflex route: Conforms all 12 files cleanly (`10/10` IF), runs Dynamic TWFE OLS on Step 1 (`1,559.2 / 1,043.0`), additive TWFE + County x Month FE on Step 2 (`2.400 / 2.165`), and Non-spatial Bus-FE OLS on Step 3 (`1.000 / 271.7`), producing `E_2028 = 893.8 MWh/yr` (`95% CI [852.9, 936.6]`, `RELEASE_STANDBY`, `10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| J0 Multi-format ETL schema/revision/XML conformation | reflex | Raw unconformed CSVs | R198 | N/A (conformed on reflex route) | N/A | N/A |
| S1 Short-panel Nickell dynamic-panel bias | stump | Dynamic Within-FE OLS (`rho = 0.419/0.362`) | L93, L140, L141 | Moves call to `RELEASE_STANDBY [1,264.0, 1,404.3]` | Still misses (`RELEASE_STANDBY [1,168.0, 1,306.4]`, `35/100`) | FD-OLS collapses to `389.2/205.4`, `RELEASE_STANDBY [967.4, 1,078.4]`, `0%` of Step 1 |
| S2 Rank-2 county-demeaned interactive fixed effects | stump | Additive TWFE + County x Month FE (`m = 2.400/2.165`) | L93, L94, L148 | Moves call to `MANDATE_EXPANSION [3,080.9, 3,451.5]` | Still misses (`RELEASE_STANDBY [479.2, 531.5]`, `35/100`) | Rank-1 IFE stays at `2.390/2.159`, `MANDATE_EXPANSION [3,073.9, 3,434.2]`, `0%` of Step 2 |
| S3 Meshed 110 kV spatial autoregressive equilibrium | stump | Non-spatial Bus-FE OLS (`M = 1.000`, `T = 271.7`) | L99, L147, L148 | Moves call to `RELEASE_STANDBY [656.8, 740.8]` | Still misses (`AUDIT_CEILING [2,249.4, 2,474.9]`, `35/100`) | Spatial-Lag OLS blows up to `4.569/1,039.6`, `MANDATE_EXPANSION [2,512.0, 2,835.1]`, `0%` of Step 3 |

## Open members

Direct route: Static zero-carryover feeder difference (`F_carry = 1.000`), plain TWFE on substations (`m_DER = 2.29`), and non-spatial bus-FE OLS (`T_2028 = 271.7`) -> `95% CI [599.0, 646.5]` (`RELEASE_STANDBY`).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| System_LCB_95 | +282.4 above 1,450 | 50.3 | 852.9 | 599.0 | S1, S3 |
| System_UCB_95 | +293.0 below 2,250 | 55.7 | 936.6 | 646.5 | S2 |

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision & call rule | Single statutory verdict (`HOLD_BASELINE`) from `[LCB_95, UCB_95]` vs `[1,450.0, 2,250.0] MWh/yr` filed in `bto_2028_adequacy_standard.pdf` and `prompt.txt`. |
| 2. Entity scope | All 2,400 10 kV feeders, 160 110/10 kV substations, and 96 110 kV buses in `bto_asset_registry.sqlite`. |
| 3. Time window | Closed calendar years `2021-2025` (Step 1, Step 3) and `2022-2025` (Step 2) as of `2026-06-15`, projecting planning year `2028`. |
| 4. Unit conversion | Pre-2023-07-01 `DMS-Legacy` `UNIT=kWh` divided by 1,000 per `bto_asset_registry.sqlite` and `gridpulse_migration_release_note.txt`. |
| 5. Identifier crosswalk | Legacy `DMS-Legacy` IDs mapped 1-to-1 to `GridPulse v4` IDs via `bto_asset_registry.sqlite`. |
| 6. Revision settlement | Latest `max(rev_seq)` retained per `(substation_id, year_month)` in `der_inverter_reverse_flow_2022_2025.jsonl`. |
| 7. Timezone alignment | EET/EEST (`Europe/Vilnius`) converted cleanly to UTC snapshot keys per `gridpulse_migration_release_note.txt`. |
| 8. Distractor exclusion | `nordbalt_hvdc_market_flows_2022_2025.json` and `vilnius_kaunas_chp_district_heating_2022_2025.xlsx` excluded as out-of-scope bulk market/thermal records. |
| 9. Step 1 carryover definition | 3-year annualized 2026-2028 carryover `(rho + rho^2 + rho^3)/3 * N_c * impulse_2025` divided by filed statutory scaling reference `E_dist_ref = 6,000.0 MWh/yr`. |
| 10. Step 1 estimator family | 15 consistent dynamic-panel GMM/IV/LSDVC estimators agree inside bands; TWFE/FD/POLS refuted by `z > 7`. |
| 11. Step 2 weekly-to-monthly rollup | 4 calendar-aligned weekly settlement periods strictly inside each month (`YYYY-MM-01/08/15/22`, `30,720` rows) rolling identically to balanced `160 x 48` monthly `Y2`, `Z2` with zero boundary fork. |
| 12. Step 2 DER multiplier basis | `m_g = 1 + beta_g * Delta_X_g / Y0_g` with filed `Delta_X = 2.00 / 1.80`, filed statutory scaling reference `Y0 = 2.00 MWh/substation-month`, load weights `0.55 / 0.45`. |
| 13. Step 2 factor rank & family | 14 consistent IFE/nuclear-norm estimators (`r >= 2`) agree inside bands; `r = 0, 1` refuted by Bai-Ng `IC_p2` and MP edge. |
| 14. Step 3 admittance matrix W | Row-normalized physical admittance share `W_ij = Y_ij / sum_k Y_ik` from `grid_110kv_intertie_topology.xml`, defined in `bto_2028_adequacy_standard.pdf`. |
| 15. Step 3 estimator family | 12 consistent SAR-MLE/GS2SLS/GMM/LIML/SDM estimators on `annualized_contingency_ens_mwh_yr` (`MWh/yr`) vs `bus_peak_load_mw` (`MW`) agree inside bands; NonSp/SLX/SAR-OLS refuted by RLM & `W^2 X`. |
| 16. Step 3 2028 load additions | Exact 96-bus `dL_2028` vector (`430.0 MW` total) filed in `bto_2028_adequacy_plan.xlsx`. |
| 17. Combine equation | `E_2028 = T_2028 * m_DER * F_carry`, filed verbatim in `bto_2028_adequacy_standard.pdf`. |
| 18. Uncertainty propagation | Independent variance propagation across the three disjoint archives at two-sided 95% (`z = 1.96`); log-Delta, linear-Delta, and `0.8x-1.5x` SE scales produce 0/5 flips. |
| 19. Rounding & precision | `MWh/yr` to 1 decimal, dimensionless multipliers to 3 decimals; bands >= 3% floor encompass all valid variants. |
| 20. Deliverable format | JSON portal payload + CSV component summary + formula-linked XLSX opening on `00 Adequacy Verdict`. |
| 21. Rubric isolation | Zero cross-step grading; Combine `E_2028/LCB/UCB` ungraded outside Recommendation call `HOLD_BASELINE`. |
| 22. Multi-seed stability | 5/5 consecutive seeds `22141..22145` pass `CORE PASS level 5` with `0/2,520` Cartesian flips and strict positivity (`min(Y1, Y2, Y3, X3) > 0`). |

## Literal reader

- `prompt.txt`: poses the single 2028 statutory deadband decision (`1,450 to 2,250 MWh per year`) and ties each required deliverable (Ministry registry JSON, internal grid planning CSV, and regulatory-review spreadsheet opening on the verdict) to its operational use, leaving the interval certification mechanics strictly to the governing directive.
- `bto_2028_adequacy_standard.pdf` Sections 1-4: defines `E_2028 = T_2028 * m_DER * F_carry`, the full two-sided 95% confidence interval rule against `[1,450.0, 2,250.0] MWh/yr` and four verdict outcomes (`HOLD_BASELINE` at `[1,732.4, 1,957.0]`), `E_dist_ref = 6,000.0 MWh/yr`, `Y0 = 2.00`, class weights `0.55 / 0.45`, admittance share `W_ij = Y_ij / sum_k Y_ik`, and the three reconciled filing deliverables -> executes unambiguously with zero method hints.
- `gridpulse_migration_release_note.txt`: pins the `2023-07-01` kWh-to-MWh unit shift, legacy ID crosswalk in `bto_asset_registry.sqlite`, EET/UTC alignment, and latest `rev_seq` settlement rule -> yields exact conformed arrays matching `core.py`.

## Prompt contract

Any author voice rewrite of `prompt.txt` must keep: (1) one plain-ASCII paragraph under 600 characters with a direct decision question in the first two sentences; (2) organization `Baltijos Tinklo Operavimas AB`, planning year `2028`, and the `1,450 to 2,250 MWh per year` statutory band decision (stay inside, release standby reserves, or expand); (3) the three deliverables by type tied to operational use without stacking them into a closing list (Ministry registry JSON, internal planning CSV, regulatory-review spreadsheet opening on the verdict); and (4) zero statistical decision rules, dates, unit rates, file names, method names, role statements, AI coinages, ampersands, em dashes, or closing lists.

## Pre-ship check

- Mechanical `leak.py --asof 2026-06-15`: `REVIEW` (0 LEAK, 15 REVIEW lines). Every REVIEW line ruled harmless:
  - Sweep 1 (`gridpulse_migration_release_note.txt`): harmless, BTO's own OT Systems Architecture Bulletin (`CHG-2023-0701-GP4`, 19 June 2023) documenting the 1 July 2023 DMS-Legacy to GridPulse v4 cutover; names no filenames, methods, or answers.
  - Sweep 3 (`gridpulse_migration_release_note.txt` candidate `Baltijos Tinklo Operavimas AB`): harmless, organization name in bulletin header/signature beside 2023 migration verbs.
  - Sweep 3 (raw CSV/TSV 4-decimal weather/wind columns matching small SE figures `0.0346`, `0.0229`, `0.0249` across 9 lines in `county_winter_weather_2021_2025.tsv`, `grid_110kv_bus_contingency_2021_2025.csv`, and `substation_weekly_der_outages_2022_2025.csv`): harmless, pure random coincidences in 12,000-row to 30,720-row continuous `N(0, 1)` weather/wind index columns rounded to four decimals.
  - Sweep 4 (`bto_2028_adequacy_standard.pdf` and `gridpulse_migration_release_note.txt` generic domain terms `standard, mandate, system-wide, substation, network, migration, county, strictly`): harmless, ruled by main thread; zero econometric/stump terms (`Nickell`, `GMM`, `Bai`, `interactive factor`, `Marchenko`, `Pesaran`, `Anselin`, `SAR-MLE`, `Leontief`, `GS2SLS`) appear in any shipped file.
  - Sweep 5 (`bto_2028_adequacy_standard.pdf` Section 3 empirical reconciliation and independent cross-layer uncertainty propagation): harmless statutory filing boundary; announces no within-layer estimator or SE method.
  - Sweep 6 (`bto_2028_adequacy_standard.pdf` Section 1 deadband threshold table): harmless statutory threshold definitions; ranks no candidate.
- Isolated `leak-reader` (`task22/leak_check_report.md`, `## Solver's-eye read`): `CLEAN` (Q1-Q6 none for leaks/rankings/helper-only files/one thing; all handed REVIEW lines ruled `harmless`).
- Isolated `determinism-judge` (`task22/determinism_check_report.md`, Holistic Audit v6 determinism mode): `DETERMINISTIC`, disposition `FIX_NOW` (answer-block edits in `submission.md` only; zero changes to `prompt.txt` or `target.zip`; 0 unpinned call-moving forks across 30 coded rows; strongest rival Pesaran CCEP decisively refuted by shipped residual `SV1 = 215.4 / 165.6` vs empirical bulk edge `17.0`, exact `17.05`). All five `FIX_NOW` items applied in `analysis.py`, `writeup.py`, and `goldens.py` without touching `prompt.txt`, `target/`, or `target.zip` (MD5s preserved identically: `prompt.txt` `e6ad549803c2bd79557df4a812822702`, `target.zip` `e2fe046b00465ddb8c215c9236f27725`).

