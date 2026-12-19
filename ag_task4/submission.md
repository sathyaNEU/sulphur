## Final Recommendation

Adopt the following binding 2027-2030 Corridor Mobility Hub capital build sequence for the Nordwestschweizer Agglomerationsprogramm (maximizing discounted Program NPV at **CHF 698.4 million** under Resolution NVRD-RES-2026-11):

- **Phase 1 (2027-2028):** Build **Birstal** (Public BCR **2.661**, net public capex **CHF 202.8 million**, NPV **CHF 336.9 million**) and **Rheinfelden** (Public BCR **1.953**, net public capex **CHF 213.4 million**, NPV **CHF 203.4 million**). Combined Phase-1 net public capital outlay is **CHF 416.2 million** against the binding **CHF 432.0 million** Phase-1 ceiling (**96.3%** utilization, **CHF 15.8 million** headroom; adding any third viable corridor would breach the cap at **CHF 556.5 million** or higher).
- **Phase 2 (2029-2030):** Build **Laufental** (Public BCR **1.638**, net public capex **CHF 150.7 million**, undiscounted NPV **CHF 96.2 million**) and **Wiesental** (Public BCR **1.510**, net public capex **CHF 140.3 million**, undiscounted NPV **CHF 71.6 million**). Combined Phase-2 net public capital outlay is **CHF 291.1 million** against the **CHF 432.0 million** ceiling (**67.4%** utilization; discounted Phase-2 NPV **CHF 158.1 million** at the **0.94260** two-year deferral factor).
- **Defer (Post-2030):** Defer **Ergolz** (Public BCR **0.167** < 1.35 viability floor, net public capex **CHF 99.3 million**) and **Leimental** (Public BCR **0.180** < 1.35 viability floor, net public capex **CHF 104.1 million**).

Four corridors clear the federal ARE **1.35** BCR hurdle with combined net public capex of **CHF 707.3 million**, strictly exceeding the **CHF 432.0 million** Phase-1 ceiling and forcing a genuine two-phase capital-sequencing trade-off. Placing **Birstal** and **Rheinfelden** in Phase 1 captures **CHF 540.3 million** of immediate NPV while deferring **Laufental** and **Wiesental** by two years preserves **CHF 158.1 million**, delivering total discounted Program NPV of **CHF 698.4 million**.

Supporting deliverables: `basel_corridor_phasing_dashboard.html` (executive spatial phasing dashboard) and `basel_corridor_appraisal_schedule.xlsx` (live formula-driven appraisal workbook).

## Supplementary Questions

1. **Reconciled 2026 Morning-Peak Central Basel Core Commuter Origins (Step 1):**
   - **Rheinfelden** morning-peak Central Basel Core commuter volume: **9,441 trips/day** (acceptable band: **9,100 to 9,724 trips/day**).
   - **Ergolz** morning-peak Central Basel Core commuter volume: **4,029 trips/day** (acceptable band: **3,639 to 4,414 trips/day**).
   - **Leimental** morning-peak Central Basel Core commuter volume: **4,295 trips/day** (acceptable band: **4,167 to 4,492 trips/day**).
   - *(Supporting corridor volumes closing all six Rhine/Birs screenlines to 0.0% MAPE: Birstal 9,422, Laufental 5,310, Wiesental 4,592 trips/day.)*

2. **Realized Scheduled Morning-Peak Door-to-Door Travel-Time Savings (Step 2):**
   - **Birstal** mean door-to-door commuter travel-time saving: **13.62 min/trip** (acceptable band: **13.21 to 14.71 min/trip**).
   - **Rheinfelden** mean door-to-door commuter travel-time saving: **13.32 min/trip** (acceptable band: **12.92 to 13.73 min/trip**).
   - **Ergolz** mean door-to-door commuter travel-time saving: **1.94 min/trip** (acceptable band: **1.88 to 2.01 min/trip**).
   - *(Supporting corridor scheduled savings validated at 0.309 min baseline audit RMSE: Laufental 10.66, Wiesental 10.43, Leimental 1.77 min/trip.)*

3. **Expected 2027-2030 Station-Area RPG Art. 5 Mehrwertabgabe Co-Financing (Step 3):**
   - **Laufental** expected station-area developer co-financing: **CHF 165.3 million** (acceptable band: **CHF 155.4 to 172.0 million**).
   - **Ergolz** expected station-area developer co-financing: **CHF 62.7 million** (acceptable band: **CHF 54.0 to 68.6 million**).
   - **Birstal** expected station-area developer co-financing: **CHF 147.2 million** (acceptable band: **CHF 139.1 to 153.0 million**).
   - *(Supporting corridor co-financing: Rheinfelden CHF 158.6 million, Wiesental CHF 91.7 million, Leimental CHF 51.9 million.)*

4. **Required Executive Deliverables:**
   - Interactive executive spatial phasing dashboard: `basel_corridor_phasing_dashboard.html`.
   - Formula-driven corridor appraisal and capital budget workbook: `basel_corridor_appraisal_schedule.xlsx`.

## Step-by-Step

### Independent step 1: 3-Way Screenline-Constrained Commuter OD Reconciliation

1. Load `federal_commuter_od_2020.csv` (72 baseline origin-destination pairs across 12 municipal origin zones `Z01-Z12` and 6 Basel employment districts `D01-D06`), `zone_resident_workers_2026.csv` (12 complete 2026 origin totals including cross-border Grenzganger gates), `zone_workplace_jobs_2026.csv` (6 workplace totals flagging `CENTRAL_CORE` vs `OUTER_RING`), `screenline_corridor_incidence.tsv` (physical 0/1 topology across the 6 Rhine/Birs/SBB screenlines), and `rhine_birs_screenline_counts_2026.csv` (45,877 vehicle crossing rows across 214 operating weekdays in 2026).
2. Clean operational APC records in `rhine_birs_screenline_counts_2026.csv`: strip 537 non-OK `TEST_RUN` / `CALIBRATION_FAULT` rows (`sensor_status != 'OK'`) and deduplicate 400 retry packets sharing an identical `vehicle_run_id`, then sum valid crossings per `(service_date, screenline_id)` and take the 214-weekday mean observed volume for each of the 6 screenlines. Harmonize umlaut vs ASCII municipality labels via canonical `origin_zone_id` (`Z01-Z12`).
3. Diagnostic check on standard 2-way `(O, D)` Furness IPF: balancing `federal_commuter_od_2020.csv` solely to 2026 origin and workplace totals closes row and column margins to 0.0% yet breaches observed 2026 Rhine/Birs screenline counts by **20.91% MAPE**, proving substantial 2020-to-2026 interior commuting reallocation toward Basel Core life-sciences hubs from Rheinfelden and Birstal and toward outer-ring Dreispitz/Pratteln sites from Ergolz and Leimental.
4. Solve 3-way Bregman/Furness KL-IPF enforcing all 12 origin totals, all 6 destination totals, and all 6 physical Rhine/Birs screenline totals simultaneously (closing all constraints to **0.0% MAPE**), and sum each corridor's two origin zones across the three Central Basel Core districts (`Grossbasel_SBB`, `St_Johann_Pharma`, `Kleinbasel_Klybeck`).

Result: Reconciled 2026 morning-peak Central Basel Core commuter volumes are **Rheinfelden 9,441**, **Ergolz 4,029**, and **Leimental 4,295 trips/day** (with Birstal 9,422, Laufental 5,310, and Wiesental 4,592 trips/day).

### Independent step 2: Time-Expanded Taktfahrplan Pulse and Pedestrian-Barrier Walkshed Routing

1. Load `basel_pedestrian_network.sqlite` (36 neighborhood catchments across 6 corridors with published catchment weights summing to 1.0 per corridor, Swiss LV95 node coordinates, and directed street/bridge/rail-overpass/planned-underpass edges), `timetable_trips_2026.csv` (42,922 scheduled stop-time rows; filter strictly to `service_calendar == 'WEEKDAY_CORE'`), `basel_corridor_engineering_dossier.docx` (corridor feeder runtime reductions, direct single-seat shares, and funded underpass scope), and `journey_time_audit_2026.csv` (194 mystery-rider runs; filter to 189 `audit_status == 'COMPLETE'` baseline timings).
2. Run shortest-path Dijkstra on `pedestrian_edges` in `basel_pedestrian_network.sqlite` for each of the 36 neighborhoods under both `EXISTING_2026` edges (baseline access, hub transfer walk, and Core egress) and `EXISTING_2026 + POST_UPGRADE_NEW` edges (upgraded station underpasses on Birstal, Rheinfelden, Laufental, and Wiesental; unchanged on Ergolz and Leimental).
3. Baseline 2026 operational verification on `journey_time_audit_2026.csv`: computing exact scheduled door-to-door baseline transfer times over the published 2026 `WEEKDAY_CORE` feeder and clock-face trunk timetables plus `EXISTING_2026` pedestrian-barrier shortest paths reproduces observed mystery-rider timings to **0.309 min RMSE**, directly refuting frequency-based `IVT + H/2` with Euclidean LV95 walk distances (**11.729 min RMSE**) and scheduled *Taktfahrplan* routing with Euclidean walks (**16.134 min RMSE**).
4. Evaluate exact time-expanded scheduled door-to-door travel-time savings across the 90 uniform 1.0-minute integer departure ticks from 07:00 through 08:29 over the 90-minute morning peak (`dep_phase` fixed on outer feeder stops per Engineering Dossier Section 3, arriving `delta_iv_min` earlier at the hub; trunk departures fixed on exact 15-minute or 10-minute clock-face pulses) weighted by each corridor's published direct-vs-transfer split and neighborhood catchment weights.

Result: Realized scheduled door-to-door commuter travel-time savings are **Birstal 13.62**, **Rheinfelden 13.32**, and **Ergolz 1.94 min/trip** (with Laufental 10.66, Wiesental 10.43, and Leimental 1.77 min/trip).

### Independent step 3: Basel Grundbuch Contiguous Block Assembly and Handelsregister SPV Holdout

1. Load `basel_grundbuch_and_permits_2016_2026.xlsx` (`Historical_Hub_Parcels`: 4,396 raw parcels; `Candidate_Hub_Parcels`: 2,622 raw parcels) and `basel_handelsregister_holdings.json` (6,902 Swiss corporate entities). Apply Resolution Section 2.3 eligibility screening (`is_heritage == 0` and `existing_bgf_sqm < 0.60 * lot_area_sqm * zoned_max_far`), yielding exactly **4,092** eligible historical 2016-2024 parcels across 4 hub zones and **2,416** eligible candidate 2027-2030 parcels across the 6 corridors.
2. Normalize Swiss UID formatting (`CHE-xxx.xxx.xxx`, stripping spaces/hyphens) and traverse `parent_uid` links recursively in `basel_handelsregister_holdings.json` to map every project SPV to its ultimate parent holding company, then compute the count of distinct ultimate-parent owners (`K_ult`) per `block_id`.
3. Historical 2016-2024 diagnostic on small parcels (`lot_area_sqm < 1,600` sqm in blocks with `>= 3` raw SPV entities): blocks consolidated under a single ultimate parent (`K_ult = 1`) redeveloped at **57.5%** vs only **5.1%** in truly fragmented multi-parent blocks (`K_ult >= 5`), an empirical gap of **0.523** confirming acute small-lot assembly holdout hidden behind SPV subsidiaries.
4. Fit the footprint-gated block-assembly logistic MLE across the 4,092 historical parcels (`log(unused_bgf / (existing_bgf + 200))`, `dist_to_hub_m / 1000`, `building_age_yr / 50`, and `sigmoid((a0 - lot_area) / 140) * log(K_ult)`), converging identically across 6 dispersed starting points (`cond(H) = 139.4` in scaled `a0 / 1000` parameter coordinates) at standalone assembly footprint inflection **`a0 = 1870.6 sqm`** and holdout elasticity **`gamma = -1.747`** (reproducing the historical SPV-vs-fragmented gap to **0.0148** absolute error).
5. Project full post-rezoning buildout redevelopment probabilities across the 2,416 eligible candidate parcels (per Resolution Section 2.3 full-cycle appropriation accounting) and multiply expected redeveloped `unused_bgf_sqm` by the statutory RPG Art. 5 levy (**CHF 320/m^2**).

Result: Expected 2027-2030 station-area RPG Art. 5 Mehrwertabgabe co-financing is **Laufental CHF 165.3 million**, **Ergolz CHF 62.7 million**, and **Birstal CHF 147.2 million** (with Rheinfelden CHF 158.6 million, Wiesental CHF 91.7 million, and Leimental CHF 51.9 million).

### Combine: Appraisal Economics and Binding Two-Phase Capital Sequencing

1. Combine the three independent steps under Resolution NVRD-RES-2026-11 (`AF_25_3pct = 17.41315`, `500` legs/yr, `CHF 36.00/hr` VOT, `K_net = K_gross - F_c`, `BCR = PV_Net / K_net`):
   - **Birstal:** Annual benefit CHF 38.5 million less CHF 7.5 million O&M -> PV_Net CHF 539.8 million; K_net = 350.0 - 147.2 = **CHF 202.8 million**; **BCR 2.661**, NPV CHF 336.9 million (Eligible).
   - **Rheinfelden:** Annual benefit CHF 37.7 million less CHF 13.8 million O&M -> PV_Net CHF 416.8 million; K_net = 372.0 - 158.6 = **CHF 213.4 million**; **BCR 1.953**, NPV CHF 203.4 million (Eligible).
   - **Laufental:** Annual benefit CHF 17.0 million less CHF 2.8 million O&M -> PV_Net CHF 246.9 million; K_net = 316.0 - 165.3 = **CHF 150.7 million**; **BCR 1.638**, NPV CHF 96.2 million (Eligible).
   - **Wiesental:** Annual benefit CHF 14.4 million less CHF 2.2 million O&M -> PV_Net CHF 211.9 million; K_net = 232.0 - 91.7 = **CHF 140.3 million**; **BCR 1.510**, NPV CHF 71.6 million (Eligible).
   - **Ergolz:** Annual benefit CHF 2.3 million less CHF 1.4 million O&M -> PV_Net CHF 16.5 million; K_net = 162.0 - 62.7 = **CHF 99.3 million**; **BCR 0.167** < 1.35 (Defer).
   - **Leimental:** Annual benefit CHF 2.3 million less CHF 1.2 million O&M -> PV_Net CHF 18.8 million; K_net = 156.0 - 51.9 = **CHF 104.1 million**; **BCR 0.180** < 1.35 (Defer).
2. Solve the exact 0-1 integer capital knapsack over the 4 eligible corridors (combined net capex CHF 707.3 million exceeding the CHF 432.0 million Phase-1 ceiling): **Phase 1 = Birstal + Rheinfelden** (CHF 416.2 million <= CHF 432.0 million; NPV CHF 540.3 million), **Phase 2 = Laufental + Wiesental** (CHF 291.1 million <= CHF 432.0 million; discounted NPV CHF 158.1 million), **Defer = Ergolz + Leimental**, achieving maximum discounted Program NPV of **CHF 698.4 million**. Out-of-scope regional archives (`basel_rhine_hydrology_2024_2026.csv` and `basel_municipal_cycling_counters_2025.xlsx`) are excluded per Resolution Section 1.

Result: Phase 1 (2027-2028) builds **Birstal** and **Rheinfelden** (CHF 416.2 million / CHF 432.0 million = 96.3% utilization), Phase 2 (2029-2030) builds **Laufental** and **Wiesental** (CHF 291.1 million), and **Ergolz** and **Leimental** are deferred past 2030 (discounted Program NPV **CHF 698.4 million**).

## Alternative Answers / Paths

### Valid Alternative Routes (All Preserving the Exact Phased Build Schedule)

1. **Step 1 — Non-Negative Weighted Chi-Square / GLS Quadratic Program (`T_ij >= 0`):** Minimizing `0.5 * sum (T_ij - T0_ij)^2 / T0_ij` subject to exact 2026 origin, destination, and 6-screenline linear constraints with non-negative flows (`T_ij >= 0`) gives Rheinfelden **9,196**, Ergolz **4,130**, and Leimental **4,439 trips/day** — all inside bands and preserving Phase 1 = Birstal & Rheinfelden, Phase 2 = Laufental & Wiesental, Defer = Ergolz & Leimental.
2. **Step 1 — Exact Convex Minimum Hellinger-Distance Balancing (`T_ij >= 0`):** Minimizing `sum (sqrt(T_ij) - sqrt(T0_ij))^2` subject to exact `(O, D, S)` conservation yields Rheinfelden **9,583**, Ergolz **3,957**, and Leimental **4,225 trips/day** — all inside bands and preserving the exact two-phase schedule.
3. **Step 2 — Finer 0.5-Minute Departure Grid Time-Expanded Routing:** Evaluating exact scheduled door-to-door *Taktfahrplan* + pedestrian-barrier routing on a 0.5-minute departure grid across 07:00-08:30 gives Birstal **13.71**, Rheinfelden **13.33**, and Ergolz **1.94 min/trip** — all inside bands and preserving the exact schedule.
4. **Step 2 — Adding a 0.20-Minute Platform Transfer Safety Buffer:** Incorporating a 0.20-minute transfer buffer at hub platforms yields Birstal **13.62**, Rheinfelden **13.32**, and Ergolz **1.94 min/trip** — all inside bands and preserving the exact schedule.
5. **Step 3 — Sharp Step-Threshold Block-Assembly Logit (`lot_area < a0`):** Replacing the smooth sigmoid footprint transition with an explicit threshold indicator `1(lot_area < 1870.6 sqm) * log(K_ult)` gives Laufental **CHF 158.3 million**, Ergolz **CHF 65.7 million**, and Birstal **CHF 141.9 million** — all inside bands and preserving the exact schedule.
6. **Step 3 — Step-Threshold Block-Assembly Probit Link:** Estimating the same ultimate-parent block-fragmentation assembly model with a Probit link yields Laufental **CHF 157.9 million**, Ergolz **CHF 64.3 million**, and Birstal **CHF 141.9 million** — all inside bands and preserving the exact schedule.

### Tempting Wrong Approaches (and What Rules Them Out)

1. **Rigorous Standard Urban-Appraisal Workflow (2-Way Furness IPF + Frequency `IVT + H/2` Euclidean Dijkstra + 10-Feature Parcel-Only Logit):** Balancing 2020 OD solely to 2026 `(O, D)` margins predicts Rheinfelden **5,924**, Ergolz **7,266**, and Leimental **7,084**; frequency `IVT + H/2` + Euclidean walk predicts Birstal **4.50**, Rheinfelden **4.20**, and Ergolz **5.40 min/trip**; and a parcel-only classifier ignoring *Handelsregister* SPV block ownership predicts Laufental **CHF 101.8 million**, Ergolz **CHF 100.3 million**, and Birstal **CHF 102.0 million**. Together this completely reverses the Phase-1 knapsack to **Ergolz & Leimental** (CHF 123.9 million) while deferring Birstal, Rheinfelden, Laufental, and Wiesental. **Ruled out directly by three baseline empirical records:** 2-way IPF violates observed 2026 Rhine/Birs screenlines by **20.91% MAPE** (vs **0.0%**), frequency `IVT + H/2` + Euclidean misses baseline 2026 mystery-rider timings by **11.729 min RMSE** (vs **0.309 min**), and the parcel-only model misses the historical multi-SPV single-parent vs fragmented redevelopment gap by **0.505** (vs **0.0148**).
2. **Partial / Single-Mechanism Shortcuts:** (a) Pro-rata scaling of 2-way IPF corridor volumes by primary screenline ratios without joint 3-way `(O, D, S)` rebalancing yields Rheinfelden **6,349**, Ergolz **6,791**, and Leimental **5,814** — ruled out because it breaks exact `(O, D)` conservation and conflates shared Rhine/Birs screenlines; (b) Running exact *Taktfahrplan* routing with straight-line Euclidean walk distances instead of `basel_pedestrian_network.sqlite` edges yields Birstal **1.08**, Rheinfelden **1.09**, and Ergolz **11.54 min/trip** — ruled out by **16.134 min RMSE** on baseline 2026 mystery-rider timings; (c) Counting raw distinct `owner_uid` per block without resolving Swiss *Handelsregister* SPV parents yields Laufental **CHF 86.5 million**, Ergolz **CHF 90.0 million**, and Birstal **CHF 92.6 million** (pushing Birstal + Rheinfelden net public capex to CHF 527.8 million > CHF 432.0 million and wrongly evicting Rheinfelden from Phase 1) — ruled out by **0.504** error on the historical multi-SPV single-parent redevelopment check.
