# task22: which of Dos Cabezas Electric Cooperative's twelve circuits go on the 2027 worst-performing-circuit list

Architecture 4 (2026-12-08), a new world for this slot under the client's spec of 2026-12-07: one recommendation fed
by three independent steps, two of them hard. The gas Schedule B world (architectures 2 and 3) and the electric feeder
balance (architecture 1) are spent; nothing of theirs is carried (their record is in `## Tried and rejected`). The
world is a rural electric cooperative's outage records; the task is conforming them into the reporting year's SAIDI by
circuit. Every figure in this note is printed by `generator/core.py` (seed 22401; `python3 generator/core.py --detail`
prints the tables quoted here).

## Draw

Subdomain: Energy Systems & Utilities (grid reliability and outage analysis)
Analysis type: Data Extraction & Conformation (ETL / Pipeline Build)
Answer shape: a flagged set with the evidence (the circuits over the board's 300-minute line, with the three conformed inputs behind every circuit's index and what the outage ledger files in their place)
Weight: assembly. The work is conforming four systems' records of one interruption (the outage ledger, the member call log, the switching log, the connectivity model) into interruption rows an index can be summed from; guard.py coverage shows no overuse of it, and the last three builds on file (task31, ag_task12, task33) lean elsewhere.
Data-native sentence: the outage ledger writes two fields of every unmonitored interruption by convention and not by observation (every service behind the device as the customers affected, the first member call as the start), so the index it sums is right only where the cooperative has telemetry, and the records that hold the rest (who called, when, from which lateral) sit at another grain in another system.
People: Katherine Davenport and Michael McClure (from guard.py names; their roles are the build's to set, and neither is named in the prompt)
Deliverables: a CSV of the conformed outage events for the year and a workbook that leads with the list. No written document.

## Stump screen

Written at the draw, before the card and before any code. Eight candidate traps through the twenty-two tests of `stumping/references/stump-screen.md`; the two that open different members on different axes are kept as the hard steps, and the breaker replay is kept as the demanding step and priced as earned.

| Candidate trap | The assumption a run waves through (precedent) | The second record that refutes it | Tests failed | Kept |
|---|---|---|---|---|
| S1, who was out on a recloser bank lockout: a bank is three single-phase units, a lockout opens the faulted phase's unit, the ledger counts every service behind the bank and the map holds no phase | the ledger's customers affected is who lost supply; the phase effect is noted and kept as a sensitivity (L56), or cut to the laterals a call came from (L57), or the call log is set aside as uneven coverage (L03) | the member call log by lateral over seven years (408 lockouts) against the ledger's count | none. Test 9: worth 205 minutes on Cienega 1, 20.1 times the family's spread. Test 22: a third of the bank's count keeps 0 per cent of step 2 and misses the list | kept (hard step 2, axis who) |
| S2, when a fuse or transformer outage began: nothing times the device, the first member call opens the ticket, and the households behind it call on the clock they live by | the ticket's opened time is the start; the delay is seen and declined as unidentifiable (L53), or cut with a morning rule (L57), or one rate is carried to every hour and size (L60) | the later calls of the same 10,968 tickets with each ticket's confirmed time, and the clock of 755 breaker operations SCADA timed | none. Test 9: worth 139 minutes on Turkey Creek 2, 16.5 times the spread. Test 22: the outage's own gaps between calls keep 0 per cent of step 3 and miss the list | kept (hard step 3, axis when) |
| Breaker lockouts: a sister circuit rides the breaker during station work and each section comes back at its own time, while the ledger holds one count and one end | today's map and the ledger's restored time | the switching log's performed times and SCADA's trip | test 2 (a reflex: runs replay an operations log on the network unprompted, R38, R46) | kept (the demanding step 1, earned by every careful route, never priced as a loss) |
| The bank lockouts' own wait before the first call | the opened time is the start there too | the same calling rate at the customers out | tests 9 and 13: worth under the family's spread, and it needs steps 2 and 3 together | not kept as a stump: Combine work, in the SAIDI and never graded |
| Services that never call, grossed up from the callers | callers are a fixed share of those out | none that identifies it | test 1 (the closed completeness card) and test 11 | not kept: a closed lesson, and the record rejects it (0.447 of like pairs differ against 0.081) |
| Nightly meter polls or last-gasp messages as a second clock on the start | a meter event dates the loss of supply | the meter head-end | test 18: a validation handle on S2 | not kept: never shipped, the cooperative reads meters monthly |
| Unit counts, phase letters or operation-counter readings on crew tickets | the ticket says which unit opened | the ticket itself | tests 3 and 18: it hands S1 over as a lookup | not kept: never filed |
| Unknown-cause outages against the trim cycle | the cause code is the cause | the trim cycle file | tests 1 and 2: a regression on a known covariate | not kept: the trim cycle ships as an unused file |

## Deep reasoning

Task type: grid reliability outage analysis (reliability indices conformed from the outage system's records), which serves Data Extraction & Conformation in the client's taxonomy for Energy Systems & Utilities.
Domain test: every result is a quantity a distribution reliability engineer builds for an IEEE 1366 index: customer-minutes on a breaker lockout with step restoration and a station transfer replayed from the switching log, customers interrupted when one unit of a three-unit single-phase recloser bank locks out on a system whose map holds no phase, and the start of an interruption on a fused lateral or a transformer that nothing times. The engineer loads the conformed events into the reliability database and the board's list is read off them.
Swap: rewritten for a hospital ("which wards go on the falls watch list when falls per thousand bed-days pass a line"), the list survives but the work does not: there is no device made of three independent parts whose record counts everyone behind it, no household waking to a dark house whose call opens the ticket, no recorded message that thins later calls, and no breaker a sister circuit rides during station work.
Where the weight sits: in the conformed interruption rows. 408 bank lockouts need a customers-interrupted figure each and 10,968 archive tickets feed the calling rate that dates 1,489 of the year's outages; the work is long because each estimator is fitted on the whole archive, checked against its own record and then applied ticket by ticket, never because one idea unlocks it.
Layer 1: calls logged twice when a member redials inside a few minutes (the outage line logs every connected call); service location numbers keyed with and without the substation prefix across the map and the call log (two systems, two key formats); switching log entries entered out of order, each with its performed time (the dispatcher writes up after the event); ledger tickets re-opened and closed again after a callback; callbacks and status inquiries logged beside outage reports with their own call type; retired service locations still on the map; tickets for member-side trouble and planned work beside the interruptions, with their own ticket class. None decides a result: each is settled by a field the record carries, and the build asserts every graded figure is the same with them cleaned by any standard rule.
Not one thing: the strongest single piece is step 2's fit of phase classes. A run that nails it still files Ash Creek 1 and Mesquite Flat 2 while the fuse outages start at the first call (Turkey Creek 2 at 191.4 and Pinnacle 1 at 284.3), earns 57.5 of 100, and has step 3's twelve figures and the list still to earn.
One-fact test: the most useful sentence is "a bank lockout takes out only the phases whose units opened, and the ledger counts every service behind the bank". Handed to the reflex route with its one-step fix (a third of the bank's count) it lands 2 of step 2's 12 figures and files Ash Creek 1, Mesquite Flat 2 and Turkey Creek 2; with the fit done it rescues R2 and R3, 2 of 7 results, and leaves step 3 and the list to do (agrees with the Effort test).
Not semantics: every field is what the procedure says it is, and a run that reads all of them correctly still has no figure for who was out on a bank lockout or when a fused lateral went dark; the ledger's fields are right as defined and are not the policy's quantities.
Not rule application: Policy 412 states the index, the line and what an interruption is, and no filed procedure produces customers interrupted on a bank lockout or the loss-of-supply time of an unmonitored outage. Once every filed rule is applied, two estimators are still to be built and held against the record.
Estimand: Policy 412 fixes each result. Population: sustained unplanned interruptions whose ticket was opened in the reporting year 2025-10-01 to 2026-09-30 and not on a declared major event day. Outcome: customer-minutes from the loss of supply at the service to that service's restoration; customers interrupted is the services that lost supply, summed over interruptions. Unit: the active service, charged to the circuit it is normally fed from. Comparison: SAIDI over the circuit's active services on 2026-09-30 against 300 minutes, listed when over. The method is nowhere filed.
No decoy: no memo, draft or prior-year list ships, and no document argues an answer. The ledger's own customers affected and opened time reproduce exactly by their stated convention and answer a shallower quantity (what the model puts behind the device, when the first call came); the asks price them on the golden's footing by asking for customers interrupted and customer-minutes under the policy.
No replay: no SAIDI, SAIFI, worst-circuit list or customer-minute total is published anywhere in the pack, for this year or an earlier one.
Pinned: step 1 is exact from logged times. Step 2's rivals (the ledger's count, a third of it, the laterals that called, a gross-up of them, calls over a calling share four ways) and step 3's (the opened time, the SCADA two minutes, the outage's own gaps, a clockless rate, one rate for all later calls, the rate where SCADA timed the trip, the rate at the call's hour at four caps, eight morning cut-offs) are each rejected by the step's own record in core.py's audit and land half of their step's figures or fewer; 27 rebuilds of the golden's conventions that the record admits set every band and file one list.
Run forecast: R3 lost as dismissed own evidence or method shortcut (the phase effect named, the ledger's count or a flat third filed); R5 lost as stopped at the first story or unfinished chain (the SCADA-timed trips show a first call inside two minutes, or the delay is called unidentifiable); R2 and R4 not attempted; R6 a self-confirming check on the ledger's own fields; R7 the ledger's list (Cienega 1 and Cienega 2 on, Turkey Creek 2 off). R1 earned.
Strategy label: UNTESTED (two recording conventions of one ledger inverted by two estimators on two records: the closest labels in sulfur-strategies.md are the partial-instrument builds, and no run has been recorded on this arrangement).
Depth level: 4 on the client's depth scale: three independent steps, two hard (S1 and S2), with three distinct wrong lists across the lattice (seven circuits with S1 lost, two with S2 lost, five with both).
Lesson: a transaction record's count and timestamp can both be conventions of the system that writes it; the quantity an index needs is recovered from the pattern of who reported together and from the waiting time of the first report, each fitted on the whole archive and falsified on the record's own statistics. No build on file teaches co-reporting as the instrument for a hidden partition of a device, and the nearest (task33's report chance per passage) dates one event class from a different process.

## Results chain

| ID | Result (checkable) | Area | Pinned by | Band | Hurried analyst | Depends on | Graded as |
|---|---|---|---|---|---|---|---|
| R1 | Customer-minutes on substation breaker lockouts by home circuit for the year: Ash Creek 1 448,777; Ash Creek 2 85,612; Cienega 2 121,316; Mesquite Flat 2 159,277; Sand Tank 2 83,653; the other seven circuits none | assembly and reconciliation | Policy 412 (home circuit, each service's own restoration); the switching log's performed times; SCADA's trip | exact to the logged minute | narrow look at broad data: the ledger's one count and one end a lockout (Ash Creek 1 677,355, Ash Creek 2 0); a careful run replays the log and earns this | - | Step 1 result, Ask 1 (step 1) |
| R2 | The phase class of every lateral behind the 26 recloser banks and the units each of the 408 archive lockouts opened (one 357, two 28, three 23 on the most likely out-set) | modeling | the call log by lateral against the ledger's ticket; the device register's three units a bank | graded through R3's bands | dismissed own evidence: the run names the single-phase units and keeps the ledger's count central, the phase effect a sensitivity | - | Step 2 sub-steps (step 2) |
| R3 | Customers interrupted on recloser bank lockouts by circuit for the year, twelve figures: Cienega 1 1,557 (the ledger 4,009), Pinnacle 1 2,402 (4,579), Turkey Creek 1 1,038 (3,715) | missingness and measurement | Policy 412: the services that lost supply, summed over interruptions; R2's fit | the battery's spread with a 3 per cent floor (Cienega 1 1,461 to 1,690; Pinnacle 1 2,308 to 2,588) | method shortcut: a third of the bank's count, or the services on the laterals a call came from | R2 | Step 2 result, Ask 2 (step 2) |
| R4 | The calling rate of a household behind an open device by clock hour, weekday and weekend (0.010 calls an hour from 00:00 to 05:00, 0.44 at 07:00, 0.48 to 0.49 from 17:00 to 21:00), with the share of it left once the outage is confirmed (0.342) | modeling | the later calls of the 10,968 archive tickets, each household at risk until it calls or is restored; the confirmed time | graded through R5's bands; the list holds with the rate or the share moved by a fifth | unfinished chain: one rate for every minute after the first call, or the rate read where SCADA timed the trip | - | Step 3 sub-steps (step 3) |
| R5 | Customer-minutes on fuse and transformer outages by circuit for the year from the loss of supply, twelve figures: Turkey Creek 2 227,496 (the ledger 125,408), Sand Tank 1 200,775 (133,236) | missingness and measurement | Policy 412: duration runs from the loss of supply at the service; R4's fit and the SCADA fault clock | the battery's spread with a 3 per cent floor (Turkey Creek 2 221,700 to 232,500) | stopped at the first story: where SCADA times a trip the first call comes inside two minutes, so the opened time is taken as the start | R4 | Step 3 result, Ask 3 (step 3) |
| R6 | Each fit held against its own record: like pairs of lockouts whose figures differ (0.081 against a limit of 0.20), the first-report clock of small outages (0.014 predicted against 0.019 from 00:00 to 05:00, where the faults keep 0.147), the reporting year's later calls held out (ratio off by 0.0122), small laterals calling inside 90 minutes of a SCADA-timed trip (0.543 against 0.560) | validation | the files' own statistics, none observing the target | the golden inside each test's limit, every rival outside one | self-confirming check: the ledger's index rebuilt from its own fields and checked on the SCADA-timed lockouts, which it matches | R2, R4 | Step-by-Step sub-steps (step 2, step 3) and the Alternative Answers box |
| R7 | The list: Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2 (SAIDI 469.1, 460.6, 336.8, 330.0); Cienega 1 260.2 and Cienega 2 258.7 stay off | synthesis | Policy 412's 300-minute line, over means strictly over | the list exact; each SAIDI inside the family (Turkey Creek 2 323.2 to 338.4, Cienega 1 253.4 to 270.4) | dismissed own evidence: both effects written up as caveats and the ledger's list of five filed | R1, R3, R5 | Recommendation (the call only; each circuit's SAIDI is Combine work, shown and not graded) |

Carry-forward: step 1 owns the five breaker figures (no stump moves them); step 2 owns the twelve customers-interrupted figures and only S1 moves them; step 3 owns the twelve fuse and transformer figures and only S2 moves them; core.py's pair test shows no figure moving with another step's stump. The bank lockouts' customer-minutes and each circuit's SAIDI need steps 2 and 3 together, so they are Combine work: shown in the workbook, never asked as a result and never graded.

## Hidden factor record

| Factor | Real or constructed | Only in deciding units | Found by | Fix depth | Verdict |
|---|---|---|---|---|---|
| A recloser bank is three single-phase units and the ledger counts every service behind it | constructed (the simulated protection scheme and ledger) | no: all 26 banks, all 408 lockouts, every circuit; the ledger's figure is 1.60 to 3.58 times the conformed one across the twelve | stated in the outage procedure and the device register; its size only by modelling who called together | modelling (phase classes and out-sets fitted jointly on the archive) | keep, the first hard step |
| An unmonitored outage starts at its first member call | constructed (the simulated households and ledger) | no: all 10,968 fuse and transformer tickets and every bank lockout; the ledger's customer-minutes are 0.55 to 0.66 of the conformed figure on every circuit | stated in the outage procedure; its size only by modelling the calling | modelling (a clock-hour calling rate inverted ticket by ticket) | keep, the second hard step |
| The recorded message after confirmation thins later calls | constructed (the simulated outage line) | no: every ticket | stated in the outage procedure; its size by a joint fit with the calling rate | modelling (left out, the wait is over-stated and Cienega 1 goes on at 306.2) | keep, inside step 3 |
| Station work puts a circuit on its sister's breaker for some weeks a year | constructed (the simulated switching) | no: every circuit, once a year | the switching log's transfer entries | a replay of dated operations, demanding assembly with no judgment beyond the log | keep, the demanding step |
| Stray calls from services that were not out, grouped into the bank's ticket | constructed (simulated members) | no: about one call in two lockouts across the archive | the call log against the fitted out-sets (0.0016 a service a lockout) | modelling (a rate inside the phase fit, 0.001 to 0.005 in the battery) | keep, texture inside step 2 |

## Effort test

| Result | Quick pass | Careful but hurried | Thorough |
|---|---|---|---|
| R1 breaker lockouts by home circuit | Missed | Right | Right |
| R2 phase classes and units opened | Missed | Missed | Right |
| R3 customers interrupted on bank lockouts | Missed | Missed | Right |
| R4 calling rate and the share left | Missed | Missed | Right |
| R5 fuse and transformer customer-minutes | Missed | Missed | Right |
| R6 each fit against its own record | Missed | Missed | Right |
| R7 the list | Missed | Missed | Right |
| Roughly | 0 of 7 | 1 of 7 | 7 of 7 |

Measured by: .claude/skills/stumping/effort.py on generator/effort.json, written at the build; at design the columns are core.py's routes (quick is the ledger read raw, careful but hurried is the reflex route with the switching log replayed, thorough is the golden).
Largest single hint: "a bank lockout takes out only the phases whose units opened, and the ledger counts every service behind the bank"; rescues 2 of 7 results (R2 and R3, and only with the fit done; its one-step fix lands 2 of step 2's 12 figures)
Pair estimate: 30 (the reflex route on core.py's v6 table: instruction following 10 and step 1's 20). A run that files the list on crude figures for both hard steps earns 45 (see `Earns:` and the rival matrix).

## Stump core

Every figure below is printed by `generator/core.py` at seed 22401. Last lines: `CORE PASS level 4  task22 architecture 4 (seed 22401)` and `AUDIT PASS  every rival of each hard step is rejected by that step's own record and lands half of its step's figures or fewer; none that stands on the record files the call`.

| Member | Line | Golden | Family spread | Reflex route | Direct | Rigorous | Opened by |
|---|---|---|---|---|---|---|---|
| Ash Creek 1 | 300 | 469.1 | 3.98 | 477.2 | 633.7 | 480.7 | forced |
| Ash Creek 2 | 300 | 241.3 | 2.85 | 217.9 | 141.5 | 220.6 | forced |
| Cienega 1 | 300 | 260.2 | 10.2 | 401.3 | 401.3 | 410.7 | S1 |
| Cienega 2 | 300 | 258.7 | 5.67 | 303.1 | 340.1 | 307.8 | S1 (corelib prints forced: one member a stump) |
| Mesquite Flat 1 | 300 | 171.9 | 10.5 | 248.9 | 248.9 | 254.3 | forced |
| Mesquite Flat 2 | 300 | 460.6 | 7.13 | 521.8 | 640.2 | 528.8 | forced |
| Pinnacle 1 | 300 | 336.8 | 17.3 | 488.3 | 488.3 | 497.2 | forced |
| Pinnacle 2 | 300 | 118.1 | 3.61 | 91.5 | 91.5 | 93.7 | forced |
| Sand Tank 1 | 300 | 196.8 | 3.09 | 233.4 | 233.4 | 237.4 | forced |
| Sand Tank 2 | 300 | 240.1 | 6.5 | 221.5 | 252.8 | 224.7 | forced |
| Turkey Creek 1 | 300 | 192.1 | 3.32 | 279.7 | 279.7 | 287.0 | forced |
| Turkey Creek 2 | 300 | 330.0 | 8.39 | 256.4 | 256.4 | 261.4 | S2 |

| Route (SAIDI in the order of the table above) | List filed | v6 rubric |
|---|---|---|
| golden: 469.1, 241.3, 260.2, 258.7, 171.9, 460.6, 336.8, 118.1, 196.8, 240.1, 192.1, 330.0 | Ash Creek 1, Mesquite Flat 2, Pinnacle 1, Turkey Creek 2 | 100 |
| truth of the world: 475.2, 242.4, 255.5, 259.5, 171.1, 454.9, 334.7, 119.2, 196.8, 243.9, 189.0, 325.2 | the same four | - |
| S1 lost alone (step 2 on the ledger's count): 530.8, 272.3, 465.6, 346.7, 282.6, 603.6, 544.3, 136.7, 287.1, 276.0, 330.6, 391.0 | the four with Cienega 1, Cienega 2 and Turkey Creek 1 | 57.5 |
| S2 lost alone (step 3 on the ledger's start): 417.3, 187.5, 199.0, 216.8, 140.5, 382.3, 284.3, 73.5, 144.5, 186.1, 145.0, 191.4 | Ash Creek 1, Mesquite Flat 2 | 57.5 |
| reflex and hedge (both lost, step 1 replayed): 477.2, 217.9, 401.3, 303.1, 248.9, 521.8, 488.3, 91.5, 233.4, 221.5, 279.7, 256.4 | Ash Creek 1, Cienega 1, Cienega 2, Mesquite Flat 2, Pinnacle 1 | 30 |
| direct (the ledger raw): 633.7, 141.5, 401.3, 340.1, 248.9, 640.2, 488.3, 91.5, 233.4, 252.8, 279.7, 256.4 | the same five | under 30 (step 1 lost too) |
| rigorous standard (the ledger with the SCADA two minutes): 480.7, 220.6, 410.7, 307.8, 254.3, 528.8, 497.2, 93.7, 237.4, 224.7, 287.0, 261.4 | the same five | 30 |
| generous (a unit in three, one rate for every later call): 511.5, 258.3, 296.2, 283.8, 173.2, 491.6, 294.4, 151.6, 234.0, 272.3, 221.8, 451.5 | Ash Creek 1, Mesquite Flat 2, Turkey Creek 2 | 30 |
| calibrated (the rate where SCADA timed the trip): 594.2, 329.6, 550.5, 398.0, 321.6, 699.9, 615.2, 192.1, 342.1, 340.9, 380.4, 568.1 | every circuit but Pinnacle 2 | 30 |
| cut-off (the laterals that called; a 05:00 to 08:00 call dated from 23:00): 491.6, 259.2, 385.0, 323.7, 307.9, 398.1, 257.6, 124.1, 199.7, 259.4, 281.5, 480.5 | Ash Creek 1, Cienega 1, Cienega 2, Mesquite Flat 1, Mesquite Flat 2, Turkey Creek 2 | 30 |
| S1's one-step fix (a third of the bank's count, step 3 golden): 469.2, 219.5, 245.7, 250.6, 148.3, 428.0, 255.9, 116.0, 197.3, 228.1, 185.1, 330.9 | Ash Creek 1, Mesquite Flat 2, Turkey Creek 2 | 57.5 |
| S2's one-step fix (the outage's own gaps, step 2 golden): 432.6, 199.0, 219.6, 231.2, 152.7, 404.9, 301.8, 84.4, 162.9, 200.9, 161.2, 216.7 | Ash Creek 1, Mesquite Flat 2, Pinnacle 1 | 57.5 |
| S1 over-corrected (the laterals that called): 463.1, 238.5, 237.9, 254.2, 168.1, 404.9, 276.8, 114.3, 182.3, 222.7, 188.6, 327.2 | Ash Creek 1, Mesquite Flat 2, Turkey Creek 2 | 57.5 |
| S2 over-corrected (no share left): 511.8, 280.1, 306.2, 294.1, 196.7, 525.7, 375.8, 153.7, 233.3, 284.2, 228.3, 447.4 | the four with Cienega 1 | 57.5 |

| Step | Stumps | Share | Graded figures |
|---|---|---|---|
| 1 | none (demanding) | 20.0 | 5 (two criteria: the listed circuits' and the others') |
| 2 | S1 | 27.5 | 12 (two criteria) |
| 3 | S2 | 27.5 | 12 (two criteria) |

Unobserved part: the decision's quantity is each circuit's customer-minutes of interruption over its active services. No record holds two parts of it: which services lost supply when one phase's recloser unit locked out (the map has no phase and the ledger counts every service behind the bank), and when a fused lateral or a transformer went dark (nothing times those devices and the ledger starts the ticket at the first member call).
Instruments: the outage ledger sees every ticket, its device, its restoration and the first call; read raw it files 633.7 for Ash Creek 1 and puts Cienega 1 (401.3) and Cienega 2 (340.1) on the list and Turkey Creek 2 (256.4) off. SCADA sees breaker trips to the second and nothing below the substation. The switching log sees station transfers and each restoration step of a breaker lockout. The member call log sees who called and when, for every ticket, and nothing of the services that stayed silent. The connectivity model sees service to transformer to lateral to line section to circuit and no phase. The device register sees that a bank is three single-phase units and not which one opened.
Referee: the breaker lockouts, where SCADA times the loss of supply and which do not cover the target (fuse and transformer outages): the share of small laterals (3 to 10 services), dark 90 minutes or more, that had called inside 90 minutes is 0.560; the golden's fitted calling gives 0.543 (off by 0.0167), the ledger's start and the SCADA two minutes give 1.000 (off by 0.44), a clockless rate 0.898 (off by 0.339). Read raw as the answer (the first call comes a median 1.98 minutes after a timed trip) it is the rigorous standard route and files the ledger's five. The falsification check, on the members' own records: the reporting year's later calls before confirmation over what a model fitted on the six years before gives, which should be 1: the golden is off by 0.0122, off by 1.23 for one rate on every later call and by 2.14 for the rate read where SCADA timed the trip.
Strongest standard route: IEEE 1366 from the ledger with the switching log replayed and the start checked where SCADA times it. It files Cienega 1 at 410.7 (refuted by the call log: across the archive's lockouts a lateral of 12 services or more behind the bank made no call 3,813 times where all-out predicts 642) and Turkey Creek 2 at 261.4 (refuted by the first reports of one to three services: 0.019 of them come between 00:00 and 05:00 where the faults SCADA timed keep 0.147).
Said out loud: S1, "a bank lockout takes out only the phases whose units opened, and the ledger counts every service behind the bank"; still to do are the phase class of each lateral from who called together, the units each lockout opened, the stray-call rate that separates a calling lateral from an out one, and the sum by circuit (four dependent steps). S2, "the ledger starts a fuse or transformer outage at its first call, and the services had been dark before anyone called"; still to do are each household's time at risk after the first call, the calling rate by clock hour fitted jointly with the share left after confirmation, the faults' own clock from SCADA, and the wait behind each first call given the households behind the device (four dependent steps).
Worth: S1 is worth 205 minutes on Cienega 1 (465.6 with it lost against 260.2), 20.1 times the family's spread of 10.2 there; step 2's bands are the battery's spread with a 3 per cent floor. S2 is worth 139 minutes on Turkey Creek 2 (191.4 against 330.0), 16.5 times the spread of 8.39; step 3's bands include the forward mean-wait rebuild, which the record admits and which moves six of the twelve figures by 3 to 6 per cent.
Regimes: second stump. S1 opens Cienega 1 (and moves Cienega 2 and Turkey Creek 1 over the line with it); S2 opens Turkey Creek 2 (and Pinnacle 1 falls to 284.3 with it lost). The two correct in opposite directions on every circuit: S1 lowers customer-minutes, S2 raises them, so the run that solves neither files five circuits, the run that solves S1 alone two, and the run that solves S2 alone seven.
Sharp: S1. The check its wrong route passes: the ledger's count agrees with the connectivity model to the service, and where SCADA sees a breaker lockout the ledger's count is the breaker's as-built circuit. The commitment its right route needs: a class for each lateral and an out-set for each lockout, filed as one customers-interrupted figure, with no checked sample. The other record: the call log by lateral over seven years. How the correction differs across members: the ledger is 1.60 times the conformed figure on Sand Tank 2 and 3.58 times on Turkey Creek 1, so no flat factor lands (a third lands 2 of 12). Its own graded figure: customers interrupted on bank lockouts, by circuit. S2. The check its wrong route passes: where SCADA times a trip the first call comes a median 1.98 minutes later. The commitment: a start for each of 1,489 outages that no instrument observed. The other record: the later calls of the same tickets, the confirmed time, and the SCADA clock of 755 breaker operations. How it differs across members: the ledger's customer-minutes are 0.55 to 0.66 of the conformed figure by circuit, moving with the size of the groups behind each device and the hour the call came. Its own graded figure: customer-minutes on fuse and transformer outages, by circuit.
Earns: from core.py's v6 table, a run that loses one hard step alone earns 57.5 (corelib prints 58), both hard steps 30, the reflex route 30, the rigorous standard route 30, each of the four run routes 30 (12 further settings of them all file a wrong list), each stump fixed alone on the reflex route 57.5. The reflex route still lands step 1's five figures, which are kept as the demanding step's 20 points. Outside those routes, core.py's rival matrix shows 24 of 124 crude pairs filing the golden's list (calls over a calling share read on the fuse outages for step 2 with the rate at the call's hour for step 3, among others): such a run lands 1 to 6 of a hard step's 12 figures, meets neither step's criteria and earns 45 (the list 15, step 1 20, instruction following 10).

## Independent steps

The index adds over the three kinds of device that open, and each kind is conformed from its own records; no step uses another's result.

| Step | Kind | Stumps | Own result | Share |
|---|---|---|---|---|
| Independent step 1: breaker lockouts, who the breaker was feeding and each section's own restoration | demanding | none | customer-minutes on substation breaker lockouts by home circuit, five figures (Ash Creek 1 448,777; Ash Creek 2 85,612; Cienega 2 121,316; Mesquite Flat 2 159,277; Sand Tank 2 83,653) | 20 |
| Independent step 2: recloser bank lockouts, the customers on the phases that opened | hard | S1 | customers interrupted on line recloser lockouts by circuit, twelve figures (Cienega 1 1,557; Pinnacle 1 2,402; Turkey Creek 2 260) | 27.5 |
| Independent step 3: fuse and transformer outages, from the loss of supply and not the first call | hard | S2 | customer-minutes on fuse and transformer outages by circuit, twelve figures (Turkey Creek 2 227,496; Cienega 1 128,619) | 27.5 |

Pair test: from core.py, no figure moves with another step's stump: with S1 lost all twelve of step 2's figures move and none of steps 1 and 3; with S2 lost all twelve of step 3's move and none of steps 1 and 2. Each step left out on the ledger's figure, alone and in pairs: step 1 alone, the four stand (Ash Creek 1 625.7, Cienega 2 295.7) and its five figures are lost; step 2 alone, seven circuits (Cienega 1 465.6, Cienega 2 346.7, Turkey Creek 1 330.6); step 3 alone, two circuits (Turkey Creek 2 191.4, Pinnacle 1 284.3); steps 1 and 2, eight (Sand Tank 2 307.3 joins); steps 1 and 3, two; steps 2 and 3, five (the ledger's list with the log replayed); all three, the same five (Cienega 2 340.1). A realistic solver gets step 2 wrong and step 3 right, or the reverse, and each earns 57.5.
Combine: a circuit's SAIDI is step 1's customer-minutes, plus each bank lockout's customers interrupted (step 2) times its duration from a start dated by step 3's fitted calling at that many customers, plus step 3's customer-minutes, over the circuit's active services on 2026-09-30; a circuit is listed when that is over 300. The bank lockouts' customer-minutes and the SAIDI need two steps right, so they are shown in the workbook and never graded; only the list is.
Points shape: from core.py's v6 table, the recommendation 15, step 1 20, steps 2 and 3 27.5 each (75 in all), instruction following 10; the largest single item 13.8; one hard step lost 57.5, both lost 30, the reflex route 30.

## Alternative paths

Valid routes: (1) step 2 on the most likely out-set of each lockout in place of the expected one: Cienega 1 1,461 customers interrupted (SAIDI 253.4), Pinnacle 1 2,308 (328.0). (2) step 2 with the stray-call rate at 0.001 or 0.005, or an even prior on the units opened: Cienega 1 259.7 to 267.9, Pinnacle 1 335.6 to 353.3. (3) step 2 on whether a lateral called at all and not how often: Cienega 2 262.8, Mesquite Flat 2 464.8. (4) step 3 with the calling rate fitted on the minutes before confirmation only: Turkey Creek 2 338.4, Ash Creek 1 473.1. (5) step 3 with weekday and weekend together, the faults flat on the clock, or the small hours hour by hour: Turkey Creek 2 323.2 to 335.3. (6) step 3 by the mean wait of an outage of its size, forward from the faults SCADA timed, in place of the wait behind each first call: Turkey Creek 2 329.1, Cienega 1 270.4, Pinnacle 1 349.2, with six of the twelve step 3 figures 3 to 6 per cent from the golden's and inside the band. All 27 rebuilds file Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2.
Wrong approaches: (1) the outage ledger's counts and starts, the index as the outage system would report it, with or without the switching log replayed: Cienega 1 401.3, Cienega 2 303.1, Turkey Creek 2 256.4, filing Ash Creek 1, Cienega 1, Cienega 2, Mesquite Flat 2 and Pinnacle 1. Ruled out by Policy 412 (customers interrupted are the services that lost supply; duration runs from the loss of supply) and by two data checks: across the archive a lateral of 12 services or more behind a locked-out bank made no call 3,813 times where every-service-out predicts 642, and 0.019 of the first reports of one to three services come between 00:00 and 05:00 where the faults SCADA timed keep 0.147. (2) one multiplication each: a third of the bank's count (Pinnacle 1 255.9, filing Ash Creek 1, Mesquite Flat 2 and Turkey Creek 2; 0.662 of lockouts then carry a figure that is no whole number of phases and 0.250 one below the laterals that called twice) and the outage's own gaps between calls as the wait (Turkey Creek 2 216.7, filing Ash Creek 1, Mesquite Flat 2 and Pinnacle 1; the starts it implies keep 0.023 between 00:00 and 05:00 against the faults' 0.147). Also priced, and the reason the bands matter: customers out from call volume over a calling share read on the fuse outages (Cienega 1 237.8, Pinnacle 1 305.9) and the wait at the calling rate of the hour the call came (Turkey Creek 2 285.0 at a 6-hour cap, 307.2 at 36) can file the right four on 1 to 6 of a step's 12 figures; the like-pairs check (0.781 of pairs differ against 0.081) and the implied starts from 05:00 to 08:00 (0.226 against 0.098) rule them out.

## Stump factorial

Reflex route: every file cleaned, every document read, the switching log replayed on the network (step 1 right), IEEE 1366 summed from the ledger's customers affected and opened times, the SCADA-timed trips used as a check on the start; it files Ash Creek 1, Cienega 1, Cienega 2, Mesquite Flat 2 and Pinnacle 1 (Cienega 1 401.3, Cienega 2 303.1, Turkey Creek 2 256.4), misses the list on three circuits and earns 30. This route is the careful but hurried pass.

| Judgment | Kind | Hurried choice | Evidence | Dropped alone from the golden | Fixed alone on the reflex route | One routine step once told |
|---|---|---|---|---|---|---|
| S1 who lost supply on a recloser bank lockout | stump | the ledger's customers affected, the single-phase units noted as a caveat; or a flat third; or the laterals that called | L56, L57, L03 | seven circuits: Cienega 1 465.6, Cienega 2 346.7 and Turkey Creek 1 330.6 go on | Ash Creek 1 and Mesquite Flat 2 only (Turkey Creek 2 191.4 and Pinnacle 1 284.3 stay off): still wrong, 57.5 | no: a third lands 2 of 12 figures and files three circuits |
| S2 when a fuse or transformer outage began | stump | the ticket's opened time, the delay called unidentifiable; or the SCADA two minutes; or a morning cut-off | L53, L57, L60 | two circuits: Turkey Creek 2 191.4 and Pinnacle 1 284.3 come off | seven circuits (Cienega 1 465.6 on): still wrong, 57.5 | no: the outage's own gaps land 0 of 12 figures and file three circuits |
| J3 the switching log replayed for the breaker lockouts | reflex | the ledger's one count and one end | R38, R46 | same call (Ash Creek 1 625.7, Cienega 2 295.7); step 1's five figures lost | - | - |
| J4 duplicates, key formats, call types, ticket classes, re-opened tickets | reflex | left as found | R01 | same call | - | - |
| J5 the exclusions and the denominator the policy states | reflex | the policy's words executed | Policy 412 | same call | - | - |

Level: 4. Two necessary stumps, neither sufficient alone, in two hard steps beside one demanding step; three distinct wrong lists across the lattice.

## Open members

| Member | Golden margin | Family spread | Reflex route | Direct route | Opened by |
|---|---|---|---|---|---|
| Ash Creek 1 | 469.1, 169.1 over | 3.98 | on at 477.2 | on at 633.7 | forced |
| Ash Creek 2 | 241.3, 58.7 under | 2.85 | off at 217.9 | off at 141.5 | forced |
| Cienega 1 | 260.2, 39.8 under | 10.2 | wrong: on at 401.3 | wrong: on at 401.3 | S1 |
| Cienega 2 | 258.7, 41.3 under | 5.67 | wrong: on at 303.1 | wrong: on at 340.1 | S1 (with Cienega 1) |
| Mesquite Flat 1 | 171.9, 128.1 under | 10.5 | off at 248.9 | off at 248.9 | forced |
| Mesquite Flat 2 | 460.6, 160.6 over | 7.13 | on at 521.8 | on at 640.2 | forced |
| Pinnacle 1 | 336.8, 36.8 over | 17.3 | on at 488.3 | on at 488.3 | forced (off at 284.3 with S2 lost alone) |
| Pinnacle 2 | 118.1, 181.9 under | 3.61 | off at 91.5 | off at 91.5 | forced |
| Sand Tank 1 | 196.8, 103.2 under | 3.09 | off at 233.4 | off at 233.4 | forced |
| Sand Tank 2 | 240.1, 59.9 under | 6.5 | off at 221.5 | off at 252.8 | forced |
| Turkey Creek 1 | 192.1, 107.9 under | 3.32 | off at 279.7 | off at 279.7 | forced (on at 330.6 with S1 lost alone) |
| Turkey Creek 2 | 330.0, 30.0 over | 8.39 | wrong: off at 256.4 | wrong: off at 256.4 | S2 |

Direct route: the pack's most direct evidence is the outage ledger itself, which carries a customers-affected count, an opened time and a restored time on every ticket; read at face value (core.py's `DIRECT`: its counts, its starts, one end a breaker lockout) it is the index the outage system would report. It lands wrong on Cienega 1 and Cienega 2 because every service behind a bank is counted when one phase's unit opened, and on Turkey Creek 2 because its many small fuse and transformer outages are started at the first call (its circuit carries 2.6 times the usual fuse and transformer fault rate on laterals of a few services each). The members it files right are forced by margins of 58 minutes or more, except Pinnacle 1, where the two errors cancel on this route.

## Data provenance

Source: generated by the build's generator from the simulated process in generator/core.py, with nothing taken from an outside source: a cooperative's network, its faults by season, hour and weather, its households' calling, its crews and its dispatcher's switching, written out as each system would write them.
Behaves like the real thing: the network is laterals of 2 to 120 services tapped off three-phase main line, with unequal phase loading; faults follow the afternoon and the monsoon months and cluster on a few bad-weather days, the worst of which are declared major event days; households call on the clock they live by (almost never between midnight and five, most between 17:00 and 21:00), differ in readiness, and call less once the recorded message is up; restorations run longer at night; breaker lockouts are restored in steps. These match published outage-management behaviour (call-driven tickets, as-built customer counts, step restoration, IEEE 1366 major event days).
Genuine patterns: (1) the diurnal and seasonal fault clock, with a few days carrying many faults; (2) calling by clock hour, weekday against weekend, and by how many households are dark, so large outages are reported in minutes and single services in hours; (3) restoration times lognormal by device class and longer at night; (4) unequal phase shares, so the laterals behind a bank call together in three unequal groups; (5) station work once a year that moves a circuit onto its sister's breaker for some weeks; (6) fuse and transformer fault rates that rise with lateral size and differ by circuit.
Problems by process: the ledger counts every service behind an open device because the model holds no phase (the cooperative never field-verified phasing); it starts unmonitored tickets at the first call because nothing else knows; the breaker's ticket holds one end because the outage system closes a ticket once; redialled calls are logged twice by the outage line; the two systems key service locations differently; the dispatcher writes the switching log up after the event, out of order; callbacks and status inquiries share the call log; retired locations stay on the map; planned work and member-side trouble share the ticket numbering.
Breadth: twelve circuits, 26 recloser banks, 1,249 laterals, 8,198 transformers, 13,510 services, seven years of tickets (11,439 in core.py before the build adds major event days, planned work and member-side trouble) and more than 40,660 calls; choosing which tickets and which calls bear on which step is work, and two unused files look relevant.

## Template check

Chain signature: assembly-reconciliation, modeling, missingness-measurement, modeling, missingness-measurement, validation, synthesis
Question form: what (what circuits belong on the list), one paragraph, the three step results asked for as the columns behind the list
Nearest build: task33 by lesson (its first hard step dates an event from a report chance per passage; here the wait is the first of n households calling on a clock-hour rate fitted jointly with a deflection, and the second hard step, co-calling as the instrument for an unmapped partition, has no counterpart there); task13 by setting (lockouts and SCADA on a utility, where the event times were rebuilt from device clocks, a reflex here); task6 and task7 by gap and decision type, differentiated on the card. guard.py check: WARN only, no BLOCK; skeleton severity none against every card, the lineage and the client's tasks.
Deliverables: a CSV and a workbook, the house set (the conformed events file the reliability database loads, and the list with the figures behind it for the board); heart's repeat.deliverables names task34 (drawn the same day on another domain) and task31, which carry the same house set. Answered: the set is the house default, not a shape taken from either build, and the question form, decision and chain differ.

## Frontier check

Precedents: R3 (customers interrupted on bank lockouts) is lost as L56 (a recording effect seen and kept as a sensitivity, never fitted), L57 (a filter in place of a fitted model: the laterals that called) and L03 (a second log at another grain set aside); R5 (fuse and transformer customer-minutes) is lost as L53 (the selection named, the estimate declined), L57 (a morning cut-off in place of the fit) and L60 (one rate carried to every hour and size); R2, R4, R6 and R7 fall with them. R1 cites nothing and is graded Right.
Shallow path checks: the ledger's index passes every check a run brings to it: its counts agree with the connectivity model to the service, its breaker lockouts agree with SCADA to the second, and where SCADA times a trip the first call comes a median 1.99 minutes later, so the opened time looks like the start. The checks of another kind that refute it need a second file at another grain: the call log by lateral against the bank's count (a lateral of 12 services or more silent 3,813 times against 642 expected), and the first-report clock of small outages against the SCADA clock of faults (0.019 against 0.147 between 00:00 and 05:00).
Assumption made false: that an outage is reported as soon as it happens, which a run names when it uses the opened time ("first report taken as the start"). The world makes it false for every device nothing times: a single service is dark a mean of about five hours before its call (the forward mean wait is 315 minutes at one service and 57 at twelve), and the wait depends on the hour. The call log's later calls and the confirmed time test it. And that a device's downstream count is who it interrupted, false wherever the device is three single-phase units; the call log by lateral tests it.
Forcing: the line is 300 minutes. The golden family (27 rebuilds) spans Turkey Creek 2 323.2 to 338.4, Pinnacle 1 328.0 to 354.1, Cienega 1 253.4 to 270.4 and Cienega 2 255.5 to 264.4, so the nearest member is 23.2 from the line. Each fitted input moved by a fifth holds the list: the share left times 0.8 gives Turkey Creek 2 314.2 and times 1.2 Cienega 1 265.8; the calling rate times 0.8 gives Cienega 1 270.8 and times 1.2 Turkey Creek 2 309.5; the minutes to the phone 329.0 and 331.0; the stray rate and the unit prior 330.0. The shortcuts sit across the line on both sides: Cienega 1 401.3 and Turkey Creek 2 256.4 on the reflex route, Pinnacle 1 294.4 on the generous route, Cienega 1 306.2 with S2 over-corrected. Thin, and stated: Cienega 2 on the reflex route is 303.1; the generous route is wrong only through Pinnacle 1 at 294.4.
Noun swap: the nearest skeleton on file is task32 (driver similarity 0.07) and by lesson task33; with task33's nouns swapped in, the decision form (a set over a threshold) and one lesson (a recording algorithm inverted) carry across, while the mechanisms, the detection (units that move together, record time against event time), the moves (a latent class fit, a joint fit of two recording effects, membership rebuilt from an operations log) and the file roles do not; skeleton.py check reads severity none.
Closed strategies: the list turns on two lessons, neither on the closed page. S1 is a latent structure estimated from co-reporting; the nearest card is "some groups are recorded far less completely than others", whose fix already used is a gross-up by a completeness share from an independent source. Here no completeness share exists, the gross-up of the callers is priced as a rival and rejected (0.447 of like pairs differ; it lands 3 of 12 figures), and what is estimated beyond it is a partition of the laterals into phase classes and an out-set for each lockout. S2 is a recording algorithm inverted; the nearest card is "the outcome runs on a different clock", whose fix is re-dating the outcome onto its own clock by a known lag. Here the lag is not known or constant: it is the first of n waiting times under a clock-hour rate that has to be fitted from the same tickets' later calls jointly with the share left after confirmation, and each start is a posterior over the hours before the call; the constant lags a card's fix would give (the SCADA two minutes, the outage's own gaps, a clockless rate) are priced and land 0 of 12 figures. The calibrated-source card is kept only as a wrong route: the rate read where SCADA timed the trip files eleven circuits. No closed lesson is kept as a supporting step that the call needs.
Run routes: all four are in core.py's `ROUTES` with twelve further settings. Generous (a unit in three for every lockout, one rate for every later call): Ash Creek 1, Mesquite Flat 2 and Turkey Creek 2, Pinnacle 1 under the line at 294.4, earns 30. Calibrated (the calling rate read where SCADA timed the trip, with the ledger's count or with customers out from call volume calibrated on the fuse outages): eleven circuits, or seven with the call-volume count, over the line on Ash Creek 2 and Cienega 2, earns 30. Hedge (both effects noticed and kept as sensitivities, the ledger central): the ledger's five, Cienega 1 over and Turkey Creek 2 under, earns 30. Cut-off (the laterals that called; a morning call dated from the evening before, at eight cuts): six circuits at the main setting, earns 30. Misses fall on both sides of the line. Mixed routes outside the four are printed as the rival matrix: 24 of 124 crude pairs file the golden's four and earn 45.
Validation handles: outage ledger against S1's parameter (the customers out): no, it holds only the model's count; against S2's (the wait before the first call): no, it holds the first call. Member call log: the evidence both fits are built from, never a score for either (S1 needs the partition fitted across lockouts; S2 needs the rate fitted and inverted). SCADA breaker events: nothing for S1 (status only, no phase currents); for S2 it times the breaker lockouts, the referee slice, and the calibrated route on it files eleven circuits (the message goes up inside 2.5 minutes of a timed trip, so the rate read there is the deflected one). Switching log: none for either (it records breaker and tie operations, never which bank unit a crew reclosed). Connectivity model and customer file: no phase, no meter events. Device register: three units a bank and nothing on which. Major event day calendar, Policy 412, the outage procedure, the trim cycle, the weather and the pole inspection files: none. The fuse outages are a calibration slice for customers out against call volume; that route is priced (it lands 1 to 5 of step 2's 12 figures) and with the SCADA-read rate it files seven circuits.
Forward window: the call is forward facing (the 2027 list) on a window that has closed: the board's policy designates on the reporting year just ended, so the estimand is the year's own index and no later period. It is still not the record's own figure restated: the ledger's index for the same year files Cienega 1 at 401.3 and Turkey Creek 2 at 256.4 against the conformed 260.2 and 330.0, and what moves it is the recording process the call log measures, not a trend.

## Semantic fork table

| ID | Term or convention | Readings | Golden | Ruled out by |
|---|---|---|---|---|
| SF1 | Where an interruption's duration starts | the ticket's opened time; the loss of supply at the service | the loss of supply | Policy 412 section 3: "duration is measured from the loss of supply at the service to the restoration of that service" |
| SF2 | The customer | an account; a member; an active service | an active service | the prompt ("count customers as active services") and Policy 412 section 2 |
| SF3 | The denominator's date | the average over the year; the first day; the last day | active services normally fed from the circuit on 2026-09-30 | Policy 412 section 4; no service changes status in the archive, so every reading is the same count (same call) |
| SF4 | The circuit an interruption is charged to | the circuit of the device that opened; the circuit the service is normally fed from | the home circuit | Policy 412 section 3 and the prompt ("normally fed from the circuit") |
| SF5 | Which year a ticket belongs to | by the loss of supply; by the restoration; by the ticket's opened time | the opened time | Policy 412 section 5: "an interruption belongs to the reporting year in which its ticket was opened", its whole duration with it |
| SF6 | The major event day exclusion | by the day of the fault; by any overlap with a declared day; by the ticket's opened date | opened on a declared day | Policy 412 section 6: "an interruption is excluded when its outage ticket was opened on a declared major event day" (23 core tickets, 4 in the year, opened after midnight on one) |
| SF7 | Sustained | over one minute; over five minutes | over five minutes | Policy 412 section 1; every ticket in the pack lasts over ten minutes (a crew has to reach the device), so the readings agree (same call) |
| SF8 | When a service is restored on a breaker lockout | the ticket's restored time; the service's own section | each service's own restoration | Policy 412 section 3 ("of that service"); the switching log's performed times |
| SF9 | Customers interrupted | every service behind the device; the services that lost supply | the services that lost supply, summed over interruptions | Policy 412 section 2 |
| SF10 | Planned work and member-side trouble | counted; excluded | excluded | Policy 412 section 6 and the ledger's ticket class |
| SF11 | Over 300 | at or over; strictly over | strictly over | Policy 412 section 7; no circuit is within 20 minutes of the line on any rebuild (the nearest 279.6 and 323.1; same call) |
| SF12 | An outage report in the call log | every logged call; call type OUT | call type OUT, a service's first on the ticket | the outage procedure section 4 (call types) and the lookup of call types; redials counted or not: same call, asserted by the build |
| SF13 | Overlapping tickets on one service | merged; each counted | each ticket is one interruption | Policy 412 section 1 |
| SF14 | The clock | local daylight time; UTC; Mountain Standard Time | Mountain Standard Time on every system, the year round | the outage procedure section 2; Arizona keeps no daylight time |
| SF15 | A breaker lockout's start | the ticket's opened time; SCADA's trip | SCADA's trip, to which the ticket is opened | the outage procedure section 3; the two agree to the second (same call) |
| SF16 | A bank lockout's start in the SAIDI | the first call; the estimated loss of supply | the estimated loss of supply at the estimated customers out | Policy 412 section 3; Combine work, and the list is the same with the first call (same call, asserted by the build) |
| SF17 | Which tickets the fits use | the reporting year; the whole archive; the last five years | the whole archive outside declared days | same call: the last five years files the same four (Turkey Creek 2 332.2); with declared-day tickets included, same call, asserted by the build |
| SF18 | A lockout's customers interrupted | the most likely out-set; the expected value over out-sets | the expected value | same call (253.4 and 328.0 on the most likely out-set); the band carries both |
| SF19 | The faults' clock behind each start | flat; SCADA's operations by hour; smoothed over three hours | smoothed | same call (Turkey Creek 2 335.3 flat, 330.0 unsmoothed) |
| SF20 | The hours of the calling rate | hourly with 00:00 to 05:00 pooled; hour by hour; two-hour or three-hour blocks | hourly, the small hours pooled | same call hour by hour (329.5); the blocks are refused by the record (the 17:00 hour's later calls run 1.488 times a three-hour block's rate) |
| SF21 | The minutes a household takes to reach the phone | none; the median where SCADA timed the trip | 1.99 minutes | same call (Turkey Creek 2 324.8 with none) |
| SF22 | How far back a start may lie | 36 hours; 48 hours | 36 hours | same call (330.2 at 48) |
| SF23 | Each start read on its own first call, or the mean wait of its size | the posterior behind the call; the forward mean | the posterior | same call (329.1 forward); the band carries both |
| SF24 | Device classes | the ledger's device type codes | BKR a substation breaker, REC a line recloser bank, FUSE and XFMR a fuse and a transformer | the device register's type lookup |

## Pinning list

| Constant | Golden value | Home |
|---|---|---|
| The line | 300 minutes | Policy 412 section 7 (board_policy_412.pdf) |
| Sustained threshold and the reporting year | five minutes; 2025-10-01 to 2026-09-30 | Policy 412 sections 1 and 5 (board_policy_412.pdf) |
| Units in a recloser bank | three single-phase units, each locking out on its own phase | the device register (device_register.xlsx) and the outage procedure (.pdf) section 5 |
| Stray calls a service a lockout | 0.002 | the estimator family with its measured spread: 0.0016 measured on the fit, 0.001 and 0.005 in the battery, one list |
| Prior on the units a lockout opened | 0.8, 0.12, 0.08 at a weight of three lockouts, updated on the lockouts with ten calls or more | the estimator family with its measured spread: an even prior and a six-call rule are in the battery (Cienega 1 262.9), one list |
| Restarts and seed of the phase fit | 16 restarts, generator seed 22401 with 700 plus the circuit's index | stated in the workbook's method sheet (.xlsx); another seed is in the battery, same figures (spread 0.0 on the SAIDI) |
| Minutes to the phone | 1.99 | measured from the pack: SCADA trip to first call on the breaker lockouts (scada_breaker_events.csv, member_outage_calls_2019-10_2026-09.csv); Turkey Creek 2 324.8 with none against 330.0 with the median |
| The faults' clock | 755 breaker operations that reclosed and held, by hour, smoothed over three hours | measured from scada_breaker_events.csv; flat and unsmoothed in the battery, spread 330.0 to 335.3 |
| Share of the calling rate left after confirmation | 0.342 | fitted from the call log and the ledger's confirmed time (.csv); moved by a fifth, spread 314.2 to 330.0 on Turkey Creek 2 |
| Calling rate by clock hour | 0.010 to 0.493 calls an hour, weekday; its weekend twin | fitted from the call log (.csv); moved by a fifth, spread 309.5 on Turkey Creek 2 to 270.8 on Cienega 1 |
| Look-back and grid of the start | 36 hours, 5 minutes | the estimator family with its measured spread: 48 hours gives 330.2 |

Variant battery: 27 variants of the two modelled steps (ten rebuilds of step 2's conventions, eleven of step 3's that the record admits, and seven crosses), every one filing the same call, Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2; two further rebuilds (two-hour and three-hour blocks) are refused by the record and are not variants.

## Closure table

| Axis | Closure |
|---|---|
| 1 Population | sustained unplanned interruptions, ticket class per the ledger, on the twelve circuits (Policy 412 sections 1 and 6) |
| 2 Unit of account | the active service, charged to its home circuit (the prompt; Policy 412 section 2) |
| 3 Attribution window | a ticket belongs to the year it was opened in (section 5) |
| 4 As-of dating | active services and the normal feed as of 2026-09-30; no service changes status in the archive |
| 5 Version basis | a re-opened ticket is one interruption on its final restored time; the switching log on performed time, not entered time |
| 6 Denominator | active services normally fed from the circuit on 2026-09-30 (section 4) |
| 7 Weighting | none: customer-minutes are summed, never averaged across tickets |
| 8 Window length | the reporting year 2025-10-01 to 2026-09-30 for the index; the whole archive from 2019-10-01 for the fits (five years: same call) |
| 9 Boundary inclusivity | opened at or after 2025-10-01 00:00:00 and before 2026-10-01 00:00:00; strictly over 300; strictly over five minutes |
| 10 Rounding path | every sum on unrounded ticket values; customer-minutes and customers interrupted stated to the whole number, SAIDI to a tenth of a minute, in the answer blocks only |
| 11 Tie-break | none arises: no circuit within 20 minutes of the line on any rebuild; the phase fit keeps the highest-likelihood start, first found on a tie |
| 12 Maturity and censoring | every ticket of the year is closed in the extract; a household that never called is at risk until its restoration |
| 13 Order of operations | exclusions first (class, declared days, sustained), then each step on its own records, then the Combine |
| 14 Row order | no figure depends on row order; the files are sorted by time on load |
| 15 Duplicate resolution | a service's first OUT call on a ticket is its report; later ones are redials (same call either way) |
| 16 Identity normalisation | service location numbers compared without the substation prefix; one lookup maps old device names |
| 17 Netting against gross | overlapping tickets are each counted (section 1); nothing is netted |
| 18 Dimensional units | minutes; customers; customer-minutes; every timestamp Mountain Standard Time to the second |
| 19 Code and status semantics | device type and ticket class and call type by their lookup tables; status ACTIVE is the customer |
| 20 Integerisation | a lockout's customers interrupted is an expected value and stays fractional until the circuit's sum |
| 21 Clause scope | Policy 412 governs the index and the list; the outage procedure describes how the systems write their fields and defines nothing in the index |
| 22 Forward window contents | none: the list for 2027 is designated on the closed reporting year, and no later period enters |

## Literal reader

Policy 412 executed word for word gives the golden's quantities and no method. "Customers interrupted is the number of services that lost supply, summed over interruptions": step 2's figure, which the ledger's customers affected is not (the procedure says that field is every active service downstream of the device on the connectivity model). "Duration is measured from the loss of supply at the service to the restoration of that service": step 3's start and step 1's section-by-section ends, which the ledger's opened and restored times are not (the procedure says a ticket for a device without telemetry is opened by the first member call, and a ticket is closed once). "Charged to the circuit the service is normally fed from": step 1's home circuit. "Excluded when its outage ticket was opened on a declared major event day": the 23 after-midnight tickets are out. "Listed when over 300 minutes": the four. The prompt executed word for word asks for the list and, per circuit, customer-minutes from substation breaker lockouts, customers interrupted by line recloser lockouts and customer-minutes from fuse and transformer outages, each defined by the policy it names; a reader who takes the ledger's fields for those quantities has departed from the policy's sentences, not followed the prompt's.

## Prompt contract

A voice rewrite keeps: the question (what circuits go on the 2027 worst-performing-circuit list), the rule in the decision's words (SAIDI for the reporting year October 2025 through September 2026, outside declared major event days, over 300 minutes, under the board's reliability policy), the unit (customers are active services normally fed from the circuit), the demand for a firm list, the three step results by circuit (customer-minutes from substation breaker lockouts, customers interrupted by line recloser lockouts, customer-minutes from fuse and transformer outages), and the two deliverables by type (a spreadsheet that leads with the list, a CSV of the conformed outage events for the year). It never adds: a method, the words phase, unit, first call, delay, estimate or model, a file name, who is asking, a rounding rule, a count of circuits or tickets, each circuit's SAIDI as an asked result (Combine work), or any warning that the outage system's figures need correcting.

## Build brief

The architect's hand-over to the build, written for a reader with none of the design's context. The build executes it and changes none of it; a gate that cannot pass inside it goes back to the architect. `generator/core.py` is the world: the build's generator imports it and writes files from its arrays. The files of architecture 2 still in `generator/` (analysis.py, build.py, checks.py, cut.py, deliver.py, docs.py, effort.json, figures.json and the rest), with `target/`, `golden/`, both zips, `submission.md`, `metadata.json` and the leak and determinism reports, belong to the withdrawn gas world and are replaced; `precut.py` fails on the old `generator/effort.json` and `generator/checks.py` until they are removed.

World: Dos Cabezas Electric Cooperative, a member-owned rural distributor in the ranch and canyon country of southeastern Arizona: six substations (Ash Creek, Cienega, Mesquite Flat, Pinnacle, Sand Tank, Turkey Creek), two 12.47 kV circuits each (named "Ash Creek 1" and so on), 13,510 services, an archive from 2019-10-01 to 2026-09-30 and the reporting year 2025-10-01 to 2026-09-30. Every system keeps Mountain Standard Time the year round, to the second. The systems and what each writes: (a) the outage ledger: one ticket an interruption; a breaker lockout's ticket is opened at the SCADA trip, every other ticket at the first member call; a confirmed time (when the dispatcher or crew confirms the open device, after which the outage line plays the known-outage message to callers behind it, who may still leave a report); a restored time (the last service back); customers affected (every active service downstream of the device on the connectivity model); the device that opened (as found by the crew) and its type code (BKR, REC, FUSE, XFMR); the device's circuit; a ticket class (unplanned, planned, member-side); (b) the outage line's call log: every connected call with its time, the service location, a call type (OUT an outage report, CB a callback, ST a status inquiry) and the ticket it was grouped into; (c) SCADA at the six substations: breaker status events only (trip, reclose and hold, lockout, manual open and close), no analog values and nothing below the substation; (d) the dispatcher's switching log: station-work transfers of a circuit onto its sister's breaker and back, and every isolation and restoration step of a breaker lockout, each with the time it was performed and the time it was entered; (e) the connectivity model: service location to transformer to lateral (its tap fuse) to line section to circuit as normally fed, with no phase anywhere below the substation; (f) the customer file: service location, status, rate class, account; (g) the device register: breakers, recloser banks (each three single-phase hydraulic units, each sensing and locking out on its own phase, no telemetry) with the line section each heads, fuses, transformers, tie switches; (h) the declared major event day calendar; (i) Board Policy 412 and the outage ticket procedure. The process core.py simulates: faults by season, hour and the day's weather; a fault between the breaker and the first bank locks the breaker out (the sister circuit, if riding the breaker for station work, is back in 20 to 45 minutes, the sections beyond the first bank in 45 to 80 through a field tie four times in five, the rest after the repair); a fault behind a bank locks out one unit (0.88), two (0.08) or three (0.04); a fault on a lateral or a transformer blows that fuse; each household behind an open device calls once at a rate that follows the clock, its own readiness and, after the confirmation, 0.35 of that; about one bank lockout in two draws a stray call from a service that was not out.
Frozen: seed 22401 and every array of core.py (the network, the transfers, the faults, the calls, the crew times, the stray calls); the line (300), the five-minute and reporting-year rules; the 11,416 tickets in the index and the fits (40 breaker, 408 bank, 10,968 fuse and transformer; 8, 62 and 1,489 in the reporting year) and the 23 core tickets opened on a declared day, which ship as opened on declared days and stay out; the golden estimators exactly as coded (`fit_phases` with stray rate 0.002, 16 restarts, the stated seed, prior 0.8, 0.12, 0.08 updated on lockouts with ten calls or more, the expected out-set; `b_model` with hourly bins, 00:00 to 05:00 pooled, weekday and weekend apart, the rate and the share left fitted jointly, the SCADA fault clock smoothed over three hours, 36 hours back on a 5-minute grid, the minutes to the phone measured on the SCADA-timed trips; `lag_posterior`; `saidi`); the 29 graded figures and their bands from `build_spec()` (5 breaker, 12 banks, 12 fuses) and the list; the 27-variant battery, the rivals, the routes and the record tests of `imposed()`. The generator draws nothing that changes these: timestamps written to the second are the only permitted difference, and `checks.py` asserts every graded figure recomputed from the cut pack is within 0.5 per cent of core.py's and inside its band, the list identical, each of the 27 rebuilds filing the same four, and `python3 generator/core.py` printing `CORE PASS level 4` and `AUDIT PASS`.
Files: at least ten usable files in two or more categories, listed below with what each must and must not carry. No data dictionary, field notes, readme or manifest: every pin lives in a column named for its grain, unit or clock, in a lookup table that maps codes, or in the two governing documents.

- The outage ledger, a CSV of the whole archive (the 11,439 core tickets plus the tickets the build adds), one of the two large files. Carries the fields in (a). Customers affected is the model's downstream count: the as-built circuit count for a breaker ticket (core.py's `NCUST` of the breaker's circuit), `n_model` for a bank ticket, `n_out` for a fuse or transformer ticket. Opened is `created`, confirmed is `conf`, restored is `restored`. Must not carry a time of loss of supply, an estimated start, the customers actually out, a phase, a unit count, or any remark on when a member says the power went off. Mess its process leaves: tickets re-opened and closed again after a callback (the final restored time is the interruption's), device names in an older style on early tickets with one lookup mapping them.
- The member call log, a CSV, the 20,000-row file (card name `member_outage_calls_2019-10_2026-09.csv`): core.py's 40,660 calls as call type OUT, each with its service location and ticket, plus redials (a second OUT from the same service on the same ticket inside a few minutes, under 3 per cent of calls), CB and ST rows, and the calls of added tickets. Service location numbers appear with and without the substation prefix. Must not carry what the caller said, a reported time off, or any flag of whether the service was out.
- SCADA breaker events, a CSV: the 755 operations that reclosed and held (core.py's `MOMENT`), the lockouts (every breaker ticket's trip to the second), and the manual operations of station work. Status only. Must not carry phase currents, load, fault current, targets or any point below the substation.
- The switching log, a workbook: for every station transfer the open and close steps with performed times (core.py's `TIED`), and for every breaker lockout each step with its performed time and the section it restored (`t1`, `t_tie` where the tie was made, `t_all`). Entered out of order with an entered time beside the performed time. Must not carry any operation on a recloser unit, fuse or transformer (crews do not log those to the dispatcher), which is what keeps it silent on which unit opened.
- The connectivity model, a CSV: one row a service location with its transformer, lateral, line section and normal circuit, plus retired locations still on the map. The line section is the zone core.py holds (`LAT_Z`: 0 is between the breaker and the first bank). No phase column, and no field from which phase can be read (no pole-top unit ids, no transformer phase designation, no conductor position).
- The customer file, a CSV: service location, status (ACTIVE for all 13,510 core services through the whole archive; RETIRED and PENDING rows added as texture, none active on any date in the archive), rate class, account number (several services may share an account, which is why the prompt states the unit). No service changes status between 2019-10-01 and 2026-09-30.
- The device register, a workbook: every breaker, recloser bank (with "three single-phase units" and the line section it heads), tap fuse, transformer and tie switch, with the device type lookup. Nothing on which unit or phase serves which lateral.
- The major event day calendar, a CSV or sheet: the declared days (core.py's `STORM`), each with its board declaration reference. No threshold arithmetic to redo.
- Board Policy 412 (worst-performing circuits), a word-processor PDF: the definitions quoted in the fork table, by section: sustained over five minutes (1); each ticket one interruption (1); the customer and customers interrupted (2); duration from the loss of supply at the service to that service's restoration, charged to the circuit the service is normally fed from (3); the denominator as of the last day of the reporting year (4); the reporting year and membership by the ticket's opened time (5); the exclusions: planned work, member-side trouble, tickets opened on a declared major event day (6); listed when SAIDI is over 300 minutes (7). It states what the index is and never how any input is obtained.
- The outage ticket procedure, a word-processor PDF or DOCX: how the outage system writes each ledger field (2: one clock; 3: tickets for telemetered devices open at the SCADA trip, all others at the first member call; customers affected is every active service downstream on the connectivity model; 4: call types and grouping to the open ticket upstream of the service; 5: the model holds no phasing below the substation, a recloser bank is three single-phase units; 6: once the device is confirmed the outage line plays the known-outage message and members may still leave a report). Field descriptions only: no sentence on how to correct anything.
- Two or more unused files that look relevant and are never labelled as such: the vegetation trim cycle by line section, hourly weather at the two nearest airfields, pole inspection results. None enters any figure.
- Added tickets: declared major event days are empty in core.py, so the build fills them with tickets and calls from the same household calling process and the same phases (longer restorations allowed), every one opened on a declared day; planned-work and member-side tickets with their class. No added ticket is unplanned, sustained and opened on an undeclared day, and none lasts under ten minutes. `checks.py` asserts the index is exactly core.py's 11,416 tickets.

Never filed: a phase letter, phase map or phasing study; which unit of a bank opened, a unit count, an operation-counter reading, a fuse size by phase; phase currents or any feeder telemetry below the breaker status; meter last-gasp, power-up or interval events, or any nightly read; a time of loss of supply, "time off", "estimated start" or a member's statement of when the power failed; the words co-calling, cluster, latent, hazard, waiting time, first of n, posterior or deflection in any document; any sentence that the ledger's count overstates or its start is late; any SAIDI, SAIFI, CAIDI, customer-minute total or circuit ranking for any year; a prior year's worst-performing list; a file or sheet named for a correction, an adjustment or a trap.
Goldens: `outage_events_conformed_ry2026.csv`, one row per interruption, home circuit and restoration step for the year's 1,559 interruptions in the index (ticket, device class, home circuit, start as conformed, end, customers interrupted, customer-minutes, and the basis of the start and of the count: SCADA and switching log, or estimated), expected values unrounded to three decimals; and `circuit_reliability_ry2026.xlsx`, whose first sheet is the list with every circuit's SAIDI and the three asked figures, then the schedule by device class, the routes sheet (the ledger's basis beside the conformed one for every circuit, and the valid rebuilds with the figure each gives), the checks sheet (each fit against its own record: like pairs, whole phases, the first-report clock against the SCADA clock, the held-out year, the SCADA-timed small laterals) and one chart of SAIDI against the 300-minute line. Every figure comes from `figures.json`, emitted by the generator from the cut pack. The answer blocks state the 29 graded figures with core.py's bands, each step's figures as one result in two sentences (the listed circuits, then the others) so that a criterion is a sentence's figures together, which is how core.py prices them (a route landing 6 of a step's 12 figures earns none of that step); the SAIDI only in the Combine, and in the Alternative Answers box the six valid routes and the wrong approaches of `## Alternative paths`.
Free: file names beyond the two deliverables and the call log's card name; the people's roles; cause codes, crew names, substation addresses, rate classes; the Layer 1 texture inside the limits above; the distractors' content; the documents' layout and genre; whether an image (a one-line diagram of a substation) ships, provided it shows no phase and no bank unit; the workbook's styling. Not free: anything in Frozen, Files or Never filed.

For the build's own gates: `generator/effort.json` cites L56, L57 and L03 on R3 and L53, L57 and L60 on R5, carries each result's `step` (R1 step 1; R2, R3 step 2; R4, R5 step 3; R6 steps 2 and 3 as sub-steps; R7 the call) and a `forcing` block from core.py's forcing table; `generator/checks.py` asserts SF1 to SF24 by id.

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
- **The world is spent for the spec of 2026-12-07 (2026-12-08):** it carries one hard step, the unauthorized-use
  screen both architecture 2 runs lost (L47), and gas Schedule B holds no second step that stays hard once named.
  Part D lets a constructed factor be "one hard step, never two", so a second hard step has to be hard in plain
  sight (the estimator is the work), and neither balance world of this slot (the electric feeders of architecture
  1, the gas districts of architectures 2 and 3) has one the runs have not already made. The draw moves to another
  world in another subdomain of Energy Systems & Utilities, still Data Extraction & Conformation; no core is
  proved for it yet.
- 2026-12-08, architecture 4, at the screen: unit counts, phase letters or operation-counter readings on crew tickets
  as the record of which recloser unit opened. Any of them turns step 2 into a lookup and a sum (a catch by Part D),
  so none is filed and the switching log carries no bank operation.
- 2026-12-08, architecture 4: a completeness gross-up of the callers (each calling lateral over its chance of having
  called) as step 2's estimator. It is the closed completeness card's fix, and the record rejects it: 0.447 of like
  pairs of lockouts get figures more than 15 per cent apart, against 0.081 for the phase fit. Kept as a priced rival.
- 2026-12-08, architecture 4: seasonal and unattended services as a second population that never calls, told apart
  from billing. A second hidden per-unit factor of the kind architecture 2's runs lost (L47), and Part D counts a
  constructed factor as one hard step at most; every service is a household at home on the same clock.
- 2026-12-08, architecture 4: nightly meter polls or last-gasp messages as a second clock on when a lateral went
  dark. A validation handle on step 3 (stump-screen test 18); the cooperative reads meters monthly and ships none.
- 2026-12-08, architecture 4: town circuits with laterals of several hundred services. The first call comes inside
  minutes when hundreds are dark, so step 3 is worth nothing there and would sit only in the rural circuits; all
  twelve circuits are rural, with laterals of 2 to 120 services.
- 2026-12-08, architecture 4: a prior on the units opened fitted inside the phase fit by likelihood. Unstable on the
  circuits with few lockouts (it drifts toward every lockout opening all three); replaced by a counted prior on the
  lockouts with ten calls or more, with an even prior and a six-call rule in the battery.
- 2026-12-08, architecture 4: step restoration alone as step 1. Too thin to be demanding; the station-work transfers
  were added so the replay settles who the breaker fed as well as when each section came back.
- 2026-12-08, architecture 4: a transformer occupancy weight from billing (households away do not call). It needs a
  shipped billing file that then scores the calling rate, and its fix is a regression on a known covariate.
- 2026-12-08, architecture 4: the first-report clock share as the only forcing statistic. A run can match it by
  tuning one block; kept as a record test and joined by the held-out year's later calls (the falsification check)
  and the SCADA-timed small laterals (the referee).
- 2026-12-08, architecture 4: two-hour and three-hour blocks of the calling rate as battery variants. Refused by the
  record (the 17:00 hour's later calls run 1.488 times a three-hour block's rate, z 8.6; a two-hour block's 16:00
  hour 0.649, z minus 6.8), so they are not variants and set no band.
- 2026-12-08, architecture 4: an Arkansas setting. Daylight time forks the clock-hour calling rate against the
  systems' standard time; the world moved to southeastern Arizona, where every clock keeps Mountain Standard Time,
  with the figures unchanged.
- 2026-12-08, architecture 4: a top-k decision form (the three worst circuits). The calibrated route would land it,
  since over-correcting every circuit keeps the order; the board's 300-minute line stays, which repeats architecture
  2's set-over-threshold form (the guard reads severity none on the lineage: lessons, mechanisms, detection, moves
  and file roles are new).
- 2026-12-08, architecture 4: tickets whose first call came after midnight on a declared major event day (23, 4 in
  the reporting year) left in the index. A fork on the exclusion; Policy 412 now excludes by the ticket's opened
  date and core.py leaves them out of the index and every fit (Turkey Creek 2 330.0 from 334.0, the list unchanged).
- 2026-12-08, architecture 4: every circuit's SAIDI asked for in the prompt. It needs steps 2 and 3 together
  (Combine work), so it is shown in the workbook and the Combine and no longer asked as a result.
- 2026-12-08, architecture 4: the hard steps priced on the reflex route, the one-step fixes and the four run routes
  alone. The audit was widened with the middle rivals a run reaches once each mechanism is named: customers out from
  call volume over a calling share read on the fuse outages (four ways), the wait at the calling rate of the hour the
  call came (four caps), and the forward mean wait by size. The last stands on the record and joined the battery
  (step 3's bands widened on six circuits, the list unchanged). The others are rejected by the record and land 1 to
  6 of their step's 12 figures, and they are not catches by the audit's rule; but five of them file the golden's
  four alone and 24 of 124 crude pairs do, earning 45. The list is softer than the figures, and that is recorded
  here and in the Stump core's `Earns:` line and never dialled away.
