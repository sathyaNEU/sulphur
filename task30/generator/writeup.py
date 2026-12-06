"""submission.md: the four answer blocks, every figure from figures.json (and the counts the Step-by-Step carries).

    write(path, F, X)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import deliver  # noqa: E402

DEPOTS = ["Harnsea", "Colby Vale", "Thirlmoss", "Wexbourne", "Pennar", "Stowick"]


def n0(x):
    return "{:,.0f}".format(float(x))


def pc(x):
    return "%.2f" % abs(float(x))


def band(b):
    return "%s to %s" % (n0(b[0]), n0(b[1]))


def side(F, m):
    p = F["pct_of_line"][m]
    return "%s per cent %s" % (pc(p), "over" if p > 0 else "under")


def lst(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def write(path, F, X):
    H, L = F["hours"], F["lines"]
    rf, s1, s2 = F["reflex"], F["s1_lost"], F["s2_lost"]
    cls, ch = F["classes"], F["checks"]
    rej = F["rejected_hours_rebuilds"]
    out = []
    w = out.append
    w("# task30: Corvane Lift Services, engineer hours by depot in 2026")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** General Statistics & Data Science, Missing data, censoring & measurement error.")
    w("**Analytical objective:** Forecasting & Predictive Modeling.")
    w("")
    w("## Final Recommendation")
    w("")
    w("Wexbourne, Pennar and Stowick are short of their budgeted rosters in 2026: under the new visit schedule and the "
      "remote desk each needs more engineer hours than its budgeted engineers cover, while Harnsea, Colby Vale and "
      "Thirlmoss do not. This rejects the reading off the timesheet's booked hours per job and the close codes, which names Colby Vale short and leaves Pennar off.")
    w("")
    w("## Supplementary Questions")
    w("")
    w("### %s" % deliver.FILES["wb"])
    w("")
    w("First sheet: the call, then one row per depot with its budgeted engineers, roster cover, 2026 engineer hours, "
      "the gap to cover, short or not, the call-outs the desk will clear and the hours the planned visits will take, "
      "and the network's desk hours freed below; further sheets hold the 2026 build-up by depot, the fitted "
      "quantities and the checks.")
    w("")
    w("1. Each depot's engineer hours in 2026, under the new visit schedule and the remote desk together:")
    for i, m in enumerate(DEPOTS):
        w("   %s. %s: %s (band %s)." % ("abcdef"[i], m, n0(H[m]), band(F["hours_bands"][m])))
    w("2. The engineer hours the remote desk frees across the network in 2026: %s (band %s)." % (
        n0(F["freed"]), band(F["freed_band"])))
    w("")
    w("### %s" % deliver.FILES["deck"])
    w("")
    w("Three slides: the call first, with each depot's 2026 hours charted against its roster cover; then what the desk "
      "clears and what the planned visits take, by depot; then the readings that file a different call.")
    w("")
    w("## Critical Components")
    w("")
    w("1. In 2026 the remote desk will clear **%s** call-outs at Wexbourne (band **%s**) and **%s** at Pennar (band "
      "**%s**)." % (n0(F["c1"]["Wexbourne"]), band(F["c1_bands"]["Wexbourne"]), n0(F["c1"]["Pennar"]),
                    band(F["c1_bands"]["Pennar"])))
    w("2. In 2026 the planned visits will take **%s** engineer hours at Stowick (band **%s**) and **%s** at Colby Vale "
      "(band **%s**)." % (n0(F["c2"]["Stowick"]), band(F["c2_bands"]["Stowick"]), n0(F["c2"]["Colby Vale"]),
                          band(F["c2_bands"]["Colby Vale"])))
    w("")
    w("## Step-by-Step")
    w("")
    c = F["counts"]
    w("1. Linked the records. The timesheet's %s lines come to %s once the lines sent twice after a handheld resync "
      "are dropped (one line per job, engineer and date), one for each job in the job register; with the earlier "
      "depot codes mapped by the depot register they give %s engineer-days and %s site visits (one engineer at one "
      "site on one day). Each day's paid hours are the sum of its lines; its drive comes from the vehicle summary in "
      "whole minutes. Of the %s call-outs, %s are on gateway-connected lifts; each carries its close code, the parts "
      "the stores put on it (a van issue followed to the job it was moved to) and, where the gateway raised it, the "
      "fault event that raised it, read on the gateway's UTC clock against the ticket's local time." % (
          n0(F["timesheet_rows"]), n0(c["job lines"]), n0(c["engineer-days"]), n0(c["site visits"]),
          n0(F["callouts_total"]), n0(c["gateway call-outs"])))
    sh = F["controller_share"]
    fp = F["floor_places"]
    w("2. Counted the controller faults. No record of the cause is right on its own: the close code reads controller "
      "shares of %s by depot and the event class %s. The golden fits the three records together as latent classes by "
      "maximum likelihood: 4 classes, the gateway call-outs of 2023 to 2025 tabled by depot, each depot with its own "
      "class shares and its own close-code table, the parts and event tables shared across depots, %s iterations of "
      "the EM algorithm. The latent classes are fitted by EM to convergence with a floor of 0.01 of a count added at "
      "every M-step to each depot's class counts, to each cell of each depot's close-code table, and to each cell of "
      "the parts table and the event table as pooled over the six depots. The controller class's share is %s for %s "
      "(the class whose parts issue is most often a controller board). The same floor on each depot's own parts and "
      "event tables before pooling gives Wexbourne %s and Pennar %s cleared and %s hours freed; once on the observed "
      "table, %s, %s and %s. Three classes lose %s in twice the log likelihood on %s parameters; five gain %s on %s, "
      "and both AIC and BIC prefer four (%s and %s against %s and %s), with the five-class fit filing the same call. "
      "Freeing the parts and event tables by depot gains %s on %s parameters, not significant; one close-code table "
      "for every depot loses %s. Adding the call-outs off the gateway with one cause mix for lifts on and off it loses "
      "%s on %s parameters, so the gateway call-outs are fitted alone." % (
          ", ".join(pc(F["share_code"][m]) for m in DEPOTS), ", ".join(pc(F["share_event"][m]) for m in DEPOTS),
          n0(F["latent_fit"]["iterations"]), ", ".join("%.3f" % sh[m] for m in DEPOTS), lst(DEPOTS),
          "{:,.1f}".format(fp["depot"]["wexbourne"]), "{:,.1f}".format(fp["depot"]["pennar"]), n0(fp["depot"]["freed"]),
          "{:,.1f}".format(fp["table"]["wexbourne"]), "{:,.1f}".format(fp["table"]["pennar"]), n0(fp["table"]["freed"]),
          "{:,.1f}".format(F["classes_gain"]["K3_loss"]), F["classes_gain"]["K3_params"],
          "%.1f" % F["classes_gain"]["K5_gain"], F["classes_gain"]["K5_params"], n0(cls["K4"]["aic"]),
          n0(cls["K4"]["bic"]), n0(cls["K5"]["aic"]), n0(cls["K5"]["bic"]),
          "%.1f" % F["tables_freed"]["parts and event tables by depot"], F["latent_fit"]["freed_tables_parameters"],
          "{:,.1f}".format(F["tables_freed"]["one close-code table for every depot"]), "%.1f" % F["same_mix"]["loss"],
          F["same_mix"]["parameters"]))
    dc = F["desk_clears"]
    w("3. The call-outs the desk clears: 85 per cent of the schedule's 2026 call-outs on gateway-connected lifts that "
      "are controller faults, %s for %s. The close code read as the cause gives Wexbourne %s and Pennar %s." % (
          ", ".join(n0(dc[m]) for m in DEPOTS), lst(DEPOTS), n0(rf["desk_clears"]["Wexbourne"]),
          n0(rf["desk_clears"]["Pennar"])))
    vt, jh = F["visit_time"], F["job_hours_fleet"]
    ko = F["keyed_over_ten"]
    w("4. Measured what a site visit and a job take. The timesheet's line hours are each day's paid hours spread over "
      "its lines by standard times, or keyed by the engineer: of the %s engineer-days paid over ten hours, %s were "
      "keyed by the engineer, against %s of the other days. Either way travel and access sit inside every per-job "
      "figure. The golden fits, depot by depot and by "
      "ordinary least squares with no intercept, each engineer-day's paid hours less its drive from the vehicle "
      "summary on its site visits and its jobs by kind, then adds back the depot's drive per site visit (its drive "
      "hours over its site visits). Time per site visit: %s hours for %s. Hours per job, fleet mean: %s." % (
          n0(ko["days"]), "%.3f" % ko["share"], "%.3f" % ko["other"], ", ".join(pc(vt[m]) for m in DEPOTS),
          lst(DEPOTS), ", ".join("%s %s" % (k.lower(), pc(v)) for k, v in jh.items())))
    pl = F["planned"]
    w("5. The hours the planned visits take: the schedule's planned site visits times the time per site visit plus "
      "its planned jobs times the hours per job, %s for %s. The booked hours per job put Stowick at %s and Colby Vale "
      "at %s." % (", ".join(n0(pl[m]) for m in DEPOTS), lst(DEPOTS), n0(rf["planned"]["Stowick"]),
                  n0(rf["planned"]["Colby Vale"])))
    w("6. Each depot's 2026 hours: the planned-visit hours plus the call-outs the desk leaves, each attended on a site "
      "visit of its own (time per site visit plus a call-out's hours). Roster cover is budgeted engineers at 1,760 net "
      "hours each: %s for %s. Against it Wexbourne is %s, Pennar %s and Stowick %s; Harnsea is %s, Colby Vale %s and "
      "Thirlmoss %s. The hours the desk frees are the cleared call-outs at what a call-out takes, %s across the "
      "network." % (", ".join(n0(L[m]) for m in DEPOTS), lst(DEPOTS), side(F, "Wexbourne"), side(F, "Pennar"),
                    side(F, "Stowick"), side(F, "Harnsea"), side(F, "Colby Vale"), side(F, "Thirlmoss"),
                    n0(F["freed"])))
    td, se, ku = F["top_decile"], F["admission_se"], F["keyed_unweighted"]
    cuts = [("days paid over twelve hours left out", "no12"), ("the spread days only", "stdonly"),
            ("days paid over fourteen hours left out", "no14"), ("Huber weights", "huber"),
            ("the 1 to 99 per cent trim of paid hours", "pct199"), ("every depot pooled", "pool0")]
    zm = F["paid_hours_z_max"]
    w("7. Checked the estimates against the depots' own records. The share of gateway call-outs where the parts issue "
      "and the event class name one cause and the close code another is %s; the latent fit predicts %s of it and the "
      "close code read as the cause %s. Engineer-days at or above the ninetieth percentile of jobs per site visit "
      "(%s jobs a visit; %s days, %s per cent, because of ties) average %s paid hours; the golden fit predicts %s of "
      "that and booked lines %s. A rebuild of the hours fit is admitted when, at every depot, its predicted paid hours "
      "(each site visit at the depot's fitted time per site visit, its drive per site visit included, and each job "
      "at its fitted hours) "
      "over all of the depot's 2023 to 2025 engineer-days differ from the recorded paid hours by fewer than four "
      "standard errors, a standard error being the standard deviation of the golden fit's day residuals at that depot "
      "times the square root of its engineer-days: %s hours for %s. Refused on that test: %s; half pooling to the "
      "fleet (%s). On each depot's keyed days only, "
      "with no weights, a day's keyed hours of each job kind are regressed without an intercept on that kind's site "
      "visits (one coefficient, the time per site visit) and that kind's jobs (one coefficient per kind), the six "
      "kinds stacked; carried to all of the depot's days, that fit overstates recorded paid hours by %s to %s per "
      "cent (%s). The same fit with each keyed day weighted for how days come to be keyed is refused too: the weight "
      "is one over the share of days keyed in the day's tenth of paid hours over the standard times of its jobs "
      "(the tenths cut over all six depots' days together), and the fit files %s standard errors with hours per "
      "job taken as 70 per cent the depot's own and 30 per cent the fleet's (the fleet's from the same weighted "
      "fit on every depot's keyed days) and %s with each depot's hours per job its own. The latent fit's floor is in the battery at no floor, half a count, one count and two counts on the "
      "pooled tables, and at half a count and one count on each depot's own tables and once on the observed table. "
      "%s rebuilds of the two fits are admitted, and every one files the same three depots." % (
          ch["agreement observed"], "%.4f" % ch["agreement golden ratio"], "%.3f" % ch["agreement close code ratio"],
          "%.1f" % td["threshold"], n0(td["days"]), "%.1f" % td["share_pct"], "%.3f" % td["mean"],
          "%.4f" % ch["day hours golden ratio"], "%.3f" % ch["day hours booked ratio"],
          ", ".join(n0(se[m]) for m in DEPOTS), lst(DEPOTS),
          "; ".join("%s, %.1f standard errors" % (nm, zm[a]) for nm, a in cuts),
          "%.1f" % zm["pool50"],
          pc(ku["over_pct_lo"]), pc(ku["over_pct_hi"]),
          ", ".join("%s %s" % (m, pc(ku["by_depot"][m])) for m in DEPOTS),
          "%.1f" % zm["keyedw"], "%.1f" % zm["keyedw_own"], F["battery"]["admitted"]))
    w("8. Where the hurried reading goes wrong. Booked hours per job with the close code as the cause put Colby Vale "
      "%s and Pennar %s, naming %s. Fitting the cause and keeping booked hours still names %s (Colby Vale %s); fitting "
      "the hours and keeping the close code names %s (Pennar %s). Counting any controller sign as the cause with the "
      "hours fitted names %s (Pennar %s)." % (
          "%s per cent over its line" % pc(rf["pct"]["Colby Vale"]), "%s under" % pc(rf["pct"]["Pennar"]),
          lst(rf["call"]), lst(s2["call"]), "%s over" % pc(s2["pct"]["Colby Vale"]), lst(s1["call"]),
          "%s under" % pc(s1["pct"]["Pennar"]), lst(F["any_sign"]["call"]),
          "%s under" % pc(F["any_sign"]["pct"]["Pennar"])))
    w("9. No other conclusion survives: every admitted rebuild of the two fits files Wexbourne, Pennar and Stowick; "
      "each reading that drops either measurement files a different set and fails a check on the depots' own "
      "records.")
    w("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
