# task6 determinism check, pass 7 (determinism mode)

In-house replay of the platform's Holistic Audit v4, Step 0, Part A and Part B, 2026-12-07; prompt.txt
872f5a970163e53c0a800ca2255d7e64, target.zip 50d3b927a77008774b416c42ff50968c, submission.md
3db11ea4569ebdcff6bc4ffab63c5c3d (the cut the workspace was built from; re-confirmed unchanged after the container restart).
The one re-judge licensed by /fix-determinism. No runs yet: Part B step 3's reading of the runs and step 5 wait for them.

**Verdict:** DETERMINISTIC
**Disposition:** FIX_NOW (answer blocks only: three claims about what shortcut routes give are not what they give;
no graded figure, band, prompt or pack change)

## Step 0

Golden present (all four fields carry computed values). Inputs belong to the task: the ten services, target groups,
incidents INC-1570 to INC-1627, the status page components and PR-SLO-3 all appear in the pack.

## Part A: correctness

Derived first, from the files and PR-SLO-3 (2.1 to 2.4, 3.1 to 3.4, 5.2, 5.4, section 4 table), then compared.
Method: server spans deduplicated on span_id (2,207 re-sent copies); each kept span weighted by its trace root's
hourly keep share (root target group RequestCount / roots kept that hour); December 1 00:00 to 12 Dec 09:59 (274 h,
33.0% of edge requests) counted from tracing_span_metrics_2026-12.csv (the span metrics equal the export at all
4,700 overlapping service-hours, zero difference; every threshold is a bucket bound), internal operations weighted
by their caller's keep share (each internal operation has one caller except fares POST /fares/quote, split by the
callers' client histograms, same result); exclusions from the timeline's service-added time to the status page's
all-operational time (Lisbon = UTC in December), owner kept; owners dated by own handling time (span duration less
the union of its client calls) per operation against same-hours baselines.

| Figure | Mine | Author | Agree |
|---|---|---|---|
| Over budget, start order | partner-gateway, places, fares, seat-map, notifications | same | yes |
| Shares of all SLIs' over-threshold requests | 33.0, 29.6, 17.3, 3.1, 2.9 | 33, 30, 17, 3, 3 | yes |
| Excess over budgets | 206,920 (204,766 on all December requests) | 210,000 (200k to 220k) | yes |
| 90% CI, linearised (root x hour strata, traces as units) | PG 2.17-2.41; places 1.29-1.54; fares 1.24-1.43; seat-map 1.80-2.07; notifications 1.19-1.40 | 2.17-2.41; 1.29-1.54; 1.24-1.42; 1.80-2.07; 1.19-1.40 | yes |
| 90% CI, stratified trace bootstrap | 2.17-2.41; 1.29-1.54; 1.23-1.42; 1.79-2.07; 1.19-1.41 | within 0.03 | yes |
| SLIs | JS 0.80, fares 1.33, places 1.41, seat-map 1.93, booking 0.33, payments 0.21, tickets 0.72, accounts 1.19, PG 2.29, notifications 1.30 | 0.8, 1.3, 1.4, 1.9, 0.3, 0.2, 0.7, 1.2, 2.3, 1.3 | yes |
| December owners | INC-1570 seat-map, 1579 PG, 1588 PG, 1594 payments, 1611 fares, 1619 notifications, 1627 places | same | yes |
| Incident minutes H1/H2 (all ten) | identical to the CSV block, every service | | yes |
| Thinnest margin | seat-map 33,482 vs notifications 30,923 (+8.3%) | 8% | yes |

Onset dating (own handling time, 10-minute bins, every detector 1.3x/1.5x/2.0x with 2- or 3-bin persistence):
INC-1570 seat-map 12:10, PG never rises; INC-1579 PG seats op 12:20 (5-min: 2.26x at 12:15), seat-map own time
12:40 to 12:50; INC-1588 PG availability 19:00, journey-search own time never rises (0.79 to 1.10 through the
window); INC-1594 payments authorise 20:40; INC-1611 fares 19:40, journey-search 20:20; INC-1619 notify SMS
verification 17:00, accounts 18:30.

Internal consistency (step 5), claims about alternatives, computed:
- True: own hourly count gives places and seat-map (PG 1.01, fares 0.90, notifications 0.69); dropping the dated
  causes gives JS, places, seat-map, PG (JS 1.15); dropping the early hours gives the five plus JS (1.14); weights and
  causes, JS/places/seat-map; causes and early hours, JS/places/seat-map/PG; export-hours PG 3.06 ("3.1"), places
  1.78; payments 0.21 at root shares; seat-map 8% over notifications.
- **Mismatch 1** (Step-by-Step closing paragraph): "the weights and the early hours, journey-search, fares, places
  and seat-map". Computed: places, fares, journey-search, seat-map **and payments (0.518% against 0.5%)**.
- **Mismatch 2** (Step-by-Step 3, the reasonable route: own hourly count, furthest over its curve, export hours):
  "gives journey-search, places and seat-map". Computed: places, journey-search, seat-map **and payments (0.518%)**
  (JS 1.65, PG 1.33, fares 0.48, notifications 0.56).
- **Not reproduced** (Step-by-Step 6): "across the usual fills journey-search runs from 0.76% to 1.22% and
  partner-gateway from 2.22% to 2.99%". Fourteen fills (flat, hour of day, weekday x hour, 2/3/4/5/8/10/15/20/30
  load bands, isotonic, logit on log load) give JS 0.78 to 1.14 and PG 2.42 to 3.06 (the flat fill is the
  export-hours SLI, 3.06, above the stated top). The qualitative claim holds (flat, hour of day and 2 to 4 bands put
  JS over at 1.01 to 1.14).

None of the three touches a graded figure, the list or the order.

## Part B: determinism

1. Committed call: the five above, in that order; rests on PG 2.29 vs 2.0, notifications 1.30, fares 1.33, JS 0.80.
2. Deciding step: three independent ones, each flipping the list alone (weights, owners, the pre-export hours).
3. and 4. Fork list run in code (call = list and start order):

| # | Decision point | Rival | Result | Moves call? | Pin |
|---|---|---|---|---|---|
| 1 | Pre-export hours | flat, hour of day, weekday x hour, 2 to 4 load bands | JS 1.01 to 1.14, over | yes | span metrics hold those hours: 2.2 ("whether or not the tracing store kept a span"), the file covers 1 Dec onward and equals the export at 4,700 of 4,700 overlap service-hours; counting beats any fill |
| 2 | Pre-export hours | 5 to 30 bands, isotonic, logit | JS 0.78 to 0.98, list and order unchanged; PG 2.42 to 2.68, seat-map 2.14 to 2.18 | no (figures move) | as row 1 |
| 3 | Span weight | service's own hourly count (both periods) | places, seat-map; PG 1.01, fares 0.90, notif 0.69, payments 0.45 | yes | data: median requests per kept trace differ by root (booking 12.7, tickets 11.8, seat-map 27.6, accounts 79, JS 256, places 371); slow share differs by caller (PG via JS 2.08% vs via booking 0.44%, via seat-map 0.00%); root-share weights reproduce every internal service's balancer count (fares 0.999, PG 1.000, payments 0.999, notifications 0.991). Inverse inclusion probability is the design-based estimator; own-count weighting is biased by the files' own figures |
| 4 | Span weight | unweighted kept spans | seat-map, places | yes | 2.2 and row 3 |
| 5 | Strongest rival: calibration (root-share weights raked to each service-hour's balancer count) | | same list, order, SLIs to 0.01; excess 207,190 | no | |
| 6 | HT (balancer base) vs Hajek | | identical to 0.01 | no | |
| 7 | Root's hour vs span's own hour | | identical | no | |
| 8 | Early internal weight for fares quote | caller mix vs client-histogram split | identical | no | |
| 9 | Owners | first service added (INC-1570 PG, 1579 seat-map, 1588 JS, 1594 booking, 1611 JS, 1619 accounts) | places, JS, seat-map | yes | 3.3 ("the failure that set it off"; "a service that slowed only because another service in the catalogue that it called had slowed does not") with the own-time onsets above |
| 10 | Owners | furthest over its curve across the incident (1579 seat-map, 1611 JS, 1619 accounts) | PG, places, JS, seat-map | yes | same: each rose 20 to 90 min after its callee |
| 11 | Owner INC-1588 alone | journey-search | JS 1.02 over, PG 1.94 within | yes | JS own handling time flat (0.79 to 1.10) for the whole window; on total duration JS and PG tie at 19:00, the 3.3 sentence separates them |
| 12 | Owner INC-1579 alone | seat-map | list unchanged; seat-map 2.13 | no (CC2 and a figure) | PG seats op rose 12:15 to 12:20, seat-map own time 12:45 |
| 13 | Owner INC-1619 | payments (loose detector: 1.3x/1.5x for 20 min at 15:30, 2.5 h before declaration) | notifications 0.91, within | yes, but only a note | the blip is on authorise, which accounts never calls, reverts by 15:50, fails 3-bin and 2.0x detectors, and payments' own time stays 0.77 to 1.13 through the incident: it set nothing off |
| 14 | Owner INC-1594 | notifications (resend op blip 19:00 under 1.3x x2) | list unchanged | no | resend is called by tickets only |
| 15 | Window start | declaration instead of add time | unchanged | no | 3.2 |
| 16 | Window end | tool resolve instead of status page | unchanged; JS 0.76, PG 2.34, excess 215k | no | 3.2 |
| 17 | Exclusions | none, or owners excluded too | places, seat-map | yes | 3.2 |
| 18 | Threshold | >= instead of > | unchanged | no | thresholds are bucket bounds; no interpolation arises |
| 19 | Errors | error spans dropped | unchanged (PG 2.30) | no | 2.4 |
| 20 | Non-public incidents (INC-1560, INC-1602) excluded | | unchanged | no | 5.2 |
| 21 | Duplicate span ids kept | | unchanged | no | |
| 22 | Excess base | all December requests | 204,766, in band | no | |
| 23 | Interval | linearised vs stratified trace bootstrap | within 0.01 | no | |
| 24 | Interval | naive binomial on kept spans | PG 2.23-2.35, notifications 1.23-1.36 (ends off by up to 0.06) | figure only | ignores the weights; Kish effective-n gives 2.17-2.40, inside the band |
| 25 | Half split | UTC midnight vs Lisbon | identical minutes | no | 5.4 |
| 26 | Minutes start | declaration instead of add | all ten differ | figures | prompt: "counting it from when the incident tool added it" |
| 27 | Shares denominator | over-budget five only | PG about 38% | figure | prompt: "all our services' SLIs count" |
| 28 | Health probes in RequestCount | no file gives a probe count | | not runnable | note: the balancer counts are reproduced by the root-share weights to 0.1%, so they read as traffic |

The start order (seat-map before notifications, 8.3%) holds in every row that keeps the list, including every fill
(seat-map 37,171 to 38,956 vs notifications 33,687 to 36,671) and the tool-resolve clock.

6. Anomalies: re-sent span ids (2,207, no effect); notifications' balancer count 0.9% above the traced total (the
scheduled-job traffic of 2.2; Hajek vs balancer base moves nothing); two incidents not on the status page (5.2 rules
them out). 7. Giveaways: none; no file states an SLI, the list or the order (docx, xlsx XML and text files searched).
8. Every answer-changing decision point is settled by a quoted line of PR-SLO-3 or a figure computed from the
files.

## Audit lines

- correctness: correct; figures_checked as the Part A table, all agree.
- mismatches: none on graded figures; three Step-by-Step claims (Part A).
- decision_reproduces: yes.
- determinism: pinned.
- unpinned_forks: none. Rivals that move the call (rows 1, 3, 4, 9 to 11, 17) each fall to the pin quoted; row 13
  is only a note.
- giveaway file: none.

## Fix (solution only, nothing solvers see)

1. Step-by-Step, closing paragraph: "the weights and the early hours, journey-search, fares, places and seat-map" to
   "the weights and the early hours, journey-search, fares, places, seat-map and payments (0.52%)".
2. Step-by-Step 3: "gives journey-search, places and seat-map as the services over budget" to "gives journey-search,
   places, seat-map and payments (0.52%) as the services over budget".
3. Step-by-Step 6: replace "across the usual fills journey-search runs from 0.76% to 1.22% and partner-gateway from
   2.22% to 2.99%" with a range the generator recomputes on the cut, or drop the ranges and keep "a flat December
   share, the hour of day or coarse bands of hourly load put journey-search over its budget (1.0% to 1.1%)".
