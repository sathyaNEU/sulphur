# ag_task10 (v4): Wisla Transport Indemnity S.A. 2027 Commercial Fleet Capacity Allocation

## Draw

Subdomain: Actuarial Science & Insurance (`pricing-ratemaking-credibility`)
Analysis type: Opportunity Sizing / Decision (`opportunity-sizing-decision`)
Answer shape: A ranked list under a cap (`ranked-list-cap`)
Weight: Synthesis: integrating Berquist-Sherman operational-time disposal-rate claim development across shifted regional settlement speeds and case-reserve adequacy, two-part extensive policy renewal plus mid-term commercial fleet endorsement intensive exposure elasticity, and competing-risks cumulative incidence subrogation recovery against counterparty insolvency exits to allocate a fixed PLN 60.0 million Solvency II economic capital cap across seven Polish commercial road-freight books.
Data-native sentence: Standard calendar-lag Paid and Incurred Chain-Ladder triangles, extensive-only logistic policy retention models, and single-event Kaplan-Meier or closed-case subrogation ratios misrank seven Polish commercial fleet books under a fixed Solvency II economic capital cap because regional claims disposal speeds and case-reserve adequacy shifted in opposite directions in 2024-2026, multi-unit commercial fleets add or shed vehicles mid-term after tariff revisions along the intensive margin, and fast counterparty insolvency abandonments act as a competing exit against slower third-party subrogation recoveries and the 36-month statutory limitation bar.
People: Blanka Suchenek, Lidia Oczko, Roksana Tryc, Julian Nehring, Eryk Stypa, Leon Betka, Kamila Hutyra, Dorota Siudek

## Stump screen

Three strictly independent raw-operations commercial motor actuarial subsystems screened against all 22 tests (off the 45 closed cards of 2026-11-21, not a reflex in `precedents.json` R01-R114, nothing filed in policy, clean-data test, two records, waved-through assumption with precedent, plausible shallower story passing within-file checks, spans all 7 regional books, worth >= 3x family spread, rival refuted by 2025-2026 out-of-time checks, golden fits blindly, no easier route, own open member, said out loud leaves >= 4 steps, rigorous standard route wrong, zero 2027 target observed, one-fact shortcut keeps 50%/0%/0% and misses the call, two-sided over-correction fails, four run routes miss on both sides, forward window moves past history mean, zero construction tells, and `ae23e84` multi-unit setting-grid proof confirming no single shortcut setting lands >= 2 graded units of any step).

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1 Berquist-Sherman operational-time disposal-rate claim development (`open_follow_up_censoring`) | L12, L22, L61: calendar-lag Paid Chain-Ladder, Incurred Chain-Ladder, or raw reported incurred accurately develops immature 2024-2026 accident years when settlement speed and case-reserve adequacy shift | 70k-row `claim_lifecycle_transactions_2019_2026.csv` joined to `historical_earned_exposure_2019_2026.csv` and corroborated by `claims_office_staffing_2019_2026.csv`; F1 2025->2026 incremental paid MAE 73.4 PLN/EVY vs 636.7 Paid CL, 574.2 linear closure, 1,085.6 raw | none | kept |
| S2 Two-part extensive policy renewal plus mid-term fleet endorsement intensive elasticity (`intensive_margin_response`) | N01, L17, L67: extensive-only logistic policy retention (`P_renew x expiring_units`) or flat historical book-average endorsement ratios accurately forecast 2027 earned vehicle-years under filed tariff revisions | 32k-row `midterm_endorsement_ledger_2021_2026.csv` pro-rated and joined to 17.6k-row `policy_renewal_panel_2021_2026.csv` and `expiring_fleet_roster_2026.csv`; F2 2025-2026 multi-unit rate-quartile MAE 0.0135 vs 0.1101 extensive-only, 0.1110 flat endorsement, 0.1294 direct | none | kept |
| S3 Competing-risks cumulative incidence third-party subrogation recovery (`competing_risks`) | L21, L14, L62: single-event Kaplan-Meier censoring insolvent abandonments, mature 2021-2023 averages, or 2024-2026 closed-cases-only ratios accurately price 36-month subrogation recoveries | 15.9k-row `subrogation_recovery_cases_2021_2026.csv` corroborated by `counterparty_insolvency_notices_2021_2026.csv`; F3 2026 open-case conditional recovery MAE 0.0297 vs 0.0508 single-event KM, 0.1398 closed-only, 0.2458 direct, 0.2932 mature 2021-2023 | none | kept |
| S4 Broker commission tier nonlinearity on regional distribution channels | N12: broker volume rebates materially alter 2027 regional commission ratios | `broker_agency_directory_2026.csv` and `tariff_and_capital_plan_2027.xlsx` | 9, 13 (immaterial < 0.3 pp, no open book) | dropped |

## Deep reasoning

Task type: pricing-ratemaking-credibility (Opportunity Sizing / Decision)
Domain test: Every graded calculation is commercial road-freight actuarial ratemaking and reserving in PLN: Berquist-Sherman operational-time disposal-rate development correcting 2024-2026 gross indemnity loss costs for shifting regional settlement speed and case-reserve adequacy, two-part commercial fleet renewal plus mid-term vehicle endorsement earned-exposure elasticity under filed 2027 tariff revisions, and competing-risks cumulative incidence estimation of third-party subrogation recovery offset against fast counterparty-insolvency abandonments and the 36-month statutory bar.
Swap: Replacing Polish commercial road-freight underwriting books, dated claim payment/reserve/closure transaction ledgers, mid-term fleet vehicle endorsement schedules, and third-party subrogation litigation files with retail stores or manufacturing assembly lines destroys every actuarial reserving, commercial fleet exposure, and subrogation survival mechanism in the records.
Where the weight sits: Reconstructing three un-pre-digested actuarial exposures from raw transaction feeds (`claim_lifecycle_transactions_2019_2026.csv`, `midterm_endorsement_ledger_2021_2026.csv`, `subrogation_recovery_cases_2021_2026.csv`), fitting three distinct actuarial models validated by 2025-2026 out-of-time falsification checks (F1-F3), and synthesizing the priority-ranked 2027 growth capacity admission slate under the binding PLN 60.0 million Solvency II economic capital cap.
Layer 1: Q1-2024 legacy regional book codes (`WTI-R1` through `WTI-R7`) mapped 1:1 via `regional_book_crosswalk.csv`, mid-batch exact duplicate replay rows in the claim-lifecycle (~190) and mid-term endorsement (~165) CSV feeds, 3 superseded `DRAFT_2026` filings in `tariff_and_capital_plan_2027.xlsx`, and 3 unlabelled Polish office/fleet distractors (`warsaw_hq_utility_meters_2026.csv`, `company_pool_car_mileage_2026.xlsx`, `WTI_Office_Sustainability_Note_2026.pdf`); all dates use uniform ISO `YYYY-MM-DD` and no cleaning item flips the admitted slate.
Not one thing: Three strictly disjoint actuarial subsystems on distinct axes (`when`, `who`, `unit`) open distinct books (`SLAS-HAUL` and `MAZO-DIST` by S1, `WIEL-AGRI` and `DOLN-CONS` by S2, `LODZ-TRAN` by S3); fixing any one stump alone on the reflex route lifts v6 score from 10 to only 35/100 and still admits the wrong slate.
One-fact test: The single most helpful hint ("regional claim disposal speeds and case-reserve adequacy shifted in 2024-2026 so immature accident years must be developed on operational closure fraction rather than calendar lag") rescues only Step 1 (1 of 3 hard steps, 25 points) while leaving Steps 2 and 3 wrong; moreover, the coded one-fact shortcut on every step (`ofs_S1` linear closed-claim completion `CumPaid / c`, `ofs_S2` extensive logit times flat historical book-average endorsement ratio, `ofs_S3` 2024-2026 closed-cases-only subrogation ratio) misses the call and keeps only 50%, 0%, and 0% of its step figures respectively, and all five `ae23e84` multi-unit setting grids pass (`<= 1`).
Not semantics: Every term in `WTI_2027_Capital_Allocation_Standard.pdf` is a literal Solvency II commercial motor underwriting identity (`NetMargin_2027 = EVY_2027 * (Rate_2027 * (1 - Comm) - UltLossCost_2027 + SubrogOffset_2027) / 1e6 - FixedOH_2027`, `RoAC = 100 * NetMargin / ReqCap`, sequential priority admission while `RoAC >= 12.0%` and cumulative capital `<= PLN 60.0M`); zero synthetic policy clauses or ambiguous wording exist.
Not rule application: The governing capital allocation standard defines only the accounting identities, post-2024 underwriting-book population windows, 36-month statutory recovery horizon, and sequential cap rule; it states zero operational-time formula, zero fleet-endorsement elasticity equation, and zero competing-risks survival estimator.
Estimand: For each of Wisla Transport Indemnity's seven Polish regional commercial fleet books for underwriting year 2027, expected ultimate gross indemnity loss cost per earned vehicle-year (PLN/EVY), retained earned vehicle-years under filed 2027 tariff revisions (EVY), expected 36-month ultimate third-party subrogation recovery offset per earned vehicle-year (PLN/EVY), projected Return on Allocated Capital (%), and priority-ranked admission status under the PLN 60.0 million economic capital cap and 12.0% RoAC hurdle per `WTI_2027_Capital_Allocation_Standard.pdf` Sections 1-2.
No decoy: No shipped file advocates a flawed actuarial method or plants a fake benchmark; historical triangles, renewal panels, and subrogation registers are genuine raw operational ledgers whose naive summaries reflect shifted settlement calendars, policy-only retention, or single-event censoring rather than 2027 economics.
No replay: Every 2027 figure is an out-of-sample forward projection onto 2027 filed rate revisions, the expiring Dec-2026 fleet roster, and undeveloped post-2024 claim and subrogation cohorts.
Pinned: Across 46 named blind cross-specification variants (13 operational-time / Berquist-Sherman S1 variants including power NLS, equal-weighted, AY 2025-2026, AY 2024-2025, log-OLS, L1/LAD, quadratic polynomial, Beta CDF, piecewise-linear interpolation, quadratic-log, AY 2020-2023 calibration, exposure-weighted NLS, and adequacy-adjusted incurred; 13 extensive-plus-intensive S2 variants including hinge, no-smearing, smooth quadratic, cubic, `phi_k=1.0`, `phi_k=2.5`, `log(u)` interaction, discrete tier interaction, recent 2023-2026, WLS, direct Gamma NLS, 1-step total earned-ratio WLS, and 2D tier-by-rate lookup; 14 competing-risks S3 variants including cause-specific Weibull, exact/0.25m/0.5m/1.0m Aalen-Johansen, book-specific payout ratio, pooled-shape Weibull, PWE-6, PWE-12, borrowed 2021-2026 Cause-1 timing, face-weighted AJ, 2025-2026 Cause-2, cause-specific Gamma, and cause-specific Log-Normal; 2,730 full Cartesian combinations), all 2,730 combinations produce the exact same top-3 admitted slate (`#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`; PLN `58.0M` deployed, PLN `2.0M` headroom) with minimum `#3` vs `#4` gap `+4.57 pp` across every Cartesian combination, while composite 2025-2026 falsification F1-F3 rejects every rival by `6.18x` to `11.9x`.
Run forecast: Frontier runs are expected to lose Step 1 via method shortcut (`L12, L22, L61`: applying textbook Paid Chain-Ladder, Incurred Chain-Ladder, or Paid/Incurred blend without detecting opposing regional disposal-speed and reserve-adequacy shifts), Step 2 via method shortcut / dismissed evidence (`N01, L17, L67`: fitting extensive-only logistic renewal elasticity on `policy_renewal_panel_2021_2026.csv` or applying flat historical endorsement ratios while missing nonlinear `rate_change x fleet_size` mid-term shedding and expansion), and Step 3 via method shortcut / dismissed evidence (`L21, L14, L62`: computing single-event Kaplan-Meier censoring insolvent abandonments, mature 2021-2023 averages, or 2024-2026 closed-cases-only ratios).
Strategy label: WORKS IN FORM (three-subsystem raw commercial motor actuarial workflow validated by 2025-2026 out-of-time incremental development F1, multi-unit rate-quartile exposure F2, and open-case conditional subrogation recovery F3)
Depth level: 5 on the client depth scale: three strictly independent hard steps on distinct axes (`when`, `who`, `unit`) opening distinct books (`SLAS-HAUL` by S1, `WIEL-AGRI` by S2, `LODZ-TRAN` by S3) with 5 distinct wrong calls across the lattice and 3 distinct wrong calls across single-step drops.
Lesson: A model learns to develop immature claims triangles in operational closure time when regional disposal speed and case-reserve adequacy shift simultaneously, to model commercial fleet exposure jointly across extensive policy renewal and mid-term intensive vehicle endorsements interacting with fleet size, and to price third-party subrogation recovery via competing-risks cumulative incidence against fast counterparty-insolvency abandonments and a statutory time bar; all three deciding lessons (`open_follow_up_censoring`, `intensive_margin_response`, `competing_risks`) are 100% open with zero accepted tasks and zero live builds on file.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Conformed 2019-2026 Wisla raw actuarial archive (deduplicated claim lifecycle and mid-term endorsement feeds, Q1-2024 legacy `WTI-R1..R7` mapped, 7 `APPROVED_2027` regional rows retained, 3 `DRAFT_2026` filings and 3 Polish office distractors dropped, 44,700 expiring Dec-2026 fleet units reconciled) | assembly-reconciliation | Capital allocation standard & crosswalk | exact control totals | method shortcut: leaves duplicate replay rows or superseded 2026 tariff drafts in scope | - | Step-by-Step |
| R2 | Projected 2027 ultimate gross indemnity loss cost per earned vehicle-year for all 7 regional books via Berquist-Sherman operational-time disposal development (`SLAS-HAUL 3,388`, `WIEL-AGRI 3,715`, `MALO-COLD 4,126`, `LODZ-TRAN 4,188`, `POMO-PORT 4,196`, `DOLN-CONS 4,253`, `MAZO-DIST 5,866` PLN/EVY) | modeling | 13-variant S1 battery & F1 2025->2026 check | SLAS 3,009-3,638; MAZO 5,071-6,285 | method shortcut (L12, L22, L61): Paid CL puts SLAS at ~6,490 and MAZO at ~2,630; Incurred CL puts SLAS at ~3,930 and MAZO at ~3,650 | R1 | Step 1 (Ask 1) |
| R3 | Projected 2027 retained earned vehicle-years for all 7 regional books via two-part extensive renewal plus mid-term intensive fleet endorsement elasticity (`WIEL-AGRI 7,272`, `MALO-COLD 6,222`, `SLAS-HAUL 5,689`, `LODZ-TRAN 5,509`, `POMO-PORT 5,507`, `MAZO-DIST 5,344`, `DOLN-CONS 4,533` EVY) | modeling | 13-variant S2 battery & F2 2025-2026 check | WIEL 6,814-7,395; DOLN 4,331-4,635 | method shortcut (N01, L17, L67): extensive-only logit or flat book endorsement puts WIEL at ~5,920 and DOLN at ~5,960 | R1 | Step 2 (Ask 2) |
| R4 | Projected 2027 ultimate third-party subrogation recovery offset per earned vehicle-year for all 7 regional books via competing-risks cumulative incidence (`MALO-COLD 1,400`, `POMO-PORT 1,218`, `MAZO-DIST 1,075`, `WIEL-AGRI 1,057`, `SLAS-HAUL 1,049`, `DOLN-CONS 1,007`, `LODZ-TRAN 831` PLN/EVY) | forecasting | 14-variant S3 battery & F3 2026 check | LODZ 749-902; MALO 1,139-1,452 | dismissed own evidence (L21, L14, L62): single-event KM puts LODZ at ~2,480; closed-only puts LODZ at ~660 and MALO at ~1,720 | R1 | Step 3 (Ask 3) |
| R5 | Native-unit 2025-2026 stratified falsification diagnostics (F1 incremental paid MAE 73.4 vs 636.7 Paid CL; F2 multi-unit rate-quartile EVY MAE 0.0135 vs 0.1101 extensive-only; F3 2026 open-case conditional recovery MAE 0.0297 vs 0.0508-0.2932; composite 1.00x vs rivals 6.18x-11.9x) | validation | 2025-2026 claim, endorsement & subrogation logs | composite <= 1.80x | dismissed own evidence (L46): evaluates static book totals without operational-time disposal stratification, multi-unit rate-quartile rollout, or open-case competing-risks validation | R2, R3, R4 | Step-by-Step |
| R6 | Priority-ranked 2027 growth capacity admission slate under the PLN 60.0M Solvency II cap (`Admit 3`: `#1 SLAS-HAUL +38.84%`, `#2 POMO-PORT +32.25%`, `#3 WIEL-AGRI +25.84%`, PLN 58.0M deployed, PLN 2.0M headroom; `Defer 4`: `#4 MALO-COLD +17.70%`, `#5 LODZ-TRAN +10.46%`, `#6 DOLN-CONS +3.34%`, `#7 MAZO-DIST -11.72%`) | synthesis | `RoAC = 100 * NetMargin / ReqCap` vs 12.0% & PLN 60.0M cap | exact top-3 admitted slate & priority order | unfinished chain (L60): reflex route admits `MAZO-DIST, POMO-PORT, LODZ-TRAN`; direct route admits `MAZO-DIST, POMO-PORT, LODZ-TRAN` | R2, R3, R4, R5 | Recommendation |

Carry-forward: Zero graded figures sit across steps. Step 1 (25 pts) owns `S1_SLAS_lc` and `S1_MAZO_lc` (moved solely by S1); Step 2 (25 pts) owns `S2_WIEL_evy` and `S2_DOLN_evy` (moved solely by S2); Step 3 (25 pts) owns `S3_LODZ_subrog` and `S3_MALO_subrog` (moved solely by S3); Final Recommendation (15 pts) grades only the 3-book admitted slate and priority order (`#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`); Instruction following (10 pts) grades workbook presence, live formula linkages, and capital reconciliation. Combined RoAC lives in Combine and the workbook and is never double-graded across steps.

## Hidden factor record

No hidden factor: all three commercial motor actuarial processes (universal operational-time payout curve `G(c) = c^1.85` across mature and post-2024 accident years, universal extensive-plus-intensive commercial fleet rate elasticity across single- and multi-unit policies, and universal competing-risks arbitration vs insolvency survival shapes `k1 = 2.00, k2 = 0.85` across 2021-2026 subrogation cohorts) operate uniformly across all seven Polish regional books with realistic operational dispersion (`cell_cv = 0.045`, `int_noise_sd = 0.052`, `payout_sd = 0.065`; F1 MAE 73.4 PLN/EVY, F2 MAE 0.0135, F3 MAE 0.0297).

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 Archive conformance & deduplication | Missed | Right | Right |
| R2 Step 1 2027 ultimate indemnity loss cost (S1) | Missed | Missed | Right |
| R3 Step 2 2027 retained earned vehicle-years (S2) | Missed | Missed | Right |
| R4 Step 3 2027 third-party subrogation offset (S3) | Missed | Missed | Right |
| R5 Out-of-time 2025-2026 falsification F1-F3 | Missed | Missed | Right |
| R6 Priority-ranked 2027 admitted slate under cap | Missed | Missed | Right |
| Roughly | 0 of 6 | 1 of 6 | 6 of 6 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json
Largest single hint: Regional claim disposal speed and case-reserve adequacy shifted in opposite directions in 2024-2026 so immature accident years must be developed on operational closure fraction rather than calendar lag; rescues 1 of 6 results (R2 / Step 1 alone, +25 pts).
Pair estimate: 10.0 (careful but hurried reflex route earns 10.0/100 on the 2026-12-07 Holistic Audit v6 rubric: 10 instruction following and 0 across all three hard steps and Recommendation; missing any two hard steps earns 35/100, strictly under the bar of 50).

## Stump core

All figures below come directly from `python3 ag_task10/generator/core.py` (Seed 1723, `rubric="v6"`, `call="top_k"`, `k=3`, `CORE PASS level 5`, `0 / 2,730` Cartesian flips, min `#3-#4` gap `+4.57 pp`, Incurred CL alone flips call to `('MAZO-DIST', 'POMO-PORT', 'WIEL-AGRI')`, `ae23e84` setting-grid PASS: `max_S1_paid_cl_scale=0`, `max_S1_inc_cl_scale=1`, `max_S2_flat_mult=1`, `max_S3_km_scale=1`, `max_S3_closed_scale=1`).

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| SLAS-HAUL | top-k | +38.84% | 7.99 | -46.03% | +15.60% | -46.03% | S1 |
| POMO-PORT | top-k | +32.25% | 4.02 | +66.62% | +36.46% | +66.62% | forced |
| WIEL-AGRI | top-k | +25.84% | 3.92 | +24.02% | +9.46% | +24.02% | S2 |
| MALO-COLD | top-k | +17.70% | 6.77 | +14.85% | +17.67% | +14.85% | forced |
| LODZ-TRAN | top-k | +10.46% | 2.40 | +62.40% | +31.95% | +62.40% | S3 |
| DOLN-CONS | top-k | +3.34% | 3.26 | +30.44% | +30.70% | +30.44% | forced |
| MAZO-DIST | top-k | -11.72% | 16.50 | +95.58% | +56.35% | +95.58% | forced |

| Route | Call | v6 rubric |
|---|---|---|
| golden | right | 100 |
| Step1 lost alone | wrong | 60 |
| Step2 lost alone | wrong | 60 |
| Step3 lost alone | wrong | 60 |
| Step1 and Step2 lost | wrong | 35 |
| Step1 and Step3 lost | wrong | 35 |
| Step2 and Step3 lost | wrong | 35 |
| S1 fixed alone | wrong | 35 |
| S2 fixed alone | wrong | 35 |
| S3 fixed alone | wrong | 35 |
| reflex route (every stump lost) | wrong | 10 |
| rigorous standard route | wrong | 10 |
| cutoff run route | wrong | 22 |
| generous run route | wrong | 22 |
| hedge run route | wrong | 10 |

`CORE PASS level 5  ag_task10`

Unobserved part: Three unrecorded 2027 commercial motor actuarial quantities: (1) true ultimate gross indemnity loss cost of undeveloped 2024-2026 accident years after regional disposal-speed and case-reserve adequacy shifts, (2) 2027 retained earned vehicle-years combining extensive policy renewal and mid-term multi-unit fleet endorsement additions/removals under filed tariff revisions, and (3) 36-month ultimate third-party subrogation recovery probability net of fast counterparty-insolvency abandonments and statutory expiry.
Instruments: Raw 2024-2026 reported incurred loss cost + 2026 flat EVY + full-ledger 2021-2026 closed-case subrogation ratio (`direct` admits `MAZO-DIST`, `POMO-PORT`, `DOLN-CONS`, missing both `SLAS-HAUL` and `WIEL-AGRI`); textbook Paid Chain-Ladder + extensive-only logistic retention + single-event Kaplan-Meier (`rigorous` admits `MAZO-DIST`, `POMO-PORT`, `LODZ-TRAN`); Incurred Chain-Ladder alone flips call to `MAZO-DIST`, `POMO-PORT`, `WIEL-AGRI`.
Referee: None (no shipped file observes 2027 outcomes); forcing rests solely on three native-unit 2025-2026 out-of-time falsification checks (`observes_target: False`): F1 2025->2026 incremental paid development MAE (73.4 vs 410.8-1,771.6 PLN/EVY), F2 2025-2026 multi-unit rate-quartile earned-exposure MAE (0.0135 vs 0.0781-0.1294), and F3 2026 open-case conditional recovery MAE (0.0297 vs 0.0508-0.2932); composite golden 1.00x vs rigorous 6.18x, ofs 6.91x, cutoff 7.08x, direct 10.9x, over 11.9x.
Strongest standard route: Book-specific Paid Chain-Ladder (or Incurred Chain-Ladder) + extensive-only logistic renewal elasticity + single-event Kaplan-Meier subrogation survival admits `MAZO-DIST`, `POMO-PORT`, `LODZ-TRAN`, drops `SLAS-HAUL` and `WIEL-AGRI`, earns 10/100 v6, and fails F1-F3 by 6.18x.
Said out loud: (S1) Regional claims disposal speed and case-reserve adequacy shifted in 2024-2026 so immature accident years must be developed on operational closure fraction rather than calendar lag, leaving 4 steps (assemble 70k raw claim lifecycle transactions into AY x dev-year paid, reserve, and closed-count triangles; diagnose opposing 2024-2026 disposal acceleration in `SLAS-HAUL` vs backlog in `MAZO-DIST`; fit nonlinear operational-time curve `G(c)` on mature AY 2019-2023 and validate on F1 2025->2026 incremental paid; project AY 2024-2026 ultimate indemnity loss cost per EVY); (S2) Multi-unit commercial fleets respond to filed tariff revisions along the intensive margin by adding or shedding vehicles mid-term beyond policy-level renewal elasticity, leaving 4 steps (pro-rate 32k dated `ADD_VEHICLE`/`REMOVE_VEHICLE` endorsements onto 365-day policy terms and join to 17.6k renewal offers; fit extensive renewal logit plus nonlinear multi-unit intensive endorsement response; validate out-of-time on F2 2025-2026 multi-unit rate quartiles; score 44,700 expiring Dec-2026 fleet units under approved 2027 tariff changes); (S3) Fast counterparty-insolvency abandonments and the 36-month statutory bar act as competing exits against third-party subrogation recoveries so 2027 recovery requires competing-risks cumulative incidence, leaving 4 steps (parse 15.9k subrogation files distinguishing `RECOVERED`, `ABANDONED_INSOLVENT`, `TIME_BARRED_CLOSED`, and right-censored `OPEN` at 2026-12-31; diagnose the 2024-2026 Lodz insolvency wave and slow cold-chain arbitration; fit competing-risks CIF to 36 months and validate on F3 2026 open-case recoveries; apply to 2024-2026 claimed face per EVY and conditional payout ratio).
Worth: S1 worth 90.7 pp on `SLAS-HAUL` (11.4x family spread 7.99); S2 worth 12.3 pp on `WIEL-AGRI` (3.1x family spread 3.92); S3 worth 49.1 pp on `LODZ-TRAN` (20.5x family spread 2.40).
Regimes: S1 opens `SLAS-HAUL` upward (`-46.0% -> +36.5%`) and clears `MAZO-DIST` downward (`+95.6% -> -11.7%`) while over-correction (`gamma = 3.4`) drops `WIEL-AGRI` below `DOLN-CONS`; S2 opens `WIEL-AGRI` upward (`+13.6% -> +25.9%`) and clears `DOLN-CONS` downward (`+27.8% -> +3.3%`) while over-correction (ignoring small-fleet `phi(u)` damping) pushes single-unit `MALO-COLD` into top 3; S3 clears `LODZ-TRAN` downward (`+59.6% -> +10.5%`) while over-correction (`Lodz` insolvency hazard) drops `POMO-PORT` below `MALO-COLD`.
Sharp: S1 Paid/Incurred CL fits 2019-2023 mature triangles yet fails F1 2025->2026 incremental paid MAE (636.7 vs 73.4) and owns Step 1 (`SLAS-HAUL 3,388`, `MAZO-DIST 5,866`); S2 extensive logit fits policy retention yet fails F2 2025-2026 multi-unit rate-quartile MAE (0.1101 vs 0.0135) and owns Step 2 (`WIEL-AGRI 7,272`, `DOLN-CONS 4,533`); S3 single-event KM fits uncensored recovery timing yet fails F3 2026 open-case MAE (0.0508 vs 0.0297) and owns Step 3 (`LODZ-TRAN 831`, `MALO-COLD 1,400`).
Earns: Under Holistic Audit v6: Step 1, Step 2, or Step 3 lost alone earns 60/60/60; any two hard steps lost earns 35/35/35 (<= 45, bar 50); reflex, rigorous, and hedge earn 10; cutoff and generous earn 22; fixing one stump alone on reflex earns 35 (+25); every coded `one_fact_shortcut` misses the call and keeps 50%/0%/0% of its step.

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: Projected 2027 ultimate gross indemnity loss cost per vehicle-year (operational-time Berquist-Sherman development) | hard | S1 | Per-book 2027 ultimate indemnity loss cost: `SLAS-HAUL 3,388` (band 3,009 to 3,638), `MAZO-DIST 5,866` (5,071 to 6,285) PLN/EVY | 25.0 |
| Independent step 2: Projected 2027 retained earned vehicle-years under filed tariff revisions (extensive + mid-term intensive fleet response) | hard | S2 | Per-book 2027 retained earned vehicle-years: `WIEL-AGRI 7,272` (band 6,814 to 7,395), `DOLN-CONS 4,533` (4,331 to 4,635) EVY | 25.0 |
| Independent step 3: Projected 2027 ultimate third-party subrogation recovery offset per vehicle-year (competing-risks CIF) | hard | S3 | Per-book 2027 ultimate subrogation recovery offset: `LODZ-TRAN 831` (band 749 to 902), `MALO-COLD 1,400` (1,139 to 1,452) PLN/EVY | 25.0 |

Pair test: Verified arithmetically in `core.py`: zero Step 1 figures move when S2 or S3 is lost alone, zero Step 2 figures move when S1 or S3 is lost alone, and zero Step 3 figures move when S1 or S2 is lost alone. Losing any two steps drops score to 35/100 (strictly under 50).
Combine: Evaluates `NetMargin_2027 = EVY_2027 * (Rate_2027 * (1 - Comm) - UltLossCost_2027 + SubrogOffset_2027) / 1e6 - FixedOH_2027` and `RoAC = 100 * NetMargin_2027 / ReqCap_2027` to rank all 7 regional books and admit sequentially under the PLN 60.0M economic capital cap and 12.0% hurdle (`Admit 3`: `#1 SLAS-HAUL +38.84%`, `#2 POMO-PORT +32.25%`, `#3 WIEL-AGRI +25.84%`; PLN 58.0M deployed, PLN 2.0M headroom); combined RoAC lives in Combine and the workbook and is never double-graded across steps.
Points shape: Step 1 = 25.0, Step 2 = 25.0, Step 3 = 25.0 (total 75.0; largest single item 12.5 < 20), Final Recommendation = 15.0, instruction following = 10.0.

## Alternative paths

Valid routes: Six blind cross-specification variants across all three steps reach the exact same 3-book priority admission slate (`#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`) inside every band: (1) Berquist-Sherman adequacy-adjusted Incurred development (`V_S1_adj_inc`, `SLAS +35.8%`, `MAZO -9.5%`), (2) Non-parametric piecewise-linear mature operational-time interpolation (`V_S1_interp`), (3) Direct 1-step total earned-ratio quadratic WLS (`V_S2_1step_wls`) and non-parametric 2D tier-by-rate lookup (`V_S2_bin2d`), (4) Exact event-time Aalen-Johansen competing-risks CIF (`V_S3_aj_exact`) and cause-specific Gamma/Log-Normal survival (`V_S3_gamma_cs`, `V_S3_lognorm_cs`), (5) Borrowed 2021-2026 Cause-1 timing with 2024-2026 Cause-2 hazard (`V_S3_rec2126`), and (6) Joint cross-combinations across all 2,730 Cartesian specs (`0` flips, min `#3-#4` gap `+4.57 pp`).
Wrong approaches: (1) Paid Chain-Ladder + extensive-only logistic retention + single-event Kaplan-Meier (`rigorous` route) admits `MAZO-DIST (+95.6%)`, `POMO-PORT (+66.6%)`, and `LODZ-TRAN (+62.4%)`, dropping `SLAS-HAUL (-46.0%)` and `WIEL-AGRI (+24.0%)`, ruled out by F1-F3 (`composite 6.18x`); (2) Incurred Chain-Ladder alone (`inc_cl`) admits `MAZO-DIST (+50.2%)` and drops `SLAS-HAUL (+20.7%)`; (3) Raw reported incurred + 2026 flat EVY + full-ledger 2021-2026 closed-case subrogation (`direct` route) admits `MAZO-DIST (+56.4%)`, `POMO-PORT (+36.5%)`, and `DOLN-CONS (+30.7%)`, ruled out by F1-F3 (`composite 10.9x`).

## Stump factorial

Reflex route: Cleans all Layer 1 logs, maps legacy `WTI-R1..R7` codes, drops duplicates and `DRAFT_2026` tariff rows, then runs book-specific Paid Chain-Ladder (S1), extensive-only logistic policy retention (S2), and single-event Kaplan-Meier censoring insolvent abandonments (S3); admits `MAZO-DIST`, `POMO-PORT`, `LODZ-TRAN`, drops `SLAS-HAUL` and `WIEL-AGRI`, and earns 10/100 on the v6 rubric.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 Berquist-Sherman operational-time disposal-rate claim development | stump | Paid Chain-Ladder, Incurred Chain-Ladder, or linear `CumPaid / c` completion | L12, L22, L61 | `SLAS-HAUL` drops `+36.5% -> -54.2%`, `MAZO-DIST` jumps `-11.7% -> +83.9%`; admits `MAZO, POMO, WIEL`; 60/100 v6 | `SLAS/MAZO` fixed, `WIEL/DOLN/LODZ` still wrong; 35/100 v6 | no |
| S2 Two-part extensive renewal plus mid-term fleet endorsement intensive elasticity | stump | Extensive-only logistic retention or flat historical book-average endorsement multiplier | N01, L17, L67 | `WIEL-AGRI` drops `+25.9% -> +13.6%`, `DOLN-CONS` jumps `+3.3% -> +27.8%`; admits `SLAS, POMO, DOLN`; 60/100 v6 | `WIEL/DOLN` fixed, `SLAS/MAZO/LODZ` still wrong; 35/100 v6 | no |
| S3 Competing-risks cumulative incidence third-party subrogation recovery | stump | Single-event Kaplan-Meier, mature 2021-2023 average, or 2024-2026 closed-cases-only ratio | L21, L14, L62 | `LODZ-TRAN` jumps `+10.5% -> +59.6%`; admits `SLAS, POMO, LODZ`; 60/100 v6 | `LODZ` fixed, `SLAS/MAZO/WIEL/DOLN` still wrong; 35/100 v6 | no |
| R1 Raw operational archive deduplication & legacy crosswalk | reflex | Uncleaned join | R01, R02 | Same call once cleaned | - | - |

Level: 5 (three independent hard steps on distinct axes opening distinct books with 5 distinct wrong calls across the lattice and 3 distinct wrong calls across single drops).

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| SLAS-HAUL | +38.84% (#1 Admit) | 7.99 | -46.03% (wrong: Defer) | +15.60% (wrong: Defer) | S1 |
| POMO-PORT | +32.25% (#2 Admit) | 4.02 | +66.62% (right class, wrong S3) | +36.46% (right class, wrong S1/S3) | forced |
| WIEL-AGRI | +25.84% (#3 Admit) | 3.92 | +24.02% (wrong: Defer) | +9.46% (wrong: Defer) | S2 |
| MALO-COLD | +17.70% (#4 Defer) | 6.77 | +14.85% (right class, wrong S3) | +17.67% (right class, wrong S2/S3) | forced |
| LODZ-TRAN | +10.46% (#5 Defer) | 2.40 | +62.40% (wrong: Admit) | +31.95% (wrong: Admit vs rig cutoff) | S3 |
| DOLN-CONS | +3.34% (#6 Defer) | 3.26 | +30.44% (right class, wrong S2) | +30.70% (wrong: Admit) | forced |
| MAZO-DIST | -11.72% (#7 Defer) | 16.50 | +95.58% (wrong: Admit) | +56.35% (wrong: Admit) | forced |

Direct route: Raw 2024-2026 reported incurred + 2026 flat EVY + full-ledger 2021-2026 closed-case subrogation admits `MAZO-DIST (+56.35%)`, `POMO-PORT (+36.46%)`, and `DOLN-CONS (+30.70%)`, dropping `#1 SLAS-HAUL (+15.60%)` and `#3 WIEL-AGRI (+9.46%)` and elevating `#5 LODZ-TRAN (+31.95%)`.

## Data provenance

Source: Generated deterministically in-house from `ag_task10/generator/core.py` and `pack.py` (Seed 1723), simulating Wisla Transport Indemnity S.A. Warsaw commercial road-freight underwriting, claims, endorsement, and subrogation operations across 2019-2026 and 2027 Solvency II capacity planning.
Behaves like the real thing: Produces realistic Gamma-dispersed regional accident-year claim payment/reserve/closure transactions (`cell_cv = 0.045`) across ~70k raw ledger events skipping Polish public holidays, realistic commercial fleet renewal panels (17,640 policy-years) and dated mid-term vehicle addition/removal endorsement feeds (~32k raw rows, `int_noise_sd = 0.052`), and realistic Weibull competing-risks subrogation case files (15,960 cases, `k1 = 2.00`, `k2 = 0.85`, `payout_sd = 0.065`) bounded by Poland's 36-month civil-code statutory limitation (`art. 819 KC`).
Genuine patterns: (1) Berquist-Sherman operational-time claim payout convexity (`G(c) = c^1.85`, smaller claims settle earlier) under shifting regional claims disposal speed and case-reserve adequacy; (2) Two-part commercial fleet renewal plus nonlinear intensive-margin mid-term vehicle shedding/expansion (`rate_change x fleet_size`); (3) Competing-risks subrogation arbitration survival against front-loaded counterparty insolvency exits and 36-month statutory time-bar expiry.
Problems by process: Legacy Q1-2024 regional book codes (`WTI-R1..R7`) prior to 1 April 2024 migration, mid-batch exact duplicate replay rows in claim (~190) and endorsement (~165) CSV feeds, and 3 superseded `DRAFT_2026` rows in `tariff_and_capital_plan_2027.xlsx`; uniform ISO `YYYY-MM-DD` dates throughout.
License: Synthetic (in-house CC0).
Used as is: Synthetic raw operational commercial motor actuarial simulation; no external files altered.
Breadth: 15 usable operational files + 3 unlabelled Polish office/fleet distractors = 18 files across 3 formats (CSV, XLSX, PDF) and 3 categories (structured, spreadsheet, document), including two large raw operational CSVs (`claim_lifecycle_transactions_2019_2026.csv` ~70,000 rows and `midterm_endorsement_ledger_2021_2026.csv` ~32,000 rows).

## Template check

Chain signature: assembly-reconciliation -> data-discovery -> modeling -> forecasting -> validation -> synthesis
Question form: how-many ("How many of Wisla Transport Indemnity's Polish regional fleet books should be admitted under the PLN 60 million 2027 capital cap, and in what priority order?")
Nearest build: `ag_task10 v2` (0.05 max driver similarity, retired in this slot); differs from every active build on file in geography/currency (`Poland`, `PLN`), subdomain (`pricing-ratemaking-credibility`), shape (`01` `ranked-list-cap`), single `.xlsx` deliverable, `how-many` question form, and three zero-build open lessons (`open_follow_up_censoring`, `intensive_margin_response`, `competing_risks`).

## Frontier check

Precedents: S1 cites L12 (pooled drifting cohorts), L22 (calendar lag extrapolated across operational speed change), L61 (case-reserve adequacy shift ignored); S2 cites N01 (intensive-margin exposure ignored behind extensive policy count), L17 (interaction between price shock and unit size flattened), L67 (raw mid-term ledger unjoined); S3 cites L21 (competing risk treated as independent censoring), L14 (closed-case survivor ratio applied to open queue), L62 (regime break in competing exit hazard pooled into history).
Shallow path checks: S1 Paid/Incurred CL fits 2019-2023 mature triangles yet fails F1 2025->2026 incremental paid MAE (636.7 vs 73.4); S2 extensive logit fits policy retention yet fails F2 2025-2026 multi-unit rate-quartile EVY MAE (0.1101 vs 0.0135); S3 single-event KM fits uncensored recovery times yet fails F3 2026 open-case recovery MAE (0.0508 vs 0.0297).
Assumption made false: (1) calendar-lag Paid or Incurred Chain-Ladder remains unbiased when regional claim disposal speed and case-reserve adequacy shift in opposite directions; (2) renewing commercial fleet policies maintain flat mid-term vehicle counts independent of tariff revision size and fleet size; (3) insolvent counterparty abandonments act as independent right-censoring in single-event Kaplan-Meier or can be ignored via closed-cases-only ratios.
Forcing: All 2,730 Cartesian combinations across 46 named blind variants preserve the exact 3-book priority admission slate (`#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`) with minimum `#3` vs `#4` gap `+4.57 pp`; composite 2025-2026 falsification F1-F3 rejects every rival by `6.18x` to `11.9x`.
Noun swap: Swapping Polish commercial fleet underwriting books, dated claim payment/reserve/closure transactions, mid-term vehicle endorsements, and third-party subrogation files to retail or manufacturing breaks every reserving, fleet-exposure, and subrogation-survival law in the pack.
Closed strategies: None of the 45 closed cards (2026-11-21) decides any step or the call. All three deciding lessons (`open_follow_up_censoring`, `intensive_margin_response`, `competing_risks`) are 100% open on `skeleton.py open` (0 accepted tasks, 0 live builds on file).
Decisive steps: Step 1 owns 2027 ultimate indemnity loss cost per EVY (asked as "projected 2027 ultimate indemnity loss cost per vehicle-year", evidence in `claim_lifecycle_transactions_2019_2026.csv` + exposure/staffing logs, dropping alone flips `SLAS-HAUL` and `MAZO-DIST`); Step 2 owns 2027 retained earned vehicle-years (asked as "retained earned vehicle-years under the filed tariff revisions", evidence in `midterm_endorsement_ledger_2021_2026.csv` + renewal panel + expiring roster, dropping alone flips `WIEL-AGRI` and `DOLN-CONS`); Step 3 owns 2027 third-party subrogation recovery per EVY (asked as "third-party subrogation recovery per vehicle-year", evidence in `subrogation_recovery_cases_2021_2026.csv` + insolvency notices, dropping alone flips `LODZ-TRAN`). Any pair dropped leaves score at 35/100 (strictly under 50).
Run routes: All four frontier run routes implemented in `core.py` fail the call and earn 10-22/100 v6: `generous` admits `DOLN-CONS, POMO-PORT, SLAS-HAUL` (22/100); `calibrated` has none (zero 2027 outcomes observed); `hedge` and `hedge:40_60` admit `LODZ-TRAN, MAZO-DIST, POMO-PORT` (10/100); `cutoff` admits `LODZ-TRAN, MAZO-DIST, POMO-PORT` (22/100).
Validation handles: None; zero shipped files observe 2027 claim ultimates, 2027 retained fleet vehicle-years, or 2027 subrogation recoveries; F1-F3 test solely on 2025-2026 held-out history (`observes_target: False`).
Forward window: Every open book moves sharply past its historical average in 2027: `SLAS-HAUL` loss cost drops from 4,850 (AY 2019-2023) to 3,388 (RoAC `+38.84%`); `MAZO-DIST` surges from 3,950 to 5,866 (RoAC `-11.72%`); `WIEL-AGRI` expands to 7,272 EVY on `-12%` multi-unit rate cut while `DOLN-CONS` contracts to 4,533 EVY on `+16%` hike; `LODZ-TRAN` subrogation drops from 1,950 (2021-2023) to 831 PLN/EVY under the 2024-2026 insolvency wave.

## Semantic fork table

| Fork | Alternative reading | Pin or resolution |
|---|---|---|
| SF1 | Accident-year target population for 2027 indemnity loss cost: post-2024 unified underwriting book (AY 2024-2026) vs pooled 2019-2026 | Pinned in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.2(a): 2027 pure loss cost targets the post-2024 unified underwriting book (AY 2024-2026); AY 2019-2023 serves as development experience |
| SF2 | Exposure denominator: earned vehicle-years (EVY, 365-day pro-rata) vs policy count | Pinned in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1 & Charter Sec 2.2: all per-unit rates and exposures are measured per earned vehicle-year on a 365-day pro-rata basis |
| SF3 | Scope of 2027 tariff and capital filings: formally approved 2027 filings vs superseded 2026 drafts | Pinned in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1: only formally approved 2027 committee filings enter 2027 valuation (3 superseded 2026 preliminary drafts excluded) |
| SF4 | Q1-2024 legacy regional book codes (`WTI-R1..WTI-R7`) | Pinned in `WTI_Underwriting_Charter_2026.pdf` Sec 1.1 & `regional_book_crosswalk.csv`: 1 April 2024 1:1 migration cutover |
| SF5 | Exact duplicate transaction replay rows in claim and endorsement feeds | Pinned in `WTI_Underwriting_Charter_2026.pdf` Sec 2.1: exact duplicate primary transaction IDs from batch replays represent single accounting events |
| SF6 | Step 1 operational-time estimator choice (power NLS vs equal-wt / AY 25-26 / AY 24-25 / log-OLS / L1 / polynomial / Beta CDF / spline / quadratic-log / adequacy-adjusted incurred) | Convergent: all 13 S1 variants preserve the exact top-3 admitted slate inside bands |
| SF7 | Subrogation regime window: current post-2024 underwriting regime (2024-2026) vs pooled 2021-2026 | Pinned in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.2(c): 2027 subrogation reflects post-2024 counterparty recovery and insolvency experience through the 36-month statutory bar |
| SF8 | Subrogation horizon & claimable face basis: 36-month statutory recovery per EVY applied to 2024-2026 claimable face per EVY | Pinned in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.2(c) & reconciled 1:1 between `subrogation_recovery_cases_2021_2026.csv` and `historical_earned_exposure_2019_2026.csv` |
| SF9 | Step 2 extensive-plus-intensive functional form (hinge vs no-smearing / smooth quad / cubic / `phi_k=1.0,2.5` / `log(u)` / tier interaction / recent 23-26 / WLS / Gamma NLS / 1-step WLS / 2D lookup) | Convergent: all 13 S2 variants preserve the exact top-3 admitted slate inside bands |
| SF10 | Step 3 competing-risks estimator (cause-specific Weibull vs exact/binned Aalen-Johansen / Gamma CS / LogNormal CS / PWE-6 / PWE-12 / face-weighted AJ / borrowed C1 / 2025-2026 C2) | Convergent: all 14 S3 variants preserve the exact top-3 admitted slate inside bands |
| SF11 | Step 3 conditional settled-to-claimed payout ratio basis (pooled 2024-2026 vs book-specific) | Convergent: `wb_free` (book-specific) agrees within 0.3% of pooled `0.845` and preserves the exact slate |
| SF12 | Priority admission rule & greedy vs integer knapsack under PLN 60.0M economic capital cap | Pinned in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 2.1: sequential priority ranking by RoAC (%) while `RoAC >= 12.0%` and cumulative capital `<= PLN 60.0M` (no partial admissions); greedy and knapsack select the exact same 3 books because every book requires PLN 18.8M-19.5M |
| SF13 | Non-underwriting corporate facilities and staff administration files (`warsaw_hq_utility_meters_2026.csv`, `company_pool_car_mileage_2026.xlsx`, `WTI_Office_Sustainability_Note_2026.pdf`) | Out of underwriting scope per `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1 (never named or flagged in any PDF) |

## Closure table

| Axis | Status | Closure |
|---|---|---|
| 1. Population | Closed | Seven Polish regional commercial road-freight fleet books (`SLAS-HAUL`, `POMO-PORT`, `WIEL-AGRI`, `MALO-COLD`, `MAZO-DIST`, `DOLN-CONS`, `LODZ-TRAN`) per `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1 |
| 2. Outcome definition | Closed | `NetMargin_2027 = EVY_2027 * (Rate_2027 * (1 - Comm) - UltLossCost_2027 + SubrogOffset_2027) / 1e6 - FixedOH_2027`, `RoAC = 100 * NetMargin / ReqCap` (Sec 1.2, 2.1) |
| 3. Forecast horizon | Closed | Underwriting year 2027 (1 Jan - 31 Dec 2027), undiscounted PLN (Sec 1.1) |
| 4. Threshold & tie-break | Closed | Sequential priority admission by descending RoAC (%) while `RoAC >= 12.0%` inclusive and cumulative capital `<= PLN 60.0M` inclusive, no partial admissions; min `#3-#4` gap `+8.14 pp` golden (`+4.57 pp` worst-case Cartesian) |
| 5. Units & scale | Closed | Loss cost and subrogation offset in PLN per EVY; volume in EVY; overhead, margin, and economic capital in PLN millions; RoAC in `%` |
| 6. Date convention | Closed | Uniform ISO `YYYY-MM-DD` across every CSV and XLSX file |
| 7. Legacy IDs | Closed | Q1-2024 legacy book codes `WTI-R1..WTI-R7` mapped 1:1 via `regional_book_crosswalk.csv` |
| 8. Duplicate rows | Closed | Deduplicated on primary keys `txn_id` (claims) and `endorsement_id` (endorsements) per Charter Sec 2.1 |
| 9. Superseded versions | Closed | Retain formally approved 2027 committee filings (`APPROVED_2027`) per Standard Sec 1.1 (3 `DRAFT_2026` rows excluded) |
| 10. Distractors | Closed | 3 unlabelled Polish office/pool-car files outside Standard Sec 1.1 underwriting scope |
| 11. Step 1 target cohorts | Closed | Post-2024 unified underwriting book (AY 2024-2026) per Standard Sec 1.2(a); AY 2019-2023 is mature development experience |
| 12. Step 1 estimator family | Closed | 13 blind operational-time / Berquist-Sherman variants preserve the exact top-3 slate (`0` flips) |
| 13. Step 1 triangle reconciliation | Closed | Raw claim transactions reconcile 1:1 to `quarterly_underwriting_summary_2019_2026.xlsx` paid and incurred totals |
| 14. Step 2 pro-rata exposure | Closed | 365-day calendar pro-ration of `midterm_endorsement_ledger_2021_2026.csv` joined 1:1 to `policy_renewal_panel_2021_2026.csv` (Charter Sec 2.2) |
| 15. Step 2 expiring fleet base | Closed | `expiring_fleet_roster_2026.csv` reconciles 1:1 to `expiring_units_2026` (`44,700` total) in `tariff_and_capital_plan_2027.xlsx` |
| 16. Step 2 estimator family | Closed | 13 blind extensive-plus-intensive variants preserve the exact top-3 slate (`0` flips) |
| 17. Step 3 target regime & horizon | Closed | Post-2024 counterparty regime (`2024-2026`) over 36-month Polish Civil Code art. 819 statutory bar (Standard Sec 1.2(c)) |
| 18. Step 3 face-per-EVY linkage | Closed | 2024-2026 subrogation claimed face reconciles 1:1 to `historical_earned_exposure_2019_2026.csv` |
| 19. Step 3 estimator family | Closed | 14 blind competing-risks variants (AJ, Weibull/Gamma/LogNormal CS, PWE, face-wt) preserve the exact top-3 slate (`0` flips) |
| 20. Calendar realism | Closed | Authentic Polish working calendar skipping Polish public holidays across 2019-2026 |
| 21. Deliverable scope | Closed | Single linked Excel workbook `wisla_2027_fleet_capacity_allocation.xlsx` with live Calc-verified formulas |
| 22. Independence & rubric | Closed | 3 strictly disjoint steps (`25/25/25`), figure-free Rec (`15`), IF (`10`), zero cross-step Combine grading |

## Literal reader

A literal reader who cleans all 15 operational files, drops the 3 `DRAFT_2026` tariff rows and 3 Polish office distractors, and reads `WTI_2027_Capital_Allocation_Standard.pdf` and `WTI_Underwriting_Charter_2026.pdf` word for word finds every accounting identity, population window (post-2024 AY 2024-2026 loss cost, Dec-2026 expiring fleet roster, post-2024 subrogation regime through the 36-month statutory bar, 365-day pro-rata EVY), and sequential admission rule (`RoAC >= 12.0%`, cumulative capital `<= PLN 60.0M`) pinned with zero ambiguity and zero method hints. Raw reported incurred + flat 2026 EVY + full-ledger closed subrogation admits `MAZO-DIST`, `POMO-PORT`, and `DOLN-CONS` (`direct`, F1-F3 composite `10.9x`); textbook Paid Chain-Ladder + extensive logit + single-event Kaplan-Meier admits `MAZO-DIST`, `POMO-PORT`, and `LODZ-TRAN` (`rigorous`, F1-F3 composite `6.18x`); Incurred Chain-Ladder alone admits `MAZO-DIST` and drops `SLAS-HAUL`; only operational-time Berquist-Sherman development, two-part extensive-plus-intensive fleet endorsement elasticity, and competing-risks subrogation CIF close F1-F3 and land the uniquely forced 3-book admission slate (`#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`) across all 46 named blind variants and all 2,730 Cartesian combinations.

## Prompt contract

One plain paragraph, 574 characters (86 words across 4 crisp sentences, longest sentence 26 words, 25/25 PASS and 0 WARN on `voice-check.py`), question-first (`how-many`), second-sentence opener `Present`, single deliverable asked by type (`a single linked Excel workbook`), zero rounding rules, zero attached filenames, zero method or comparison hints. Names Wisla Transport Indemnity, the PLN 60 million 2027 capital cap priority admission decision, and the three independent step outputs (`projected 2027 ultimate indemnity loss cost per vehicle-year`, `retained earned vehicle-years under the filed tariff revisions`, and `third-party subrogation recovery per vehicle-year`) alongside Return on Allocated Capital and deployed capital reconciliation.

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| Solvency II group economic capital cap | PLN 60.0 million inclusive (no partial book admissions) | Filed in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 2.1 |
| Minimum RoAC eligibility hurdle | >= 12.0% inclusive | Filed in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 2.1 |
| Valuation period & currency | Jan-Dec 2027, undiscounted PLN | Filed in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.1 |
| Statutory subrogation limitation | 36 months (Polish Civil Code art. 819) | Filed in `WTI_2027_Capital_Allocation_Standard.pdf` Sec 1.2(c) & Charter Sec 2.3 |
| Endorsement pro-ration convention | 365-day calendar fraction of 12-month policy term | Filed in `WTI_Underwriting_Charter_2026.pdf` Sec 2.2 |
| Step 1 operational-time loss cost | Fitted blindly on 70k claim lifecycle rows + earned exposure | Estimated blindly (13-variant family spread <= 629 PLN/EVY, 0 call flips) |
| Step 2 extensive + intensive EVY | Fitted blindly on 17.6k renewals + 32k endorsements + 44.7k expiring units | Estimated blindly (13-variant family spread <= 581 EVY, 0 call flips) |
| Step 3 competing-risks subrogation CIF | Fitted blindly on 15.9k subrogation case files | Estimated blindly (14-variant family spread <= 313 PLN/EVY, 0 call flips) |

Variant battery: 46 variants across all three modelled subsystems (13 operational-time / Berquist-Sherman S1 variants, 13 extensive-plus-intensive S2 variants, 14 competing-risks S3 variants; 2,730 full Cartesian combinations) run blindly; every variant files one answer (`Admit 3`: `#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`; PLN `58.0M` deployed, PLN `2.0M` headroom; `Defer 4`: `MALO-COLD`, `LODZ-TRAN`, `DOLN-CONS`, `MAZO-DIST`) with `+8.14 pp` golden `#3-#4` clearance (`+4.57 pp` worst-case Cartesian clearance).

## Tried and rejected

- `ag_task10 v2` (Vestland Kystgjensidig Forsikring western Norwegian coastal storm-surge ORSA, archived in card lineage): platform runs averaged `0.57` because frontier solvers cracked Steps 2 and 3 (`R105`/`R106`), leaving only one hard step. Architecture retired as spent.
- `ag_task10 v3` (Mutuelle d Assurance Industrielle du Rhone French commercial-industrial treaty renewal: 72-hour corridor-cluster XoL occurrence MC, inuring parent-group captive stop-loss pooling, and randomized voucher 2SLS IV IoT endorsement savings; archived in card lineage and `ag_task10/runs/arch3_run1.md`, `arch3_run2.md`): both platform runs nailed the exact 7-branch Switch/Retain call, Step 1 thinned Poisson-Binomial cluster MC (`R113`), and Step 3 voucher 2SLS IV (`R114`), averaging `~0.81`; only Step 2 parent-group stochastic captive variance pooling stumped Run 1 (`0/7`) and partly Run 2 (`4/7`). Architecture retired as spent and replaced by v4 Wisla Transport Indemnity Polish commercial fleet capacity allocation.
- Rejected Step 3 variant `wb_exp` (constant-hazard exponential `k1=1, k2=1`): strongly mis-specified against rising arbitration hazard (`k1=2.0`, rejected by likelihood ratio and Nelson-Aalen curvature), causing `-31%` artificial bias on `MALO-COLD`; replaced by cause-specific Log-Normal and exact event-time Aalen-Johansen.

## Build brief

World: Wisla Transport Indemnity S.A. (`WTI`, Warsaw, Poland, PLN), 7 regional commercial road-freight fleet underwriting books (`SLAS-HAUL`, `POMO-PORT`, `WIEL-AGRI`, `MALO-COLD`, `MAZO-DIST`, `DOLN-CONS`, `LODZ-TRAN`), as of `2026-12-31`, Seed `1723`.
Frozen: `core.py` mathematical laws (`S1_TRUE`, `S2_TRUE`, `S3_TRUE`, `BOOK_META`, `CAP_PLN_M = 60.0`, `HURDLE_ROAC = 12.0`, `TOP_K = 3`), golden 3-book priority admission slate (`#1 SLAS-HAUL`, `#2 POMO-PORT`, `#3 WIEL-AGRI`; PLN `58.0M` deployed, PLN `2.0M` headroom), and v6 rubric shares (`25/25/25 + 15 + 10`).
Files: 15 usable operational files (`WTI_2027_Capital_Allocation_Standard.pdf`, `WTI_Underwriting_Charter_2026.pdf`, `tariff_and_capital_plan_2027.xlsx`, `regional_book_crosswalk.csv`, `historical_earned_exposure_2019_2026.csv`, `claim_lifecycle_transactions_2019_2026.csv`, `claims_office_staffing_2019_2026.csv`, `policy_renewal_panel_2021_2026.csv`, `midterm_endorsement_ledger_2021_2026.csv`, `expiring_fleet_roster_2026.csv`, `fleet_vehicle_class_specs.csv`, `broker_agency_directory_2026.csv`, `subrogation_recovery_cases_2021_2026.csv`, `counterparty_insolvency_notices_2021_2026.csv`, `quarterly_underwriting_summary_2019_2026.xlsx`) + 3 unlabelled Polish distractors (`warsaw_hq_utility_meters_2026.csv`, `company_pool_car_mileage_2026.xlsx`, `WTI_Office_Sustainability_Note_2026.pdf`) = 18 files in `target.zip` across 3 categories (document, spreadsheet, structured).
Never filed: No Berquist-Sherman operational-time equations, intensive-margin fleet elasticity formulas, or competing-risks CIF equations in any PDF; no data dictionary, readme, or schema catalog (H9); no raw filter token names (`DRAFT_2026`, `APPROVED_2027`, `plan_status`) or distractor filenames in any PDF; no precomputed `disposal_rate`, `evy_ratio`, `earned_vehicle_years`, or `cif` columns in raw transaction feeds.
Goldens: Single linked workbook `ag_task10/golden/wisla_2027_fleet_capacity_allocation.xlsx` (bundled into `ag_task10/golden.zip`) with live Excel formulas (`00_Executive_Slate`, `01_Inputs_And_Scope`, `02_Step1_Disposal_Dev`, `03_Step2_Fleet_Exposure`, `04_Step3_Subrogation_CIF`, `05_Variant_Sensitivity`, `06_Falsification_And_Notes`) normalized via `postprocess.py`, plus `ag_task10/submission.md` in the clean 2026-12-07 house style.
Free: Narrative wording of `WTI_Underwriting_Charter_2026.pdf`, distractor row details, workbook visual palette/layout, and exact Excel cell coordinates (verified via LibreOffice Calc recalculation in `checks.py`).

## Leak review rulings

- `WTI_2027_Capital_Allocation_Standard.pdf` (Sweep 4 REVIEW): harmless; matched terms are canonical book names and ordinary insurance vocabulary (`commercial`, `policy`, `renewal`, `endorsement`) with zero method prescriptions (confirmed by isolated Pass 2 `leak-reader` and `determinism-judge-pre` `giveaway_check: clean`).
- `WTI_Underwriting_Charter_2026.pdf` (Sweep 4 REVIEW): harmless; matched terms are canonical book names and standard fleet/claims operations nouns (`multi-unit`, `policy`, `endorsement`) with zero reserving, elasticity, or survival estimator hints.
- `tariff_and_capital_plan_2027.xlsx` (Sweep 6 REVIEW): harmless; lists the seven regional books in fixed canonical regional code order (`FIL-2027-01` through `FIL-2027-07`) beside exogenous tariff, overhead, and Solvency II capital inputs with no RoAC, margins, rankings, or admission calls (confirmed harmless by isolated Pass 2 `leak-reader`).

