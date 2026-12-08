"""submission.md from figures.json: the tags and the four answer blocks of the form of 2026-12-07, every figure
emitted from the generator's own results on the cut pack.

    python3 task33/generator/writeup.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
TASK = os.path.dirname(HERE)
WB = "aton_availability_2027-28_by_district.xlsx"
DECK = "lantern_retrofit_decision.pptx"
LET = "abcdefghi"


def n0(x):
    return format(x, ",.0f")


def n1(x):
    return format(x, ",.1f")


def band(b, f):
    return "%s to %s" % (f(b[0]), f(b[1]))


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    S, D, A = F["steps"], F["districts"], F["assembly"]
    f1, f2, cv = F["step 1 fit"], F["step 2 fit"], F["conventions"]
    raw = F["routes"]["S1+S2"]["figures"]
    maker = F["routes"]["one_fact_S2"]
    t1, t2 = F["tests"]["S1"], F["tests"]["S2"]
    fal = F["falsification"]
    vr = F["valid routes"]
    L = []
    w = L.append
    w("# task33: the lantern retrofit")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** Physical & Environmental Sciences, Reliability & life data analysis (aids to navigation availability).")
    w("**Analytical objective:** Data Quality, Monitoring & Alerting.")
    w("")
    w("## Final Recommendation")
    w("")
    w("Put the 2027-28 lantern retrofit in %s. Harbour Entrance and Main Channel, which lead the authority's monthly "
      "availability return, are not the two furthest short: the return counts an unmonitored light dark only from its "
      "report or round find and counts every lantern night logged LIT as available, so it misses most of the dark hours "
      "in the districts with thin traffic and battery-save lanterns." % F["call"])
    w("")
    w("## Supplementary Questions")
    w("")
    w("### %s" % WB)
    w("A first sheet with the call and the nine districts ranked on expected unavailability over target with each "
      "step's figures and a bar chart, then one sheet per step with its figures and bands by district, and a sheet of "
      "rebuilds and shortcuts.")
    w("")
    w("1. Expected outages on unmonitored lights in 2027-28 by district (at least 7 of the 9 districts inside their "
      "bands), with the authority-wide outage rate per lit year:")
    for i, n in enumerate(D):
        w("   %s. %s %s outages (band %s)." % (LET[i], n, n1(S["cnt"][n]["golden"]), band(S["cnt"][n]["band"], n1)))
    w("   j. Fixed beacon %.3f outages per lit year (band %s); floating buoy %.3f (band %s)." % (
        F["rates"]["beacon"]["golden"], band(F["rates"]["beacon"]["band"], lambda x: "%.3f" % x),
        F["rates"]["buoy"]["golden"], band(F["rates"]["buoy"]["band"], lambda x: "%.3f" % x)))
    w("2. Average hours of darkness an unmonitored outage beginning in 2027-28 leaves its light dark, and hours the "
      "district's unmonitored lights were dark from October 2026 to September 2027 (at least 7 of the 9 districts "
      "inside their bands, each figure):")
    for i, n in enumerate(D):
        w("   %s. %s %s hours an outage (band %s); %s hours in the year just ended (band %s)." % (
            LET[i], n, n1(S["mdt"][n]["golden"]), band(S["mdt"][n]["band"], n1), n0(S["win"][n]["golden"]),
            band(S["win"][n]["band"], n0)))
    w("3. Hours the district's monitored lanterns will be unavailable in 2027-28, and were unavailable from October "
      "2026 to September 2027 (at least 7 of the 9 districts inside their bands, each figure):")
    for i, n in enumerate(D):
        w("   %s. %s %s hours in 2027-28 (band %s); %s hours in the year just ended (band %s)." % (
            LET[i], n, n0(S["mon"][n]["golden"]), band(S["mon"][n]["band"], n0), n0(S["monw"][n]["golden"]),
            band(S["monw"][n]["band"], n0)))
    w("")
    w("### %s" % DECK)
    w("Four slides: the call and what it rejects with the nine districts' expected unavailability over target first, "
      "then one slide on each step's figures.")
    w("")
    w("## Step-by-Step")
    w("")
    na, ep = "North Arm", "East Passage"
    w("**Independent step 1: hours an unmonitored outage leaves its light dark**")
    w("1. Assembled the unmonitored record: `fault_reports.csv` holds %s tickets; with the district prefix stripped "
      "from the VTS desk's aid numbers and the depot's next-morning copy dropped (%s), one outage per aid and repair "
      "date leaves %s (%s reported, %s found at a round). With the %s visits in `inspection_rounds.csv` they cut each "
      "light's record into %s spells between known-good points." % (
          n0(A["fault tickets"]), n0(A["second desk copies"]), n0(F["outages logged"]), n0(F["outages reported"]),
          n0(F["outages found"]), n0(A["round visits"]), n0(F["spells"])))
    w("2. The hurried read dates each outage from its report or find, as `availability_returns_2019-2027.xlsx` does: "
      "%s %s hours an outage and %s hours dark in the year just ended. The rounds refute it: lights were found unlit on "
      "%s visits after nights of logged passages with no report." % (
          na, n1(raw["mdt"][na]), n0(raw["win"][na]), n0(A["visits found unlit"])))
    w("3. Fitted jointly on those spells, against the nightly counts in `ais_passages_nightly.csv`, the outage rate "
      "by structure with a winter term and a report chance per passage: %.4f per general passage and %.4f per pilot "
      "passage. One pooled chance is refused (likelihood ratio %.2f), no winter term too (%.2f)." % (
          f1["report chance per general passage"], f1["report chance per pilot passage"],
          t1["one report chance for pilots and other traffic (pooled)"], t1["no winter excess (pooled)"]))
    w("4. For 2027-28: each outage stays dark until a passage reports it on last season's traffic night for night, "
      "or a visit in `inspection_plan_2027-28.xlsx` finds it, then the district's mean repair wait (%s %.2f days) or a "
      "repair on the spot (%.3f of finds), in `harbour_almanac_2019-2029.csv` hours. Last season's traffic is tested "
      "against the other windows district by district: a district's mean general passages a night over the last 365 "
      "nights less its mean over each earlier 365 nights the window reaches, over the difference's standard error "
      "(each side's variance over its nights). The largest across districts and years refuses a window above %.2f: "
      "the 24, 36 and 96-month windows give %.2f, %.2f and %.2f, and the 6-month window (the last %d nights against "
      "the %d before) %.2f. The same test on the reported outages' repair waits, the last %s years against the years "
      "before, gives %.2f, and a two-proportion test on the share of finds repaired on the spot gives %.2f against "
      "%.2f: neither is refused, so the whole record's wait and share stand and the last three years' are rebuilds "
      "inside the bands. For the year just ended, each logged outage is spread back over the "
      "nights since its last known-good point by the same chances, and spells still open on 30 September 2027 are "
      "added." % (
          na, F["repair waits"][na], F["repaired on the spot share"], cv["window test limit"],
          t1["traffic from the last 24 months"], t1["traffic from the last 36 months"],
          t1["traffic from the last 96 months"], cv["six-month window nights"][0], cv["six-month window nights"][1],
          t1["traffic from the last 6 months"], {3: "three"}[cv["recent years tested"]], t1["repair waits from the last 3 years"],
          t1["repaired-on-the-spot share from the last 3 years"], cv["share test limit"]))
    w("5. Result: hours dark per outage beginning in 2027-28, %s; hours dark from October 2026 to September 2027, %s." % (
        "; ".join("%s %s (band %s)" % (n, n1(S["mdt"][n]["golden"]), band(S["mdt"][n]["band"], n1)) for n in D),
        "; ".join("%s %s (band %s)" % (n, n0(S["win"][n]["golden"]), band(S["win"][n]["band"], n0)) for n in D)))
    w("")
    w("**Independent step 2: hours the monitored lanterns are unavailable**")
    un = F["repair"]["unseen lanterns"]
    assert un["combine"]["call"] == F["call"] and un["inside"]["monw"] == 9
    lit1 = [r for r in F["repair"]["LIT-only pair lanterns"] if r["district"] == ep]
    assert len(lit1) == 1, lit1
    lit1 = lit1[0]
    w("1. Read `lantern_telemetry.sqlite` (%s lantern-nights): the %s lanterns on the firmware batch of March 2023 write "
      "dusk volts in the dawn column on %s nights, put back; %s nights read LIT. `lantern_faults.csv` holds %s lamp and controller "
      "faults and %s low-voltage disconnects. The hurried read counts every LIT night available: %s %s hours in 2027-28 "
      "and %s in the year just ended. But the SL-40 datasheet runs the lamp at %d per cent in battery-save, under its "
      "nominal range, and MS-04 counts any hour short of the nominal range as unavailable." % (
          n0(A["telemetry nights"]), A["lanterns on firmware 3.2.0"], n0(A["telemetry nights on firmware 3.2.0"]),
          n0(A["telemetry nights logged LIT"]), n0(A["lamp and controller faults"]), n0(A["low-voltage disconnects"]),
          ep, n0(raw["mon"][ep]), n0(raw["monw"][ep]), cv["battery-save intensity per cent"]))
    w("2. Capacity: fitted each lantern's capacity as an exponential fade in age, by least squares on the overnight "
      "drop of its full-intensity nights (dusk %.2f V or over, dawn %.2f V or over), the drop being %.2f V times the "
      "night's full-intensity draw (the lamp plus %.2f Ah per 12 hours for the controller and AIS) over the capacity. "
      "A straight line in age is refused (likelihood ratio %.2f), and so is a line in the log of the drop, by its own "
      "residuals (%.2f standard errors on the worst low lantern)." % (
          cv["full nights dusk"], cv["full nights dawn"], cv["volts per unit charge"], cv["controller and AIS draw"],
          t2["capacity falling in a straight line"], t2["capacity from a straight line in the log of the overnight drop"]))
    w("3. Panel yield: regressed each lantern's daily charge (the next dusk's rest volts less the dawn's, times the "
      "capacity over %.2f V, plus the controller's daytime draw) on the day's exposure through the origin, on days over "
      "%.1f kWh/m2 that could not have filled (judged before the day: the previous dusk less the night's battery-save "
      "draw, plus a panel at %.1f times the lamp on the day's exposure, under %.2f V). Fleet median %s Ah per kWh/m2, "
      "%.4f per W of rated panel. The median ratio of charge to exposure on the same days agrees (mean ratio %.4f to "
      "this yield; %s %s hours in 2027-28); one yield per watt of panel for the fleet is refused by its F test against "
      "each lantern's own yield on the same days (F %.2f on %s and %s degrees of freedom), and so is a yield fitted on days picked by "
      "their own next dusk under %.2f V, which selects on the charge it measures (mean ratio %.3f, t %.2f; Harbour "
      "Entrance %s hours in 2027-28)." % (
          cv["volts per unit charge"], cv["yield exposure floor"], cv["yield panel factor"], cv["yield ceiling"][0],
          F["repair"]["yield"]["fleet median Ah per kWh/m2"], F["repair"]["yield"]["fleet median Ah per kWh/m2 per W"],
          F["repair"]["median-ratio yield over the golden's"]["mean"], ep,
          n0(F["repair"]["step 2 rivals"]["median-ratio yield, 2027-28"][ep]),
          t2["one yield per watt of panel rating for the fleet"], n0(F["repair"]["one yield per watt"]["df"][0]),
          n0(F["repair"]["one yield per watt"]["df"][1]),
          cv["yield ceiling"][1], F["repair"]["outcome-selected yield over the golden's"]["mean"],
          t2["yield on days chosen by their own next dusk under 12.65 V"],
          n0(F["repair"]["step 2 rivals"]["outcome-selected yield, 2027-28"]["Harbour Entrance"])))
    w("4. Pairs: for the %d lanterns whose dawn volts went under %.2f V, fitted the battery-save and restore pair on a "
      "%.2f V grid over the datasheet's adjustable range, by least squares on the overnight drops of nights with dusk "
      "under %.2f V. Crossing rule: a lantern not in battery-save at dusk falls at the full-intensity rate from the "
      "dusk reading, at the fitted capacity, until it reaches its battery-save voltage, then runs the rest of the "
      "night at %d per cent; once in battery-save it stays there until a dusk at or over its restore. Swanwick's "
      "medians %.2f and %.2f V, Ketch Point's %.2f and %.2f V. The other %d lanterns' dawn volts never fell under "
      "%.2f V, so the record shows no pair of their own: they run at the maker's %.2f and %.2f V. Run instead at their "
      "depot's median fitted pair (valid route 6), they put %s at %s and Main Channel at %s hours in 2027-28, inside "
      "the bands." % (
          f2["lanterns whose dawn volts went under 12.30"], cv["low lantern dawn"], cv["pair grid"], cv["pair fit dusk"],
          cv["battery-save intensity per cent"], f2["Swanwick battery-save median"], f2["Swanwick restore median"],
          f2["Ketch Point battery-save median"], f2["Ketch Point restore median"], un["count"], cv["low lantern dawn"],
          cv["factory pair"][0], cv["factory pair"][1], ep, n0(un["2027-28"][ep]), n0(un["2027-28"]["Main Channel"])))
    sl = F["slice"]
    w("5. Check: a low lantern is in the check slice from a dawn reading under %.2f V until a dusk reading of %.2f V or "
      "over, on nights whose dusk reads %.2f to %.2f V, every status (%s lantern-nights). The two depots' mean "
      "overnight drop over the full-intensity drop at the fitted capacity differ by %.4f; the fitted pairs give %.4f, "
      "the maker's %.2f and %.2f V on every lantern %.4f." % (
          cv["check slice dawn"], cv["check slice reset"], cv["check slice dusk"][0], cv["check slice dusk"][1],
          n0(sl["nights"]), sl["observed difference"], sl["fitted difference"], cv["factory pair"][0],
          cv["factory pair"][1], sl["maker difference"]))
    w("6. October 2026 to September 2027: replayed each pair on the recorded dusk volts by the crossing rule. On an LVD "
      "night the battery-save hours run from the crossing to the disconnect (the replayed hours less the disconnect's "
      "logged hours) and the disconnect's own hours count as logged; on a FAULT night none, since the fault's logged "
      "hours (every hour of darkness from the fault night to the cleared night) already cover the night. One %s "
      "lantern (aid %d) fits %.2f and %.2f V on every night with dusk under %.2f V but %.2f and %.2f V on LIT nights with dusk "
      "under %.2f V alone (valid route 5), "
      "which puts %s's year at %s hours against %s here; both are inside the band." % (
          ep, lit1["aid"], lit1["golden pair"][0], lit1["golden pair"][1], cv["pair fit dusk"], lit1["LIT-only pair"][0],
          lit1["LIT-only pair"][1], cv["full nights dusk"], ep,
          n0(F["repair"]["step 2 rivals"]["LIT-only pair 12.70, year just ended"][ep]),
          n0(S["monw"][ep]["golden"])))
    w("7. 2027-28: ran each lantern's charge from its last recorded night through each of the %d seasons of "
      "`solar_exposure_daily.csv` from %d (the standard's rule for solar aids), capacity faded to that year: each day adds the yield times the "
      "exposure less the controller's daytime draw, with the charge capped at full (rest volts %.2f V plus %.2f V "
      "times the charge, %.2f V full); each night runs by the crossing rule and disconnects at %.2f V. Expected lamp "
      "and controller faults at the record's hours per lantern-year by district (%s %s hours); each lantern's "
      "battery-save and disconnect hours are counted once, times one less its expected fault share of the year's "
      "%s hours of darkness, and added to them." % (
          f2["climate seasons"], cv["climate first season"], cv["rest volts empty"], cv["volts per unit charge"],
          cv["rest volts empty"] + cv["volts per unit charge"], cv["disconnect volts"], ep,
          n1(F["repair"]["2027-28 expected fault hours"][ep]), n1(F["darkness hours 2027-28"])))
    w("8. Result: monitored unavailable hours in 2027-28, %s; from October 2026 to September 2027, %s." % (
        "; ".join("%s %s (band %s)" % (n, n0(S["mon"][n]["golden"]), band(S["mon"][n]["band"], n0)) for n in D),
        "; ".join("%s %s (band %s)" % (n, n0(S["monw"][n]["golden"]), band(S["monw"][n]["band"], n0)) for n in D)))
    w("")
    w("**Independent step 3: expected outages on the unmonitored lights**")
    wc = F["wrong counts"]
    w("1. The hurried read carries last year's logged outages forward (%s inside their bands; %s %s against %s) or "
      "the record's logged outages a year (%s inside; Outer Banks %s)." % (
          "%d of 9" % F["wrong counts inside"]["last year's logged outages"], ep,
          n1(wc["last year's logged outages"][ep]), n1(S["cnt"][ep]["golden"]),
          "%d of 9" % F["wrong counts inside"]["the record's logged outages a year"],
          n1(wc["the record's logged outages a year"]["Outer Banks"])))
    r3v = vr["rates"]["simple, lit nights, whole record"]
    w("2. Fitted the outage rate per lit night of a beacon and of a buoy (structure from `aids_register.csv`), with a "
      "winter term (%.3f of the mean at midwinter), jointly with a report chance per general and per pilot passage on "
      "the spells between known-good points against `ais_passages_nightly.csv`, so on the nights that fit puts each "
      "unmonitored light lit (every night but those from the night it puts the light dark to its repair), and "
      "applied it to every night of 2027-28. Counted plainly instead, the logged outages over the light-nights not "
      "logged dark (report or find to repair) give %.3f and %.3f (valid route 3), inside the same bands, so the "
      "rates do not rest on how the outages are dated." % (f1["winter excess"], r3v[0], r3v[1]))
    w("3. Applied `works_programme_2027-28.xlsx`: the %d Outer Banks buoys piled as beacons count as beacons from %s, "
      "which takes Outer Banks from %s to %s outages." % (
          cv["piled buoys"], cv["works in service"], n1(F["outer banks without the works plan"]),
          n1(S["cnt"]["Outer Banks"]["golden"])))
    w("4. Result: fixed beacon %.3f outages per lit year (band %s), floating buoy %.3f (band %s); expected outages in "
      "2027-28, %s." % (
          F["rates"]["beacon"]["golden"], band(F["rates"]["beacon"]["band"], lambda x: "%.3f" % x),
          F["rates"]["buoy"]["golden"], band(F["rates"]["buoy"]["band"], lambda x: "%.3f" % x),
          "; ".join("%s %s (band %s)" % (n, n1(S["cnt"][n]["golden"]), band(S["cnt"][n]["band"], n1)) for n in D)))
    w("")
    w("**Combine**")
    rk = sorted(D, key=lambda n: -F["combine"][n])
    w("1. Each district's expected unavailability over 2027-28 is its expected unmonitored outages times the hours "
      "each leaves its light dark, plus its monitored unavailable hours, over its aids' %s hours of darkness each, "
      "less its target (MS-04): %s points over target." % (
          n1(F["darkness hours 2027-28"]), ", ".join("%s %.2f" % (n, F["combine"][n]) for n in rk)))
    lo = F["steps left out"]
    w("2. Each step left out: with outages dated from the report or find the two are %s; with every LIT night "
      "available, %s; with last year's outages as next year's, %s. Steps 1 and 2 both left out (the monthly return's "
      "method) give %s, and all three %s." % (
          lo["step 1 left out"]["call"], lo["step 2 left out"]["call"], lo["step 3 left out"]["call"],
          lo["steps 1 and 2 left out"]["call"], lo["all three left out"]["call"]))
    bt = F["battery"]
    assert "district factor" in bt["nearest at"]["step 1"] and "median ratio" in bt["nearest at"]["step 2"] \
        and "low end" in bt["nearest at"]["step 2"], bt["nearest at"]
    st = F["repair"]["stacked: district chances with one yield per watt"]
    pw = F["repair"]["one yield per watt"]
    w("3. No other conclusion survives the record's own tests. The rebuilds cross each of the %d step 1 readings the "
      "tests admit with each of the %d step 2 readings, and add %d outage counts: across those %s the two never "
      "change, and the nearest the third district comes is %.3f points (%s, under step 1's within-district chances with "
      "step 2's median-ratio yield at the low end of its interval). Two readings stacked outside the rebuilds come "
      "closer: step 1's within-district chances with one yield per watt of panel for the fleet leave %s at %.3f and "
      "Main Channel at %.3f points over target, near enough that a slightly different fit of the fleet figure can tie "
      "them. That fleet yield is refused by its F test against each lantern's own yield (F %.2f on %s "
      "and %s degrees of freedom, from `lantern_telemetry.sqlite` and `solar_exposure_daily.csv`), so the stack is "
      "not a defensible reading. Every shortcut the record allows files another pair." % (
          bt["step 1 readings"], bt["step 2 readings"], bt["step 3 counts"], n0(F["variants"]), F["nearest approach"],
          bt["nearest at"]["third"], ep, st["combine"][ep], st["combine"]["Main Channel"], pw["F"], n0(pw["df"][0]), n0(pw["df"][1])))
    w("")
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes:")
    rp = F["repair"]
    fe, po, rv = rp["district factor"], rp["pooled report chance"], rp["step 2 rivals"]
    m1 = vr["mdt"]["the joint fit on 2021-10 to 2027-09 only, traffic 12 months"]["figures"][na]
    w1 = vr["win"]["the joint fit on 2021-10 to 2027-09 only"]["figures"][na]
    c3 = vr["cnt"]["simple, lit nights, whole record"]["figures"][na]
    r3 = vr["rates"]["simple, lit nights, whole record"]
    e5 = vr["mon"]
    k5 = next(k for k in e5 if "12.75" in k)
    w5 = next(v for k, v in vr["monw"].items() if "12.75" in k)["figures"][ep]
    w("1. Hours dark fitted on October 2021 to September 2027 only: %s %s hours an outage and %s in the year just "
      "ended, all nine districts inside both bands." % (na, n1(m1), n0(w1)))
    w("2. The general report chance fitted within each district (likelihood ratio %.2f on 8 degrees of freedom, not "
      "refused): %s %s hours an outage and %s in the year just ended, Inner Basin %s and %s, Kelp Bay %s and %s, all "
      "inside their bands; %s %.3f points over target against %s's %.3f." % (
          F["tests"]["S1"]["the chance per passage with a district factor (fitted within each district)"],
          ep, n1(fe["hours an outage"][ep]), n0(fe["year just ended"][ep]), n1(fe["hours an outage"]["Inner Basin"]),
          n0(fe["year just ended"]["Inner Basin"]), n1(fe["hours an outage"]["Kelp Bay"]),
          n0(fe["year just ended"]["Kelp Bay"]), ep, fe["combine"][ep], fe["third"], fe["combine"][fe["third"]]))
    w("3. Outages as a plain count over lit light-nights by structure: beacon %.3f and buoy %.3f per lit year, %s "
      "%s outages, nine inside." % (r3[0], r3[1], na, n1(c3)))
    w("4. Full nights cut at %.2f and %.2f V: %s %s hours in 2027-28 and %s in the year just ended, nine inside both." % (
        cv["full nights strict"][0], cv["full nights strict"][1], ep, n0(e5[k5]["figures"][ep]), n0(w5)))
    w("5. Each pair fitted on LIT nights only (FAULT and LVD nights left out, dusk under %.2f V): %d lanterns change "
      "pair; %s %s hours in 2027-28 and %s in the year just ended, inside." % (
          cv["full nights dusk"], rp["LIT-only pairs changed"]["12.70"], ep, n0(rv["LIT-only pair 12.70, 2027-28"][ep]),
          n0(rv["LIT-only pair 12.70, year just ended"][ep])))
    w("6. The %d lanterns whose dawn volts never fell under %.2f V at their depot's median fitted pair (Swanwick %.2f "
      "and %.2f V, Ketch Point %.2f and %.2f V) in place of the maker's: %s %s and Main Channel %s hours in 2027-28, "
      "Outer Banks %s, Southern Reach %s, %s inside; the year just ended does not move, and %s is still third, "
      "%.3f points behind %s." % (
          un["count"], cv["low lantern dawn"], un["depot median pairs"]["S"][0], un["depot median pairs"]["S"][1],
          un["depot median pairs"]["N"][0], un["depot median pairs"]["N"][1], ep, n0(un["2027-28"][ep]),
          n0(un["2027-28"]["Main Channel"]), n0(un["2027-28"]["Outer Banks"]), n0(un["2027-28"]["Southern Reach"]),
          "all nine" if un["inside"]["mon"] == 9 else "%d of 9" % un["inside"]["mon"], un["combine"]["third"], un["combine"]["margin"], ep))
    w("")
    w("Tempting wrong approaches:")
    pk = po["pilot check"]
    w("1. One report chance for pilot and general passages alike: Harbour Entrance %s and Main Channel %s hours an "
      "outage, outside their bands, and the call no longer separates %s (%.3f points over target) from Main Channel "
      "(%.3f). Ruled out by its likelihood ratio (%.2f against two chances) and by a data check: in Harbour Entrance "
      "and Main Channel pilots log %d of the %d desk reports on %s of the %s passages." % (
          n1(po["hours an outage"]["Harbour Entrance"]), n1(po["hours an outage"]["Main Channel"]), ep,
          po["combine"][ep], po["combine"]["Main Channel"], t1["one report chance for pilots and other traffic (pooled)"],
          pk["pilot reports"], pk["desk reports"], n0(pk["pilot passages"]), n0(pk["passages"])))
    w("2. The maker's %.2f and %.2f V on every lantern: %s %s hours in 2027-28, %d and %d of 9 districts inside "
      "the two bands; it files %s. Ruled out by the data check on the slice nights: the maker's pair gives no "
      "difference between the depots (%.4f) against %.4f observed, where the fitted pairs give %.4f." % (
          cv["factory pair"][0], cv["factory pair"][1], ep, n0(maker["figures"]["mon"][ep]), maker["inside"]["mon"],
          maker["inside"]["monw"], maker["call"], F["slice"]["maker difference"], F["slice"]["observed difference"],
          F["slice"]["fitted difference"]))
    w("")
    text = "\n".join(L)
    assert "\u2014" not in text and "\u2013" not in text
    with open(os.path.join(TASK, "submission.md"), "w") as f:
        f.write(text)
    print("submission.md", len(text.encode()), "bytes")


if __name__ == "__main__":
    main()
