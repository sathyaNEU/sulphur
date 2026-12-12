# task22: Caledonian Grid Transmission Ltd Winter 2027/28 Synchronous-Condenser Call-Off Conformation (Architecture v8)

## Stump core

```text
=== PERIOD SUMMARY (Net VoLL = E1 + E2 - E3 vs GBP 12.00M Call-Off Fee, GBP M) ===
Period     Fee  Truth   Gold   Marg  Sprd   M/S     Call     S1     S2     S3  S1+S2  S1+S3  S2+S3  Reflx
P08_Nov  12.00  15.79  15.96  +3.96  0.26 14.97 EXERCISE  14.74  13.75  13.72  12.54  12.51  11.52  10.31
P09_Dec  12.00   9.25   9.20  -2.80  0.20 14.22       NO  11.22  11.25   8.88  13.27  10.90  10.93  12.95
P10_Jan  12.00  15.48  15.41  +3.41  0.32 10.74 EXERCISE  13.34  14.52  13.01  12.45  10.94  12.12  10.05
P11_Feb  12.00   6.44   6.46  -5.54  0.18 30.09       NO   8.43   7.38   5.96   9.35   7.93   6.88   8.85
P12_Mar  12.00  15.32  15.50  +3.50  0.34 10.36 EXERCISE  13.63  14.38  13.16  12.51  11.29  12.04  10.18
Golden call: Exercise P08_Nov, P10_Jan, P12_Mar -> GBP 36.00M total standby commitment

=== STEP 1: HV Corridor Thermal-Overload VoLL E1 (GBP M) ===
Route             P08_Nov  P09_Dec  P10_Jan  P11_Feb  P12_Mar  in_band
truth               6.639    3.454    7.520    3.502    7.277  5/5
golden              6.646    3.465    7.512    3.500    7.316  5/5
family min          6.559    3.403    7.331    3.443    7.159
family max          6.665    3.513    7.543    3.549    7.349
band lo             6.440    3.357    7.277    3.391    7.089
band hi             6.852    3.572    7.745    3.608    7.542
direct              5.338    5.319    5.331    5.316    5.350  0/5
rigorous            5.431    5.486    5.441    5.472    5.450  0/5
onefact             5.477    5.474    5.461    5.461    5.479  0/5
over                7.343   10.174    8.607   10.029    8.224  0/5
cutoff              5.417    6.534    5.857    6.493    5.659  0/5
cutoff_10pct        5.762    6.593    6.478    6.580    6.389  0/5
cutoff_18pct        5.402    6.040    5.413    5.895    5.416  0/5
hedge               5.338    5.319    5.331    5.316    5.350  0/5
generous            7.343   10.174    8.607   10.029    8.224  0/5

=== STEP 2: Date-Anchored Non-Corridor Forced-Outage VoLL E2 (GBP M) ===
Route             P08_Nov  P09_Dec  P10_Jan  P11_Feb  P12_Mar  in_band
truth              10.599    8.019    9.544    5.433    9.416  5/5
golden             10.749    7.948    9.475    5.446    9.545  5/5
family min         10.658    7.891    9.431    5.403    9.454
family max         10.829    8.051    9.513    5.527    9.648
band lo            10.416    7.702    9.181    5.277    9.249
band hi            11.082    8.194    9.769    5.615    9.841
direct              8.602    9.900    8.642    6.376    8.539  0/5
rigorous            8.547    9.996    8.589    6.362    8.428  0/5
onefact            11.898    6.895    9.731    5.225   10.242  2/5
over               11.898    6.895    9.731    5.225   10.242  2/5
cutoff              7.774   10.641    8.595    6.553    7.901  0/5
cutoff_drop53       8.904    9.617    8.598    6.264    8.818  0/5
cutoff_fy23         9.715    8.845    9.221    6.333    9.186  2/5
hedge               8.575    9.948    8.616    6.369    8.484  0/5
generous           13.683    7.929   11.191    6.009   11.779  1/5

=== STEP 3: Net ALS/FR Interface Reliability Relief E3 (GBP M) ===
Route             P08_Nov  P09_Dec  P10_Jan  P11_Feb  P12_Mar  in_band
truth               1.447    2.220    1.587    2.493    1.373  5/5
golden              1.438    2.214    1.580    2.485    1.365  5/5
family min          1.370    2.168    1.505    2.431    1.296
family max          1.525    2.251    1.672    2.544    1.455
band lo             1.331    2.146    1.464    2.402    1.257
band hi             1.563    2.283    1.713    2.573    1.495
direct              3.443    2.534    3.508    3.053    3.508  0/5
rigorous            3.672    2.533    3.976    2.984    3.702  0/5
onefact             1.994    1.298    2.266    1.496    1.992  0/5
over                0.276    0.034    0.516   -0.028    0.242  0/5
cutoff              2.926    1.984    3.216    2.322    2.942  0/5
cutoff_sag55        1.841    1.185    2.111    1.360    1.837  0/5
cutoff_sag65        3.145    2.145    3.439    2.517    3.166  2/5
hedge               3.121    2.153    3.380    2.537    3.147  2/5
generous            0.276    0.034    0.516   -0.028    0.242  0/5

=== FALSIFICATION CHECKS (ALL 3 STEPS, 100% HISTORICAL, ZERO WINTER 2027/28 DATA) ===
F1 (Step 1, FY25/26-FY26/27 stressing vs relieving log-EUE gap): obs=0.7933, golden=0.8567, rigorous_no_r=0.0141 | pooled delta t=-0.89
F2 (Step 2, held-out FY2026/27 P08-P12 MAE, GBP M): golden_deconv=0.163, rigorous_opweek=0.773, shift_1wk=1.623
F3 (Step 3, FY25/26-FY26/27 high-minus-low wind live fault inc. cogen MWh/fault): obs=4.105, golden=4.178, bsp_only=0.000, flat_avg=0.000, g59_only=1.334, gross=9.442
Step 3 gross BSP relief (GBP M): [3.68, 2.538, 3.983, 2.991, 3.71] | Reader 2 inc. cogen offset (GBP M): [2.232, 0.318, 2.396, 0.498, 2.336]
```

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| P08_Nov | 12 | 15.96 | 0.264 | 10.31 | 10.5 | 10.31 | S2 |
| P09_Dec | 12 | 9.199 | 0.197 | 12.95 | 12.69 | 12.95 | forced |
| P10_Jan | 12 | 15.41 | 0.317 | 10.05 | 10.47 | 10.05 | S1 |
| P11_Feb | 12 | 6.461 | 0.184 | 8.849 | 8.638 | 8.849 | forced |
| P12_Mar | 12 | 15.5 | 0.337 | 10.18 | 10.38 | 10.18 | S3 |

| Run route | Call | P08_Nov | P09_Dec | P10_Jan | P11_Feb | P12_Mar |
|---|---|---|---|---|---|---|
| cutoff | wrong | 10.26 | 15.19 | 11.24 | 10.72 | 10.62 |
| generous | wrong | 20.75 | 18.07 | 19.28 | 16.06 | 19.76 |
| hedge | wrong | 10.79 | 13.11 | 10.57 | 9.148 | 10.69 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | Reflex route |
|---|---|---|---|---|---|---|---|
| E1_P08_Nov | R1 | 6.646 | 6.44 to 6.852 | moves | - | - | lost |
| E1_P09_Dec | R1 | 3.465 | 3.357 to 3.572 | moves | - | - | lost |
| E1_P10_Jan | R1 | 7.512 | 7.277 to 7.745 | moves | - | - | lost |
| E1_P11_Feb | R1 | 3.5 | 3.391 to 3.608 | moves | - | - | lost |
| E1_P12_Mar | R1 | 7.316 | 7.089 to 7.542 | moves | - | - | lost |
| E2_P08_Nov | R2 | 10.75 | 10.42 to 11.08 | - | moves | - | lost |
| E2_P09_Dec | R2 | 7.948 | 7.702 to 8.194 | - | moves | - | lost |
| E2_P10_Jan | R2 | 9.475 | 9.181 to 9.769 | - | moves | - | lost |
| E2_P11_Feb | R2 | 5.446 | 5.277 to 5.615 | - | moves | - | lost |
| E2_P12_Mar | R2 | 9.545 | 9.249 to 9.841 | - | moves | - | lost |
| E3_P08_Nov | R3 | 1.438 | 1.331 to 1.563 | - | - | moves | lost |
| E3_P09_Dec | R3 | 2.214 | 2.146 to 2.283 | - | - | moves | lost |
| E3_P10_Jan | R3 | 1.58 | 1.464 to 1.713 | - | - | moves | lost |
| E3_P11_Feb | R3 | 2.485 | 2.402 to 2.573 | - | - | moves | lost |
| E3_P12_Mar | R3 | 1.365 | 1.257 to 1.495 | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 25.0 |
| R2 | S2 | 25.0 |
| R3 | S3 | 25.0 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | right | 75 |
| R2 lost alone | right | 75 |
| R3 lost alone | right | 75 |
| R1 and R2 lost | wrong | 35 |
| R1 and R3 lost | wrong | 35 |
| R2 and R3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 10 |
| generous run route | wrong | 15 |
| hedge run route | wrong | 20 |

PASS  shape                                    5 members, 3 stumps (two or more of each)
PASS  golden files the truth's call            golden (1, 0, 1, 0, 1), truth (1, 0, 1, 0, 1)
PASS  variant battery                          16 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: P08_Nov, P09_Dec, P10_Jan, P12_Mar
PASS  stump S1                                 dropped alone the call holds with 2 honest spreads of room on every member it moves; worth 2.07 on P10_Jan (6.5 times the family's spread 0.317); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone the call holds with 2 honest spreads of room on every member it moves; worth 2.2 on P08_Nov (8.3 times the family's spread 0.264); fixed alone on the reflex route still misses
PASS  stump S3                                 dropped alone the call holds with 2 honest spreads of room on every member it moves; worth 2.34 on P12_Mar (6.9 times the family's spread 0.337); fixed alone on the reflex route still misses
PASS  every pair of hard steps lost files a wrong call no single shortcut moves the call and any two hard steps lost do (profile pairs)
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   4 distinct wrong calls across the lattice, 0 among the single drops
PASS  falsification check                      golden off by 0.0724; rivals off by bsp_pilot_only_rigorous 4.11, flat_annual_mean_shortcut 4.11, g59_only_cutoff 2.77, gross_overcorrected 5.34
PASS  run routes listed                        the four routes the runs take are implemented: cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: cutoff (0, 1, 0, 0, 0); generous (1, 1, 1, 1, 1); hedge (0, 1, 0, 0, 0); with 6 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       over-corrected alone the call moves ((1, 1, 1, 1, 1)) (profile pairs tolerates one error either way; the pairs, the run routes and both sides of the line decide)
PASS  stump S2 two-sided                       over-corrected alone the call holds (profile pairs tolerates one error either way; the pairs, the run routes and both sides of the line decide)
PASS  stump S3 two-sided                       over-corrected alone the call holds (profile pairs tolerates one error either way; the pairs, the run routes and both sides of the line decide)
PASS  stumps on different axes                 axes: what, when, who
PASS  three or more independent steps, two or more hard 3 steps, 3 hard (R1 hard: S1; R2 hard: S2; R3 hard: S3)
PASS  graded figures by step                   every figure in one step; criteria per step: R1 5, R2 5, R3 5
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares R1 25.0, R2 25.0, R3 25.0 (20 to 30, never above 30; total 75.0, about 75); largest item 5.0 (under 20)
PASS  one hard step lost (the client's 0.60 to 0.75) R1 lost alone earns 75; R2 lost alone earns 75; R3 lost alone earns 75 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar R1+R2 lost earns 35; R1+R3 lost earns 35; R2+R3 lost earns 35 (45 or under; the bar is the pair's average under 50, built against the strongest careful run)
PASS  the reflex route on the v6 rubric        every stump lost earns 10 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 35; S2 fixed alone earns 35; S3 fixed alone earns 35
PASS  the rigorous standard route on the v6 rubric it earns 10 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the cutoff route on the v6 rubric        it earns 10 (45 or under; built against the strongest careful run)
PASS  the generous route on the v6 rubric      it earns 15 (45 or under; built against the strongest careful run)
PASS  the hedge route on the v6 rubric         it earns 20 (45 or under; built against the strongest careful run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 0% of step R1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 40% of step R2 (the step stays hard once named)
PASS  stump S3 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 0% of step R3 (the step stays hard once named)
PASS  open members opened by different stumps  4: P09_Dec by S1+S2; P10_Jan by S1+S3; P12_Mar by S1+S3; P08_Nov by S2+S3
CORE PASS level 5  task22 architecture 8: Caledonian Grid Winter 2027/28 condenser call-off (seed 22801)

Unobserved part: Each of the five Winter 2027/28 four-week core operating periods (P08_Nov through P12_Mar, 1 November 2027 to 19 March 2028 including Leap Day 29 February 2028) has an unobserved Net Expected Unserved Energy VoLL Exposure Net_VoLL(p) = E1(p) + E2(p) - E3(p) in GBP millions (at Ofgem GB VoLL = GBP 17,000 / MWh = GBP 0.017M / MWh) that no shipped file observes directly: Winter 2027/28 corridor thermal-overload MWh under signed bidirectional loading shifts (E1), daily date-anchored non-corridor N-1 forced outages under normal Scottish winter weather on the post-53-week FY2027/28 grid (E2), and net Automated Line-Sectionalizing and Fast-Reclosing (ALS/FR) interface reliability relief once live-fault embedded DNO co-generator voltage-sag cascades are netted from Bulk Supply Point revenue-meter savings (E3).

Instruments: (1) Corridor outage archive (corridor_outages_fy24_fy27.csv, 8,400 corridor-periods) sees historical thermal-overload MWh and signed transfer shifts without sending-bus flow polarity, reading raw direct means flat at GBP 5.32M to 5.35M per period; weekly sending-bus SCADA telemetry (hv_bus_scada_weekly_fy24_fy27.csv, 33,600 rows) supplies bus_load_mw and bus_gen_mw so signed net loading r_c = (bus_load - bus_gen) / rating separates the 210 importing and 210 exporting corridors. (2) Regional non-corridor outage archive (noncorridor_outages_weekly_fy24_fy27.csv, 836 region-weeks across 209 operating weeks FY2023/24-FY2026/27) sees weekly totals keyed strictly to 52/53-week operating weeks with no daily outage dates, reading raw direct operating-week sums at GBP 8.60M, 9.90M, 8.64M, 6.38M, 8.54M; the operating calendar (operating_calendar_fy24_fy28.csv) and 30-year calendar-dated daily Met Office file (scotland_met_daily_1997_2027.csv, 43,832 rows) anchor daily weather and calendar dates. (3) The 2024-2025 planned soft-transfer BSP pilot (bsp_soft_transfer_pilot_2024_2025.csv, 2,240 trials) sees transmission BSP revenue-meter savings only because its parallel bypass busbar held voltage sag under 0.05 pu, reading raw direct relief at GBP 3.44M, 2.53M, 3.51M, 3.05M, 3.51M; live unplanned winter faults (bsp_live_winter_faults_fy24_fy27.csv, 3,404 faults) and the DNO embedded co-generator log (dno_embedded_cogen_fault_log_fy24_fy27.csv, 23,828 fault-generator rows across 196 CHP/biomass units) reveal the live voltage-sag cascade on Reader 2. Together, direct raw evidence files Net VoLL = GBP 10.50M, 12.69M, 10.47M, 8.64M, 10.38M (exercising only P09_Dec for GBP 12.00M instead of P08_Nov, P10_Jan, P12_Mar for GBP 36.00M).

Referee: Three 100% historical out-of-time falsification checks (zero Winter 2027/28 data, observes_target = False) force every step independently. Primary corelib falsification check (F3, Step 3): FY2025/26-FY2026/27 held-out live unplanned fault high-wind (wind >= 0.70) minus low-wind (wind <= 0.45) contrast in incremental embedded co-generator cascade loss per fault (AUTO_RECLOSE minus MANUAL, MWh/fault): observed truth = 4.105 MWh/fault, golden two-stage sag + relay logit + Gauss-Hermite model = 4.178 (error 0.0724), while rivals fail by 38x to 74x: bsp_pilot_only_rigorous = 0.000 (error 4.105, 56.7x), flat_annual_mean_shortcut = 0.000 (error 4.105, 56.7x), g59_only_cutoff = 1.334 (error 2.771, 38.3x), gross_overcorrected = 9.442 (error 5.337, 73.7x). Companion historical falsification checks: F1 (Step 1, FY25/26-FY26/27 held-out stressing vs relieving log-EUE gap for abs(delta) >= 0.10): observed = 0.7933, golden SCADA-signed model = 0.8567 (error 0.0634), flow-blind rigorous = 0.0141 (error 0.7792, 12.3x; full-sample pooled delta t = -0.89); F2 (Step 2, held-out FY2026/27 P08-P12 MAE, GBP M): golden daily Fourier deconvolution = 0.163, rigorous 52-week operating-week FE = 0.773 (4.7x), +1-week shift = 1.623 (10.0x).

Strongest standard route: Fits a flow-blind corridor panel with period, length, age, voltage, year FE, delta, abs(delta), and delta^2 (E1 = 5.431, 5.486, 5.441, 5.472, 5.450 GBP M; 0/5 in band; refuted by F1 gap 0.0141 vs 0.7933 in hv_bus_scada_weekly_fy24_fy27.csv), a 52-week operating-week FE weather regression evaluated at 30-year Met Office normals (E2 = 8.547, 9.996, 8.589, 6.362, 8.428 GBP M; 0/5 in band; refuted by F2 MAE 0.773 vs 0.163 in operating_calendar_fy24_fy28.csv and noncorridor_outages_weekly_fy24_fy27.csv), and a log-OLS BSP pilot relief model scaled to Winter 2027/28 BSP loads and fault counts without Reader 2 co-generator cascades (E3 = 3.672, 2.533, 3.976, 2.984, 3.702 GBP M; 0/5 in band; refuted by F3 contrast 0.000 vs 4.105 in dno_embedded_cogen_fault_log_fy24_fy27.csv). Joint rigorous Net VoLL = GBP 10.31M, 12.95M, 10.05M, 8.85M, 10.18M, flipping four of five periods to exercise P09_Dec only (GBP 12.00M) and earning 10/100 on the v6 rubric.

Said out loud: S1 ("Net-importing demand corridors and net-exporting wind corridors respond in opposite directions to load-transfer shifts, cancelling out in flow-blind averages and regressions") still leaves 4 dependent steps (reconcile 33,600 weekly sending-bus SCADA rows, compute per-circuit signed loading r_c, fit the multi-covariate corridor log-EUE model with r_c * delta and Duan smearing, forecast 2,100 circuit-periods and aggregate); coded voltage-tier proxy shortcut lands 0/5 Step 1 figures. S2 ("Four consecutive 52-week drift years and the 53-week FY2026/27 long year shifted operating-week numbers -2 to -6 days against date-anchored Scottish winter grid regimes, so operating-week fits misalign Winter 2027/28") still leaves 4 dependent steps (map all 209 historical weeks to exact calendar dates, join daily Met Office frost and gust totals, solve regularized periodic daily-basis deconvolution, integrate over FY2027/28 period dates including 29 Feb 2028 at 30-year normals); coded +1-week shift shortcut lands only 2/5 Step 2 figures (40%). S3 ("The planned soft-transfer BSP pilot held distribution voltage steady and reached transmission meters only, omitting live-fault voltage-sag trips across embedded DNO industrial co-generators") still leaves 4 dependent steps (fit BSP pilot relief, fit live-fault sag model on auto-reclose/wind/weakness, fit G59/G99 relay trip logit and conditional restart log-OLS across 23,828 DNO rows, Gauss-Hermite integrate incremental auto-minus-manual cascade loss over 196 co-generators and 5 periods); coded flat annual average deduction lands 0/5 Step 3 figures.

Worth: S1 worth GBP 2.07M on P10_Jan (6.5x the honest family spread GBP 0.317M; E1_P10_Jan band GBP 7.277M to 7.745M); S2 worth GBP 2.20M on P08_Nov (8.3x the honest family spread GBP 0.264M; E2_P08_Nov band GBP 10.416M to 11.082M); S3 worth GBP 2.34M on P12_Mar (6.9x the honest family spread GBP 0.337M; E3_P12_Mar band GBP 1.257M to 1.495M). Across all five periods, golden margins from the GBP 12.00M line span 10.36x to 30.09x the joint family spread (P08_Nov +3.96M / 14.97x, P09_Dec -2.80M / 14.22x, P10_Jan +3.41M / 10.74x, P11_Feb -5.54M / 30.09x, P12_Mar +3.50M / 10.36x).

Regimes: Second stump structure under profile = pairs across four open periods (P08_Nov opened by S2+S3, P09_Dec opened upward by S1+S2, P10_Jan and P12_Mar opened downward by S1+S3) plus one forced texture period (P11_Feb stays uncontracted under every lattice cell at GBP 5.96M to 9.35M). Every single-stump drop keeps the golden schedule with >= 2x honest family spread room on every period (min distance GBP 0.75M on P09_Dec vs GBP 0.39M required), while every pair of hard steps dropped together lands on a distinct wrong schedule (S1+S2: P08, P09, P10, P12 for GBP 48M; S1+S3: P08 only for GBP 12M; S2+S3: P10, P12 for GBP 24M; Reflex: P09 only for GBP 12M).

Sharp: S1 (what): (1) flow-blind panel checks flat period averages and abs(t) = 0.89 on pooled delta; (2) requires directional SCADA signed-flow interaction forced by F1; (3) polarity lives in weekly bus SCADA telemetry at a different grain from period outages; (4) sign flips across P08/P10/P12 (+) vs P09/P11 (-); (5) owns five graded Step 1 period figures. S2 (when): (1) 52-week op-week FE + weather fits in-sample R^2 > 0.90; (2) requires continuous daily calendar-date deconvolution forced by F2; (3) calendar dates live in the separate operating calendar and 30-year daily Met Office file; (4) shift bias reverses sign across surge-entry periods P08/P10/P12 (-) vs surge-exit periods P09/P11 (+); (5) owns five graded Step 2 period figures. S3 (who): (1) soft-transfer BSP pilot is a clean balanced 2,240-trial RCT showing 65% BSP relief with zero pilot cogen trips; (2) requires coupling Reader 1 pilot savings to Reader 2 live-fault DNO sag cascade forced by F3; (3) Reader 2 trips sit in separate DNO fault logs across 196 embedded units; (4) cascade offset quadruples between calm P09/P11 (GBP 0.32M to 0.50M) and high-wind P08/P10/P12 (GBP 2.23M to 2.40M); (5) owns five graded Step 3 period figures.

Earns: Golden 100; any single hard step lost alone 75 (R1 75, R2 75, R3 75 under profile pairs); any two hard steps lost 35 (R1+R2 35, R1+R3 35, R2+R3 35); any single stump fixed alone on reflex 35 (S1 35, S2 35, S3 35); reflex route 10; rigorous standard route 10; cutoff run route 10 (all 6 additional cutoff settings wrong); generous run route 15; hedge run route 20. All multi-seed checks pass 5/5 (seeds 22801 through 22805, 0 FAIL, 0 WARN, 0/3,375 Cartesian call flips).

## Build brief

World: Caledonian Grid Transmission Ltd (fictional Scottish HV transmission system operator based in Glasgow and Edinburgh, currency GBP, Ofgem Value of Lost Load VoLL = GBP 17,000 / MWh = GBP 0.017M / MWh). As-of date: 2027-05-10, immediately after the 4 April 2027 close of the four-year unified RIIO-ET2 regulatory archive (FY2023/24 through FY2026/27, 209 operating weeks starting Mon 3 April 2023 and ending with the 53-week long operating year FY2026/27). Target window: Winter 2027/28 core winter operating periods P08_Nov (W31-34, 1 Nov to 28 Nov 2027), P09_Dec (W35-38, 29 Nov to 26 Dec 2027), P10_Jan (W39-42, 27 Dec 2027 to 23 Jan 2028), P11_Feb (W43-46, 24 Jan to 20 Feb 2028), and P12_Mar (W47-50, 21 Feb to 19 Mar 2028, including Leap Day 29 Feb 2028). Personas from guard.py names (never named in prompt.txt): Trevor Carter (Head of Scottish System Operations Desk), Rhys Brown (Transmission Adequacy Manager), Kevin Fraser (Protection & DNO Interface Lead), Jill Kelly (Network Telemetry Analyst), Carolyn Edwards (Commercial Balancing Lead).

Frozen: Do not alter any dial, distribution, seed (SEED = 22801), constant, estimator, or period outcome proved in task22/generator/core.py: VOLL_M_PER_MWH = 0.017, CALLOFF_FEE_M = 12.00, HIST_FYS = [2023, 2024, 2025, 2026], TARGET_FY = 2027, PERIODS = ["P08_Nov", "P09_Dec", "P10_Jan", "P11_Feb", "P12_Mar"], PERIOD_W0 = [31, 35, 39, 43, 47], S1 (420 corridors = 210 importing + 210 exporting, S1_LOG_BASE = -0.90, S1_KAPPA = 4.65, S1_SIGMA_LOG = 0.25, S1_SHIFT28_IMP = [+0.088, -0.180, +0.132, -0.175, +0.124]), S2 (4 Scottish regions Highland_West/Clyde_Forth/Grampian_North/Borders_South, S2_BETA_FROST = 0.55, S2_BETA_GUST = 0.095, S2_WEEKLY_BAND_CV = 0.090, smooth calendar-date pulses Nov 15-Dec 5 +29.5, Jan 8-Jan 23 +18.5, Mar 1-Mar 28 +15.5 MWh/day), S3 (28 BSPs, 196 embedded co-generators with relay split 0.35/0.45/0.20, S3_RELAY_THETA = [+0.65, -0.45, -2.35], S3_SAG_SLOPE = 9.5, S3_SAG_CENTER = 0.50, S3_RESTART_LOG_MU = [1.15, 1.00, 0.85], S3_RESTART_SIGMA = 0.24, S3_WIND_SHARE_28 = [0.76, 0.17, 0.80, 0.22, 0.78], S3_CHP_LOAD_28 = [0.88, 0.34, 0.92, 0.40, 0.90], S3_FAULTS_MULT_28 = [1.06, 0.78, 1.08, 0.94, 1.08]), golden call Exercise P08_Nov, P10_Jan, P12_Mar (GBP 36.00M), and all 15 graded figures + 3%-floor battery bands. Import core.py directly inside generator/build.py so core arrays and shipped CSVs match identically.

Files: Ship 14 usable files in 3 categories (CSVs, PDF, XLSX) with ZERO house-template tells (0/6: NO regional hyphenated codes, NO 2027 Standard/Charter PDF, NO crosswalk file or sheet, NO 2027 plan XLSX or DRAFT_2026 rows, NO Step1/2/3 audit workbook tabs): (1) caledonian_winter28_adequacy_brief.pdf (built via officepdf.py; pins the WHAT definitions only: Net_VoLL(p) = E1(p) + E2(p) - E3(p), VoLL = GBP 17,000/MWh, GBP 12.00M per-period call-off threshold, core winter periods P08_Nov..P12_Mar [W31-W50], as-of 2027-05-10, 30-year Met Office normal basis for E2, full transmission-plus-distribution interface scope for E3, selection criterion "the tightest figures the historical records honestly support", deliverable schemas); (2) hv_corridor_register.csv (420 rows: circuit_id CGT_C001..CGT_C420, voltage_kv, length_km, thermal_rating_mw, commission_year, region_band; NO r_c or polarity flag); (3) hv_bus_scada_weekly_fy24_fy27.csv (33,600 clean + ~650 duplicate/cancelled-test/whitespace-noise rows, large messy CSV #1: weekly sending-bus SCADA bus_load_mw and bus_gen_mw across 420 circuits x 80 winter weeks, mixed UK/ISO dates); (4) corridor_outages_fy24_fy27.csv (8,400 clean + ~180 duplicate/cancelled rows: historical 4-week corridor thermal-overload EUE MWh and signed transfer_shift); (5) winter28_corridor_transfer_outlook.csv (2,100 rows: filed Winter 2027/28 signed transfer_shift per circuit-period, shipped as CSV); (6) noncorridor_outages_weekly_fy24_fy27.csv (836 clean + ~24 duplicate rows: weekly non-corridor N-1 forced outage MWh archived by op_year, op_week, region_band only, NO daily calendar dates); (7) operating_calendar_fy24_fy28.csv (261 rows: exact Monday start and Sunday end calendar dates for FY2023/24 W01 through FY2027/28 W52, including FY2026/27 W53); (8) scotland_met_daily_1997_2027.csv (43,832 rows, large messy CSV #2: 30-year daily calendar-dated Scottish Met Office frost_dd and wind_gust_kt across 4 weather zones from May 1997 to April 2027, with ~120 duplicate/sensor-flag rows); (9) bsp_register.csv (28 rows: bsp_id BSP_01..BSP_28, rated_load_mw, bus_weakness_idx, base_winter_fault_rate); (10) bsp_soft_transfer_pilot_2024_2025.csv (2,240 clean + ~50 aborted-test rows: 2024-2025 planned soft-transfer bypass trials with arm ALS_FR/MANUAL, load_factor, bypass_sag_pu < 0.05, bsp_eue_mwh); (11) bsp_live_winter_faults_fy24_fy27.csv (3,404 clean + ~70 cancelled/duplicate rows: unplanned live winter faults FY2023/24-FY2026/27 with switching_mode AUTO_RECLOSE/MANUAL, wind_share, chp_load_factor, voltage_sag_pu, bsp_eue_mwh); (12) dno_embedded_cogen_register.csv (196 rows: cogen_id, bsp_id, relay_class G59_LEGACY/G99_FAST/G99_RIDE_THROUGH, rated_mw) and dno_embedded_cogen_fault_log_fy24_fy27.csv (23,828 clean + ~420 duplicate/test rows, large messy CSV #3: live-fault trip_flag and restart_outage_mwh per embedded co-generator); (13) winter28_bsp_operating_outlook.csv (140 rows: 28 BSPs x 5 periods filed Winter 2027/28 expected_faults, load_factor, wind_share, chp_load_factor, shipped as CSV); (14) Two unlabelled operational distractors: substation_ester_oil_inventory.xlsx (dielectric oil drum stock, lab moisture readings, and supplier invoices) and helicopter_line_patrol_log_fy26_fy27.csv (routine aerial thermal patrol flight hours and camera flags).

Never filed: Never file any hint of opposite-signed corridor polarity, sending-bus SCADA interaction, r_c, 52/53-week operating-week calendar drift, date-anchored Scottish winter grid regimes, daily kernel deconvolution, soft-transfer pilot bypass blind spot, G59/G99 voltage-sag tripping of embedded co-generators, Gauss-Hermite integration, or any statistical estimator/method name in caledonian_winter28_adequacy_brief.pdf or any input file. Never include any filename containing "crosswalk", "standard", "charter", "manual", "policy", "protocol", "2027" beside a plan XLSX, or "DRAFT_2026". Never ship any file that observes or validates Winter 2027/28 outage outcomes or summarizes Net_VoLL by period.

Goldens: Exactly two files matching prompt.txt (csv+xlsx), all numbers sourced from generator/figures.json: (1) caledonian_winter28_conformed_eue.csv (5 period rows P08_Nov..P12_Mar + Winter_Total row: period, start_date, end_date, e1_corridor_voll_gbp_m, e2_noncorridor_voll_gbp_m, e3_als_net_relief_gbp_m, net_voll_gbp_m, calloff_fee_gbp_m, calloff_decision, committed_fee_gbp_m); (2) caledonian_winter28_reliability_pack.xlsx (postprocessed via writers/postprocess.py; domain-native tabs with ZERO Step1/2/3 prefixes: CallOff_Schedule [first sheet opening on the GBP 36.00M recommendation across P08_Nov, P10_Jan, P12_Mar plus period comparison chart], Corridor_Thermal [E1 period results, SCADA polarity diagnostic, F1 check], Calendar_Outages [E2 period results, 52/53-week calendar alignment & daily profile chart, F2 check], BSP_CoGen_Relief [E3 gross BSP relief vs Reader 2 DNO co-generator cascade, sag-trip chart, F3 check], Backtests_and_Checks [all 3 historical out-of-time checks + 16-variant and 3,375-Cartesian stability summary], Method_Comparison [all 5 valid routes and 5 tempting wrong approaches with exact figures and calls]).

Free: Realistic Scottish substation, corridor, BSP, and industrial CHP site names (no hyphenated regional codes like ABCD-1234), formatting and visual polish of the PDF brief and workbook charts, Layer 1 realistic mess details (timestamp jitter, UK DD/MM/YYYY vs ISO dates in messy CSVs, realistic batch export headers, benign oil/helicopter distractor tables), and realistic analyst prose in submission.md and the workbook notes.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Winter 2027/28 HV corridor thermal-overload VoLL exposure under filed transfer plan | hard | S1 | E1 by operating period (GBP M): P08_Nov 6.646, P09_Dec 3.465, P10_Jan 7.512, P11_Feb 3.500, P12_Mar 7.316 | 25.0 |
| Independent step 2: Winter 2027/28 date-anchored non-corridor N-1 forced-outage VoLL exposure under normal Scottish weather | hard | S2 | E2 by operating period (GBP M): P08_Nov 10.749, P09_Dec 7.948, P10_Jan 9.475, P11_Feb 5.446, P12_Mar 9.545 | 25.0 |
| Independent step 3: Winter 2027/28 net ALS/FR interface reliability relief after embedded DNO co-generator sag cascades | hard | S3 | E3 by operating period (GBP M): P08_Nov 1.438, P09_Dec 2.214, P10_Jan 1.580, P11_Feb 2.485, P12_Mar 1.365 | 25.0 |

Pair test: Verified in core.py (0 cross-step movements across all 15 graded figures): dropping S1 moves only E1_P08_Nov..E1_P12_Mar (0/5 in band) while E2 and E3 remain 5/5 identical; dropping S2 moves only E2_P08_Nov..E2_P12_Mar (0/5 in band) while E1 and E3 remain 5/5 identical; dropping S3 moves only E3_P08_Nov..E3_P12_Mar (0/5 in band) while E1 and E2 remain 5/5 identical. Dropped alone (profile = pairs): S1 alone holds the GBP 36.00M call [14.74, 11.22, 13.34, 8.43, 13.63]; S2 alone holds [13.75, 11.25, 14.52, 7.38, 14.38]; S3 alone holds [13.72, 8.88, 13.01, 5.96, 13.16]. Dropped in pairs: S1+S2 flips to Exercise P08_Nov, P09_Dec, P10_Jan, P12_Mar [12.54, 13.27, 12.45, 9.35, 12.51] (GBP 48.00M); S1+S3 flips to Exercise P08_Nov only [12.51, 10.90, 10.94, 7.93, 11.29] (GBP 12.00M); S2+S3 flips to Exercise P10_Jan, P12_Mar [11.52, 10.93, 12.12, 6.88, 12.04] (GBP 24.00M); all three lost (Reflex) inverts four periods to Exercise P09_Dec only [10.31, 12.95, 10.05, 8.85, 10.18] (GBP 12.00M).

Combine: For each core winter period p in P08_Nov..P12_Mar, Net_VoLL(p) = E1(p) + E2(p) - E3(p) = GBP 15.96M, 9.20M, 15.41M, 6.46M, 15.50M against the GBP 12.00M call-off fee, yielding the single Recommendation (15 points): exercise P08_Nov, P10_Jan, and P12_Mar (GBP 36.00M total standby commitment) and leave P09_Dec and P11_Feb uncontracted. Net_VoLL(p) itself requires all three steps and is Combine work (not graded as a step figure; only the call-off recommendation is graded).

Points shape: Three all-hard independent steps at 25.0 / 25.0 / 25.0 (75.0 total, each within 20 to 30, largest single criterion 5.0 points < 20), Recommendation 15.0, Instruction Following 10.0. One hard step lost alone earns 75 (call holds under profile pairs); any two hard steps lost earn 35 (call flips, <= 45 bar and < 40 house target); reflex and rigorous routes earn 10; cutoff earns 10, generous 15, hedge 20.

## Alternative paths

Valid routes: Five independent defensible estimator combinations all reproduce the GBP 36.00M call (P08_Nov, P10_Jan, P12_Mar) inside every step band across 16 aligned variants and 3,375 Cartesian combinations (0 flips): (1) Length-weighted WLS corridor fit (E1 = 6.645, 3.466, 7.505, 3.496, 7.349) + periodic cardinal cubic B-spline K=52 deconvolution (E2 = 10.691, 7.981, 9.455, 5.497, 9.534) + BSP-FE two-stage probit cascade (E3 = 1.496, 2.196, 1.644, 2.462, 1.424) -> Net VoLL 15.84, 9.25, 15.32, 6.53, 15.46 GBP M; (2) Gamma GLM log-link corridor fit (E1 = 6.636, 3.469, 7.516, 3.499, 7.311) + Fourier K=20 ridge deconvolution (E2 = 10.658, 8.019, 9.446, 5.470, 9.475) + BSP Gamma GLM two-stage cloglog cascade (E3 = 1.414, 2.250, 1.517, 2.543, 1.321) -> Net VoLL 15.88, 9.24, 15.44, 6.43, 15.46 GBP M; (3) Huber robust corridor fit (E1 = 6.644, 3.460, 7.517, 3.494, 7.311) + Fourier K=16 WLS deconvolution (E2 = 10.752, 7.911, 9.438, 5.470, 9.555) + reduced-form logit cascade (E3 = 1.442, 2.242, 1.579, 2.523, 1.367) -> Net VoLL 15.95, 9.13, 15.38, 6.44, 15.50 GBP M; (4) Squared thermal flow u^2 - r^2 corridor fit (E1 = 6.639, 3.448, 7.493, 3.484, 7.300) + Fourier K=16 Huber deconvolution (E2 = 10.791, 7.978, 9.476, 5.444, 9.503) + per-relay sag slope empirical restart cascade (E3 = 1.432, 2.216, 1.574, 2.488, 1.359) -> Net VoLL 16.00, 9.21, 15.39, 6.44, 15.44 GBP M; (5) 3-year FY24-FY27 window corridor fit (E1 = 6.655, 3.452, 7.489, 3.490, 7.276) + Fourier K=16 Gamma identity deconvolution (E2 = 10.829, 7.908, 9.436, 5.478, 9.648) + 3-year FY24-FY27 cascade fit (E3 = 1.482, 2.214, 1.627, 2.487, 1.411) -> Net VoLL 16.00, 9.15, 15.30, 6.48, 15.51 GBP M.

Wrong approaches: (1) Strongest standard route / Reflex (flow-blind corridor FE panel on delta, abs(delta), delta^2 giving E1 = 5.431, 5.486, 5.441, 5.472, 5.450; 52-week operating-week FE weather regression giving E2 = 8.547, 9.996, 8.589, 6.362, 8.428; BSP-only pilot relief giving E3 = 3.672, 2.533, 3.976, 2.984, 3.702) files Net VoLL = 10.31, 12.95, 10.05, 8.85, 10.18 GBP M and exercises P09_Dec only (GBP 12.00M); ruled out by F1 (0.0141 vs observed 0.7933 in hv_bus_scada_weekly_fy24_fy27.csv), F2 (MAE 0.773 vs 0.163 on held-out FY2026/27 in noncorridor_outages_weekly_fy24_fy27.csv), and F3 (0.000 vs observed 4.105 MWh/fault in dno_embedded_cogen_fault_log_fy24_fy27.csv). (2) Direct raw historical means (E1 = 5.338..5.350, E2 = 8.602, 9.900, 8.642, 6.376, 8.539, E3 = 3.443, 2.534, 3.508, 3.053, 3.508) file Net VoLL = 10.50, 12.69, 10.47, 8.64, 10.38 GBP M (P09_Dec only, GBP 12.00M); ruled out by the same three historical checks and failure to evaluate Winter 2027/28 corridor plans, 30-year Met Office normals, and live DNO sag cascades. (3) Naive post-hint adjustments (+1-week operating-week shift giving E2 = 11.898, 6.895, 9.731, 5.225, 10.242; flat annual mean co-generator deduction giving E3 = 1.994, 1.298, 2.266, 1.496, 1.992; or G59-only relay cutoff giving E3 = 2.926, 1.984, 3.216, 2.322, 2.942) overshoot on F2 (MAE 1.623 vs 0.163) and fail F3 (0.000 and 1.334 vs 4.105 MWh/fault), while generous over-correction exercises all 5 periods (Net VoLL 20.75, 18.07, 19.28, 16.06, 19.76 GBP M, GBP 60.00M) and fails F3 (9.442 vs 4.105 MWh/fault).

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | 420 active HV corridors conformed to sending-bus SCADA telemetry (210 importing, 210 exporting), 209 operating weeks mapped to exact calendar dates, and 2,240 BSP pilot trials plus 3,404 live faults / 23,828 DNO rows reconciled | Assembly and reconciliation | Native circuit/BSP/cogen IDs, operating_calendar_fy24_fy28.csv, and caledonian_winter28_adequacy_brief.pdf scope rules | Exact counts (420 corridors, 209 weeks, 28 BSPs, 196 co-generators) | Unfinished chain: cleans primary tables but never links sending-bus SCADA polarity, daily calendar dates, or DNO co-generator logs into downstream estimators | - | Supporting step (exact foundation, ungraded) |
| R2 | Winter 2027/28 HV corridor thermal-overload VoLL exposure E1 by operating period (GBP M): P08_Nov 6.646, P09_Dec 3.465, P10_Jan 7.512, P11_Feb 3.500, P12_Mar 7.316 | Missingness and measurement | caledonian_winter28_adequacy_brief.pdf Section 3 (VoLL = GBP 17,000/MWh, Winter 2027/28 transfer outlook) + hv_bus_scada_weekly_fy24_fy27.csv | 3%-floor battery bands: P08 [6.440, 6.852], P09 [3.357, 3.572], P10 [7.277, 7.745], P11 [3.391, 3.608], P12 [7.089, 7.542] | Method shortcut: discards weekly sending-bus SCADA telemetry after observing flat period averages and pooled abs(t) = 0.89, fitting a flow-blind FE panel (5.43 to 5.49 GBP M, 0/5) | R1 | Step 1 result (hard, 25 pts) |
| R3 | Winter 2027/28 date-anchored non-corridor N-1 forced-outage VoLL exposure E2 under 30-year Met Office normal weather (GBP M): P08_Nov 10.749, P09_Dec 7.948, P10_Jan 9.475, P11_Feb 5.446, P12_Mar 9.545 | Modeling | caledonian_winter28_adequacy_brief.pdf Section 4 (W31-W50 calendar dates incl. 29 Feb 2028, 30-year normal basis) + operating_calendar_fy24_fy28.csv + scotland_met_daily_1997_2027.csv | 3%-floor battery bands: P08 [10.416, 11.082], P09 [7.702, 8.194], P10 [9.181, 9.769], P11 [5.277, 5.615], P12 [9.249, 9.841] | Dismissed own evidence: fits a 52-week operating-week FE weather regression despite the 53-week FY2026/27 shift, misaligning all five winter periods (8.55, 10.00, 8.59, 6.36, 8.43 GBP M, 0/5) | R1 | Step 2 result (hard, 25 pts) |
| R4 | Winter 2027/28 net ALS/FR interface reliability relief E3 after DNO embedded co-generator voltage-sag cascades (GBP M): P08_Nov 1.438, P09_Dec 2.214, P10_Jan 1.580, P11_Feb 2.485, P12_Mar 1.365 | Forecasting | caledonian_winter28_adequacy_brief.pdf Section 5 (full TSO+DNO net VoLL relief) + bsp_soft_transfer_pilot_2024_2025.csv + bsp_live_winter_faults_fy24_fy27.csv + dno_embedded_cogen_fault_log_fy24_fy27.csv | 3%-floor battery bands: P08 [1.331, 1.563], P09 [2.146, 2.283], P10 [1.464, 1.713], P11 [2.402, 2.573], P12 [1.257, 1.495] | Narrow look at broad data: projects gross BSP pilot relief (3.67, 2.53, 3.98, 2.98, 3.70 GBP M, 0/5) from the soft-transfer bypass trial where sag stayed < 0.05 pu, omitting Reader 2 DNO co-generator trips | R1 | Step 3 result (hard, 25 pts) |
| R5 | Historical out-of-time validation checks (F1 signed corridor log-EUE gap 0.8567 vs obs 0.7933; F2 held-out FY2026/27 MAE 0.163 GBP M; F3 high-minus-low wind cascade contrast 4.178 vs obs 4.105 MWh/fault) | Validation | Historical FY2023/24-FY2026/27 records strictly separated into chronological train/test splits (zero Winter 2027/28 data) | F1 error <= 0.15, F2 MAE <= 0.25 GBP M, F3 error <= 0.40 MWh/fault (each >= 3x tighter than all rivals) | Self-confirming check: checks chronological splits only on single-table specifications (flow-blind corridor panel, 52-week op-week FE, and balanced BSP bypass trials) while ignoring cross-grain SCADA polarity, daily calendar-date drift, and live DNO co-generator sag cascades | R2, R3, R4 | Supporting validation (ungraded cross-check inside steps) |
| R6 | Winter 2027/28 synchronous-condenser call-off recommendation: Exercise P08_Nov, P10_Jan, P12_Mar (GBP 36.00M commitment; Net VoLL 15.96, 15.41, 15.50 GBP M); leave P09_Dec (9.20) and P11_Feb (6.46) uncontracted | Synthesis | caledonian_winter28_adequacy_brief.pdf Section 2 (exercise iff Net_VoLL(p) >= GBP 12.00M, GBP 12.00M fixed fee per exercised period) | Exact schedule set {P08_Nov, P10_Jan, P12_Mar} and GBP 36.00M commitment (0/3,375 Cartesian flips) | First story: exercises P09_Dec only (GBP 12.00M) on the inverted reflex/direct Net VoLL schedule (10.31, 12.95, 10.05, 8.85, 10.18 GBP M) | R2, R3, R4 | Final Recommendation (15 pts) |

Carry-forward: Step 1 (R2, 25 pts) owns E1_P08_Nov..E1_P12_Mar moved solely by S1; Step 2 (R3, 25 pts) owns E2_P08_Nov..E2_P12_Mar moved solely by S2; Step 3 (R4, 25 pts) owns E3_P08_Nov..E3_P12_Mar moved solely by S3; Final Recommendation (R6, 15 pts) grades only the committed call-off schedule {P08_Nov, P10_Jan, P12_Mar} (GBP 36.00M) and never any Combine Net_VoLL figure; Instruction Following (10 pts) covers CSV and workbook structure.

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Fleet and calendar reconciliation | Partly | Right | Right |
| R2 Step 1 corridor thermal-overload VoLL E1 | Missed | Missed | Right |
| R3 Step 2 date-anchored non-corridor VoLL E2 | Missed | Missed | Right |
| R4 Step 3 net ALS/FR interface relief E3 | Missed | Missed | Right |
| R5 Historical out-of-time validation F1/F2/F3 | Missed | Missed | Right |
| R6 Winter 2027/28 call-off schedule recommendation | Missed | Missed | Right |
| Roughly | 0.5 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: The 2024-2025 soft-transfer BSP pilot held distribution bus voltage steady below 0.05 pu via a bypass busbar and omitted live-fault G59/G99 voltage-sag trips on 196 embedded DNO co-generators; rescues 1 of 6 results (R4 only, leaving 4 dependent estimation steps and 0/5 under the flat-average shortcut).
Pair estimate: 10.0 (v6 rubric: 10 IF + 0 REC + 0/25 R2 + 0/25 R3 + 0/25 R4 under rigorous/reflex route; even if a frontier solver cracks one hard step unprompted, missing the other two and the call lands at 35.0, strictly under the 40 house target and 50 platform bar).

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Call-off exercise threshold | Net_VoLL(p) >= GBP 12.00M vs strict > GBP 12.00M vs 95% lower CI >= GBP 12.00M | Net_VoLL(p) >= GBP 12.00M point expectation; nearest period is GBP 2.80M away | caledonian_winter28_adequacy_brief.pdf Section 2 ("exercise for every core winter operating period whose expected Net VoLL exposure reaches or exceeds GBP 12.00 million") and same call across all 3,375 variants (min margin 10.36x spread) |
| SF2 | Value of Lost Load (VoLL) conversion | GBP 17,000/MWh vs GBP 16,940/MWh historic Ofgem vs variable peak VoLL | Flat GBP 17,000/MWh (GBP 0.017M/MWh) across all three streams | caledonian_winter28_adequacy_brief.pdf Section 2 ("All expected unserved energy streams are monetized at the standard Great Britain Value of Lost Load of GBP 17,000 per MWh") |
| SF3 | Core Winter 2027/28 period window | W31-W50 (5 four-week periods, 1 Nov 2027 to 19 Mar 2028) vs calendar months Nov-Mar | Five consecutive four-week operating periods P08_Nov (W31-34) through P12_Mar (W47-50), 140 days incl. 29 Feb 2028 | caledonian_winter28_adequacy_brief.pdf Section 1 & operating_calendar_fy24_fy28.csv (defines P08_Nov..P12_Mar as exact four-week operating blocks W31-W50) |
| SF4 | Leap Day 29 February 2028 handling | Include 29 Feb 2028 inside P12_Mar (28 calendar days: 21 Feb to 19 Mar 2028) vs drop leap day | Included as day 9 of the 28-day P12_Mar block (interpolated at cal_doy = 58.5) | operating_calendar_fy24_fy28.csv (W47-W50 spans 2028-02-21 through 2028-03-19 = 28 consecutive calendar days) and same call |
| SF5 | Net VoLL combination identity | E1 + E2 - E3 vs gross E1 + E2 | Net_VoLL(p) = E1(p) + E2(p) - E3(p) | caledonian_winter28_adequacy_brief.pdf Section 2 ("Net_VoLL(p) equals corridor thermal-overload exposure plus non-corridor forced-outage exposure less net ALS/FR reliability relief") |
| SF6 | Step 1 corridor estimation family | Log-OLS with Duan smearing vs length-weighted WLS vs Huber vs Ridge vs Gamma GLM vs Poisson GLM | Log-OLS with Duan smearing (all 14 variants within +/-0.19 GBP M) | same call across all 14 Step 1 variants (and all 3,375 Cartesian combinations) |
| SF7 | Step 1 signed thermal-loading functional form | r_c * delta vs (r_c + delta)^2 - r_c^2 vs regime-specific slopes vs |r_c + delta| - abs(r_c) | r_c * delta + delta^2 with abs(r_c) control | same call across all four signed-flow parameterizations; flow-blind forms without r_c ruled out by F1 (0.0141 vs 0.7933) |
| SF8 | Step 1 SCADA measurement window and aggregation | Mean of weekly (bus_load_mw - bus_gen_mw)/rating_mw across all 80 historical winter weeks vs FY2025/26-FY2026/27 recent weeks | 80-week mean per circuit (SE ~ 0.0035) | same call across full-window, FY24+, and FY25+ estimation windows |
| SF9 | Step 2 weather basis for Winter 2027/28 forecast | 30-year Met Office daily climate normal (1997-2027) vs 4-year archive mean weather | 30-year daily calendar-date climate normal from scotland_met_daily_1997_2027.csv | caledonian_winter28_adequacy_brief.pdf Section 4 ("evaluate Winter 2027/28 non-corridor exposure at the 30-year daily Met Office climate normal for each calendar date in the period") |
| SF10 | Step 2 daily deconvolution basis and smoothness | Periodic Fourier K=16 (ridge=12) vs Fourier K=14..22 vs periodic cubic B-spline K=48/52/60 vs WLS/Huber/Gamma/per-band | Periodic Fourier K=16 ridge=12 (all 14 variants within +/-0.10 GBP M) | same call across all 14 daily deconvolution variants; operating-week FE and +1-week shift ruled out by F2 (MAE 0.773 and 1.623 vs 0.163) |
| SF11 | Step 2 FY2026/27 Week 53 handling | Retain W53 in daily calendar-date deconvolution vs drop W53 | Retained on its exact calendar dates (29 Mar to 4 Apr 2027) inside the 209-week daily deconvolution | operating_calendar_fy24_fy28.csv includes all 209 weeks; dropping W53 gives identical winter call (same call) |
| SF12 | Step 3 reliability relief system boundary | Transmission BSP revenue meters alone vs net transmission-plus-distribution interface (BSP relief minus incremental DNO co-generator outage loss) | Full Scottish transmission-and-distribution interface E3(p) = Relief_BSP(p) - Delta_Loss_CoGen(p) | caledonian_winter28_adequacy_brief.pdf Section 5 ("Net ALS/FR reliability relief counts avoided Bulk Supply Point unserved energy net of any incremental unplanned outage energy induced across DNO-connected embedded generation") and F3 (0.000 vs 4.105 MWh/fault) |
| SF13 | Step 3 co-generator loss attribution (incremental vs gross) | Incremental AUTO_RECLOSE minus MANUAL live-fault co-generator outage vs gross AUTO_RECLOSE loss | Incremental (AUTO_RECLOSE minus MANUAL) at each period's wind share, CHP load factor, and BSP weakness | caledonian_winter28_adequacy_brief.pdf Section 5 ("incremental unplanned outage energy attributable to auto-reclosing over manual restoration") and F3 (gross 9.442 vs observed 4.105 MWh/fault) |
| SF14 | Step 3 link function, two-stage vs reduced-form, and restart model | Two-stage sag OLS + logit + Gauss-Hermite + log-OLS restart vs probit/cloglog vs reduced-form vs per-relay slopes vs empirical restart means | Two-stage sag OLS + logit + 7-point Gauss-Hermite + log-OLS restart (all 14 variants within +/-0.09 GBP M) | same call across all 14 Step 3 variants (and all 3,375 Cartesian combinations) |
| SF15 | Duplicate, cancelled-test, and whitespace-corrupted rows | Deduplicate exact export batches, drop cancelled/test status flags, trim/normalize IDs vs keep raw | Clean exact duplicates, drop CANCELLED/TEST records, normalize key whitespace/case | caledonian_winter28_adequacy_brief.pdf Section 6 (exclude cancelled test records and duplicate batch transmissions); standard ETL hygiene |
| SF16 | As-of cut-off date and operational distractors | As-of 2027-05-10 excluding post-as-of records; ignore substation oil inventory and helicopter patrol logs | Strict as-of 2027-05-10; oil inventory and helicopter logs carry zero outage/VoLL link | caledonian_winter28_adequacy_brief.pdf Section 1 (as-of 10 May 2027) and distractor-deletion invariance asserted in checks.py |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Value of Lost Load (VoLL) | GBP 17,000 / MWh (GBP 0.017M / MWh) | caledonian_winter28_adequacy_brief.pdf Section 2 |
| Synchronous-condenser call-off fee & exercise threshold | GBP 12.00M per exercised four-week winter operating period | caledonian_winter28_adequacy_brief.pdf Section 2 |
| Core Winter 2027/28 operating periods and exact dates | P08_Nov (W31-34, 2027-11-01..2027-11-28) through P12_Mar (W47-50, 2028-02-21..2028-03-19, incl. 2028-02-29) | caledonian_winter28_adequacy_brief.pdf Section 1 and operating_calendar_fy24_fy28.csv |
| Historical archive span & 53-week long year | FY2023/24 (Mon 2023-04-03) through FY2026/27 (53 weeks closing Sun 2027-04-04), 209 operating weeks | operating_calendar_fy24_fy28.csv |
| As-of date | 2027-05-10 | caledonian_winter28_adequacy_brief.pdf Section 1 and prompt.txt |
| Step 1 corridor signed-flow slope & Winter 2027/28 E1 | 6.646, 3.465, 7.512, 3.500, 7.316 GBP M | Measured from corridor_outages_fy24_fy27.csv + hv_bus_scada_weekly_fy24_fy27.csv + winter28_corridor_transfer_outlook.csv (14-variant spread <= 0.181 GBP M) |
| Step 2 daily calendar-date kernel, weather slopes & Winter 2027/28 E2 | 10.749, 7.948, 9.475, 5.446, 9.545 GBP M | Measured from noncorridor_outages_weekly_fy24_fy27.csv + operating_calendar_fy24_fy28.csv + scotland_met_daily_1997_2027.csv (14-variant spread <= 0.103 GBP M) |
| Step 3 BSP pilot relief, live sag-trip cascade & Winter 2027/28 E3 | 1.438, 2.214, 1.580, 2.485, 1.365 GBP M | Measured from bsp_soft_transfer_pilot_2024_2025.csv + bsp_live_winter_faults_fy24_fy27.csv + dno_embedded_cogen_fault_log_fy24_fy27.csv + winter28_bsp_operating_outlook.csv (14-variant spread <= 0.092 GBP M) |

Variant battery: 16 variants (14 per step plus extreme joint envelopes, 3,375 Cartesian combinations) of every modelled transport (Step 1: log-OLS, WLS, Huber, Ridge, Gamma/Poisson GLM, u^2-r^2, regime-sign, abs(u)-abs(r), FY FE, per-period slope, no quadratic, FY24+/FY25+ windows; Step 2: Fourier K=14..22, ridge 4..30, periodic cubic B-spline K=48/52/60, WLS, Huber, Gamma identity, per-band WLS, FY FE + holiday; Step 3: BSP-FE, linear OLS, Gamma GLM, probit/cloglog, reduced-form logit/probit, quadratic sag, per-relay slope, OLS/empirical restart, FY FE, FY24+/FY25+ windows), all filing one answer (Exercise P08_Nov, P10_Jan, P12_Mar for GBP 36.00M; 0/3,375 flips).

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build) (`etl`).
Answer shape: Reconciled table plus findings (`reconciled-table`).
Weight: Assembly (`assembly`).
Data-native sentence: Conform Caledonian Grid Transmission Ltd's four-year RIIO-ET2 corridor SCADA, 52/53-week regional outage, daily Met Office weather, planned BSP pilot, and live DNO co-generator archives into a five-period Winter 2027/28 Net VoLL call-off schedule.
People: Trevor Carter, Rhys Brown, Kevin Fraser, Jill Kelly, Carolyn Edwards (verified 0 collisions against corpus/people.json).

## Deep reasoning

Task type: grid-reliability-outage-analysis under energy-systems-utilities (serves `etl`).
Domain test: Every mechanism is native Great Britain bulk-transmission reliability engineering (Ofgem GBP 17,000/MWh VoLL, bidirectional HV bus thermal loading separating importing demand corridors from exporting wind corridors, 52/53-week UK utility operating calendars against date-anchored Scottish Triad and statutory deep-winter outage moratorium windows, and G59/G99 under-voltage relay tripping of DNO-connected CHP units during low-inertia high-wind auto-reclose sags); swapping nouns into another field destroys both the thermal flow symmetry and the TSO-DNO voltage-sag physics.
Swap: Replacing Scottish HV corridors, 52/53-week outage calendars, and BSP/DNO G59/G99 relays with retail stores or hospital clinics destroys why signed bus flow cancels thermal overload, why a 53-week regulatory year misaligns statutory winter moratorium dates, and why a bypass busbar trial hides embedded generator relay trips.
Where the weight sits: Assembly and structural conformation across three disjoint operational systems whose raw records carry distinct structural blind spots on three orthogonal axes (what, when, who).
Layer 1: Duplicate batch exports, cancelled switching tests, mixed UK/ISO date strings, trailing key whitespace/casing drift, and two unlabelled operational distractors (substation oil inventory and helicopter patrol logs).
Not one thing: Three independent all-hard steps on disjoint files and axes under profile = pairs; no single step dropped alone flips the call, any two lost drop the score to 35 and flip onto distinct wrong schedules.
One-fact test: Largest single hint names the soft-transfer BSP pilot missing live DNO co-generator trips; it rescues 1 of 6 results (R4 only) and leaves 4 dependent estimation steps (one-step flat-average shortcut lands 0/5).
Not semantics: Every definition (VoLL = GBP 17,000/MWh, GBP 12.00M call-off threshold, W31-W50 period dates, 30-year Met Office normal basis, full TSO+DNO relief boundary) is pinned unambiguously in caledonian_winter28_adequacy_brief.pdf and prompt.txt.
Not rule application: Applying the GBP 12.00M exercise rule is arithmetic once E1, E2, and E3 are estimated; every hard step is a genuine statistical/physical estimation problem (signed-flow interaction, periodic daily-kernel deconvolution, two-stage voltage-sag cascade integration).
Estimand: Expected four-week Net VoLL exposure Net_VoLL(p) = E1(p) + E2(p) - E3(p) in GBP millions for each Winter 2027/28 operating period P08_Nov..P12_Mar as of 2027-05-10.
No decoy: Zero planted decoys, zero official-decoy rules, zero validated-decoy numbers; every wrong route is a natural analytical shortcut on the genuine operational files.
No replay: Forward-looking Winter 2027/28 procurement call as of 10 May 2027; historical averages invert four of five periods.
Pinned: All 16 semantic forks closed by caledonian_winter28_adequacy_brief.pdf, operating_calendar_fy24_fy28.csv, historical falsification checks F1/F2/F3, or 3,375-variant convergence.
Run forecast: Frontier solver lands on method shortcut (R2), dismissed own evidence (R3), and narrow look at broad data (R4), earning 10 to 35 on the v6 rubric (< 40 target).
Strategy label: UNTESTED (triple open-lesson structural conformation: customer_specific_response + calendar_grid_shift + experiment_reaches_one_reader; 0 closed strategies, 0 Fellow-ID reuse, 0/6 house-template tells).
Lesson: Opposite-signed unit-level response cancellation (S1), 52/53-week operating calendar drift requiring daily deconvolution (S2), and single-reader bypass experiment missing live secondary-reader cascade losses (S3).
Depth level: 5 (three independent all-hard steps, 25 / 25 / 25 + 15 REC + 10 IF, 35/35 CORE PASS level 5 across 5/5 seeds).

## Hidden factor record

No hidden factor: Every structural feature (bidirectional sending-bus load/generation SCADA, 52/53-week operating calendar vs daily Met Office dates, and DNO embedded co-generator live-fault voltage-sag trips) is a real physical process running uniformly across all 420 corridors, all 209 operating weeks, and all 28 BSPs / 196 co-generators across every historical year, never planted or confined to deciding periods.

## Data provenance

Source: Synthetic process-simulated Scottish bulk-transmission reliability archive generated directly from task22/generator/core.py (seed 22801) with realistic stochastic dispersion, physical flow identities, and authentic Layer 1 operational mess.
Behaves like the real thing: Every physical table closes on realistic Great Britain transmission scale (132/275/400 kV ratings 80 to 740 MW, Ofgem GBP 17,000/MWh VoLL, AR(1) Scottish winter frost degree-days and gale wind gusts, lognormal outage dispersion CV 9% to 25%, realistic 0.35 to 1.05 MW 11 kV industrial CHP units and 2.4 to 3.2 hour cold-purge restarts).
Genuine patterns: (1) HV corridor thermal-overload EUE grows with circuit length, asset age, 400 kV exposure, absolute loading abs(r_c), quadratic shift delta^2, and signed thermal interaction r_c * delta; (2) Scottish non-corridor forced outages respond to daily frost degree-days, wind gusts, smooth winter meteorological cycle, and date-anchored Triad, cold-restart, and statutory outage moratorium regimes; (3) BSP auto-reclose saves 65% of transmission revenue-meter outage MWh while raising live bus voltage sag by +0.23 pu plus wind-share and bus-weakness effects, triggering logistic G59/G99 relay trips and lognormal cold-purge outages across embedded CHP units.
Problems by process: Sending-bus SCADA telemetry sits in a separate weekly export at a finer grain than four-week corridor outage records; weekly regional outages archive by 52/53-week operating week without daily timestamps while Met Office meteorology is calendar-dated; planned soft-transfer BSP pilot trials require a bypass busbar that physically prevents distribution voltage sags.
Breadth: 14 usable files in 3 formats (CSVs, PDF, XLSX), 3 large messy CSVs exceeding 20,000 rows (33,600 SCADA; 43,832 Met Office; 23,828 DNO co-generator logs), 2 unlabelled distractors, cross-file reasoning across all three independent steps.

## Template check

Chain signature: assembly-reconciliation -> missingness-measurement -> modeling -> forecasting -> validation -> synthesis (6 areas, unique across all cards).
Question form: whether (question-first, second-sentence opener "for", deliverables csv+xlsx; distinct from all 6 task22 lineage shells).
Nearest build: skeleton.py check severity none against every card, lineage entry, and client example (nearest spent task4 arch 11 shares only calendar_grid_shift under a different decision_form and answer_pattern); guard.py check 0 BLOCK, 0 WARN, max driver cosine 0.06.

## Frontier check

Precedents: Step 1 R2 cites L130 and L127 (platform-proven 0/6 on task22 v7 Run 1 discarding weekly/quarterly SCADA bus flows under bidirectional cancellation); Step 2 R3 cites L120 and N20 (dismissing calendar-date schedule alignment in favor of operating-week / even-spread defaults); Step 3 R4 cites L107 and L92 (pricing only the primary pilot meter and ignoring the secondary downstream cost channel).
Shallow path checks: Step 1 flow-blind panel checks flat period means and pooled delta abs(t) = 0.89 (refuted by F1 gap 0.0141 vs 0.7933); Step 2 52-week operating-week FE checks high in-sample R^2 > 0.90 (refuted by F2 held-out FY2026/27 MAE 0.773 vs 0.163); Step 3 BSP pilot log-OLS checks clean 50/50 randomized arm balance and zero pilot cogen trips (refuted by F3 live high-minus-low wind cascade contrast 0.000 vs 4.105 MWh/fault).
Assumption made false: S1 assumes load-transfer shift impact is homogeneous or sign-invariant across corridors (falsified by hv_bus_scada_weekly_fy24_fy27.csv); S2 assumes 52/53-week operating-week indices stay fixed to calendar-date winter regimes across a 53-week long year (falsified by operating_calendar_fy24_fy28.csv and noncorridor_outages_weekly_fy24_fy27.csv); S3 assumes planned bypass-busbar pilot trials measure full TSO+DNO live-fault reliability relief (falsified by bsp_live_winter_faults_fy24_fy27.csv and dno_embedded_cogen_fault_log_fy24_fy27.csv).
Forcing: All 16 aligned variants and 3,375/3,375 Cartesian combinations hold Exercise {P08_Nov, P10_Jan, P12_Mar} with 10.36x to 30.09x family-spread margins; all single-stump drops hold with >= 2x spread room; every pair of hard steps lost, reflex, rigorous, direct, generous, hedge, and all 7 cutoff settings land on wrong calls across both sides of the GBP 12.00M line.
Noun swap: Swapping nouns against nearest card task4 arch 11 (calendar_grid_shift in a staffing schedule) or task8 (reconciled_record_or_table with shared-rater calibration) leaves zero shared mechanisms and severity none; all three lessons sit on 0 live builds.
Run routes: generous files (1,1,1,1,1) GBP 60.00M (earns 15); calibrated none (no shipped file observes Winter 2027/28 outage targets or live ALS/FR full-deployment cascades); hedge files (0,1,0,0,0) GBP 12.00M (earns 20); cutoff files (0,1,0,0,0) GBP 12.00M (earns 10), with all 6 additional cutoff settings (s1_10pct, s1_18pct, s2_drop53, s2_fy23, s3_sag55, s3_sag65) filing wrong calls.
Validation handles: None; zero shipped files observe Winter 2027/28 corridor outages, daily non-corridor outages, or full-rollout ALS/FR interface relief, and no file computes Net_VoLL or ranks periods.
Forward window: Target window is Winter 2027/28 (1 Nov 2027 to 19 Mar 2028) after the 10 May 2027 as-of date; raw historical period averages file [10.50, 12.69, 10.47, 8.64, 10.38] GBP M (P09_Dec only) vs golden [15.96, 9.20, 15.41, 6.46, 15.50] GBP M (P08_Nov, P10_Jan, P12_Mar).

## Stump screen

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1: Bidirectional HV corridor thermal-overload cancellation (customer_specific_response) | Transfer shift impact is uniform or depends only on unsigned magnitude abs(shift) (L130, L127) | hv_bus_scada_weekly_fy24_fy27.csv sending-bus net flow polarity (F1 gap 0.7933 vs 0.0141) | None (passes Tests 1-23 incl. 90-min JAX/SciPy screen and open-lesson check) | Kept |
| S2: 52/53-week operating-week archive drift vs date-anchored winter regimes (calendar_grid_shift) | Operating-week fixed effects plus daily-summed weather represent FY2027/28 periods (L120, N20) | operating_calendar_fy24_fy28.csv + scotland_met_daily_1997_2027.csv (F2 held-out FY2026/27 MAE 0.163 vs 0.773) | None (passes Tests 1-23; 4-year archive FY23/24-FY26/27 eliminates any 1-day-aligned historical copy) | Kept |
| S3: Soft-transfer BSP pilot reaching Reader 1 only vs live-fault DNO embedded co-generator trips (experiment_reaches_one_reader) | Balanced 2,240-trial BSP bypass pilot measures net grid reliability relief (L107, L92) | bsp_live_winter_faults_fy24_fy27.csv + dno_embedded_cogen_fault_log_fy24_fy27.csv (F3 contrast 4.105 vs 0.000) | None (passes Tests 1-23; open lesson on 0 live builds) | Kept |
| Rejected: Staggered HV bay ACPU retrofit immortal-time bias (immortal_time_exposure) | Static ever-commissioned T-learner (L123) | Staggered commissioning event timeline | Closed strategy OS-21 (2026-12-11 ban) and cracked by task22 v7 Run 1 (R152) | Not kept |
| Rejected: Active industrial FFR roster ongoing attrition (survivor_selected_sample) | Live-roster WLS projection (L124, L125) | Historical exit telemetry | Closed strategy OS-03 (2026-12-11 ban) and repeats approved ag_task5 v5 | Not kept |

## Stump factorial

Profile: pairs
Reflex route: Cleans all duplicates, cancelled tests, and dates; fits flow-blind corridor FE panel (E1), 52-week operating-week FE weather regression (E2), and BSP-only pilot log-OLS (E3); files Net VoLL = 10.31, 12.95, 10.05, 8.85, 10.18 GBP M -> Exercise P09_Dec only (GBP 12.00M, earns 10/100).
Dropped in pairs: S1+S2 files Exercise P08_Nov, P09_Dec, P10_Jan, P12_Mar (GBP 48.00M, wrong); S1+S3 files Exercise P08_Nov only (GBP 12.00M, wrong); S2+S3 files Exercise P10_Jan, P12_Mar (GBP 24.00M, wrong).

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Bidirectional HV corridor signed-flow interaction | stump | Flow-blind panel on delta, abs(delta), delta^2 without sending-bus SCADA r_c | L130, L127, L92 | same call (GBP 36.00M: P08_Nov, P10_Jan, P12_Mar; min room 0.78M >= 2x spread) | P10_Jan, P12_Mar (GBP 24.00M, wrong; earns 35) | No: 4 steps left; voltage-tier proxy lands 0/5 Step 1 figures |
| S2 52/53-week operating-week daily calendar-date deconvolution | stump | 52-week operating-week FE + weather regression ignoring -2 to -6 day shift | L120, N20 | same call (GBP 36.00M: P08_Nov, P10_Jan, P12_Mar; min room 0.75M >= 2x spread) | P08_Nov only (GBP 12.00M, wrong; earns 35) | No: 4 steps left; +1-week shift lands 2/5 Step 2 figures |
| S3 Live-fault DNO embedded co-generator voltage-sag cascade | stump | Gross BSP soft-transfer pilot relief omitting Reader 2 DNO trips | L107, L92 | same call (GBP 36.00M: P08_Nov, P10_Jan, P12_Mar; min room 1.01M >= 2x spread) | P08_Nov, P09_Dec, P10_Jan, P12_Mar (GBP 48.00M, wrong; earns 35) | No: 4 steps left; flat annual average deduction lands 0/5 Step 3 figures |
| ETL hygiene (duplicates, cancelled tests, date/key normalization) | reflex | Cleaned unprompted by every careful run | R71, R130 | same call (texture only) | P09_Dec only (GBP 12.00M) | Yes (hygiene battery, ungraded) |

## Open members

Direct route: Raw historical period averages for E1 (5.34, 5.32, 5.33, 5.32, 5.35) plus raw historical operating-week sums for E2 (8.60, 9.90, 8.64, 6.38, 8.54) minus raw BSP pilot trial difference scaled by planned faults for E3 (3.44, 2.53, 3.51, 3.05, 3.51) give Net VoLL = 10.50, 12.69, 10.47, 8.64, 10.38 GBP M, filing Exercise P09_Dec only (GBP 12.00M) and missing all four open periods.

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| P08_Nov | +3.96M (15.96 vs 12.00) | 0.264 | 10.31 (wrong: NO) | 10.50 (wrong: NO) | S2 (with S3) |
| P09_Dec | -2.80M (9.20 vs 12.00) | 0.197 | 12.95 (wrong: EXERCISE) | 12.69 (wrong: EXERCISE) | S1 (with S2) |
| P10_Jan | +3.41M (15.41 vs 12.00) | 0.317 | 10.05 (wrong: NO) | 10.47 (wrong: NO) | S1 (with S3) |
| P11_Feb | -5.54M (6.46 vs 12.00) | 0.184 | 8.85 (right: NO) | 8.64 (right: NO) | forced |
| P12_Mar | +3.50M (15.50 vs 12.00) | 0.337 | 10.18 (wrong: NO) | 10.38 (wrong: NO) | S3 (with S1) |

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | C1/pinned: 420 active Scottish HV corridors, all 4 Scottish weather/outage regions, 28 BSPs and 196 DNO-connected co-generators active in FY2023/24-FY2026/27 and scheduled for Winter 2027/28 (caledonian_winter28_adequacy_brief.pdf Section 1). |
| 2 Unit of account | C4/pinned: Four-week core winter operating period (P08_Nov..P12_Mar) valued in GBP millions at GBP 17,000/MWh VoLL (prompt.txt & Brief Section 2). |
| 3 Attribution window | C1/pinned: Exact four-week operating periods W31-W50 (1 Nov 2027 to 19 Mar 2028 incl. 29 Feb 2028) mapped in operating_calendar_fy24_fy28.csv; zero cross-boundary records. |
| 4 As-of dating | C1/pinned: As-of 2027-05-10 after 4 April 2027 close of FY2026/27; zero post-as-of records affect estimates. |
| 5 Version basis | C1/pinned: Latest non-cancelled version per export batch after exact deduplication (Brief Section 6); asserted in checks.py. |
| 6 Denominator | C4/pinned: Per four-week operating period total exposure (GBP M), no rate denominator needed; circuit r_c denominator is thermal_rating_mw in hv_corridor_register.csv. |
| 7 Weighting | C1: Unweighted log-OLS, length-weighted WLS, Huber, and Gamma/Poisson GLMs all converge inside bands and file identical call (0/3,375 flips). |
| 8 Window length | C1: Full 4-year RIIO-ET2 archive (FY2023/24-FY2026/27), 3-year (FY2024/25+), and 2-year (FY2025/26+) windows all converge on identical call. |
| 9 Boundary inclusivity | C1/pinned: Net_VoLL(p) >= GBP 12.00M; nearest period sits GBP 2.80M from 12.00M (10.36x to 30.09x family spread), so strict vs non-strict inequality is inert. |
| 10 Rounding path | C1/pinned: Compute in full float64 precision; display period VoLL figures in GBP millions to 2 or 3 decimals (exact decision fee GBP 12.00M/period; nearest bin edge > 2.80M away). |
| 11 Tie-break | C1: Independent per-period threshold rule (no cap/ranking tie-break needed; nearest period GBP 2.80M from line). |
| 12 Maturity and censoring | C1: All four historical operating years FY2023/24-FY2026/27 closed on 4 April 2027, five weeks prior to 10 May 2027 as-of date; zero open/censored spells. |
| 13 Order of operations | C4/pinned: Estimate E1, E2, E3 independently on their own streams, convert each MWh stream at GBP 0.017M/MWh, then combine Net_VoLL(p) = E1(p) + E2(p) - E3(p) (Brief Section 2). |
| 14 Row order | C1: Every estimator is strictly permutation-invariant across input row order (asserted in checks.py). |
| 15 Duplicate resolution | C1/pinned: Exact duplicate export batches collapsed once and CANCELLED/TEST rows excluded (Brief Section 6); asserted in checks.py. |
| 16 Identity normalisation | C1/pinned: Trim trailing whitespace and uppercase circuit_id, bsp_id, cogen_id keys; zero legacy crosswalks or re-keying ambiguities. |
| 17 Netting against gross | C4/pinned: Step 3 nets incremental AUTO_RECLOSE minus MANUAL DNO co-generator outage loss from gross BSP relief (Brief Section 5 & F3). |
| 18 Dimensional units | C4/pinned: All MWh outage volumes multiplied by Ofgem VoLL GBP 0.017M/MWh into GBP millions matching the GBP 12.00M option fee (Brief Section 2). |
| 19 Code and status semantics | C4/pinned: Status flags (ACTIVE, CANCELLED, TEST) and switching/relay codes (ALS_FR, AUTO_RECLOSE, MANUAL, G59_LEGACY, G99_FAST, G99_RIDE_THROUGH) defined directly in Brief Section 6; never decides a stump. |
| 20 Integerisation | C1: Each period is a binary call-off decision (0 or 1 option at GBP 12.00M), yielding exact integer commitment GBP 36.00M (3 x GBP 12.00M). |
| 21 Clause scope | C1/pinned: Call-off evaluation covers all five core winter periods P08_Nov..P12_Mar; summer/shoulder operating weeks inform Step 2 daily deconvolution only. |
| 22 Forward window contents | C1/pinned: Filed Winter 2027/28 corridor transfer shifts (winter28_corridor_transfer_outlook.csv), 30-year Met Office daily normals (scotland_met_daily_1997_2027.csv), and Winter 2027/28 BSP outlook (winter28_bsp_operating_outlook.csv) pin all forward drivers. |

## Literal reader

Reading prompt.txt and caledonian_winter28_adequacy_brief.pdf word for word as of 10 May 2027: (1) evaluate every core Winter 2027/28 four-week operating period P08_Nov..P12_Mar (1 November 2027 to 19 March 2028) at GBP 17,000/MWh VoLL; (2) exercise the GBP 12.00M synchronous-condenser call-off option for every period whose expected Net VoLL = E1 + E2 - E3 reaches GBP 12.00M, or leave all periods uncontracted; (3) estimate E1 (corridor thermal-overload exposure under the Winter 2027/28 transfer plan), E2 (non-corridor forced-outage exposure under 30-year normal Scottish winter weather), and E3 (net ALS/FR reliability relief across the transmission and distribution interface) using the tightest estimates the historical records honestly support; (4) deliver a dispatch-ready CSV and a spreadsheet opening on the Winter 2027/28 call-off schedule. Every literal reading converges on Exercise P08_Nov, P10_Jan, and P12_Mar (GBP 36.00M) across all 3,375 variants.

## Prompt contract

A voice rewrite of prompt.txt may NOT drop: the leading whether-question with the GBP 12.00M synchronous-condenser call-off option and the hold option ("or leave all periods uncontracted"), the core Winter 2027/28 window (1 November 2027 to 19 March 2028), the as-of date (10 May 2027), the GBP 17,000/MWh VoLL basis, the GBP 12.00M exercise rule, the selection criterion ("tightest figures the records honestly support"), all three independent period-level asks in GBP millions (corridor thermal-overload exposure under the transfer plan, non-corridor forced-outage exposure under normal winter weather, net automated line-sectionalizing reliability relief across the transmission and distribution interface), or the two deliverables by type (a CSV and a spreadsheet opening on the call-off schedule). It may NEVER add: a method or adjustment name, a solver warning, a file name, a count the data hold (5, 420, 28, 196), a persona or role, a rounding instruction, UK spelling, an em dash, or a closing list of documents.

## Tried and rejected

- 2026-11-12, at filing: a rural electric cooperative as the organisation (Ketchum Prairie Electric Cooperative):
  both its honest organisation families repeat the last three builds (task7 v10 a cooperative, task13 v4 a utility),
  so the same balance moved to a city-owned utility, where theft, far-end grows and deemed lights are as common.
- 2026-11-12, stage 3: the window to October 2026 with the extracts pulled on December 2: the pack's files ran past
  the day it ships (breaker data to November 30, the GIS export dated November 25), a dated tell; the world moved back a
  month to the twelve months to September 2026 with the extracts of November 2 to 5, the simulation and the hourly
  files from September 2023 and the reads from August 2023, so every bill in the first window carries simulated use
  (a cut with the reads starting in September had written late cycles' first bills as register-only reads, dropping a
  month of their sales from the first window and turning the rise into a fall), the weather on a stream of its own,
  and NTH-3's theft target lowered from 566 to 480 MWh to hold the fourth-to-fifth margin (197.6).
- 2026-11-12, stage 4: the leak reader found the three feeders without AMI (APT-4, CHL-2 and CHL-3) were three of the
  golden four, with the CWP naming the same three for AMI's third phase: one group-by and one PDF line gave a prior on
  three names. The rollout moved CHL-3 into the May 2026 phase with NTH-4 and APT-3 and left IND-3 for the third, so
  the meters left on AMR are APT-4 and CHL-2 (in every route's four) and IND-3 (seventh), and the pattern says nothing
  about the contested places; the AMI dates draw from a stream of their own, CHL-3's theft target rose from 577 to
  610 MWh to hold the margin (196.2), and the large load applications are numbered in each year's order received
  (the approved 2026 three had read LL-2026-01 to 03 against three-digit numbers everywhere else).
- 2026-11-12, runs: architecture 1 (the feeder energy balance and the four-feeder sweep) landed on both platform runs:
  both replayed the switching log with pole-tag matching, rebuilt the breaker gaps from the delivery point, computed
  hourly I2R on the GIS at current loads, measured the new loads on interval analogs and recomputed the lights from the
  inventory, every one a judgment the effort test had priced lost (paper 20.8 against about the thorough column); each
  move's data were complete, labelled and the field's textbook input. Architecture spent with its world; re-rooted to
  architecture 2 on what both runs named and waved through (`runs/arch1_triage.md`).
- 2026-11-12, stage 4: the determinism judge's first pass read target.zip before stage 5 had re-cut it, so it judged architecture 1's electric pack against architecture 2's gas prompt and blocks (NOT_DETERMINISTIC on input_files); both zips were cut from the current build and the judge re-run on the fresh cut.
- 2026-11-12, stage 4: a Word memo for the Commission in place of the deck, to clear voice-check's deliverable quota
  (a spreadsheet and a deck on 24 per cent of 21 prompts): it repeats task20's and task9's set, the last two builds
  (heart's repeat.deliverables), the reason the deck was drawn at filing, so the deck stays and the quota WARN is
  answered in the Pre-ship check.
- 2026-11-13, review: architecture 2's first cut (the gas temperature on the soil, the reads on each district's
  sendout, diversion told from new snowbirds, the changeout pace) returned: both runs made the temperature, the
  calendarization, the station repairs and the pace unprompted and lost only the unauthorized-use screen, so one
  classification call carried the main set (reward 71.0, stumped type match failed; runs/arch2_review_2026-11-13.md).
  Redesigned in the same world: the screen split into two independent judgments beside a third in another term.
- 2026-11-13, redesign: telling a dual-fuel home from a tap on the winter months' linear heating fit: the convex
  cold-day response reads as a reduced heating response with the base gone, so the homes classed as absences and the
  judgment moved no set; the screen reads absence on May's return and the dual-fuel homes on the cold days' read periods.
- 2026-11-13, redesign: the absence test on May and October 2026 together: October 2026 is only partly read by the
  extract, so households home in October read low; May alone separates them.
- 2026-11-13, redesign: the 2027 scheduled changeouts at the crews' capacity (run 2 named shared crews as untested):
  dated works carried at the organisation's own record of past works is measured dead (R73, R65) and the count is no
  part of the call; the count is no longer asked.
- 2026-11-13, redesign: the station gap filled at the station's interpolated share of the gate as a golden-family
  rival: on Riverside's gap days every other station is metered, so the gate balance pins Riverside and the share fill
  moves its twelve months 0.4 per cent; it stays a recorded shortcut (run 1's method on architecture 2).
- **Architecture 2 loop 1 (2026-11-13), re-rooted to the client's spec of 2026-12-07 before any upload (2026-12-08):** the cut was READY but never run; under Batch 5 its two theft tests (the May return and the cold-day response) move the same premises and figures, so the v6 pair test reads them as one step; the supercompressibility judgment is routine once told (a catch, Part D); and the leak loss shares need two steps right, so they are Combine work and ungraded. It fails `precut.py`, `effort.py` and `steps_block_check.py` on the new spec (no independent steps, no alternative paths, a Critical Components block). Sent back to stage 2 for three or more independent steps, two or more hard, each owning its graded figures.
- **Architecture 3 (2026-12-08, the stump-architect's re-root to the spec of 2026-12-07), withdrawn at the
  architect's own audit before any card, note or prompt:** the same world (Brandvold Public Utilities, fourteen
  districts, the gas year October 2025 to September 2026, the Rule 1 line of 1.0 per cent) with three Schedule B
  lines as independent steps: step 1 the outdoor non-compensating meters' under-registration from the logger study
  (demanding, 40,376 Mcf); step 2 gas taken without authorization by a per-premise profile likelihood over tap,
  bypass, dual fuel and away (hard: 98 premises with a fall, 18 with gas taken, 1,078.1 Mcf against 4,686.7 with
  every fall deducted); step 3 the repaired leaks dated as pulses on two gas years of each district's daily balance
  (19 leaks repaired in the gas year, 2,032.7 Mcf against 105.6 from the leak log). `generator/core.py` at seed
  22083 reached corelib's `CORE PASS level 4` on the v6 shape (34 rows; golden call Downtown, Lakeview, Old Town,
  Riverside and Sundquist; reflex call Downtown, Halvorsen, Old Town and Riverside; one hard step lost 57.5, both
  30, the reflex route and every run route 30 to 43.75; 1,152 rebuilds on one call). It died on Part D of the
  Holistic Audit v6, run in code as core.py's `audit()`: step 3's bands came from twelve rebuilds of one estimator
  class, and the simplest balance-based rival (each leak walked back by weeks over half the step at its repair),
  laid on the district's own daily balance with the other terms refitted, cannot be rejected in three of the four
  graded districts (9.0 against 9.21 in Downtown, 2.2 and 1.4 against 9.21 in Elm Grove and Heritage Park; rejected
  only in Halvorsen, 36.2 against 13.28), files the golden's call with step 2 right, and once admitted to the bands
  leaves a run that deducts every fall at 57.5 and the strongest step 2 shortcut (the 2026 visits' classifier) at
  72.5. Only the leak log at face value misses (446.7, 69.1, 86.3 and 159.6 on the same statistic). So step 3 is a
  catch in Part D's words (once the fact is named, every reasonable way of sizing it gives the same answer), the
  world carries one hard step, and core.py now prints `CORE WITHDRAWN` and exits 1.
- 2026-12-08, architect, the rule the audit leaves behind: a step's band is set by every rival its own record
  cannot reject, simple ones included, before any route is priced; a simple rival that survives and files the
  golden's call makes the step a catch, whatever twelve rebuilds of the elaborate estimator span.
- 2026-12-08, architect: any second step built on an effect with a recorded date (a leak's repair, a valve opened,
  a pressure setting, a station repair) dies the same way: it is a difference or a regression on a dated
  indicator, right on average once named; where the signal is strong every method agrees and where it is weak
  nothing forces one.
- 2026-12-08, architect: many small leaks pooled (class factors from stacked district balances): a year-over-year
  difference lands the total, and pooled against per-district grouping is an open fork.
- 2026-12-08, architect: the meters' compensation class where the register's flag is blank: at lot level a lot's
  winter dip against the flagged lots is one group-by (a catch); at premise level nothing forces it, and the
  district balance is a rough aggregate instrument for the same quantity. Meter under-registration stays a
  demanding step, never a hard one (the logger study hands over the factor).
- 2026-12-08, architect: station meter error against the city gate is not identifiable at the precision the 1.0
  per cent line needs; a tie valve left open and unlogged reads as planted and its log replay is a re-key; boundary
  premises have no record that places them.
- 2026-12-08, architect: vacancy, slow meters and a forward leak stock between surveys each sit on a closed card
  (censoring, a factor from checked cases, shrinkage, competing risks, limits as bounds, occurrence sampling).
- 2026-12-08, architect: the unauthorized-use screen split into two hard steps (taps against dual-fuel heat pumps;
  bypasses against absences): independent by result, but one lesson and one insight, the reading the review of
  2026-11-13 made of the call and the v6 pair test made of loop 1's two theft tests; a four-step shape with two
  demanding steps fails the pricing (the reflex route over 35, one landed hard sentence over 50).
- 2026-12-08, architect: graded system totals, a count of premises and the crossing's days: rollups and fuzzy
  counts are not criteria on the v6 rubric; the summer-residual route is a cross-check that does not produce the
  lines.
- 2026-12-08, architect: an electric feeder balance whose secondary-system load losses are built from monthly reads
  and a load research sample (a coincident, non-additive term in plain sight) beside the screen: that world is this
  slot's architecture 1, landed on both runs with the loss physics computed hour by hour unprompted (R40), and a
  landed scaffold is never re-pointed.
- **The gas balance world is spent for the spec of 2026-12-07 (2026-12-08):** it carries one hard step, the
  unauthorized-use screen both architecture 2 runs lost (L47), and gas Schedule B holds no second step that stays
  hard once named.
- **Architecture 4 (2026-12-08 to 2026-12-09, Dos Cabezas Electric Cooperative SAIDI reliability), spent on its first single-response platform run (`runs/arch4_run1_unfinished.md`):** Response 1 stopped before generating the required `.xlsx` and `.csv` deliverables (`No output` / unusable rollout), yet cracked Step 1 (breaker switching replay, 20/20 exact) and Step 2 (S1 recloser bank co-calling phase partition, 10/12 circuits inside band, exact 4-circuit list on independence check) unprompted, missing only Step 3 (S2 first-call waiting-time delay) for 57.5/100 (>= 50). Architecture 4 was marked `architecture_spent: true`, rolled into `cards/task22.json` lineage, and task22 was re-rooted to Architecture 5.
- **Architecture 5 (2026-12-09 to 2026-12-10, Moravske Teplarenske Site Schedule DH-7 modernization slate), one hard step on its first single-response platform run (`runs/v5_run1.md`, `runs/v5_triage.md`):** the response awarded the golden's three loops and named Slatina runner-up over Kamenice. It made Step 1 (trunk loss carried to the long-run climate normal, R130) and Step 2 (low-temperature return pinch, R131), both checkable on shipped held-out years, and lost only Step 3 (valve bypass, ~60/100). Spent and re-rooted to Architecture 6.
- **Architecture 6 (2026-12-11, Sjeverojadranska Distribucija 2027 commercial-loss cover, seed 22601), spent on its single-response platform run (`runs/v6_run1.md`, `runs/triage.md`, `runs/holistic_check_v6.md`):** Response 1 landed the exact 29-lot call (Karlovac 3, Pula 6, Rijeka 6, Sisak 3, Varazdin 4, Zadar 7) and nailed Step 1 (6/6 in band within 0.37% via censored discrete geometric+Weibull mixture and carry-in stock + closure replay, now reflex `R141`) and Step 2 (6/6 exact to 0.0002 GWh via pooled score-and-history logit and exact 24-month queue replay, now reflex `R142`), plus formulated and coded Step 3's core joint burn-hour MLE and 1,024-path per-lantern 2027 renewal replay (`R143`). It missed only Step 3 (0/6 in band) via closed-interval truncation omitting the 520,000 open right-censored spells plus nationwide photocell hazard pooling despite `LRT = 8,641.91` on 5 df (`L129`), and the golden's 1.88 to 2.17 GWh lot cushions absorbed those Step 3 errors so all 6 lot counts survived. Triage verdict `REDESIGN` (Holistic Audit v6 `failed`, score 2, mean 0.74, correctness passed, determinism pinned). Re-rooted to Architecture 7.
- 2026-12-11, architecture 7 screen: external SCADA telemetry coverage register proxy vs internal confirmed outage capture (`L128` analogue) rejected as Step 3 because once the internal calibration source is named the ratio `G = (m - f)/(a(1 - f))` risks Holistic Audit v6 Part D catch rejection unless coupled to a second survival layer already cracked (`R140`).
- 2026-12-11, architecture 7 screen: utility-scale BESS cumulative discharge-cycle vs calendar-age capacity fade rejected at Test 23 because single-table cumulative-cycle vs calendar-age feature selection was cracked on sight by frontier runs (`R118`).
- 2026-12-11, architecture 7 screen: EMS maintenance-freeze calendar in dual-channel outage capture-recapture (`L120` analogue) rejected for anti-repeat because approved `ag_task5 v5` and live `task38 v1` already use operational freeze calendars in capture-recapture.
- 2026-12-11, architecture 7 screen: pairing operational-time lag re-indexing (`L126`) with unconditional-flatness interaction (`L127`) rejected to avoid sharing a two-lesson pair with approved `ag_task10 v4`; keeping `L127` with virgin lesson `customer_specific_response` (opposing-sign bidirectional corridor cancellation) beside `L123` (`immortal_time_exposure`) and `L124/L125` (`survivor_selected_sample`) achieves `skeleton.py` severity `none` against every build on file.
- 2026-12-11, architecture 7 tuning: initial `S3_PEAK_HRS_2027` summed to 240 h/yr (100x too high for severe N-1 FFR contingency events, putting `E3` at 32-53 GWh); scaled to realistic severe N-1 contingency call duration (`4.00 h/yr = 240 min/yr`), switched FFR enrollment weights to near-uniform (`0.9->1.3`) so `cutoff_t6` drops from `2/6` to `1/6` and misses the call, raised Step 1 Group B ACPU shift to `-0.46..-0.50` so `raw_all` drops to `0/6`, and gave Atacama a gentler Step 2 relieving shift (`-0.08/+0.08`, 500 MWh ceiling) so all three single-drop calls are distinct (`860 MWh`, `600 MWh`, `0 MWh`) with `35/35 CORE PASS level 5` and `0/3,375` Cartesian flips.
- **Architecture 7 (2026-12-11, Red Austral de Transmision S.A. 2027 regional standby reserve certification, Chile, seed 22701), spent before submission after the 2026-12-11 closed-strategy and house-template audit:** although Response 1 scored 35.0/100 (missing Steps 2 and 3) and Holistic Audit v6 passed 5/5, Step 1 (OS-21 immortal time, cracked by Run 1 as R152) and Step 3 (OS-03 survivorship attrition, repeating approved ag_task5 v5 Step 2) sit on the client's 55 closed Overused Stumping Strategies list, and the pack hit 5/6 house-template tells (6 regional zones, 2027 Standard PDF, crosswalk, 2027 plan XLSX with DRAFT_2026, Step1/2/3 audit workbook). Re-rooted to Architecture 8 in a fresh Scottish transmission world (Caledonian Grid Transmission Ltd, Winter 2027/28 condenser call-off across 5 winter operating periods) carrying forward only the proven open Step 2 mechanism (customer_specific_response) alongside two virgin open lessons (calendar_grid_shift and experiment_reaches_one_reader) with 0/6 house-template tells.
- 2026-12-12, architecture 8 calibration (seed 22801): initial 5-year archive (FY2022/23-FY2026/27) left FY2022/23 starting 2022-04-04 only 1 day from FY2027/28 (2027-04-05), letting raw FY2022/23 copying land 4/5 Step 2 figures, and placed P09_Dec at GBP 12.06M (0.06M above the line, failing variant battery and S3 single-drop tolerance). Moving to the 4-year unified RIIO-ET2 archive (FY2023/24-FY2026/27, 209 operating weeks, every archived year -2 to -6 days behind FY2027/28), removing collinear holiday overfit from the op-week FE benchmark, scaling periodic B-spline/Gamma penalties properly, and switching F3 to the held-out high-minus-low wind cascade contrast achieved 35/35 CORE PASS level 5 across 5/5 seeds (22801..22805) with 0/3,375 Cartesian flips, 4 open periods, 4 distinct wrong lattice calls, and 0/6 house-template tells.

## Pre-ship check

- Leak sweep 4 REVIEW (`caledonian_winter28_adequacy_brief.pdf`: 5 of 25 terms: calendar, corridors, adequacy, standard, weekly): harmless; generic Scottish transmission scope nouns with zero analytical or methodological hint.
- Leak sweep 6 REVIEW (`caledonian_winter28_adequacy_brief.pdf`: 3 of 5 period names beside numbers): harmless; Table 1 lists operating week ranges (Weeks 31 to 50) and day counts (28 days) only and never values or ranks periods.
- Leak sweep 9 REVIEW (`operating_calendar_fy24_fy28.csv`: 93 ISO dates after 2027-05-10): harmless; forward-published FY2027/28 utility operating calendar dates (published 18 March 2027 ahead of FY2027/28) with zero forward outage observations.

