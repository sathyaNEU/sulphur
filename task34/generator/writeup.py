"""submission.md from generator/figures.json: the answer blocks in the form of 2026-12-07, every figure emitted by
results.py, none typed.

    python3 task34/generator/writeup.py      -> writes task34/submission.md
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
F = json.load(open(os.path.join(HERE, "figures.json")))
FILES = WD.FILES
NAME = WD.BOOK_NAME


def n(x):
    return "{:,}".format(int(x))


def b(k):
    lo, hi = F["bands"][k]
    also = F["bands also"].get(k)
    if also:
        return "band %s to %s; or %s to %s where %s" % (lo, hi, also["band"][0], also["band"][1], also["where"])
    return "band %s to %s" % (lo, hi)


def ret(route, book):
    return F["route returns"][route][book]


def lst(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def main():
    c = F["counts"]
    R = F["routes"]
    I = F["inputs"]
    pick = F["call"]
    order = sorted(F["returns"], key=lambda k: -float(F["returns"][k]))
    lat = {k: F["route calls"]["lattice " + k] for k in ("S1", "S2", "S3")}
    lr = F["likelihood ratios"]
    oot = F["out of time 2025"]
    z = F["falsification"]["s3 zero years"]
    freed = F["freed triggers"]
    text = []
    w = text.append
    w("# task34: which lending book takes the 2027 growth allowance\n")
    w("## Tags\n")
    w("**Domain:** Banking, Credit & Financial Risk (expected credit loss and allowance modeling).")
    w("**Task type:** which lending book takes a year's growth allowance under a filed return-on-capital rule. "
      "**Analysis type:** Forecasting.\n")

    rc = F["route calls"]
    need = {"alone S1 history logit": "Personal loans", "alone S1 label shift held": "Personal loans",
            "alone S2 booked appraisal index": "Commercial real estate",
            "alone S2 national gap carried": "Commercial real estate",
            "alone S3 Vasicek fit to the rates": "Vehicle and equipment",
            "alone S3 raw dispersion": "Vehicle and equipment"}
    wrong = {k: (rc[k], v) for k, v in need.items() if rc[k] != v}
    assert not wrong, wrong
    assert pick == "Agriculture", pick
    w("## Final Recommendation\n")
    w("Give the 2027 growth allowance to Agriculture, not to Personal loans, Commercial real estate or Vehicle and "
      "equipment. Personal loans leads only when its 2027 default rate is read off the trigger history, Commercial "
      "real estate only when its collateral is valued on the appraisal index as booked or with the national gap "
      "carried onto it, and Vehicle and equipment only when the asset correlations are read off the spread of the "
      "books' annual default rates; with the 2026 trigger counts, the collateral at market value and the "
      "correlations net of counting noise, Agriculture earns the most in 2027 per dollar of credit capital.\n")

    sb = os.path.join(HERE, "stump_block.md")
    if os.path.exists(sb):
        # the Valid Stump answer (triage-runs), every quote checked against the saved response
        blk = open(sb).read().strip()
        run = " ".join(open(os.path.join(TASK, "runs", "run1.md")).read().split())
        for q in __import__("re").findall(r'"([^"]+)"', blk):
            assert q in run, q
        w("## How is each model stumped?\n")
        w(blk + "\n")

    w("## Supplementary Questions\n")
    w("### %s" % "growth_allowance_2027.xlsx")
    w("Opens on the allocation (the book that takes the allowance and each book's return with its inputs), then the "
      "consumer books' 2027 default rates, the collateral at market value, the asset correlations, the routes set "
      "aside, and notes.\n")
    w("1. Share of the personal and vehicle books' loans performing at 31 December 2026 that default during 2027, "
      "per cent:")
    w("   a. Personal loans %s per cent (%s)." % (F["F1"], b("F1")))
    w("   b. Vehicle and equipment %s per cent (%s)." % (F["F2"], b("F2")))
    w("2. Commercial real estate at today's market value:")
    w("   a. Loss per dollar of balance on a default, %s per cent of balance (%s)." % (F["F3"], b("F3")))
    w("   b. Move in local office market value since the end of 2022, %s per cent (%s)." % (F["F4"], b("F4")))
    w("3. Asset correlation, per cent:")
    w("   a. Agriculture %s per cent (%s)." % (F["F5"], b("F5")))
    w("   b. Commercial real estate %s per cent (%s).\n" % (F["F6"], b("F6")))
    w("### book_raroc_2027.csv")
    w("One row per book for the planning system: net margin, 2027 default rate, loss given default, expected credit "
      "loss, long-run default rate, asset correlation, credit capital, the return on credit capital and the "
      "allowance flag.\n")

    w("## Step-by-Step\n")
    w("**Independent step 1: the share of the personal and vehicle books' performing loans that default during 2027**")
    w("1. `%s` holds %s rows; %s rows a renewal re-keyed are marked superseded and come out, and the snapshot dated "
      "4 January 2021 is December 2020's. That leaves the December "
      "snapshots 2016 to 2025 with their twelve-month outcomes (%s personal and %s vehicle loan-snapshots) and the "
      "December 2026 snapshot of %s personal and %s vehicle loans with their four triggers and no outcome yet."
      % (FILES["panel"], n(c["panel_rows"]), n(c["superseded_rows"]), n(c["panel_history_loans"]["PER"]),
         n(c["panel_history_loans"]["VEH"]), n(c["panel_2026"]["PER"]), n(c["panel_2026"]["VEH"])))
    e25, o25 = float(oot["PER"][0]), float(oot["PER"][1])
    if abs(e25 - o25) <= 0.15 * o25:
        oot_txt = ("and it passes its own out-of-time check (fitted to the 2016 to 2024 snapshots, it expects %s "
                   "personal defaults from the December 2025 snapshot against %s)" % (oot["PER"][0], oot["PER"][1]))
    else:
        oot_txt = ("and its own out-of-time check already shows the trouble: fitted to the 2016 to 2024 snapshots, it "
                   "expects %s personal defaults from the December 2025 snapshot against %s, because it carries the "
                   "history's share of loans heading for default into a year whose share was different"
                   % (oot["PER"][0], oot["PER"][1]))
    w("2. The quick read carries the latest realized rate, the December 2025 snapshot's (Personal %s, Vehicle %s per "
      "cent); a logit on the four triggers fitted on the 2016 to 2025 snapshots and applied to the 2026 patterns files %s and %s "
      "per cent, %s. Both carry the history's share of loans heading for default into 2026, when the 2026 trigger "
      "counts say the share moved."
      % (R["F1"]["the 2026 realized rate carried"], R["F2"]["the 2026 realized rate carried"],
         R["F1"]["history logit"], R["F2"]["history logit"], oot_txt))
    crit = F["criterion"]
    pl = F["selection placebo"]
    s5 = F["selection at 5 per cent"]
    w("3. Holding each class's trigger rates at the history's and fitting only the 2026 share by EM on the 2026 "
      "pattern counts gives %s and %s per cent, but the 2026 counts reject holding them: freeing one trigger's two "
      "class rates at a time raises twice the 2026 log-likelihood by %s (dishonoured payment), %s (over limit), %s "
      "(delinquent elsewhere) and %s (deferral request) for Personal loans and by %s, %s, %s and %s for Vehicle and "
      "equipment."
      % (R["F1"]["label shift, every class rate held"], R["F2"]["label shift, every class rate held"],
         lr["PER"][0], lr["PER"][1], lr["PER"][2], lr["PER"][3], lr["VEH"][0], lr["VEH"][1], lr["VEH"][2],
         lr["VEH"][3]))
    def by_book(d):
        if d["PER"] == d["VEH"]:
            return "%s in both books" % lst(d["PER"])
        return "%s for Personal loans and %s for Vehicle and equipment" % (lst(d["PER"]) or "nothing",
                                                                           lst(d["VEH"]) or "nothing")
    sm = F["selection more"]
    dfr = "payment deferral request"
    assert all(sm[bk]["freed"] == freed[bk] + [dfr] for bk in ("PER", "VEH")), (sm, freed)
    assert all(float(sm[bk]["second gains"][dfr]) > float(pl[bk]["largest second gain"]) for bk in ("PER", "VEH"))
    assert all(float(sm[bk]["second gains"][dfr]) < float(crit[bk]) for bk in ("PER", "VEH"))
    assert all(s5[bk]["freed"] == sm[bk]["freed"] for bk in ("PER", "VEH"))
    w("4. Freed the triggers in turn, each the one whose freeing raises the likelihood most, while the gain clears "
      "the information criterion on the loans in the December 2026 snapshot (2 ln N: %s for Personal loans, %s for "
      "Vehicle and equipment) rather than the 5 per cent chi-square (5.99): the history's class rates are themselves "
      "estimates, and tested against the other nine years each December 2016 to 2025 would have a trigger freed in "
      "%d of %d personal and %d of %d vehicle years at 5.99, years in which nothing moved, and in none at the "
      "criterion (the largest single-trigger gain in any of them %s). The criterion frees the %s and nothing after it, "
      "and the 2026 share is fitted by EM with the freed trigger's class rates estimated on the 2026 counts, the "
      "other triggers' rates held at the 2016 to 2025 history's and the triggers independent within each class; "
      "freeing the %s as well (its gain after the first, %s for Personal loans and %s for Vehicle and equipment, is "
      "under the criterion but above the largest second gain in any history year, %s and %s) is also accepted, at "
      "%s and %s per cent (%s to %s and %s to %s across the history windows)."
      % (crit["PER"], crit["VEH"], pl["PER"]["five per cent"], pl["PER"]["years"], pl["VEH"]["five per cent"],
         pl["VEH"]["years"], max(pl["PER"]["largest gain"], pl["VEH"]["largest gain"], key=float),
         ("%s trigger in both books" % lst(freed["PER"])) if freed["PER"] == freed["VEH"] else
         "triggers %s" % by_book(freed), dfr, sm["PER"]["second gains"][dfr], sm["VEH"]["second gains"][dfr],
         pl["PER"]["largest second gain"], pl["VEH"]["largest second gain"], sm["PER"]["figure"],
         sm["VEH"]["figure"], sm["PER"]["range"][0], sm["PER"]["range"][1], sm["VEH"]["range"][0],
         sm["VEH"]["range"][1]))
    w("5. Result: share of the performing loans that default during 2027, Personal loans %s per cent (%s) and "
      "Vehicle and equipment %s per cent (%s).\n" % (F["F1"], b("F1"), F["F2"], b("F2")))

    fp = F["farmland pooled"]
    ap = F["appraisal basis"]
    w("**Independent step 2: commercial real estate loss on default and the local office move at market value**")
    w("1. `%s` holds %s loans (%s commercial, %s agricultural), each with its security's last full appraisal date "
      "and value and its balance at 31 December 2026; %s dates written before the 2019 system change are "
      "day/month/year, and the %s desk reviews record no new value, so each loan's value dates from its last full "
      "appraisal. `%s` gives the region's appraisal-based index by property type; `%s` the national appraisal-based "
      "and transaction-based indices and the Prairie farmland appraisal and sale-price series (%s revised period, "
      "latest release kept)."
      % (FILES["tape"], n(c["tape_rows"]), n(c["tape"]["CRE"]), n(c["tape"]["AGR"]), n(c["old_dates"]),
         n(c["desk_reviews"]), FILES["regional"], FILES["national"], n(c["revised_periods"])))
    w("2. Indexed on the regional appraisal index as booked, the commercial loss is %s per cent and local office "
      "values moved %s per cent since 2022Q4. Appraisal indices trail the market, but the repairs that come first do "
      "not fit: the national transaction-over-appraisal gap carried onto the local index gives %s and %s, because "
      "the national office market fell far less than the local one; the textbook reverse filter, which takes the "
      "smoothing share as one less the first-order autocorrelation of the regional index's quarterly returns, "
      "averaged over office, retail and industrial (a share of %s a quarter; %s with one autocorrelation pooled over "
      "the three), gives %s and %s (%s and %s pooled), because true values here carry momentum of their own and the "
      "filter takes it for smoothing."
      % (R["F3"]["booked appraisal index"], R["F4"]["booked appraisal index"], R["F3"]["national gap carried"],
         R["F4"]["national gap carried"], F["smoothing a"]["commercial textbook"],
         F["smoothing a"]["commercial textbook pooled"], R["F3"]["textbook reverse filter"],
         R["F4"]["textbook reverse filter"], R["F3"]["textbook reverse filter, pooled"],
         R["F4"]["textbook reverse filter, pooled"]))
    w("3. The national pair identifies the smoothing: each quarter the appraisal-based index moves a share of the way "
      "to the transaction-based one, fitted on the log levels 2006 to 2026 pooled over office, retail and "
      "industrial (%s of the gap a quarter; farmland %s on the Prairie pair from 2012, when it turns quarterly). "
      "One share for all four pairs from 2012 (%s) does not fit them: the commercial pairs alone give %s over those "
      "years and the farmland pair %s, an F statistic of %s on %d and %s degrees of freedom, and pooled it would put "
      "the commercial loss at %s and the agricultural at %s per cent. Unsmoothed the regional index at each share: "
      "each quarter's market level is the appraisal level less the carried part of the last quarter's, divided by "
      "the share."
      % (F["smoothing a"]["commercial"], F["smoothing a"]["farmland"], F["smoothing a"]["four pairs pooled from 2012"],
         F["smoothing a"]["commercial from 2012"], F["smoothing a"]["farmland"], fp["F"], fp["df"][0], fp["df"][1],
         fp["commercial loss pct"], fp["agricultural loss pct"]))
    w("4. Each loan's market value is its appraised value moved by the unsmoothed index from its appraisal quarter "
      "to 2026Q4; the loss is the balance less %s per cent of that value where positive (the %s per cent sale cost "
      "taken off), plus %s per cent of the balance for the workout, summed over the book and divided by the book's "
      "balance (Growth Framework sections 4.4 and 4.5). Reading each appraisal as sitting on the appraisal-based "
      "index at its date instead (its value times the unsmoothed level at 2026Q4 over the appraisal-based level at "
      "its quarter) gives %s per cent (%s to %s across the shares), inside the band."
      % (F["filed costs pct"]["value kept on a commercial sale"], F["filed costs pct"]["commercial sale"],
         F["filed costs pct"]["workout"], ap["figure"], ap["range"][0], ap["range"][1]))
    w("5. Result: commercial real estate loss per dollar of balance on a default, %s per cent (%s); local office "
      "market value %s per cent since the end of 2022 (%s).\n" % (F["F3"], b("F3"), F["F4"], b("F4")))

    w("**Independent step 3: the agriculture and commercial real estate books' asset correlations**")
    w("1. `%s` holds %s rows: an annual row per book and year 1990 to 2026 (Auto and Vehicle and equipment one "
      "book) and %s transfer rows already counted inside the annual rows. Agriculture has %s loan-years and %s "
      "defaults, Commercial real estate %s and %s; the long-run default rates are %s and %s per cent."
      % (FILES["record"], n(c["record_rows"]), n(c["transfer_rows"]), n(c["loan_years"]["AGR"]),
         n(c["defaults"]["AGR"]), n(c["loan_years"]["CRE"]), n(c["defaults"]["CRE"]),
         I["Agriculture"]["long-run default rate pct"], I["Commercial real estate"]["long-run default rate pct"]))
    sp = F["falsification"]["s3 spread"]
    zb = F["falsification"]["s3 zero years by book"]
    w("2. The field's fit reads each year's default rate as the book's conditional rate and takes the correlation "
      "from their spread on the probit scale (a year with no default floored at half a default, and the variance "
      "taken over the years as a population): Agriculture %s and Commercial real estate %s per cent. Most of that "
      "spread is counting noise: from 1990 to 2007 Agriculture held %s loans a year on average and its annual rates "
      "spread %s points, where binomial counting alone at that size gives %s; Commercial real estate held %s and "
      "spread %s points against %s. Commercial real estate also has %d years with no default and Agriculture %d, "
      "which a model that reads each year's rate as the book's own cannot produce; the binomial model fitted below "
      "expects %s and %s."
      % (R["F5"]["Vasicek fit to the rates"], R["F6"]["Vasicek fit to the rates"],
         sp["AGR"]["1990-2007"]["mean loans"], sp["AGR"]["1990-2007"]["spread pct"],
         sp["AGR"]["1990-2007"]["counting alone pct"], sp["CRE"]["1990-2007"]["mean loans"],
         sp["CRE"]["1990-2007"]["spread pct"], sp["CRE"]["1990-2007"]["counting alone pct"],
         round(float(zb["CRE"]["observed"])), round(float(zb["AGR"]["observed"])), zb["CRE"]["golden"],
         zb["AGR"]["golden"]))
    w("3. Fitted the one-factor model to the counts themselves: each year's defaults binomial on its loans at a rate "
      "set by the long-run threshold and the year's common factor, the factor standard normal, integrated by "
      "20-node adaptive Gauss-Hermite quadrature and maximized over the threshold and the factor loading.")
    w("4. Result: asset correlation, Agriculture %s per cent (%s) and Commercial real estate %s per cent (%s).\n"
      % (F["F5"], b("F5"), F["F6"], b("F6")))

    w("**Combine**")
    rows = []
    for k in order:
        i = I[k]
        rows.append("%s %s (net margin %s, expected loss %s, credit capital %s per cent of balance)"
                    % (k, F["returns"][k], i["net margin pct"], i["expected loss per dollar pct"],
                       i["credit capital per dollar pct"]))
    w("1. Each book's return is its net margin less its 2027 default rate times its loss given default, over its loss "
      "given default times the one-factor default rate of the book's worst year in a thousand less its long-run "
      "rate (Growth Framework section 3.2 and the capital clauses of section 4), the filed figures for the other "
      "books: %s." % "; ".join(rows))
    w("2. Each step left out: the history's trigger rates held give %s %s; the regional index's national gap gives "
      "%s %s; the Vasicek fit to the rates gives %s %s. Any two left out, or all three, hand the allowance to "
      "another book too."
      % (lat["S1"], ret("lattice S1", lat["S1"]), lat["S2"], ret("lattice S2", lat["S2"]), lat["S3"],
         ret("lattice S3", lat["S3"])))
    tm = F["tape margins"]
    assert tm["commercial alone"]["call"] == "Commercial real estate" and fp["call"] == "Commercial real estate"
    w("3. Every combination of the valid routes below, each step's route applied alike to every book it covers, "
      "files %s. The thinnest margin is %s over %s, %s, and the nearest any combination comes is %s. Two readings "
      "outside them would move it: Commercial real estate's net margin rebuilt from the tape's loan rates in place "
      "of the budget's gross yield (%s against %s per cent) lifts its return to %s, but the net margin is the one "
      "filed in the 2027 budget (Growth Framework section 4.12); and the farmland smoothing pooled with the "
      "commercial pairs hands the allowance to Commercial real estate at %s, a share the farmland pair's own fit "
      "refutes." % (pick, pick, F["margin"]["runner-up"], F["margin"]["golden gap"], F["margin"]["grid nearest gap"],
                    tm["tape rate pct"]["Commercial real estate"], tm["gross yield pct"]["Commercial real estate"],
                    tm["commercial alone"]["returns"]["Commercial real estate"],
                    fp["returns"]["Commercial real estate"]))
    w("")

    w("## Alternative Answers / Paths\n")
    hr = F["hint routes"]
    w("Valid routes:")
    w("1. The consumer books' 2027 share from the class pattern cells instead of independent triggers (with or "
      "without light smoothing of the cells), a 2016 to 2024, 2019 to 2025 or 2021 to 2025 history, the moved "
      "trigger left out of the fit, or the trigger logit's posteriors re-weighted to the 2026 share with the moved "
      "trigger left out (with or without interactions): Personal loans %s to %s, Vehicle and equipment %s to %s per "
      "cent (the moved trigger left out: %s and %s); same book."
      % (F["family range"]["F1"][0], F["family range"]["F1"][1], F["family range"]["F2"][0],
         F["family range"]["F2"][1], hr["moved trigger left out"]["PER"], hr["moved trigger left out"]["VEH"]))
    w("2. The %s's class rates freed as well after the first trigger's, on any of the history windows above: "
      "Personal loans %s to %s, Vehicle and equipment %s to %s per cent; same book."
      % (dfr, sm["PER"]["range"][0], sm["PER"]["range"][1], sm["VEH"]["range"][0], sm["VEH"]["range"][1]))
    wi = F["smoothing with an intercept"]
    f3 = sorted([F["family range"]["F3"][0], F["family range"]["F3"][1], wi["commercial loss pct"]], key=float)
    f4 = sorted([F["family range"]["F4"][0], F["family range"]["F4"][1], wi["office move pct"]], key=float)
    w("3. The smoothing share fitted on one or two of the three sectors, from 2010, 2014 or 2018, with the "
      "transaction index averaged over two quarters, with an intercept, or each sector's own national pair applied "
      "to its own regional index: commercial loss %s to %s per cent, office move %s to %s per cent; same book."
      % (f3[0], f3[-1], f4[0], f4[-1]))
    w("4. Each appraisal read as sitting on the appraisal-based index at its date, its value times the unsmoothed "
      "level at 2026Q4 over the appraisal-based level at its quarter, at any of those shares: commercial loss %s to "
      "%s per cent (%s at the pooled share), the office move unchanged; same book."
      % (ap["range"][0], ap["range"][1], ap["figure"]))
    w("5. The correlation by 10 or 40 nodes, a Laplace approximation or importance sampling, the mean held at the "
      "pooled rate, logit or complementary log-log links, beta-binomial, loan-weighted moments net of binomial "
      "variance (at the "
      "pooled or the fitted mean), or a variational Bayes fit at a flat prior: Agriculture %s to %s, Commercial real "
      "estate %s to %s per cent; same book."
      % (F["family range"]["F5"][0], F["family range"]["F5"][1], F["family range"]["F6"][0],
         F["family range"]["F6"][1]))
    w("")
    w("Tempting wrong approaches:")
    w("1. The consumer books' 2027 rate read off the history, the other steps as above: the logit on the triggers "
      "(Personal loans %s per cent, a return of %s) or label shift with every class rate held (%s per cent, %s). "
      "Personal loans then takes the allowance. A data check on the 2026 counts rules it out: freeing the "
      "dishonoured-payment trigger's class rates raises twice the log-likelihood by %s, against a criterion of %s "
      "and a largest gain of %s in any history year where nothing moved."
      % (R["F1"]["history logit"], ret("alone S1 history logit", "Personal loans"),
         R["F1"]["label shift, every class rate held"], ret("alone S1 label shift held", "Personal loans"),
         lr["PER"][0], crit["PER"], max(pl["PER"]["largest gain"], pl["VEH"]["largest gain"], key=float)))
    w("2. The commercial collateral on the booked index (loss %s per cent, Commercial real estate returns %s and "
      "takes the allowance) or with the national gap carried onto it (%s per cent, %s); or the asset correlations "
      "read off the spread of the annual rates (Agriculture %s per cent, Vehicle and equipment takes the allowance "
      "at %s). A data check rules them out: the national office market fell far less than the local one, so its gap "
      "understates the local smoothing, and Commercial real estate's %d years with no default cannot occur if each "
      "year's rate is read as the book's own."
      % (R["F3"]["booked appraisal index"], ret("alone S2 booked appraisal index", "Commercial real estate"),
         R["F3"]["national gap carried"], ret("alone S2 national gap carried", "Commercial real estate"),
         R["F5"]["Vasicek fit to the rates"], ret("alone S3 Vasicek fit to the rates", "Vehicle and equipment"),
         round(float(F["falsification"]["s3 zero years by book"]["CRE"]["observed"]))))
    with open(os.path.join(TASK, "submission.md"), "w") as fh:
        fh.write("\n".join(text).rstrip() + "\n")


if __name__ == "__main__":
    main()
