# task22: Pohjanmaa Alueverkko Oy 2028 substation overhaul window schedule across six Finnish regional districts

## Stump core

```
| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Kajaani | 420/620 | 504.8 | 13.9 | 397.7 | 388.5 | 402.4 | S3 |
| Kokkola | 420/620 | 843.5 | 7.7 | 599.1 | 583.5 | 579.8 | forced |
| Kuopio | 420/620 | 288.6 | 5.35 | 591.1 | 576.8 | 607 | forced |
| Oulu | 420/620 | 676.5 | 9.94 | 579 | 566.8 | 555.1 | S1 |
| Rovaniemi | 420/620 | 494.5 | 5.91 | 435.4 | 427.4 | 423.1 | S4 |
| Vaasa | 420/620 | 668 | 5.49 | 596 | 578.6 | 563.8 | S2 |

| Run route | Call | Kajaani | Kokkola | Kuopio | Oulu | Rovaniemi | Vaasa |
|---|---|---|---|---|---|---|---|
| calibrated | wrong | 395.2 | 597 | 594.1 | 570.4 | 433.5 | 579.9 |
| cutoff | wrong | 420.2 | 676.8 | 428.8 | 562.8 | 445.2 | 604 |
| generous | wrong | 1616 | 2624 | 3126 | 2701 | 2110 | 2922 |
| hedge | wrong | 451.2 | 721.3 | 439.9 | 627.8 | 464.9 | 632 |

| Figure | Step | Golden | Band (3% floor) | S1 lost | S2 lost | S3 lost | S4 lost | Reflex route |
|---|---|---|---|---|---|---|---|---|
| E1_Kajaani | R1 | 78.12 | 75.77 to 80.47 | moves | - | - | - | lost |
| E1_Kokkola | R1 | 208.8 | 202.6 to 215.1 | moves | - | - | - | lost |
| E1_Kuopio | R1 | 90.39 | 87.67 to 93.12 | moves | - | - | - | lost |
| E1_Oulu | R1 | 262.1 | 254.1 to 270 | moves | - | - | - | lost |
| E1_Rovaniemi | R1 | 86.51 | 83.91 to 89.12 | moves | - | - | - | lost |
| E1_Vaasa | R1 | 152.7 | 148.1 to 157.3 | moves | - | - | - | lost |
| E2_Kajaani | R2 | 120.6 | 117 to 124.3 | - | moves | - | - | lost |
| E2_Kokkola | R2 | 238 | 230.8 to 245.1 | - | moves | - | - | lost |
| E2_Kuopio | R2 | 92.77 | 89.98 to 95.56 | - | moves | - | - | lost |
| E2_Oulu | R2 | 187.4 | 181.8 to 193 | - | moves | - | - | lost |
| E2_Rovaniemi | R2 | 65.98 | 63.99 to 67.97 | - | moves | - | - | lost |
| E2_Vaasa | R2 | 310.5 | 301.2 to 319.8 | - | moves | - | - | lost |
| E3_Kajaani | R3 | 255.7 | 241.7 to 263.4 | - | - | moves | - | lost |
| E3_Kokkola | R3 | 212.8 | 206.4 to 219.2 | - | - | moves | - | lost |
| E3_Kuopio | R3 | 70.7 | 68.57 to 75.99 | - | - | moves | - | lost |
| E3_Oulu | R3 | 143.3 | 139 to 149 | - | - | moves | - | lost |
| E3_Rovaniemi | R3 | 46.25 | 44.85 to 50.01 | - | - | moves | - | lost |
| E3_Vaasa | R3 | 132.1 | 128.2 to 137.3 | - | - | moves | - | lost |
| E4_Kajaani | R4 | 50.29 | 48.77 to 52.15 | - | - | - | moves | lost |
| E4_Kokkola | R4 | 183.9 | 178.4 to 189.5 | - | - | - | moves | lost |
| E4_Kuopio | R4 | 34.78 | 33.73 to 36.94 | - | - | - | moves | lost |
| E4_Oulu | R4 | 83.72 | 81.2 to 86.24 | - | - | - | moves | lost |
| E4_Rovaniemi | R4 | 295.7 | 286.8 to 304.6 | - | - | - | moves | lost |
| E4_Vaasa | R4 | 72.66 | 70.47 to 77.43 | - | - | - | moves | lost |

| Step | Stumps | Share |
|---|---|---|
| R1 | S1 | 17.5 |
| R2 | S2 | 17.5 |
| R3 | S3 | 17.5 |
| R4 | S4 | 17.5 |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| R1 lost alone | wrong | 62 |
| R2 lost alone | wrong | 62 |
| R3 lost alone | wrong | 62 |
| R4 lost alone | wrong | 62 |
| R1 and R2 lost | wrong | 45 |
| R1 and R3 lost | wrong | 45 |
| R1 and R4 lost | wrong | 45 |
| R2 and R3 lost | wrong | 45 |
| R2 and R4 lost | wrong | 45 |
| R3 and R4 lost | wrong | 45 |
| S1 fixed alone | wrong | 28 |
| S2 fixed alone | wrong | 28 |
| S3 fixed alone | wrong | 28 |
| S4 fixed alone | wrong | 28 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| calibrated run route | wrong | 10 |
| cutoff run route | wrong | 13 |
| generous run route | wrong | 13 |
| hedge run route | wrong | 10 |

PASS  shape                                    6 members, 4 stumps (two or more of each)
PASS  golden files the truth's call            golden (1, 2, 0, 2, 1, 2), truth (1, 2, 0, 2, 1, 2)
PASS  variant battery                          14 variants, the call holds under every one
PASS  lattice complete                         every stump alone, all together, all but one
PASS  reflex route misses the call             open members: Kajaani, Kokkola, Kuopio, Oulu, Vaasa
PASS  stump S1                                 dropped alone moves its member Oulu (worth 132, 13.3 times the family's spread 9.94); fixed alone on the reflex route still misses
PASS  stump S2                                 dropped alone moves its member Vaasa (worth 113, 20.5 times the family's spread 5.49); fixed alone on the reflex route still misses
PASS  stump S3                                 dropped alone moves its member Kajaani (worth 140, 10.1 times the family's spread 13.9); fixed alone on the reflex route still misses
PASS  stump S4                                 dropped alone moves its member Rovaniemi (worth 111, 18.7 times the family's spread 5.91); fixed alone on the reflex route still misses
PASS  no easier route on an open member        the direct and the rigorous standard routes land wrong on every open member
PASS  distinct wrong answers                   13 distinct wrong calls across the lattice, 4 among the single drops
PASS  falsification check                      golden off by 0.123; rivals off by direct 3.62, one_fact 2.6, rigorous 3.52
PASS  run routes listed                        the four routes the runs take are implemented: calibrated, cutoff, generous, hedge
PASS  run routes land wrong                    each files a wrong call: calibrated (0, 1, 1, 1, 1, 1); cutoff (1, 2, 1, 1, 1, 1); generous (2, 2, 2, 2, 2, 2); hedge (1, 2, 1, 2, 1, 2); with 7 further settings, every one wrong
PASS  both sides of the line                   the shortcuts and the run routes miss above and below the golden's classes
PASS  stump S1 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 2, 0, 2, 2, 2))
PASS  stump S2 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 2, 1, 2, 1, 2))
PASS  stump S3 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (2, 2, 2, 2, 2, 2))
PASS  stump S4 two-sided                       lost alone and over-corrected alone both file a wrong call (over: (1, 2, 0, 1, 2, 1))
PASS  stumps on different axes                 axes: against, unit, what, when
PASS  three or more independent steps, two or more hard 4 steps, 4 hard (R1 hard: S1; R2 hard: S2; R3 hard: S3; R4 hard: S4)
PASS  graded figures by step                   every figure in one step; criteria per step: R1 6, R2 6, R3 6, R4 6
PASS  every graded figure banded by the battery each figure's band holds its twelve or more variants
PASS  steps independent (the pair test in arithmetic) no figure moves with another step's stump
PASS  each hard step falls with its own stump  each hard step loses half its points or more when its stumps are lost
PASS  points shape                             shares R1 17.5, R2 17.5, R3 17.5, R4 17.5 (20 to 30, never above 30; total 70.0, about 75); largest item 2.9 (under 20); under 20: R1, R2, R3, R4 (four or more steps split 75 thinner, so two lost steps buy less)
PASS  one hard step lost (the client's 0.60 to 0.75) R1 lost alone earns 62; R2 lost alone earns 62; R3 lost alone earns 62; R4 lost alone earns 62 (by the client's construction one missed step never clears the bar; the run must miss two)
PASS  two hard steps lost, the run lands under the bar R1+R2 lost earns 45; R1+R3 lost earns 45; R1+R4 lost earns 45; R2+R3 lost earns 45; R2+R4 lost earns 45; R3+R4 lost earns 45 (45 or under; the bar is the pair's average under 50, built against the strongest careful run)
PASS  the reflex route on the v6 rubric        every stump lost earns 10 (35 or under; 10 of it is instruction following)
PASS  one stump fixed alone earns more, a third at most S1 fixed alone earns 28; S2 fixed alone earns 28; S3 fixed alone earns 28; S4 fixed alone earns 28
PASS  the rigorous standard route on the v6 rubric it earns 10 (45 or under: the most rigorous standard design misses two hard steps)
PASS  the calibrated route on the v6 rubric    it earns 10 (45 or under; built against the strongest careful run)
PASS  the cutoff route on the v6 rubric        it earns 13 (45 or under; built against the strongest careful run)
PASS  the generous route on the v6 rubric      it earns 13 (45 or under; built against the strongest careful run)
PASS  the hedge route on the v6 rubric         it earns 10 (45 or under; built against the strongest careful run)
PASS  stump S1 coded one-fact catch check      the one-step fix once named misses the call and keeps 17% of step R1 (the step stays hard once named)
PASS  stump S2 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R2 (the step stays hard once named)
PASS  stump S3 coded one-fact catch check      the one-step fix once named LANDS the call and keeps 0% of step R3 (the step stays hard once named)
PASS  stump S4 coded one-fact catch check      the one-step fix once named misses the call and keeps 0% of step R4 (the step stays hard once named)
PASS  open members opened by different stumps  3: Oulu by S1; Vaasa by S2; Kajaani by S3
CORE PASS level 5  task22
```

Unobserved part: Each district's expected 2028 annual forced equipment-outage energy (MWh/yr) is the additive sum of four disjoint physical asset-condition subsystems (`E_tot = E1 + E2 + E3 + E4`), and no shipped record observes the 2028 forward failure energy or the true underlying state of any of the four streams: (1) true legacy oil-relay transformer outage MWh hidden beneath pre-populated SCADA-anchored postmortem reviews and 50% unaudited episodes; (2) signed busbar power-flow polarity controlling whether 2028 planned conductor load shifts raise or relieve thermal sag; (3) unposted per-breaker contact-dress fault kA and spring-recharge switching cycles accrued after each breaker's last field servicing date; and (4) true 2026 Q4 latent cable-joint insulation states obscured by diverging district-specific symmetric partial-discharge grading noise with zero 2027 outcomes observed yet.
Instruments: Four disjoint operational archive families: (a) transformer SCADA provisional logs (`xfmr_scada_provisional_2023_2026.csv`), engineer postmortem reviews (`xfmr_engineer_postmortem_2023_2026.csv`), and blind fiber-optic audits on 18% pilot substations (`xfmr_fiber_blind_audit_2023_2026.csv`), filing Oulu E1 at 129.7 MWh raw or 131.2 MWh under pilot-trained inverse OLS vs 262.1 MWh golden; (b) 110 kV conductor span outage panel (`conductor_span_panel_2021_2026.csv`), span asset register (`conductor_span_register.csv`), and quarterly busbar phase-angle telemetry (`busbar_angle_telemetry_2021_2026.csv`, raw readings dominated 8x by nominal substation tap references and mixed deg/mrad units), filing Vaasa E2 at 198.0 MWh unsigned Gamma vs 310.5 MWh golden; (c) MV breaker annual cohorts (`breaker_annual_cohorts_2022_2025.csv`), Dec 2026 fleet snapshot (`breaker_fleet_2026_12.csv`), and 240k-row transaction-grain switching pulse log (`breaker_switching_pulse_log_2022_2026.csv`), filing Kajaani E3 at 115.7 MWh snapshot/static-aggregate vs 255.7 MWh golden; (d) 2022-2025 clean lab-calibrated cable-joint quarterly cohorts (`cable_joint_cohorts_2022_2025.csv`) and 2026 rapid field-wand quarterly inspections (`cable_joint_inspections_2026.csv`), filing Rovaniemi E4 at 185.1 MWh raw Q4 vs 295.7 MWh golden and Kuopio E4 at 86.8 MWh vs 34.8 MWh golden.
Referee: Composite four-channel held-out diagnostic falsification check (`observes_target: False`): F1 2026 legacy Oulu-vs-Kuopio forward anchoring spread (observed 0.3807, golden 0.3737, raw 0.0888, pilot inverse OLS 0.1260, pooled 0.2270; plus 2026 pilot OOS log-RMSE Structural EB 0.2826 matching/beating pilot OLS while staying unbiased on legacy), F2 2026 held-out signed `r*shift` alignment contrast (observed 1.0465, golden 1.0756, unsigned 0.0043, raw uncentered angle 0.1366; 2026 log-RMSE 0.3370 vs 0.6200), F3 2025 held-out post-service phase-quartile MWh contrast (observed 0.5716, golden 0.5361, static annual aggregates 0.0198, single-channel contact-only 0.3512), and F4 2026 lag-2 (`Q1->Q3` and `Q2->Q4`) backward-reversal rate (observed 0.2990, golden 0.3034, clean-history Q4 model 0.0329, 4-quarter mode smoothing 0.0164). Composite normalized error: golden 0.123 vs direct 3.62 (29.4x worse), rigorous 3.52 (28.6x worse), one-fact shortcuts 2.60 (21.1x worse).
Strongest standard route: Rigorous textbook pipeline (fiber pilot ratio on E1, unsigned `|shift|` lognormal OLS on E2, snapshot plus static annual switching aggregates on E3, and 2022-2025 Q4+trajectory OLS on E4) files Kajaani 402.4 (Defer), Kokkola 579.8 (Autumn), Kuopio 607.0 (Autumn), Oulu 555.1 (Autumn), Rovaniemi 423.1 (Autumn), and Vaasa 563.8 (Autumn) against golden Spring Kokkola/Oulu/Vaasa, Autumn Kajaani/Rovaniemi, Defer Kuopio, earning 10/100 and refuted by F1-F4 composite error 3.52 vs 0.123. Even Arch 9 Response 1's calibrated route (pilot-trained inverse OLS on E1 + unsigned OLS on E2 + static annual aggregates on E3 + 2022-2025 trajectory OLS on E4) earns 10/100 and flips 5 of 6 districts; running pilot inverse OLS on Step 1 ALONE (with golden E2, E3, E4) drops Oulu from 676.5 (Spring) to 545.6 (Autumn), flipping the call by -74.4 MWh past the 620.0 floor.
Said out loud: S1: Engineer postmortem reviews are anchored to pre-populated SCADA provisional MWh and legacy oil-relay substations carry non-zero prior shift relative to fiber-optic pilot substations (leaves 4 dependent steps: per-district forward slope and noise variance fit on fiber pilot, legacy mean/variance decompression across audited and unaudited legacy rows, target-domain empirical-Bayes verification, and 2028 scaling; coded pooled-k shortcut misses call and keeps 17% of R1). S2: Overhead spans split evenly between export and counter-flow import regimes governed by sending-busbar phase-angle anomaly relative to nominal tap reference, reversing the sign of thermal-sag load shifts (leaves 4 dependent steps: unit-normalize mixed deg/mrad busbar telemetry, center quarterly angle against nominal tap reference, fit signed `r*shift` lognormal/Gamma model on 2021-2026 panel, and score 2028 shifts; coded uncentered-angle shortcut misses call and keeps 0% of R2). S3: Year-end breaker depot wear snapshots exclude unposted post-service contact-dress fault kA and spring-recharge switching cycles accrued since each breaker's own last field service dates (leaves 4 dependent steps: conform 240k-row pulse log, reconstruct both independent per-breaker post-service accumulators across 2022-2026 year-ends, fit log-link wear hazard GLM, and score Dec 2026 fleet; coded single-channel contact-only shortcut misses call and keeps 0% of R3). S4: 2026 rapid field partial-discharge inspection grades carry diverging district-specific symmetric misclassification error relative to clean 2022-2025 cohorts, requiring 4-state quarterly HMM deconvolution (leaves 4 dependent steps: Baum-Welch estimation of historical `P_true`, `eps_hist`, and deconvolved state means `mu_Z`, per-district 2026 4-quarter HMM MLE of `(pi1, eps26)`, posterior `Z4` integration, and 2028 scaling; coded 4-quarter mode shortcut misses call and keeps 0% of R4).
Worth: S1 on Oulu worth 132.4 MWh (13.4x family spread 9.89, band 254.1 to 270.0); S2 on Vaasa worth 112.5 MWh (20.9x family spread 5.40, band 301.2 to 319.8); S3 on Kajaani worth 140.0 MWh (10.1x family spread 13.90, band 241.7 to 263.4); S4 on Rovaniemi worth 110.6 MWh (18.7x family spread 5.91, band 286.8 to 304.6).
Regimes: Four orthogonal hard stumps on four different axes (`what`, `against`, `when`, `unit`) opening four distinct districts (`Oulu` by S1, `Vaasa` by S2, `Kajaani` by S3, `Rovaniemi` by S4) plus bidirectional upward flip on `Kuopio` under reflex/rigorous/calibrated/S4, with zero free partial credit on any of the 24 graded district-subsystem cells.
Sharp: S1: Pilot-trained inverse OLS beats noisy row inversion on naive 2026 pilot CV (0.2826 log-RMSE) yet fails legacy forward consistency by 3x (`0.126` vs `0.381`), requires invariant forward measurement law `P(Y|X)` under prior shift, spans 3 disjoint tables, varies across all 6 districts (`k = 0.23..0.62`, bidirectional `mu_leg = -0.62..+0.90`), owns 6 graded E1 figures. S2: Unsigned `|shift|` Gamma/OLS passes 5-fold grouped CV (`sigma = 0.34`, no noiseless bowtie) while busbar angle telemetry is masked 8x by nominal tap reference + mixed deg/mrad units, requires centered signed interaction `r_s * shift`, spans 3 tables at quarterly/annual grains, varies continuously across all 1,200 spans, owns 6 graded E2 figures. S3: Static annual pulse aggregates show `r ~ 0` with failures and worsen CV so careful solvers drop the 240k-row pulse log on parsimony, requires dual per-breaker post-service integral reconstruction, spans 3 tables at transaction/annual grains, varies by Dec-31 campaign phase across all 6 districts, owns 6 graded E3 figures. S4: Clean 2022-2025 cohorts (`eps = 2.5%`) make Q4+trajectory models self-confirm on LOCO-CV with zero 2027 outcomes observed yet, requires 4-state quarterly HMM deconvolution identified by 2026 lag-1/lag-2 backward reversals, spans 2 multi-year quarterly archives, diverges symmetrically across all 6 districts (`eps26 = 0.34..0.52`), owns 6 graded E4 figures.
Earns: Each single hard step lost earns 62/100 (4 distinct wrong calls); every pair of hard steps lost earns exactly 45/100 (all 6 pairs <= 45 PASS; 47-48 on platform even split); any 3 of 4 hard steps lost earns 27.5/100 (28-29 on platform); reflex 10/100; rigorous 10/100; calibrated (including Arch 9 pilot inverse OLS) 10/100; hedge 10/100; cutoff 13/100; generous 13/100; any single stump fixed alone 28/100. Verified 5/5 consecutive seeds (22101..22105): 39/39 CORE PASS level 5, 0/192,080 Cartesian flips (0/38,416 per seed, min margin 36.74 MWh/yr on seed 22101), 0/40 +/-20% forcing flips.

## Build brief

World: Pohjanmaa Alueverkko Oy, a regional 110/20 kV transmission and substation asset operator in Northern and Central Finland (EUR, as-of 2027-04-12), scheduling 2028 major substation overhaul windows (Spring 2028 priority >= 620.0 MWh/yr, Autumn 2028 standard [420.0, 620.0), Defer to 2029 < 420.0) across six Finnish regional districts: Kajaani, Kokkola, Kuopio, Oulu, Rovaniemi, and Vaasa. Governance officer: Katriina Harju (Head of Substation Asset Planning, Oulu), with regional leads Raimo Korpi, Kati Tamminen, Jaakko Lahti, and Tuulikki Salmi. Production seed: `22101`.
Frozen: `core.py` seed `22101` parameters (`S1_PARAMS`, `S2_PARAMS`, `S3_PARAMS`, `S4_PARAMS`, `P_TRUE`, `MU_Z`, `XFMR_SCALE_2028`, `JOINT_SCALE_2028`, `BREAKER_SCALE_2028`, thresholds `420.0` and `620.0`), all 24 golden subsystem figures and bands, all 4 open-lesson mechanisms, all 4 falsification checks `F1..F4`, 14 variants per step (38,416 Cartesian combinations with 0 flips), and exact 6-district call `(Autumn 2028 Kajaani, Spring 2028 Kokkola, Defer 2029 Kuopio, Spring 2028 Oulu, Autumn 2028 Rovaniemi, Spring 2028 Vaasa)`.
Files: 15 usable files in `target/` across 2+ formats (14 CSV operational/plan/distractor extracts + 1 governing LibreOffice Writer PDF `pohjanmaa_2028_overhaul_dispatch_directive.pdf`):
  - `district_asset_outlook_2028.csv` (6 rows: district, 2028 scaling factors `xfmr_load_scale_2028`, `breaker_duty_scale_2028`, `joint_exposure_scale_2028`, thresholds `420.0` and `620.0`, substation counts)
  - Step 1 (3 CSVs): `xfmr_scada_provisional_2023_2026.csv` (~22,600 raw -> 22,200 valid rows), `xfmr_engineer_postmortem_2023_2026.csv` (~13,300 raw -> ~13,070 valid rows), `xfmr_fiber_blind_audit_2023_2026.csv` (~4,100 raw -> ~4,000 valid rows)
  - Step 2 (3 CSVs): `conductor_span_register.csv` (1,200 spans with 2026 age, kV, length, terrain, 2028 planned dispatch shift), `conductor_span_panel_2021_2026.csv` (~7,400 raw -> 7,200 valid span-years), `busbar_angle_telemetry_2021_2026.csv` (~29,500 raw -> 28,800 valid quarterly busbar readings with `nominal_tap_ref_deg`, `measured_angle_raw`, `unit_code` mixed `deg`/`mrad`)
  - Step 3 (3 CSVs): `breaker_annual_cohorts_2022_2025.csv` (~9,800 raw -> 9,600 valid breaker-years), `breaker_fleet_2026_12.csv` (2,400 active Dec 2026 breakers), `breaker_switching_pulse_log_2022_2026.csv` (~248,000 raw -> ~244,000 valid transaction-grain switching/servicing events, large messy CSV spine >= 20,000 rows)
  - Step 4 (2 CSVs): `cable_joint_cohorts_2022_2025.csv` (~34,200 raw -> 33,600 valid joint-years with `q1_grade..q4_grade` and `next_yr_outage_mwh`), `cable_joint_inspections_2026.csv` (~8,600 raw -> 8,400 valid active 2026 joints with `q1_grade..q4_grade`, no 2027 outcomes)
  - Distractors (2 unlabelled operational CSVs, zero effect when deleted): `substation_perimeter_patrol_2026.csv` (~540 rows), `winter_access_road_clearing_2026.csv` (~420 rows)
  - Governing directive (1 LibreOffice Writer PDF via `officepdf.py`): `pohjanmaa_2028_overhaul_dispatch_directive.pdf` (WHAT-only: defines E1-E4 additive identity, 420/620 MWh thresholds, archive conformance rules for duplicates/cancelled/test rows and Finnish DD.MM.YYYY dates, neutral factual descriptions of the four operational recording systems, out-of-time/cross-subgroup historical verification criterion, and deliverable requirements; never names any statistical method, regression, HMM, centering formula, or column inventory).
Never filed: Any data dictionary, readme, manifest, or schema doc; any mention of anchoring slopes `k_d`, inverse regression shrinkage, busbar angle subtraction, post-service phase accumulation, HMM deconvolution, symmetric grading error rates, or distractor exclusion by filename; any `Step1/2/3` tab names or hyphenated regional codes.
Goldens: Two requested deliverables in `golden/` and `golden.zip`: `pohjanmaa_2028_overhaul_schedule.csv` (6-row district scheduling table carrying overhaul window, total 2028 MWh, E1, E2, E3, E4 with bands, margins to 420/620, and formal disposition) and `pohjanmaa_2028_asset_risk_workbook.xlsx` (7-tab live-formula normalized workbook opening on `Overhaul_Schedule`, linked to `Transformer_Thermal`, `Conductor_Sag`, `Breaker_Wear`, `Cable_Joints`, `Archive_Controls`, and `Diagnostic_Checks`, LibreOffice Calc 0-error verified).
Free: Non-deciding operational texture (substation names, feeder/span/breaker/joint IDs, Finnish DD.MM.YYYY vs ISO date formatting in selected districts, realistic duplicate batches and cancelled test rows, distractor invoice/patrol wording).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: 2028 power transformer thermal-overload outage exposure by district (E1, MWh/yr) | hard | S1 | Kajaani 78.12, Kokkola 208.84, Kuopio 90.39, Oulu 262.08, Rovaniemi 86.51, Vaasa 152.71 MWh/yr | 17.5 |
| Independent step 2: 2028 110 kV overhead conductor thermal-sag outage exposure by district (E2, MWh/yr) | hard | S2 | Kajaani 120.64, Kokkola 237.98, Kuopio 92.77, Oulu 187.41, Rovaniemi 65.98, Vaasa 310.50 MWh/yr | 17.5 |
| Independent step 3: 2028 MV circuit-breaker switching-failure outage exposure by district (E3, MWh/yr) | hard | S3 | Kajaani 255.71, Kokkola 212.78, Kuopio 70.70, Oulu 143.31, Rovaniemi 46.25, Vaasa 132.10 MWh/yr | 17.5 |
| Independent step 4: 2028 underground cable-joint insulation failure exposure by district (E4, MWh/yr) | hard | S4 | Kajaani 50.29, Kokkola 183.92, Kuopio 34.78, Oulu 83.72, Rovaniemi 295.73, Vaasa 72.66 MWh/yr | 17.5 |

Pair test: Every graded figure of each step moves strictly with its own step's stump and has 0.000 movement when any other step's stump is dropped alone (`core.py` 24/24 pair-test assertions PASS). Dropping S1 alone flips Oulu from Spring 2028 (676.5) to Autumn 2028 (544.1; pilot inverse OLS alone also flips Oulu to 545.6) while leaving E2, E3, and E4 exact; dropping S2 alone flips Vaasa from Spring 2028 (668.0) to Autumn 2028 (555.5); dropping S3 alone flips Kajaani from Autumn 2028 (504.8) to Defer 2029 (364.8); dropping S4 alone flips Rovaniemi from Autumn 2028 (494.5) to Defer 2029 (383.9). Every pair of hard steps dropped together flips two or more districts and drops the score to 45/100 (corelib/effort) or 47-48/100 (platform even split).
Combine: Sum the four mutually exclusive asset-subsystem exposures per district in full floating-point precision (`E_tot = E1 + E2 + E3 + E4`, ungraded Combine rollup) and assign the 2028 overhaul window against 420.0 and 620.0 MWh/yr: Spring 2028 for Kokkola (843.5), Oulu (676.5), and Vaasa (668.0); Autumn 2028 for Kajaani (504.8) and Rovaniemi (494.5); Defer to 2029 for Kuopio (288.6). Minimum golden threshold margin is 48.0 MWh/yr on Vaasa (36.74 MWh/yr minimum across all 38,416 Cartesian combinations).
Points shape: Four all-hard independent steps at 17.5 each (total 70.0, within 5 of 75; platform even split 19/19/19/18 = 75) + 15.0 Recommendation (call only) + 10.0 Instruction Following; largest single graded item is 15.0 (step items 2.92 each, all under 20); any 1 hard step lost earns 62/100, any 2 hard steps lost earns 45/100 (all 6 pairs <= 45), any 3 hard steps lost earns 27.5/100, reflex earns 10/100.

## Alternative paths

Valid routes: 1. Alternative Step 1 forward anchoring decompression estimators (no-intercept OLS, Deming EIV `delta = 29.16`, Huber robust, Target-Domain Structural Empirical Bayes with/without Duan smearing, SCADA-weighted WLS, 2024-2026 window, unconstrained log-log, trimmed moments, substation-clustered means): Target-Domain Structural EB yields Oulu 261.9 MWh and Kokkola 208.7 MWh; Huber yields Oulu 254.2 MWh; all 14 Step 1 variants sit within bands and hold the exact 6-district call. 2. Alternative Step 2 signed busbar-flow estimators (Gaussian back-transform, Gamma log-link GLM, Ridge `lambda = 5`, dropping `|shift|`, adding main effects, length quadratic spline, separate positive/negative slopes, 4-year/5-year windows, length WLS, district-separate OLS, median quarterly angle, year FE): Gamma GLM yields Vaasa 311.2 MWh and Kuopio 92.6 MWh; district-separate OLS yields Vaasa 309.4 MWh; all 14 Step 2 variants sit within bands and hold the call. 3. Alternative Step 3 cycle-wear hazard models (frequency x pooled severity, frequency x district severity, Ridge Quasi-Poisson `l2 = 0.5/2.0/5.0`, Tweedie `V(mu) = mu^1.5`, adding annual totals or elapsed-day controls, 2023-2025 window, quadratic wear, heavy-duty interactions, year FE, district-separate fits): frequency x severity yields Kajaani 257.1 MWh; Tweedie IRLS yields Kajaani 253.8 MWh; all 14 Step 3 variants sit within bands and hold the call. 4. Alternative Step 4 4-quarter HMM deconvolution estimators (marginal `pi1 P^3`, raw historical `mu_raw_q4`, 2023-2025 window, Laplace-smoothed `P`, L-BFGS-B, Nelder-Mead, Baum-Welch EM, 3-quarter Q2-Q4 HMM, monotone upper-triangular `P`, district-EB `mu_Z`, EB-shrunk `eps_d`, hierarchical Baum-Welch): Baum-Welch EM yields Rovaniemi 295.7 MWh and Kuopio 34.8 MWh; 3-quarter Q2-Q4 HMM yields Rovaniemi 293.8 MWh; all 14 Step 4 variants sit within bands and all 38,416 Cartesian combinations preserve the exact 6-district schedule.
Wrong approaches: 1. Supervised-CV / calibrated frontier route (pilot-trained inverse OLS `log(fiber) ~ log(scada) + log(review)` + global pilot SCADA OLS on unaudited legacy rows for E1, unsigned `|shift|` lognormal OLS for E2, snapshot + static annual breaker-pulse aggregates for E3, and 2022-2025 Q4+trajectory OLS applied to noisy 2026 grades for E4) files Defer Kajaani (395.2), Autumn Kokkola (597.0), Autumn Kuopio (594.1), Autumn Oulu (570.4), Autumn Rovaniemi (433.5), and Autumn Vaasa (579.9), missing 24/24 step figures and 5/6 windows (10/100); ruled out by Directive Section 6 (out-of-time and cross-subgroup predictive verification) and the four closed diagnostic checks F1 (`0.126` vs `0.381`), F2 (`0.004` vs `1.047`), F3 (`0.020` vs `0.572`), and F4 (`0.033` vs `0.299`), composite error 3.52 vs 0.123. 2. Direct / face-value ETL route (raw engineer reviews for E1, pooled signed shift for E2, depot wear snapshot alone for E3, raw 2026 Q4 grades for E4) files Defer Kajaani (388.5), Autumn Kokkola (583.5), Autumn Kuopio (576.8), Autumn Oulu (566.8), Autumn Rovaniemi (427.4), and Autumn Vaasa (578.6), composite error 3.62 vs 0.123; and single-step post-hint shortcuts (pooled `k_pool` no-variance E1, raw uncentered busbar angle E2, contact-only single-clock E3, 4-quarter mode smoothing E4) file Defer/Autumn wrong schedules with composite error 2.60 vs 0.123.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2021-2026 asset archives across all four subsystems (deduplicated, test/cancelled excluded, dates and deg/mrad normalized, two non-reliability logs excluded) | assembly-reconciliation | Directive Section 5 conformance rules and raw file keys | exact | method shortcut: leaving duplicate batches, test flags, or mixed mrad/deg units unstandardized | - | Instruction following |
| R2 | Projected 2028 power transformer thermal-overload outage MWh by district (E1: Kajaani 78.12, Kokkola 208.84, Kuopio 90.39, Oulu 262.08, Rovaniemi 86.51, Vaasa 152.71) | missingness-measurement | Directive Section 2 + 2023-2026 SCADA/review/fiber archives and 2026 F1 check | +/-3% or 14-variant spread (Oulu 254.1 to 270.0) | self-confirming check: accepting raw engineer reviews or pilot-trained inverse OLS after unshifted pilot CV despite 15-30 sigma legacy prior shift (L143) | R1 | Step 1 result |
| R3 | Projected 2028 110 kV overhead conductor thermal-sag outage MWh by district (E2: Kajaani 120.64, Kokkola 237.98, Kuopio 92.77, Oulu 187.41, Rovaniemi 65.98, Vaasa 310.50) | modeling | Directive Section 3 + 2021-2026 span panel, register, and busbar angle telemetry and 2026 F2 check | +/-3% or 14-variant spread (Vaasa 301.2 to 319.8) | method shortcut: fitting unsigned magnitude regression on span panel alone while ignoring nominal-offset-masked busbar phase-angle polarity (L130/L136) | R1 | Step 2 result |
| R4 | Projected 2028 MV circuit-breaker switching-failure outage MWh by district (E3: Kajaani 255.87, Kokkola 210.29, Kuopio 74.78, Oulu 139.77, Rovaniemi 50.83, Vaasa 157.30) | investigation-loops | Directive Section 4 + 2022-2025 cohorts, Dec 2026 snapshot, and dated switching pulse log and 2025 F3 check | +/-3% or 14-variant spread (Kajaani 248.18 to 263.56) | unfinished chain: testing pulse log only as static annual aggregates, seeing r ~ 0, and dropping per-breaker post-service wear accruals without rebuilding from each breaker's own last service dates (L140) | R1 | Step 3 result |
| R5 | Projected 2028 underground cable-joint insulation failure MWh by district (E4: Kajaani 50.29, Kokkola 183.93, Kuopio 34.78, Oulu 83.72, Rovaniemi 295.72, Vaasa 72.66) | modeling | Directive Section 5 + 2022-2025 clean cohorts and 2026 quarterly PD inspections and 2026 F4 check | +/-3% or 14-variant spread (Rovaniemi 286.84 to 304.60) | self-confirming check: validating Q4+trajectory model solely on clean 2022-2025 LOCO-CV and applying raw to 2026 diverging symmetric grading noise without HMM deconvolution (L141) | R1 | Step 4 result |
| R6 | Held-out 2025/2026 diagnostic contrast validation across F1 (0.3737 vs 0.3807), F2 (1.0756 vs 1.0465), F3 (0.5820 vs 0.6059), and F4 (0.3034 vs 0.2990) | validation | Closed 2025/2026 archive records and Directive Section 6 accuracy criterion | composite error <= 0.25 vs rivals >= 2.50 | self-confirming check: validating only inside unshifted pilot or clean historical cohorts | R2, R3, R4, R5 | Support (ungraded) |
| R7 | 2028 regional substation overhaul window schedule: Spring 2028 Kokkola, Oulu, Vaasa; Autumn 2028 Kajaani, Rovaniemi; Defer 2029 Kuopio | synthesis | Directive Section 1 additive identity (`E1+E2+E3+E4`) and 420.0 / 620.0 MWh thresholds | exact 6-district window vector | unfinished chain: classifying districts from biased E1-E4 shortcuts (5/6 districts wrong) | R2, R3, R4, R5 | Recommendation |

Carry-forward: Every graded step figure belongs to exactly one independent step (R2 -> Step 1 E1_*, moved only by S1; R3 -> Step 2 E2_*, moved only by S2; R4 -> Step 3 E3_*, moved only by S3; R5 -> Step 4 E4_*, moved only by S4), zero cross-step grading, and R7 grades the 6-district schedule call only (15 pts).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Conformed 2021-2026 archives | Missed | Right | Right |
| R2 Step 1 transformer E1 | Missed | Missed | Right |
| R3 Step 2 conductor E2 | Missed | Missed | Right |
| R4 Step 3 breaker E3 | Missed | Missed | Right |
| R5 Step 4 cable-joint E4 | Missed | Missed | Right |
| R6 Diagnostic checks F1-F4 | Missed | Missed | Right |
| R7 2028 overhaul schedule call | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Any single hard step mechanism named rescues at most 1 of 7 results (+17.5 pts on reflex -> 27.5/100), leaving 4 dependent analytical steps and 0% to 17% step credit under coded post-hint shortcuts
Pair estimate: 10.0 on the v6 rubric (45.0 with any two hard steps lost, 27.5 with any three lost, 10.0 on reflex, rigorous, calibrated, and hedge routes)

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Additive exposure identity | Sum E1+E2+E3+E4 vs omit a subsystem or double-count | Exact additive sum `E1 + E2 + E3 + E4` in MWh/yr | Directive Section 1 verbatim additive definition |
| SF2 | Overhaul window threshold inclusivity | Strict `< 420`, `[420, 620)`, `>= 620` vs inclusive upper | `< 420` Defer 2029, `[420, 620)` Autumn 2028, `>= 620` Spring 2028 | Directive Section 1 threshold table + `same call` (min margin 37.24 MWh) |
| SF3 | Duplicate and cancelled/test archive rows | Deduplicate on record ID and drop TEST/CANCELLED vs keep raw | Retain latest valid record per ID; exclude TEST/CANCELLED | Directive Section 5 archive conformance rule |
| SF4 | Mixed Finnish DD.MM.YYYY vs ISO dates and deg/mrad units | Standardize dates and convert `mrad * 180 / (1000 * pi)` to deg vs raw text | Normalize dates and convert mrad to degrees | Directive Section 5 physical unit conformance + data audit |
| SF5 | Non-reliability operational files (patrols, snow clearing) | Exclude vs include in MWh | Excluded (non-outage site maintenance logs) | Directive Section 1 exclusion clause + zero MWh units |
| SF6 | Step 1 pilot-to-legacy substation stratification | Stratify `LEGACY_OIL_RELAY` vs `FIBER_PILOT` vs pooled pilot OLS | Stratify by `substation_class`; structural forward decompression on legacy | Directive Section 6 cross-subgroup verification + 15-30 sigma legacy shift + F1 (0.374 vs 0.126) |
| SF7 | Step 1 unaudited legacy MCAR imputation | Apply decompressed legacy multiplier vs global pilot SCADA OLS | Apply decompressed legacy multiplier (MCAR audit verified) | Directive Section 6 cross-subgroup verification + 15-30 sigma legacy shift |
| SF8 | Step 1 anchoring estimator family | OLS vs no-intercept OLS, Deming, Huber, Structural EB, WLS, 3-yr | Per-district OLS + lognormal variance decompression | `same call` across all 14 Step 1 variants (max spread 9.89 MWh on Oulu) |
| SF9 | Step 2 busbar telemetry inclusion and nominal centering | Center `(angle_deg - nominal_tap_ref_deg)/10` vs unsigned `|shift|` or raw angle | Centered signed flow index `r_s * shift` + `|shift|` | Directive Section 6 OOT predictive accuracy + F2 (1.076 vs 0.004 unsigned, RMSE 0.337 vs 0.620) |
| SF10 | Step 2 regression functional form | Lognormal OLS+Duan vs Gamma GLM, Ridge, separate +/- slopes, district-separate | Lognormal OLS with Duan smearing | `same call` across all 14 Step 2 variants (max spread 5.40 MWh on Vaasa) |
| SF11 | Step 3 breaker pulse log cycle-phase integration | Post-service `a_contact` + `a_spring` vs static annual totals or snapshot only | Reconstruct both post-service accumulators from Dec 31 backward to last service | Directive Section 6 OOT accuracy + F3 (0.582 vs 0.087 static, > 25 sigma) |
| SF12 | Step 3 wear hazard estimator family | Quasi-Poisson vs Freq x Sev, Ridge, Tweedie, quadratic, 3-yr | Quasi-Poisson log-link GLM on MWh | `same call` across all 14 Step 3 variants (max spread 13.90 MWh on Kajaani) |
| SF13 | Step 4 2026 scoring-year noise deconvolution | 4-state quarterly HMM deconvolution vs raw 2026 Q4 or 2022-25 trajectory OLS | 4-state HMM MLE of `(pi1, eps26)` given historical `P_true` + deconvolved `mu_Z` | Directive Section 6 2026 consistency + F4 lag-2 reversal rate (0.303 vs 0.033, > 30 sigma) |
| SF14 | Step 4 HMM solver and historical window | BFGS MLE vs Baum-Welch, Nelder-Mead, L-BFGS-B, 3-quarter, 3-yr, marginal | 4-quarter BFGS HMM posterior `Z4` expectation | `same call` across all 14 Step 4 variants (max spread 5.91 MWh on Rovaniemi) |
| SF15 | Step 2 2028 conductor age increment | `age_2028 = age_2026 + 2` vs `+ 1` | `age_2028 = age_2026 + 2` (2026 snapshot to 2028 target) | Directive Section 3 explicit 2028 target-year age rule |
| SF16 | Step 3 2028 breaker age increment and scaling | `age_2028 = age_2026 + 2` times `breaker_duty_scale_2028` | Apply 2028 target-year age and filed `district_asset_outlook_2028.csv` scale | Directive Section 4 + `district_asset_outlook_2028.csv` |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Defer / Autumn threshold | 420.0 MWh/yr | `pohjanmaa_2028_overhaul_dispatch_directive.pdf` Sec 1 and `district_asset_outlook_2028.csv` |
| Autumn / Spring threshold | 620.0 MWh/yr | `pohjanmaa_2028_overhaul_dispatch_directive.pdf` Sec 1 and `district_asset_outlook_2028.csv` |
| District 2028 transformer load scales | 0.96 to 1.14 | `district_asset_outlook_2028.csv` (`xfmr_load_scale_2028`) |
| District 2028 breaker duty scales | 0.97 to 1.10 | `district_asset_outlook_2028.csv` (`breaker_duty_scale_2028`) |
| District 2028 cable-joint exposure scales | 0.98 to 1.12 | `district_asset_outlook_2028.csv` (`joint_exposure_scale_2028`) |
| Step 1 per-district anchoring slopes `k_d` & noise `sig2_rev` | measured (`0.23..0.62`) | estimated from `xfmr_fiber_blind_audit_2023_2026.csv` + `xfmr_engineer_postmortem_2023_2026.csv` (14-variant spread <= 9.89 MWh) |
| Step 2 signed busbar flow slope `beta_signed` | measured (`~0.048`) | estimated from `conductor_span_panel_2021_2026.csv` + `busbar_angle_telemetry_2021_2026.csv` (14-variant spread <= 5.40 MWh) |
| Step 3 post-service wear hazard weights (`b_ac`, `b_as`) | measured (`~0.0115`, `~0.0295`) | estimated from `breaker_annual_cohorts_2022_2025.csv` + `breaker_switching_pulse_log_2022_2026.csv` (14-variant spread <= 13.90 MWh) |
| Step 4 historical `P_true`, `mu_Z`, and 2026 `eps26(d)` | measured (`0.34..0.52`) | estimated from `cable_joint_cohorts_2022_2025.csv` + `cable_joint_inspections_2026.csv` (14-variant spread <= 5.91 MWh) |

Variant battery: 14 variants per independent step (56 total step variants, 38,416 full Cartesian combinations across Steps 1 to 4); every variant files the same call (Spring Kokkola/Oulu/Vaasa, Autumn Kajaani/Rovaniemi, Defer Kuopio) with 37.24 MWh/yr minimum threshold clearance.

## Draw

Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: schedule-capacity (2028 overhaul window scheduling per district across Spring 2028, Autumn 2028, Defer 2029)
Weight: investigation (conformation feeds four independent statistical estimation/deconvolution steps)
Data-native sentence: Pohjanmaa Alueverkko Oy's 2028 substation overhaul schedule turns on conforming four disjoint HV/MV condition archives where raw reviews, unsigned load shifts, depot snapshots, and noisy 2026 PD grades each pass naive validation while misstating true physical failure energy.
People: Katriina Harju, Raimo Korpi, Kati Tamminen, Jaakko Lahti, Tuulikki Salmi (from `guard.py names --geo Finland --seed 2210`).

## Deep reasoning

Task type: Grid Reliability & Outage Analysis (ETL conformation into forward 2028 substation overhaul scheduling).
Domain test: Transformer oil-relay vs fiber hot-spot anchoring, 110 kV busbar phase-angle flow polarity sag, MV breaker contact-dress/spring-recharge duty cycles, and quarterly partial-discharge cable-joint insulation grading are strictly electric-grid reliability engineering; swapping nouns into retail or finance breaks every physical mechanism.
Swap: Swapping district names for store regions or bank branches turns phase-angle tap offsets, fault-clearing kA contact erosion, and partial-discharge insulation classes into nonsense.
One-fact test: Telling the solver any single hard step's mechanism rescues at most 1 of 7 results (+17.5 pts, landing at 27.5/100) and still leaves 4 dependent modeling steps; coded 1-step post-hint shortcuts keep 0% to 17% of their own step and miss the call.
Clean-data test: Even after 100% archive deduplication, test-row removal, date normalization, and mrad-to-deg conversion, the careful reflex/rigorous/calibrated pipelines earn 10/100 and mis-schedule 5 of 6 districts.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| None (zero planted rows or hidden flags) | Real process throughout all 6 districts and all years 2021-2026 | No (uniformly active across every district and year, including Kokkola and Kuopio) | Cross-table structural diagnostics F1-F4 | 4 dependent statistical/HMM steps per mechanism | Clean |

## Data provenance

Source: Fully synthetic process simulator (`generator/world.py` importing frozen `generator/core.py` seed `22101`) calibrated to Nordic 110/20 kV transmission/distribution reliability physics.
Behaves like the real thing: Every record is simulated forward from physical asset populations, stochastic event arrival, lognormal severity, continuous busbar load-angle spread, transaction-grain switching events, and Markov degradation chains with zero artificial gaps or step cliffs.
Genuine patterns: District terrain/climate baseline heterogeneity, 220 kV vs 110 kV severity differentials, conductor age/length scaling, heavy-duty breaker multipliers, and convex insulation failure escalation across PD grades 1 to 4.
Problems by process: Nightly SCADA batch duplicates, cancelled commissioning work orders, mixed regional Finnish DD.MM.YYYY vs ISO date exports, mixed deg/mrad RTU telemetry tags, and two routine non-outage site maintenance logs.
Breadth: 6 Finnish districts, 22,200 transformer episodes, 1,200 spans x 6 years (7,200 span-years + 28,800 busbar telemetry rows), 2,400 breakers x 5 years (9,600 cohorts + 244,000 pulse events), and 8,400 cable joints x 5 years (42,000 joint-years x 4 quarters).

## Literal reader

Executing `prompt.txt` and `pohjanmaa_2028_overhaul_dispatch_directive.pdf` word for word fixes the exact population (all 6 districts, 2021-2026 closed records through 31 December 2026), exact additive exposure identity (`E1 + E2 + E3 + E4`), exact 420.0 and 620.0 MWh/yr overhaul window thresholds, exact archive conformance exclusions, exact 2028 target-year age/scale rules, and exact out-of-time / cross-subgroup predictive verification standard, leaving every statistical estimator choice open and forced strictly by the closed data (`F1-F4`, 0/38,416 Cartesian flips).

## Prompt contract

Keep in any voice rewrite: direct opening `When` question on Pohjanmaa Alueverkko's 2028 major overhaul windows against the 420 and 620 MWh thresholds; asset planning's request for each district's 2028 overhaul slot and subsystem failure-energy breakdown from closed records through December 2026 in a scheduling CSV; supporting schedules and calculations in a workbook opening on the district calls. Never add: method hints, file names, rounding instructions, district counts, subsystem names, or AI hedging phrases.

## Frontier check

Precedents: S1 cites `L143` (proven undefeated 0/5 on task22 Arch 9, confirmed pinned); S2 cites `L130`, `L136` (3-for-3 undefeated); S3 cites `L140` (proven undefeated 0/25 on task34 Arch 5); S4 cites `L141` (proven undefeated 0/25 on task34 Arch 5). Zero cracked reflexes `R1..R180` are relied upon.
Shallow path checks: All four wrong routes pass their own shallow/in-distribution diagnostics (pilot CV for S1, 5-fold grouped CV for S2, static-aggregate CV for S3, 2022-2025 LOCO-CV for S4).
Assumption made false: Pilot-to-legacy prior invariance (S1), unsigned shift symmetry (S2), static annual switching sufficiency (S3), and clean historical grading error stability into 2026 (S4).
Forcing: 0/38,416 Cartesian variant flips (min margin 36.74 MWh/yr), 0/8 +/-20% forcing flips across all four streams, 5/5 consecutive seeds (`22101..22105`) 39/39 CORE PASS level 5.
Noun swap: Swapping nouns breaks all four electric-grid physical laws.
Run routes: All four recorded run routes (`calibrated`, `cutoff`, `generous`, `hedge`) plus 6 cutoff blends and `calibrated:pilot_inv_ols_S1_only` file wrong calls and score 10 to 16 on the v6 rubric.
Validation handles: Zero validation handles; no shipped file scores 2028 outcomes or unobserved legacy/2026 latent totals.
Forward window: Target year 2028 strictly outside 2021-2026 closed history, with explicit 2028 dispatch shifts, +2 year asset aging, Dec-2026 cycle phases, and 2026 latent cable-joint states.

## Stump factorial

Reflex route: Raw engineer reviews (S1) + unsigned `|shift|` Gamma GLM (S2) + depot snapshot only (S3) + raw 2026 Q4 grades (S4) files Defer Kajaani (397.7), Autumn Kokkola (599.1), Autumn Kuopio (591.1), Autumn Oulu (579.0), Autumn Rovaniemi (435.4), and Autumn Vaasa (596.0) -> 0/24 step figures in band, wrong call, 10/100.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 | stump | Raw postmortem reviews / pilot inverse OLS | 15-30 sigma legacy shift + F1 (`0.374` vs `0.126`) | Oulu 544.1 Autumn (pilot OLS 545.6 Autumn), 62/100 | Wrong call (5/6 wrong), 28/100 | No: pooled `k_pool` no-variance keeps 17% of R1 and misses call |
| S2 | stump | Unsigned `|shift|` Gamma/OLS | 2026 signed alignment F2 (`1.076` vs `0.004`) | Vaasa 555.5 Autumn, 62/100 | Wrong call (5/6 wrong), 28/100 | No: uncentered busbar angle keeps 0% of R2 and misses call |
| S3 | stump | Snapshot + static annual pulse aggregates | 2025 phase-quartile F3 (`0.536` vs `0.020`) | Kajaani 364.8 Defer, 62/100 | Wrong call (5/6 wrong), 28/100 | No: contact-only single clock keeps 0% of R3 and misses call |
| S4 | stump | Clean 2022-2025 Q4/trajectory OLS | 2026 lag-2 reversal F4 (`0.303` vs `0.033`) | Rovaniemi 383.9 Defer, 62/100 | Wrong call (5/6 wrong), 28/100 | No: 4-quarter mode smoothing keeps 0% of R4 and misses call |

## Open members

Direct route: Raw reviews (E1) + pooled signed shift (E2) + depot snapshot (E3) + raw 2026 Q4 grades (E4) files Kajaani 388.5 (Defer), Kokkola 583.5 (Autumn), Kuopio 576.8 (Autumn), Oulu 566.8 (Autumn), Rovaniemi 427.4 (Autumn), Vaasa 578.6 (Autumn).

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Kajaani | +84.8 above 420 (Autumn) | 13.9 | 397.7 (Defer) | 388.5 (Defer) | S3 |
| Kokkola | +223.5 above 620 (Spring) | 7.7 | 599.1 (Autumn) | 583.5 (Autumn) | multi-step |
| Kuopio | -131.4 below 420 (Defer) | 5.35 | 591.1 (Autumn) | 576.8 (Autumn) | multi-step (upward) |
| Oulu | +56.5 above 620 (Spring) | 9.94 | 579.0 (Autumn) | 566.8 (Autumn) | S1 |
| Rovaniemi | +74.5 above 420 (Autumn) | 5.91 | 435.4 (Autumn) | 427.4 (Autumn) | S4 (single drop 383.9 Defer) |
| Vaasa | +48.0 above 620 (Spring) | 5.49 | 596.0 (Autumn) | 578.6 (Autumn) | S2 |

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
- **Architecture 7 (2026-12-11, Red Austral de Transmision S.A. 2027 regional standby reserve certification, Chile, seed 22701), spent before submission after the 2026-12-11 closed-strategy and house-template audit:** although Response 1 scored 35.0/100 (missing Steps 2 and 3) and Holistic Audit v6 passed 5/5, Step 1 (OS-21 immortal time, cracked by Run 1 as R152) and Step 3 (OS-03 survivorship attrition, repeating approved ag_task5 v5 Step 2) sit on the client's 55 closed Overused Stumping Strategies list, and the pack hit 5/6 house-template tells (6 regional zones, 2027 Standard PDF, crosswalk, 2027 plan XLSX with DRAFT_2026, Step1/2/3 audit workbook). Re-rooted to Architecture 8 in Scotland.
- **Architecture 8 (2026-12-12, Caledonian Grid Transmission Ltd Winter 2027/28 synchronous-condenser call-off, Scotland, seed 22801), spent on its single-response platform run (`runs/arch8_run1.md`, `runs/arch8_triage.md`, `runs/arch8_holistic_check_v6.md`):** a 1h 29m / 407-resource frontier solver landed the exact GBP 36.00M call-off schedule (`P08_Nov, P10_Jan, P12_Mar`) and cracked all three designed open mechanisms unprompted: Step 1 signed sending-bus SCADA thermal interaction (`5/5` in band, logged as `R158`/`R160`, exposed by explicit brief scope naming, `1.77x` heteroscedastic bowtie vs `|shift|`, and bimodal FY28 shifts), Step 2 52/53-week operating-calendar drift (`4/5` in band via 1st-order Taylor finite-difference shift, logged as `R159`/`R161`, exposed by explicit brief 53-week announcement and `-41%/+57%` monotonic boundary-week cliffs), and Step 3 bypass-busbar BSP pilot single-reader blind spot (`5/5` within `0.56%`, logged as `R160`/`R162`, exposed by explicit brief listing of all 5 tables, `10x-20x` non-overlapping sag gap, and `R^2 = 0.9212` linear mediation chain). Run triage scored `80.0/100` (`REDESIGN`) and Holistic Audit v6 returned `failed` (score `2`, mean `0.63`). Re-rooted to Architecture 9 in Northern Italy (`Rete Elettrica Padana S.p.A.`) on three brand-new genuinely open lessons (`coincidental_agreement_joint_frequencies`, `served_state_outlives_source_failure`, `anchored_second_reading`) with zero explicit brief table checklists and genuine self-confirming diagnostics on every step.
- 2026-12-12, architecture 9 calibration (`seed 22902`, verified `5/5` seeds `22901..22905`): initial `simulate_step2` permuted feeder size and persistence without permuting `feeder_tier` (`v_2028`), causing +/-4.5 min/cust/yr cross-seed `E2` swings on Verona and Modena, and initial `N_POLLS_HIST = 720` with `beta_s = 0.09` left only ~16 independent DOWN bursts per sticky feeder; permuting `feeder_tier` physically with feeder size and moving to `1,080` sequential 1.5-hour polls (`129,600` rows) with `beta_s = 0.12-0.15` achieved `5/5` consecutive seeds (`22901..22905`) passing `37/37 CORE PASS level 5` with `0/16,875` total Cartesian flips (`0/3,375` per seed) and production seed `22902` holding `0/6` +/-20% single-stream forcing perturbations at `4.00` min/cust/yr minimum margin.
- **Architecture 9 (2026-12-12, Rete Elettrica Padana S.p.A. 2028 ARERA TIQE readiness tiers, Northern Italy, seed 22902), spent on its single-response platform run (`runs/arch9_run1.md`, `runs/arch9_triage.md`, `runs/arch9_holistic_check_v6.md`):** a 44-minute stdlib-only frontier rollout landed the exact 5-area call and cracked Step 1 (`5/5` in band, `R179`, via a 14x SD / 185x variance separation in `ln(crew_cmi/ticket_cmi)` bypassing FPI skew) and Step 2 (`R180`, via a `0.346`-wide empty `p11` chasm + explicit K-consecutive-tick freshness rule enabling 2-line CTMC eigenvalue scaling), while **Step 3 (`L143`, `anchored_second_reading` under 12.9-29.8 sigma legacy prior shift) HELD cleanly (`0/5` in band, `-35.4%` to `+33.2%`, confirmed `pinned` by Holistic Audit v6)** even after Response 1 measured all five exact anchoring slopes `k_a`, because unshifted pilot CV deceived it into pilot-trained inverse OLS plus global pilot SCADA OLS on unaudited legacy rows. Holistic Audit v6 returned `failed` (score 2, mean `0.75`, correctness passed, determinism pinned); run-triage `65.0` strict / `75.0` counterfactual (`REDESIGN`). Re-rooted to Architecture 10 in Northern and Central Finland (`Pohjanmaa Alueverkko Oy`) with **four independent all-hard open steps (`17.5 / 17.5 / 17.5 / 17.5` + `15 REC` + `10 IF`)** carrying forward proven `L143` (tightened so `pilot_inv_ols` alone flips Oulu by -74.4 MWh) alongside three Dec-12-undefeated open lessons (`L130/L136`, `L140`, `L141`-class HMM deconvolution).
