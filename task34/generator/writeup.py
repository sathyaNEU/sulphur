"""submission.md, the answer blocks the author pastes, every figure from generator/figures.json.

    python3 task34/generator/writeup.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

TASK = os.path.dirname(HERE)
FIG = json.load(open(os.path.join(HERE, "figures.json")))
BK = FIG["books"]
RT = FIG["routes"]
RC = FIG["route calls"]
S1, S2, S3 = FIG["step 1"], FIG["step 2"], FIG["step 3"]
NT, YT = FIG["northern tests"], FIG["young tests"]
HB = NT["backtest"]["Northern excess held at the last year's level"]
PN = FIG["panel"]
ORDER = ["east", "north", "trade", "agri", "green", "online"]


def p2(x):
    return "%.2f" % x


def p3(x):
    return "%.3f" % x


def n0(x):
    return "{:,}".format(int(round(x)))


def lst(xs):
    if not xs:
        return "none"
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def nm(b):
    return BK[b]["name"]


def rate(b):
    v = BK[b]
    return "%s %s per cent (band %s to %s)" % (nm(b), p2(v["rate"]), p2(v["band"][0]), p2(v["band"][1]))


def vs(route, b):
    return "%s %s" % (nm(b), p2(RT[route][b]))


MOVES = [nm(b) for b in ORDER if BK[b]["moves"]]
STAYS = [nm(b) for b in ORDER if not BK[b]["moves"]]
assert MOVES == FIG["call"]


def lines_of(bs):
    return ", ".join("%s %s" % (nm(b), p2(BK[b]["line"])) for b in bs)


def final():
    s1l, s2l = RC["step 1 lost"], RC["step 2 lost"]
    both = RC["both hard steps lost"]
    return (
        "Move the %s books to lifetime measurement at 31 December 2026, and keep the %s books on twelve months. "
        "Reading each flood as a level shift and the dollar through one sensitivity per book would move the %s "
        "books instead, "
        "but the Northern district's own 2023 flood shows the excess building for a year and a half and then fading, "
        "so the Eastern district's February 2026 flood is still rising into 2027 while the Northern excess is nearly "
        "spent, and the 2026 rise in the dollar reaches Agri services through its exporters' own foreign-currency "
        "trade, which one book-wide sensitivity averages away against the importers. In 2027 the Eastern district "
        "defaults at %s per cent of its performing balance against its line of %s, the Northern district at %s "
        "against %s, and Agri services at %s against %s."
        % (lst(MOVES), lst(STAYS), lst(both), p2(BK["east"]["rate"]), p2(BK["east"]["line"]),
           p2(BK["north"]["rate"]), p2(BK["north"]["line"]), p2(BK["agri"]["rate"]), p2(BK["agri"]["line"])))


def supplementary():
    out = ["### book_staging_2026-12-31.csv",
           "One row per book: the 2027 default rate with its range, the approval rate, the line at one and a half "
           "times it, and the decision.", "",
           "1. Each book's default rate for calendar 2027, per cent of the balance its loans performing at 31 "
           "December 2026 owe:"]
    for k, b in enumerate(ORDER):
        v = BK[b]
        out.append("   %s. %s %s per cent (the range we stand behind %s to %s)." % (
            "abcdef"[k], nm(b), p2(v["rate"]), p2(v["band"][0]), p2(v["band"][1])))
    out += ["", "2. Each book's approval rate, per cent, weighted by the balances of its loans performing at 31 December "
            "2026 (CRP-07 section 4.2), and its line at one and a half times it:"]
    for k, b in enumerate(ORDER):
        v = BK[b]
        out.append("   %s. %s approval rate %s, line %s." % ("abcdef"[k], nm(b), p2(v["approval"]), p2(v["line"])))
    out += ["", "### lifetime_staging_review_2026-12-31.xlsx",
            "Opens on the books that move, with a chart of each book's 2027 rate and range against its line; then the "
            "district books, the business books, the young books, the routes set aside and the definitions."]
    return "\n".join(out)


def step1():
    lv = "flood as a level shift over all its months"
    return "\n".join([
        "**Independent step 1: the 2027 default rate of the two district books**",
        "1. From `loan_month_ledger_2019_2026.csv` (%s rows; dates in day-month-year and one-letter statuses before "
        "the April 2021 migration; the first row of each loan-month kept and the %s reversal re-run rows that repeat it set aside, the two never differing on default) joined to "
        "`loan_register.csv` (the %s loans moved to a new number followed under their first number, CRP-07 section 3.5): "
        "%s loans performing at 31 December 2026, NZD %s million, and %s loan-months at risk from January 2019 with "
        "%s defaults (90 days past due or written off, CRP-07 section 3.1)."
        % (n0(PN["ledger rows"]), n0(PN["re-run rows"]), n0(PN["loans moved to a new number"]),
           n0(PN["performing loans"]), "%.1f" % PN["performing balance NZD m"], n0(PN["loan-months at risk"]),
           n0(PN["defaults 2019 to 2026"])),
        "2. `civil_defence_declarations_2019_2026.csv` with `branch_network.csv` places the Northern district's flood "
        "in January 2023 (Whangarei, Far North and Kaipara declared on 10 and 11 January) and the Eastern district's "
        "in February 2026 (all five of its areas declared on 5 and 6 February). A Poisson hazard on book, grade, three-month age bins "
        "and calendar year, fitted on every loan-month outside both floods (the bank-wide model, which also carries "
        "the business borrowers' dollar term), gives each month's expected defaults; "
        "observed over expected by months since the Northern flood runs %s in months 0 to 2, peaks at %s in months 18 "
        "to 20 and is back to %s by months 45 to 47, while the Eastern flood's months 0 to 10 run %s."
        % (p2(S1["northern oe 0 to 2"]), p2(S1["northern oe 18 to 20"]), p2(S1["northern oe 45 to 47"]),
           p2(S1["eastern oe 0 to 10"])),
        "3. The quick read takes each flood as a level shift from its month, held through 2027: %s per cent, under "
        "its line of %s, and %s, over its %s. The Northern flood's own months refute it: observed over expected in "
        "months 11 to 22 (%s) stands well above months 0 to 10 (%s) and then fades, so a level read on "
        "the Eastern flood's first eleven months understates the months 11 to 22 that 2027 holds, and a level over "
        "all of the Northern flood's months overstates its months 48 to 59. Holding the Northern excess at its 2026 "
        "level instead gives %s, over its line; a hold fails the record's own test, for held at 2025's level and fitted "
        "to December 2025 it predicts 2026's observed over expected at %s against %s observed (%s standard errors off)."
        % (vs(lv, "east"), p2(BK["east"]["line"]), vs(lv, "north"), p2(BK["north"]["line"]),
           p2(S1["northern oe 11 to 22"]), p2(S1["northern oe 0 to 10"]), p2(NT["holds"]["2026's level"]),
           p2(HB["predicted"]), p2(HB["observed"]), "%.1f" % abs(HB["z"])),
        "4. Took the Northern profile by months since its flood, smoothed over three months, scaled on the Eastern "
        "flood's months 0 to 10 by the ratio of excess defaults to the profile's (%s), and carried it through each "
        "Eastern loan's months in 2027 (hazard %s to %s times the base). The Northern excess, smoothed over three "
        "months, was fitted as an exponential decay from month 18 by least squares on its log, each month weighted by "
        "its expected defaults (half-life %s months; a form of the excess is kept only where, fitted to December 2025, "
        "it predicts 2026's defaults within %s standard errors, and a floor of 0.30 under it is refused from the peak, "
        "likelihood ratio %s), and carried a year, with early repayment competing and maturity ending each loan's exposure."
        % (p3(S1["scale"]), p2(S1["eastern 2027 multiplier lo"]), p2(S1["eastern 2027 multiplier hi"]),
           "%.1f" % S1["half-life"], "%.2f" % FIG["conventions"]["northern back-test standard errors"],
           "%.1f" % NT["lr30"]["18"]),
        "5. Result: 2027 default rate, %s; %s." % (rate("east"), rate("north")),
    ])


def step2():
    bl = "one sensitivity to the dollar per book"
    sh = S2["shares"]
    adm = [k.strip("()").split(", ") for k in S2["admitted"]]
    return "\n".join([
        "**Independent step 2: the 2027 default rate of the two business books**",
        "1. From `business_relationship_summary_quarterly.csv` (%s rows, %s customers, %s to %s), each business "
        "borrower's net foreign-currency share over the last four quarters of its summary: foreign-currency receipts "
        "over all receipts less foreign-currency payments over all payments, joined to `loan_register.csv` by "
        "customer_no. Weighted by performing balance, Agri services' borrowers lean to foreign-currency earnings "
        "(%s) and Trade business's are balanced (%s); the register's ANZSIC class follows the share's sign only "
        "loosely."
        % (n0(PN["summary rows"]), n0(PN["summary customers"]), PN["summary first quarter"],
           PN["summary last quarter"], p3(sh["agri"]["perf_mean12"]), p3(sh["trade"]["perf_mean12"])),
        "2. `trade_weighted_index_2000_2026.csv` falls about a tenth through 2021, recovers part of it in 2023 and "
        "rises %s per cent between February and September 2026, to %s in December, where the policy holds it "
        "(CRP-07 section 4.4)." % ("%.1f" % S2["twi rise 2026 pct"], p2(S2["twi december 2026"])),
        "3. The quick read fits one sensitivity to the index's move per book: %s per cent and %s, both under their "
        "lines. The 2022 record refutes it: in the year after the 2021 fall, importers (net share under minus 0.4) "
        "defaulted at %s times the rate of exporters (over 0.4) per loan-month at risk in 2022; one book-wide "
        "sensitivity predicts %s, a fit on each borrower's share %s."
        % (vs(bl, "trade"), vs(bl, "agri"), p3(S2["importer over exporter 2022 observed"]),
           p3(S2["importer over exporter 2022 book-level fit"]), p3(S2["importer over exporter 2022 golden fit"])),
        "4. Fitted the hazard on book, grade, three-month age bins and calendar year with each borrower's share times "
        "the index's log move from 18 to 6 months back (%s per unit; loan-month cells by book, grade, age bin, month and "
        "share to the nearest tenth, each cell at its loans' mean share); a likelihood-ratio test over %d windows (%s "
        "months back) admits a window within %s of the best fit's log-likelihood (a likelihood ratio of %s on one "
        "degree of freedom): the moves from %s months back, refusing the other %d by %s to %s. The estimate reads 18 "
        "to 6; the best fit, 18 to 5, sits %s higher in log-likelihood and gives Trade business %s and Agri services "
        "%s, inside the ranges. Each borrower "
        "carried through its months in 2027 with the index held at December 2026, early repayment competing, maturity "
        "ending exposure."
        % (p2(S2["coefficient"]), S2["lag windows tried"],
           lst(["%s to %s" % (b, a) for a, b in sorted(eval(k) for k in S2["lag test"])]),
           "%.2f" % FIG["conventions"]["lag admission gap"], "%.2f" % FIG["conventions"]["lag admission ratio"],
           lst(["%s to %s" % (a[1], a[0]) for a in adm]), S2["lag windows refused"], "%.1f" % S2["refused gap lo"], "%.1f" % S2["refused gap hi"],
           "%.2f" % -S2["lag test"]["(6, 18)"][0], p2(W518["Trade business"]), p2(W518["Agri services"])),
        "5. Result: 2027 default rate, %s; %s." % (rate("trade"), rate("agri")),
    ])


def yp(book):
    ps = [f["p"] for f in YT[book]["forms"].values()]
    return p2(min(ps)), p2(max(ps))


GQ = {"extrapolated": FIG["refused"]["young own"]["own quadratic age tilt, extrapolated"]["green"],
      "capped": FIG["refused"]["young own"]["own quadratic age tilt, capped at the last observed age"]["green"]}
W518 = FIG["forms"]["lag (5, 18), e12, log, age bins 3"]


def step3():
    own = S3["own 2026"]
    se = S3["season"]
    peak = max(range(len(se)), key=lambda j: se[j])
    ag = S3["young ages 2027"]
    return "\n".join([
        "**Independent step 3: the 2027 default rate of the two young books**",
        "1. `loan_register.csv` shows Green first written in September 2025 and Online personal in January 2025, so "
        "the loans performing at 31 December 2026 reach %s months of age in 2027 in Green and %s in Online personal, "
        "while their own record stops at %s and %s months (the ledger and the register read as the policy defines "
        "default and performing, CRP-07 sections 3.1 and 3.2)."
        % (ag["green"][1], ag["online"][1], S3["record ages"]["green"], S3["record ages"]["online"]),
        "2. The quick read takes each book's own 2026 default rate on its December 2025 balance: Green %s per cent, "
        "Online personal %s, %s its line of %s. In 2026 these loans were mostly under a year old, and the "
        "bank's other books show the hazard rising with age to %s times its level at three to five months by %d to %d "
        "months before it settles."
        % (p2(own["green"]), p2(own["online"]), "over" if own["online"] > BK["online"]["line"] else "under",
           p2(BK["online"]["line"]), p2(S3["season peak over months 3 to 5"]), *S3["season peak months"]),
        "3. Took the age curve from a Poisson hazard on book, grade, three-month age bins and calendar year over "
        "every loan-month outside the two district floods (the bank-wide model, the business borrowers' dollar term "
        "included), and carried each young loan through its own 2027 ages "
        "with 2026's calendar conditions held, early repayment competing. Three-month age bins stand against single "
        "months (likelihood-ratio p %s), where two-, four- and six-month bins, each a restriction of single months, "
        "are refused. Each young book's own forms "
        "on that curve, fitted with its own level on the bank-wide model's expected defaults per loan-month (a "
        "log-linear, log-age or quadratic age tilt, its own observed over expected by twelve- or six-month age band, "
        "its own power on the curve), are refused, none rejecting the curve at 5 per cent: p %s to %s for Green and "
        "%s to %s for Online personal. Green's own quadratic tilt carried past its oldest loan would give %s, over "
        "its line, but it is refused (p %s) and capped at its oldest loan gives %s." % (
            (p2(FIG["refused"]["age grids"]["3"][3]),) + yp("Green") + yp("Online personal") + (
                p2(GQ["extrapolated"][0]), p2(GQ["extrapolated"][1]), p2(GQ["capped"][0]))),
        "4. Result: 2027 default rate, %s; %s." % (rate("green"), rate("online")),
    ])


def combine():
    bt = FIG["battery"]
    ne = bt["nearest"]
    rows = []
    for b in ORDER:
        v = BK[b]
        rows.append("%s %s against %s (%s)" % (nm(b), p2(v["rate"]), p2(v["line"]),
                                              "moves" if v["moves"] else "stays"))
    return "\n".join([
        "**Combine**",
        "1. Each book against one and a half times its balance-weighted approval rate (CRP-07 section 4.2): %s." % "; ".join(
            rows),
        "2. With the district books read as level shifts the set is %s; with one sensitivity to the dollar per book, "
        "%s; with both, %s; with each book's own 2026 rate, %s."
        % (lst(RC["step 1 lost"]), lst(RC["step 2 lost"]), lst(RC["both hard steps lost"]),
           lst(RC["the book's own 2026 rate"])),
        "3. All %d defensible forms of the three estimates, each with the other two at the review's figures, move "
        "the same three books; the nearest any comes to its line is %s at %s against %s."
        % (bt["forms"], ne["book"], p2(ne["value"]), p2(ne["line"])),
    ])


def box():
    RR = FIG["route ranges"]

    def rr(g, b):
        lo, hi = RR[g][nm(b)]
        return "%s %s to %s" % (nm(b), p2(lo), p2(hi))
    lv, bl = "flood as a level shift over all its months", "one sensitivity to the dollar per book"
    ic = "exporter and importer flags from the industry code"
    return "\n".join([
        "Valid routes:",
        "1. The district books with the Northern profile smoothed over one, three or five months, scaled on the "
        "Eastern months by ratio of sums or least squares, from month 0 or 3, the Northern excess fitted from month "
        "18 or 24 (half-lives %s to %s months), on the bank-wide base with or without the business borrowers' dollar "
        "term: %s, %s per cent; the same books move."
        % ("%.1f" % S1["half-life lo"], "%.1f" % S1["half-life hi"], rr("district profile", "east"),
           rr("district profile", "north")),
        "2. The Northern excess as an exponential decay fitted by likelihood or by weighted least squares on its logged "
        "three-month means from any peak month from 17 to 30, or its log hazard ratio decaying from months 23 to 30, "
        "each passing the one-year back-test: %s per cent; the Northern district stays. Floors under the decay, holds "
        "and straight lines fail the likelihood test or the back-test." % rr("northern tail", "north"),
        "3. The business books at any window the likelihood test admits, shares over four or eight quarters, log or "
        "simple moves, age bins of one or three months, the fit from 2019, 2020 or 2021: %s, %s per cent; the "
        "same books move." % (rr("business", "trade"), rr("business", "agri")),
        "4. The young books with age bins of one or three months, 2026 or the mean of 2025 and 2026 held, the curve "
        "from every book or from the consumer books alone: %s, %s per cent; the same books move. Each young book's "
        "own forms on the curve are refused by the likelihood test." % (rr("young", "green"), rr("young", "online")),
        "Tempting wrong approaches:",
        "1. Each flood as a level shift from its month, held through 2027: %s per cent (stays) and %s (moves); the "
        "set becomes %s; holding only the Northern excess at its 2026 level gives %s (moves). Ruled out by the "
        "Northern flood's own months in the ledger: observed over expected in months 11 to 22 (%s) stands well above "
        "months 0 to 10 (%s) and falls to %s by months 45 to 47, and a hold fitted to December 2025 misses 2026 by %s "
        "standard errors."
        % (vs(lv, "east"), vs(lv, "north"), lst(RC["step 1 lost"]), p2(NT["holds"]["2026's level"]),
           p2(S1["northern oe 11 to 22"]), p2(S1["northern oe 0 to 10"]), p2(S1["northern oe 45 to 47"]),
           "%.1f" % abs(HB["z"])),
        "2. One sensitivity to the dollar per book: %s per cent (stays), %s; the set becomes %s; exporter and importer "
        "flags from the register's industry code instead give %s (stays) and %s. Ruled out by the 2022 data check: "
        "importers defaulted at %s times exporters after the 2021 fall, where the book-level fit predicts %s and the "
        "borrower-level fit %s."
        % (vs(bl, "agri"), vs(bl, "trade"), lst(RC["step 2 lost"]), vs(ic, "agri"), vs(ic, "trade"),
           p3(S2["importer over exporter 2022 observed"]),
           p3(S2["importer over exporter 2022 book-level fit"]), p3(S2["importer over exporter 2022 golden fit"])),
    ])


def main():
    doc = "\n".join([
        "# task34: which lending books move to lifetime expected-loss measurement at 31 December 2026", "",
        "## Tags", "",
        "**Domain:** Banking, Credit & Financial Risk (expected credit loss and allowance modeling).",
        "**Task type:** which books move to lifetime measurement under a filed staging test. **Analysis type:** "
        "Forecasting.", "",
        "## Final Recommendation", "", final(), "",
        "## Supplementary Questions", "", supplementary(), "",
        "## Step-by-Step", "", step1(), "", step2(), "", step3(), "", combine(), "",
        "## Alternative Answers / Paths", "", box(), ""])
    with open(os.path.join(TASK, "submission.md"), "w") as f:
        f.write(doc)


if __name__ == "__main__":
    main()
