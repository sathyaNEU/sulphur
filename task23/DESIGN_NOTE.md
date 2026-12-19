# task23: which Round 4 tender gives Lake Tallowmere the largest compliance-zone phosphorus drop per AUD million

Status of this note: stage 1 draw (architecture 3), revised once after the send-back review of 19 December 2026
(REVISE) and waiting on its one re-review. No `generator/core.py` exists for this architecture yet, so every figure
below is a design target from hand arithmetic and is replaced by the core's printed figure once the review is CLEAR.
`## Stump core`, `## Alternative paths`, `## Results chain`, `## Effort test`, `## Semantic fork table` and
`## Pinning list` are written from the core after the review, as are the `Frozen`, `Never filed`, `Goldens` and
`Free` lines of the build brief.

## Build brief

World: the Tallowmere Basin Authority, a statutory catchment authority in north-west Tasmania (a fictional basin of
  dairy and beef country draining to Lake Tallowmere), assessing the nine responses to Round 4 of its Water Quality
  Improvement Grants for the 2027-28 funding year; tenders closed 30 October 2026, the records run to 30 November
  2026 and the as-of day is 11 December 2026. One coupled simulation of the catchment and of the Authority's
  monitoring program writes every file. Daily rain at six gauges drives runoff in eleven sub-catchments; nine carry a
  loads station (an hourly stage logger, a rating table in the state hydrometric archive, a refrigerated 24-bottle
  storm sampler emptied on service visits, a monthly routine grab). Stage comes from the true flow through each
  station's control as it stood on the day; the archive computes flow from stage on the rating table in force; the
  hydrographers gauge on routine visits (mostly at low flow) and on a few flood visits; phosphorus leaves the land
  and banks by stores, storm mobilisation and season, not by a concentration-flow formula. The regional flood of 13
  to 14 October 2022 changed the control at the three stations that sit on natural beds, each in its own way: it
  lowered the gravel riffle at Marrow River at Kettle Bridge, raised the sand bed at Stavely Creek at Sandy Flat and
  cut a narrow notch through the low-flow bar at Ebb Creek at Millers Ford. The archive went on using the pre-flood
  tables at all three until the controls were reinstated in February and March 2026, so the error in archive flow
  depends on the stage (large at low flow everywhere, moderate in storms at Kettle Bridge and Sandy Flat, next to
  nothing in storms at Millers Ford) and on the dates. The samplers are not part of that: the technicians reset each
  sampler's enable level to the stream's base stage at the first service after the flood, so the storms bottled do
  not follow the control, and storms go unbottled for ordinary reasons (back-to-back events, service intervals, a
  blocked intake) at every station alike. The six other stations sit on weirs or bedrock and kept their ratings.
  The Corra Creek riparian program (27.4 km of stream fenced by reach from November 2022 to December 2023 under a
  2022 funding deed with a design reduction of 2.9 t P/yr) changed the stock-access and bank sources on the fenced
  reaches. Next door, the Brackley Swamp drainage scheme was connected to Mossgiel Rivulet in November 2023, and
  Selby Creek had gully works of its own in 2024-25; Tolman River and Tannery Creek had neither, but they are larger
  and flatter than Corra, whose storm loads rise and fall more steeply with storm size, and the years since
  completion include the 2024 dry. On the drained flats of lower Pennon Creek the Pennon Drainage Trust cut a new
  outfall (the Northern Cut, commissioned in 2022) that took the upper part of the old main drain, and renumbered
  and renamed its drains in 2023; the Authority's drainage layer (2025 revision) shows the drains as they now run,
  with the sub-catchment code each unit carried when the baselines were adopted. The nine tenders are an uneven
  field. Three are whole-stream works at the natural-bed stations (a wetland on Marrow River at Kettle Bridge, a
  sedimentation basin on Stavely Creek at Sandy Flat, a sediment trap on Ebb Creek at Millers Ford), assessed on the
  load that passed the station. Two rest on the Corra program's measured performance (a 30.8 km replication on
  ungauged Wyelands Creek, and completion works on Corra itself assessed on the unrealised part of the deed's design
  reduction). Two are drain wetlands on lower Pennon assessed on the land whose runoff passes through them (a
  landholder group's wetlands drawn on a 2017 drainage plan, and the Trust's single wetland at the Northern Cut
  outfall). Two need no analysis beyond the guideline (the township treatment plant's phosphorus upgrade, assessed
  on its licence returns, and effluent storage upgrades on dairy farms, assessed on the guideline's per-farm
  values). Dials the core fixes (targets until then): the three control changes, so the archive understates the
  2023-26 load at Kettle Bridge by about a fifth, overstates it at Sandy Flat by about a quarter and is within about
  6 per cent at Millers Ford; the fencing effect on Corra's sources, so the reduction since completion is about
  12.5 per cent of what Corra would otherwise have carried; the size of the Brackley connection and the Selby
  works; how much more steeply Corra's storm loads respond than the untouched catchments'; the lower Pennon drain
  tree before and after the Northern Cut and where each proposed wetland sits on it; each tender's grant sought.
  Loads are calibrated to north-west Tasmanian dairy catchments (about 1.0 to 1.3 kg P/ha/yr), flows to a 1,100 to
  1,400 mm rainfall belt with the 2024 dry in it, and the lake to a compliance-zone total phosphorus in the thirties
  of ug/L, against which the guideline files a lake response per tonne of inflow load from the Authority's lake
  model, an uneven figure like every other schedule value.
Files: (1) hourly stage and archive discharge for the nine loads stations, one hydrometric archive export per
  station with variable and quality codes, each running from that station's own commissioning date to 30 November
  2026, with logger outages and estimated spans, so no two are the same length (the largest tables in the pack,
  each well over 20,000 rows); (2) the gauging register for all stations (date and time, stage, measured discharge,
  method, rating table number, deviation from the rating, party), a few hundred gaugings; (3) the rating tables as
  the archive prints them, with their numbers and periods of applicability; (4) the laboratory results extract in
  long format (sample, station, time, analyte, result as reported with less-than strings, limit of reporting,
  method, sample type, batch), over 20,000 rows, with field blanks, duplicates and re-runs; (5) the sampler service
  log (visit, program settings, enable level, bottles filled, first and last bottle times, faults, technician
  notes); (6) the station register workbook (control type, instrumentation, catchment area with its revisions, and
  the hydrographers' visit log in free text); (7) daily rainfall at six gauges with quality flags and multi-day
  accumulations; (8) the works and permits register (drainage permits, instream works approvals, fencing
  agreements, by title reference, waterway and locality, with issue and commissioning dates); (9) the funded
  projects register (deeds, milestones with dates and km complete by reach, design reductions, acquittals); (10)
  the drainage layer's attribute table (unit, adopted sub-catchment code, area, the unit it drains to, drain asset
  name and number, chainage span) and the cadastre parcel extract (property identifier, title reference, area, the
  units each parcel overlaps); (11) the nine tender responses as lodged (application forms; the two wetland
  tenders' structure schedules as spreadsheets giving each structure's drain as the applicant names it, chainage,
  property and title, and treated area as the applicant drew it; the Corra completion report attached to the
  replication tender; a consultant's letter attached to the completion tender; the treatment plant's licence
  return summary); (12) the Round 4 grant guideline with its schedules (the measure, the basis of assessment for
  each type of works, adopted sub-catchment baselines with their areas and reference points, class efficiencies
  and per-farm values, the lake response), a document of well over ten pages and the pack's second large file;
  (13) the Authority's published annual loads tables by station and water year with representivity ratings (the
  incumbent figures, computed from the archive); (14) the archive's quality-code and variable-code lookups; (15)
  two or more files no step uses and no document mentions (the lake's compliance-zone monitoring series, a
  groundwater bore level extract). No file ranks the tenders, no document says which files matter, no table maps
  the applicants' drain names to the layer's, no file compares one rating form's fit with another's, no column is
  written from a formula a step fits, and no record is dated after the as-of day. Station, permit, title and
  business numbers follow their real schemes and check digits without pointing at a real place. Formats follow
  what each system exports (archive CSV and rating printouts, a lab extract, workbooks for registers,
  word-processor documents and PDFs for the guideline, forms and reports).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the load that actually passed the three natural-bed stations in the baseline window | hard | S1 | mean annual total phosphorus load, 1 July 2023 to 30 June 2026, at Marrow River at Kettle Bridge (target about 10.4 t/yr), Stavely Creek at Sandy Flat (about 9.6) and Ebb Creek at Millers Ford (about 6.1), and the three whole-stream tenders' drop per AUD million | 27 |
| Independent step 2: what the Corra Creek fencing program actually removed | hard | S2 | the share of its load the program has removed since practical completion (target about 12.5 per cent, 1.15 t P/yr on the adopted baseline), and the replication and completion tenders' drop per AUD million | 27 |
| Independent step 3: the land whose runoff passes through the proposed drain wetlands | hard | S3 | hectares above each wetland tender's structures that lie in the adopted Pennon baseline area (targets about 1,420 ha for the landholder group's wetlands and 1,180 ha for the Northern Cut wetland), and those two tenders' drop per AUD million | 21 |

Pair test: by design, to be printed by core.py. Step 1 works on the three natural-bed stations' stage, gaugings,
  rating tables, visit log and lab results; step 2 on the weir stations' storm loads and the two registers; step 3
  on the structure schedules, the drainage layer, the parcel extract and the drainage permits. No step reads
  another's result: the three whole-stream tenders move only with step 1, the replication and completion tenders
  only with step 2, the two wetland tenders only with step 3, and the two tenders on filed figures move with none.
  A solver can rebuild the loads and still take a comparison of period totals, or get the comparison right and
  still take the applicants' treated areas. Each step's short route changes the ranking on its own (targets: step 1
  lost drops the Marrow wetland from first and files the Stavely basin; step 2 lost files the Wyelands replication;
  step 3 lost files the landholder group's wetlands), and each over-correction files a wrong tender too (the Ebb
  Creek trap, the Corra completion works, the Northern Cut wetland).
Combine: the nine tenders are ranked on the guideline's measure (assessed load reduction times the filed lake
  response, over the grant sought); the call is the top tender, targeted as the Marrow River wetland at Kettle
  Bridge at about 2.6 ug/L per AUD million against 2.3 for the runner-up. Each tender's assessed reduction rests on
  one step or on none, so no figure needs two steps and the ranking itself is not graded.
Points shape: recommendation 15; steps 27, 27 and 21 (75); instruction following and small asks 10; no item at 20
  or more inside a step. Step 1 or step 2 lost with the call 58, step 3 lost with the call 64, steps 1 and 2 lost
  31, either with step 3 lost 37, all three 10. Step 3 is the lightest (its difficulty is the placement) and
  carries the smallest share for that reason.

## Solving path

Reviewer paragraph: A basin authority has nine tenders for cutting phosphorus reaching Lake Tallowmere and ranks
  them on its guideline's measure, the assessed lake concentration drop per AUD million of grant. The records are
  one locally simulated catchment and monitoring program made to look like a state water agency's files; none of it
  is real agency data, and the sizes of the effects are the author's settings. Three tenders treat a whole stream at
  a gauging station, so their baseline is the load that passed the station over three water years: a 2022 flood
  changed the control at all three, differently at each, and the archive kept computing flow from the old rating
  tables until the controls were put back in 2026, so the solver re-derives flow from the gaugings by control period
  and by stage and rebuilds the loads; one correction factor per station from the gaugings is wrong in a different
  way at each. Two tenders lean on a finished fencing program on Corra Creek, one to copy it and one to complete it:
  the applicant's before-and-after and both applicants' neighbour comparisons are spoiled by works the registers
  record, and the untouched catchments that are left do not move one-for-one with Corra in a dry spell, so the
  solver has to compare storm against storm of like size since the fencing was finished. Two tenders are drain
  wetlands credited on the land draining through them: the forms give drain names, chainages and treated areas from
  a plan that predates a re-cut and renaming of the drains, so the solver has to work out from titles, chainages and
  permits where each wetland sits on the authority's current drainage layer and how much of the land above it lies
  in the area the adopted baseline covers. Two more tenders are assessed straight from filed figures. Each tender's
  figure is one result multiplied by filed schedule values and divided by its grant, and the call is the top tender.
  The three pieces of work are of different kinds and none is won by a specialised estimator, but two of them sit
  beside well-worn lessons (an instrument that changed, a compromised control), the field is still arranged so that
  each step's short route changes the top tender, and step 3 is only as hard as the placement.

| Step | Work kind | Its own records | Insufficient analysis and its figure | Named method needed |
|---|---|---|---|---|
| Independent step 1 | estimate | hourly stage and archive flow at Kettle Bridge, Sandy Flat and Millers Ford, the gauging register, the rating tables, the station visit log, those stations' lab results and sampler log, daily rain | the archive flow and the published loads carried across the control change: about 8.3 against 10.4 t/yr at Kettle Bridge, 11.9 against 9.6 at Sandy Flat and 5.7 against 6.1 at Millers Ford, which drops the Marrow wetland from first and files the Stavely basin, however the unbottled storms are filled; one correction factor per station from the mean gauging deviation gives about 12.5, 6.5 and 10.6 and files the Ebb Creek trap | the stage-discharge rating refitted by control period from the gaugings, the hydrographers' own relation |
| Independent step 2 | compare | the Corra completion report and the consultant's letter, storm and routine loads at Corra and the other weir stations, the works and permits register, the funded projects register, the catchment-area history in the station register | the report's before-and-after (41 per cent) or its comparison with Mossgiel (about 29 per cent) against about 12.5 per cent; and, with the touched neighbours dropped, period totals against Tolman and Tannery (about 23 per cent): all three file the Wyelands replication; the letter's comparison with Selby (about 2 per cent) files the Corra completion works | none |
| Independent step 3 | link | the two structure schedules, the drainage layer's attribute table, the cadastre parcel extract, the drainage permits, the guideline's adopted baseline areas | the applicants' own treated areas (about 2,650 ha for the landholder group against 1,420 ha, and 310 ha for the Northern Cut wetland against 1,180 ha), which files the landholder group's wetlands; every hectare above the Northern Cut outfall whatever baseline area it belongs to (about 1,650 ha) files the Northern Cut wetland | none |

Work kinds are `link`, `count`, `compare`, `estimate`, `decide` (stumping section 1): three distinct here, one
`estimate`.

- Step 1. Insufficient analysis defeated: the published flow and load history carried forward across a change in the gauge's control that the gauging register and the visit log date, or mended with one correction factor when the error depends on the stage and differs at each station.
- Step 2. Insufficient analysis defeated: a before-and-after on the treated creek; a comparison with a neighbour that was itself drained into or worked on; and, once those neighbours are set aside, period totals against untouched catchments that do not rise and fall with the weather the way the treated creek does.
- Step 3. Insufficient analysis defeated: a proposal's capture taken from its own treated-area figures and the drain names on its forms, when the drains were re-cut and renamed after the applicant's plan and the adopted baseline covers only the land inside its own area.

Data origin: generated locally, nothing downloaded and nothing real. Modelled on the Tasmanian Department of Natural
  Resources and Environment's Water Information System exports (hydrometric archive time series with variable and
  quality codes, gauging and rating records), on the Queensland Great Barrier Reef Catchment Loads Monitoring
  Program's annual loads reports (event sampling, annual load tables with representivity ratings) and on Tasmanian
  natural resource management grant rounds for riparian and wetland works (guideline, application form, funding
  deed, completion report). As-of day 11 December 2026, the last record 30 November 2026. The process writes the
  records in the order the real one does (rain, runoff, stage through the control of the day, archive flow from the
  table in force, gaugings on visits, bottles when a storm starts and the carousel has room, lab results, registers
  kept by other units), calibrated to north-west Tasmanian dairy catchments (about 1.0 to 1.3 kg P/ha/yr, 1,100 to
  1,400 mm of rain with the 2024 dry, sub-catchments of 50 to 100 square km). No outcome column is written from a
  form a step fits: stage comes from a compound hydraulic control and not from the rating equation the solver fits,
  concentration from stores and mobilisation and not from a concentration-flow curve, the fencing effect from a
  change to source terms on fenced reaches (its true size is the same weather run with and without the fences), and
  the land above each wetland from the drain tree as cut. The client asked for real catchment records and this
  pack has none, so its realism rests on the process and on the formats.
Generated from my formula: no. The answer depends on quantities the simulated process leaves behind in the records
  the way the real one would (a load that passed a station, a change against what the creek would have carried,
  land above a structure), each rebuilt by ordinary work on those records, and not on a parameter of a formula
  written into an outcome column for a method to find; the honest limit is that the size of each effect is a setting
  of the simulation, as it has to be in a pack that is not real data.
Contest on fit: no. Nothing in the pack or the answer picks a model by holdout error, an information criterion or a
  test statistic, and no residual or fit comparison among rating forms appears in any shipped file or answer block.
  The one estimation step refits a stage-discharge rating because that is how a hydrographic unit restores a flow
  record after a control moves; the forms a hydrographer would defend (segmented, tapered stage shift, smoothed
  deviation by stage) are run as a family that must agree, and the wrong routes are wrong because of what they
  leave uncorrected, not because they fit worse.
Closed recipes: C1 clear: one coupled catchment and monitoring program instead of a separate archive per step, three
  kinds of work with one estimation, no step won on fit or by a specialised estimator, no identity multiplying the
  steps together (each tender's reduction rests on one step or on none), and an uneven field of nine tenders (three,
  two and two on the steps, two on filed figures); C2 clear: no coded units, no additive channels against a
  threshold line, no boilerplate cleaning opening and no F1 to F3 close-out; C3 clear: no document and no reference
  answer sets a contest between model forms, and no fit comparison among rating forms is shipped; C4 clear: none of
  the spent lessons decides a step, because the samplers' enable levels were reset to base stage after the flood,
  the storms bottled do not follow the control, and the core must show that the top tender moves on the archive
  flow whichever way the unbottled storms are filled and does not move when the storms alone are filled naively on
  the re-derived flow; C5 clear by brief: a grant guideline with schedules and lodged tender responses instead of a
  charter, no document declaring any file out of scope, every record on or before the as-of day, station, permit,
  title and business numbers on their real schemes, exports whose lengths follow each station's own start date,
  mess left by the process and not added row by row, a named analyst and date on each deliverable, no harness or
  version label anywhere shipped; all five clear.
Setting: the remediation tender ranked on lake concentration drop per AUD million is the question the review of 19
  December says to keep; it is not on the saturated settings table (a distribution utility splitting a reliability
  budget is the named full setting). The nearest build on file in this domain asks which sub-watershed above a lake
  caused a water plant's trigger days, a different decision on different records, and this build is not to be
  submitted in a batch with it or with the build returned beside it on 19 December; clear.

Overused strategies: adjacency declared, because the review's own direction (a gauge moved or rerated, a past
  project against a comparison site) sits beside cards on the client's list of 55. On each of steps 1 and 2 the
  card's own fix is a wrong route with a figure, so neither step passes on a card. Step 1 is beside "the instrument
  changed" (38) and "the source reads systematically high or low" (36): the records date the change themselves, and
  the listed fix (one correction measured on the checked gaugings and applied to every reading) files the Ebb
  Creek trap, because the error is large at the low stages where the gaugings sit and small or absent in the storms
  that carry the load. Step 2 is beside "controls were partly treated" (30): the listed fix (drop the touched
  comparisons and compare against the rest) gives about 23 per cent and still files the replication, because the
  untouched catchments are larger and flatter than Corra and the years since completion were dry; what decides the
  step is the comparison made through the storms Corra and the untouched catchments shared before the fencing, at
  the storm sizes that have occurred since. That last judgment is closest to the composition card (32), and the
  re-review should weigh it. Step 3 touches none of the 55; a rule crediting only works not already in service was
  designed out because it is card 51, and rebuilding the drains as they ran when the baseline was adopted was
  designed out because it is card 45 (the layer carries each unit's adopted sub-catchment code).
Send-back reviewer: REVISE, 19 December 2026 (design mode, siblings task22 and ag_task2). All five items answered
  in this revision; one re-review pending, and the core is not coded until it is CLEAR.

## Tried and rejected

- v1 architecture (Fernhallow Regional Landfill, 2026-11-13): returned at Review 2 (2026-12-15) because four post-pause test responses averaged 0.76 (0.45, 0.81, 0.88, 0.91) and all four selected package D; additionally, all three v1 deciding lessons (`scaling_diminishing_returns` = OS-50, `cancellation_of_offsetting_effects`, `common_error_benchmark`) are now hard-blocked under December 2026 rules. Retired cleanly into card lineage and replaced by full v2 re-root.
- 3rd-order cumulant tensor blind source unmixing (`cumulant_tensor_blind_source_unmixing`): dropped during fingerprint screen because in-flight `RUNS` tasks already occupy ICA/cumulant blind source separation; replaced with 4-source 3D-tetrahedron MVES/SISAL convex-geometry end-member unmixing (zero ICA, zero collision).
- Continuous-time Ornstein-Uhlenbeck first-passage / Brownian bridge exceedance: rejected due to an observational-equivalence catch-22 (regular intervals cannot distinguish OU from smooth Matern-3/2, while irregular sub-hourly intervals prompt solvers to fit exact OU directly).
- Closed-loop ARX(1,1) feedback with AR(1) noise: rejected because standard ARDL(2,2) OLS recovers the structural coefficients exactly.
- Overlapping Poisson shot-noise hydrograph baseflow deconvolution: rejected because the marginal distribution is shifted Gamma, which standard `scipy.stats.gamma.fit` cracks.
- Kalbfleisch-Lawless panel CTMC transition-rate inversion: rejected because `scipy.linalg.expm` MLE takes ~15 lines in a standard statistical pass.
- Slow finite-difference BFGS SISAL optimization: replaced with exact analytical gradient (`jac=True`) quadratic/Huber/softplus SISAL running in under 1 second.
- Earlier `GEO_CAPS = [0.50, 0.78, 0.80, 0.72]` and higher CND/KNI costs (`6.45`, `11.40`): rejected after fixing NMF column alignment revealed NMF landed near golden on `L_cinder` and `S1` dropped alone barely failed to move KNI past GSB; tightened to `GEO_CAPS = [0.46, 0.56, 0.80, 0.72]` and costs `(6.40, 20.80, 3.60, 8.20)` so NMF misses all three managed sector loads, all three single drops flip to three distinct wrong proposals, and both sides of all three stumps fail.
- v2 architecture (Lake Tallowmere, drawn 2026-12-15, submitted 2026-12-16): returned 2026-12-19 with Duplicate failed and a formal warning. Closed recipe C1: three separately generated archives, each decided by recovering one built-in structure with a specialised method and won on fit, multiplied by capture fraction over cost into a ranking. Spent into the card's lineage; nothing of its core, files, figures or proposal names is carried into architecture 3. Kept on the review's word: the remediation tender question and the comparison on concentration drop per AUD million.
- Architecture 3 candidate B (every tender an in-stream works on one station's load record, with a load estimate, a count of treatable events and a bypass schedule): killed on the pair test, since three steps on one load record are one step, and its event count is a counting definition another build in flight owns.
- Architecture 3 candidate C (every tender scored as load times capture times removal, one step per factor): killed, it is the multiplied identity the review returned.
- A farm-eligibility linkage step (applicant holdings matched to titles) as step 3: killed, its short route is an exact-key join, a lesson allocated to another build in flight, and fuzzy linkage is a recorded reflex.
- A later-issued rating table as step 1's remedy: killed, adopting a revised vintage is a one-fact re-key and a lesson allocated to another build in flight; the rating is rebuilt from the gaugings instead.
- A benchmark line per tender as the call form: killed, it reads as units tested against a gate (C2); the call is the top tender on the guideline's measure.
- The `pairs` profile: killed, the review asks for steps that each change the ranking on their own.
- A model of when the sampler observes as the decider of step 1: killed, state-dependent observation intensity is a spent lesson (C4); missed storms stay as part of how the record is made.
- A rule crediting distributed works net of structures already in service: killed, it is the client's closed card "credit only what would not have happened anyway".
- A seventh tender on a filed licence figure (a treatment plant upgrade): dropped, a member no step moves reads as a decoy.
- Place names Dunmore and Fenner: dropped, another build on file uses both for its units.
- First draw of architecture 3 (six tenders, two per step): sent back REVISE on 2026-12-19. The two-two-two field read as a ranking built for each step to flip the top in turn; replaced by an uneven field of nine (three, two and two on the steps, two on filed figures).
- Step 2 passing on the untouched comparison alone: killed by the review, since dropping the touched neighbours is the closed card's own fix and one sentence rescued the step. The plain comparison against the untouched catchments is now a wrong route with its figure, and the step turns on comparing storm against storm of like size since completion.
- Step 3 as land above nested structures counted once (and the upper Selby gully trap tender with it): given up, counting each unit once across overlapping records is a lesson another build in flight keeps. Step 3 now rests on placing structures whose filed locations disagree with the drainage layer, and on the adopted baseline's own area.
- A sampler whose stage trigger followed the shifted control, so the bottled storms changed with it: killed by the review as state-dependent observation intensity (C4). The enable levels are reset after the flood and unbottled storms are ordinary texture that cannot swing step 1.
- The prompt asking for "the contributing area and its share of the sub-catchment": dropped, it handed over the area basis in the solver's words; the prompt now asks for the land whose runoff passes through the structures.
- Rebuilding the drain routing as it stood when the baseline was adopted, as part of step 3: dropped, it is the client's closed card on today's register read as the past.
- Tenders on filed figures: an earlier line dropped a treatment plant tender as a decoy; the review asked for an uneven field with tenders that need no hard step, so two are lodged (the treatment plant upgrade on its licence returns and the dairy effluent upgrades on per-farm values) and ranked like the rest.
