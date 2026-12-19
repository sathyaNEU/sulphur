# task23: which Round 4 tender gives Lake Tallowmere the largest compliance-zone phosphorus drop per AUD million

Status of this note: stage 1 draw (architecture 3), written for the send-back review in design mode. No
`generator/core.py` exists for this architecture yet, so every figure below is a design target from hand arithmetic
and is replaced by the core's printed figure once the review is CLEAR. `## Stump core`, `## Alternative paths`,
`## Results chain`, `## Effort test`, `## Semantic fork table` and `## Pinning list` are written from the core after
the review, as are the `Frozen`, `Never filed`, `Goldens` and `Free` lines of the build brief.

## Build brief

World: the Tallowmere Basin Authority, a statutory catchment authority in north-west Tasmania (a fictional basin of
  dairy and beef country draining to Lake Tallowmere), assessing the six responses to Round 4 of its Water Quality
  Improvement Grants for the 2027-28 funding year; tenders closed 30 October 2026, the records run to 30 November
  2026 and the as-of day is 11 December 2026. One coupled simulation of the catchment and of the Authority's
  monitoring program writes every file. Daily rain at six gauges drives runoff in nine sub-catchments; eight of them
  carry a loads station (an hourly stage logger, a rating table in the state hydrometric archive, a refrigerated
  24-bottle sampler that starts on a stage level and is emptied on service visits, and a monthly routine grab).
  Stage comes from the true flow through each station's control as it stood on the day; the archive computes flow
  from stage on the rating table in force; the hydrographers gauge the stream on routine visits (mostly at low flow)
  and on a few flood visits; phosphorus leaves the land and banks by a process of stores, storm mobilisation and
  season, not by a concentration-flow formula; the lab reports each bottle with its limit of reporting. The regional
  flood of 13 to 14 October 2022 scoured the gravel riffle that controls Marrow River at Kettle Bridge and aggraded
  the sand bed at Stavely Creek at Sandy Flat; the archive went on using the pre-flood tables at both until the
  controls were reinstated (Kettle Bridge in February 2026, Sandy Flat in March 2026), and because each sampler
  starts on a fixed stage level the set of storms it bottled changed over the same months (fewer and larger storms at
  Kettle Bridge, minor rises filling the carousel before the real storms at Sandy Flat). The six other stations sit
  on weirs or bedrock and kept their ratings. The Corra Creek riparian program (27.4 km of stream fenced in stages
  from November 2022 to December 2023 under a 2022 funding deed with a design reduction of 2.9 t P/yr) changed the
  stock-access and bank sources on the fenced reaches; next door, the Brackley Swamp drainage scheme was connected to
  Mossgiel Rivulet in November 2023, and Selby Creek had gully works of its own in 2024-25; Tolman River and Tannery
  Creek had neither. On the drained flats of lower Pennon Creek and in the gullies of upper Selby Creek the
  Authority's drainage layer records which land drains through which drain or gully. The six tenders are of three
  types: two whole-stream treatment works at a loads station (Marrow River at Kettle Bridge, Stavely Creek at Sandy
  Flat), two that rest on the Corra program's measured performance (a 30.8 km replication on ungauged Wyelands Creek
  and a completion top-up on Corra itself), and two sets of distributed structures (five drain-outfall wetlands on
  lower Pennon, sixteen gully traps on upper Selby). Dials the core fixes (targets until then): the depth of scour
  and of aggradation, so the archive understates the 2023-26 load at Kettle Bridge by about a fifth and overstates
  it at Sandy Flat by about a quarter; the fencing effect on Corra's sources, so the achieved reduction is about
  1.15 t P/yr (about 12.5 per cent); the size of the Brackley connection and of the Selby works; the drainage tree and
  the placement of the structures, so the land above them counted once is about 28 per cent of Pennon and 23 per cent
  of Selby; each tender's grant sought. Loads are calibrated to north-west Tasmanian dairy catchments (about 1.0 to
  1.3 kg P/ha/yr), flows to a 1,100 to 1,400 mm rainfall belt, the lake to a compliance-zone total phosphorus of 30
  to 40 ug/L against which the guideline files a response of about 0.93 ug/L per t P/yr of inflow load.
Files: (1) hourly stage and archive discharge for the eight loads stations, one hydrometric archive export per
  station with variable and quality codes, from each station's own start date to 30 November 2026, with logger
  outages, estimated spans and unequal lengths (the largest tables in the pack, each well over 20,000 rows); (2) the
  gauging register for all stations (date and time, stage, measured discharge, method, rating table number,
  deviation from the rating, party), a few hundred gaugings; (3) the rating tables as the archive prints them, with
  their numbers and periods of applicability; (4) the laboratory results extract in long format (sample, station,
  time, analyte, result as reported with less-than strings, limit of reporting, method, sample type, batch), over
  20,000 rows, with field blanks, duplicates and re-runs; (5) the sampler service log (visit, program settings,
  enable level, bottles filled, first and last bottle times, faults, technician notes); (6) the station register
  workbook (control type, instrumentation, catchment area with its revisions, and the hydrographers' visit log in
  free text); (7) daily rainfall at six gauges with quality flags and multi-day accumulations; (8) the works and
  permits register (drainage permits, instream works approvals, fencing agreements, by title reference, waterway and
  locality, with issue and commissioning dates); (9) the funded projects register (deeds, milestones with dates and
  km complete, design reductions, acquittals); (10) the drainage layer's attribute table (unit, sub-catchment, area,
  the unit it drains to, drain or gully name, chainage span, land use) and the cadastre parcel extract (property
  identifier, title reference, area, the units each parcel overlaps); (11) the six tender responses as the
  applicants lodged them (application forms, the structure schedules of the two distributed tenders as
  spreadsheets, the Corra completion report attached to the replication tender and a consultant's letter attached to
  the completion tender); (12) the Round 4 grant guideline with its schedules (the measure, the baseline basis for
  each type of works, adopted sub-catchment baselines and areas, class efficiencies, the lake response), a document
  of well over ten pages and the pack's second large file; (13) the Authority's published annual loads tables by
  station and water year with representivity ratings (the incumbent figures, computed from the archive); (14) the
  archive's quality-code and variable-code lookups; (15) two or more files no step uses and no document mentions
  (the lake's compliance-zone monitoring series, a groundwater bore level extract). No file ranks the tenders, no
  document says which files matter, no column is written from a formula a step fits, and no record is dated after
  the as-of day. Formats follow what each system exports (archive CSV and rating printouts, a lab extract, workbooks
  for registers, word-processor documents and PDFs for the guideline, forms and reports).

## Independent steps

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: the load that actually passed the two treatment sites in the baseline window | hard | S1 | mean annual total phosphorus load, 1 July 2023 to 30 June 2026, at Marrow River at Kettle Bridge (target about 10.4 t/yr) and Stavely Creek at Sandy Flat (about 9.6 t/yr), and each of the two whole-stream tenders' drop per AUD million | 25 |
| Independent step 2: what the Corra Creek fencing program actually removed | hard | S2 | the program's achieved reduction against untouched catchments from practical completion (target about 1.15 t P/yr, 0.042 t/yr per km fenced), and the replication and completion tenders' drop per AUD million | 25 |
| Independent step 3: how much of each sub-catchment the distributed structures stand below | hard | S3 | contributing area counted once and its share of the adopted sub-catchment for the lower Pennon wetlands (target about 2,050 ha, 28 per cent) and the upper Selby traps (about 1,240 ha, 23 per cent), and those two tenders' drop per AUD million | 25 |

Pair test: by design, to be printed by core.py. Step 1 works on the two natural-control stations' stage, gaugings,
  rating tables, sampler log and lab results; step 2 on the weir stations' event loads and the two registers; step 3
  on the structure schedules, the drainage layer and the parcel extract. No step reads another's result: the two
  whole-stream tenders move only with step 1, the replication and completion tenders only with step 2, the two
  distributed tenders only with step 3. A solver can rebuild the loads and still take the completion report's
  comparison, or find the untouched comparison and still take the forms' areas. Each step lost alone changes the
  top-ranked tender (targets: step 1 lost files the Stavely basin, step 2 lost files the Wyelands replication, step 3
  lost files the Selby traps), and each over-correction files a wrong tender too (the Marrow wetland, the Corra
  completion works, the Selby traps).
Combine: the six tenders are ranked on the guideline's measure (assessed load reduction times the filed lake
  response, over the grant sought); the call is the top tender, targeted as the lower Pennon drain-outfall wetlands
  at about 2.6 ug/L per AUD million against 2.3 for the runner-up. Each tender's assessed reduction rests on one
  step, so no figure needs two steps and the ranking itself is not graded.
Points shape: recommendation 15, three steps at 25 each (75), instruction following and small asks 10; no item at 20
  or more inside a step; one step lost with the call 60, any two steps lost with the call 35, all three 10. Step 3
  is the lightest of the three and falls back to a 27.5, 27.5, 20 split if the core cannot show its short route
  surviving the one-fact test.

## Solving path

Reviewer paragraph: A basin authority has six tenders for cutting phosphorus reaching Lake Tallowmere and ranks them
  on its guideline's measure, the assessed lake concentration drop per AUD million of grant. The records are one
  locally simulated catchment and monitoring program made to look like a state water agency's files; none of it is
  real agency data, and the sizes of the effects are the author's settings. Two tenders treat a whole stream at a
  gauging station, so their baseline is the load that passed the station over three water years: at both stations a
  2022 flood moved the control, the archive kept computing flow from the old rating table until the control was put
  back in 2026, and the storm sampler, which starts on a stage level, bottled a different set of storms meanwhile, so
  the solver re-derives flow from the gaugings by control period and builds the load including the storms with no
  bottles. Two tenders lean on a finished fencing program on Corra Creek, one to copy it and one to top it up: the
  applicant's before-and-after and its comparison against the neighbouring rivulet are both spoiled, because the
  neighbour took a new drainage scheme and the other handy comparison had works of its own, so the solver finds the
  untouched catchments in the registers and measures against them from the date the fencing was finished. Two
  tenders are scattered drain wetlands and gully traps credited by the share of a sub-catchment that drains through
  them: the forms quote property area under agreement, and the solver places each structure on the authority's
  drainage layer and counts the land above them once. Each tender's figure is one of those three results multiplied
  by filed schedule values and divided by its grant, and the call is the top tender. The three pieces of work are of
  different kinds and none is won by a specialised estimator, but the steps sit close to well-worn lessons (an
  instrument that changed, a compromised control, a wrong denominator), and two tenders hang on each step.

| Step | Work kind | Its own records | Insufficient analysis and its figure | Named method needed |
|---|---|---|---|---|
| Independent step 1 | estimate | hourly stage and archive flow at Kettle Bridge and Sandy Flat, the gauging register, the rating tables, the station visit log, the sampler service log, those stations' lab results, daily rain | the archive flow and the published loads carried across the control change, with a concentration-flow regression on the bottled storms: about 8.3 against 10.4 t/yr at Kettle Bridge and 11.9 against 9.6 at Sandy Flat, which puts the Stavely basin on top; one correction factor from the mean gauging deviation overshoots to about 13.5 at Kettle Bridge and puts the Marrow wetland on top | the stage-discharge rating refitted by control period from the gaugings, the hydrographers' own relation |
| Independent step 2 | compare | the Corra completion report, storm and routine loads at Corra and the other weir stations, the works and permits register, the funded projects register, the catchment-area history in the station register | the completion report's before-and-after on published loads (41 per cent, in drier years) or its comparison against the best-tracking neighbour, Mossgiel (about 29 per cent), against about 12.5 per cent: the replication goes to the top; the completion tender's comparison against Selby (about 2 per cent) puts the completion works on top | none |
| Independent step 3 | link | the two structure schedules, the drainage layer's attribute table, the cadastre parcel extract, the guideline's adopted sub-catchment areas | the forms' area under agreement over the sub-catchment (9 per cent for lower Pennon, 54 per cent for upper Selby) or each structure's claimed catchment added up (33 and 89 per cent) against 28 and 23 per cent: either way the Selby traps go to the top | none |

Work kinds are `link`, `count`, `compare`, `estimate`, `decide` (stumping section 1): three distinct here, one
`estimate`.

- Step 1. Insufficient analysis defeated: the published flow and load history carried forward across a change in the gauge's control that the gauging register and the visit log date, with the storms the sampler did not bottle filled in from that same history.
- Step 2. Insufficient analysis defeated: a before-and-after on the treated creek, or a comparison against a nearby creek that was itself drained into or worked on while the comparison ran.
- Step 3. Insufficient analysis defeated: a proposal's capture taken on its own headline area (the property under agreement, or its structures' claimed catchments added together) instead of the contributing area on the guideline's basis, each hectare once, over the sub-catchment the baseline covers.

Data origin: generated locally, nothing downloaded and nothing real. Modelled on the Tasmanian Department of Natural
  Resources and Environment's Water Information System exports (hydrometric archive time series with variable and
  quality codes, gauging and rating records), on the Queensland Great Barrier Reef Catchment Loads Monitoring
  Program's annual loads reports (event sampling, annual load tables with representivity ratings) and on Tasmanian
  natural resource management grant rounds for riparian and wetland works (guideline, application form, funding
  deed, completion report). As-of day 11 December 2026, the last record 30 November 2026. The process writes the
  records in the order the real one does (rain, runoff, stage through the control of the day, archive flow from the
  table in force, gaugings on visits, bottles when the stage trigger fires and the carousel has room, lab results,
  registers kept by other units), calibrated to north-west Tasmanian dairy catchments (about 1.0 to 1.3 kg P/ha/yr,
  1,100 to 1,400 mm of rain, sub-catchments of 50 to 100 square km). No outcome column is written from a form a step
  fits: stage comes from a compound hydraulic control and not from the rating equation the solver fits, concentration
  from stores and mobilisation and not from a concentration-flow curve, the fencing effect from a change to source
  terms on fenced reaches and not from a multiplier on loads, and the contributing areas from the drainage tree.
Generated from my formula: no. The answer depends on quantities the simulated process leaves behind in the records
  the way the real one would (a load that passed a station, a change against untouched catchments, land above
  structures), each rebuilt by ordinary work on those records, and not on a parameter of a formula written into an
  outcome column for a method to find; the honest limit is that the size of each effect is a setting of the
  simulation, as it has to be in a pack that is not real data.
Contest on fit: no. Nothing in the pack or the answer picks a model by holdout error, an information criterion or a
  test statistic. The one estimation step refits a stage-discharge rating because that is how a hydrographic unit
  restores a flow record after a control moves; the forms a hydrographer would defend (segmented, tapered stage shift,
  smoothed deviation by stage) are run as a family that must agree, and the wrong routes are wrong because of what
  they leave uncorrected, not because they fit worse.
Closed recipes: C1 clear: one coupled catchment and monitoring program instead of a separate archive per step, three
  kinds of work with one estimation, no step won on fit or by a specialised estimator, and no identity multiplying the
  steps together (each tender's reduction rests on one step); C2 clear: no coded units, no additive channels against a
  threshold line, no boilerplate cleaning opening and no F1 to F3 close-out; C3 clear: no document and no reference
  answer sets a contest between model forms; C4 clear: none of the spent lessons decides a step (the sampler missing
  storms is part of how the load record is made and is handled by ordinary event estimation on the re-derived flow,
  not by modelling when the sampler observes); C5 clear by brief: a grant guideline with schedules and lodged tender
  responses instead of a charter, no document declaring any file out of scope, every record on or before the as-of
  day, station, permit, title and business numbers on their real schemes, mess left by the process and not added row
  by row, a named analyst and date on each deliverable, no harness or version label anywhere shipped; all five clear.
Setting: the remediation tender ranked on lake concentration drop per AUD million is the question the review of 19
  December says to keep; it is not on the saturated settings table (a distribution utility splitting a reliability
  budget is the named full setting), and the nearest build on file in this domain asks which sub-watershed caused a
  water plant's trigger days, a different decision on different records; clear.

Overused strategies: adjacency declared for the send-back review, because the review's own direction (a gauge moved
  or rerated, a past project against a comparison site) sits beside cards on the client's list of 55. Step 1 is
  beside "the instrument changed" (38) and "the source reads systematically high or low" (36): here the records date
  the change themselves, the listed fix (one correction measured on the checked gaugings and applied to every
  reading) is a wrong route that files a different wrong tender, and what decides the step is the load built on a
  rating that varies with stage and control period, through the logger outages, with the unbottled storms
  estimated. Step 2 is beside "controls were partly treated" (30) and "a co-occurring change" (43): the fencing does
  not reach the comparison sites, each handy comparison was changed by something of its own that a register records,
  and what decides the step is assembling an untouched comparison from the registers and measuring from practical
  completion at a scale the few post years can support. Step 3 touches none of the 55; a rule crediting only works
  not already in service was designed out because it is card 51.
Send-back reviewer: pending. Design-mode review due on this section, `## Independent steps` and the `World:` and
  `Files:` lines above; no `send_back_review.md` exists for this architecture yet.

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
