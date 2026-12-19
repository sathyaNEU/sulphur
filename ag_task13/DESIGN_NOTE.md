# ag_task13: Closing RENC's FY2027 Atacama-Coquimbo 220 kV Undelivered-Energy and Transformer-Loss Bridge and Ranking FY2028 Remediation Priorities

## Stump core

```
=== RENC v7 Rev 2 Primary Seed 137001 Diagnostics ===
Cartesian battery: 0/1728 flips | unbalanced panel rows=1829 | S1 valid hrs=8523 | S3 clean rows=51056
4-Cause Bridge (BCLP/yr): {'Cascade_Admittance_BCLP': 6.278, 'Harmonic_Eddy_BCLP': 4.994, 'Local_Weather_BCLP': 3.868, 'Outage_MinCut_BCLP': 3.208, 'Total_Bridge_BCLP': 18.348}
Non-target falsification components: {"s1_g_n1_mae": 0.644, "s1_r_n1_mae": 100.0, "s1_rig_n1_mae": 100.0, "s1_ov_n1_mae": 83.953, "s2_g_geo": 0.1671, "s2_g_spill": -0.025, "s2_r_geo": 0.761, "s2_sar_geo": 0.3692, "s2_rho": 0.6125, "s2_lam": 0.6062, "s2_sar_rho": 0.7588, "s3_g_cal_mae": 1.89, "s3_r_cal_mae": 35.271, "s3_rig_cal_mae": 35.27, "s3_ov_soak_mae": 463.337, "s3_h2_corr": 0.9988}

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Margin_1v2_Casc_vs_Harm | 0 | 1.284 | 0.63 | 0.5454 | 3.249 | 0.664 | S2 |
| Margin_3v2_Weath_vs_Harm | 0 | -1.126 | 0.503 | 3.87 | 0.4582 | 4.148 | S3 |
| Margin_3v4_Weath_vs_Outage | 0 | 0.6603 | 0.628 | -4.456 | -8.491 | -3.745 | S1 |

| Run route | Call | Margin_1v2_Casc_vs_Harm | Margin_3v2_Weath_vs_Harm | Margin_3v4_Weath_vs_Outage |
|---|---|---|---|---|
| cutoff | wrong | -0.2043 | -0.2043 | -24.13 |
| generous | wrong | -7.027 | -14.11 | 3.046 |
| hedge | wrong | 0.2677 | 3.083 | -2.715 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| F1_N2_Pinch_Hours | step1 | 463.3 | 439 to 513.4 | moves | - | - | lost |
| F1_Outage_Cost_BCLP | step1 | 3.208 | 3.134 to 3.382 | moves | - | - | lost |
| F1_Outage_Curt_GWh | step1 | 50.62 | 49.96 to 51.91 | moves | - | - | lost |
| F2_Cascade_Share_Pct | step2 | 61.88 | 58.4 to 67.88 | - | moves | - | lost |
| F2_Intact_Cascade_GWh | step2 | 63.54 | 59.97 to 69.71 | - | moves | - | lost |
| F2_Weather_Front_Share_Pct | step2 | 36.64 | 28.15 to 44.91 | - | moves | - | lost |
| F3_Harmonic_Cost_BCLP | step3 | 4.994 | 4.792 to 5.045 | - | - | moves | lost |
| F3_Harmonic_Loss_GWh | step3 | 35.04 | 33.52 to 35.47 | - | - | moves | lost |
| F3_Peak_KFactor_Derate_MVA | step3 | 683.2 | 669.6 to 690.3 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| step1 | S1 | 25.0 |
| step2 | S2 | 25.0 |
| step3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| step1 lost alone | wrong | 60 |
| step2 lost alone | wrong | 60 |
| step3 lost alone | wrong | 60 |
| step1 and step2 lost | wrong | 35 |
| step1 and step3 lost | wrong | 35 |
| step2 and step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  ag_task13
```

Unobserved part: Closing 100% of Red Electrica del Norte Chico S.A. (RENC)'s FY2027 Atacama-Coquimbo corridor undelivered-energy and transformer-loss bridge (`18.348 BCLP/yr`, ONE shared CLP financial unit) across four mutually exclusive physical causes requires resolving three unobserved operational quantities from ONE physically conserved 18-substation, 30-circuit 220/110 kV network archive: (1) true multi-path outage-induced curtailment (`Outage_MinCut_BCLP = 3.208 BCLP/yr`, `50.62 GWh`, `463.3` N-2 pinch hours) trapped specifically because overlapping circuit/bay outages reduce meshed evacuation capacity below intact corridor capacity after intermediate substation load absorption — carved cleanly out of observed FY2027 hourly corridor curtailment (`C_total_curt_BCLP = 13.354 BCLP/yr`, `231.53 GWh`, conserved 1-to-1 in `renc_corridor_hourly_dispatch_2027.csv`); (2) the unflagged inter-substation electrical-admittance cascade spillover share (`Cascade_Share_Pct = 61.88%`, `Cascade_Admittance_BCLP = 6.278 BCLP/yr`) vs local coastal-desert Camanchaca weather-driven congestion (`Local_Weather_BCLP = 3.868 BCLP/yr`) inside residual intact-grid curtailment (`Intact_Pool_BCLP = 10.146 BCLP/yr`) estimated on the unbalanced 18-substation monitored redispatch panel (`102.69 GWh` in FY2027); and (3) high-order (`h = 11, 13, 17, 19`) inverter and VFD transformer harmonic eddy-current losses (`Harmonic_Eddy_BCLP = 4.994 BCLP/yr`, `35.04 GWh/yr`) attenuated by legacy Class-0.2 50 Hz HV/LV revenue meters on the six primary 220/110 kV collector autotransformer assemblies.

Instruments:
- `renc_corridor_hourly_dispatch_2027.csv` + `renc_ems_circuit_outage_tickets_2026_2027.csv` + `renc_corridor_network_topology.json`: observes hourly nodal renewable availability `G_avail`, local substation demand `L_local`, conserved observed hourly corridor curtailment `curtailment_obs_mw` (`231.53 GWh`, `13.354 BCLP/yr`), SEN nodal marginal price `sen_lmp_clp_mwh`, observed Southern SEN boundary export `f_south_obs_mw`, 30 circuit thermal capacities and admittances, and scheduled N-1 maintenance + forced N-2 outage tickets. Pure SQL joins attributing observed `curtailment_obs_mw` to active surplus-substation tickets (`8.530 BCLP/yr`) or 220 kV backbone tickets (`8.109 BCLP/yr`) blame redundant N-1 maintenance during midday intact solar clipping, while 220 kV backbone series capacity ignores meshed 110 kV parallel bypass paths and intermediate substation load absorption (`24.132 BCLP/yr`).
- `renc_substation_weekly_congestion_2026_2027.csv` + `renc_corridor_network_topology.json` + `renc_substation_geo_microclimate.csv`: observes the organic unbalanced 1,829-row 18-substation weekly intact-grid redispatch monitoring archive (`DOMEYKO_110` commissioning wk 14, `TONGOY_110` commissioning wk 23, plus 3 contiguous 2026 SCADA gateway audit gaps; `102.69 GWh` monitored subset in FY2027, preventing any subtraction bypass of Step 1) with real conserved covariates aggregated directly from the hourly and ticket feeds (`sched_maint_derate_gwh`, `weekly_solar_kwh_m2`, `weekly_local_demand_gwh`) and event-grounded 1-hop EMS relay flags (`15.54%` raw share vs `61.88%` true multi-hop cascade share). Local FE/Conley SEs set `rho = 0` (`15.54-16.79%`), while pure spatial-lag SAR (`lambda = 0`) absorbs shared coastal fog fronts into `rho` (`76.65%`).
- `renc_autotransformer_thermal_scada_2027.csv` + `renc_pq_harmonic_spectra_2027.tsv` + `renc_xfmr_factory_thermal_certs.json`: observes conserved hourly collector-bank loading `i1_pu` derived directly from the six bulk substations' hourly power transfers, Class-0.2 HV-LV revenue meter loss `P_hv - P_lv` (bandwidth rolloff above `h = 9` files `1.43-1.50 GWh/yr`, `0.204-0.216 BCLP/yr` vs `35.04 GWh/yr`, `4.994 BCLP/yr`), top-oil temperature `T_oil` capped by thermostatically staged `ONAN/ONAF1/ONAF2` fans, factory IEC 60076-7 thermal certificate curves (`K_rad`, `C_th`, `Q_sol`, `P_0`, `R_fund`), and PQ harmonic currents `I_5..I_19`.

Referee: 100% data-computed composite non-target physical conservation error (`observes_target: False`; zero hardcoded constants or fallbacks anywhere in `core.py`): (1) Southern SEN boundary export `F_south_obs` conservation MAE (%) on redundant N-1 single-circuit maintenance hours (`0.644%` golden vs `100.0%` reflex/rigorous claiming non-existent outage curtailment, and `83.953%` N-2 evacuation deficit MAE on radial-only shortcut); (2) electrically-unlinked geographic neighbor residual correlation x100 (`W_elec = 0, M_geo > 0.05`) + distant express-220-kV maintenance spillover residual correlation x100 (`W_elec > 0, M_geo = 0`) (`19.2` golden vs `93.5` OLS reflex and `48.1` pure-SAR `lambda = 0`); (3) staged calorimetric thermal conservation MAE (%) on clean 50 Hz nights and active `ONAF1/ONAF2` midday hours (`1.890%` golden vs `35.271%` revenue-meter reflex/rigorous and `463.337%` unadjusted top-oil soak error, plus `r = 0.9988` correlation against `sum(h^2 I_h^2)`). Composite non-target error is `21.7` golden vs `150` rigorous (`6.9x`), `229` reflex (`10.6x`), and `595` generous (`27.4x`).

Strongest standard route:
- Step 1 (`Outage_MinCut_BCLP`): deduplicates concurrent outage tickets per hour cleanly and attributes observed hourly curtailment `curtailment_obs_mw` whenever a direct 220 kV collector trunk circuit is down (`8.109 BCLP/yr`, `137.59 GWh`, `807.7` hours), still blaming redundant N-1 parallel maintenance during midday intact solar clipping while missing downstream 2-to-3-hop N-2 min-cut pinches; refuted by `F_south_obs` conservation on redundant N-1 hours (`100.0%` MAE vs `0.644%`).
- Step 2 (`Cascade_Share_Pct`): two-way substation and seasonal fixed-effects panel model with Conley spatial-HAC / spatial-error adjustment (`rho = 0`) counting event-grounded 1-hop EMS cascade flags (`16.79%`, `17.24 GWh`), missing multi-hop admittance propagation along `W_elec`.
- Step 3 (`Harmonic_Eddy_BCLP`): multi-harmonic regression of `P_hv - P_lv` directly on `[V^2, I_1^2, I_5^2..I_19^2]` (`1.50 GWh/yr`, `0.216 BCLP/yr`), accepting Class-0.2 meter rolloff; refuted by staged `ONAN/ONAF1/ONAF2` calorimetric heat balance (`35.270%` midday thermal deficit vs `1.890%` golden).
- Combined Priority Ranking: Rigorous inverts the exact 4-cause order completely (`Outage #1 > Weather #2 > Cascade #3 > Harmonic #4`, `Margin_3v4 = -3.745 < 0`, `Margin_3v2 = +4.148 > 0`), earning `10/100`.

Said out loud:
- `S1`: "Reconcile hourly outage-induced curtailment by comparing active-outage against intact corridor evacuation capacity across the meshed transmission graph." Dependent steps still left (`4`): (a) parse multi-day scheduled N-1 and overlapping forced N-2 outage tickets onto all 30 circuits by hour; (b) build the full 18-substation meshed 220+110 kV network graph (retaining 110 kV bypass paths rather than 220 kV series bottlenecks, which overshoot to `24.132 BCLP/yr`, keeping `0%` of Step 1); (c) wire intermediate substation local load absorption (`-s_j(t)` sinks) alongside the Southern SEN export boundary ties; and (d) evaluate intact-minus-outage `s-t` max-flow differentials valued at hourly nodal LMP across contiguous RTU gap blocks.
- `S2`: "Separate inter-substation electrical cascade propagation along the transmission admittance matrix from shared regional microclimate weather shocks." Dependent steps still left (`4`): (a) aggregate the conserved physical covariates (`sched_maint_derate_gwh`, `weekly_solar_kwh_m2`, `weekly_local_demand_gwh`) from the hourly/ticket tables onto the unbalanced 1,829-row commissioning panel; (b) assemble both non-coincident 18x18 matrices (`W_elec` electrical admittance vs `M_geo` coastal-desert microclimate proximity); (c) estimate joint panel `SARAR(1,1)` concentrated quasi-MLE or iterated Kelejian-Prucha FGS2SLS simultaneously for `(rho, lambda)` (pure spatial-lag SAR with `lambda = 0` overshoots to `76.65%`, collapsing `Local_Weather` below `Outage` and keeping `0%` of Step 2); and (d) split `Intact_Pool_BCLP = C_total_curt_BCLP - Outage_MinCut_BCLP` into `Cascade_Admittance_BCLP` and `Local_Weather_BCLP`.
- `S3`: "Attribute high-order autotransformer harmonic eddy-current losses via first-law top-oil calorimetric heat rejection instead of Class-0.2 revenue energy meters." Dependent steps still left (`4`): (a) align hourly top-oil temperatures and `ONAN/ONAF1/ONAF2` cooling-stage states across contiguous RTU dropout blocks with factory thermal certificate `K_rad(stage)`, oil capacitance `C_th`, and Atacama tank solar gain `Q_sol`; (b) verify clean nighttime 50 Hz calorimetric-to-meter closure; (c) subtract factory 50 Hz core and winding baseline loss via signed annual conservation integration (omitting `Q_sol`, `C_th`, and 50 Hz rated eddy/stray overshoots to `17.218 BCLP/yr`, flipping `Harmonic` to `#1` and keeping `0%` of Step 3); and (d) compute midday peak IEEE C57.110 harmonic thermal derating via active-hour `h^2 * I_h^2` conservation ratio.

Worth:
- `S1`: worth `7.35 BCLP/yr` on `Margin_3v4_Weath_vs_Outage` (`11.7x` honest family spread `0.628 BCLP/yr`); `F1_Outage_Cost_BCLP` band `3.134 to 3.382 BCLP/yr`.
- `S2`: worth `4.70 BCLP/yr` on `Margin_1v2_Casc_vs_Harm` (`7.5x` honest family spread `0.630 BCLP/yr`); `F2_Cascade_Share_Pct` band `58.40 to 67.88%`.
- `S3`: worth `4.79 BCLP/yr` on `Margin_3v2_Weath_vs_Harm` (`9.5x` honest family spread `0.503 BCLP/yr`); `F3_Harmonic_Cost_BCLP` band `4.792 to 5.045 BCLP/yr`.

Regimes: Second stump regime (`S1`, `S2`, and `S3` each flip the exact 4-cause priority ranking in BOTH under-corrected and over-corrected directions across the `0.0` rank-margin lines, with zero arbitrary threshold bands). Across all 5 stability seeds (`137001..137005`), the exact priority order `#1 Cascade > #2 Harmonic > #3 Weather > #4 Outage` (`call = (1, 0, 1)`) holds across `1,728 / 1,728` Cartesian variants (`0` flips) and passes every `corelib` check at Level 5.

Sharp:
- `S1`: (1) why reflex/rigorous miss: SQL ticket joins attribute observed `curtailment_obs_mw` during redundant N-1 maintenance (`8.11-8.53 BCLP/yr`), flipping Outage to #1; (2) what refutes them: observed `F_south_obs` export conservation on redundant N-1 hours (`0.644%` vs `100.0%` MAE); (3) why 1-fact fails: 220 kV backbone series capacity ignores 110 kV parallel bypasses & local load absorption (`24.132 BCLP/yr`, `0%` kept); (4) two-sided forcing: missing S1 flips `Margin_3v4 = -6.69 < 0`, radial-only over-correction drops Outage to `0.058` raising Weather above Harmonic (`Margin_3v2 = +0.08 > 0`, `over: (1,1,1)`); (5) stability: `11.7x` worth-to-spread, `0` flips across 5 seeds.
- `S2`: (1) why reflex/rigorous miss: local panel FE/Conley sets `rho = 0` (`15.54-16.79%`) while pure SAR (`lambda = 0`) absorbs coastal fog into `rho` (`76.65%`); (2) what refutes them: electrically-unlinked geographic residual correlation (`0.167` vs `0.761` OLS / `0.369` pure SAR) and distant express-line spillover (`-0.025`); (3) why 1-fact fails: pure SAR drops Weather below Outage (`Margin_3v4 = -0.84 < 0`, `0%` kept); (4) two-sided forcing: missing S2 flips `Margin_1v2 = -3.42 < 0` and `Margin_3v2 = +3.57 > 0`, pure SAR flips `Margin_3v4 = -0.84 < 0` (`over: (1,0,0)`); (5) stability: `7.5x` worth-to-spread, `0` flips across 5 seeds.
- `S3`: (1) why reflex/rigorous miss: Class-0.2 HV-LV revenue meters roll off above `h = 9` (`0.204-0.216 BCLP/yr`) while automatic `ONAN/ONAF1/ONAF2` fans cap `T_oil`; (2) what refutes them: staged calorimetric balance (`1.890%` MAE vs `35.271%` meter deficit) correlating `r = 0.9988` with `sum(h^2 I_h^2)`; (3) why 1-fact fails: raw `K_rad*dT^1.25` omitting `Q_sol` & `C_th` overshoots to `17.218 BCLP/yr` (`Margin_1v2 = -10.94 < 0`, `0%` kept); (4) two-sided forcing: missing S3 flips `Margin_3v2 = +3.66 > 0`, over-correcting flips `Margin_1v2 = -10.94 < 0` (`over: (0,0,1)`); (5) stability: `9.5x` worth-to-spread, `0` flips across 5 seeds.

Earns: Golden `100`; each single hard step lost (`S1`, `S2`, or `S3`) `60`; any two hard steps lost (`S1+S2`, `S1+S3`, `S2+S3`) `35` (`<= 45` bar); each single stump fixed alone on reflex `35`; reflex route `10` (`<= 35` bar); rigorous standard route `10`; cutoff `10`; generous `10`; hedge `10` (all `<= 45`).

## Build brief

World: Red Electrica del Norte Chico S.A. (RENC), a regional 220/110 kV transmission utility operating the 18-substation, 30-circuit Atacama-Coquimbo Renewable Evacuation Corridor in Northern Chile (50 Hz, CLT = UTC-4 fixed operational clock, settled in `CLP`). Primary archive covers 104 operational weeks (`2026-01-01` to `2027-12-31 CLT`) with FY2027 (final 52 operational weeks, `8,736` hours) as the bridge certification period. Two 110 kV collector substations commission mid-2026 (`DOMEYKO_110` wk 14, `TONGOY_110` wk 23) and three 2026 SCADA gateway maintenance audits create an organic unbalanced 1,829-row weekly panel, while contiguous 4-to-22-hour RTU/fiber telemetry dropouts govern hourly SCADA extracts (`8,523` valid corridor hours, `51,056` clean collector-bank hours). Every table is physically conserved from ONE unified grid simulation (`generate_renc_corridor_universe(137001)`): observed hourly `curtailment_obs_mw = c_intact_hr + c_outage_hr` directly conserves both Southern SEN boundary export `f_south_obs_mw` and the exact FY2027 corridor undelivered-energy total (`C_total_curt_BCLP = 13.354 BCLP/yr`, `231.53 GWh`), Step 2's weekly covariates aggregate directly from the hourly meteorology, local demand, and EMS outage-ticket logs onto a `102.69 GWh` monitored intact-grid substation redispatch subset (preventing any subtraction bypass of Step 1), Step 2's 1-hop cascade flags arise from actual adjacent-substation ticket transfers, and Step 3's collector autotransformer loading `i1_pu` is conserved directly from the six bulk substations' hourly power transfers.

Frozen:
- Primary seed `137001` and all unified conserved universe parameters in `generate_renc_corridor_universe(137001)`.
- Step 1 0-parameter hourly `s-t` Max-Flow / Min-Cut intact-minus-outage evacuation differential across all 18 substations and 30 meshed 220/110 kV circuits with intermediate local load absorption and Southern SEN export ties (`ILLAPEL_220: 255 MW`, `LOS_VILOS_110: 90 MW`).
- Step 2 sole parametric model: joint panel `SARAR(1,1)` concentrated quasi-MLE / iterated Kelejian-Prucha FGS2SLS separating electrical admittance `W_elec` from coastal-desert microclimate `M_geo` on the conserved unbalanced panel.
- Step 3 0-parameter first-law calorimetric top-oil heat-rejection attribution across factory-certified `ONAN/ONAF1/ONAF2` radiator cooling curves, oil thermal capacitance `C_th`, and Atacama tank solar gain `Q_sol` on conserved collector-bank flows.
- Single-unit (`BCLP/yr`) 4-cause root-cause reconciliation bridge closing `18.348 BCLP/yr` (`#1 Cascade_Admittance_BCLP = 6.278 > #2 Harmonic_Eddy_BCLP = 4.994 > #3 Local_Weather_BCLP = 3.868 > #4 Outage_MinCut_BCLP = 3.208`), evaluated strictly via the three exact `0.0` pairwise rank margins (zero arbitrary charter threshold bands).

Files: Fourteen operational archive files across six formats (`.pdf`, `.csv`, `.tsv`, `.json`, `.xlsx`, `.txt`), zero sterile balanced 0%-missingness grids and zero `N(0,1)` latent indices:
- `renc_fy2027_corridor_audit_memo.pdf` (DOCX-to-PDF via LibreOffice): Operations Engineering charter memo from Rodrigo Fuentes and Camila Araya defining strictly the business WHAT (exact definitions of the four MECE FY2027 corridor loss causes closing 100% of observed FY2027 hourly corridor undelivered energy `C_total_curt_BCLP` + collector autotransformer harmonic losses in `BCLP/yr`, explicit bridge identity `Intact_Pool_BCLP = C_total_curt_BCLP - Outage_MinCut_BCLP` partitioned via the intact-grid electrical cascade share from the monitored weekly redispatch panel, the FY2028 remediation priority ranking rule `#1 > #2 > #3 > #4`, the CLP insulation-aging valuation adder `77,000 CLP/MWh`, Southern SEN boundary tie capacities `255 MW / 90 MW`, and the required SQLite tables and Markdown summary). Never mentions `s-t` max-flow/min-cut, `SARAR`, spatial lag/error, Class-0.2 meter bandwidth rolloff, or calorimetric heat balance.
- `renc_corridor_hourly_dispatch_2027.csv`: Primary hourly corridor dispatch and curtailment record (`157,248` substation-hour rows across 18 substations x `8,736` hours, `8,523` valid corridor hours after contiguous 4-to-22-hour RTU dropout blocks) with conserved `curtailment_obs_mw` (`231.53 GWh`, `13.354 BCLP/yr`), `g_avail_mw`, `l_local_mw`, `sen_lmp_clp_mwh`, `f_south_obs_mw`, and `rtu_status`.
- `renc_ems_circuit_outage_tickets_2026_2027.csv`: Dated multi-hour/multi-day EMS transmission circuit and bay outage work-order log (`ticket_id`, `ticket_type`, `circuit_id`, `start_clt`, `end_clt`, `capacity_derate_frac`, `ticket_status`, `bay_work_order_ref`) covering scheduled N-1 maintenance clearances, overlapping forced N-2 trips, and brief radial faults across 2026-2027 (plus cancelled/superseded work orders filtered via `ticket_status == 'EXECUTED'`).
- `renc_corridor_network_topology.json`: As-built 18-substation, 30-circuit meshed 220/110 kV network graph (`circuit_id`, `from_bus`, `to_bus`, `voltage_kv`, `thermal_rating_mw`, `admittance_pu`) and Southern SEN export tie limits.
- `renc_substation_weekly_congestion_2026_2027.csv`: Organic unbalanced 1,829-row weekly monitored intact-grid substation redispatch extract (`week_start_clt`, `substation_id`, `intact_congestion_mwh`, `ems_1hop_flagged_mwh`, `sched_maint_derate_gwh`, `weekly_solar_kwh_m2`, `weekly_local_demand_gwh`, `commissioning_status`).
- `renc_substation_geo_microclimate.csv`: Substation coordinates (`lat`, `lon`), climate zone (`inland_desert`, `coastal_fog`, `valley`), commissioning week (`DOMEYKO_110` wk 14, `TONGOY_110` wk 23), and legacy bay alias crosswalk.
- `renc_atacama_meteorology_hourly_2026_2027.tsv`: Tab-separated hourly substation solar irradiance (`ghi_wm2`) and ambient temperature (`ambient_temp_c`) record for the 6 bulk collector sites across FY2027 (plus 2026-2027 weekly summaries).
- `renc_autotransformer_thermal_scada_2027.csv`: Primary hourly collector-bank SCADA and oil-cooling log across the six 220/110 kV bulk substations (`52,416` raw rows, `51,056` clean after contiguous 4-to-22-hour RTU dropout blocks): `timestamp_clt`, `bank_id`, `p_hv_mw`, `p_lv_mw`, `i1_pu`, `v_pu`, `top_oil_temp_c`, `cooling_stage` (`ONAN`, `ONAF1`, `ONAF2`), `thd_i_pct`, `rtu_status`.
- `renc_pq_harmonic_spectra_2027.tsv`: Hourly Power Quality analyzer individual harmonic current magnitudes (`i5_pu`, `i7_pu`, `i11_pu`, `i13_pu`, `i17_pu`, `i19_pu`) for the six bulk collector autotransformer assemblies.
- `renc_xfmr_factory_thermal_certs.json`: IEC 60076-7 / IEEE C57.91 factory thermal acceptance test certificates for the six 3-bank 220/110 kV collector assemblies (`s_rated_mva`, `p0_core_mw`, `r_cu_mw`, `p_ec_ref_mw`, `p_stray_ref_mw`, `k_rad_onan`, `k_rad_onaf1`, `k_rad_onaf2`, `c_th_mwh_per_c`, `q_sol_coeff_mw`, `cooling_exp_n=1.25`).
- `renc_dispatch_desk_shift_notes_2027.txt`: Operational shift notes from Patricio Sepulveda, Daniela Contreras, Gonzalo Valdivia, and Veronica Espinoza logging routine substation bay naming migrations, cancelled ticket handling, 2026 SCADA gateway maintenance audit dates, and weekend energized collector-bay soak schedules (zero analytical hints!).
- Three unlabelled utility distractors excluded by charter scope: `renc_tower_right_of_way_easements_2027.tsv` (landowner easement lease expiries), `renc_substation_battery_dc_charger_checks_2027.json` (125 V DC station battery inspections), and `renc_helicopter_patrol_bird_diverter_log_2027.xlsx` (aerial line-marker patrol log).

Never filed: Never write `max-flow`, `min-cut`, `Edmonds-Karp`, `N-1 redundancy overstates outage`, `SARAR`, `spatial lag`, `spatial error`, `Class-0.2 meter bandwidth rolloff`, `calorimetric heat balance`, `h^2 eddy weighting`, or any golden figure or expected priority ranking in any file under `target/` or in `prompt.txt`. Never ship a data dictionary, README, or manifest; every column pin lives naturally inside the charter memo, asset JSON, or shift notes.

Goldens: Three deliverables matching `prompt.txt` and `md+py+sqlite`:
- `renc_fy2027_corridor_etl.py`: Reproducible stdlib+numpy Python ETL pipeline reading `target/` directly, reconciling contiguous RTU blocks and node aliases, running all three independent physical/spatial calculations, populating `renc_fy2027_corridor.sqlite`, and writing `renc_fy2028_remediation_ranking.md`.
- `renc_fy2027_corridor.sqlite`: Unified operational SQLite database containing four domain-native tables: `corridor_outage_evacuation`, `substation_cascade_attribution`, `autotransformer_harmonic_losses`, and `fy2027_corridor_loss_bridge` (closing `18.348 BCLP/yr` across the 4 ranked FY2028 remediation causes).
- `renc_fy2028_remediation_ranking.md`: Concise executive engineering summary for RENC's Operations Desk opening directly on the exact FY2028 remediation priority ranking (`#1 Cascade_Admittance_BCLP 6.278 > #2 Harmonic_Eddy_BCLP 4.994 > #3 Local_Weather_BCLP 3.868 > #4 Outage_MinCut_BCLP 3.208 BCLP/yr`, total `18.348 BCLP/yr`) and concise substation/circuit/bank backup tables.

Free: Specific Chilean equipment serial numbers, realistic shift-log operational commentary, benign RTU outage timestamps, distractor row texture, and Markdown/SQLite formatting polish.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Reconcile hourly outage-induced curtailment via 0-parameter intact-minus-outage s-t max-flow/min-cut evacuation capacity across the 18-substation 30-circuit meshed 220/110 kV graph with local load absorption | hard | S1 | `F1_Outage_Curt_GWh = 50.62 GWh` (`[49.96, 51.91]`), `F1_Outage_Cost_BCLP = 3.208 BCLP/yr` (`[3.134, 3.382]`), `F1_N2_Pinch_Hours = 463.3 hrs` (`[439.0, 513.4]`) | 25.0 |
| Independent step 2: Separate electrical-admittance cascade spillover from shared coastal-desert microclimate weather shocks on the conserved unbalanced 1,829-row 18-substation panel via joint SARAR(1,1) modeling | hard | S2 | `F2_Cascade_Share_Pct = 61.88%` (`[58.40, 67.88]`), `F2_Intact_Cascade_GWh = 63.54 GWh` (`[59.97, 69.71]`), `F2_Weather_Front_Share_Pct = 36.64%` (`[28.15, 44.91]`) | 25.0 |
| Independent step 3: Attribute autotransformer high-order harmonic eddy-current losses via 0-parameter first-law staged ONAN/ONAF1/ONAF2 oil calorimetry on conserved collector-bank flows and IEEE C57.110 K-factor conservation | hard | S3 | `F3_Harmonic_Loss_GWh = 35.04 GWh/yr` (`[33.52, 35.47]`), `F3_Harmonic_Cost_BCLP = 4.994 BCLP/yr` (`[4.792, 5.045]`), `F3_Peak_KFactor_Derate_MVA = 683.2 MVA` (`[669.6, 690.3]`) | 25.0 |

Pair test: Verified directly by `core.py` across the full 8-state lattice (`steps independent (the pair test in arithmetic)` PASS). Dropping `S1` alone moves only Step 1 figures (`F1_Outage_Curt_GWh: 50.62 -> 144.20 GWh`, `F1_Outage_Cost_BCLP: 3.208 -> 8.530 BCLP`, `F1_N2_Pinch_Hours: 463.3 -> 868.2 hrs`, call flips to `(0, 0, 0)`) while leaving every Step 2 and Step 3 figure identical to 6 decimal places. Dropping `S2` alone moves only Step 2 figures (`F2_Cascade_Share_Pct: 61.88% -> 15.54%`, `F2_Intact_Cascade_GWh: 63.54 -> 15.96 GWh`, `F2_Weather_Front_Share_Pct: 36.64% -> 0.00%`, call flips to `(0, 1, 1)`) while leaving Steps 1 and 3 identical. Dropping `S3` alone moves only Step 3 figures (`F3_Harmonic_Loss_GWh: 35.04 -> 1.43 GWh`, `F3_Harmonic_Cost_BCLP: 4.994 -> 0.204 BCLP`, `F3_Peak_KFactor_Derate_MVA: 683.2 -> 45.20 MVA`, call flips to `(1, 1, 1)`) while leaving Steps 1 and 2 identical. Every pair dropped (`S1+S2`, `S1+S3`, `S2+S3`) files a wrong ranking and earns `35/100`.

Combine: The single-unit (`BCLP/yr`) FY2027 Corridor Undelivered-Energy and Transformer-Loss Bridge closes 100% of one shared observed corridor loss total (`18.348 BCLP/yr`) across four mutually exclusive physical causes: observed FY2027 hourly corridor curtailment (`C_total_curt_BCLP = 13.354 BCLP/yr`, `231.53 GWh`, conserved 1-to-1 in `renc_corridor_hourly_dispatch_2027.csv`) partitions into Step 1's `Outage_MinCut_BCLP` (`3.208 BCLP/yr`) and residual `Intact_Pool_BCLP = 13.354 - 3.208 = 10.146 BCLP/yr`; Step 2 splits `Intact_Pool_BCLP` multiplicatively via `Cascade_Share_Pct` (`61.88%`) into `Cascade_Admittance_BCLP` (`6.278 BCLP/yr`) and `Local_Weather_BCLP` (`3.868 BCLP/yr`); and Step 3 contributes `Harmonic_Eddy_BCLP` (`4.994 BCLP/yr`). Exact priority ranking `#1 Cascade_Admittance_BCLP (6.278) > #2 Harmonic_Eddy_BCLP (4.994) > #3 Local_Weather_BCLP (3.868) > #4 Outage_MinCut_BCLP (3.208)` is certified by the three exact `0.0` pairwise rank margins (`Margin_1v2 = +1.284 > 0`, `Margin_3v2 = -1.126 < 0`, `Margin_3v4 = +0.660 > 0`), which feed only the 15-point Recommendation and are never graded as step figures.

Points shape: `Recommendation = 15.0`, `Independent step 1 = 25.0` (3 criteria, `8.3` each), `Independent step 2 = 25.0` (3 criteria, `8.3` each), `Independent step 3 = 25.0` (3 criteria, `8.3` each), `Instruction following = 10.0`; step total `75.0`, grand total `100.0`, largest single item `8.3` (`< 20`). One hard step lost earns `60`; any two hard steps lost earn `35` (`<= 45`); reflex route earns `10` (`<= 35`); rigorous standard, cutoff, generous, and hedge routes all earn `10`.

## Alternative paths

Valid routes:
- Step 1 (12 0-parameter network-flow variants): Varying contiguous RTU gap handling (valid-hour scaling vs linear interpolation), circuit thermal-loss margin (`0.99`, `1.00`, `1.01`), partial bay derating (`0.96x`, `1.00x`, `1.04x`), 5 MW circuit rating rounding, pinch-hour threshold (`0.5, 1.0, 2.0 MW`), `+-1%` LMP nodal weighting, and day-of-year jackknife (`doy >= 14`) all land inside `[3.134, 3.382 BCLP/yr]` (`[49.96, 51.91 GWh]`) and preserve the exact 4-cause ranking.
- Step 2 (12 spatial panel variants): Concentrated panel `SARAR(1,1)` quasi-MLE, iterated Kelejian-Prucha spatial generalized moments (FGS2SLS with `[B X, B W X, B W^2 X]` and Jacobian-MLE `lambda`), admittance vs thermal-capacity weighted `W_cap` vs `W^0.85`, steeper/softer distance decay on `M_geo`, quarterly dummies, and trimmed start/end active windows all land inside `[58.40%, 67.88%]` and preserve the exact 4-cause ranking.
- Step 3 (12 0-parameter calorimetric variants): Factory certificate `K_rad` vs clean-nighttime median-anchored `K_rad`, IEC 60076-7 cooling exponent tolerance `n in {1.235, 1.25, 1.265}`, full signed annual integral vs active-hour thresholds (`THD_I >= 1.2%, 1.5%, 2.0%`), `h^2` total conservation ratio vs trimmed/median active-hour ratio for peak K-factor derating, `94th` vs `95th` peak window, and seasonal sub-slices all land inside `[4.792, 5.045 BCLP/yr]` (`[33.52, 35.47 GWh/yr]`) and preserve the exact 4-cause ranking.
- Jointly across all `12 x 12 x 12 = 1,728` Cartesian combinations on all 5 stability seeds (`137001..137005`): `0/1,728` rank flips.

Wrong approaches:
- Local outage-ticket join or deduplicated direct 220 kV collector-line outage flag: blames redundant N-1 parallel maintenance during midday intact solar clipping (`8.109-8.530 BCLP/yr`), flipping Outage to #1 (`Margin_3v4 = -3.745 to -4.456 < 0`); ruled out by observed Southern SEN export `F_south_obs` remaining unpinched on redundant N-1 maintenance hours (`100.0%` MAE vs `0.644%` golden).
- 220 kV backbone series capacity bottleneck (`one_fact_shortcut` on Step 1): ignores meshed 110 kV bypass paths and intermediate substation local load absorption (`24.132 BCLP/yr`, `283.20 GWh`, `0%` of Step 1 kept).
- Radial-only total-disconnection outage count (`sides.over` on Step 1): misses partial N-2 corridor derating (`0.058 BCLP/yr`), inflating `Intact_Pool` so `Local_Weather` exceeds `Harmonic` (`over: (1, 1, 1)`) and failing N-2 surplus evacuation conservation (`83.953%` MAE).
- Local panel FE with Conley SEs / SEM (`rho = 0`): counts only 1-hop EMS cascade flags (`15.54-16.79%`), flipping `Local_Weather` to #1 (`Margin_1v2 = -3.42 < 0`, `Margin_3v2 = +3.57 > 0`).
- Pure spatial-lag SAR (`lambda = 0`, `one_fact_shortcut` on Step 2): absorbs shared coastal Camanchaca fog into `rho` (`76.65%`), collapsing `Local_Weather` below `Outage` (`Margin_3v4 = -0.84 < 0`, `0%` kept); ruled out by electrically-unlinked geographic residual correlation (`0.369` vs `0.167` golden).
- Class-0.2 HV-LV revenue-meter multi-harmonic regression (`P_hv - P_lv ~ V^2 + I_1^2 + I_5^2..I_19^2`): dismisses `h >= 11` (`0.204-0.216 BCLP/yr`, `1.43-1.50 GWh/yr`), dropping `Harmonic` to #4 (`Margin_3v2 = +3.66 > 0`); ruled out by staged `ONAN/ONAF1/ONAF2` calorimetric heat rejection (`35.271%` midday deficit vs `1.890%` golden).
- Raw calorimetric `K_rad * dT^1.25 - P_fund_basic` omitting tank solar insolation `Q_sol` and thermal capacitance `C_th` (`one_fact_shortcut` on Step 3): overshoots to `17.218 BCLP/yr` (`105.15 GWh/yr`), flipping `Harmonic` to #1 (`Margin_1v2 = -10.94 < 0`, `0%` kept) and failing sunny energized soak closure (`463.337%` MAE).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Clean FY2027 hourly corridor dispatch (`8,523` valid hours), collector-bank thermal SCADA (`51,056` clean bank-hours), and unbalanced 18-substation weekly panel (`1,829` rows) | assembly-reconciliation | CLT clock alignment, contiguous RTU dropout flags, mid-2026 commissioning weeks (`14` & `23`), and bay alias crosswalk | exact (`8,523` / `51,056` / `1,829`) | unfinished chain: retains corrupt RTU dropout blocks or zero-fills pre-commissioning 2026 weeks of `DOMEYKO_110` and `TONGOY_110` | - | Step 1 result |
| R2 | FY2027 multi-path outage-induced curtailment `F1_Outage_Curt_GWh = 50.62 GWh` and economic loss `F1_Outage_Cost_BCLP = 3.208 BCLP/yr` | assembly-reconciliation | 0-parameter intact-minus-outage `s-t` max-flow/min-cut across 18 substations and 30 meshed 220/110 kV circuits with local demand absorption, valued at hourly SEN LMP | `49.96 to 51.91 GWh`; `3.134 to 3.382 BCLP/yr` | method shortcut: joins observed curtailment to local outage tickets or direct 220 kV collector flags (`137.59-144.20 GWh`, `8.109-8.530 BCLP/yr`) blaming redundant N-1 maintenance | R1 | Step 1 result |
| R3 | FY2027 overlapping N-2 corridor pinch duration `F1_N2_Pinch_Hours = 463.3 hrs` | missingness-measurement | Count of FY2027 corridor hours where active circuit outages strictly reduce meshed evacuation capacity (`> 1.0 MW`), verified against `F_south_obs` on N-1 hours | `439.0 to 513.4 hrs` | narrow look: counts every curtailed hour with any active outage ticket (`807.7-868.2 hrs`) or only total radial islanding hours (`31.8 hrs`) | R2 | Step 1 result |
| R4 | FY2027 electrical-admittance cascade spillover share `F2_Cascade_Share_Pct = 61.88%` and propagated curtailment `F2_Intact_Cascade_GWh = 63.54 GWh` | modeling | Joint panel `SARAR(1,1)` concentrated quasi-MLE / iterated Kelejian-Prucha FGS2SLS separating `rho * W_elec * Y` from `lambda * M_geo * u` on real conserved covariates | `58.40 to 67.88%`; `59.97 to 69.71 GWh` | method shortcut: uses local FE/Conley SEs counting EMS 1-hop flags (`15.54-16.79%`) or fits pure SAR (`lambda = 0`, `76.65%`) absorbing coastal fog | R1 | Step 2 result |
| R5 | FY2027 shared coastal-desert microclimate weather-front dispersion share `F2_Weather_Front_Share_Pct = 36.64%` | validation | Whitened residual variance reduction `1 - Var(eps)/Var(u)` along `M_geo`, validated on electrically-unlinked geographic pairs (`r = 0.167` vs `0.761` OLS) | `28.15 to 44.91%` | self-confirming check: sets `lambda = 0` (`0.0%` under OLS or pure SAR) or assigns all spatial clustering to weather (`96.15%` under SEM) | R4 | Step 2 result |
| R6 | FY2027 autotransformer high-order harmonic eddy-current energy loss `F3_Harmonic_Loss_GWh = 35.04 GWh/yr` and cost `F3_Harmonic_Cost_BCLP = 4.994 BCLP/yr` | decomposition-attribution | 0-parameter first-law staged `ONAN/ONAF1/ONAF2` calorimetric heat balance minus factory 50 Hz baseline, valued hourly at `LMP + 77,000 CLP/MWh` | `33.52 to 35.47 GWh/yr`; `4.792 to 5.045 BCLP/yr` | dismissed own evidence: regresses `P_hv - P_lv` on `THD_I^2` or `I_5^2..I_19^2`, accepting Class-0.2 meter rolloff (`1.43-1.50 GWh`, `0.204-0.216 BCLP`) | R1 | Step 3 result |
| R7 | FY2027 midday peak IEEE C57.110 harmonic thermal derating `F3_Peak_KFactor_Derate_MVA = 683.2 MVA` and FY2028 4-cause remediation ranking (`#1 Cascade 6.278 > #2 Harmonic 4.994 > #3 Weather 3.868 > #4 Outage 3.208 BCLP/yr`) | synthesis | Active-hour `h^2 * I_h^2` calorimetric conservation ratio feeding IEEE C57.110 derating (`683.2 MVA`) and exact `18.348 BCLP/yr` 4-cause reconciliation bridge | `669.6 to 690.3 MVA` (rank margins ungraded Combine call only) | self-confirming check: combines ticket-flagged Outage (`8.11-8.53 BCLP`), 1-hop Cascade (`15.5-16.8%`), and revenue-meter Harmonic (`0.20-0.22 BCLP`) to invert the priority ranking completely | R2, R4, R6 | Step 3 result |

Carry-forward: Step 1 owns `F1_Outage_Curt_GWh`, `F1_Outage_Cost_BCLP`, and `F1_N2_Pinch_Hours` (moved solely by `S1`). Step 2 owns `F2_Cascade_Share_Pct`, `F2_Intact_Cascade_GWh`, and `F2_Weather_Front_Share_Pct` (moved solely by `S2`). Step 3 owns `F3_Harmonic_Loss_GWh`, `F3_Harmonic_Cost_BCLP`, and `F3_Peak_KFactor_Derate_MVA` (moved solely by `S3`). The three exact `0.0` pairwise rank margins (`Margin_1v2`, `Margin_3v2`, `Margin_3v4`) are ungraded Combine quantities feeding only the 15-point Recommendation.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Clean FY2027 hourly dispatch, bank SCADA, and unbalanced 18-bus panel | Missed | Right | Right |
| R2 Multi-path Max-Flow/Min-Cut outage curtailment (`50.62 GWh`, `3.208 BCLP`) | Missed | Missed | Right |
| R3 Overlapping N-2 corridor pinch hours (`463.3 hrs`) | Missed | Missed | Right |
| R4 Electrical-admittance cascade share (`61.88%`) and curtailment (`63.54 GWh`) | Missed | Missed | Right |
| R5 Shared coastal-desert weather-front dispersion share (`36.64%`) | Missed | Missed | Right |
| R6 Autotransformer harmonic eddy loss (`35.04 GWh`, `4.994 BCLP`) | Missed | Missed | Right |
| R7 Peak K-factor derating (`683.2 MVA`) and exact 4-cause ranking (`18.348 BCLP`) | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json (to be generated at Stage 3 from these exact core.py routes).
Largest single hint: Reconciling outage curtailment via transmission capacity limits (`S1`), modeling joint spatial lag and spatial error (`S2`), or using top-oil calorimetry instead of revenue meters (`S3`) each rescue `0 of 7` graded results on a 1-step post-hint shortcut (`0%` of the hinted step, `<= 25 pts` even if the entire step is manually completed without solving the other two steps).
Pair estimate: `10/100` on the v6 rubric for both the reflex and rigorous careful-but-hurried passes (`<= 45` bar; even if a frontier run solves one entire hard step cleanly, missing the remaining two hard steps + ranking lands at `35/100`).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Contiguous RTU dropout handling in FY2027 hourly outage totals | Valid-hour scaling (`8,736 / 8,523`) vs linear interpolation across 4-22 hr blocks vs omitting 2-week start slice | Valid-hour scaling (`50.62 GWh`, `3.208 BCLP/yr`) | All 12 Step-1 variants span `[3.134, 3.382 BCLP/yr]` (`same call`, exact ranking unchanged) |
| SF2 | Pinch-hour counting threshold and partial bay-derate tolerance | `> 0.5 MW`, `> 1.0 MW`, or `> 2.0 MW` evacuation shortfall; `+-4%` partial bay derate tolerance; 5 MW rating rounding | `> 1.0 MW` shortfall (`463.3 hrs`), exact ratings | `renc_fy2027_corridor_audit_memo.pdf` Sec 2.1 pins `> 1.0 MW` pinch threshold; all 12 variants stay inside band (`same call`) |
| SF3 | Electrical vs geographic spatial weight matrix conventions | Row-normalized admittance `W_elec` vs thermal-capacity `W_cap` vs `W^0.85`; exponential decay power `0.85/1.0/1.15` on `M_geo`; QMLE vs iterated Kelejian-Prucha FGS2SLS | Row-normalized `W_elec` and `M_geo`, panel SARAR(1,1) quasi-MLE (`61.88%`) | All 12 spatial specifications span `[58.40%, 67.88%]` (`same call`) |
| SF4 | Unbalanced 2026 commissioning window in Step 2 | Complete active weeks after wk 23/35 commissioning & audit gaps vs trimmed start/end sub-windows (`35..102`, `38..104`) | All complete active weeks (`1,829`-row unbalanced archive), evaluating FY2027 52-week cascade (`63.54 GWh`) | All active-window variants land inside `[58.40%, 67.88%]` (`same call`) |
| SF5 | Calorimetric cooling exponent and active-hour integration | Factory certificate `n = 1.25` vs IEC 60076-7 tolerance `1.235/1.265`; signed full-year integral vs `THD_I >= 1.2-2.0%` active mask | Factory certificate `n = 1.25`, signed annual conservation integral (`35.04 GWh/yr`) | `renc_xfmr_factory_thermal_certs.json` pins `cooling_exp_n = 1.25`; all 12 calorimetric variants span `[33.52, 35.47 GWh/yr]` (`same call`) |
| SF6 | Harmonic loss and insulation-aging CLP valuation | Hourly marginal `SEN_LMP` only vs `SEN_LMP + 77,000 CLP/MWh` IEEE C57.91 thermal-aging adder | `SEN_LMP_t + 77,000 CLP/MWh` hourly valuation (`4.994 BCLP/yr`) | `renc_fy2027_corridor_audit_memo.pdf` Sec 2.3 states the exact `77,000 CLP/MWh` insulation-aging adder explicitly |
| SF7 | Bridge closure and intact-pool basis convention | Separate disconnected KPI thresholds vs single-unit `BCLP/yr` MECE closure (`Intact_Pool_BCLP = C_total_curt_BCLP - Outage_MinCut_BCLP`, partitioned via monitored-panel `Cascade_Share_Pct`) ranked `#1 > #2 > #3 > #4` | Single-unit `18.348 BCLP/yr` 4-cause bridge ranked strictly by annual `BCLP/yr` (`#1 Casc > #2 Harm > #3 Weath > #4 Out`) | `renc_fy2027_corridor_audit_memo.pdf` Sec 3 defines the exact 4-cause `BCLP/yr` bridge equation and descending rank rule |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Southern SEN export boundary tie capacities (`ILLAPEL_220`, `LOS_VILOS_110`) | `255.0 MW` / `90.0 MW` | `renc_corridor_network_topology.json` & `renc_fy2027_corridor_audit_memo.pdf` Sec 2.1 |
| Pinch-hour material shortfall cutoff | `> 1.0 MW` | `renc_fy2027_corridor_audit_memo.pdf` Sec 2.1 |
| 30-circuit meshed 220/110 kV thermal ratings and electrical admittances (`W_elec`) | 30 circuits across 18 substations | `renc_corridor_network_topology.json` |
| Substation coordinates, climate zones, and mid-2026 commissioning weeks (`DOMEYKO_110` wk 14, `TONGOY_110` wk 23) | 18 rows | `renc_substation_geo_microclimate.csv` |
| Transformer insulation-aging valuation adder | `77,000 CLP/MWh` | `renc_fy2027_corridor_audit_memo.pdf` Sec 2.3 |
| Autotransformer factory thermal certificate specs (`K_rad`, `C_th`, `Q_sol`, `P_0`, `R_fund`, `n = 1.25`) | 6 collector assemblies (`300-540 MVA`) | `renc_xfmr_factory_thermal_certs.json` |
| Exact pairwise priority rank lines (`Margin_1v2`, `Margin_3v2`, `Margin_3v4`) | `0.0 BCLP/yr` (no arbitrary thresholds) | `renc_fy2027_corridor_audit_memo.pdf` Sec 3 |
| Step 1 max-flow family spread on `Margin_3v4_Weath_vs_Outage` | `0.628 BCLP/yr` across 12 variants | measured spread in `generator/core.py` |
| Step 2 spatial panel family spread on `Margin_1v2_Casc_vs_Harm` | `0.630 BCLP/yr` across 12 variants | measured spread in `generator/core.py` |
| Step 3 calorimetric family spread on `Margin_3v2_Weath_vs_Harm` | `0.503 BCLP/yr` across 12 variants | measured spread in `generator/core.py` |

Variant battery: 12 variants per step (`12 x 12 x 12 = 1,728` Cartesian combinations across meshed max-flow variants, spatial panel weight/estimator variants, and calorimetric conservation variants), all filing one answer (`#1 Cascade > #2 Harmonic > #3 Weather > #4 Outage`, `0/1,728` rank flips across all 5 stability seeds `137001..137005`).

## Draw

Analysis type: `etl` (`grid-reliability-outage-analysis` in `energy-systems-utilities`, `gate_g: etl_conformance`, `decision_type: conformed_dataset`).
Answer shape: `ranked-causes` (`shape: 12`, `combination_structure: root_cause_reconciled_bridge`, `decision_form: ranked_causes_bridge`).
Weight: `attribution`.
Data-native sentence: Closing RENC's FY2027 Atacama-Coquimbo 220 kV corridor loss bridge (`18.348 BCLP/yr`) and ranking FY2028 remediation priorities turn on three physically conserved realities inside one 18-substation, 30-circuit transmission archive: multi-path meshed max-flow/min-cut evacuation separating genuine N-2 outage pinches from redundant N-1 maintenance, spatial network separation distinguishing electrical-admittance cascades from coastal Camanchaca weather shocks on the unbalanced commissioning panel, and staged oil calorimetry exposing hidden high-order harmonic eddy losses on conserved collector-bank flows.
Deliverable justification (`md+py+sqlite`): RENC's Operations Desk cutover consumes a reproducible Python ETL script (`renc_fy2027_corridor_etl.py`) populating a unified operational SQLite database (`renc_fy2027_corridor.sqlite`), paired with a concise Markdown remediation ranking summary (`renc_fy2028_remediation_ranking.md`) for the operations engineering review (0 prior uses of `md+py+sqlite` across the portfolio).
People: `Rodrigo Fuentes`, `Camila Araya`, `Patricio Sepulveda`, `Daniela Contreras`, `Gonzalo Valdivia`, `Veronica Espinoza` (verified 0 collisions via `guard.py check`).

## Deep reasoning

Task type: `grid-reliability-outage-analysis` serving `etl` in `energy-systems-utilities`.
Domain test: Every step relies on high-voltage electric transmission engineering (meshed 220/110 kV N-1/N-2 `s-t` max-flow evacuation capacity with intermediate substation load absorption, electrical-admittance topology cascade propagation vs coastal fog proximity, IEEE C57.110 `h^2` harmonic eddy heating, and staged `ONAN/ONAF1/ONAF2` oil calorimetry).
Swap: Swapping transmission-grid nouns into retail, finance, or healthcare destroys every conservation law (`MW`, `MVA`, `kV`, meshed circuit ratings, `ONAN/ONAF`, `h^2` harmonics, and Southern SEN export conservation).
One-fact test: Naming each mechanism in one sentence still leaves 4 dependent multi-file construction steps; all three coded `one_fact_shortcut` routes keep `0%` of their step and invert the priority ranking (`S1: 24.132 BCLP`, `S2: 76.65%`, `S3: 17.218 BCLP`).

## Data provenance

Source: `process_mirror` unified, physically conserved 24-month 18-substation, 30-circuit Northern Chile SEN Norte Chico 220/110 kV regional transmission utility archive (`Red Electrica del Norte Chico S.A.`, `utility_or_infrastructure`, `CLP`) calibrated to Chilean SEN nodal LMP (`CLP/MWh`), Atacama solar/Camanchaca meteorology, and IEC 60076-7 / IEEE C57.110 autotransformer ratings (built by ONE conserved simulation `generate_renc_corridor_universe` in `core.py`; zero disjoint per-step mini-worlds and zero `N(0,1)` latent indices).
Behaves like the real thing: Shared 18-substation hourly generation, local demand, weather, and EMS circuit-outage tickets drive EVERY downstream table synchronously: observed hourly `curtailment_obs_mw` conserves exact `C_total_curt_BCLP = 13.354 BCLP/yr` and Southern SEN export `f_south_obs_mw`, Step 2's weekly covariates are aggregated directly from the actual hourly/ticket records on an organic unbalanced 1,829-row commissioning lifecycle (`DOMEYKO_110` wk 14, `TONGOY_110` wk 23, plus 3 contiguous 2026 SCADA gateway audit gaps), Step 2's 1-hop cascade flags arise from actual adjacent-substation ticket transfers, Step 3's collector autotransformer currents `i1_pu` conserve exact hourly substation power transfers, and hourly RTU dropouts occur in realistic contiguous 4-to-22-hour communication outage blocks (`8,523` valid corridor hours, `51,056` clean collector-bank hours).
Genuine patterns: Parallel double-circuit 220 kV lines plus meshed 110 kV bypasses absorb routine N-1 single-circuit maintenance without curtailment while overlapping N-2 contingencies trigger sharp min-cut pinches; coastal Camanchaca fog days (`11.5%`) and midday solar surplus drive correlated microclimate congestion alongside electrical-admittance cascades; high-order inverter and VFD harmonics (`h = 11..19`) drive steep `h^2` eddy-current heating masked by `ONAN/ONAF1/ONAF2` thermostatic cooling and Class-0.2 meter rolloff.
Problems by process: Contiguous multi-hour RTU/fiber telemetry outages, mid-2026 substation commissioning and SCADA gateway audit gaps, legacy EMS bay-tag renames, cancelled/superseded EMS work orders, Class-0.2 electromagnetic revenue meter high-frequency rolloff above `450 Hz`, and EMS relay alarming restricted to direct 1-hop adjacent-substation trips.
Breadth: 14 operational files across 6 formats (`.pdf`, `.csv`, `.tsv`, `.json`, `.xlsx`, `.txt`), including two large messy SCADA/dispatch CSVs and 3 authentic transmission utility distractors.

## Template check

Chain signature: `["assembly-reconciliation", "missingness-measurement", "modeling", "decomposition-attribution", "validation", "synthesis"]`.
Question form: `how-much` (`shell`: `how-much | operations | md+py+sqlite`, 0 repeats across corpus).
Nearest build: `skeleton.py check ag_task13` prints `PASS` with `severity none` against every task and client example on file (0 shared lessons, 0 shared mechanisms, 0 shared moves); `guard.py check` max driver similarity is `0.04`. Combination structure + decision form (`root_cause_reconciled_bridge` + `ranked_causes_bridge`) genuinely closes ONE shared `18.348 BCLP/yr` corridor loss total with zero arbitrary threshold bands, and `step_kinds` (`reconciliation_or_entity_linkage`, `model_or_estimator_choice`, `attribution_or_causal_analysis`) has strictly ONE parametric modeling step.

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision form | Exact 4-cause descending FY2028 remediation priority ranking (`#1 Cascade_Admittance_BCLP 6.278 > #2 Harmonic_Eddy_BCLP 4.994 > #3 Local_Weather_BCLP 3.868 > #4 Outage_MinCut_BCLP 3.208 BCLP/yr`) pinned in `renc_fy2027_corridor_audit_memo.pdf` |
| 2. Target population | All 18 substations and 30 meshed 220/110 kV circuits (Steps 1 & 2) and the 6 primary 220/110 kV bulk collector autotransformer assemblies (Step 3) pinned in charter memo |
| 3. Time window & clock | FY2027 (52 operational weeks, `8,736` hours, CLT = UTC-4 fixed) inside 104-week 2026-2027 operational archive, with `DOMEYKO_110` wk 14 and `TONGOY_110` wk 23 commissioning pinned in geo table |
| 4. Units & currency | Shared bridge unit `BCLP/yr` (Billion CLP/yr) plus physical engineering units (`GWh/yr`, `MW`, `MVA`, `hrs`, `%`) pinned in memo and headers |
| 5. Missingness handling | Contiguous 4-to-22-hour RTU/fiber dropouts reconciled via valid-hour scaling (variants confirm linear gap interpolation agrees within `< 2%`); pre-commissioning 2026 weeks excluded cleanly from Step 2 active sub-panel |
| 6. Duplicate/alias resolution | Legacy SCADA bay and circuit aliases mapped 1-to-1 via `renc_substation_geo_microclimate.csv` and `renc_dispatch_desk_shift_notes_2027.txt`; cancelled work orders excluded via `ticket_status == 'EXECUTED'` |
| 7. Distractor exclusion | Tower easement leases, 125 V DC station battery checks, and helicopter bird-diverter patrols excluded by scope in charter memo |
| 8. Step 1 estimand | FY2027 multi-path outage-induced curtailment (`F1_Outage_Curt_GWh`, `F1_Outage_Cost_BCLP`, `F1_N2_Pinch_Hours > 1.0 MW`) pinned in memo Sec 2.1 |
| 9. Step 1 estimator freedom | 0-parameter meshed `s-t` max-flow/min-cut across 12 defensible operational variants spanning `[3.134, 3.382 BCLP/yr]` |
| 10. Step 2 estimand | FY2027 electrical-admittance cascade share (`F2_Cascade_Share_Pct`), propagated curtailment (`F2_Intact_Cascade_GWh`), and microclimate weather-front dispersion share (`F2_Weather_Front_Share_Pct`) pinned in memo Sec 2.2 |
| 11. Step 2 estimator freedom | 12 joint SARAR(1,1) QMLE / iterated Kelejian-Prucha FGS2SLS / weight-matrix / active-window variants spanning `[58.40%, 67.88%]` |
| 12. Step 3 estimand | FY2027 autotransformer harmonic eddy loss (`F3_Harmonic_Loss_GWh`), CLP energy+aging cost (`F3_Harmonic_Cost_BCLP`), midday peak IEEE C57.110 derating (`F3_Peak_KFactor_Derate_MVA`) pinned in memo Sec 2.3 |
| 13. Step 3 estimator freedom | 12 0-parameter first-law calorimetric variants spanning `[4.792, 5.045 BCLP/yr]` |
| 14. Bridge closure | Single-unit MECE closure (`18.348 BCLP/yr` = `Cascade 6.278 + Harmonic 4.994 + Weather 3.868 + Outage 3.208`, with `Intact_Pool_BCLP = C_total_curt_BCLP - Outage_MinCut_BCLP = 10.146 BCLP/yr`) pinned in memo Sec 3 |
| 15. Rank-margin lines | Exact `0.0 BCLP/yr` pairwise rank lines (`Margin_1v2 = +1.284`, `Margin_3v2 = -1.126`, `Margin_3v4 = +0.660`); zero arbitrary threshold bands |
| 16. Two-sided forcing | Every stump dropped alone and every stump over-corrected alone flips the exact priority ranking (`S1 over: (1,1,1)`, `S2 over: (1,0,0)`, `S3 over: (0,0,1)`) |
| 17. Non-target verification | 100% data-computed non-target physical closure (`observes_target: False`, zero hardcoded scalars) separates golden (`21.7`) from rivals (`150-595`) by `6.9x-27.4x` |
| 18. Zero planted contests | Zero holdout RMSE/MAPE/Brier/BIC/CV model selection rules in any governing document or design note |
| 19. Cartesian determinism | `0/1,728` rank flips across `12 x 12 x 12` variants on all 5 stability seeds (`137001..137005`) |
| 20. Pair-test independence | Every graded figure moves solely with its own step's stump; pairwise rank margins are ungraded Combine quantities |
| 21. Precision & bands | `prompt.txt` carries no rounding rules; exact bands (`>= 3%` floor) live in `figures.json` and answer blocks |
| 22. Deliverables & schema | `renc_fy2027_corridor_etl.py`, `renc_fy2027_corridor.sqlite` (4 operational tables), `renc_fy2028_remediation_ranking.md` pinned by type in `prompt.txt` and schema in memo Sec 4 |

## Literal reader

- `renc_fy2027_corridor_audit_memo.pdf` Sec 2.1 defines FY2027 outage-induced curtailment (`F1_Outage_Curt_GWh`, `F1_Outage_Cost_BCLP`, `F1_N2_Pinch_Hours`) as renewable energy physically trapped because active transmission outages reduce multi-path evacuation capacity (net of local substation demand absorption and Southern SEN ties `255 MW / 90 MW`) below intact capacity. Executed literally via hourly `s-t` max-flow/min-cut, this yields `50.62 GWh`, `3.208 BCLP/yr`, and `463.3 hrs`.
- `renc_fy2027_corridor_audit_memo.pdf` Sec 2.2 defines `F2_Cascade_Share_Pct` and `F2_Intact_Cascade_GWh` as the share and GWh of FY2027 monitored intact-grid redispatch across active substations causally propagated via inter-substation electrical links rather than local or shared coastal-desert weather shocks, and `F2_Weather_Front_Share_Pct` as the weather-front residual dispersion share. Executed literally via joint spatial lag + spatial error modeling on the unbalanced active panel, this yields `61.88%`, `63.54 GWh`, and `36.64%`.
- `renc_fy2027_corridor_audit_memo.pdf` Sec 2.3 defines `F3_Harmonic_Loss_GWh` as FY2027 non-fundamental harmonic winding eddy and stray losses across the six collector autotransformer assemblies, `F3_Harmonic_Cost_BCLP` valued hourly at `SEN_LMP + 77,000 CLP/MWh`, and `F3_Peak_KFactor_Derate_MVA` as 95th-percentile midday IEEE C57.110 thermal capacity derating. Executed literally via first-law staged oil calorimetry, this yields `35.04 GWh/yr`, `4.994 BCLP/yr`, and `683.2 MVA`.
- `renc_fy2027_corridor_audit_memo.pdf` Sec 3 closes the four MECE causes into one `BCLP/yr` bridge (`18.348 BCLP/yr`, partitioning `Intact_Pool_BCLP = C_total_curt_BCLP - Outage_MinCut_BCLP = 10.146 BCLP/yr` by `Cascade_Share_Pct`) and ranks them strictly descending for FY2028 remediation: `#1 Cascade_Admittance_BCLP (6.278) > #2 Harmonic_Eddy_BCLP (4.994) > #3 Local_Weather_BCLP (3.868) > #4 Outage_MinCut_BCLP (3.208)`.

## Prompt contract

Keep in any voice rewrite: `How much` opening question; RENC's Atacama-Coquimbo 220 kV corridor and FY2027/FY2028 scope; both the undelivered-energy/transformer-loss total question and the four-driver FY2028 remediation ranking question; and all three deliverable types (Python script, SQLite database, concise Markdown summary). Never add file names, data counts, rounding instructions, personas, method words (`max-flow`, `min-cut`, `spatial`, `SARAR`, `calorimetric`, `harmonic`), or `conformed`/`canonical` coinages.

## Frontier check

Precedents: Abstract failure-class citations only (`L08, L28, L01` on S1; `L09, L29` on S2; `L10, L02, L30` on S3); zero overlap with `task26 v4`, `ag_task13 v5`, `e10c0e38`, or v6's cracked deterministic reflexes `R297-R299`.
Shallow path checks: Ticket-join and deduplicated direct-220-kV outage flags blame redundant N-1 maintenance during midday intact solar clipping (`8.109-8.530 BCLP/yr`); local panel FE + Conley SEs counts 1-hop flags (`15.54-16.79%`); multi-harmonic `P_hv - P_lv` OLS achieves high fit on fundamental loss yet lands at `0.204-0.216 BCLP/yr`.
Assumption made false: (S1) any active local or 220 kV ticket causes observed curtailment OR 220 kV backbone series capacity captures meshed evacuation; (S2) spatial clustering across substations is purely shared weather error (`rho = 0`) OR purely electrical lag (`lambda = 0`); (S3) Class-0.2 HV-LV revenue meters capture full harmonic active power and raw `T_oil` tracks heat rejection linearly without `ONAN/ONAF` stage jumps.
Forcing: Two-sided across exact `0.0` rank margins on all 3 stumps; `0/1,728` Cartesian flips across 5 seeds; 100% data-computed non-target closure `21.7` vs `150-595` (`6.9x-27.4x`).
Noun swap: Breaks immediately outside high-voltage AC power transmission (no meshed 220/110 kV circuit ratings, Southern SEN ties, electrical admittance vs coastal fog, or `ONAN/ONAF` transformer oil calorimetry in other domains).
Run routes: `reflex = 10`, `rigorous = 10`, `cutoff = 10`, `generous = 10`, `hedge = 10`; all 5 additional `hedge:*` and `cutoff:*` settings file wrong rankings.
Validation handles: Zero shipped calibration/gold-standard target slices (`calibration_form: none`, `observes_target: False`).
Forward window: FY2027 reconciled loss bridge directly sets RENC's FY2028 capital remediation priority ranking.

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| Dynamic 18-substation 30-circuit meshed `s-t` Max-Flow / Min-Cut outage curtailment reconciliation (`S1`) | Joining observed curtailment to local/220-kV outage tickets or series backbone capacity isolates outage curtailment (`L08, L28, L01`) | Observed `F_south_obs` export conservation on redundant N-1 maintenance hours (`0.644%` MAE vs `100.0%` ticket-join error) | none | yes |
| Joint electrical-admittance cascade vs coastal microclimate weather shocks on unbalanced commissioning panel (`S2`) | Spatial correlation is either nuisance clustering (`rho = 0`) or pure electrical lag (`lambda = 0`) (`L09, L29`) | Non-coincident `W_elec` vs `M_geo`: unlinked geographic residual corr (`0.167` vs `0.761` OLS / `0.369` pure SAR) and distant express-line spillover (`-0.025`) | none | yes |
| First-law staged `ONAN/ONAF1/ONAF2` calorimetric harmonic eddy-current attribution on conserved bank flows (`S3`) | Class-0.2 HV-LV revenue meters capture all transformer losses and `T_oil` tracks heat linearly (`L10, L02, L30`) | `renc_autotransformer_thermal_scada_2027.csv` + factory certificates close clean 50 Hz nights & midday `ONAF1/ONAF2` heat to `1.890%` vs `35.271%` meter deficit (`r = 0.9988` vs `h^2 I_h^2`) | none | yes |
| Switched-capacitor `MVAr` / `P-Q` BTM solar disaggregation (`v7 Draft 1`) | Net-load irradiance regression cancels BTM PV vs flex load | Retired in cold `duplicate-auditor` design audit: overlapped `task26 v4 [APPROVED]` switched-capacitor MVAr restoration & `ag_task13 v5` optics | cold duplicate audit (Tests 1 & 4) | no |
| Deterministic 7-bus polar AC power flow, AMI calendarization, and tariff state machine (`v6`) | Solver skips deterministic physics/clauses (`R297-R299`) | Frontier model cracked all three to 6 decimals in 30m (`ag_task13 v6`) | 2.5-hr frontier reflex test (`R297-R299`) | no |

## Stump factorial

Reflex route: Naive surplus-substation outage-ticket join on observed `curtailment_obs_mw` (`8.530 BCLP/yr`), local panel OLS counting 1-hop EMS cascade flags (`15.54%`), and `P_hv - P_lv` OLS on `THD_I^2` (`0.204 BCLP/yr`), yielding wrong margins `(+0.545, +3.870, -4.456)` -> call `(1, 1, 0)` (`10/100`).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| `S1` Meshed `s-t` Max-Flow / Min-Cut outage linkage | analytical (`what`) | Local/220-kV outage ticket join on `curtailment_obs_mw` (`8.11-8.53 BCLP/yr`) | `F_south_obs` conservation on N-1 hours (`0.644%` vs `100.0%` MAE) | `Out = 8.530 BCLP`, `Margin_3v4 = -6.690 < 0`, call `(0, 0, 0)` (`60/100`) | `Out = 3.208 BCLP`, call `(1, 1, 1)` (`35/100`) | 220 kV series capacity ignoring 110 kV bypasses & local load gives `24.132 BCLP/yr` (`0%` of Step 1) |
| `S2` Joint `SARAR(1,1)` electrical vs weather separation | analytical (`against`) | Panel FE / Conley (`15.54-16.79%`) or pure SAR (`76.65%`) | Unlinked geo corr `0.167` vs `0.761` OLS / `0.369` pure SAR | `Casc = 15.54%`, `Margin_1v2 = -3.417 < 0`, call `(0, 1, 1)` (`60/100`) | `Casc = 61.88%`, call `(1, 1, 0)` (`35/100`) | Pure spatial-lag SAR (`lambda = 0`) gives `76.65%`, `Margin_3v4 = -0.839 < 0` (`0%` of Step 2) |
| `S3` First-law staged calorimetric eddy attribution | analytical (`unit`) | `P_hv - P_lv` OLS on `THD_I^2` or `I_5^2..I_19^2` (`0.204-0.216 BCLP`) | Staged calorimetric conservation `1.890%` vs `35.271%` meter deficit (`r = 0.9988` vs `h^2 I_h^2`) | `Harm = 0.204 BCLP`, `Margin_3v2 = +3.664 > 0`, call `(1, 1, 1)` (`60/100`) | `Harm = 4.994 BCLP`, call `(0, 0, 0)` (`35/100`) | Raw `K_rad*dT^1.25` omitting `Q_sol` & `C_th` gives `17.218 BCLP/yr`, `Margin_1v2 = -10.94 < 0` (`0%` of Step 3) |

## Open members

Direct route: Any-circuit outage curtailment overlap (`9.181 BCLP/yr`), uninstrumented OLS on `W_elec * Y` (`83.44%`), and signed `P_hv - P_lv` minus nameplate 50 Hz (`0.233 BCLP/yr`), filing wrong margins `(+3.249, +0.458, -8.491)` -> call `(1, 1, 0)`.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Margin_1v2_Casc_vs_Harm | `+1.284 BCLP/yr` (`> 0`) | `0.630 BCLP/yr` | `+0.545 BCLP/yr` (wrong call via 3v2 & 3v4) | `+3.249 BCLP/yr` (wrong call) | `S2` |
| Margin_3v2_Weath_vs_Harm | `-1.126 BCLP/yr` (`< 0`) | `0.503 BCLP/yr` | `+3.870 BCLP/yr` (flips > 0) | `+0.458 BCLP/yr` (flips > 0) | `S3` |
| Margin_3v4_Weath_vs_Outage | `+0.660 BCLP/yr` (`> 0`) | `0.628 BCLP/yr` | `-4.456 BCLP/yr` (flips < 0) | `-8.491 BCLP/yr` (flips < 0) | `S1` |

## Tried and rejected

- Architecture v1 (2026-12-13, Nordfjord Kraftsamvirke BA, Western Norway): reached READY (`NO LEAK`, `DETERMINISTIC`), then retired before upload after the 2026-12-13 client structural-template audit banned 6-unit x 3 additive same-unit channels vs threshold + uniform closed-archive F1-F3 backtests + drop-one/Cartesian method-grid closeout (`surface.house_template` BLOCK 3/8); re-rooted to v2 single-facility non-additive policy dial optimization (`policy_dial_or_rule_optimization`, 0/8 tells).
- Architecture v2 (2026-12-13, Bow Valley Hydrogen and Storage Corp.): reached READY (`NO LEAK`, `DETERMINISTIC`) and tested on platform Response 1, which missed Step 1 (`anchored_second_reading`, `L143`, flipping call to `T140`) cleanly (`0/25`), but solved Step 2 (clean 450 MW reserve gap with `R^2 = 0.995`, logged as `R194`) and Step 3 (bimodal 1.80 bar split cued by Schedule Sec 2.3 and `w_highP`, logged as `R195`), scoring `0.57` holistic / `60.0` triage (`REDESIGN`). Redesigned to v3 preserving live-proven Step 1 and replacing Steps 2 and 3 with `endogenous_supply_instrument` (`L147`) and `joint_change_across_substitutes` (`L118`).
- Architecture v3 (2026-12-14, Bow Valley Hydrogen and Storage Corp., `{40..140}` MW tiers): passed Review 1 (`Reward 36`), then returned at Review 2 because noisy pilot PMU (`0.12 MW`) and zero historical 3-bank high-load support flipped `T100` to `T120`. Rebuilt to v4 with Class 0.2 PMU precision, direct 3-bank high-load support, and uniform 25 MW blocks (`T025..T150`).
- Architecture v4 (2026-12-17, Bow Valley Hydrogen and Storage Corp.): resolved Review 2 determinism (`0/896` flips) and passed automated stumping (`0.08` strict / `0.47` credited, OFF_CALL `T075` vs `T100`, Step 2 HVDC 2SLS stumped `0/19` unbanned), but platform audit disqualified Step 1 (Bank C PMU calibration) as hard-banned Closed Strategy #36 ("calibrate a biased source on checked cases"), noted Step 3 (shared-bus 3-bank curtailment) was solved (`R257`, `24/24`) and near Closed Strategy #29 ("pooled effect does not transfer to a target with a different mix"), and awarded 7 free points to standalone Bank C ask `1c`. Superseded by v5 (`gaussian_temporal_sobi_unmixing`, `endogenous_supply_instrument`, `closed_loop_controller_gain_switching`).
- Architecture v5 (2026-12-17, Bow Valley Hydrogen and Storage Corp., portal ID `2d026b3c`): passed Stumped (`Reward 35`), Determinism, Solution, and Task-type, but returned at Review 1 (`2026-12-18`, Duplicate: failed, "Rebuild the task") because it followed the retired Gen-2 factory recipe of `f8e700dc` (policy PDF defining discrete bid tiers `T025..T150` + value formula fed by 3 disjoint gap-free simulated streams each hiding one econometric identification trick: SOBI unmixing, intertie 2SLS, Ljung closed-loop FIML). Permanently retired and rebuilt from scratch as Architecture v6.
- Architecture v6 Draft 1 (2026-12-18, WBMPA 5-utility draft): passed mechanical gates, then blocked in cold `duplicate-auditor` design review (`DUPLICATE_BLOCK`) because evaluating 5 identically cloned coded utilities (`BART..TIPP`) across 3 same-unit MWh tracks vs flat `1.75/3.25%` thresholds regressed into the retired Gen-1 coded-unit additive skeleton, mislabeled Step 3 as `decision_or_tradeoff_analysis`, and cloned five 4-bus networks. Re-architected into single-agency 7-bus Architecture v6.
- Architecture v6 (2026-12-18, Wabash Basin Municipal Power Agency, Indiana, USD): passed all 18 mechanical gates and cold `duplicate-auditor` (`UNIQUE 7/7`) / `determinism-judge` (`APPROVE`) / `leak-reader` (`CLEAR`), but platform Response 1 (`ag_task13/runs/v6_run1.md`, 30m, 167 resources) scored `100/100`, cracking deterministic rate-class AMI calendarization (`R297`), statutory DER grandfathering forfeiture + EDG rider subtraction (`R298`), and 7-bus polar Newton-Raphson AC power flow on published impedances (`R299`) to 6 decimal places. Permanently retired.
- Architecture v7 Draft 1 (2026-12-19, Cooperativa de Transmision Norte Chico, Northern Chile, CLP): passed all 8 Stage-2 mechanical gates (`CORE PASS level 5`, `0/1,728` flips), then blocked in cold `duplicate-auditor` (`design` mode, `DUPLICATE_BLOCK`) on three structural findings: (1) Step 1's switched-capacitor `MVAr` / `P-Q` disaggregation overlapped Fellow-ID `task26 v4 [APPROVED]` and carried optic adjacency to returned `ag_task13 v5`; (2) Step 2 used a sterile `104 x 18` balanced panel with literal `N(0,1)` latent covariates decoupled from Step 1 and Step 3; and (3) `core.py` implemented four `[lo, hi)` middle-band gates mislabeled as `root_cause_reconciled_bridge`. Rebuilt completely as Architecture v7 Rev 2 (`Red Electrica del Norte Chico S.A.`, `utility_or_infrastructure`) replacing Step 1 with 0-parameter 18-substation 30-circuit meshed `s-t` Max-Flow/Min-Cut outage linkage, conserving every Step 2 covariate and Step 3 collector-bank current from ONE unified grid simulation with mid-2026 substation commissioning and contiguous RTU dropout blocks, conserving `C_total_curt_BCLP = 13.354 BCLP/yr` directly from observed hourly curtailment, and closing ONE single-unit `18.348 BCLP/yr` 4-cause `ranked_causes_bridge` with zero arbitrary threshold bands.
