# task22: the 2027 worst-performing-circuit list

## Tags

**Domain:** Engineering and Physical Sciences, Energy Systems & Utilities, grid reliability & outage analysis (a rural cooperative's outage records conformed into SAIDI by circuit).
**Analytical objective:** Data Extraction & Conformation (ETL / Pipeline Build).

## Final Recommendation

Put Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2 on the 2027 worst-performing-circuit list, and leave Cienega 1 and Cienega 2 off. The outage ledger's own index would list both Cienega circuits and leave Turkey Creek 2 off, because it counts every service behind a line recloser bank where only the phases whose units locked out lost supply, and it starts each fuse and transformer outage at the first member call where the services had been dark well before anyone called.

## Supplementary Questions

### circuit_reliability_ry2026.xlsx
A first sheet with the list: every circuit's SAIDI against the 300-minute line, the four listed circuits marked, the three figures below beside each and a chart; then sheets by device class, on the ledger's basis, of the rebuilds and checks, and of the method.

1. Customer-minutes from substation breaker lockouts, October 2025 to September 2026, by home circuit (each figure inside its band):
   a. On the list: Ash Creek 1 448,754 (band 435,290 to 462,217) and Mesquite Flat 2 159,274 (band 154,495 to 164,053), with none on Pinnacle 1 or Turkey Creek 2.
   b. Off the list: Ash Creek 2 85,609 (band 83,040 to 88,178), Cienega 2 121,309 (band 117,669 to 124,949) and Sand Tank 2 83,648 (band 81,138 to 86,158), with none on Cienega 1, Mesquite Flat 1, Pinnacle 2, Sand Tank 1 or Turkey Creek 1.
2. Customers interrupted by line recloser lockouts, October 2025 to September 2026, by circuit (each figure inside its band):
   a. On the list: Ash Creek 1 457 (band 443 to 471), Mesquite Flat 2 1,100 (band 1,067 to 1,164), Pinnacle 1 2,402 (band 2,307 to 2,589) and Turkey Creek 2 260 (band 252 to 275).
   b. Off the list: Ash Creek 2 501 (band 485 to 517), Cienega 1 1,557 (band 1,460 to 1,817), Cienega 2 927 (band 898 to 974), Mesquite Flat 1 1,352 (band 1,311 to 1,393), Pinnacle 2 219 (band 212 to 325), Sand Tank 1 537 (band 520 to 554), Sand Tank 2 574 (band 557 to 592) and Turkey Creek 1 1,038 (band 1,006 to 1,069).
3. Customer-minutes from fuse and transformer outages, October 2025 to September 2026, by circuit (each figure inside its band):
   a. On the list: Ash Creek 1 187,287 (band 181,668 to 192,906), Mesquite Flat 2 125,802 (band 122,028 to 130,563), Pinnacle 1 127,010 (band 123,199 to 133,920) and Turkey Creek 2 227,468 (band 220,643 to 234,292).
   b. Off the list: Ash Creek 2 130,594 (band 125,898 to 134,512), Cienega 1 128,615 (band 124,756 to 132,474), Cienega 2 123,433 (band 119,729 to 129,464), Mesquite Flat 1 111,429 (band 108,086 to 118,558), Pinnacle 2 99,217 (band 96,240 to 102,194), Sand Tank 1 200,764 (band 194,740 to 206,787), Sand Tank 2 127,726 (band 123,894 to 131,558) and Turkey Creek 1 131,495 (band 127,420 to 135,441).

### outage_events_conformed_ry2026.csv
One row per interruption in the year's index (a breaker lockout one row per restoration step and home circuit), with the conformed start, end, customers interrupted and customer-minutes beside the ledger's opened time and count, and the basis of each.

## Step-by-Step

**Independent step 1: customer-minutes from substation breaker lockouts, by home circuit**
1. Built the index from `outage_tickets_2019-10_2026-09.csv`: unplanned (UNPL) tickets over 5 minutes on their last revision (101 re-opened), opened from 2025-10-01 to 2026-09-30 and not on a day in `med_declarations_2019-2026.csv`: 8 breaker (BKR), 62 recloser bank (REC) and 1,489 fuse and transformer (FUSE, XFMR) tickets.
2. The ledger puts a breaker ticket's whole as-built count on the breaker's circuit until its restored time: Ash Creek 1 677,343 customer-minutes and Ash Creek 2 none. Replayed each lockout from its trip in `scada_breaker_events.csv` on the performed (not entered) times of `dispatch_switching_log_2019-2026.xlsx`: each line section's services are out until the step that restored that section.
3. Charged every service to the circuit it is normally fed from on `connectivity_model_2026-09-30.csv` (Policy 412 section 3), so a circuit riding its sister's breaker for station work carries its own services' minutes, not the breaker's circuit.
4. Result: customer-minutes from substation breaker lockouts, October 2025 to September 2026: on the list, Ash Creek 1 448,754 (band 435,290 to 462,217) and Mesquite Flat 2 159,274 (band 154,495 to 164,053), with none on Pinnacle 1 or Turkey Creek 2; off the list, Ash Creek 2 85,609 (band 83,040 to 88,178), Cienega 2 121,309 (band 117,669 to 124,949) and Sand Tank 2 83,648 (band 81,138 to 86,158), with none on Cienega 1, Mesquite Flat 1, Pinnacle 2, Sand Tank 1 or Turkey Creek 1.

**Independent step 2: customers interrupted by line recloser lockouts**
1. The ledger's customers affected on a bank ticket is every active service behind the bank on the connectivity model (Cienega 1 4,009 and Pinnacle 1 4,579 in the year), but `device_register.xlsx` and `outage_ticket_procedure.pdf` section 5 make each bank three single-phase units that lock out on their own phase, and the model holds no phase.
2. Took each service's first OUT call on the archive's 408 bank tickets in `member_outage_calls_2019-10_2026-09.csv` (service locations compared without the substation prefix), by lateral. Every service out fails on that record: laterals of 12 services or more behind a locked-out bank made no call 3,813 times where all-out predicts 642.3.
3. Fitted, circuit by circuit, each lateral's phase class and each lockout's out-set (the units that opened) from who called together: a lateral's calls Poisson in its services at the lockout's own rate when out, stray calls at 0.002 a service when not; a prior of 0.8, 0.12 and 0.08 on one, two and three units, updated on the lockouts with 10 calls or more; 16 restarts, seed 22401 with stream 700 plus the circuit's place in alphabetical order from 0.
4. A lockout's customers interrupted is its expected services out over the out-sets (most likely: one unit 357, two 28, three 23). Held to its own record: 0.081 of 347 like pairs (same bank, four calling laterals or more, overlapping by 0.6 or more) differ by over 15 per cent (limit 0.20); a flat third of the bank's count leaves 0.662 of lockouts on no whole number of phases and 0.250 below the laterals that called twice.
5. Result: customers interrupted by line recloser lockouts, October 2025 to September 2026: on the list, Ash Creek 1 457 (band 443 to 471), Mesquite Flat 2 1,100 (band 1,067 to 1,164), Pinnacle 1 2,402 (band 2,307 to 2,589) and Turkey Creek 2 260 (band 252 to 275); off the list, Ash Creek 2 501 (band 485 to 517), Cienega 1 1,557 (band 1,460 to 1,817), Cienega 2 927 (band 898 to 974), Mesquite Flat 1 1,352 (band 1,311 to 1,393), Pinnacle 2 219 (band 212 to 325), Sand Tank 1 537 (band 520 to 554), Sand Tank 2 574 (band 557 to 592) and Turkey Creek 1 1,038 (band 1,006 to 1,069).

**Independent step 3: customer-minutes from fuse and transformer outages, from the loss of supply**
1. The ledger opens a fuse or transformer ticket at the first member call (`outage_ticket_procedure.pdf` section 3), so its customer-minutes run 0.55 to 0.66 of the conformed figure by circuit (Turkey Creek 2 125,408 against 227,468). Where SCADA times a trip the first call follows in a median 1.99 minutes, yet first reports of one to three services fall 0.019 from 00:00 to 05:00 where the faults SCADA timed fall 0.147.
2. Fitted one dark household's calling rate by clock hour (00:00 to 05:00 pooled, weekdays and weekends apart) jointly with the share of it left after the confirmed time, on the later calls of the archive's 10,968 fuse and transformer tickets, each household but the first caller at risk from the opened time until it calls or is restored: on weekdays 0.010 calls an hour from 00:00 to 05:00, 0.443 at 07:00, 0.482 to 0.493 from 17:00 to 21:00; 0.342 of the rate left after confirmation.
3. Dated each of the year's 1,489 outages at the posterior mean of its loss of supply behind its first call: the faults' hourly clock from the 755 operations in `scada_breaker_events.csv` that reclosed and held (smoothed over 3 hours), times the chance that none of the households behind the device called sooner, on a 5-minute grid back 36 hours, with 1.99 minutes to reach the phone.
4. Held to its own record: first reports of one to three services (6,385 outages) predicted 0.014 from 00:00 to 05:00 against 0.019 observed; the year's later calls over a fit on the six years before, 1.0115; of small laterals (3 to 10 services) dark 90 minutes or more after a SCADA-timed trip, the share that had called by then, 0.543 predicted against 0.560 (1,238 laterals). The outage's own gaps between calls as the wait put 0.023 of starts from 00:00 to 05:00 against the faults' 0.147.
5. Result: customer-minutes from fuse and transformer outages, October 2025 to September 2026: on the list, Ash Creek 1 187,287 (band 181,668 to 192,906), Mesquite Flat 2 125,802 (band 122,028 to 130,563), Pinnacle 1 127,010 (band 123,199 to 133,920) and Turkey Creek 2 227,468 (band 220,643 to 234,292); off the list, Ash Creek 2 130,594 (band 125,898 to 134,512), Cienega 1 128,615 (band 124,756 to 132,474), Cienega 2 123,433 (band 119,729 to 129,464), Mesquite Flat 1 111,429 (band 108,086 to 118,558), Pinnacle 2 99,217 (band 96,240 to 102,194), Sand Tank 1 200,764 (band 194,740 to 206,787), Sand Tank 2 127,726 (band 123,894 to 131,558) and Turkey Creek 1 131,495 (band 127,420 to 135,441).

**Combine**
1. A circuit's SAIDI adds its breaker customer-minutes, each bank lockout's customers interrupted times its minutes from a start dated by the fitted calling at that many households, and its fuse and transformer customer-minutes, over its active services on 2026-09-30 (13,510 in all; Policy 412 section 4): Ash Creek 1 469.1, Mesquite Flat 2 460.6, Pinnacle 1 336.8 and Turkey Creek 2 330.0 over 300; Cienega 1 260.2, Cienega 2 258.7, Ash Creek 2 241.3, Sand Tank 2 240.1, Sand Tank 1 196.7, Turkey Creek 1 192.1, Mesquite Flat 1 171.9 and Pinnacle 2 118.0; the system 271.8.
2. Each step left out, the ledger's figure in its place: step 1 alone, the same four (Ash Creek 1 625.7, Cienega 2 295.7), its five figures lost; step 2 alone, seven (Cienega 1 465.6, Cienega 2 346.7, Turkey Creek 1 330.6); step 3 alone, two (Turkey Creek 2 191.4, Pinnacle 1 284.3); steps 1 and 2, eight (Sand Tank 2 307.3); steps 1 and 3, two; steps 2 and 3, the ledger's five (Cienega 1 401.3, Turkey Creek 2 256.4); all three, the same five (Cienega 2 340.1, Ash Creek 1 633.7).
3. The conformed figures and the 26 rebuilds the record admits all file the four, the nearest listed circuit at 323.1 and the nearest unlisted at 279.6; each fitted input moved by a fifth holds the list (Turkey Creek 2 309.5 with the calling rate up a fifth, 314.2 with the share left down a fifth).
4. No other list survives: the ledger's index and the one-step fixes fail the checks in the steps, and two cruder routes that land the four on figures outside their bands fail them too: customers out from call volume over a calling share (Cienega 1 237.9; like pairs differ at 0.781) and the wait at the calling rate of the hour the call came (Turkey Creek 2 307.2; starts from 05:00 to 08:00 at 0.226 against the faults' 0.098).

## Alternative Answers / Paths

Valid routes (each files Ash Creek 1, Mesquite Flat 2, Pinnacle 1 and Turkey Creek 2, every step figure inside its band)
1. Customers interrupted on each lockout's most likely out-set in place of the expected one: Cienega 1 1,461 and Pinnacle 1 2,308 (SAIDI 253.4 and 328.0).
2. Stray calls at 0.001 or 0.005 a service, or an even prior on the units opened: Cienega 1 SAIDI 259.7, 277.6 and 262.9; Pinnacle 1 335.6, 353.3 and 338.7.
3. Whether a lateral called at all, not how often: Cienega 2 SAIDI 262.8, Mesquite Flat 2 464.7.
4. The calling rate fitted on the minutes before confirmation first and the share left after it: Turkey Creek 2 SAIDI 338.3, Ash Creek 1 473.1.
5. Weekdays and weekends together, the faults flat on the clock, or the small hours hour by hour: Turkey Creek 2 SAIDI 323.1, 335.2 and 329.5.
6. Each outage given the mean wait of an outage of its size, forward from the faults SCADA timed, in place of the wait behind its own first call: Turkey Creek 2 SAIDI 329.1, Cienega 1 270.4, Pinnacle 1 349.2; six of the twelve fuse and transformer figures move 3 per cent or more (up to 6.4), all inside their bands.

Tempting wrong approaches
1. The outage ledger's counts and starts, the index as the outage system reports it (with or without the switching log replayed): Cienega 1 SAIDI 401.3, Cienega 2 303.1, Turkey Creek 2 256.4, filing Ash Creek 1, Cienega 1, Cienega 2, Mesquite Flat 2 and Pinnacle 1. Ruled out by Policy 412, quoted: customers interrupted is "the number of services that lost supply" and duration is "measured from the loss of supply at the service"; and by two data checks: laterals of 12 services or more made no call 3,813 times where all-out predicts 642.3, and 0.019 of first reports of one to three services fall from 00:00 to 05:00 against the faults' 0.147.
2. One multiplication for each effect: a third of the bank's count (Pinnacle 1 SAIDI 255.9, filing Ash Creek 1, Mesquite Flat 2 and Turkey Creek 2) or the outage's own gaps between calls as the wait (Turkey Creek 2 216.7, filing Ash Creek 1, Mesquite Flat 2 and Pinnacle 1). Ruled out by data checks: the third leaves 0.662 of lockouts on no whole number of phases and 0.250 below the laterals that called twice, and the gaps put 0.023 of starts from 00:00 to 05:00 against the faults' 0.147.
