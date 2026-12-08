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
    w("4. For 2027-28: each outage stays dark until a passage reports it on last season's traffic night for night "
      "(the 6, 24, 36 and 96-month windows refused by their own tests, %.2f, %.2f, %.2f and %.2f), or a visit in "
      "`inspection_plan_2027-28.xlsx` finds it, then the district's mean repair wait (%s %.2f days) or a repair on the "
      "spot (%.3f of finds), in `harbour_almanac_2019-2029.csv` hours. For the year just ended, each logged outage "
      "is spread back over the nights since its last known-good point by the same chances, and spells still open on "
      "30 September 2027 are added." % (
          t1["traffic from the last 6 months"], t1["traffic from the last 24 months"],
          t1["traffic from the last 36 months"], t1["traffic from the last 96 months"], na,
          F["repair waits"][na], F["repaired on the spot share"]))
    w("5. Result: hours dark per outage beginning in 2027-28, %s; hours dark from October 2026 to September 2027, %s." % (
        "; ".join("%s %s (band %s)" % (n, n1(S["mdt"][n]["golden"]), band(S["mdt"][n]["band"], n1)) for n in D),
        "; ".join("%s %s (band %s)" % (n, n0(S["win"][n]["golden"]), band(S["win"][n]["band"], n0)) for n in D)))
    w("")
    w("**Independent step 2: hours the monitored lanterns are unavailable**")
    w("1. Read `lantern_telemetry.sqlite` (%s lantern-nights): the %s lanterns on the firmware batch of March 2023 write "
      "dusk volts in the dawn column on %s nights, put back; %s nights read LIT. `lantern_faults.csv` holds %s lamp and controller "
      "faults and %s low-voltage disconnects." % (
          n0(A["telemetry nights"]), A["lanterns on firmware 3.2.0"], n0(A["telemetry nights on firmware 3.2.0"]),
          n0(A["telemetry nights logged LIT"]), n0(A["lamp and controller faults"]), n0(A["low-voltage disconnects"])))
    w("2. The hurried read counts every LIT night available: %s %s hours in 2027-28 and %s in the year just ended. "
      "But the SL-40 datasheet runs the lamp at %d per cent in battery-save, under its nominal range, and MS-04 counts "
      "any hour short of the nominal range as unavailable." % (
          ep, n0(raw["mon"][ep]), n0(raw["monw"][ep]), cv["battery-save intensity per cent"]))
    w("3. Fitted each lantern's capacity on its full-intensity nights (dusk %.2f V or over, dawn %.2f V or over) with "
      "an exponential fade (a straight line refused, %.2f). For the %d lanterns whose dawn volts went under %.2f V, "
      "fitted the battery-save and restore pair from the overnight drops on a %.2f V grid: Swanwick's medians %.2f and "
      "%.2f V, Ketch Point's %.2f and %.2f V." % (
          cv["full nights dusk"], cv["full nights dawn"], t2["capacity falling in a straight line"],
          f2["lanterns whose dawn volts went under 12.30"], cv["low lantern dawn"], cv["pair grid"],
          f2["Swanwick battery-save median"], f2["Swanwick restore median"], f2["Ketch Point battery-save median"],
          f2["Ketch Point restore median"]))
    w("4. Checked on %s lantern-nights with dusk volts %.2f to %.2f V since a dawn under %.2f V: the depots' mean "
      "overnight drop over the full-intensity drop differs by %.4f; the fitted pairs predict %.4f, the maker's %.2f "
      "and %.2f V on every lantern %.4f." % (
          n0(fal["golden"]["nights"]), cv["check slice dusk"][0], cv["check slice dusk"][1], cv["check slice dawn"],
          fal["golden"]["observed spread"], fal["golden"]["predicted spread"], cv["factory pair"][0],
          cv["factory pair"][1], fal["the maker's setting"]["predicted spread"]))
    w("5. Replayed each lantern's charge, battery-save and disconnect hours for 2027-28 from its last recorded "
      "night over the %d climate seasons of `solar_exposure_daily.csv` from %d (the standard's rule for solar aids), "
      "with its capacity faded to that year, and added lamp and controller faults at the record's rate per "
      "lantern-year. The year just ended replays the pairs on the recorded dusk volts and adds the logged faults and "
      "disconnects." % (f2["climate seasons"], cv["climate first season"]))
    w("6. Result: monitored unavailable hours in 2027-28, %s; from October 2026 to September 2027, %s." % (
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
    w("2. Fitted the outage rate per lit night of a beacon and of a buoy (structure from `aids_register.csv`) on the "
      "light-nights each unmonitored light was lit, with a winter term (%.3f of the mean at midwinter), and applied "
      "it to every night of 2027-28." % f1["winter excess"])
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
    w("3. No other conclusion survives: across %s rebuilds the tests admit the two never change, and the nearest the "
      "third district comes is %.3f points; every shortcut the record allows files another pair." % (
          n0(F["variants"]), F["nearest approach"]))
    w("")
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes")
    m1 = vr["mdt"]["the joint fit on 2021-10 to 2027-09 only, traffic 12 months"]["figures"][na]
    w1 = vr["win"]["the joint fit on 2021-10 to 2027-09 only"]["figures"][na]
    m2 = vr["mdt"]["the golden's joint fit, traffic 12 months, waits from 3 years"]["figures"][na]
    c3 = vr["cnt"]["simple, lit nights, whole record"]["figures"][na]
    r3 = vr["rates"]["simple, lit nights, whole record"]
    c4 = vr["cnt"]["the count on the nights a light is lit"]["figures"][na]
    e5 = F["valid routes"]["mon"]
    k5 = next(k for k in e5 if "12.75" in k)
    k6 = next(k for k in e5 if "12.65" in k)
    w5 = next(v for k, v in vr["monw"].items() if "12.75" in k)["figures"][ep]
    w("1. Hours dark fitted on October 2021 to September 2027 only: %s %s hours an outage and %s in the year just "
      "ended, all nine districts inside both bands." % (na, n1(m1), n0(w1)))
    w("2. Repair waits from the last three years: %s %s hours an outage, nine inside." % (na, n1(m2)))
    w("3. Outages as a plain count over lit light-nights by structure: beacon %.3f and buoy %.3f per lit year, %s "
      "%s outages, nine inside." % (r3[0], r3[1], na, n1(c3)))
    w("4. Outages counted only on the nights a light is lit: %s %s, nine inside." % (na, n1(c4)))
    w("5. Full nights cut at %.2f and %.2f V: %s %s hours in 2027-28 and %s in the year just ended, nine inside both." % (
        cv["full nights strict"][0], cv["full nights strict"][1], ep, n0(e5[k5]["figures"][ep]), n0(w5)))
    w("6. Panel yield from days that could not have passed %.2f V: %s %s hours in 2027-28, nine inside." % (
        cv["yield ceiling"][1], ep, n0(e5[k6]["figures"][ep])))
    w("")
    w("Tempting wrong approaches")
    w("1. The monthly return read as it stands (outages from report or find, LIT as available): %s %s hours an outage "
      "and %s dark in the year just ended, %s %s monitored hours in 2027-28; it files %s. Ruled out by a data check: "
      "rounds found lights unlit on %s visits after nights of logged traffic, which the fitted report chance of %.4f "
      "per passage explains, and the overnight drops fall to the battery-save draw on nights the status reads LIT." % (
          na, n1(raw["mdt"][na]), n0(raw["win"][na]), ep, n0(raw["mon"][ep]), F["routes"]["S1+S2"]["call"],
          n0(A["visits found unlit"]), f1["report chance per general passage"]))
    w("2. The maker's %.2f and %.2f V on every lantern: %s %s hours in 2027-28, %d and %d of 9 districts inside "
      "the two bands; it files %s. Ruled out by the data check on the slice nights, where the maker's pair predicts no "
      "difference between the depots (%.4f) against the %.4f observed, and the fitted pairs miss by %.4f." % (
          cv["factory pair"][0], cv["factory pair"][1], ep, n0(maker["figures"]["mon"][ep]), maker["inside"]["mon"],
          maker["inside"]["monw"], maker["call"], fal["the maker's setting"]["predicted spread"],
          fal["golden"]["observed spread"], fal["golden"]["miss"]))
    w("")
    text = "\n".join(L)
    assert "\u2014" not in text and "\u2013" not in text
    with open(os.path.join(TASK, "submission.md"), "w") as f:
        f.write(text)
    print("submission.md", len(text.encode()), "bytes")


if __name__ == "__main__":
    main()
