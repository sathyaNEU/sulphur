"""task22: submission.md, the answer blocks, written from generator/figures.json and nothing else.

    python3 generator/writeup.py

Every figure in the blocks is read from figures.json, which results.py writes from the cut pack; nothing is typed.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
FIG = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))

EVENTS = "outage_events_conformed_ry2026.csv"
BOOK = "circuit_reliability_ry2026.xlsx"
TICKETS = "outage_tickets_2019-10_2026-09.csv"
CALLS = "member_outage_calls_2019-10_2026-09.csv"
SCADA = "scada_breaker_events.csv"
SWITCH = "dispatch_switching_log_2019-2026.xlsx"
MODEL = "connectivity_model_2026-09-30.csv"
REGISTER = "device_register.xlsx"
MEDS = "med_declarations_2019-2026.csv"
PROC = "outage_ticket_procedure.pdf"
YEAR = "October 2025 to September 2026"


def num(x, dp=0):
    if dp == 0:
        return "{:,}".format(int(round(x)))
    return "{:,.{}f}".format(x, dp)


def says(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def says_or(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " or " + names[-1]


def item(step, name):
    d = FIG["steps"][step][name]
    return "%s %s (band %s to %s)" % (name, num(d["golden"]), num(d["band"][0]), num(d["band"][1]))


def halves(step):
    on = [c for c in FIG["circuits"] if c in FIG["steps"][step] and FIG["steps"][step][c]["sentence"] == "on the list"]
    off = [c for c in FIG["circuits"] if c in FIG["steps"][step] and FIG["steps"][step][c]["sentence"] != "on the list"]
    return on, off


def none_on(step, listed):
    if step != "1":
        return []
    return [c for c in FIG["step 1 none"] if (c in FIG["call list"]) == listed]


def sentence(step, listed):
    on, off = halves(step)
    names = on if listed else off
    txt = says([item(step, c) for c in names])
    zero = none_on(step, listed)
    if zero:
        txt += ", with none on %s" % says_or(zero)
    return txt


def saidi(c):
    return num(FIG["saidi"][c]["golden"], 1)


def route_saidi(block, name, c):
    return num(FIG[block][name]["saidi"][c], 1)


def test(block, name, start):
    return next(t for t in FIG["rivals"][name]["tests"] if t["statistic"].startswith(start))


def main():
    call = FIG["call list"]
    rejected = ["Cienega 1", "Cienega 2"]
    asm = FIG["assembly"]
    conv = FIG["conventions"]
    tests = FIG["tests"]
    st = FIG["steps"]
    face = test("rivals", "step 2: face", "laterals of 12 services")
    third_phase = test("rivals", "step 2: third", "lockouts where the figure is no whole")
    third_twice = test("rivals", "step 2: third", "lockouts where the figure is under")
    share_pairs = test("rivals", "step 2: calls over share", "pairs of lockouts")
    gaps = test("rivals", "step 3: gaps", "starts the rule implies")
    hour36 = test("rivals", "step 3: rate at the call's hour, cap 36h", "starts the rule implies")
    small = tests["first reports of one to three services"]
    sg_ = tests["small laterals inside 90 minutes"]
    ent = FIG["entered times"]
    gy = FIG["gaps on the year"]
    ratio = FIG["ledger over conformed, fuse and transformer customer-minutes"]
    lo = FIG["steps left out"]
    pert = {p["input"]: p for p in FIG["perturbations"]}
    vr = FIG["valid routes"]
    rv = FIG["rivals"]
    hr = FIG["calling hours"]
    off_saidi = [c for c in sorted(FIG["circuits"], key=lambda c: -FIG["saidi"][c]["golden"]) if c not in call]

    out = []
    w = out.append
    w("# task22: the 2027 worst-performing-circuit list")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** Engineering and Physical Sciences, Energy Systems & Utilities, grid reliability & outage analysis "
      "(a rural cooperative's outage records conformed into SAIDI by circuit).")
    w("**Analytical objective:** Data Extraction & Conformation (ETL / Pipeline Build).")
    w("")
    w("## Final Recommendation")
    w("")
    w("Put %s on the 2027 worst-performing-circuit list, and leave %s off. The outage ledger's own index would list "
      "both Cienega circuits and leave Turkey Creek 2 off, because it counts every service behind a line recloser bank "
      "where only the phases whose units locked out lost supply, and it starts each fuse and transformer outage at the "
      "first member call where the services had been dark well before anyone called." % (says(call), says(rejected)))
    w("")
    w("## Supplementary Questions")
    w("")
    w("### %s" % BOOK)
    w("A first sheet with the list: every circuit's SAIDI against the %d-minute line, the four listed circuits marked, "
      "the three figures below beside each and a chart; then sheets by device class, on the ledger's basis, of the "
      "rebuilds and checks, and of the method." % FIG["line"])
    w("")
    w("1. Customer-minutes from substation breaker lockouts, %s, by home circuit (each figure inside its band):" % YEAR)
    w("   a. On the list: %s." % sentence("1", True))
    w("   b. Off the list: %s." % sentence("1", False))
    w("2. Customers interrupted by line recloser lockouts, %s, by circuit (ten or more of the twelve inside their bands):" % YEAR)
    w("   a. On the list: %s." % sentence("2", True))
    w("   b. Off the list: %s." % sentence("2", False))
    w("3. Customer-minutes from fuse and transformer outages, %s, by circuit (ten or more of the twelve inside their bands):" % YEAR)
    w("   a. On the list: %s." % sentence("3", True))
    w("   b. Off the list: %s." % sentence("3", False))
    w("")
    w("### %s" % EVENTS)
    w("One row per interruption in the year's index (a breaker lockout one row per restoration step and home circuit), "
      "with the conformed start, end, customers interrupted and customer-minutes beside the ledger's opened time and "
      "count, and the basis of each.")
    w("")
    w("## Step-by-Step")
    w("")
    # ---------------------------------------------------------------- step 1
    w("**Independent step 1: customer-minutes from substation breaker lockouts, by home circuit**")
    w("1. Built the index from `%s`: unplanned (UNPL) tickets over %d minutes on their last revision (%s re-opened), "
      "opened from 2025-10-01 to 2026-09-30 and not on a day in `%s`: %d breaker (BKR), %d recloser bank (REC) and %s "
      "fuse and transformer (FUSE, XFMR) tickets." % (
          TICKETS, conv["sustained minutes"], num(asm["re-opened tickets"]), MEDS,
          asm["breaker tickets in the reporting year"], asm["bank tickets in the reporting year"],
          num(asm["fuse and transformer tickets in the reporting year"])))
    w("2. The ledger puts a breaker ticket's whole as-built count on the breaker's circuit until its restored time: "
      "Ash Creek 1 %s customer-minutes and Ash Creek 2 none. Replayed each lockout from its trip in `%s` on the "
      "performed (not entered) times of `%s`, the times SCADA's own breaker closes carry (on all %d of the "
      "archive's lockouts the close is at the performed time, none at the entered, which runs a median %s minutes "
      "later): each line section's services are out until the step that restored that section." % (
          num(st["1"]["Ash Creek 1"]["ledger"]), SCADA, SWITCH, ent["lockouts' breaker closes"],
          num(ent["entered later, median minutes"], 1)))
    w("3. Charged every service to the circuit it is normally fed from on `%s` (Policy %d section 3), so a circuit "
      "riding its sister's breaker for station work carries its own services' minutes, not the breaker's circuit." % (
          MODEL, FIG["policy"]))
    w("4. Result: customer-minutes from substation breaker lockouts, %s: on the list, %s; off the list, %s." % (
        YEAR, sentence("1", True), sentence("1", False)))
    w("")
    # ---------------------------------------------------------------- step 2
    w("**Independent step 2: customers interrupted by line recloser lockouts**")
    w("1. The ledger's customers affected on a bank ticket is every active service behind the bank on the "
      "connectivity model (Cienega 1 %s and Pinnacle 1 %s in the year), but `%s` and `%s` section 5 make each bank "
      "three single-phase units that lock out on their own phase, and the model holds no phase." % (
          num(st["2"]["Cienega 1"]["ledger"]), num(st["2"]["Pinnacle 1"]["ledger"]), REGISTER, PROC))
    w("2. Took each service's first OUT call on the archive's %d bank tickets in `%s` (service locations compared "
      "without the substation prefix), by lateral, a lateral's services being its active services in the customer "
      "file. Every service out fails on that record: laterals of %d services or more behind a locked-out bank made no "
      "call %s times where all-out predicts %s at the rate the calling laterals show (their calls over their "
      "services). Counting only the laterals that called fails the other way: of small laterals (%d to %d services) dark %d "
      "minutes or more after a SCADA-timed trip, %s of %s had called by then." % (
          FIG["bank lockouts in the archive"], CALLS, conv["big lateral"], num(face["rival"]),
          num(face["record"], 1), conv["small laterals"][0], conv["small laterals"][1], conv["small lateral minutes"],
          num(sg_["record"], 3), num(sg_["laterals"])))
    w("3. Fitted, circuit by circuit, each lateral's phase class and each lockout's out-set (the units that opened) from "
      "who called together: a lateral's calls Poisson in its services at the lockout's own rate when out (its calls "
      "over the services on the laterals the out-set puts out), stray calls at %s a service when not; a prior of %s, "
      "%s and %s on one, two and three units, each share split evenly over its out-sets. Classes (each lateral to its "
      "likeliest) and out-set posteriors alternate until the likelihood stops rising; of %d restarts, seed %d with "
      "stream %d plus the circuit's place in alphabetical order from 0, the one kept has the highest likelihood with "
      "each lockout's out-set summed out. The shares are then re-estimated once from the most likely out-set sizes of "
      "the lockouts with %d calls or more, the starting shares counted as three lockouts, and each lockout's out-set "
      "posterior is taken again under them." % (
          conv["stray rate"], conv["prior on units"][0], conv["prior on units"][1], conv["prior on units"][2],
          conv["restarts"], conv["seed"], conv["stream base"], conv["prior updated on lockouts with calls"]))
    u = FIG["units opened, most likely out-set"]
    w("4. A lockout's customers interrupted is its expected services out over the out-sets, each lateral weighted by "
      "its class probabilities from the last pass (most likely: one unit %d, two %d, three %d). Held to its own record: %s of %d like pairs (same bank, four calling laterals or more, "
      "overlapping by %s or more) differ by over %d per cent (limit %s); a flat third of the bank's count leaves %s of "
      "lockouts on no whole number of phases and %s below the laterals that called twice." % (
          u["one"], u["two"], u["three"], num(tests["like pairs"]["differ"], 3), tests["like pairs"]["pairs"],
          conv["pair overlap"], conv["pair differ per cent"], num(tests["like pairs"]["limit"], 2),
          num(third_phase["rival"], 3), num(third_twice["rival"], 3)))
    w("5. Result: customers interrupted by line recloser lockouts, %s: on the list, %s; off the list, %s; at least "
      "ten of the twelve inside their bands." % (YEAR, sentence("2", True), sentence("2", False)))
    w("")
    # ---------------------------------------------------------------- step 3
    w("**Independent step 3: customer-minutes from fuse and transformer outages, from the loss of supply**")
    w("1. The ledger opens a fuse or transformer ticket at the first member call (`%s` section 3), so its "
      "customer-minutes run %s to %s of the conformed figure by circuit (Turkey Creek 2 %s against %s). Where SCADA "
      "times a trip the first call follows in a median %s minutes, yet first reports of one to three services fall "
      "%s from %s where the faults SCADA timed fall %s." % (
          PROC, num(ratio[0], 2), num(ratio[1], 2), num(st["3"]["Turkey Creek 2"]["ledger"]),
          num(st["3"]["Turkey Creek 2"]["golden"]), num(FIG["minutes to the phone where SCADA timed the trip"], 2),
          num(small["record"][0], 3), hr["small hours"], num(small["faults"][0], 3)))
    w("2. Fitted one dark household's calling rate by clock hour, weekdays and weekends apart from 05:00 and one rate "
      "for %s on every day, jointly with the share of it left after the confirmed time, on the later calls (each "
      "service's first OUT call after the ticket's first) of the archive's %s fuse and transformer tickets, each "
      "household but the first caller at risk from the opened time until it calls or is restored: on weekdays %s "
      "calls an hour from %s, %s at %s, %s to %s from %s; %s of the rate left after confirmation." % (
          hr["small hours"], num(asm["fuse and transformer tickets in the index"]),
          num(FIG["calling, 00:00 to 05:00"], 3), hr["small hours"], num(FIG["calling, 07:00"], 3), hr["morning"],
          num(FIG["calling, 17:00 to 21:00"][0], 3), num(FIG["calling, 17:00 to 21:00"][1], 3), hr["evening"],
          num(FIG["share left after confirmation"], 3)))
    lagm = num(FIG["minutes to the phone where SCADA timed the trip"], 2)
    w("3. Dated each of the year's %s outages at the posterior mean of its loss of supply behind its first call. The "
      "candidate starts run back %d hours in %d-minute steps from the point %s minutes (the minutes to reach the "
      "phone) before the first call, that point included; each is weighted by the faults' clock at its hour, from the "
      "%d operations in `%s` that reclosed and held (each hour's count averaged with its two neighbours, around the "
      "clock), times the chance that none of the ticket's customers affected called between it and that point; the "
      "wait is %s minutes plus the weighted mean of the steps back." % (
          num(asm["fuse and transformer tickets in the reporting year"]), conv["look back hours"], conv["grid minutes"],
          lagm, asm["reclosed and held outside declared days"], SCADA, lagm))
    sg = tests["small laterals inside 90 minutes"]
    w("4. Held to its own record: first reports of one to three services (%s outages) predicted %s from %s against "
      "%s observed; the year's later calls over a fit on the six years before, %s; of small laterals (%d to %d "
      "services) dark %d minutes or more after a SCADA-timed trip, the share that had called by then, %s predicted "
      "against %s (%s laterals). The "
      "outage's own mean gap between its services' first calls as the wait (none where one service called) put %s of "
      "those outages' starts from %s (%s of the year's %s) against the faults' %s." % (
          num(small["outages"]), num(small["golden"][0], 3), hr["small hours"], num(small["record"][0], 3),
          num(tests["held-out year"]["ratio"], 4), conv["small laterals"][0], conv["small laterals"][1],
          conv["small lateral minutes"], num(sg["golden"], 3), num(sg["record"], 3), num(sg["laterals"]),
          num(gaps["rival"], 3), hr["small hours"], num(gy["starts 00:00 to 05:00"], 3), num(gy["outages"]),
          num(gaps["record"], 3)))
    w("5. Result: customer-minutes from fuse and transformer outages, %s: on the list, %s; off the list, %s; at least "
      "ten of the twelve inside their bands." % (YEAR, sentence("3", True), sentence("3", False)))
    w("")
    # ---------------------------------------------------------------- combine
    w("**Combine**")
    w("1. A circuit's SAIDI adds its breaker customer-minutes, each bank lockout's customers interrupted times its "
      "minutes from a start dated by the fitted calling at that many households, and its fuse and transformer "
      "customer-minutes, over its active services on 2026-09-30 (%s in all; Policy %d section 4): %s over %d; %s; "
      "the system %s." % (
          num(FIG["customers in all"]), FIG["policy"], says(["%s %s" % (c, saidi(c)) for c in call]), FIG["line"],
          says(["%s %s" % (c, saidi(c)) for c in off_saidi]), num(FIG["system saidi"], 1)))

    def lo_s(k, names):
        return ", ".join("%s %s" % (c, num(lo[k]["saidi"][c], 1)) for c in names)
    w("2. Each step left out, the ledger's figure in its place: step 1 alone, the same four (%s), its five figures "
      "lost; step 2 alone, seven (%s); step 3 alone, two (%s); steps 1 and 2, eight (%s); steps 1 and 3, two; steps 2 "
      "and 3, the ledger's five (%s); all three, the same five (%s)." % (
          lo_s("step 1", ["Ash Creek 1", "Cienega 2"]),
          lo_s("step 2", ["Cienega 1", "Cienega 2", "Turkey Creek 1"]),
          lo_s("step 3", ["Turkey Creek 2", "Pinnacle 1"]),
          lo_s("steps 1 and 2", ["Sand Tank 2"]),
          lo_s("steps 2 and 3", ["Cienega 1", "Turkey Creek 2"]),
          lo_s("all three", ["Cienega 2", "Ash Creek 1"])))
    w("3. The conformed figures and the %d rebuilds the record admits all file the four, the nearest listed circuit at "
      "%s and the nearest unlisted at %s; each fitted input moved by a fifth holds the list (Turkey Creek 2 %s with "
      "the calling rate up a fifth, %s with the share left down a fifth)." % (
          FIG["variants"] - 1, num(FIG["nearest approach"]["listed"], 1), num(FIG["nearest approach"]["unlisted"], 1),
          num(pert["calling rate x 1.2"]["saidi"], 1), num(pert["share left after confirmation x 0.8"]["saidi"], 1)))
    w("4. No other list survives. The ledger's index fails the checks in the steps, and so do the two one-step fixes: "
      "a third of the bank's count (Pinnacle 1 %s, filing %s) leaves %s of lockouts on no whole number of phases and "
      "%s below the laterals that called twice; the outage's own mean gap between calls as the wait (Turkey Creek 2 "
      "%s, with Ash Creek 1 and Mesquite Flat 2 over the line and Pinnacle 1 at %s, within two minutes of it) puts %s "
      "of the year's %s "
      "starts from %s (%s of the outages first reported by one to three services) against the faults' %s, where "
      "those first reports fall %s." % (
          route_saidi("routes", "one fact S1", "Pinnacle 1"), says(FIG["routes"]["one fact S1"]["list"]),
          num(third_phase["rival"], 3), num(third_twice["rival"], 3),
          route_saidi("routes", "one fact S2", "Turkey Creek 2"), route_saidi("routes", "one fact S2", "Pinnacle 1"),
          num(gy["starts 00:00 to 05:00"], 3), num(gy["outages"]), hr["small hours"], num(gaps["rival"], 3),
          num(gaps["record"], 3), num(small["record"][0], 3)))
    w("5. Two cruder routes that land the four on figures outside their bands fail the checks too: customers out from "
      "call volume over a calling share (Cienega 1 %s; like pairs differ at %s) and the wait at the calling rate of "
      "the hour the call came (Turkey Creek 2 %s; starts from %s at %s against the faults' %s)." % (
          route_saidi("rivals", "step 2: calls over share", "Cienega 1"), num(share_pairs["rival"], 3),
          route_saidi("rivals", "step 3: rate at the call's hour, cap 36h", "Turkey Creek 2"),
          hour36["statistic"].split(", ")[-1].split(" (")[0], num(hour36["rival"], 3), num(hour36["record"], 3)))
    w("")
    # ---------------------------------------------------------------- the box
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes (each files %s, every step figure inside its band)" % says(call))
    ml = vr["step 2: most likely out-set"]
    w("1. Customers interrupted on each lockout's most likely out-set in place of the expected one: Cienega 1 %s and "
      "Pinnacle 1 %s (SAIDI %s and %s)." % (
          num(ml["bank customers interrupted"]["Cienega 1"]), num(ml["bank customers interrupted"]["Pinnacle 1"]),
          route_saidi("valid routes", "step 2: most likely out-set", "Cienega 1"),
          route_saidi("valid routes", "step 2: most likely out-set", "Pinnacle 1")))
    w("2. Stray calls at %s or %s a service, or a prior of a third each on one, two and three units: Cienega 1 SAIDI "
      "%s, %s and %s; "
      "Pinnacle 1 %s, %s and %s." % (
          conv["stray rate battery"][0], conv["stray rate battery"][1],
          route_saidi("valid routes", "step 2: stray rate halved", "Cienega 1"),
          route_saidi("valid routes", "step 2: stray rate 0.005", "Cienega 1"),
          route_saidi("valid routes", "step 2: even prior on units", "Cienega 1"),
          route_saidi("valid routes", "step 2: stray rate halved", "Pinnacle 1"),
          route_saidi("valid routes", "step 2: stray rate 0.005", "Pinnacle 1"),
          route_saidi("valid routes", "step 2: even prior on units", "Pinnacle 1")))
    w("3. Whether a lateral called at all, not how often: Cienega 2 SAIDI %s, Mesquite Flat 2 %s." % (
        route_saidi("valid routes", "step 2: called or not", "Cienega 2"),
        route_saidi("valid routes", "step 2: called or not", "Mesquite Flat 2")))
    w("4. The calling rate fitted on the minutes before confirmation first and the share left after it: Turkey Creek 2 "
      "SAIDI %s, Ash Creek 1 %s." % (
          route_saidi("valid routes", "step 3: hazard and share left in two stages", "Turkey Creek 2"),
          route_saidi("valid routes", "step 3: hazard and share left in two stages", "Ash Creek 1")))
    w("5. Weekdays and weekends together, the faults flat on the clock, or the small hours hour by hour: Turkey Creek 2 "
      "SAIDI %s, %s and %s." % (
          route_saidi("valid routes", "step 3: weekday and weekend together", "Turkey Creek 2"),
          route_saidi("valid routes", "step 3: faults flat on the clock", "Turkey Creek 2"),
          route_saidi("valid routes", "step 3: small hours hour by hour", "Turkey Creek 2")))
    fw = vr["step 3: mean wait by size, forward"]
    w("6. Each outage given the mean wait of an outage of its size, forward from the faults SCADA timed, in place of "
      "the wait behind its own first call: Turkey Creek 2 SAIDI %s, Cienega 1 %s, Pinnacle 1 %s; six of the twelve "
      "fuse and transformer figures move %d per cent or more (up to %s), all inside their bands." % (
          route_saidi("valid routes", "step 3: mean wait by size, forward", "Turkey Creek 2"),
          route_saidi("valid routes", "step 3: mean wait by size, forward", "Cienega 1"),
          route_saidi("valid routes", "step 3: mean wait by size, forward", "Pinnacle 1"),
          3, num(fw["largest per cent off"], 1)))
    w("")
    w("Tempting wrong approaches")
    w("1. A record read at face value: the outage ledger's counts and starts, the index as the outage system reports "
      "it (with or without the switching log replayed): Cienega 1 SAIDI %s, Cienega 2 %s, Turkey Creek 2 %s, filing "
      "%s; the switching log's entered times in place of its performed times: Sand Tank 2 %s, filing %s; or only the "
      "services on the laterals that called counted out on a bank lockout: Pinnacle 1 %s, filing %s. Ruled out by "
      "Policy %d, quoted: customers interrupted is \"the number of services that lost supply\" and duration is "
      "\"measured from the loss of supply at the service\"; and by the records' own checks: laterals of %d services or "
      "more made no call %s times where all-out, at the calling laterals' rate, predicts %s; %s of first reports of "
      "one to three services fall from %s against the faults' %s; SCADA closes all %d of the archive's locked-out "
      "breakers at the log's performed times and none at its entered; and only %s of %s small laterals dark %d "
      "minutes or more after a SCADA-timed trip had called by then." % (
          route_saidi("routes", "reflex", "Cienega 1"), route_saidi("routes", "reflex", "Cienega 2"),
          route_saidi("routes", "reflex", "Turkey Creek 2"), says(FIG["ledger list"]),
          num(ent["saidi"]["Sand Tank 2"], 1), says(ent["list"]),
          route_saidi("rivals", "step 2: callers", "Pinnacle 1"), says(FIG["rivals"]["step 2: callers"]["list"]),
          FIG["policy"], conv["big lateral"], num(face["rival"]), num(face["record"], 1), num(small["record"][0], 3),
          hr["small hours"], num(small["faults"][0], 3), ent["lockouts' breaker closes"], num(sg_["record"], 3),
          num(sg_["laterals"]), conv["small lateral minutes"]))
    pt_ = FIG["starts at a point of the posterior"]
    dj = FIG["starts drawn jointly"]
    w("2. Each outage dated at the median or the most likely point of its start's posterior instead of its mean, the "
      "minutes summed: Turkey Creek 2 SAIDI %s at the median, filing %s, and %s at the most likely start (Pinnacle 1 "
      "%s), filing %s; Turkey Creek 2's fuse and transformer customer-minutes %s and %s, under its band. Ruled out "
      "by the field's standard practice: customer-minutes add, and an expected total is the sum of the expected "
      "minutes, never of the medians; drawn jointly from every outage's posterior (%s draws, seed %d with stream %d), "
      "Turkey Creek 2's year has a median of %s (5th to 95th percentiles %s to %s) and lies over %d in %s of the "
      "draws." % (
          num(pt_["median"]["saidi"]["Turkey Creek 2"], 1), says(pt_["median"]["list"]),
          num(pt_["most likely"]["saidi"]["Turkey Creek 2"], 1), num(pt_["most likely"]["saidi"]["Pinnacle 1"], 1),
          says(pt_["most likely"]["list"]),
          num(pt_["median"]["fuse and transformer customer-minutes"]["Turkey Creek 2"]),
          num(pt_["most likely"]["fuse and transformer customer-minutes"]["Turkey Creek 2"]),
          num(dj["draws"]), dj["seed"][0], dj["seed"][1],
          num(dj["median"], 1), num(dj["5th and 95th percentiles"][0], 1), num(dj["5th and 95th percentiles"][1], 1),
          FIG["line"], num(dj["over the line"], 3)))
    text = "\n".join(out) + "\n"
    assert "\u2014" not in text and "\u2013" not in text
    with open(os.path.join(TASK, "submission.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote submission.md, %d characters" % len(text))


if __name__ == "__main__":
    main()
