# ag_task2 v4 Platform Response 1 (2026-12-13)
# Duration: 45m, 222 resources
# Verdict: NOT STUMPED (0/3 stumps; all 8 county calls exact, all 3 steps cracked) -> REDESIGN

Recommendation.
Mandate field re-enumeration in Harju Rural, Harju Urban, Saare and Tartu before census publication; certify Ida-Viru, Laane-Viru, Parnu and Viljandi for Direct Register Publication.

This is one decision under the notice's inclusive 10.00% ceiling: a county at or above 10.00% must be re-enumerated, and a county strictly below it qualifies for publication. The re-enumeration counties exceed it by 3.559 percentage points (Harju Urban), 1.737 (Tartu), 1.456 (Saare) and 1.385 (Harju Rural); the largest direct-publication case is Laane-Viru, 1.111 points below.

Final answers.
The four counties breaching the 10.00% dwelling-register error ceiling for 2026 are Harju Rural, Harju Urban, Saare and Tartu, requiring Mandatory Field Re-Enumeration prior to census publication. Ida-Viru, Laane-Viru, Parnu and Viljandi are strictly below the ceiling and qualify for Direct Register Publication. This decision is on 00 Certification of the workbook (decision block, county table rows 10-17) and opens and closes the deck (slides 1, 2 and 9).

Every county's breakdown, in percentage points, is reproduced below. Totals and designations are decided on unrounded values; displayed components may not add exactly because of rounding. Driver and share appear in 00 Certification columns K-L and throughout the deck.

County (workbook row)	C1 Address-Frame Drift	C2 Primary-Residence Misclassification	C3 Duplicate-Registration Burden	Total Register Error Rate	Headroom to 10.00%	Designation	Primary driver
Harju Urban (10)	4.349	5.919	3.290	13.559	-3.559	Mandatory Field Re-Enumeration	C2, 43.7% of total
Tartu (11)	10.248	0.471	1.018	11.737	-1.737	Mandatory Field Re-Enumeration	C1, 87.3%
Saare (12)	3.605	2.577	5.273	11.456	-1.456	Mandatory Field Re-Enumeration	C3, 46.0%
Harju Rural (13)	2.586	5.708	3.092	11.385	-1.385	Mandatory Field Re-Enumeration	C2, 50.1%
Laane-Viru (14)	0.465	4.956	3.469	8.889	+1.111	Direct Register Publication	C2, 55.8%
Parnu (15)	1.749	5.170	1.450	8.370	+1.630	Direct Register Publication	C2, 61.8%
Ida-Viru (16)	4.317	2.193	1.666	8.176	+1.824	Direct Register Publication	C1, 52.8%
Viljandi (17)	3.274	0.570	1.244	5.087	+4.913	Direct Register Publication	C1, 64.4%
Supporting schedules are in the linked workbook:

02 C1 Municipal and 03 C1 Model: all 96 municipalities, statutory cycles, full-canvass event identities, days since full canvass and cycle fraction at 31 December 2026; C1 model coefficients, audit-bin checks and sensitivity estimates.
04 C2 Districts and 05 C2 Model: all 120 tax districts, 2026 exemption caps, land rates, surcharges, parcel counts, over-cap shares and expected rates; 48,000-audit model, hinge parameters, roll expectations and ratio-bin checks.
06 C3 Bulletins and 07 C3 Origin Summary: all 248 certified bulletins with primary alert county, five-year impact, origin county, attribution class and pre-alert telemetry signals for switched bulletins; county-by-year origin schedules and naive-versus-attributed reconciliation.
08 Sensitivity, 09 Controls, 10 Source Register: alternative-specification results, pass/fail formula checks, frame reconciliation and every input file's disposition. 01 Read Me carries definitions, scope, assumptions and reading guide.
The deck is a nine-slide release briefing. Slide 1 opens on the four calls with each county's total and leading driver; slide 2 ranks all eight against the inclusive ceiling; slide 3 decomposes components; slides 4-6 cover Tartu (canvass drift), Saare (duplicate origin) and the Harju counties (tax schedules); slide 7 covers the four direct-publication counties and the Ida-Viru/Saare attribution reversal; slide 8 is the audit trail; slide 9 restates the certification call and release handling.

Step-by-step process.
Inputs read and scope decided. I read Dwelling_Register_Certification_Notice_2026.pdf, which governs CY 2026 certification and defines the exact additive identity, the three component definitions, the inclusive 10.00% ceiling and the two deliverables. Estonian_Register_Operations_Circular_2026.pdf supplies the 30 December 2026 extract close, primary-key duplicate behavior, mixed date conventions, 96-municipality canvass operations, 120 tax districts and civil-registry telemetry/bulletin semantics. I then inspected every remaining file:

county_dwelling_frame_2026.xlsx: active 2026 county frames and superseded 2025 preliminary frames. Used active only: 584,000 registered occupied dwellings versus 572,000 preliminary.
county_canvass_schedule_2026.xlsx: 96 municipalities, 12 per county, cycle days and last full-canvass dates.
municipal_field_canvass_register_2016_2026.csv: 1,461 events, 400 FULL_CANVASS, 1,061 SPOT_CHECK, March 2016 through 24 December 2026.
municipal_canvass_audit_history_2020_2026.csv: 24,096 rows.
dwelling_exemption_audits_2022_2026.csv: 48,192 rows.
parcel_valuation_roll_2026.csv: 24,000 parcels, 120 districts, no duplicate parcel identifiers.
municipal_tax_parameters_2022_2026.csv: 600 district-year rows.
daily_district_duplicate_telemetry_2022_2026.csv: 73,240 rows, 40 districts, 1 January 2022 through 30 December 2026.
duplication_incident_bulletins_2022_2026.csv: 248 bulletins, all CERTIFIED, 8 January 2022 through 22 December 2026.
estonian_county_reference_2026.csv: NUTS3 codes and centres.
Tallinn_Office_Facilities_Memo_2026.pdf, municipal_street_lighting_energy_2026.xlsx, estonian_port_cargo_throughput_2026.csv: read and set aside as outside the notice's error identity.
Preparation and validation.

Active frame rows retained exactly; preliminary frames used only in Sheet 10 reconciliation, never in rates.
Field and audit date strings in both YYYY-MM-DD and DD.MM.YYYY form were parsed before all date arithmetic. No valid county, municipality, district, parcel or bulletin value was missing or dropped for range.
Municipal audits: 24,096 raw rows, 96 exact duplicate audit_id rows collapsed, 24,000 unique batches. Dates span 2 January 2020 to 28 December 2026.
Field-register latest full canvasses at 31 December 2026 reconciled to every one of the 96 schedule rows; schedule-to-register gap was 0 days for all. Cycles were two-year 730, three-year 1,095 or four-year 1,460 days, four municipalities of each per county. Desk spot checks were logged but did not reset canvass clocks.
Exemption audits: 48,192 raw rows, 192 exact duplicate batch_id rows collapsed, 48,000 unique batches; joined to tax parameters for their own tax_year, with county match and cap availability checked.
Telemetry: 73,240 raw rows, 240 exact duplicate telemetry_id rows collapsed, 73,000 unique district-day records.
Bulletins: 248 unique identifiers, all certified, no duplicates.
Population, measures and windows. The population is all eight statistical counties on the active 2026 frame; certification is dated 31 December 2026 on records closed 30 December 2026. C1 is the expected percentage of registered occupied dwellings with stale or mismatched physical address records. C2 is the expected percentage of active 2026 valuation-roll dwellings misclassified as primary residences under each district's statutory 2026 parameters. C3 is annualized origin-attributed duplicate-registration impact across 2022-2026. Total is exactly C1 + C2 + C3 in percentage points, with no cross-component de-duplication. The threshold comparison uses unrounded totals and is inclusive at 10.00%.

C1 deciding step. Between-canvass audit behavior, not raw dwelling counts, drives address drift. I matched every audit to its municipality's most recent physical full canvass before the audit date, excluded spot checks, and computed f = days since full canvass / statutory cycle days. This is preferable to simple days-since-canvass because cycle classes at matched fractions show essentially the same error rates, while county time curves are not all linear or saturated. Bins revealed early rise, a long plateau for most counties and late steepening for Tartu, Saare and Viljandi. I fitted county-specific binomial generalized linear models with logit link and canonical weights on raw audit counts:

logit(p) = b0 + b1*ln(f) + b2*f + b3*f^2.

Each county had 3,000 unique batches, roughly 508,000-511,000 sampled dwellings. Pearson chi-square/df ranged from 1.092 (Saare) to 1.154 (Viljandi); AICs were 14,114.2 (Ida-Viru) to 15,131.3 (Tartu). A full-canvass schedule at 31 December 2026 gave essentially one fraction per county across all 12 municipalities (spread under 0.0015): Harju Rural 0.100; Harju Urban 0.550; Tartu 0.985; Ida-Viru 0.420; Parnu 0.052; Laane-Viru 0.010; Viljandi 0.250; Saare 0.300. ETF drift at that fraction was averaged across the 12 municipal predictions, equally weighted because the frame publishes county totals, not municipal dwelling totals. Predicted C1 is in the Final answers table; Tartu's curve is far steeper late in cycle, with fitted drift about 10.248%, while Laane-Viru, just full-canvased at 7-15 days, is about 0.465%.

I considered simpler and alternative C1 estimators:

Weighted linear rate on days since canvass, and local-linear fits at the certification fraction with Gaussian weights. At h = .10 these give Tartu 10.071%, implying an 11.560% total versus 11.737 certified; Saare 11.502; Harju Urban 13.475; Harju Rural 11.171; Laane-Viru 9.264; Parnu 8.309; Ida-Viru 8.119; Viljandi 5.103. No designation changes.
Fraction-only exponential and hinge specifications during screening. They track the ordinary-county early rise and plateau but force a separate late model for Tartu/Saare/Viljandi and are less parsimonious than the single GLM. Fraction GLM variants were compared by held-out log-loss and AIC.
Raw nearest-bin audit rate at the certification fraction. It is a useful visual check (Tartu high-cycle bin about 9.28%) but noisier and not the fitted whole-archive expectation.
C1 totals and designations under local-linear sensitivity still reproduce the same four re-enumeration counties and the same four direct-publication counties.

C2 deciding step. I used each audit's own tax-year exemption cap, computed ratio value/cap, parcel over-cap indicator and excess above cap, then fitted county base rates with a common threshold/excess response by maximum likelihood on audited dwelling counts. The hinge specification, selected over a simpler model by AIC, is:

rate = county base + 0.031272*(share over cap) + 0.039448*E[excess] - 0.018237*E[hinge],

where hinge = max(excess - 0.43, 0). Bases at or below cap are 0.00375 Harju Rural, 0.02329 Harju Urban, 0.00463 Tartu, 0.01454 Ida-Viru, 0.03119 Parnu, 0.02396 Laane-Viru, 0.00555 Viljandi and 0.01343 Saare. Pearson chi-square/df was 1.101. Hinge AIC was 2,136,144.62 versus 2,136,220.21 for a no-hinge model. Audit channel and dwelling class were inspected but not retained because they showed no material contrast after cap position.

Active 2026 parcels were evaluated parcel-by-parcel at their district's 2026 cap, then averaged equally per parcel and, equivalently, parcel-weighted by district. 2026 schedules, not 2025 trend, govern. Harju Rural's mean district cap falls about 56.9% and 97.5% of its parcels sit above cap; Harju Urban is 81.5% over, mean cap EUR 123,860. Tartu and Viljandi barely exceed caps (0.27% and 0.47%), so C2 is small there. C2 results are in the Final answers table; hinge-versus-simple differences are at most about 0.13 percentage points. I also checked audits restricted to 2026 and to 2022-2025; totals move but no county crosses the ceiling.

C3 deciding step. The notice assigns each bulletin's verified five-year cumulative percentage-point impact to the county where the underlying duplication event originated, then requires a county's 2022-2026 sum divided by five. Primary alert county is evidence, not automatic attribution. I read every bulletin against daily district telemetry, adjusting rates for the date median across the 40 districts, district means and centered 11-day rolling medians, then examined county-day residual pulses before each alert.

The archive separates into two evidence-lined switch classes plus retained bulletins:

Ida-Viru primary-alert bulletins split between 72 low-impact bulletins at 0.2285-0.2620 pp and 16 retained bulletins at 0.4862-0.5549 pp. The 72 show a Saare pulse before the Ida-Viru alert, median 9.327 excess records per 10,000 dwellings two to four days earlier (individual values about 3.18-13.73, attenuated where only a subset of districts carries the pulse). I assigned those 72 to Saare: 17.6662 pp. The 16 retained bulletins stay at Ida-Viru: 8.3276 pp.
Harju Urban primary-alert bulletins split between 16 low-impact bulletins at 0.2237-0.2560 pp and 30 retained bulletins at 0.5120-0.5825 pp. The 16 show a Laane-Viru pulse before alert, median 7.986 excess per 10,000. I assigned them to Laane-Viru: 3.9059 pp. The 30 stay at Harju Urban: 16.4520 pp.
All other bulletins retain their primary alert county; no similar low-impact/telemetry switch class is supported.
This is the largest judgment call and is disclosed throughout the workbook and deck. It is supported jointly by a wide impact gap (0.2620 maximum low-impact Ida bulletin versus 0.4862 minimum retained; Harju Urban 0.2560 versus 0.5120), by consistent pre-alert pulses in one specific county for the low-impact class, and by the telemetry mechanism in the operations circular. It is not inferred from impact alone, nor from noisy pre-alert fluctuations on retained bulletins.

County origin results, with naive primary-alert rates in parentheses:

Harju Rural: 28 bulletins, 15.4575 pp, 3.092% per year (same naive).
Harju Urban: 30 retained (plus 16 switched out), 16.4520 pp, 3.290% (naive 46 bulletins, 20.3579 pp, 4.072%).
Tartu: 14, 5.0895 pp, 1.018% (same).
Ida-Viru: 16 retained, 8.3276 pp, 1.666% (naive 88, 25.9938 pp, 5.199%).
Parnu: 16, 7.2523 pp, 1.450% (same).
Laane-Viru: 42 (26 primary plus 16 from Harju Urban), 17.3431 pp, 3.469% (naive 26, 13.4372 pp, 2.687%).
Viljandi: 14, 6.2182 pp, 1.244% (same).
Saare: 88 (16 primary plus 72 from Ida-Viru), 26.3674 pp, 5.273% (naive 16, 8.7012 pp, 1.740%).
All 248 impacts sum to 102.5076 pp, or 20.50152 pp per year nationally before attribution; every bulletin is assigned exactly once.

Deciding totals. I added each county's expected C1, expected C2 and annualized origin-attributed C3 exactly as the notice requires, then compared the unrounded total with 10.00%. This, not component size alone, decides designation. The Final answers table reports the results. The nearest re-enumeration case is Harju Rural (11.385%, 1.385 over); the nearest direct-publication case is Laane-Viru (8.889%, 1.111 under).

Assumptions and judgment calls.
C1 is an expectation, not a census finding. It extrapolates audited address-frame error rates to all registered occupied dwellings at the certification date. The GLM is associational and time-structured. Different reasonable drift models move county estimates by tenths of a point but no certified-side designation; local-linear totals remain on the same side, with Laane-Viru reaching 9.264% at most, still below 10.00%.
Equal municipal weighting for county C1. The frame publishes county, not municipal, occupied-dwelling totals. Within each county all 12 municipalities sit at essentially the same cycle fraction (spread below 0.0015), so equal weighting versus any reasonable dwelling weighting is immaterial at reported precision.
Cycle fraction, not raw days. Matched fractions across 730, 1,095 and 1,460-day municipalities are statistically indistinguishable, and cycle contrasts were not retained (all p > 0.05). This matters most for Tartu, where all cycle classes are at about 98.5% elapsed and late-cycle drift is steep.
Hinge at excess 0.43 is empirical, not a statutory second threshold. It captures diminishing measured misclassification as value exceeds cap. The legal schedule test remains value against the district cap, through the audited response model. A no-hinge model changes county C2 by at most about 0.13 points and no designation.
Bulletin attribution. The notice requires origin, not alert county, but does not provide a deterministic algorithm. I used the archive's own structure: two low-impact alert streams with consistent pre-alert pulses in one other county were switched (72 Ida-Viru to Saare, 16 Harju Urban to Laane-Viru); everything else was retained. Impact corroborates but does not operate as an independent legal rule. This is material: under naive alert-county assignment Saare would be released at 7.922% and Ida-Viru re-enumerated at 11.709%, reversing both calls. I reject that on the telemetry/impact evidence.
Additive rates, no overlap adjustment. C1, C2 and C3 are percentage-point error burdens added exactly per the notice, not unique defects or dwellings summed across components. Rate-equivalent dwellings on Sheet 00 are scale diagnostics, not unique audited defects.
Extract close versus certification date. Operational extracts close 30 December 2026; certification is 31 December 2026 per the notice. Full canvasses through 24 December are reflected; spot checks are not physical sweeps.
No imputation. Duplicate primary identifiers were collapsed exactly as the circular permits; no missing records required filling; no out-of-range county, district, parcel or bulletin was excluded beyond that.
Alternatives rejected.
Naive primary-alert attribution. It would report Ida-Viru at 11.709% (Mandatory) and Saare at 7.922% (Direct), and Harju Urban at 14.340% rather than 13.559%. The Ida-Viru stream is 72 of 88 bulletins below 0.300 pp with Saare pre-alert pulses and 16 retained above 0.486 pp; Harju Urban is 16 of 46 below with Laane-Viru pulses and 30 retained above 0.512 pp. I therefore assign origin, producing Ida-Viru 8.176% (Direct) and Saare 11.456% (Mandatory), with Laane-Viru 8.889% (Direct).
Local-linear rather than GLM C1. Totals remain on the same side for all eight counties (Harju Urban 13.475, Tartu 11.560, Saare 11.502, Harju Rural 11.171; Laane-Viru 9.264, Parnu 8.309, Ida-Viru 8.119, Viljandi 5.103). I retain the GLM because it uses all 24,000 audit batches with binomial count structure and smooths sparse late-cycle bins, but report the sensitivity in Sheets 03 and 08.
Simple no-hinge C2. Harju Rural rises to about 11.502 versus 11.385 certified; Harju Urban falls to 13.518 versus 13.559; all other counties move by less than 0.02 to 0.12 points. Every designation is unchanged. I retain the hinge because it lowers AIC by 75.59 and better matches the audited diminishing response at large cap excesses.
Preliminary 2025 frames. Excluded by the notice and shown only on Sheet 10. Using them would misstate every frame-scaled comparison, though component rates themselves are audit/parcel based.
Historical tax schedules for 2026 parcels. Rejected because C2 must be evaluated at statutory 2026 parameters; 2026 schedules break sharply from trend, most visibly Harju Rural.
Facilities, municipal energy and port operating files. Tallinn office rent, 2027 building works, vehicle budgets, street lighting and cargo throughput do not enter the notice's three error components and were not averaged into any rate.
Exactly 10.00% edge case. No county lands exactly on the ceiling; the inclusive rule is still implemented and stated, and Sheet 00's designations use >=.
Independent checks: Sheet 09 reconciles frame totals (584,000), all 96 municipal schedule dates (0-day maximum and minimum gaps), audit batch totals (24,000; sampled dwellings 4,074,720), roll parcels (24,000), districts (120), bulletins (248), impacts (102.5076 pp, 20.50152 per year), switched bulletins (88), and final designation counts (4/4, none exactly 10). I also recalculated the workbook's 2,576 formula cells independently with the formulas package, with 0 errors and 0 cached-value mismatches; tables, named ranges, print ranges and freeze panes were verified, and the deck was layout-checked slide by slide and table by table.

Files produced.
EMPDRO - CY 2026 Dwelling-Register Certification Workbook - 31 December 2026.xlsx: linked certification workbook opening on Sheet 00 county designations, with all eight counties' frame, C1/C2/C3, totals, ceiling headroom, release action and driver, followed by Read Me, municipal canvass schedule, C1 audit model and fraction-bin checks, district-level 2026 tax schedules and parcel expectations, C2 model and ratio bins, all 248 bulletins with origin attribution, county/year C3 schedules and switch-class evidence, sensitivity, controls and full source register.
EMPDRO - CY 2026 Dwelling-Register Certification Briefing - County Re-Enumeration Calls - 31 December 2026.pptx: nine-slide release briefing opening on the four re-enumeration calls and their primary drivers, then ranked decision matrix, stacked error decomposition, Tartu, Saare and Harju deep-dives, direct-publication counties, methods and release close.
Packages installed.
Installed via pip because the execution environment did not provide the imports: pandas, openpyxl, PyMuPDF, python-pptx, matplotlib, Pillow, statsmodels, scikit-learn, XlsxWriter and formulas. Several (pandas, openpyxl, PyMuPDF, python-pptx, matplotlib, statsmodels, scikit-learn) are named in the task's preinstalled set but were not importable here; XlsxWriter and formulas were the material additions, used for the formula-cached linked workbook and independent recalculation. No other packages were installed.
