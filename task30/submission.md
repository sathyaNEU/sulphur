# task30: Corvane Lift Services, engineer hours by depot in 2026

## Tags

**Domain:** General Statistics & Data Science, Missing data, censoring & measurement error.
**Analytical objective:** Forecasting & Predictive Modeling.

## Final Recommendation

Wexbourne, Pennar and Stowick are short of their budgeted rosters in 2026: under the new visit schedule and the remote desk each needs more engineer hours than its budgeted engineers cover, while Harnsea, Colby Vale and Thirlmoss do not. This rejects the reading off the timesheet's booked hours per job and the technicians' close codes, which names Colby Vale short and leaves Pennar off.

## Supplementary Questions

### corvane_engineer_hours_2026.xlsx

First sheet: the call, then one row per depot with its budgeted engineers, roster cover, 2026 engineer hours, the gap to cover, short or not, the call-outs the desk will clear and the hours the planned visits will take, and the network's desk hours freed below; further sheets hold the 2026 build-up by depot, the fitted quantities and the checks.

1. Each depot's engineer hours in 2026, under the new visit schedule and the remote desk together:
   a. Harnsea: 48,812 (band 48,473 to 49,433).
   b. Colby Vale: 41,543 (band 40,958 to 41,830).
   c. Thirlmoss: 55,006 (band 54,686 to 55,357).
   d. Wexbourne: 38,669 (band 38,275 to 39,145).
   e. Pennar: 50,224 (band 49,849 to 50,625).
   f. Stowick: 55,920 (band 55,323 to 56,373).
2. The engineer hours the remote desk frees across the network in 2026: 19,855 (band 18,761 to 20,241).

### corvane_roster_call_2026.pptx

Three slides: the call first, with each depot's 2026 hours charted against its roster cover; then what the desk clears and what the planned visits take, by depot; then the readings that file a different call.

## Critical Components

1. In 2026 the remote desk will clear **1,043** call-outs at Wexbourne (band **976 to 1,088**) and **1,140** at Pennar (band **1,052 to 1,169**).
2. In 2026 the planned visits will take **39,093** engineer hours at Stowick (band **38,798 to 39,223**) and **26,910** at Colby Vale (band **26,739 to 27,072**).

## Step-by-Step

1. Linked the records. The timesheet's 432,701 lines come to 430,387 once the lines sent twice after a handheld resync are dropped (one line per job, engineer and date), one for each job in the job register; with the earlier depot codes mapped by the depot register they give 112,176 engineer-days and 297,404 site visits (one engineer at one site on one day). Each day's paid hours are the sum of its lines; its drive comes from the vehicle summary in whole minutes. Of the 128,059 call-outs, 85,667 are on gateway-connected lifts; each carries its close code, the parts the stores put on it (a van issue followed to the job it was moved to) and, where the gateway raised it, the fault event that raised it, read on the gateway's UTC clock against the ticket's local time.
2. Counted the controller faults. No record of the cause is right on its own: the close code reads controller shares of 0.14, 0.17, 0.12, 0.15, 0.43, 0.36 by depot and the event class 0.19, 0.17, 0.15, 0.20, 0.14, 0.15. The golden fits the three records together as latent classes by maximum likelihood: 4 classes, the gateway call-outs of 2023 to 2025 tabled by depot, each depot with its own class shares and its own close-code table, the parts and event tables shared across depots, a floor of 0.01 of a count added to every cell and 1,500 iterations of the EM algorithm. The controller class's share is 0.35, 0.30, 0.26, 0.40, 0.24, 0.27 for Harnsea, Colby Vale, Thirlmoss, Wexbourne, Pennar and Stowick. Three classes lose 4,587.6 in twice the log likelihood on 30 parameters; five gain 44.8 on 30, and both AIC and BIC prefer four (570,356 and 571,423 against 570,371 and 571,719), with the five-class fit filing the same call. Freeing the parts and event tables by depot gains 111.1 on 120 parameters, not significant; one close-code table for every depot loses 4,537.4. Adding the call-outs off the gateway with one cause mix for lifts on and off it loses 743.8 on 18 parameters, so the gateway call-outs are fitted alone.
3. The call-outs the desk clears: 85 per cent of the schedule's 2026 call-outs on gateway-connected lifts that are controller faults, 1,578, 966, 1,389, 1,043, 1,140, 949 for Harnsea, Colby Vale, Thirlmoss, Wexbourne, Pennar and Stowick. The close code read as the cause gives Wexbourne 382 and Pennar 2,079.
4. Measured what a site visit and a job take. The timesheet's line hours are each day's paid hours spread over its lines by standard times (or keyed by the engineer, which happens on 0.36 of the days that overran against 0.09 of the others), so travel and access sit inside every per-job figure. The golden fits, depot by depot and by ordinary least squares with no intercept, each engineer-day's paid hours less its drive from the vehicle summary on its site visits and its jobs by kind, then adds back the depot's drive per site visit (its drive hours over its site visits). Time per site visit: 0.94, 1.07, 0.86, 1.25, 1.01, 1.15 hours for Harnsea, Colby Vale, Thirlmoss, Wexbourne, Pennar and Stowick. Hours per job, fleet mean: call-out 1.78, door safety test 2.29, extended service 3.22, remedial repair 3.41, service visit 0.58, thorough examination attendance 1.80.
5. The hours the planned visits take: the schedule's planned site visits times the time per site visit plus its planned jobs times the hours per job, 31,197, 26,910, 34,202, 26,015, 33,373, 39,093 for Harnsea, Colby Vale, Thirlmoss, Wexbourne, Pennar and Stowick. The booked hours per job put Stowick at 37,980 and Colby Vale at 33,287.
6. Each depot's 2026 hours: the planned-visit hours plus the call-outs the desk leaves, each attended on a site visit of its own (time per site visit plus a call-out's hours). Roster cover is budgeted engineers at 1,760 net hours each: 56,320, 42,240, 63,360, 35,200, 49,280, 51,040 for Harnsea, Colby Vale, Thirlmoss, Wexbourne, Pennar and Stowick. Against it Wexbourne is 9.85 per cent over, Pennar 1.92 per cent over and Stowick 9.56 per cent over; Harnsea is 13.33 per cent under, Colby Vale 1.65 per cent under and Thirlmoss 13.19 per cent under. The hours the desk frees are the cleared call-outs at what a call-out takes, 19,855 across the network.
7. Checked the estimates against the depots' own records. The share of gateway call-outs where the parts issue and the event class name one cause and the close code another is 0.0596; the latent fit predicts 0.9948 of it and the close code read as the cause 0.394. The mean paid hours on the tenth of engineer-days with the most jobs per site visit are 6.36; the hours fit predicts 1.0000 of them and the booked hours per job 1.254. The rebuilds of the hours fit are held to each depot's paid hours: the admitted ones reproduce them within 3.7 standard errors, while half pooling to the fleet, the keyed days weighted for how days come to be keyed, and the same each depot alone are refused (6.1, 6.2, 6.6 standard errors), and the keyed days fitted with no weights overstate every depot's paid hours by 5.29 to 6.29 per cent. 89 rebuilds of the two fits are admitted, and every one files the same three depots.
8. Where the hurried reading goes wrong. Booked hours per job with the close code as the cause put Colby Vale 12.81 per cent over its line and Pennar 4.35 under, naming Colby Vale, Wexbourne and Stowick. Fitting the cause and keeping booked hours still names Colby Vale, Wexbourne, Pennar and Stowick (Colby Vale 10.23 over); fitting the hours and keeping the close code names Colby Vale, Wexbourne and Stowick (Pennar 3.32 under). Counting any controller sign as the cause with the hours fitted names Wexbourne and Stowick (Pennar 5.38 under).
9. No other conclusion survives: every admitted rebuild of the two fits files Wexbourne, Pennar and Stowick; each reading that drops either measurement files a different set and fails a check on the depots' own records.
