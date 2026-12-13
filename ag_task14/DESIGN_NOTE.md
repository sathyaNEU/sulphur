# ag_task14: Aotearoa Distributed Flex Ltd FY2028 DER Remediation Capital Allocation (v2)

## Stump core

Proved in `ag_task14/generator/core.py` (seed `142028`, confirmed 5/5 consecutive seeds `142028-142032` at `35/35 CORE PASS level 5`, `0/448` internal variant flips).

| Programme | Capex (NZD k) | Truth (NZD k) | Golden (NZD k) | Family spread | Drop S1 | Drop S2 | Drop S3 | Reflex / Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|---|---|---|
| P1_NILM_Bayes_Filter | 660 | 2,212.0 | 2,220.8 | 39.0 | 1,409.0 | 2,220.8 | 2,220.8 | 1,409.0 | 1,409.0 | S1 |
| P2_Urban_DOE_Unlock | 700 | 1,883.2 | 1,955.9 | 16.3 | 1,955.9 | -122.8 | 1,955.9 | -122.8 | 50.4 | S2 |
| P3_Res_OTA_Cadence | 680 | 1,147.7 | 1,163.5 | 27.1 | 1,163.5 | 1,163.5 | 2,278.5 | 2,278.5 | 2,278.5 | S3 |
| P4_CI_Field_Calibration | 670 | 1,709.0 | 1,700.5 | 20.8 | 1,700.5 | 1,700.5 | 1,456.8 | 1,456.8 | 1,456.8 | forced |
| P5_Rural_Static_Waiver | 660 | -509.5 | -506.4 | 64.9 | -506.4 | -8,785.2 | -506.4 | -8,785.2 | -8,095.6 | forced |

`CORE PASS level 5 ag_task14`

Unobserved part: Aotearoa Distributed Flex Ltd's true FY2028 three-year net economic value (NZD k) across five competing distributed-energy remediation programmes (`P1_NILM_Bayes_Filter`, `P2_Urban_DOE_Unlock`, `P3_Res_OTA_Cadence`, `P4_CI_Field_Calibration`, `P5_Rural_Static_Waiver`) competing for a binding NZD 1.40 million capital budget (`constrained_allocation_or_schedule` / `allocation_under_budget`; every pair costs NZD 1,320k-1,380k `<= 1,400k`, every triple `>= 1,990k > 1,400k`, selecting top 2 of 5). Three unobserved physical and statistical quantities govern the five programmes: (1) true latent curtailment status and heterogeneous misclassification rates of four unlabelled edge-AI NILM event classifiers under a `1.75x` false-dispatch clawback; (2) true physically energized occupancy share (`alpha_phys = 0.280`) of planned N-1 substation switching holds embedded inside ADMS feeder hosting-capacity registers; and (3) true opposite-signed within-cycle calibration drift exponents for residential smart inverters (concave `p = 0.40`) versus C&I revenue gateways (convex `p = 1.74`) when accelerating calibration cadence from 12 to 6 months.

Instruments: (1) `nilm_classifier_events_2025_2027.csv` (36,000 conformed unlabelled 4-model NILM candidate events; conservative `>=3/4` consensus and pairwise-agreement voting understate P1 at `3,728 MWh/yr` / `NZD 1,409k` vs golden `5,191 MWh/yr` / `NZD 2,221k`, dropping S1 to `{P2, P4}`); (2) `adms_feeder_headroom_2025_2027.csv`, `planned_switching_bookings_2025_2027.csv`, and `substation_bay_load_2025_2027.csv` (26,280 hourly observations; ADMS-only face value and N-1 booked-hold exclusion treat holds as `94-100%` physically occupied, crushing P2 to `1,040-1,352 MWh/yr` / `NZD -123k to +50k` vs golden `4,785 MWh/yr` / `NZD 1,956k`, dropping S2 to `{P1, P4}`); (3) `inverter_ota_calibration_log_2025_2027.csv` (14,400 staggered calibration checks; linear-in-age slopes overstate Residential savings at `5,331 MWh/yr` / `NZD 2,279k` vs golden `3,322 MWh/yr` / `NZD 1,163k` and understate C&I at `3,832 MWh/yr` vs `4,271 MWh/yr`, dropping S3 to `{P1, P3}`).

Referee: Three domain-native within-data structural falsification diagnostics (no file observes ground-truth NILM labels, feeder-grain energized switching occupancy, or FY2028 post-acceleration calibration drift): (1) 16-cell 4-classifier multinomial contingency TVD (`0.0057` golden Dawid-Skene vs `0.1405` equal-accuracy consensus, `chi^2 > 2,000`, plus triplet spectral ratios identifying `e_1 = 0.064` vs `0.217/0.354/0.389`); (2) substation bay physical load identity on non-hold hours (`mean |P_bay - ADMS| = 0.12 MW`) vs booked-hold slope (`alpha_phys = 0.280`, `SE = 0.003`, rejecting both `alpha = 1.0` and `alpha = 0.0` at `t > 80`); (3) early `[0.5, 3]` vs late `[9, 14]` month calibration-cycle bin relative error (`0.005` nonlinear vs `> 0.30` linear, with opposite-signed `q^2` curvature F-tests `p < 1e-100` on Residential vs C&I). Composite structural violation: golden `0.00391` vs hurried `0.558`, rigorous `0.538`, one-fact `0.521` (`> 130x` separation).

Strongest standard route: Evaluates P1 with pairwise-agreement accuracy-weighted NILM voting (`3,728 MWh/yr`, `NZD 1,409k`, L136), excludes booked N-1 switching holds as occupied on P2 (`1,352 MWh/yr`, `NZD 50k`, L141), and fits segment-stratified linear-in-age calibration drift OLS on P3 and P4 (`5,331 MWh/yr` / `NZD 2,279k` on P3, `3,832 MWh/yr` / `NZD 1,457k` on P4, L139). Funds `{P3_Res_OTA_Cadence, P4_CI_Field_Calibration}` with 0/2 overlap against golden `{P1, P2}`, scoring `10/100`.

Said out loud:
- S1: The four unlabelled edge-AI NILM event classifiers carry sharply unequal misclassification rates; recover per-classifier error rates by latent-class deconvolution and price optimal Bayes log-odds dispatch under the 1.75x false-positive clawback. Dependent steps left: 4 (conform 36,000 NZDT/NZST NILM event packets, fit Dawid-Skene or triplet spectral latent-class model, compute pattern posteriors against the 0.6364 Bayes cutoff, integrate annualized net MWh and 3-year net value).
- S2: ADMS feeder hosting-capacity logs embed planned N-1 switching holds inside allocated MW; deconvolve the physically energized hold occupancy fraction against parent substation bay metering to price both urban SCADA DOE and rural static waivers. Dependent steps left: 4 (conform ADMS headroom, switching bookings, and substation bay logs, verify non-hold bay load identity, estimate physical energized hold occupancy alpha_phys, price P2 urban DOE and P5 rural static breach exposure).
- S3: Inverter and C&I gateway calibration drift resets at each calibration and follows opposite-signed within-cycle curvature (concave early-onset Residential vs convex late-cycle C&I); integrate nonlinear segment drift curves from 12 to 6 months. Dependent steps left: 4 (conform staggered calibration inspection logs, test opposite-signed within-cycle curvature by segment, fit nonlinear power-law or nonparametric age curves, integrate cycle-average drift reduction from 12 to 6 months for P3 and P4).

Worth: S1 worth `NZD 812k` on P1 (`20.8x` family spread `39.0k`); S2 worth `NZD 2,079k` on P2 (`127.5x` family spread `16.3k`); S3 worth `NZD 1,115k` on P3 (`41.2x` family spread `27.1k`). Every step band meets or exceeds the `3%` floor (`+/-3.5%` to `+/-4.0%`).

Regimes: Three orthogonal analytical axes (S1 `what` latent classifier accuracy on events, S2 `against` administrative vs physical hold occupancy across linked grain, S3 `when` nonlinear within-cycle reset curvature over inspection age).

Sharp:
- S1: (1) Pairwise-agreement weighting and 3-of-4 consensus are standard unlabelled ensemble defaults; (2) commits to Fisher/log-odds latent-class fusion; (3) no ground-truth label file exists; (4) optimal decision rule is strictly neither M1-only nor majority vote (`M1=1 and sum(M2..M4)>=1`); (5) owns 3 graded figures in Step 1.
- S2: (1) Excluding active N-1 switching-hold windows is standard utility safety practice; (2) commits to empirical energized-occupancy deconvolution (`alpha_phys = 0.280`); (3) parent substation bay metering sits in a separate archive at bay grain; (4) `alpha = 0` over-correction flips unmonitored P5 rural waiver to #1 via hidden thermal clawbacks; (5) owns 3 graded figures in Step 2.
- S3: (1) Segment-stratified proportional linear drift `a * q` is standard metering engineering practice; (2) commits to opposite-signed concave vs convex within-cycle curves; (3) staggered inspection ages `0.1-14.5 mo` identify curvature directly; (4) pooled single-exponent nonlinearity still fails by mixing opposite signs; (5) owns 3 graded figures in Step 3.

Earns: Golden `100`; any 1 hard step lost alone `60` (call flips to `{P2, P4}`, `{P1, P4}`, or `{P1, P3}`); any 2 hard steps lost `35` (`<= 35`); any 1 stump fixed alone on reflex `35`; reflex `10`; rigorous `10`; cutoff `10`; generous `10`; hedge `10`.

## Build brief

World: Aotearoa Distributed Flex Ltd (Waikato, Canterbury, Auckland, Wellington zones, New Zealand, NZD), distributed energy resource aggregator and network flexibility settlement operator managing 24,000 residential solar/BESS inverters, 1,200 C&I DER gateways, and 6 zone-substation flexibility portfolios. As-of date `2028-03-15`.

Frozen: Seed `142028`; all parameters in `ag_task14/generator/core.py` (`BUDGET_CAP_NZDK=1400`, `CONTRACT_YEARS=3`, `TARIFF_NZD_PER_MWH=185`, `CAPEX_NZDK`, `S1_PI_TRUE=0.47`, `S1_ERR_TRUE=[0.065,0.215,0.355,0.385]`, `S1_FP_CLAWBACK=1.75`, `S2_ALPHA_TRUE=0.28`, `S2_THERMAL_CLAWBACK=3.80`, `S3_P_RES_TRUE=0.40`, `S3_P_CI_TRUE=1.75`); optimal slate `{P1_NILM_Bayes_Filter, P2_Urban_DOE_Unlock}` (`NZD 1,360k` capex, `NZD 4,177k` combined 3-year net value); all graded figures and bands.

Files:
1. `schedule_adf_flex_2028.pdf` (2-page commercial FY2028 Flexibility Remediation Capital Schedule via `officepdf.py` pinning the NZD 1.40M capital cap, 3-year contract horizon at NZD 185/MWh, the five candidate programmes and capex, the 1.75x NILM false-dispatch clawback, the urban DOE vs rural 3.80x unmonitored thermal-breach valuation equations, the 12-to-6 month calibration cadence scope and fleet counts, 8,760-hr contract convention excl. Feb 29, and `BENCH_DIAG` exclusion; zero method wording, zero file whitelist!).
2. `aotearoa_der_conformation_etl.py` (~1,150-line pure-stdlib production staging ETL pipeline reading ONLY the 5 raw messy historical extracts, using IANA `ZoneInfo("Pacific/Auckland")`, filtering `run_mode=BENCH_DIAG` and out-of-order MQTT sequence duplicates, handling unsigned 16-bit sequence rollovers and mixed `kW/MW` & `Wh/kWh` units, guarded by a 1-line sequence-window realignment call whose naive removal exits 0 silently and induces 4 distinct silent data-flow failures: excess duplicate poll-jitter rows, dropped post-rollover valid hours, cross-stream ADMS-to-Bay UTC hour misalignment, and unscaled Wh/kW rows).
3. `nilm_classifier_events_2025_2027.csv` (large messy spine, 36,000 valid half-hour 4-classifier NILM events + delayed MQTT duplicates, bench rows, and mixed Wh/kWh units).
4. `adms_feeder_headroom_2025_2027.csv` (large messy hourly ADMS hosting-capacity archive, 26,280 valid substation-hours + NZDT/NZST offset frames, sequence rollovers, and bench rows).
5. `planned_switching_bookings_2025_2027.csv` (messy N-1 planned switching-hold register with mixed kW/MW units and MQTT sequence supersession).
6. `substation_bay_load_2025_2027.csv` (large messy parent zone-substation physical bay meter telemetry, 26,280 valid hourly rows + sequence-wrapped late packets).
7. `inverter_ota_calibration_log_2025_2027.csv` (messy staggered calibration inspection log, 14,400 valid checks across Residential and C&I fleets + Wh/kWh units and bench packets).
8. `fy2028_remediation_programme_register.xlsx` (clean FY2028 programme capex, fleet counts, urban/rural curtailed hold baselines, and substation metadata via `postprocess.py`; zero draft rows, zero crosswalk!).
9. `transformer_dga_lab_samples_2027.csv` (unlabelled NZ utility distractor: periodic transformer dissolved-gas oil lab samples).
10. `lidar_vegetation_clearance_2027.csv` (unlabelled NZ utility distractor: pole-top overhead feeder LiDAR vegetation span inspections).
11. `waikato_pole_attachment_tariff_2028.xlsx` (unlabelled NZ utility distractor workbook via `postprocess.py`: third-party fibre pole-attachment consent tariff schedule).

Never filed: Never write "Dawid-Skene", "latent-class", "log-odds", "Fisher", "0.28", "72%", "paper reserve", "concave", "convex", "power-law", "0.40", "1.75", or "0.6364" in any PDF, prompt, or ETL comment; never ship a data dictionary, crosswalk, second charter PDF, or file whitelist; never include any sensitivity-grid or archive-audit tabs in the golden workbook or `Combine`.

Goldens:
- `aotearoa_fy2028_remediation_slate.csv` (clean commercial FY2028 programme valuation and budget-allocation funding table).
- `aotearoa_fy2028_der_allocation.xlsx` (domain-native formula-linked workbook via `postprocess.py` with tabs `Executive_Allocation`, `NILM_Dispatch_Valuation`, `Substation_DOE_Capacity`, `Calibration_Drift_Savings`, `Capital_Budget_Model`, `Commercial_Basis`; zero `Step1/2/3` or audit tabs!).
- `aotearoa_fy2028_remediation_pipeline.py` (clean standalone Python script invoking `aotearoa_der_conformation_etl.py` and reproducing every programme figure directly from `target/`).

Free: Realistic New Zealand substation/feeder identifiers (Waikato, Canterbury, Auckland, Wellington), technician names strictly from `world.people`, realistic distractor distributions, and crisp commercial typography.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Unlabelled edge-AI NILM Bayes dispatch recovery (P1) | hard | S1 | GridPulse-v3 error 0.064 (0.049 to 0.079), P1 net recovery 5,191 MWh/yr (5,009 to 5,372), P1 3-yr net value NZD 2,221k (2,120 to 2,322) | 25 |
| Independent step 2: Substation switching-hold physical occupancy deconvolution (P2 & P5) | hard | S2 | Energized hold occupancy alpha_phys 0.280 (0.260 to 0.300), P2 urban DOE unlock 4,785 MWh/yr (4,618 to 4,953), P2 3-yr net value NZD 1,956k (1,863 to 2,049) | 25 |
| Independent step 3: Within-cycle nonlinear inverter & C&I calibration drift savings (P3 & P4) | hard | S3 | Residential savings 3,322 MWh/yr (3,189 to 3,454), C&I savings 4,271 MWh/yr (4,100 to 4,442), P3 3-yr net value NZD 1,163k (1,090 to 1,237) | 25 |

Pair test: Every step reads disjoint historical archives and prices distinct programmes; `core.py` verifies 0/9 figures move when another step's stump is dropped. Dropping S1 alone flips the funded slate from `{P1, P2}` to `{P2, P4}`; dropping S2 alone flips to `{P1, P4}`; dropping S3 alone flips to `{P1, P3}`.

Combine: Solves the FY2028 binary integer knapsack maximizing combined 3-year net economic value `sum_{p in S} (3 * 0.185 * MWh_p - Capex_p)` subject to `sum_{p in S} Capex_p <= NZD 1,400k` across all five candidate programmes (`P1: +2,221k / 660k`, `P2: +1,956k / 700k`, `P4: +1,700k / 670k`, `P3: +1,163k / 680k`, `P5: -506k / 660k`), selecting `{P1_NILM_Bayes_Filter, P2_Urban_DOE_Unlock}` (`NZD 1,360k` capex, `NZD 4,177k` combined 3-year net value, `+NZD 255k` over runner-up `{P1, P4} = NZD 3,921k`). Combine totals are ungraded.

Points shape: Recommendation 15, Step 1 25 (largest item 8.3), Step 2 25 (largest item 8.3), Step 3 25 (largest item 8.3), Instruction Following 10. One hard step lost earns 60; any two hard steps lost earn 35; reflex and rigorous routes earn 10.

## Alternative paths

Valid routes:
1. Full 9-parameter asymmetric sensitivity/specificity Dawid-Skene EM or Parisi triplet spectral method of moments on the 4-classifier NILM stream (`P1 = 5,155 to 5,210 MWh/yr`, funds `{P1, P2}`).
2. Ratio of total energized-to-booked MW, free-intercept OLS on all hours, substation-FE OLS, or Huber IRLS for `alpha_phys` (`0.278 to 0.281`, `P2 = 4,775 to 4,795 MWh/yr`, funds `{P1, P2}`).
3. Log-log power-law OLS with Duan smearing, fractional-power `[sqrt(q), q, q^2]` regression, 5-knot piecewise-linear spline, or 1-to-2 month nonparametric Riemann age bins on Step 3 (`P3 = 3,240 to 3,365 MWh/yr`, `P4 = 4,225 to 4,295 MWh/yr`, funds `{P1, P2}`).

Wrong approaches:
1. Conservative `>=3/4` NILM majority consensus (`3,728 MWh/yr`, `NZD 1,409k`), ADMS-only hold treatment (`alpha = 1.0`, `P2 = NZD -123k`), and proportional linear-in-age calibration drift (`P3 = 5,331 MWh/yr` / `NZD 2,279k`, `P4 = 3,832 MWh/yr` / `NZD 1,457k`): funds `{P3, P4}` (`0/2` overlap). Ruled out by 16-cell contingency TVD (`0.1405` vs `0.0057`), substation bay hold-hour identity (`alpha = 0.280`, `t > 80`), and opposite-signed `q^2` curvature F-tests (`p < 1e-100`).
2. Pairwise-agreement accuracy-weighted NILM voting (`NZD 1,409k`), utility N-1 booked-hold exclusion (`alpha = 0.94`, `P2 = NZD 50k`), and segment-stratified linear-in-age drift OLS (`P3 = NZD 2,279k`, `P4 = NZD 1,457k`): funds `{P3, P4}` (`0/2` overlap). Ruled out by the same three within-data structural diagnostics.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2025-2027 NILM, ADMS, switching-booking, substation-bay, and calibration staging tables | assembly-reconciliation | Schedule ADF-FLEX-2028 record definitions | exact | method shortcut: naive removal of ETL guard drops post-rollover hours and leaks NZDT duplicates | - | Instruction following |
| R2 | GridPulse-v3 error rate, P1 Bayes-optimal net recovery (MWh/yr), and P1 3-year net value (NZD k) | missingness-measurement | Schedule ADF-FLEX-2028 Section 2.1 NILM settlement & 1.75x clawback rule | +/-3.5% (5,009 to 5,372 MWh/yr) | self-confirming check: 3-of-4 consensus or pairwise-agreement voting looks consistent on raw agreement without Fisher log-odds deconvolution | R1 | Independent step 1 result |
| R3 | Physically energized switching-hold occupancy alpha_phys, P2 urban DOE unlock (MWh/yr), and P2 3-year net value (NZD k) | modeling | Schedule ADF-FLEX-2028 Section 2.2 DOE & thermal-breach valuation basis | +/-3.5% (4,618 to 4,953 MWh/yr) | self-confirming check: excluding booked N-1 hold windows matches ADMS congestion without checking parent bay load | R1 | Independent step 2 result |
| R4 | Residential and C&I 6-month calibration drift acceleration savings (MWh/yr) and P3 3-year net value (NZD k) | modeling | Schedule ADF-FLEX-2028 Section 2.3 calibration cadence savings definition | +/-4.0% (3,189 to 3,454 MWh/yr Res) | self-confirming check: segment-stratified linear-in-age slope fits positive drift while masking opposite-signed concave vs convex curvature | R1 | Independent step 3 result |
| R5 | Optimal FY2028 budget-constrained funding slate ({P1_NILM_Bayes_Filter, P2_Urban_DOE_Unlock}) | synthesis | Schedule ADF-FLEX-2028 Section 3 NZD 1.40M capital allocation maximization | exact pair ({P1, P2}) | unfinished chain: combines distorted P1, P2, and P3 valuations to fund {P3, P4} with zero overlap | R2, R3, R4 | Final Recommendation |

Carry-forward: R2 (`S1_GridPulse_Err`, `S1_P1_NetMWh`, `S1_P1_NetVal_NZDk`) belongs solely to Step 1 (`S1`); R3 (`S2_AlphaPhys_Share`, `S2_P2_UrbanMWh`, `S2_P2_NetVal_NZDk`) belongs solely to Step 2 (`S2`); R4 (`S3_Res_SaveMWh`, `S3_CI_SaveMWh`, `S3_P3_NetVal_NZDk`) belongs solely to Step 3 (`S3`); R5 is the ungraded-combiner Recommendation (`{P1, P2}`).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed staging tables | Missed | Right | Right |
| R2 Edge-AI NILM Bayes dispatch recovery (P1) | Missed | Missed | Right |
| R3 Substation switching-hold occupancy & DOE unlock (P2) | Missed | Missed | Right |
| R4 Nonlinear inverter/C&I calibration savings (P3 & P4) | Missed | Missed | Right |
| R5 Optimal FY2028 funding slate ({P1, P2}) | Missed | Missed | Right |
| Roughly | 0 of 5 | 1 of 5 | 5 of 5 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Deconvolve the four unlabelled edge-AI NILM classifiers via Dawid-Skene EM; rescues 1 of 5 results (Step 1 only; slate still flips to {P1, P3} because S2+S3 remain lost).
Pair estimate: 10.0 on the v6 rubric (reflex 10.0, rigorous 10.0, any two hard steps lost 35.0, all strictly under 45).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Bench diagnostic packets (`run_mode=BENCH_DIAG`) | Include all rows vs exclude bench diagnostic packets | Exclude `BENCH_DIAG` | Schedule ADF-FLEX-2028 Section 1.2 (valid operational records only) |
| SF2 | Step 1 unlabelled 4-classifier fusion estimator | Symmetric Dawid-Skene EM vs 9-param asymmetric EM vs triplet spectral vs `>=3/4` consensus | Symmetric Dawid-Skene EM (`5,191 MWh/yr`) | Asymmetric EM & triplet spectral give `same call` (`{P1, P2}`, `<1%` spread); consensus ruled out by 16-cell TVD `0.1405` vs `0.0057` |
| SF3 | Step 1 optimal dispatch probability threshold | Bayes cutoff `1.75 / (1 + 1.75) = 0.6364` vs arbitrary `0.50` or `>=3/4` rule | Exact Bayes cutoff `0.6364` | Schedule ADF-FLEX-2028 Section 2.1 explicitly pins `+1.0 MWh` credit and `-1.75 MWh` false-dispatch clawback |
| SF4 | Step 2 planned switching-hold physical occupancy estimator | Through-origin OLS vs ratio of totals vs all-hours OLS vs substation FE vs Huber IRLS | Through-origin OLS (`alpha_phys = 0.280`) | All 7 consistent estimators yield `0.278-0.281` and `same call` (`{P1, P2}`); `alpha = 1.0` & `0.0` ruled out by bay load identity `t > 80` |
| SF5 | Step 2 urban SCADA vs rural unmonitored valuation | Price P2 via `(1 - alpha)` and P5 via `(1 - 3.80 * alpha)` vs ignoring rural breach clawback | Exact Schedule ADF-FLEX-2028 Section 2.2 equations | Schedule ADF-FLEX-2028 Section 2.2 explicitly pins the `3.80x` rural thermal breach multiplier |
| SF6 | Step 3 calibration drift curve functional form | Segment power-law NLS vs log-log Duan vs fractional-power basis vs piecewise spline vs age bins vs linear | Segment power-law NLS (`p_res = 0.40`, `p_ci = 1.74`) | All 8 nonlinear curve variants yield `same call` (`{P1, P2}`, `<2.5%` spread); linear ruled out by opposite-signed `q^2` F-test `p < 1e-100` |
| SF7 | Step 3 calibration reset origin (`q = 0`) | Zero-drift reset at calibration (`y(0) = 0`) vs free-intercept linear | Zero-drift reset (`y(0) = 0`) | Schedule ADF-FLEX-2028 Section 2.3 defines metering drift relative to zero-error post-calibration state (`same call` on nonparametric bins) |
| SF8 | Commercial valuation horizon & tariff rate | 3-year undiscounted contract value at NZD 185/MWh minus capex vs 1-year gross MWh | 3-year net economic value `3 * 0.185 * MWh - Capex` | Schedule ADF-FLEX-2028 Section 3.1 explicitly pins 3-year contract valuation at NZD 185/MWh minus upfront capex |
| SF9 | Budget-cap selection objective | Maximize combined 3-year net value subject to `Capex <= NZD 1,400k` vs maximize benefit-cost ratio | Maximize combined 3-year net value (`{P1, P2} = NZD 4,177k`) | Schedule ADF-FLEX-2028 Section 3.2 pins maximizing combined 3-year net economic value under the NZD 1.40M cap (`same call` on BCR too) |
| SF10 | ETL duplicate replay & NZDT fold resolution | Keep latest valid canonical sequence per observation vs keep first raw row | Latest valid canonical sequence via staging ETL | Schedule ADF-FLEX-2028 Section 1.2 (latest reconciled operational transmission in UTC) |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| FY2028 capital budget ceiling | `NZD 1,400k` (`NZD 1.40M`) | `schedule_adf_flex_2028.pdf` Section 3.2 & `fy2028_remediation_programme_register.xlsx` |
| Commercial contract horizon & settlement tariff | `3 years`, `NZD 185 / MWh` (`NZD 0.555k / MWh-yr`) | `schedule_adf_flex_2028.pdf` Section 3.1 |
| Candidate programme upfront Capex (`P1..P5`) | `660, 700, 680, 670, 660 NZD k` | `schedule_adf_flex_2028.pdf` Section 1.1 & `fy2028_remediation_programme_register.xlsx` |
| NILM false-dispatch clawback multiplier (`c_fp`) | `1.75x` (`+1.0` verified, `-1.75` false dispatch) | `schedule_adf_flex_2028.pdf` Section 2.1 |
| Annualized NILM candidate event volume | `12,000 events/yr` (3-year archive `36,000 / 3`) | `schedule_adf_flex_2028.pdf` Section 2.1 |
| Urban DOE & Rural Waiver curtailed hold baselines | Urban `1,040` non-hold / `5,200` hold; Rural `620` / `5,450` MWh/yr | `schedule_adf_flex_2028.pdf` Section 2.2 & `fy2028_remediation_programme_register.xlsx` |
| Unmonitored rural thermal-breach clawback (`c_th`) | `3.80x` | `schedule_adf_flex_2028.pdf` Section 2.2 |
| Calibration fleet counts & cadence shift | `24,000` Residential, `1,200` C&I; `12 -> 6` months | `schedule_adf_flex_2028.pdf` Section 2.3 & `fy2028_remediation_programme_register.xlsx` |
| GridPulse-v3 error rate & NILM Bayes net recovery | `0.064`, `5,191 MWh/yr` | Estimated from `nilm_classifier_events_2025_2027.csv`, 8-variant spread in Step 1 band |
| Physically energized switching-hold occupancy (`alpha_phys`) | `0.280` (`spread 0.278 to 0.281`) | Estimated from `adms_feeder_headroom_2025_2027.csv` + `planned_switching_bookings_2025_2027.csv` + `substation_bay_load_2025_2027.csv`, 7-variant spread |
| Residential & C&I drift exponents (`p_res`, `p_ci`) | `0.404`, `1.738` | Estimated from `inverter_ota_calibration_log_2025_2027.csv`, 8-variant spread in Step 3 band |

Variant battery: 448 variants across every modelled transport (8 Step 1 x 7 Step 2 x 8 Step 3 defensible estimator forms), every variant filing one answer (`{P1_NILM_Bayes_Filter, P2_Urban_DOE_Unlock}`, 0 flips). Internal sweep stays inside `core.py` and `checks.py`, never shipped in `submission.md` or deliverables.

## Tried and rejected

- Initial Step 3 calibration scale with `S3_RES_BASE_DRIFT_MWH_YR = 10,400` and `q >= 0.5` months left linear-in-age P3 slightly below P2 on Drop S3 (`+1,581k` vs `+1,884k`) and slightly biased 1-month early-cycle Riemann bins; dialing `S3_RES_BASE_DRIFT_MWH_YR = 13,600`, `S3_CI_BASE_DRIFT_MWH_YR = 6,100`, `S1_FP_CLAWBACK = 1.75`, and `q >= 0.1` months yields clean 0/2 overlap on Reflex/Rigorous (`{P3, P4}` vs `{P1, P2}`), all 3 stumps strictly two-sided, and 5/5 consecutive seeds `35/35 CORE PASS level 5` with `0/448` variant flips.
