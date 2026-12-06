"""submission.md: the tags and the four answer blocks, every figure from figures.json (results.py on the cut pack)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pack  # noqa: E402

CAR = pack.NAME
LETTER = "abcdefghij"
WB, CSV = "carrier_service_review_2027.xlsx", "carrier_service_review_2027.csv"


def _f(x, dp):
    return "{:,.{}f}".format(x, dp)


def _list(names):
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]


def write(path, F):
    R, RT, CT = F["rates"], F["rates_text"], F["components_text"]
    by = F["call_by"]
    pick = lambda c: [m for m in CAR if by[m] == c]
    rn, nt, rt = pick("renew"), pick("improvement notice"), pick("re-tender")
    hz = F["lattice"]["S1+S2"]["rates"]
    lat = F["lattice"]
    L = []
    w = L.append
    w("## Tags\n")
    w("**Domain:** General Statistics & Data Science, Missing data, censoring & measurement error (a road carrier "
      "service review in supply chain and logistics).")
    w("**Analytical objective:** Comparative Analysis & Explanation.\n")
    w("## Final Recommendation\n")
    w("Renew %s and %s, put %s and %s on an improvement notice, and re-tender %s and %s under the 2027 draft award. "
      "This rejects the reading that takes the earlier of the two arrival stamps as the gate time and carries the "
      "direct lanes' door shortages over to the cross-dock lanes, which re-tenders Cargas Levantia at %s per cent, "
      "puts Meseta Carga (%s) and Rutas Cierzo (%s) on notice and renews Bética Trans (%s): both stamps trail the "
      "vehicle's arrival at the gate, and the cross-dock branches book no shortage at all.\n" % (
          rn[0], rn[1], nt[0], nt[1], rt[0], rt[1], _f(hz["Cargas Levantia"], 3), _f(hz["Meseta Carga"], 3),
          _f(hz["Rutas Cierzo"], 3), _f(hz["Bética Trans"], 3)))
    w("## Supplementary Questions\n")
    w("### %s and %s\n" % (WB, CSV))
    w("The workbook gives each carrier's 2027 charge rate and call up front, backed by its 2026 on-time share at the "
      "branch gate and its units lost per 1,000 on direct and on cross-dock lanes; the CSV carries the same "
      "carrier-level figures, one row per carrier.\n")
    w("1. Each carrier's 2027 service failure charge as a percentage of its planned 2027 carriage, and its call "
      "(improvement notice at 2.5 or more, re-tender at 3.5 or more):")
    for i, m in enumerate(CAR):
        w("   %s. %s: %s per cent (band %s to %s), %s." % (LETTER[i], m, RT[m][0], RT[m][1], RT[m][2], by[m]))
    w("")
    w("## Critical Components\n")
    w("1. Cargas Levantia's 2026 on-time share at the branch gate is **%s per cent** of its delivered consignments "
      "(band **%s to %s**)." % tuple(CT["OT_K2"]))
    w("2. Meseta Carga's 2026 on-time share at the branch gate is **%s per cent** of its delivered consignments "
      "(band **%s to %s**)." % tuple(CT["OT_K4"]))
    w("3. Rutas Cierzo lost **%s units per 1,000** consigned on cross-dock lanes in 2026 (band **%s to %s**)."
      % tuple(CT["LX_K3"]))
    w("4. Bética Trans lost **%s units per 1,000** consigned on cross-dock lanes in 2026 (band **%s to %s**).\n"
      % tuple(CT["LX_K5"]))
    w("## Step-by-Step\n")
    T, cnt = F["texture"], F["r1_counts"]
    w("1. Conformed the 2026 records. `consignments_2026.csv` holds %s booking rows: the %s superseded re-bookings "
      "give way to the booking in force (contract schedule 3.2) and the %s cancelled and %s refused consignments "
      "drop out, leaving %s delivered consignments, by carrier direct and cross-dock: %s. `handheld_events_2026.csv` "
      "holds %s rows, of which %s are re-sent copies of an event id already on file; %s's platform exports UTC "
      "(the platform clock in `handheld_register.csv`) and is brought to Madrid time; driver and device codes are "
      "matched through the register, and the %s branches renumbered in March through `branches.csv`. Every "
      "consignment then has one arrival confirmation and one check-in from `goods_in_log_2026.csv`." % (
          _f(T["booking_rows"], 0), _f(T["superseded"], 0), _f(T["cancelled"], 0), _f(T["refused"], 0),
          _f(F["delivered_total"], 0),
          "; ".join("%s %s and %s" % (m, _f(cnt["%s, direct" % m], 0), _f(cnt["%s, cross-dock" % m], 0)) for m in CAR),
          _f(T["event_rows"], 0), _f(T["event_copies"], 0), T["utc_carrier"], T["renumbered"]))
    OR = F["ontime_routes"]
    w("2. Neither stamp is the gate arrival (contract clause 14; procedure RP-03 section 3: the driver "
      "confirms after arriving, the desk checks in when the advice note is presented). Read as the arrival, the "
      "handheld confirmation puts Cargas Levantia at %s per cent on time and Meseta Carga at %s, the check-in at %s "
      "and %s, and the earlier of the two at %s and %s: each still trails the gate, so each understates the on-time "
      "share." % (_f(OR["the handheld confirmation as the arrival"]["Cargas Levantia"], 2),
                  _f(OR["the handheld confirmation as the arrival"]["Meseta Carga"], 2),
                  _f(OR["the desk check-in as the arrival"]["Cargas Levantia"], 2),
                  _f(OR["the desk check-in as the arrival"]["Meseta Carga"], 2),
                  _f(OR["the earlier stamp as the arrival"]["Cargas Levantia"], 2),
                  _f(OR["the earlier stamp as the arrival"]["Meseta Carga"], 2)))
    cv = F["conventions"]
    w("3. Fitted each recorder's delay from the gap between the two stamps, which no arrival time enters: where the "
      "confirmation is the later stamp the gap runs at the driver's rate, where the check-in is later at the desk's, "
      "each as an exponential rate (the mean of that side of the gap), and the share of the gap on the driver's side "
      "gives the share of confirmations made at once. The driver cells are driver by handheld generation (issue and "
      "return dates in `handheld_register.csv`) and the desk cells branch by clerks on duty (`desk_roster_2026.csv`); "
      "a desk cell under %d gaps falls back to lane type by clerks, a driver cell under %d gaps or %d consignments to "
      "carrier by generation. Confirmations made at once run from %s (%s) to %s (%s), the others trail by %s to %s "
      "minutes on average, and the desk checks in %s minutes after the gate on direct lanes and %s on cross-dock "
      "lanes. Inside these cells the two sides of the gap have coefficients of variation of %s and %s (an "
      "exponential's is 1)." % (
          cv["desk_floor_gaps"], cv["driver_floor_gaps"], cv["driver_floor_consignments"],
          _f(min(F["at_once"].values()), 3), min(F["at_once"], key=F["at_once"].get),
          _f(max(F["at_once"].values()), 3), max(F["at_once"], key=F["at_once"].get),
          _f(min(F["lag_mean"].values()), 1), _f(max(F["lag_mean"].values()), 1),
          _f(F["desk_mean"][0], 1), _f(F["desk_mean"][1], 1), _f(F["gap_cv"][0], 3), _f(F["gap_cv"][1], 3)))
    ot = F["ontime"]
    S4 = F["stage4"]
    GR = {k: dict(v, on_time={m: _f(x, 2) for m, x in v["on_time"].items()}) for k, v in S4["grid"].items()}
    GA = ("cells ending on the slot end, 2 minutes (the golden)", "cells ending on the slot end, 1 minute",
          "cells ending on the slot end, half a minute")
    GC = tuple("a cell centred on the slot end and counted on time, %s" % x for x in ("2 minutes", "1 minute", "half a minute"))
    assert not GR[GC[0]]["admitted"] and not GR[GC[1]]["admitted"] and GR[GC[2]]["admitted"]
    w("4. Recovered each carrier's arrival distribution by lane type from the earlier stamp: each consignment's "
      "residual (earlier stamp less arrival) follows from its two fitted delays, rows are grouped in 6 by 6 kernel "
      "classes on the residual's rate and the at-once weight, and the lateness distribution is fitted free on a "
      "2-minute grid by expectation-maximisation over %d iterations; the late share of carriage weights each "
      "consignment by its carriage. The grid's cells end on the slot end: cell k holds the times later than 2(k - 1) "
      "and no later than 2k minutes after it, so the on-time share is the mass in the cells up to and including the "
      "one that ends on the slot end, and an arrival one second after the slot end is late. Each earlier stamp is "
      "placed in its cell by the same rule, and a stamp k cells after an arrival takes the delay's mass between "
      "2k - 1 and 2k + 1 minutes (nought to 1 minute in the arrival's own cell, where the at-once share is added). "
      "On this alignment the width does not matter: Cargas Levantia reads %s, %s and %s and Meseta Carga %s, %s and "
      "%s at 2 minutes, 1 minute and half a minute. A grid with a cell centred on the slot end and counted on time "
      "reads an arrival up to half a cell late as on time: %s, %s and %s and %s, %s and %s at the same widths. At 2 "
      "minutes and at 1 minute its cells put %s and %s points of the record's earlier stamps on the on-time side of "
      "the slot end (%s and %s standard errors of that share) and it is refused; at half a minute (%s points, %s) it "
      "is admitted and sits inside both bands. On time at the gate in 2026: %s." % (
          cv["iterations"], *[GR[t]["on_time"]["Cargas Levantia"] for t in GA], *[GR[t]["on_time"]["Meseta Carga"] for t in GA],
          *[GR[t]["on_time"]["Cargas Levantia"] for t in GC], *[GR[t]["on_time"]["Meseta Carga"] for t in GC],
          _f(GR[GC[0]]["wrong_side_points"], 3), _f(GR[GC[1]]["wrong_side_points"], 3),
          _f(GR[GC[0]]["z_level"], 1), _f(GR[GC[1]]["z_level"], 1), _f(GR[GC[2]]["wrong_side_points"], 3),
          _f(GR[GC[2]]["z_level"], 1), "; ".join("%s %s per cent" % (m, _f(ot[m], 2)) for m in CAR)))
    st = F["r4_stats"]
    rv = F["r4_rivals"]
    TW = S4["two_way"]
    HIST = (("the earlier stamp", "earlier stamp is the arrival"), ("the handheld confirmation", "carrier stamp is the arrival"),
            ("the check-in", "desk stamp is the arrival"),
            ("the two-way regression", "gap regressed on driver and desk, promptest tenth at nought"))
    for _, k in HIST:
        assert "the histogram" in S4["rivals"][k]["refused_by"]
    w("5. Checked the reading on three statistics of the two-stamp rows that no arrival time enters, as the fitted "
      "model predicts them against the record: the share of consignments whose earlier stamp is after the slot end "
      "(%s against %s points), that share's gap between one-clerk and two-clerk days at the same branch (%s against "
      "%s) and between a driver's old and new handheld (%s against %s), a total miss of %s points. The earlier stamp "
      "taken as the arrival misses by %s, the handheld confirmation by %s, the check-in by %s, a two-way regression "
      "of the gap on driver and desk with both stamps shifted by %s, and the delay model applied row by row without "
      "the fitted distribution by %s. The earlier stamp's histogram in ten-minute bins, which the fitted "
      "distribution leaves at a chi-square of %s on %s bins against a 1 per cent point of %s, refuses the first four "
      "as well: %s. The two-way regression of the gap on driver (by handheld generation) and desk (by clerks on duty) "
      "effects fixes both sets only up to a common constant. The constant is set so the promptest tenth of the cells "
      "carries no delay: the smaller of the two sets' tenth centiles is taken off every effect and an effect left "
      "below nought is set to nought (%s of %s driver cells, %s of %s desk cells), which moves the confirmation back "
      "%s minutes and the check-in %s on average; its arrival is the average of the two shifted stamps, and its own "
      "model's earlier stamp is that arrival plus the smaller shift (the %s miss)." % (
          _f(st["level"][0], 3), _f(st["level"][1], 3), _f(st["one clerk less two"][0], 3),
          _f(st["one clerk less two"][1], 3), _f(st["old handheld less new"][0], 3),
          _f(st["old handheld less new"][1], 3), _f(F["r4_check_miss"], 3),
          _f(rv["earlier stamp is the arrival"], 2), _f(rv["carrier stamp is the arrival"], 2),
          _f(rv["desk stamp is the arrival"], 2), _f(rv["gap regressed on driver and desk, stamps shifted"], 2),
          _f(rv["delay model applied row by row"], 2), _f(S4["golden_check"]["chi2"], 0), S4["golden_check"]["df"],
          _f(S4["golden_check"]["point"], 0),
          "; ".join("%s %s on %s against %s" % (lab, _f(S4["rivals"][k]["chi2"], 0), S4["rivals"][k]["df"],
                                                 _f(S4["rivals"][k]["point"], 0)) for lab, k in HIST),
          *TW["coded"]["cells_floored"], _f(TW["coded"]["shift"][0], 2), _f(TW["coded"]["shift"][1], 2),
          _f(rv["gap regressed on driver and desk, stamps shifted"], 3)))
    rr = F["refused_readings"]
    w("6. The rebuilds of the reading that the records refuse, each by the gap's own likelihood (twice the "
      "log-likelihood it gives up, against the 1 per cent point of chi-square on the cells it moves), by a two-stamp "
      "statistic missing by more than %s standard errors, or by the earlier stamp's histogram in ten-minute bins: "
      "%s." % (_f(cv["z_check"], 3), "; ".join("%s (%s)" % (k, v) for k, v in rr.items())))
    LR = F["loss_routes"]
    w("7. Units lost in transit on cross-dock lanes. The %s by-exception branches book every delivery to the advice "
      "note (`branches.csv`, RP-03 section 2), so `receipts_booked_2026.csv` shows no shortage there and the claims "
      "register holds only what branches noticed; carrying the direct lanes' door rate over gives Rutas Cierzo %s "
      "and Bética Trans %s per 1,000, and the claims %s and %s. The loss sits in the count losses of "
      "`stock_counts_2026.csv` (book stock less counted stock, RP-03 section 5) beside the branch's own shrinkage, "
      "which runs with units sold and stock held. Within each branch and category a level and slopes on units sold "
      "and counted stock (`units_sold_in_cycle` and `counted_stock_units`) are taken out of the count loss and of each carrier's units advised by count cycle, and the "
      "remainders are regressed on all six carriers' deliveries together, with errors clustered on the branch. Units "
      "lost per 1,000 consigned on cross-dock lanes: %s." % (
          T["by_exception"], _f(LR["the counted lanes' door rate carried over"]["Rutas Cierzo"], 2),
          _f(LR["the counted lanes' door rate carried over"]["Bética Trans"], 2),
          _f(LR["the claims raised"]["Rutas Cierzo"], 2), _f(LR["the claims raised"]["Bética Trans"], 2),
          "; ".join("%s %s" % (m, _f(F["loss_x"][m], 3)) for m in CAR)))
    r5 = F["r5_rivals"]
    w("8. Checked the loss fit where the answer is known: at the %s counting branches every transit loss is booked "
      "at the door, so the same estimator on their counts should read nil; its delivery coefficients average %s per "
      "1,000 in absolute value, against %s with no stock term, %s for a heavy-against-light contrast of count "
      "windows and %s for a pooled regression with no branch structure. There each 1,000 units of counted stock carry "
      "%s units of count loss (t %s on errors clustered on the branch, %s unclustered), which is why the "
      "counted-stock term stays in." % (
          T["direct"], _f(F["r5_counting"], 2), _f(r5["no stock term"], 2), _f(r5["heavy against light"], 2),
          _f(r5["pooled"], 2), _f(F["stock_term"][0], 2), _f(F["stock_term_clustered_t"], 1), _f(F["stock_term"][1], 1)))
    rf = F["refused_fits"]
    w("9. The rebuilds of the loss fit that the records refuse, each read at the counting branches against the 1 "
      "per cent point of chi-square on six carriers (%s), and a fit that takes the carriers apart also against the "
      "joint fit it nests in: %s." % (_f(cv["counting_chi2_point"], 1),
                                       "; ".join("%s (%s)" % (k, v) for k, v in rf.items())))
    B = F["battery"]
    FO, DS, MC, CL = S4["forcing"], S4["delay_spread"], "Meseta Carga", "Cargas Levantia"
    fo = lambda tag, m: _f(FO[tag]["rate"][m], 3)
    for tag, v in FO.items():
        assert v["holds"] == (tag != "both delays shortened a fifth"), tag
    w("10. Built the charge (contract clause 14 and schedules 3 and 4): the late-arrival credit is 20 per cent of "
      "the carriage of the late consignments and the loss credit three times the carriage of the units lost, each by "
      "lane type, with direct-lane loss from the door shortages (%s per 1,000), weighted by the carriage "
      "`draft_award_2027.xlsx` plans for 2027 and stated over it; the lines of clause 14 give the call. Across "
      "the %s rebuilds the records admit (%s readings of the stamps crossed with %s fits of the loss) every rate "
      "files the same call. Moving either fitted delay alone by a fifth either way moves no call (the driver's delay "
      "shortened and lengthened: Meseta Carga %s and %s, Cargas Levantia %s and %s; the desk's: %s and %s, %s and %s), "
      "nor does moving the at-once share by a fifth (%s and %s; %s and %s) or the loss rates by a fifth. Both delays "
      "moved together hold every call at a tenth (shortened: %s and %s) and when lengthened by a fifth (%s and %s); "
      "shortened together by a fifth they put Meseta Carga at %s, an improvement notice. The data fix the delays far "
      "more closely: fitted on the odd and on the even days alone (the half-record fits of step 6, which the whole "
      "record's likelihood refuses as rebuilds and which serve here only to measure the spread) the mean driver "
      "delay is %s and %s minutes and the mean "
      "desk delay %s and %s, by carrier within %s and %s per cent, and the rates read %s and %s (Meseta Carga) and %s "
      "and %s (Cargas Levantia)." % (
          "; ".join("%s %s" % (m, _f(F["loss_d"][m], 3)) for m in CAR), _f(B["rebuilds"], 0),
          B["readings_admitted"], B["fits_admitted"],
          fo("driver's delay shortened a fifth", MC), fo("driver's delay lengthened a fifth", MC),
          fo("driver's delay shortened a fifth", CL), fo("driver's delay lengthened a fifth", CL),
          fo("desk's delay shortened a fifth", MC), fo("desk's delay lengthened a fifth", MC),
          fo("desk's delay shortened a fifth", CL), fo("desk's delay lengthened a fifth", CL),
          fo("at-once share down a fifth", MC), fo("at-once share up a fifth", MC),
          fo("at-once share down a fifth", CL), fo("at-once share up a fifth", CL),
          fo("both delays shortened a tenth", MC), fo("both delays shortened a tenth", CL),
          fo("both delays lengthened a fifth", MC), fo("both delays lengthened a fifth", CL),
          fo("both delays shortened a fifth", MC),
          _f(DS["driver"][0], 2), _f(DS["driver"][1], 2), _f(DS["desk"][0], 2), _f(DS["desk"][1], 2),
          _f(DS["driver_by_carrier_max_apart"], 1), _f(DS["desk_by_carrier_max_apart"], 1),
          _f(DS["rate_odd"][MC], 3), _f(DS["rate_even"][MC], 3), _f(DS["rate_odd"][CL], 3), _f(DS["rate_even"][CL], 3)))
    w("")
    s1, s2 = lat["S1"], lat["S2"]
    NR = F["named_routes"]
    gc = dict(x.split(": ") for x in F["call"])

    def wrong(route):
        return [m for m in CAR if dict(x.split(": ") for x in route["call"])[m] != gc[m]]

    def calls(route, ms):
        c = dict(x.split(": ") for x in route["call"])
        return _list(["%s at %s (%s)" % (m, _f(route["rates"][m], 3), c[m]) for m in ms])

    w1, w2, wb, wr = wrong(s1), wrong(s2), wrong(lat["S1+S2"]), wrong(NR["rigorous"])
    o1, o2 = NR["one fact S1 (mean residual)"], NR["one fact S2 (excess rate)"]
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
    MS, RS_ = S4["mean_shift_by_stamp"], S4["recovered_by_stamp"]
    SK = ("from the earlier stamp", "from the check-in", "from the confirmation")
    MR = S4["rivals"]["earlier stamp less its mean residual"]
    MT = S4["rivals"]["gap regressed on driver and desk, constant matched to the record"]
    assert MR["refused_by"] == ["the statistics", "the histogram"] and MT["refused_by"] == ["the histogram"]
    hist = lambda v: "%s on %s against %s (Cargas Levantia %s on %s against %s; Meseta Carga %s on %s against %s)" % (
        _f(v["chi2"], 0), v["df"], _f(v["point"], 0), _f(v["by_carrier"][CL][0], 0), v["by_carrier"][CL][1],
        _f(v["by_carrier"][CL][2], 0), _f(v["by_carrier"][MC][0], 0), v["by_carrier"][MC][1], _f(v["by_carrier"][MC][2], 0))
    tm = TW["matched"]
    w("No other conclusion survives. With the loss fitted and the earlier stamp taken as the arrival the call "
      "turns on %s; with the arrival recovered and the door rate carried over, on %s; with both steps hurried %s "
      "of six calls are wrong (%s). The two-way regression on the gap with the door rate carried over is wrong on "
      "the same members: %s. The one-step repairs land wrong too: the earlier stamp less its mean residual puts Meseta Carga at "
      "%s per cent on time and files %s; the excess count loss per unit sold over the counting branches' puts "
      "Rutas Cierzo at %s per 1,000 and files %s. The mean-residual shift is refused twice. The same correction gives "
      "a different share from each stamp it starts from: Meseta Carga %s from the earlier stamp, %s from the check-in "
      "and %s from the confirmation (Cargas Levantia %s, %s and %s), where the recovered distribution gives %s, %s "
      "and %s (%s, %s and %s). And put back through the fitted delays its arrivals do not give back the record: %s "
      "per cent of earlier stamps after the slot end against %s (%s standard errors), and a chi-square of %s for the "
      "earlier stamp's histogram. The two-way regression is refused at any constant: the two shifted stamps still "
      "disagree by %s minutes a consignment and alone file Cargas Levantia at %s and %s per cent on time and Meseta "
      "Carga at %s and %s. With its constant matched to the record's share of earlier stamps after the slot end (mean "
      "shifts %s and %s minutes) it passes the three statistics (%s, %s and %s standard errors) and files Cargas "
      "Levantia at %s per cent on time and %s, a re-tender, and Meseta Carga at %s and %s, a notice; the earlier "
      "stamp's histogram refuses it, a chi-square of %s, where the fitted distribution leaves %s on %s. The nearest "
      "rate to a line is %s, %s under 3.5." % (
          calls(s1, w1), calls(s2, w2), words[len(wb)], calls(lat["S1+S2"], wb), calls(NR["rigorous"], wr),
          _f(OR["the earlier stamp less its mean residual"]["Meseta Carga"], 2), calls(o1, wrong(o1)),
          _f(LR["the excess count loss per unit sold over the counting branches'"]["Rutas Cierzo"], 2),
          calls(o2, wrong(o2)),
          *[_f(MS[k][MC], 2) for k in SK], *[_f(MS[k][CL], 2) for k in SK],
          *[_f(RS_[k][MC], 2) for k in SK], *[_f(RS_[k][CL], 2) for k in SK],
          _f(MR["level"][0], 3), _f(MR["level"][1], 3), _f(MR["z"][0], 1), hist(MR),
          _f(TW["coded"]["disagreement"], 1), _f(TW["coded"]["shifted_confirmation"][CL], 2),
          _f(TW["coded"]["shifted_check_in"][CL], 2), _f(TW["coded"]["shifted_confirmation"][MC], 2),
          _f(TW["coded"]["shifted_check_in"][MC], 2),
          _f(tm["shift"][0], 2), _f(tm["shift"][1], 2), *[_f(z, 1) for z in MT["z"]],
          _f(tm["on_time"][CL], 2), _f(tm["rate_golden_loss"][CL], 3), _f(tm["on_time"][MC], 2),
          _f(tm["rate_golden_loss"][MC], 3), hist(MT), _f(S4["golden_check"]["chi2"], 0), S4["golden_check"]["df"],
          F["nearest_line"]["carrier"], _f(F["nearest_line"]["distance"], 3)))
    text = "\n".join(L) + "\n"
    assert "\u2014" not in text and "\u2013" not in text
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return text
