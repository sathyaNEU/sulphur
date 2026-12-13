#!/usr/bin/env python3
"""submission.md for ag_task12 architecture 9, every figure from generator/figures.json.

Blocks in the platform's order: Tags, Final Recommendation, Supplementary Questions, Step-by-Step, Alternative
Answers / Paths. The Valid Stump? answer (How is each model stumped?) is added by /triage-runs after the runs."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world  # noqa: E402
import sim  # noqa: E402

LOTS = sim.LOTS


def lot(l):
    return "Lot %s" % l[1]


def full(l):
    return "Lot %s (%s)" % (l[1], sim.LOT_NAMES[l])


def wl(items):
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def p2(v):
    return "%.2f" % v


def p1(v):
    return "%.1f" % v


def per_lot(F, key, fmt, unit=""):
    return ", ".join("%s %s%s" % (lot(l), fmt(F[key]["golden"][l]), unit) for l in LOTS)


def route_lots(F, key, route, fmt):
    return ", ".join("%s %s" % (lot(l), fmt(F[key][route][l])) for l in LOTS)


def counts_line(F, f):
    c = F["counts"][f]
    return "%s (%s rows; %s repeated ids and %s voided, superseded, withdrawn or cancelled rows out; %s used)" % (
        f, format(c["raw"], ","), format(c["repeated_ids"], ","), format(c["status_excluded"], ","),
        format(c["kept"], ","))


def write(F):
    C = F["c_lot"]
    bid, dec = F["call_bid"], F["call_decline"]
    s1, s2, s3 = F["s1"], F["s2"], F["s3"]
    b = F["bands"]
    L = []
    L += ["## Tags", "Domain: Banking, Credit & Financial Risk (banking-credit-financial-risk)",
          "Subdomain: Expected Credit Loss Provisioning (expected-credit-loss-provisioning)",
          "Analysis Type: Opportunity Sizing & Decision Support (opportunity-sizing-decision)", ""]

    # ---------------------------------------------------------------- Final Recommendation
    rec = ("Bid for %s; do not bid for %s." % (wl(lot(l) for l in bid), wl(lot(l) for l in dec)))
    lines = []
    for l in LOTS:
        lines.append("%s: probability of default %s%%, loss given default %s%%, exposure at default AUD %s million, "
                     "against a Schedule A contribution of AUD %s million" % (
                         full(l), p2(F["pd"]["golden"][l]), p1(F["lgd"]["golden"][l]), p1(F["ead"]["golden"][l]),
                         p2(C[l])))
    L += ["## Final Recommendation",
          rec + " Lots 1 and 3 fail the term sheet's bid rule because their FY2028 expected credit loss runs above "
          "their Schedule A contribution; the other four lots stay below theirs. FY2028 figures by lot: "
          + "; ".join(lines) + ".", ""]

    # ---------------------------------------------------------------- Supplementary Questions
    L += ["## Supplementary Questions", "", "### %s" % world.GOLDEN_XLSX,
          "Workbook opening on the Bid Call tab (call, six-lot table, headroom against Schedule A), then PD FY2028, "
          "LGD FY2028, EAD FY2028, Held-out Checks, Specification Range, Record Reconciliation and Notes.", ""]
    for n, (key, title, fmt, unit) in enumerate((
            ("pd", "FY2028 probability of default by lot (percent)", p2, "%"),
            ("lgd", "FY2028 loss given default by lot (percent)", p1, "%"),
            ("ead", "FY2028 exposure at default by lot (AUD millions)", p1, "")), 1):
        L.append("%d. %s:" % (n, title))
        for k, l in enumerate(LOTS):
            lo, hi = b[key][l]
            if key == "ead":
                L.append("%s. %s: AUD %s million (band AUD %s million to AUD %s million)." % ("abcdef"[k], full(l), fmt(F[key]["golden"][l]),
                                                                         fmt(lo), fmt(hi)))
            else:
                L.append("%s. %s: %s%s (band %s%s to %s%s)." % ("abcdef"[k], full(l), fmt(F[key]["golden"][l]), unit,
                                                                 fmt(lo), unit, fmt(hi), unit))
        L.append("")

    # ---------------------------------------------------------------- Step-by-Step
    c = F["counts"]
    L += ["## Step-by-Step", "", "Independent step 1: FY2028 probability of default by lot"]
    L.append("1. Load %s, %s, %s, %s and %s; FY2027 settlement statistics cover 1 July 2026 to the cut-off and the "
             "tape revenue is the FY2026 review (term sheet clause 4.2)." % (
                 counts_line(F, world.PANEL), counts_line(F, world.SETTLE), counts_line(F, world.FORWARDS),
                 world.MACRO, counts_line(F, world.TAPE)))
    L.append("2. For each borrower-year build the signed net FX share (export receipts less import payments over "
             "the borrower's annual revenue in that year's review; FY2027 nine-month flows are annualised by 12/9 "
             "over the tape revenue, and a borrower with no FY2026 settlement year carries its annualised FY2027 "
             "share) and its forward cover ratio from the panel. A logit on lot, division, log revenue, GDP growth, "
             "cash rate change and the TWI log change, without any FX exposure term, gives %s (percent)."
             % route_lots(F, "pd", "hurried", p2))
    L.append("3. Add the interaction net FX share x (1 - cover) x TWI log change. Its coefficient is %.3f. Refit "
             "without FY2016 and FY2021 (a large fall and a large rise in the TWI) and predict the default-rate gap "
             "between net exporters (net share above 8%% of revenue) and net importers (below -8%%) in those two "
             "years: the mean absolute miss against the observed gap is %.2f pp, against %.2f pp with no FX term, "
             "%.2f pp with division-level TWI terms and %.2f pp with unsigned FX turnover." % (
                 s1["coef"]["net FX share x (1 - cover) x TWI log change"], s1["falsification"]["golden"],
                 s1["falsification"]["pooled"], s1["falsification"]["division"], s1["falsification"]["unsigned"]))
    L.append("4. Score FY2028 with Schedule B (TWI log change %.4f), the tape revenue, FY2026 net FX shares "
             "(annualised FY2027 flows for borrowers with no FY2026 year) and only "
             "the forward cover maturing after 30 June 2027, since Nordbrandt wrote no forwards after 30 September "
             "2026 and Coralhaven offers none (clause 3.2): limit-weighted cover falls from %s in FY2026 to %s over "
             "FY2028. Lot PD is the facility-limit-weighted mean." % (
                 s1["twi_log_change_fy28"], ", ".join("%s %.0f%%" % (lot(l), 100 * s1["fy26_cover"][l]) for l in LOTS),
                 ", ".join("%s %.0f%%" % (lot(l), 100 * s1["fy28_cover_in_force"][l]) for l in LOTS)))
    L.append("Result: FY2028 probability of default %s." % ", ".join(
        "%s %s%% (band %s%% to %s%%)" % (lot(l), p2(F["pd"]["golden"][l]), p2(b["pd"][l][0]), p2(b["pd"][l][1]))
        for l in LOTS))
    L.append("")

    L.append("Independent step 2: FY2028 loss given default by lot")
    L.append("1. Load %s, %s, %s, %s and the tape; costs are 3.5%% of price plus AUD 15,000 and each FY2028 default "
             "is sold twelve months after its default month, so sale months run July 2028 to June 2029 (clause 3.3)."
             % (counts_line(F, world.VALUATIONS), counts_line(F, world.REALISATIONS), world.CRE_INDEX,
                world.CRE_PROJ))
    L.append("2. Join %s receiver sales to the valuation trail before default. Realised LGD on limit by property "
             "type, carried to each lot's mix, gives %s (percent); one haircut on the indexed latest valuation gives "
             "%s." % (format(s2["n_disposals"], ","), route_lots(F, "lgd", "hurried", p1),
                      route_lots(F, "lgd", "rigorous", p1)))
    L.append("3. Model the sale price, indexed back to the latest valuation's month and divided by that valuation, "
             "as exp(-ageing x years from the latest valuation before default to the sale month) x (b1 + b2 x "
             "previous over latest valuation), the previous ratio at 1 where no earlier valuation exists; fit by "
             "least squares with both sides multiplied by latest over origination valuation, ageing on a 0.0005 "
             "grid. Sale over fresh value b1 + b2 is %.4f, weight on the fresh view 1 + b2/b1 is %.3f, ageing %.4f "
             "a year. Fitted on sales before July 2022 and tested on sales from July 2023, the absolute value of the "
             "mean log of actual over predicted price is %.4f, against %.4f for one haircut (the fitting sales' "
             "median sale over indexed latest valuation) and %.4f for the indexed origination valuation with its "
             "median ratio." % (s2["phi"], s2["w"], s2["ageing_per_year"],
                                s2["falsification"]["golden"], s2["falsification"]["indexed_haircut"],
                                s2["falsification"]["origination_indexed"]))
    L.append("4. Unwind each current latest valuation to its fresh view where an earlier valuation exists (%.0f%% "
             "of current facilities), index it to each sale month on the CRE projection, apply the ageing, sale "
             "ratio and costs, and take the shortfall below limit. Lot LGD is the facility-limit-weighted mean." %
             (100 * s2["anchored_share_current"]))
    L.append("Result: FY2028 loss given default %s." % ", ".join(
        "%s %s%% (band %s%% to %s%%)" % (lot(l), p1(F["lgd"]["golden"][l]), p1(b["lgd"][l][0]), p1(b["lgd"][l][1]))
        for l in LOTS))
    L.append("")

    L.append("Independent step 3: FY2028 exposure at default by lot")
    L.append("1. Load %s, %s, %s (by platform and consuming system), %s, the pilot readout memo and the tape." % (
        counts_line(F, world.DEFAULTED), counts_line(F, world.CONSENTS), world.FEEDLOG, world.PILOT))
    cn = F["review_routes"]["connection_nil"]
    L.append("2. Drawdown share to default is (drawn at default less drawn twelve months before) over (limit less "
             "drawn twelve months before). Each lot's mean drawdown share over defaults from July 2021 gives %s "
             "(AUD M). History by connection (connected borrowers take the mean share of feed-on connected defaults "
             "in their division, the rest the never-connected division mean) plus the 2024 pilot effect (withheld "
             "less control mean share among connected pilot-arm defaults whose six-month window touched March 2024 "
             "to January 2025, %.4f) gives %s." % (
                 route_lots(F, "ead", "hurried", p1), s3["pilot_effect"], route_lots(F, "ead", "rigorous", p1)))
    L.append("3. Regress drawdown share on LedgerLink connection (consent granted by the default month), the share "
             "of the six months before default with the feed delivered to every system, the share with collections "
             "alerts withheld and division. The Tallyo outage stopped the feed to every system; Tallyo-connected "
             "defaults whose six window months all sat in it (%d) draw %.4f more than feed-on connected defaults "
             "(every window month delivered, no alert withheld). Coefficients: connected %.4f, feed delivered "
             "%.4f, alerts withheld %.4f. Refit without the outage defaults and predict their mean drawdown share: "
             "the miss is %.4f, against %.4f for history plus pilot and %.4f for lot history." % (
                 s3["n_full_overlap"], s3["delta_full_overlap"], s3["coef"]["connected"],
                 s3["coef"]["feed delivered share"], s3["coef"]["collections alerts withheld share"],
                 s3["falsification"]["golden"], s3["falsification"]["pilot"], s3["falsification"]["history"]))
    L.append("4. Consents lapse at completion and no LedgerLink data reaches Coralhaven in FY2028 (clause 3.5), so "
             "score every current facility with feed share and alert share at nil, keeping the connection term, "
             "since the premium persists once the feed stops: the outage defaults, connected but fed to no system, "
             "drew %.3f, which the never-connected level misses by %.3f; EAD is drawn at cut-off plus the predicted "
             "share of undrawn limit, capped at limit, summed by lot." % (cn["outage_observed"], cn["outage_miss"]))
    L.append("Result: FY2028 exposure at default %s." % ", ".join(
        "%s AUD %s million (band AUD %s million to AUD %s million)" % (lot(l), p1(F["ead"]["golden"][l]), p1(b["ead"][l][0]),
                                                 p1(b["ead"][l][1])) for l in LOTS))
    L.append("")

    lat = F["lattice"]
    thin = min(LOTS, key=lambda l: abs(F["headroom"][l]))
    L.append("Combine")
    L.append("1. Expected credit loss is PD x LGD x EAD at full precision (clause 2.2): %s, against Schedule A %s." % (
        ", ".join("%s AUD %.3f million" % (lot(l), F["ecl"]["golden"][l]) for l in LOTS),
        ", ".join("%s AUD %s million" % (lot(l), p2(C[l])) for l in LOTS)))
    L.append("2. Bid where expected credit loss is below contribution: %s; decline %s. The thinnest margin is %s, "
             "AUD %.3f million from its line." % (wl(lot(l) for l in bid), wl(lot(l) for l in dec), lot(thin),
                                           abs(F["headroom"][thin])))
    L.append("3. Dropping step 1 alone bids %s; step 2 alone bids %s; step 3 alone bids %s. Across %s combinations of "
             "the defensible specifications (PD %d, LGD %d, EAD %d) the call changes in %d." % (
                 wl(lot(l) for l in lat["S1"]["bid"]), wl(lot(l) for l in lat["S2"]["bid"]),
                 wl(lot(l) for l in lat["S3"]["bid"]), format(F["cartesian"]["total"], ","),
                 F["cartesian"]["n_variants"][0], F["cartesian"]["n_variants"][1], F["cartesian"]["n_variants"][2],
                 F["cartesian"]["flips"]))
    L.append("")

    # ---------------------------------------------------------------- Alternatives
    fam = F["family"]

    def span(key, fmt):
        return ", ".join("%s %s to %s" % (lot(l), fmt(b[key][l][0]), fmt(b[key][l][1])) for l in LOTS)

    L += ["## Alternative Answers / Paths", "", "Valid routes:",
          "1. PD with the panel window started later, a probit or complementary log-log link, FY2026 or FY2027 "
          "settlement shares, no cash rate term, no lot effects, or other hold-out years for the check: PD inside "
          "%s (percent); the call holds." % span("pd", p2),
          "2. LGD with the ratio or log form of the two-valuation regression, trimmed, post-2014 or anchored-only "
          "disposals, ageing clocked from the last valuation in another way, and defaults sold at the window's "
          "middle month instead of spread across it: LGD inside %s (percent); the call holds." % span("lgd", p1),
          "3. EAD with five or seven month feed windows, later or earlier default samples, lot effects, no division "
          "effects, interior records only, a Huber refit, the outage difference read directly, or pilot-window "
          "defaults dropped: EAD inside %s (AUD M); the call holds." % span("ead", p1),
          "4. Any combination of the above: %s combinations, %d change the call." % (
              format(F["cartesian"]["total"], ","), F["cartesian"]["flips"]), "",
          "Tempting wrong approaches:"]
    rr = F["routes"]["rigorous"]["bid"]
    f1, f2, f3 = F["s1"]["falsification"], F["s2"]["falsification"], F["s3"]["falsification"]
    L.append("1. Lot history throughout (each lot's default rate drift with no FX exposure term, realised LGD by "
             "property type, each lot's own recent drawdown share): every lot looks well inside its contribution "
             "and the run bids %s. It reads the past book, not FY2028: the stronger Schedule B dollar (TWI 61.5 to "
             "67.9) hits unhedged net exporters once the forwards run off, revaluations trail a falling market, and "
             "drawdown rises when the feed stops. It is ruled out by the held-out checks: it misses the exporter less "
             "importer default-rate gap in FY2016 and FY2021 by %.2f pp (golden %.2f) and the defaults whose window "
             "sat in the Tallyo outage by %.3f (golden %.3f)." % (
                 wl(lot(l) for l in F["lattice"]["S1+S2+S3"]["bid"]), f1["pooled"], f1["golden"], f3["history"],
                 f3["golden"]))
    L.append("2. Careful standard methods (division-level TWI sensitivity, one indexed haircut on the latest "
             "valuation, the 2024 pilot read as the feed's effect): bids %s. The pilot withheld only collections "
             "alerts while the limit engine and covenant watch still read the feed, so it understates what losing "
             "the feed does. It is ruled out by the held-out checks: %.2f pp against %.2f on the FX gap, %.4f against "
             "%.4f on sales from July 2023, %.3f against %.3f on the outage defaults." % (
                 wl(lot(l) for l in rr), f1["division"], f1["golden"], f2["indexed_haircut"], f2["golden"],
                 f3["pilot"], f3["golden"]))
    tf = F["review_routes"]["turnover_fx"]
    L[-1] = L[-1] + (
        " Two near readings fail the same way. Net FX share over FX turnover (receipts less payments over "
        "receipts plus payments) rather than revenue gives coefficient %.2f, PD %s (percent) and bids %s; it is "
        "ruled out by the data, since with both scalings in one logit the turnover term carries z %.1f against "
        "%.1f for the revenue term. The connection term set to nil because consents lapse at completion gives EAD "
        "%s (AUD M), Lot 3 expected credit loss AUD %.3f million against AUD %s million, and bids %s; it is ruled "
        "out by the Tallyo outage, the pack's own spell with the feed reaching no system, where the %d connected "
        "defaults whose whole window sat in it drew %.3f, which the never-connected level misses by %.3f against "
        "%.3f for the golden, so the premium belongs to the borrower and survives the loss of the feed." % (
            tf["coef"], ", ".join("%s %s" % (lot(l), p2(tf["pd"][l])) for l in LOTS),
            wl(lot(l) for l in tf["bid"]), tf["joint_z_turnover"], tf["joint_z_revenue"],
            ", ".join("%s %s" % (lot(l), p1(cn["ead"][l])) for l in LOTS), cn["ecl"]["L3"], p2(C["L3"]),
            wl(lot(l) for l in cn["bid"]), cn["n_outage"], cn["outage_observed"], cn["outage_miss"],
            cn["outage_miss_golden"]))
    L.append("")
    path = os.path.join(world.TASK_DIR, "submission.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("submission.md written (%d lines)" % len(L))


if __name__ == "__main__":
    write(json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8")))
