"""submission.md from generator/figures.json: every figure in the answer blocks is a figure the generator wrote.

    python3 task35/generator/writeup.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
F = json.load(open(os.path.join(HERE, "figures.json")))
G, S1, S2, S3, B, RM = F["graded"], F["step 1"], F["step 2"], F["step 3"], F["bridge"], F["remainders"]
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
    ex = "surge difference over the chain's own surge excess"
    hb = "surge difference over the chain's hand-backs"
    cm25, cm24 = ("2025-26, calendar-month levels beside the chain series",
                  "2024-26, calendar-month levels beside the chain series")
    rf2 = S2["refused"]
    ad2 = S2["admitted"]
    rb = [v for k, v in ad2.items() if k.startswith("reverse-order")]
    fal = S2["falsification s131"]
    sg25, sg26, sgq = S1["surge excess 2025 pct"], S1["surge excess 2026 pct"], S1["golden shares pct"]
    gold = RM["golden"]
    d17, d40 = S3["s117"], S3["s140"]
    resid_adm = [v["resid"] for v in ad2.values() if "resid" in v]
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
    for c, s in zip("abc", ("s117", "s131", "s153")):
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
      "moves s122 to %s per cent). The coefficient on the chain's series is the store's share." % (
          F["conventions"]["stores"], n(S1["with the week of 21 December"]["s122"], 3)))
    w("4. Two admission tests, since a store's share belongs to its customers and not to the fit: the %d shares must "
      "sum to the chain within 0.90 to 1.10, and refitted on 2025 alone and on 2026 alone the median store must move "
      "under 10 per cent. This fit gives %s and %s per cent. %d fits pass both (with a constant, with last week's "
      "sales, 2024 to 2026, 2026 alone, arrivals one or three days back): s104 %s, s122 %s, s131 %s per cent. "
      "Refused: no own-sales term (shares sum to %s); calendar-month levels beside the series (median move %s and %s "
      "per cent); the post-Christmas surge difference over the chain's hand-backs (sum %s); the surge difference over "
      "the chain's own surge excess, which sums to %s but moves %s per cent (s117 %s on the 2025 surge against %s on "
      "2026's)." % (
          F["conventions"]["stores"], n(S1["golden sum"], 3), n(S1["golden median change pct"], 1), len(a1),
          rng([v["s104"] for v in a1.values()], 3), rng([v["s122"] for v in a1.values()], 3),
          rng([v["s131"] for v in a1.values()], 3), n(S1["no own-sales control sum"], 3),
          n(rf1[cm25]["median change pct"], 1), n(rf1[cm24]["median change pct"], 1), n(rf1[hb]["sum"], 3),
          n(rf1[ex]["sum"], 3), n(rf1[ex]["median change pct"], 1), n(sg25["s117"]), n(sg26["s117"])))
    w("5. Result: share of the chain's 2026 web hand-backs, s104 %s per cent (%s), s122 %s per cent (%s), s131 %s per "
      "cent (%s)." % (n(G["q_s104"]["golden"], 3), bnd("q_s104", 3), n(G["q_s122"]["golden"], 3), bnd("q_s122", 3),
                      n(G["q_s131"]["golden"], 3), bnd("q_s131", 3)))
    w("")
    # ---------------------------------------------------------------- step 2
    w("**Independent step 2: the value of the exchange refunds each listed store paid in 2026**")
    w("1. From `refund_till_journal_2026.csv`, the %s SALE lines at the six stores' refund tills; from the refund "
      "log, their %s no-receipt refund lines of 2026 (receipt, void and training lines out)." % (
          n(A["journal sales"], 0), n(A["no-receipt lines 2026 at the six"], 0)))
    w("2. The quick read counts every refund followed by a sale at the same till within 10 minutes: s117 %s, s131 "
      "%s, s153 %s. Run backwards, the same rule finds %s thousand pounds of sale-then-refund pairs at s131 (%s with "
      "a sale of 0.8 of the refund), which no exchange makes: a busy refund till rings unrelated sales minutes after "
      "any refund." % (n(G["x_s117"]["hurried"], 1), n(G["x_s131"]["hurried"], 1), n(G["x_s153"]["hurried"], 1),
                       n(fal["raw10"], 1), n(fal["raw10v"], 1)))
    w("3. Counted refund-then-sale pairs at one till within 20 minutes with a sale of at least 0.8 of the refund "
      "(LP-07 5.1: one visit, one till). Each refund's chance of such a sale anyway is 1 less (1 less f) to the power "
      "k, k the till's sales that day of at least 0.8 of the refund and f the share of the store's refund-till trade "
      "(weekdays and Sundays apart) falling in the 20 minutes after it. Within tenths of that chance, exchange value "
      "is the matched value less the cell's chance times its refund value, over 1 less the cell's chance.")
    w("4. Checks: run backwards the netting finds %s at s131 (zero is right); its backward residue is %s per cent of "
      "refunds at most and it falls %s per cent short of the 30-minute 0.7 netting. Admitted when the residue is "
      "within 4 per cent and the shortfall within 8 per cent (the reverse-order baseline by its chance before over "
      "after, %s to %s against 0.95 to 1.05): %d nettings, including the gap mixture, give s117 %s, s131 %s, s153 %s. "
      "Refused: the 40-minute model (residue %s per cent), one pooled other-till rate (%s per cent short), a "
      "10-minute window (%s short), full value or more (%s short); a strict match (3 minutes, value within 5 per "
      "cent) finds s131 %s and s153 %s, since a quarter of replacements are dearer and most come several minutes after the refund." % (
          n(fal["golden"]), n(S2["golden residue pct"], 1), n(S2["golden short pct"], 1),
          n(min(v["ratio_lo"] for v in rb), 3), n(max(v["ratio_hi"] for v in rb), 3), len(ad2),
          rng([v["s117"] for v in ad2.values()]), rng([v["s131"] for v in ad2.values()]),
          rng([v["s153"] for v in ad2.values()]), n(rf2["chance model, 40 min, 0.8 of value"]["resid"], 1),
          n(rf2["other till, 25 min, 0.8, one pooled rate"]["short"], 1),
          n(rf2["chance model, 10 min, 0.8 of value"]["short"], 1),
          n(rf2["chance model, 25 min, full value or more"]["short"], 1),
          n(S2["strict 3 minutes 5 pct"]["s131"], 1), n(S2["strict 3 minutes 5 pct"]["s153"], 1)))
    w("5. Result: exchange refunds paid in 2026, s117 %s thousand pounds (%s), s131 %s (%s), s153 %s (%s). No step "
      "draws at random." % (n(G["x_s117"]["golden"]), bnd("x_s117"), n(G["x_s131"]["golden"]), bnd("x_s131"),
                             n(G["x_s153"]["golden"]), bnd("x_s153")))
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
    w("3. The %d share fits crossed with the %d nettings and the %d chain-total readings make %d readings; every one "
      "reviews s117, s122 and s131. The nearest any comes to the line is %s (s153 at its highest, %s), against twice "
      "the largest step spread of %s." % (BAT["share fits"], BAT["nettings"], BAT["chain totals"], BAT["readings"],
                                          n(BAT["nearest overall"], 1), n(BAT["hi"]["s153"], 1),
                                          n(BAT["twice the largest step spread"], 2)))
    w("")
    # ---------------------------------------------------------------- alternatives
    cmv = [v for k, v in ad2.items() if k.startswith("chance model")]
    otv = [v for k, v in ad2.items() if k.startswith("other till")]
    plv = [v for k, v in ad2.items() if "either side" in k]
    gmv = [v for k, v in ad2.items() if k.startswith("gap mixture")]
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w("1. Any share fit that passes both admission tests (a constant, last week's sales, 2024 to 2026, 2026 alone, "
      "arrivals one or three days back): s122 %s per cent, s104 %s; same review set." % (
          rng([v["s122"] for v in a1.values()], 3), rng([v["s104"] for v in a1.values()], 3)))
    w("2. The chance model at 15 to 30 minutes and 0.6 to 0.8 of value: s131 %s, s153 %s; or the other refund till "
      "at the same moment as the chance: s131 %s." % (rng([v["s131"] for v in cmv]), rng([v["s153"] for v in cmv]),
                                                       rng([v["s131"] for v in otv])))
    w("3. The same clock time a week either side, or 45 minutes either side, as the chance: s131 %s, s117 %s." % (
        rng([v["s131"] for v in plv]), rng([v["s117"] for v in plv])))
    w("4. The reverse-order pairs as the baseline at 20 or 25 minutes: s131 %s, s117 %s." % (
        rng([v["s131"] for v in rb]), rng([v["s117"] for v in rb])))
    w("5. The gap mixture (a short exchange component over a flat floor read from the 30 to 45 minute tail): s131 "
      "%s, s153 %s; inside the band, and s131 stays far over the line." % (rng([v["s131"] for v in gmv]),
                                                                           rng([v["s153"] for v in gmv])))
    w("6. The chain total placed back one or three days, spread over both, or taken as booked: %s thousand pounds. "
      "The deposits are forced: the open-book identity on the ledger has one answer." % rng(
          list(F["chain total readings"].values()), 1))
    w("")
    w("Tempting wrong approaches:")
    w("1. Shares from the post-Christmas surge: each store's surge-week refunds above its calm-week rate on trade, "
      "over the chain's own surge excess. The shares sum to %s, but refitted on the 2025 surge the median store moves "
      "%s per cent (s117 %s against %s, s140 %s against %s; the weekly fit gives %s and %s). It puts s117 at %s and "
      "s140 at %s, so it reviews s122, s131 and s140 and drops s117. The year-on-year data check rules it out: a "
      "store's share of web custom does not halve or nearly double from one Christmas to the next." % (
          n(rf1[ex]["sum"], 3), n(rf1[ex]["median change pct"], 1), n(sg25["s117"]), n(sg26["s117"]),
          n(sg25["s140"]), n(sg26["s140"]), n(sgq["s117"], 3), n(sgq["s140"], 3), n(r["surge excess"]["s117"], 1),
          n(r["surge excess"]["s140"], 1)))
    w("2. Hand-backs by till-sales share with every refund followed by a sale within 10 minutes an exchange: s104 "
      "%s, s117 %s, s122 %s, s131 %s, so s117 alone is reviewed. The data check rules it out: s122's weekly refunds "
      "against the returns log's weekly series give a share of %s per cent, not %s, and the reverse-order pairs at "
      "s131 hold %s thousand pounds of exchanges that cannot exist." % (
          n(r["reflex"]["s104"], 1), n(r["reflex"]["s117"], 1), n(r["reflex"]["s122"], 1), n(r["reflex"]["s131"], 1),
          n(G["q_s122"]["golden"], 3), n(G["q_s122"]["hurried"]), n(fal["raw10"], 1)))
    text = "\n".join(out) + "\n"
    open(os.path.join(TASK, "submission.md"), "w").write(text)
    print("submission.md %d bytes" % len(text.encode()))


if __name__ == "__main__":
    main()
