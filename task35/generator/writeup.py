"""submission.md from generator/figures.json: every figure in the answer blocks is a figure the generator wrote.

    python3 task35/generator/writeup.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
F = json.load(open(os.path.join(HERE, "figures.json")))
G, S1, S2, S3, B, RM = F["graded"], F["step 1"], F["step 2"], F["step 3"], F["bridge"], F["remainders"]
M = ["s104", "s117", "s122", "s131", "s140", "s153"]
PLAIN = {"2025-26, calendar-month levels beside the chain series": "the 2025-26 calendar-month levels",
         "reverse-order baseline, 20 min, any value": "the reverse-order baseline at 20 minutes and any value",
         "a week either side, 20 min, any value": "a week either side at 20 minutes and any value",
         "chain total as booked in (placed back 0 days)": "and the chain total as booked in"}
BAT, A = F["battery"], F["assembly"]


def n(x, dp=2):
    return format(x, ",.%df" % dp)


def bnd(key, dp=2):
    lo, hi = G[key]["band"]
    return "band %s to %s" % (n(lo, dp), n(hi, dp))


def rng(vals, dp=2):
    return "%s to %s" % (n(min(vals), dp), n(max(vals), dp))


def adm2(sub, s):
    return [v[s] for k, v in S2["admitted"].items() if k.startswith(sub)]


def main():
    a1 = S1["admitted"]
    rf1 = S1["refused"]
    cm25, cm24 = ("2025-26, calendar-month levels beside the chain series",
                  "2024-26, calendar-month levels beside the chain series")
    rf2 = S2["refused"]
    ad2 = S2["admitted"]
    fal = S2["falsification s131"]
    gold = RM["golden"]
    d17, d40 = S3["s117"], S3["s140"]
    out = []
    w = out.append
    w("# task35: covert refund reviews from the year-end no-receipt refund exception list\n")
    w("## Tags\n")
    w("**Domain:** Accounting, Audit & Compliance, forensic investigation (retail refund fraud).")
    w("**Task type:** which stores on an exception list get a covert review. **Analysis type:** Anomaly Detection.\n")
    w("## Final Recommendation\n")
    w("Commission covert refund reviews in 2027 at s117, s122 and s131, and not at s104, s140 or s153. Read as "
      "no-receipt refunds against till sales, the list puts s117, s140 and s104 on top and s122 and s131 at the "
      "bottom; but once each store's web hand-backs are fitted to the web channel's return clock rather than its till sales, "
      "its exchange refunds are netted of the sales a busy refund till rings anyway, and cancelled special-order "
      "deposits are taken out, s104, s140 and s153 are explained and s117, s122 and s131 are left with refunds no "
      "permitted kind accounts for.\n")
    w("## Supplementary Questions\n")
    w("### store_refund_bridge_2026.csv")
    w("One row per listed store: 2026 no-receipt refunds, share of the chain's web hand-backs, web hand-backs, "
      "exchange refunds, deposits paid back, what is left (thousands of pounds) and the review flag.\n")
    w("1. Share of the web returns handed back across all stores in 2026, per cent:")
    for c, s in zip("abc", ("s104", "s122", "s131")):
        w("   %s. %s %s per cent (%s)." % (c, s, n(G["q_" + s]["golden"], 3), bnd("q_" + s, 3)))
    w("2. Value of the exchange refunds paid in 2026, thousands of pounds:")
    for c, s in zip("ab", ("s117", "s153")):
        w("   %s. %s %s (%s)." % (c, s, n(G["x_" + s]["golden"]), bnd("x_" + s)))
    w("3. Deposits paid back on cancelled special orders in 2026, thousands of pounds:")
    for c, s in zip("ab", ("s117", "s140")):
        w("   %s. %s %s (%s)." % (c, s, n(G["d_" + s]["golden"]), bnd("d_" + s)))
    w("")
    w("### covert_review_plan_2027.xlsx")
    w("Opens on the review list (the call, the three stores reviewed and the three not), then the bridge, the 2026 "
      "web hand-back total, the rebuilds and refused readings, and notes.\n")
    w("4. Web returns handed back in stores across the chain in 2026: %s thousand pounds (%s)." % (
        n(G["chain total"]["golden"], 1), bnd("chain total", 1)))
    w("")
    w("## Step-by-Step\n")
    sx = S1["surge construction"]
    lo1 = S1["surge excess 2025-26 loading"]
    lo2 = S1["surge excess 2024-25 loading"]
    # ---------------------------------------------------------------- step 1
    w("**Independent step 1: each listed store's share of the web returns handed back across all stores in 2026**")
    w("1. Read `no_receipt_refunds_2024_2026.csv` (%s lines): %s with a receipt number, %s voided and %s training-mode "
      "lines out leaves %s no-receipt refund lines. From `web_returns_received_2024_2026.csv` (%s rows) each return id "
      "once (%s re-scans) and the store route only (%s post lines out); each line placed two days before its "
      "booked-in date gives the chain's weekly hand-back series. `store_trading_weekly_2024_2026.csv` gives each "
      "store's weekly till sales." % (n(A["refund log rows"], 0), n(A["with receipt"], 0), n(A["voided"], 0),
                                       n(A["training"], 0), n(A["no-receipt lines"], 0), n(A["returns log rows"], 0),
                                       n(A["re-scanned"], 0), n(A["post"], 0)))
    w("2. The quick read gives each store the chain's hand-backs in proportion to its till sales: s104 %s, s122 "
      "%s, s131 %s per cent. The returns log refutes it: hand-backs run on the web shop's clock (a surge in the weeks "
      "after Christmas and after each web sale) that till sales do not follow, and a store's refunds track that "
      "clock by its own web custom, not by its trade." % (
          n(S1["till-sales shares pct"]["s104"]), n(S1["till-sales shares pct"]["s122"]),
          n(S1["till-sales shares pct"]["s131"])))
    w("3. For every one of the %d stores, least squares of its weekly no-receipt refunds on the chain's weekly "
      "hand-backs and its own weekly till sales, no constant, Monday-to-Sunday weeks from 30 December 2024 to 20 "
      "December 2026 (a week belongs to its Thursday's year; the last whole week of 2026 is left out, and kept in it "
      "moves s122 to %s per cent). The coefficient on the chain's series is the store's share; the %d shares sum to "
      "%s of the chain." % (F["conventions"]["stores"], n(S1["with the week of 21 December"]["s122"], 3),
                            F["conventions"]["stores"], n(S1["golden sum"], 3)))
    w("4. Other fits: %d forms, this one among them, give the same picture: with a constant, with last week's sales, "
      "2024 to 2026 with and without a constant, 2026 alone, 2025 alone, arrivals placed back 0, 1 or 3 days, the "
      "Christmas and hand-back weeks left out (weeks whose Thursday falls 20 December to 24 January), Huber weights, "
      "lines rather than value, a daily fit with arrivals placed back 1, 2 or 3 days, and calendar-month levels on "
      "2025-26 and on 2024-26. They give s104 %s, s122 %s, s131 %s per cent, and their shares sum to %s of the chain. "
      "Each form below fails on a figure from the files. Without the own-sales term the shares sum to %s, half as "
      "much again as the chain handed back. The post-Christmas surge difference over the chain's hand-backs sums to "
      "%s on the 2025-26 winter and %s on 2024-25. The surge difference over the chain's own surge excess is taken "
      "up under the wrong approaches below. At the six listed stores, first differences leave residuals with lag-one "
      "autocorrelation of %s to %s, which is what white level errors give once differenced; the levels fit's own "
      "residuals there sit at %s to %s." % (
          len(a1), rng([v["s104"] for v in a1.values()], 3), rng([v["s122"] for v in a1.values()], 3),
          rng([v["s131"] for v in a1.values()], 3), rng(S1["admitted sums"], 3),
          n(S1["no own-sales control sum"], 3), n(S1["surge chain 2025-26 sum"], 3),
          n(S1["surge chain 2024-25 sum"], 3), n(S1["first differences lag-one"][0]),
          n(S1["first differences lag-one"][1]), n(S1["levels lag-one"][0]), n(S1["levels lag-one"][1])))
    w("5. Result: share of the chain's 2026 web hand-backs, s104 %s per cent (%s), s122 %s per cent (%s), s131 %s per "
      "cent (%s)." % (n(G["q_s104"]["golden"], 3), bnd("q_s104", 3), n(G["q_s122"]["golden"], 3), bnd("q_s122", 3),
                      n(G["q_s131"]["golden"], 3), bnd("q_s131", 3)))
    w("")
    # ---------------------------------------------------------------- step 2
    gc = S2["golden completeness"]
    ten = S2["ten-minute window, what it leaves out"]
    rfn = rf2["chance model, 10 min, 0.8 of value"]["completeness"][0]
    rff = rf2["chance model, 25 min, full value or more"]["completeness"][1]
    pl = rf2["other till, 25 min, 0.8, one pooled rate"]["pooled"]
    pm = ad2["chance model, 20 min, 0.8, cell chance a plain mean"]
    sw = {k: v for k, v in rf2.items() if v["swamped"]}
    c40 = rf2["chance model, 40 min, any value"]
    rv30 = rf2["reverse-order baseline, 30 min, any value"]
    rv30v = rf2["reverse-order baseline, 30 min, any value, value cells only"]
    stt = S2["strict stretches"]
    XG = ("s117", "s153")
    vco = [v["day-part chance"] for v in rf2.values() if v.get("parted")]
    ot20 = rf2["other till, 20 min, 0.8 of value, value cells only"]["day-part chance"]
    ch = {k: rf2["chance model, %d min, any value" % k]["chance"] for k in (25, 30, 40)}
    c406 = rf2["chance model, 40 min, 0.6 of value"]["chance"]
    w("**Independent step 2: the value of the exchange refunds each listed store paid in 2026**")
    w("1. From `refund_till_journal_2026.csv`, the %s SALE lines at the six stores' refund tills; from the refund "
      "log, their %s no-receipt refund lines of 2026 (receipt, void and training lines out)." % (
          n(A["journal sales"], 0), n(A["no-receipt lines 2026 at the six"], 0)))
    w("2. The quick read counts every refund followed by a sale at the same till within 10 minutes: s117 %s and "
      "s153 %s. Run backwards, the same rule finds %s thousand pounds of sale-then-refund pairs at s131 (a sale in "
      "the same second counted; %s with a sale of 0.8 of the refund), which no exchange makes: a busy refund till "
      "rings unrelated sales minutes after any refund." % (
          n(G["x_s117"]["hurried"], 1), n(G["x_s153"]["hurried"], 1),
          n(S2["reverse 10 minutes s131, same-second sales counted"], 1), n(fal["raw10v"], 1)))
    w("3. Counted refund-then-sale pairs at one till within 20 minutes with a sale of at least 0.8 of the refund "
      "(LP-07 5.1: one visit, one till). Each refund's chance of such a sale anyway is 1 - (1 - f)^k. Here k is the "
      "number of SALE lines at that till that whole day worth at least 0.8 of the refund, and f is the share of the "
      "store's 2026 refund-till SALE lines, counted as transactions over all its refund tills with weekdays and "
      "Sundays apart, whose time of day falls in the 20 minutes after the refund's. The refunds go into ten cells "
      "by chance (0 to 0.1 up to 0.9 to 1). A cell's chance is the refund-value-weighted mean of its refunds' "
      "chances, and its exchange value is its matched refund value less the cell's chance times its refund value, "
      "over 1 less the cell's chance. The cells are then summed. Over the six stores the value-weighted chance is %s. "
      "Taking the cell chance as a plain mean instead gives s117 %s and s153 %s." % (
          n(S2["golden chance"]), n(pm["s117"]), n(pm["s153"])))
    w("4. Checks: run backwards, the netting finds %s at s131, where zero is right. A chance pair is as likely "
      "before a refund as after it, so the journal shows what a window leaves out. The 10 minutes past 20 hold %s "
      "forward against %s reverse pairs (%s standard errors), and the fifth of value under 0.8 holds %s against %s "
      "(%s). In all, %d nettings give s117 %s and s153 %s (the forms are listed under Alternative Answers). Other forms "
      "fail on the journal. A 10-minute window leaves out %s forward against %s reverse pairs in the next 10 minutes "
      "(%s standard errors), all of it from 10 to 15 minutes (%s against %s). Full value or more leaves out %s "
      "against %s refund-to-sale pairs, counted over the 2026 refund lines at the six stores with a sale at the same "
      "till within 25 minutes after the refund (forward) or before it (reverse) at 0.8 to under 1.0 of the refund's "
      "value (%s standard errors). One pooled other-till rate fails because the other refund till's chance of a sale "
      "of 0.8 of the refund within 25 minutes, pooled over the six stores, runs from %s to %s across six refund-value "
      "cells (under 15, 15 to 25, 25 to 35, 35 to 50, 50 to 75, and 75 pounds and over), a chi-square of equal chance "
      "of %s on %d degrees of freedom. A netting in value cells only, without the parts of the day, assumes a "
      "refund's chance is the same at opening as at lunchtime; each basis's own placebo moments say otherwise. Within "
      "the six value cells their chance across the three parts of the day gives a chi-square of equal chance of %s to "
      "%s on 12 degrees of freedom over the %d such forms (at 20 minutes and 0.8 of value the other till runs from %s "
      "to %s), so none is used. Nor is a netting where chance alone would pair most of the refund value: this "
      "analysis's convention is to set aside any window and floor with a value-weighted chance of a qualifying sale "
      "of one half or more over the six stores, because there the excess is the small difference of two large "
      "counts. That sets aside any value at 25, 30 and 40 minutes (chance %s, %s and %s) and 0.6 of value at 40 "
      "minutes (%s), for every basis; the settings kept reach %s at most. At 40 minutes and any value %s per cent "
      "of refund value has a chance of 0.9 or more, and the chance model, in ten cells of chance each at its "
      "value-weighted mean with k counting every sale at the till that day, puts s117 at %s. A "
      "strict match, 3 minutes and within 5 per cent, finds s117 %s and s153 %s. LP-07 5.2 lets the replacement cost "
      "more or less, and the journal holds %s forward against %s reverse pairs within 5 per cent from 3 to 20 "
      "minutes, and %s against %s at 1.05 to 2 times the refund within 20 minutes." % (
          n(fal["golden"]), n(gc[0]["forward"], 0), n(gc[0]["reverse"], 0), n(gc[0]["se"], 1),
          n(gc[1]["forward"], 0), n(gc[1]["reverse"], 0), n(gc[1]["se"], 1), len(ad2),
          rng([v["s117"] for v in ad2.values()]),
          rng([v["s153"] for v in ad2.values()]), n(rfn["forward"], 0), n(rfn["reverse"], 0), n(rfn["se"], 1),
          n(ten["10 to 15 minutes"][0], 0), n(ten["10 to 15 minutes"][1], 0), n(rff["forward"], 0),
          n(rff["reverse"], 0), n(rff["se"], 1), n(pl["lo"]), n(pl["hi"]), n(pl["chi"], 0), pl["df"],
          n(min(v["chi"] for v in vco), 0), n(max(v["chi"] for v in vco), 0), len(vco), n(ot20["lo"]), n(ot20["hi"]),
          n(ch[25]), n(ch[30]), n(ch[40]), n(c406), n(S2["largest kept chance"]),
          n(c40["chance 0.9 or more pct"], 1), n(c40["s117"]),
          n(S2["strict 3 minutes 5 pct"]["s117"], 1), n(S2["strict 3 minutes 5 pct"]["s153"], 1),
          n(stt["3 to 20 minutes within 5 per cent"][0], 0), n(stt["3 to 20 minutes within 5 per cent"][1], 0),
          n(stt["within 20 minutes, 1.05 to 2 of value"][0], 0), n(stt["within 20 minutes, 1.05 to 2 of value"][1], 0)))
    w("5. Result: exchange refunds paid in 2026, s117 %s thousand pounds (%s) and s153 %s (%s); at the other listed "
      "stores s104 %s, s122 %s, s131 %s, s140 %s. No step draws at random." % (
          n(G["x_s117"]["golden"]), bnd("x_s117"),
          n(G["x_s153"]["golden"]), bnd("x_s153"), n(B["s104"]["exchange refunds"]), n(B["s122"]["exchange refunds"]),
          n(B["s131"]["exchange refunds"]), n(B["s140"]["exchange refunds"])))
    w("")
    # ---------------------------------------------------------------- step 3
    w("**Independent step 3: the deposits each listed studio store paid back on cancelled special orders in 2026**")
    w("1. `stores.csv` gives s117 and s140 a home studio; the other four pay back no deposits. Nothing in "
      "`special_order_deposits_2024_2026.csv` records a cancellation, and LP-07 6.2 pays a cancelled order's deposit "
      "back in full.")
    w("2. The quick read takes deposits taken less deposits applied in 2026: s117 %s, s140 %s; or 2026 deposits "
      "with no collection line: %s and %s. `special_order_open_deposits_month_end.xlsx` rules both out: a store cannot "
      "pay back a negative sum, and an order still open at the year end has paid nothing back." % (
          n(d17["taken less applied"]), n(d40["taken less applied"]), n(d17["taken in 2026, never collected"]),
          n(d40["taken in 2026, never collected"])))
    w("3. Every deposit leaves the open book by collection or by cancellation, so the 2026 paybacks are the open "
      "deposits at 31 December 2025 plus deposits taken in 2026 less deposits applied in 2026 less the open deposits "
      "at 31 December 2026: s117 %s + %s - %s - %s; s140 %s + %s - %s - %s." % (
          n(d17["open end 2025"]), n(d17["taken 2026"]), n(d17["applied 2026"]), n(d17["open end 2026"]),
          n(d40["open end 2025"]), n(d40["taken 2026"]), n(d40["applied 2026"]), n(d40["open end 2026"])))
    w("4. Result: deposits paid back on cancelled special orders in 2026, s117 %s thousand pounds (%s), s140 %s "
      "(%s)." % (n(G["d_s117"]["golden"]), bnd("d_s117"), n(G["d_s140"]["golden"]), bnd("d_s140")))
    w("")
    # ---------------------------------------------------------------- combine
    r = RM
    w("**Combine**")
    w("1. The chain's 2026 hand-backs are the returns log's store-route lines placed two days back, %s thousand "
      "pounds. What is left at a store is its 2026 no-receipt refunds less its share times that total, its exchange "
      "refunds and its deposits paid back: s117 %s, s122 %s, s131 %s against the 30.0 line; s104 %s, s140 %s, s153 "
      "%s." % (n(G["chain total"]["golden"], 1), n(gold["s117"], 1), n(gold["s122"], 1), n(gold["s131"], 1),
               n(gold["s104"], 1), n(gold["s140"], 1), n(gold["s153"], 1)))
    w("2. Each step left out: till-sales shares put s122 at %s and s104 at %s (reviews s104, s117, s131); raw "
      "10-minute pairing puts s131 at %s (reviews s122 alone); deposits as taken less applied leave the set unchanged "
      "(s117 %s, s140 %s). Both hard steps left out review s117 alone." % (
          n(r["S1 lost"]["s122"], 1), n(r["S1 lost"]["s104"], 1), n(r["S2 lost"]["s131"], 1),
          n(r["step 3 lost"]["s117"], 1), n(r["step 3 lost"]["s140"], 1)))
    w("3. Every combination of the %d share forms in step 1, the %d nettings in step 2 and the %d readings of the "
      "chain total gives %s readings a store (step 3 has one answer), and every one reviews s117, s122 and s131. The "
      "nearest any comes to the line is %s, at %s: it is left at %s under %s." % (
          BAT["share forms"], BAT["nettings"], BAT["chain totals"], n(BAT["readings"], 0),
          n(BAT["nearest overall"], 2), BAT["nearest store"], n(BAT["nearest reading"], 1),
          ", ".join(PLAIN[x] for x in BAT["nearest labels"].split(" | "))))
    w("")
    # ---------------------------------------------------------------- alternatives
    cmv = [v for k, v in ad2.items() if k.startswith("chance model")]
    otv = [v for k, v in ad2.items() if k.startswith("other till") or "either side" in k]
    c40 = rf2["chance model, 40 min, any value"]
    rv30 = rf2["reverse-order baseline, 30 min, any value"]
    rv30v = rf2["reverse-order baseline, 30 min, any value, value cells only"]
    vco = [v["day-part chance"] for v in rf2.values() if v.get("parted")]
    ch = {k: rf2["chance model, %d min, any value" % k]["chance"] for k in (25, 30, 40)}
    c406 = rf2["chance model, 40 min, 0.6 of value"]["chance"]
    gmv = [v for k, v in ad2.items() if k.startswith("gap mixture")]
    VM = F["value match"]
    vq, vu = VM["equal split shares pct"], VM["unique match shares pct"]
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w("1. Any of the %d share fits in step 1, sub-step 4: s122 %s per cent, s104 %s, s131 %s; same review set." % (
        len(a1), rng([v["s122"] for v in a1.values()], 3), rng([v["s104"] for v in a1.values()], 3),
        rng([v["s131"] for v in a1.values()], 3)))
    w("2. The chance model of step 2, sub-step 3, on the grid every basis here is run on: windows of 15, 20, 25, 30 "
      "and 40 minutes by value floors of any value, 0.6, 0.7 and 0.8 of the refund. Kept: 15 and 20 minutes at every "
      "floor, 25 and 30 minutes at 0.6 to 0.8, and 40 minutes at 0.7 and 0.8, sixteen settings, plus the cell "
      "chance as a plain mean or in twenty cells at 20 minutes and 0.8: s117 %s, s153 %s. Set aside by the one-half "
      "convention of sub-step 4: any value at 25, 30 and 40 minutes (chance %s, %s, %s; at 40 minutes s117 %s) and "
      "0.6 at 40 minutes (%s; s117 %s). Set aside by completeness: 10 minutes at 0.8 and full value or more at 25 "
      "minutes (sub-step 4). The review set is the same under every kept setting." % (
          rng([v["s117"] for v in cmv]), rng([v["s153"] for v in cmv]), n(ch[25]), n(ch[30]), n(ch[40]),
          n(c40["s117"]), n(c406), n(rf2["chance model, 40 min, 0.6 of value"]["s117"])))
    w("3. A placebo as the chance, on the same sixteen settings, netted within the six refund-value cells (under 15, "
      "15 to 25, 25 to 35, 35 to 50, 50 to 75, and 75 pounds and over) by three parts of the trading day (opening to "
      "11:00, 11:00 to 15:00, 15:00 to close), each cell's chance the value-weighted share of its refunds whose "
      "placebo moment has a qualifying sale in the window after it (for the reverse-order pairs, before it). (a) The "
      "other refund till at the same moment: s117 %s, s153 %s. (b) The reverse-order pairs, at the refund's own till "
      "and moment with the window running back from the refund: s117 "
      "%s, s153 %s. (c) A week either side: the same till at the same clock time seven days before and seven days "
      "after the refund, a moment counting only on a 2026 day the store traded and within its opening hours; a "
      "refund with one such moment uses it, and one with none takes its cell's chance: s117 %s, s153 %s. (d) 45 "
      "minutes either side: the same till on the same day at the moments 45 minutes before and 45 minutes after "
      "the refund, each within opening hours, the window running forward from each moment: s117 %s, s153 %s. The "
      "review set is the same under every one. Set aside: the four any-value and 0.6-at-40-minute settings above "
      "(at 30 minutes and any value the reverse-order baseline puts s153 at %s, %s in value cells only); every "
      "netting in value cells only (sub-step 4: chi-square %s to %s on 12 degrees of freedom); and the other till "
      "pooled into one rate at 25 minutes and 0.8 of value, s153 %s, which the value gradient rules out." % (
          rng(adm2("other till", "s117")), rng(adm2("other till", "s153")),
          rng(adm2("reverse-order", "s117")), rng(adm2("reverse-order", "s153")),
          rng(adm2("a week either", "s117")), rng(adm2("a week either", "s153")),
          rng(adm2("45 minutes", "s117")), rng(adm2("45 minutes", "s153")),
          n(rv30["s153"]), n(rv30v["s153"]), n(min(v["chi"] for v in vco), 0), n(max(v["chi"] for v in vco), 0),
          n(rf2["other till, 25 min, 0.8, one pooled rate"]["s153"])))
    w("4. The gap mixture (a short exchange component over a flat floor read from the 30 to 45 minute tail, at 15 "
      "and 20 minutes and 0.8 and at 25 minutes and 0.7): s117 %s, s153 %s." % (
          rng([v["s117"] for v in gmv]), rng([v["s153"] for v in gmv])))
    w("5. The chain total placed back one or three days, spread over both, or taken as booked: %s thousand pounds. "
      "The deposits are forced: the open-book identity on the ledger has one answer." % rng(
          list(F["chain total readings"].values()), 1))
    w("")
    s26, s25 = sx["2026"], sx["2025"]
    se26, se25 = S1["surge excess 2025-26 pct"], S1["surge excess 2024-25 pct"]
    dd = lambda x: "%d %s %d" % (int(x[8:10]), ["January", "February", "March", "April", "May", "June", "July",
                                                "August", "September", "October", "November", "December"][
        int(x[5:7]) - 1], int(x[:4]))
    w("Tempting wrong approaches:")
    SA, HO = S1["surge as a 2026 share"], S1["full fit held out in the surge weeks"]["s140"]
    w("1. Shares from the post-Christmas surge over the chain's own surge excess. Surge weeks run from %s to %s and "
      "calm weeks from %s to %s. A store's surge excess is its no-receipt refunds in the surge weeks less its "
      "calm-week refunds per pound of till sales times its surge-week till sales. The chain's is its hand-backs in "
      "the surge weeks (%s thousand pounds, arrivals placed back two days) less its calm-week hand-backs per pound of "
      "all stores' till sales (%s per cent) times those till sales in the surge weeks (%s), which gives %s. The "
      "share is the store's excess over the chain's. It files s117 %s and s140 %s per cent, puts s140 at %s and "
      "reviews s117, s122, s131 and s140. On the 2024-25 winter (%s to %s against %s to %s) s131 takes %s per cent "
      "and is left at %s, so only s117 and s122 are reviewed. What rules it out is the question first: it asks for "
      "each store's share of the 2026 hand-backs. The 2024-25 window lies wholly outside 2026, and the 2025-26 "
      "window is ten weeks holding %s per cent of 2026's hand-backs; even with s140 at %s per cent in those weeks and "
      "the weekly fit's %s for the rest of 2026, its 2026 share is %s and it is left at %s. The held-out weeks agree: "
      "%s's refunds less the 2025-26 share still load %s share points of the chain series outside its weeks (t %s), "
      "and %s's less the 2024-25 share %s (t %s). The same check is not clean for the weekly fit either (fitted "
      "outside both surge windows, its s140 residual loads %s points inside them, t %s), which is why the 2026 "
      "estimand decides. Pooling the two winters gives s140 %s per cent and leaves it at %s, the same call." % (
          dd(s26["surge weeks"][0]), dd(s26["surge weeks"][1]), dd(s26["calm weeks"][0]), dd(s26["calm weeks"][1]),
          n(s26["chain surge hand-backs"], 1), n(s26["chain calm rate pct"], 3), n(s26["chain surge sales"], 1),
          n(s26["chain excess"], 1), n(se26["s117"]), n(se26["s140"]), n(r["surge excess 2025-26"]["s140"], 1),
          dd(s25["surge weeks"][0]), dd(s25["surge weeks"][1]), dd(s25["calm weeks"][0]), dd(s25["calm weeks"][1]),
          n(se25["s131"]), n(r["surge excess 2024-25"]["s131"], 1), n(SA["weeks pct of 2026 hand-backs"], 1),
          n(se26["s140"]), n(S1["golden shares pct"]["s140"], 3), n(SA["s140 pct"]), n(SA["s140 left"], 1),
          lo1["store"], "%+.2f" % lo1["points"], n(lo1["t"], 1), lo2["store"], "%+.2f" % lo2["points"],
          n(lo2["t"], 1), "%+.2f" % HO["points"], n(HO["t"], 1), n(S1["surge pooled pct"]["s140"], 3),
          n(S1["surge pooled left"]["s140"], 1)))
    vm_args = ((VM["median candidates"], n(VM["exactly one pct"]), VM["deposits"]["s117"]["more"],
                VM["deposits"]["s117"]["orders"], n(vq["s104"], 3), n(vq["s122"], 3)) +
               tuple(n(r["value match, equal split"][s], 1) for s in M) + (n(vu["s122"], 3), n(vu["s140"], 3)) +
               tuple(n(r["value match, unique matches"][s], 1) for s in M))
    w("2. Matching on value: each 2026 store-route web return to the no-receipt refund lines of its value at any "
      "store one to three days before it was booked in, each exchange to a sale of the same value within 10 minutes, "
      "each unapplied deposit to a refund line of its value at its store after it. Every value sits on the chain's "
      "price points, so a return has a median of %d candidate lines in its window (exactly one for %s per cent of "
      "returns), and %d of s117's %d unapplied deposits have more than one. Splitting each return equally over its "
      "candidates gives s104 %s and s122 %s per cent and leaves s104 %s, s117 %s, s122 %s, s131 %s, s140 %s, s153 %s, "
      "so s131 alone is reviewed. Unique matches give s122 %s and s140 %s per cent and leave %s, %s, %s, %s, %s, %s "
      "in the same order, so all six are reviewed. The price ladder rules it out: with dozens of candidates a "
      "line, the match cannot attribute a return or a deposit to a store." % vm_args)
    text = "\n".join(out) + "\n"
    open(os.path.join(TASK, "submission.md"), "w").write(text)
    print("submission.md %d bytes" % len(text.encode()))


if __name__ == "__main__":
    main()
