# task22: Redes Eletricas do Tejo e Norte 2028 Priority Grid Hardening Grant

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Aveiro | top-k | 962.2 | 6.83 | 1253 | 1253 | 1280 | S1 |
| Braga | top-k | 1008 | 9.85 | 967 | 967 | 980.7 | S2 |
| Coimbra | top-k | 1125 | 13.5 | 506.3 | 506.3 | 560.6 | S3 |
| Evora | top-k | 1032 | 16.5 | 873.9 | 873.9 | 876.8 | forced |
| Leiria | top-k | 700.7 | 12.2 | 603.3 | 603.3 | 615.3 | forced |
| Setubal | top-k | 1030 | 4.12 | 1098 | 1098 | 1119 | S4 |

| Run route | Call | Aveiro | Braga | Coimbra | Evora | Leiria | Setubal |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | 1280 | 980.7 | 560.6 | 876.8 | 615.3 | 1119 |
| cutoff | wrong | 2651 | 886.4 | 850.3 | 887 | 707.9 | 1226 |
| generous | wrong | 1400 | 869.3 | 947.1 | 1010 | 1276 | 1001 |
| hedge | wrong | 1253 | 967 | 506.3 | 873.9 | 603.3 | 1098 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | S4 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| E1_Aveiro | Step1 | 53.31 | 49.4 to 57.22 | moves | - | - | - | lost |
| E1_Braga | Step1 | 322 | 312.3 to 331.7 | moves | - | - | - | lost |
| E1_Coimbra | Step1 | 285.6 | 272.8 to 298.5 | moves | - | - | - | lost |
| E1_Evora | Step1 | 262.9 | 242.3 to 283.5 | moves | - | - | - | lost |
| E1_Leiria | Step1 | 103.2 | 96.02 to 110.3 | moves | - | - | - | lost |
| E1_Setubal | Step1 | 208.2 | 201.9 to 214.4 | moves | - | - | - | lost |
| E2_Aveiro | Step2 | 304.8 | 295.7 to 313.9 | - | moves | - | - | lost |
| E2_Braga | Step2 | 92.32 | 85.32 to 99.33 | - | moves | - | - | lost |
| E2_Coimbra | Step2 | 255.7 | 248 to 263.4 | - | moves | - | - | lost |
| E2_Evora | Step2 | 232.3 | 225.3 to 239.3 | - | moves | - | - | lost |
| E2_Leiria | Step2 | 222.4 | 213.1 to 231.8 | - | moves | - | - | lost |
| E2_Setubal | Step2 | 199.3 | 193.3 to 205.3 | - | moves | - | - | lost |
| E3_Aveiro | Step3 | 345.3 | 335 to 355.7 | - | - | moves | - | lost |
| E3_Braga | Step3 | 328.7 | 318.8 to 338.5 | - | - | moves | - | lost |
| E3_Coimbra | Step3 | 296.2 | 287.3 to 305.1 | - | - | moves | - | lost |
| E3_Evora | Step3 | 294.9 | 286 to 303.7 | - | - | moves | - | lost |
| E3_Leiria | Step3 | 211.2 | 204.9 to 217.6 | - | - | moves | - | lost |
| E3_Setubal | Step3 | 238.2 | 231.1 to 245.4 | - | - | moves | - | lost |
| E4_Aveiro | Step4 | 258.8 | 251 to 266.6 | - | - | - | moves | lost |
| E4_Braga | Step4 | 265.4 | 255.8 to 275 | - | - | - | moves | lost |
| E4_Coimbra | Step4 | 287.1 | 278.5 to 295.7 | - | - | - | moves | lost |
| E4_Evora | Step4 | 241.8 | 233.2 to 250.3 | - | - | - | moves | lost |
| E4_Leiria | Step4 | 163.9 | 158.9 to 168.8 | - | - | - | moves | lost |
| E4_Setubal | Step4 | 384.3 | 372.8 to 395.8 | - | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| Step1 | S1 | 17.5 |
| Step2 | S2 | 17.5 |
| Step3 | S3 | 17.5 |
| Step4 | S4 | 17.5 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 62 |
| Step2 lost alone | wrong | 62 |
| Step3 lost alone | wrong | 62 |
| Step4 lost alone | wrong | 62 |
| Step1 and Step2 lost | wrong | 45 |
| Step1 and Step3 lost | wrong | 45 |
| Step1 and Step4 lost | wrong | 45 |
| Step2 and Step3 lost | wrong | 45 |
| Step2 and Step4 lost | wrong | 45 |
| Step3 and Step4 lost | wrong | 45 |
| S1 fixed alone | wrong | 28 |
| S2 fixed alone | wrong | 28 |
| S3 fixed alone | wrong | 28 |
| S4 fixed alone | wrong | 28 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 10 |
| hedge run route | wrong | 10 |

CORE PASS level 5  task22 architecture 11: RETN Portugal 2028 Priority Grid Hardening Grant (seed 22111)
```

5/5 consecutive seeds verified (`22111` to `22115`): every seed passes `39/39 CORE PASS level 5` (`0` FAIL, `0/2,401` Cartesian flips per seed = `0/12,005` total, `0/8` +/-20% forcing flips per seed = `0/40` total, minimum Coimbra lead `72.18` to `96.55 MWh/yr`).

Unobserved part: Each Portuguese district's true projected 2028 total expected annual forced outage energy (`E_tot = E1 + E2 + E3 + E4`, MWh/yr) has four unobserved components across disjoint archives: (1) true live energized tie-bay loading net of empty recallable planned-work ring-fences on 2028 bay bookings (`E1`), (2) true upstream originating district of interconnected 60 kV voltage-collapse cascades where weak downstream relays trip first (`E2`), (3) unmetered behind-the-meter zero-export solar and CHP demand disconnected by anti-islanding relays during 15 kV feeder outages (`E3`), and (4) post-automation 2028 residual outage energy on non-pilot distribution circuits constrained by segment-level irreducible trunk/patrol floors (`E4`).

Instruments: (1) `bay_occupant_bookings_2022_2026.csv` and `planned_bay_bookings_2028.csv` record booked MW per occupant portfolio without flagging planned-work holds vs firm transfers, while `substation_busbar_metering_2022_2026.csv` records total substation active MW dominated by native local demand (raw booked-exceedance scaling files Aveiro `272.0` vs golden `53.3` and Coimbra `78.3` vs `285.6`); (2) `subtransmission_outage_log_2024_2026.csv` logs outages at the tripped victim substation while `grid_bus_voltage_hourly_2024_2026.csv` carries common Iberian grid voltage drift (`SD 2.75%`) plus 3.4x quiet noise-floor heterogeneity (raw outage sums file Braga `295.8` vs golden `92.3` and Coimbra `80.5` vs `255.7`); (3) `mv_feeder_outage_reclose_2022_2026.csv` logs SCADA pre-trip net MW and 2-minute post-reclose MW confounded by Cold-Load Pickup inrush, while `grid_export_dg_registry_2022_2026.csv` omits unregistered zero-export self-consumption (raw SCADA net files Coimbra `130.4` vs golden `296.2`, export-registry adds only `11 kW/(kW/m^2)` net contrast, and raw reclose without CLPU stripping inflates Evora to `521.7` vs `294.9`); (4) `circuit_automation_panel_2022_2026.csv` records circuit aggregates where Coimbra (`4.424 hr/yr`) and Setubal (`4.458 hr/yr`) share matched load-weighted outage hours, while `segment_outage_panel_2022_2026.csv` exposes individual segment hours and loads (raw circuit DiD files Setubal `511.9` vs golden `384.3` and Coimbra `217.2` vs `287.1`).

Referee: Closed-archive composite falsification error across four cross-grain diagnostics (`observes_target: false`, truth `0.0000`): F1 (2026 held-out contingency EUE gap between top- and bottom-quartile busbar-implied live load at fixed 72-95% booked utilization: obs `10.910` MWh/event, golden `11.308`, raw `-5.376`, rigorous `-0.808`, one-fact `-1.997`), F2 (Braga recorded outage lag-3 Coimbra standardized residual asymmetry: obs `3.606`, golden `3.631`, raw `0.000`, rigorous `0.237`, one-fact `0.592`), F3 (2026 Coimbra minus Evora CLPU-adjusted daytime BTM excess per `kW/m^2`: obs `669.6` kW, golden `669.9`, raw `0.0`, rigorous `11.0`, one-fact `763.0`), and F4 (PILOT_2024 `>8 hr` vs `2-4 hr` segment reduction gap: obs `52.50` pp, golden `52.83`, raw `0.00`, rigorous `43.41`, one-fact `0.00`). Composite normalized error: golden **`0.0501`** vs one-fact `3.1584` (63x worse), rigorous `3.1652` (63x worse), and raw `4.4927` (90x worse).

Strongest standard route: Fits quadratic booked-utilization contingency regression on `tie_contingency_events` (`E1`), clusters 60 kV outage timestamps within 6h windows (`E2`), adds official `grid_export_dg_registry` capacity to SCADA net load (`E3`), and fits a nonlinear bounded-floor model at the circuit level on `circuit_MWh / circuit_MW` (`E4`). It awards the grant to **Aveiro (`1,280.0 MWh/yr`)** over Setubal (`1,119.0`), Braga (`980.7`), Evora (`876.8`), Leiria (`615.3`), and Coimbra (`560.6`, #6), missing 24 of 24 graded step figures and earning `10/100`, refuted by F1-F4 composite error `3.1652` vs golden `0.0501`.

Said out loud:
- S1: Booked tie-transformer transfer capacity includes recallable empty planned-work holds; deconvolve each occupant portfolio's live energized fraction from multi-occupant substation busbar telemetry and integrate bay-level thermal exceedance over the 2028 booking mix. Dependent steps left once stated: (1) join multi-occupant bay bookings to substation busbar metering at substation-period grain, (2) fit substation fixed-effects regression controlling for temperature and industrial activity across 60 occupant portfolios, (3) extract empirical N-1 contingency surge-duration distributions per bay, (4) integrate nonlinear bay-level thermal exceedance `E[max(0, L_live + S - R_b)*D]` over 1,728 bay-months in 2028 (4 dependent steps; one-fact district-pooled `phi` shortcut misses the call and keeps 0% of Step 1).
- S2: Downstream weak-grid 60 kV victims trip first on propagating upstream hub faults; strip common national grid voltage drift, standardize by each district's quiet noise floor, and attribute cascade outages to the interconnected upstream precursor. Dependent steps left once stated: (1) align 157,680 hourly voltage telemetry observations across 6 districts, (2) strip common grid drift across districts, (3) estimate each district's quiet-period noise floor, (4) apply directed topology precursor attribution across lag `[t-4h, t-2h]` and annualize with 2028 exposure factors (4 dependent steps; raw unstripped voltage one-fact shortcut misses the call and keeps 0% of Step 2).
- S3: Zero-export behind-the-meter generation trips offline under EN 50549 anti-islanding lockout at breaker reclosure; estimate cold-load pickup inrush on nighttime zero-irradiance recloses first, then deconvolve growing 2022-2026 unmetered BTM self-consumption on daytime recloses. Dependent steps left once stated: (1) isolate `GHI = 0` nighttime recloses and fit nonlinear `CLPU(duration, |temp - 18|)`, (2) deflate daytime reclose MW by fitted `CLPU` and compute implied BTM load, (3) estimate year-and-district BTM slope `theta_{d,y}` across 2022-2026, (4) reconstruct gross interrupted MWh per outage and scale to 2028 (4 dependent steps; unstripped raw reclose one-fact shortcut misses the call and keeps 0% of Step 3).
- S4: Sectionalizer automation cannot cut outages below each segment's irreducible trunk/patrol floor, and within-circuit load-hour heterogeneity hides this bound in circuit averages; fit the segment-level bounded-headroom curve on pilot segments and aggregate load-weighted predictions across 2028 rollout segments. Dependent steps left once stated: (1) build 2022-2023 pre vs 2024-2026 post segment baselines on 1,920 pilot segments, (2) estimate segment-level bounded headroom `(h_floor, alpha)` via nonlinear regression, (3) score all 7,680 non-pilot rollout segments individually, (4) weight by `segment_load_mw`, add pilot baseline, and apply 2028 distribution factors (4 dependent steps; segment-level flat percentage one-fact shortcut misses the call and keeps 0% of Step 4).

Worth: S1 worth `219 MWh` on Aveiro (`32.0x` family spread `6.83`, band `49.40-57.22`); S2 worth `203 MWh` on Braga (`20.7x` spread `9.85`, band `85.32-99.33`); S3 worth `166 MWh` on Coimbra (`12.3x` spread `13.5`, band `287.3-305.1`); S4 worth `128 MWh` on Setubal (`31.0x` spread `4.12`, band `372.8-395.8`).

Regimes: Second stump structure across four disjoint physical subsystems (`E1`, `E2`, `E3`, `E4`) opening four distinct districts (`Aveiro` by S1, `Braga` by S2, `Coimbra` by S3, `Setubal` by S4) under profile `each`, with every mechanism active across all six districts and all historical years rather than confined to the winning district.

Sharp:
- S1: (1) Wrong route passes historical 2022-2025 -> 2026 booked-util CV (`R^2 ~ 0.80`) because historical portfolio mixes were steady; (2) golden commits to cross-bay busbar FE deconvolution forced by F1 (`11.31` vs obs `10.91` vs raw `-5.38`); (3) evidence sits in separate substation-period busbar telemetry swamped by `115-165 MW` native demand; (4) correction flips sign across districts (`Aveiro` down `-219 MWh`, `Coimbra` up `+207 MWh`); (5) owns 6 graded E1 figures (`Step 1`).
- S2: (1) Earliest outage timestamp agrees 95%+ with recorded victim because upstream hubs rarely trip or trip after weak victims; (2) golden commits to common-mode-stripped, noise-standardized precursor attribution forced by F2 (`3.631` vs obs `3.606` vs raw `0.000`); (3) evidence sits in 157,680-row hourly 60 kV bus voltage telemetry masked by `2.75%` national grid drift; (4) correction differs by direction across every corridor (`Braga` down `-203`, `Coimbra` up `+175`); (5) owns 6 graded E2 figures (`Step 2`).
- S3: (1) SCADA net load reconciles 100% and official export permit register matches export-only feeders; (2) golden commits to joint nighttime-CLPU + daytime-BTM deconvolution forced by F3 (`669.9` vs obs `669.6` vs export `11.0`); (3) evidence sits across nighttime vs daytime breaker reclosure dynamics confounded by `1.25x-1.88x` CLPU inrush; (4) correction varies `10x` across districts (`Coimbra` `+166`, `Evora` `+43` while unstripped CLPU explodes `Evora` `+227`); (5) owns 6 graded E3 figures (`Step 3`).
- S4: (1) Circuit-level pilot DiD passes parallel pre-trends and circuit `MWh/MW` matches identically between Coimbra (`4.42 hr`) and Setubal (`4.46 hr`); (2) golden commits to segment-level bounded-headroom estimation forced by F4 (`52.83` vs obs `52.50` vs flat `0.00`); (3) evidence sits at finer 48,000-row segment grain; (4) correction flips opposite signs (`Coimbra` up `+70`, `Setubal` down `-128`); (5) owns 6 graded E4 figures (`Step 4`).

Earns: Golden `100`; any 1 hard step lost `62`; any 2 hard steps lost `45` (all 6 pairs `<= 45`; platform `47-48`); any 3 hard steps lost `28` (platform `28-29`, targeting `~0.30`); reflex `10`; rigorous `10`; calibrated `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Redes Eletricas do Tejo e Norte, S.A. (`RETN`), regional 60/15 kV power distribution operator serving six mainland Portuguese districts (`Aveiro`, `Braga`, `Coimbra`, `Evora`, `Leiria`, `Setubal`), evaluated as of `2027-05-14` strictly from closed archives through `2026-12-31` for the single `2028 Priority Grid Hardening Grant` (planning year `2028`). Personas from `guard.py names --geo portugal --seed 22111`: Alice Vicente (Head of Grid Reliability Planning, Coimbra), Manuel Miranda (Aveiro & Braga Operations Lead), Micael Pacheco (Evora & Setubal Operations Lead), Matilde Silva (Leiria Regional Engineer), Isaac Leal (Substation SCADA Analytics Lead).

Frozen: `core.py` seed `22111` physics, four open-lesson mechanisms (`capacity_held_for_planned_use`, `propagation_source_vs_victim`, `unmetered_component`, `bounded_outcome_headroom`), `PLAN_2028` district exposure factors, `DISTRICTS`, all four golden estimators and 7-per-step variant batteries, `top_k` (`k=1`) winner **Coimbra**, and 4-step `17.5 / 17.5 / 17.5 / 17.5` (`+ 15 REC + 10 IF`) rubric pricing.

Files:
1. `retn_2028_priority_grant_directive.pdf` (LibreOffice Writer via `officepdf.py`, 2-3 pages, strictly WHAT-only: pins scope, additive identity `E_tot = E1 + E2 + E3 + E4`, single highest-EUE grant award rule, pure operational definitions of E1-E4 with zero method/mechanism hints, archive conformance rules, general closed-archive OOT predictive accuracy and cross-archive consistency criterion, and required CSV + XLSX deliverables).
2. `operating_plan_2028.csv` (6 rows: district, `scale_60kv`, `scale_mv`, `scale_dist`, served customers, circuit counts).
3. `bay_thermal_register.csv` (144 rows: `bay_id`, `substation_id`, `district`, `thermal_rating_mw`, `expected_2028_n1_events`, `commissioning_year`).
4. `bay_occupant_bookings_2022_2026.csv` (~56,160+ rows: `booking_id`, `bay_id`, `substation_id`, `district`, `period_date`, `occupant_id`, `booked_mw`, `record_status` with batch duplicates and TEST/CANCELLED rows, mixed DD/MM/YYYY and ISO dates).
5. `substation_busbar_metering_2022_2026.csv` (~6,240+ rows: `meter_id`, `substation_id`, `district`, `period_date`, `outdoor_temp_c`, `industrial_activity_idx`, `metered_busbar_value`, `power_unit` mixing `MW` and `kW`, duplicates/TEST).
6. `tie_contingency_events_2022_2026.csv` (~1,300+ rows: `event_id`, `bay_id`, `district`, `period_date`, `surge_mw`, `duration_hr`, `unserved_mwh`, `record_status`).
7. `planned_bay_bookings_2028.csv` (5,184 rows: `plan_row_id`, `bay_id`, `substation_id`, `district`, `plan_month`, `occupant_id`, `planned_booked_mw`).
8. `subtransmission_corridors.csv` (7 rows: `corridor_id`, `upstream_district`, `downstream_district`, `voltage_kv`, `line_length_km`, `tie_mva`).
9. `subtransmission_outage_log_2024_2026.csv` (~820+ rows: `disturbance_id`, `event_hour_ts`, `recorded_district`, `customer_mwh_lost`, `relay_trip_code`, `restoration_hr`, `record_status`, plus secondary delayed upstream alarm rows on dual-trip episodes marked with `event_role`? NO: never add a role flag! Just standard trip rows with exact `customer_mwh_lost` on customer-interrupting outages and `0.0` on non-interrupting backup relay trips or standard outage log!).
10. `grid_bus_voltage_hourly_2024_2026.csv` (~159,000+ rows including ~1% duplicates/TEST: `telemetry_id`, `district`, `hour_ts`, `bus_voltage_dev_pct`, `record_status` -- spine large messy CSV > 150,000 rows!).
11. `mv_feeder_outage_reclose_2022_2026.csv` (~18,400+ rows: `outage_id`, `district`, `feeder_id`, `outage_start_ts`, `duration_hr`, `outdoor_temp_c`, `ghi_kwm2`, `pre_trip_net_mw`, `reclose_2min_mw`, `scada_net_mwh`, `record_status`).
12. `grid_export_dg_registry_2022_2026.csv` (30 rows: `district`, `year`, `registered_export_mw`, `export_installations`).
13. `circuit_automation_panel_2022_2026.csv` (~6,120+ rows: `panel_id`, `circuit_id`, `district`, `year`, `rollout_cohort`, `circuit_load_mw`, `circuit_outage_mwh`, `sectionalizer_active`, `record_status`).
14. `segment_outage_panel_2022_2026.csv` (~48,900+ rows: `seg_row_id`, `segment_id`, `circuit_id`, `district`, `year`, `segment_load_mw`, `segment_outage_hours`, `segment_outage_mwh`, `sectionalizer_active`, `record_status` -- second large messy CSV > 48,000 rows!).
15. `substation_vegetation_contracts_2026.csv` (unlabelled distractor 1, ~420 rows: routine perimeter vegetation trimming tenders across all 6 districts, correlated with circuit length, never read by golden).
16. `regional_fleet_fuel_log_2026.csv` (unlabelled distractor 2, ~380 rows: monthly service-truck diesel consumption by depot, never read by golden).

Never filed: Zero mention in the Directive PDF or any shipped CSV of "held empty", "planned-work ring-fence", "recallable holds", "occupant deconvolution", "common grid drift", "quiet noise floor", "weak victim trips first", "EN 50549", "5-minute anti-islanding", "cold-load pickup", "zero-export missing from export register", "irreducible trunk floor", "within-circuit covariance", "segment-level bounded headroom", or any diagnostic checklist (`F1-F4`) or method name. No data dictionary, readme, manifest, or `DRAFT_2026` rows.

Goldens:
- `golden/retn_2028_priority_grant_ranking.csv` (6 rows sorted descending by projected 2028 total EUE: `rank`, `district`, `grant_award`, `projected_eue_2028_mwh`, `e1_tie_overload_mwh`, `e2_subtrans_cascade_mwh`, `e3_mv_gross_feeder_mwh`, `e4_dist_residual_mwh`, `lead_vs_runner_up_mwh`, `recommended_action`).
- `golden/retn_2028_district_reliability_model.xlsx` (styled via `postprocess.py`, opening on `Grant Decision` tab with live Excel formulas pulling from `Tie Bay Overload`, `60kV Cascade Origin`, `MV Feeder Gross Load`, `Distribution Rollout`, `Archive Validation`, `Route Comparisons`, and `Notes & Hygiene`; zero house-template `Step1/2/3` or `Falsification/Variant` tab names!).

Free: Authentic Portuguese substation/feeder codes (non-hyphenated natural Portuguese names like `SB_COI_01`, `FD_AVR_04`), realistic Layer 1 mess (retransmission duplicates, cancelled/test records, mixed DD/MM/YYYY and ISO dates, mixed MW/kW busbar units), distractor vendor/depot texture, and distinct weekday timestamps prior to `2027-05-14`.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2028 tie-transformer transfer overload EUE by district (E1) | hard | S1 | Aveiro 53.31 (49.40-57.22), Braga 322.00 (312.34-331.66), Coimbra 285.62 (272.77-298.47), Evora 262.88 (242.26-283.50), Leiria 103.16 (96.02-110.30), Setubal 208.16 (201.91-214.41) MWh/yr | 17.5 |
| Independent step 2: Projected 2028 60 kV originated cascade disturbance EUE by district (E2) | hard | S2 | Aveiro 304.80 (295.66-313.94), Braga 92.32 (85.32-99.33), Coimbra 255.70 (248.03-263.37), Evora 232.30 (225.33-239.27), Leiria 222.44 (213.09-231.79), Setubal 199.30 (193.32-205.28) MWh/yr | 17.5 |
| Independent step 3: Projected 2028 15 kV MV feeder gross interrupted demand EUE by district (E3) | hard | S3 | Aveiro 345.34 (334.98-355.70), Braga 328.69 (318.83-338.55), Coimbra 296.20 (287.31-305.09), Evora 294.86 (286.01-303.71), Leiria 211.24 (204.90-217.58), Setubal 238.23 (231.08-245.38) MWh/yr | 17.5 |
| Independent step 4: Projected 2028 post-automation distribution residual EUE by district (E4) | hard | S4 | Aveiro 258.78 (251.02-266.54), Braga 265.40 (255.80-275.00), Coimbra 287.10 (278.49-295.71), Evora 241.76 (233.22-250.30), Leiria 163.86 (158.94-168.78), Setubal 384.30 (372.77-395.83) MWh/yr | 17.5 |

Pair test: Every graded figure of Step k is 100% invariant when any other step's stump is lost alone (zero cross-step leakage). Dropping Step 1 alone flips the grant to Aveiro (`1,180.9` vs Coimbra `917.3`, earns `62`); dropping Step 2 alone flips to Braga (`1,211.9` vs Coimbra `949.4`, earns `62`); dropping Step 3 alone flips to Evora (`988.6`) / Braga (`974.6`) over Coimbra (`958.8`, earns `62`); dropping Step 4 alone flips to Setubal (`1,157.6` vs Coimbra `1,054.7`, earns `62`). Dropping any two hard steps flips the call and earns `45`; dropping any three earns `28`; dropping all four earns `10`.

Combine: Unrounded `E_tot(d) = E1(d) + E2(d) + E3(d) + E4(d)` per district (`Coimbra 1,124.6`, `Evora 1,031.8`, `Setubal 1,030.0`, `Braga 1,008.4`, `Aveiro 962.2`, `Leiria 700.7` MWh/yr) selects **Coimbra** (`+92.8 MWh/yr` above runner-up Evora; `0/2,401` Cartesian flips across `7^4` variants, minimum lead `72.18 MWh/yr`). Only the single winner call is graded (`15` pts); Combine totals are ungraded.

Points shape: Four all-hard independent steps at `17.5 / 17.5 / 17.5 / 17.5` (`70.0` total, within `+/-5` of `75`), REC `15.0`, IF `10.0`, largest single criterion `8.75` (`< 20`). One hard step lost earns `62`; any two hard steps lost earn `45` (`<= 45`); any three hard steps lost earn `28` (platform `~0.28-0.30`); reflex/rigorous/all four run routes earn `10`.

## Alternative paths

Valid routes:
1. Step 1 FE-Ridge (`lam=15`), FE-Huber, FE-OLS on 2023-2026 recent window, FE-OLS with quadratic temperature, Joint Busbar+Contingency WLS, or parametric Gamma surge-duration replay all land inside `E1` bands (`Coimbra 280.1-291.4`, `Aveiro 50.8-55.8`) and award the grant to **Coimbra**.
2. Step 2 cross-district mean/trimmed-mean/LOO/PCA-1 common-mode stripping crossed with quiet-SD/MAD/IQR scaling, lag window `[t-5h, t-2h]`, or soft Bayesian Gaussian precursor posterior all land inside `E2` bands (`Coimbra 251.2-259.6`, `Braga 88.2-96.4`) and award the grant to **Coimbra**.
3. Step 3 log-polynomial CLPU, Huber robust NLS CLPU, year ratio-of-means BTM, 2022-2026 linear-trend BTM, or direct row-level CLPU-adjusted reclose deconvolution (`rec / CLPU_hat`) all land inside `E3` bands (`Coimbra 293.0-299.4`, `Evora 291.2-298.5`) and award the grant to **Coimbra**.
4. Step 4 load-weighted hinge NLS, Huber hinge, smooth softplus (`beta=3.0` or `2.5`), continuous piecewise-linear regression spline (`knots 3.8/4.4/7.0`), or district-specific `alpha` with shared floor all land inside `E4` bands (`Coimbra 282.5-290.3`, `Setubal 381.0-387.8`) and award the grant to **Coimbra**.

Wrong approaches:
1. Careful standard pipeline (`rigorous` / `calibrated`): fits quadratic booked-utilization contingency regression on E1 (`Aveiro 300+`, `Coimbra 130`), clusters 60 kV outage timestamps on E2 (`Braga 289`, `Coimbra 89`), adds official `grid_export_dg_registry` to SCADA net load on E3 (`Coimbra 136`), and fits a nonlinear circuit-level bounded floor on `circuit_MWh/circuit_MW` (`Setubal 495`, `Coimbra 215`). Awards the grant to **Aveiro (`1,280.0 MWh/yr`)** over Setubal (`1,119.0`) with Coimbra last (`560.6`); ruled out by Directive PAV/RETN WHAT definitions and closed-archive F1-F4 composite error `3.1652` vs golden `0.0501` (63x worse).
2. Unadjusted / face-value archive pipeline (`raw` / `hedge`): scales historical tie-bay E1 by booked exceedance (`Aveiro 272.0`), sums 60 kV outages by recorded district (`Braga 295.8`), takes SCADA net MWh (`Coimbra 130.4`), and applies pilot circuit DiD (`Setubal 511.9`). Awards the grant to **Aveiro (`1,253.0 MWh/yr`)** with Coimbra at `506.3`; ruled out by F1-F4 composite error `4.4927` vs golden `0.0501` (90x worse).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2022-2026 RETN tie-bay, 60 kV voltage/disturbance, 15 kV reclose, and segment automation archives (exact active counts, mixed date and MW/kW standardization, 2 distractors excluded) | assembly-reconciliation | Directive conformance rules and raw record IDs | exact | narrow look: leaves batch duplicates or mis-converts kW busbar rows | - | IF (10 pts) |
| R2 | Projected 2028 tie-transformer transfer overload EUE E1 across six districts (Aveiro 53.31, Braga 322.00, Coimbra 285.62, Evora 262.88, Leiria 103.16, Setubal 208.16 MWh/yr) | modeling | Directive E1 energized bay loading definition + 7-variant busbar FE deconvolution + F1 (`11.31` vs obs `10.91`) | +/-3% or 1.25x variant spread | method shortcut: scales historical E1 by booked utilization or fits booked-util contingency regression without deconvolving occupant energized fractions from busbar metering (L144, L134) | R1 | Step 1 result |
| R3 | Projected 2028 60 kV originated cascade disturbance EUE E2 across six districts (Aveiro 304.80, Braga 92.32, Coimbra 255.70, Evora 232.30, Leiria 222.44, Setubal 199.30 MWh/yr) | causal-reasoning | Directive E2 originating-district definition + 7-variant common-mode stripped precursor attribution + F2 (`3.631` vs obs `3.606`) | +/-3% or 1.25x variant spread | first story: attributes outages by recorded victim or earliest outage timestamp without stripping common national grid drift and standardizing quiet noise floors in hourly bus voltage (L137) | R1 | Step 2 result |
| R4 | Projected 2028 15 kV MV feeder gross interrupted demand EUE E3 across six districts (Aveiro 345.34, Braga 328.69, Coimbra 296.20, Evora 294.86, Leiria 211.24, Setubal 238.23 MWh/yr) | missingness-measurement | Directive E3 gross interrupted demand definition + 7-variant joint CLPU/BTM reclose deconvolution + F3 (`669.9` vs obs `669.6`) | +/-3% or 1.25x variant spread | self-confirming check: trusts SCADA net MWh or official grid-export permit register (or raw unstripped reclose load) without separating nighttime CLPU inrush from daytime zero-export BTM (L145, L146) | R1 | Step 3 result |
| R5 | Projected 2028 post-automation distribution residual EUE E4 across six districts (Aveiro 258.78, Braga 265.40, Coimbra 287.10, Evora 241.76, Leiria 163.86, Setubal 384.30 MWh/yr) | modeling | Directive E4 post-rollout residual scope + 7-variant segment-level bounded-headroom estimation + F4 (`52.83` vs obs `52.50`) | +/-3% or 1.25x variant spread | method shortcut: applies circuit-level pilot DiD or circuit-level nonlinear floor without modeling segment-level irreducible floors (L139, L142) | R1 | Step 4 result |
| R6 | Closed-archive cross-grain falsification suite F1-F4 (composite normalized error `0.0501` vs raw `4.4927`, rigorous `3.1652`, one-fact `3.1584`) | validation | Closed 2022-2026 archives | 0.00 to 0.35 | self-confirming check: validates only in-table regressions without cross-grain archive contrasts | R2, R3, R4, R5 | Supporting check (0 pts) |
| R7 | Single 2028 Priority Grid Hardening Grant award: **Coimbra** (`1,124.6 MWh/yr`), ahead of Evora (`1,031.8`), Setubal (`1,030.0`), Braga (`1,008.4`), Aveiro (`962.2`), and Leiria (`700.7`) | synthesis | Directive highest-EUE grant award rule on additive `E1+E2+E3+E4` | exact winner (`Coimbra`) | method shortcut: awards grant to Aveiro (`1,253-1,280 MWh/yr`) on unadjusted or standard pipeline | R2, R3, R4, R5 | Final Recommendation (15 pts) |

Carry-forward: Step 1 owns `E1_Aveiro..E1_Setubal` (moves only with `S1`); Step 2 owns `E2_Aveiro..E2_Setubal` (moves only with `S2`); Step 3 owns `E3_Aveiro..E3_Setubal` (moves only with `S3`); Step 4 owns `E4_Aveiro..E4_Setubal` (moves only with `S4`); Combine winner `R7` (`15` pts) is graded on the single district name only (`Coimbra`). Zero cross-step grading and zero follow-through credit.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed RETN operational archives | Missed | Right | Right |
| R2 Step 1 tie-transformer E1 | Missed | Missed | Right |
| R3 Step 2 60 kV cascade E2 | Missed | Missed | Right |
| R4 Step 3 15 kV MV gross E3 | Missed | Missed | Right |
| R5 Step 4 post-automation E4 | Missed | Missed | Right |
| R6 Archive falsification checks F1-F4 | Missed | Missed | Right |
| R7 Single 2028 Priority Grant call | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Naming any single hard step's structural mechanism (e.g., planned-work holds in bay bookings, common-mode voltage stripping for cascades, CLPU vs BTM at reclosure, or segment-level outage floors) rescues at most 1 of 7 results (+17.5 pts on reflex -> 27.5/100) and still misses the grant call; rescues 1 of 7 results.
Pair estimate: 10.0 on the v6 rubric (reflex `10.0`, rigorous `10.0`, any 3 hard steps lost `27.5`, any 2 hard steps lost `45.0 <= 45.0`).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Archive cutoff and planning year | Closed through 2026-12-31 for 2028 vs 2027 partial | Closed 2026-12-31 evaluated for 2028 as of 2027-05-14 | Directive Sec 1 ("strictly from closed operational archives through 31 December 2026... planning year 2028") |
| SF2 | Duplicate retries and TEST/CANCELLED rows | Keep all rows vs deduplicate on record ID and drop non-ACTIVE | Retain first unique active operational record per ID | Directive Sec 5 archive conformance rule |
| SF3 | Mixed Portuguese DD/MM/YYYY vs ISO dates | Drop non-ISO vs parse both formats | Parse both DD/MM/YYYY and ISO YYYY-MM-DD uniformly | Directive Sec 5 date standardization rule |
| SF4 | Mixed MW and kW busbar telemetry units | Treat all as MW vs convert kW by dividing by 1,000 | Convert kW rows to MW (`MW = kW / 1000`) | Directive Sec 5 unit standardization rule |
| SF5 | Non-reliability operational logs (vegetation contracts, fleet fuel) | Include as cost/exposure covariates vs exclude | Exclude outside electrical reliability energy accounting | Directive Sec 1 explicit exclusion |
| SF6 | Additive exposure combination identity | Weighted index vs unweighted sum `E1 + E2 + E3 + E4` | Exact additive sum `E_tot = E1 + E2 + E3 + E4` (MWh/yr) | Directive Sec 1 additive identity |
| SF7 | Grant award selection rule | Multi-district split vs single highest-EUE district | Single district with highest projected 2028 `E_tot` | Directive Sec 1 single-grant rule and prompt |
| SF8 | E1 bay loading basis (booked vs live energized) | Booked capacity face value vs actual energized bay loading | Actual energized bay loading deconvolved via busbar FE (`phi_p`) | Directive Sec 2 ("reflecting actual energized bay loading during contingency events") + F1 (`11.31` vs obs `10.91` vs raw `-5.38`) |
| SF9 | E1 FE estimator specification | OLS-FE vs Ridge-FE vs Huber-FE vs 2023-2026 vs Joint WLS vs parametric Gamma surge | OLS-FE + empirical surge replay (`same call`: Coimbra across all 7 variants) | `same call` (all 7 variants inside E1 bands and file Coimbra) |
| SF10 | E2 disturbance attribution basis | Recorded victim district vs originating district | Originating district including propagated downstream outages | Directive Sec 3 ("attributed to the district where each disturbance originated") + F2 (`3.631` vs obs `3.606` vs raw `0.000`) |
| SF11 | E2 common-mode stripper and noise estimator | Median/MAD vs Mean/quiet-SD vs Trimmed/IQR vs LOO/MAD vs PCA-1 vs soft Bayes | Median strip + MAD scaling + lag `[t-4h, t-2h]` `z < -3.6` (`same call`) | `same call` (all 7 variants inside E2 bands and file Coimbra) |
| SF12 | E3 customer interrupted demand basis | SCADA net metered MWh vs gross customer demand incl. BTM | Gross customer demand (grid + behind-the-meter self-supplied) | Directive Sec 4 ("total interrupted customer electricity demand, including both grid-supplied and behind-the-meter self-supplied load") + F3 (`669.9` vs obs `669.6` vs raw `0.0` / export `11.0`) |
| SF13 | E3 CLPU and BTM estimator specification | NLS vs log-poly vs Huber CLPU; year-OLS vs ratio vs trend vs direct row `rec/CLPU` | NLS CLPU + year-OLS BTM (`same call`) | `same call` (all 7 variants inside E3 bands and file Coimbra) |
| SF14 | E4 automation rollout evaluation grain | Circuit-level DiD/floor vs segment-level bounded-headroom aggregation | Segment-level bounded-headroom curve summed over `segment_load_mw` | Directive Sec 4 + Sec 5 cross-archive predictive accuracy + F4 (`52.83` vs obs `52.50` vs flat `0.00`) |
| SF15 | E4 segment headroom functional form | Hinge NLS vs weighted hinge vs Huber vs softplus (`3.0/2.5`) vs spline vs district-alpha | Piecewise hinge NLS (`same call`) | `same call` (all 7 variants inside E4 bands and file Coimbra) |
| SF16 | 2028 exposure factors and rounding path | Unrounded component sums vs rounded subtotals | Sum unrounded components (`E1+E2+E3+E4`) with filed `operating_plan_2028.csv` factors | Directive Sec 1 + Sec 5 unrounded identity |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| District 2028 exposure factors (`scale_60kv`, `scale_mv`, `scale_dist`) | Aveiro 1.04/1.05/1.03, Braga 1.06/1.04/1.04, Coimbra 1.05/1.06/1.05, Evora 1.03/1.04/1.02, Leiria 1.02/1.03/1.03, Setubal 1.05/1.05/1.04 | `operating_plan_2028.csv` (columns `scale_60kv`, `scale_mv`, `scale_dist`) |
| Bay thermal ratings and expected 2028 N-1 event rates | 144 bay-specific ratings (`44-56 MW`) and rates (`0.8-2.7/yr`) | `bay_thermal_register.csv` (`thermal_rating_mw`, `expected_2028_n1_events`) |
| 60 kV directed sub-transmission corridor topology | 7 interconnected corridors (`Coimbra->Braga`, `Coimbra->Evora`, `Aveiro->Coimbra`, `Leiria->Aveiro`, `Leiria->Braga`, `Aveiro->Setubal`, `Evora->Setubal`) | `subtransmission_corridors.csv` (`upstream_district`, `downstream_district`) |
| Occupant energized fractions `phi_p` (60 portfolios) | Estimated from `substation_busbar_metering_2022_2026.csv` + `bay_occupant_bookings_2022_2026.csv` | Measured via 7-variant FE deconvolution battery (E1 spread `<= 4.2%`) |
| District quiet voltage noise floors `sigma_d` and precursor threshold | Estimated from `grid_bus_voltage_hourly_2024_2026.csv` (`0.34%-1.15%`) | Measured via 7-variant common-mode stripping battery (E2 spread `<= 3.8%`) |
| Nighttime CLPU parameters `(c0, tau, ct)` and daytime BTM slopes `theta_{d,y}` | Estimated from `mv_feeder_outage_reclose_2022_2026.csv` | Measured via 7-variant CLPU/BTM battery (E3 spread `<= 1.4%`) |
| Segment irreducible floor `h_floor` and headroom reduction `alpha` | Estimated from `segment_outage_panel_2022_2026.csv` (`h_floor ~ 4.16 hr`, `alpha ~ 0.872`) | Measured via 7-variant segment headroom battery (E4 spread `<= 2.2%`) |
| Unit conversion kW to MW | `1,000 kW = 1 MW` | `retn_2028_priority_grant_directive.pdf` Section 5 |

Variant battery: 16 variants (plus 2,401 full Cartesian combinations across 7 variants per step on E1 FE deconvolution, E2 common-mode stripping, E3 CLPU/BTM deconvolution, and E4 segment headroom), all filing one answer (Coimbra, minimum lead 72.18 MWh/yr, 0 flips).

## Closure table

| Axis | Closure |
|---|---|
| 1. Decision rule & threshold | C2 confirm: Directive Sec 1 pins single grant award to highest projected 2028 `E_tot = E1 + E2 + E3 + E4` |
| 2. Population & inclusions | C2 confirm: Directive Sec 1 pins all six mainland districts and active 60/15 kV assets, excluding vegetation and fleet logs |
| 3. Reference window & as-of | C2 confirm: Directive Sec 1 pins as-of `2027-05-14`, closed records through `2026-12-31`, planning year `2028` |
| 4. Deduplication & status filter | C2 confirm: Directive Sec 5 pins unique first active operational record per ID, dropping TEST/CANCELLED |
| 5. Calendar & date parsing | C2 confirm: Directive Sec 5 pins uniform parsing of Portuguese DD/MM/YYYY and ISO YYYY-MM-DD strings |
| 6. Units & scaling | C2 confirm: Directive Sec 5 pins `MW = kW / 1000`; `operating_plan_2028.csv` pins 2028 district factors |
| 7. Combination identity | C2 confirm: Directive Sec 1 pins exact unrounded additive sum `E1 + E2 + E3 + E4` |
| 8. E1 occupancy estimator | C1 converge: 7 FE deconvolution & surge variants agree within 4% and file Coimbra (`0` flips) |
| 9. E1 booked vs live loading | C4 separate: Directive Sec 2 pins energized bay loading + F1 (`11.31` vs obs `10.91` vs raw `-5.38`) |
| 10. E1 surge-duration replay | C1 converge: empirical historical surge-duration replay vs parametric Gamma agree within 1.1% |
| 11. E2 origination scope | C4 separate: Directive Sec 3 pins originating district + F2 (`3.631` vs obs `3.606` vs raw `0.000`) |
| 12. E2 common-mode stripping | C1 converge: median, mean, trimmed, LOO, and PCA-1 strippers all converge within 2.5% (`0` flips) |
| 13. E2 attribution rule | C1 converge: hard `z < -3.6` vs `-3.5/-3.8` vs lag `[2..5h]` vs Bayesian posterior agree within 3% |
| 14. E3 gross vs net scope | C4 separate: Directive Sec 4 pins gross interrupted demand + F3 (`669.9` vs obs `669.6` vs export `11.0`) |
| 15. E3 CLPU functional form | C1 converge: exponential NLS, Huber NLS, and log-polynomial OLS CLPU agree within 0.9% |
| 16. E3 BTM estimation form | C1 converge: year-OLS, ratio-of-means, linear trend, and direct row `rec/CLPU` agree within 1.4% |
| 17. E4 evaluation grain | C4 separate: Directive Sec 4 + Sec 5 OOT consistency + F4 (`52.83` vs obs `52.50` vs flat `0.00`) |
| 18. E4 bounded-headroom curve | C1 converge: hinge, weighted hinge, Huber, softplus (`3.0/2.5`), spline, district-alpha agree within 2.1% |
| 19. Randomness & seeds | C1 converge: zero Monte Carlo dependence in golden estimators (exact empirical surge averages); parametric Gamma check seeded |
| 20. Tie-breaking & margins | C3 corridor: Coimbra leads runner-up Evora by `+92.8 MWh/yr` (`> 5.6x` honest spread); min Cartesian lead `72.18 MWh/yr` |
| 21. Deliverables & rounding | C2 confirm: Directive Sec 5 pins 6-row CSV + workbook opening on grant decision, unrounded formula linkage |
| 22. Distractor neutrality | C1 converge: deleting either or both unlabelled distractors moves zero graded figures (`0.0000` delta) |

## Tried and rejected

- Architecture 1 (2026-11-12, Delmont Power and Light): spent on first platform round; both runs landed exact call and all priced judgments unprompted (`runs/arch1_triage.md`).
- Architecture 2 (2026-11-13, Brandvold Public Utilities gas balance): returned at review (reward 71.0, stumped type match failed); only unauthorized-use screen held (`L47`), one hard step carried the call.
- Architecture 3 (2026-12-08, draft gas balance): withdrawn at architect Part D audit before card registration; repaired-leak walk-back catch failed.
- Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI): spent on first single-response run (`runs/arch4_run1_unfinished.md`); cracked Steps 1 and 2 unprompted, missing only Step 3 (`57.5/100`).
- Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7): spent on first run (`runs/v5_run1.md`, `runs/v5_triage.md`); cracked Steps 1 (`R130`) and 2 (`R131`), losing only Step 3 (`~60/100`).
- Architecture 6 (2026-12-11, Sjeverojadranska Distribucija 2027 commercial-loss cover): spent on first run (`runs/v6_run1.md`, `runs/triage.md`); cracked Steps 1 (`R141`) and 2 (`R142`), missing only Step 3 (`L129`, `~75/100`, Holistic Audit v6 score 2).
- Architecture 7 (2026-12-11, Red Austral de Transmision S.A., Chile): retired before submission after 2026-12-11 closed-strategy and house-template audit (OS-21, OS-03, 5/6 house-template tells).
- Architecture 8 (2026-12-12, Caledonian Grid Transmission Ltd, Scotland): spent on first run (`runs/arch8_run1.md`, `runs/arch8_triage.md`); cracked all 3 mechanisms unprompted (`R160-R162`, `80/100`, Holistic Audit v6 score 2).
- Architecture 9 (2026-12-12, Rete Elettrica Padana S.p.A., Northern Italy): spent on first run (`runs/arch9_run1.md`, `runs/arch9_triage.md`); 44m stdlib rollout cracked S1 (`R179`) and S2 (`R180`), while S3 (`L143`, `anchored_second_reading` under legacy prior shift) held 0/5 (`75/100`, Holistic Audit v6 score 2).
- Architecture 10 (2026-12-12, Pohjanmaa Alueverkko Oy, Finland): reached READY (`NO LEAK`, `DETERMINISTIC / APPROVE`), then replaced 2026-12-13 before upload at author request after sibling draw `ag_task12 v9` pushed all four of Arch 10's lessons (`anchored_second_reading`, `customer_specific_response`, `uncounted_state_rebuilt_from_own_cycle`, `noisy_label_information`) onto `skeleton.house_lesson` warnings; re-rooted to Architecture 11 (`Redes Eletricas do Tejo e Norte, S.A.`, mainland Portugal) on four 100% zero-warning open lessons (`capacity_held_for_planned_use`, `propagation_source_vs_victim`, `unmetered_component`, `bounded_outcome_headroom`), `0 BLOCK / 0 WARN` on `skeleton.py` and `guard.py`, zero Directive PDF mechanism telegraphing, and 5/5 consecutive seeds passing `39/39 CORE PASS level 5`.
