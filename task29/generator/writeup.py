"""submission.md from figures.json: Tags, Final Recommendation, Supplementary Questions, Critical Components and
Step-by-Step (the stump answer goes in after the platform's runs). Every figure is read from figures.json."""
import os

NAME = {"branch": "branch", "online": "online", "broker": "broker", "comparison": "comparison site",
        "motor": "motor dealer", "retail": "retail partner"}
CAP = {"branch": "Branch", "online": "Online", "broker": "Broker", "comparison": "Comparison site",
       "motor": "Motor dealer", "retail": "Retail partner"}
CH = ["branch", "online", "broker", "comparison", "motor", "retail"]
PART = ["comparison", "motor", "retail"]
WORD = {4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}


def c(n):
    return "{:,}".format(n)


def f2(x):
    return "%.2f" % x


def f3(x):
    return "%.3f" % x


def f1(x):
    return "%.1f" % x


def cls_of(x, lines):
    return "over limit" if x >= lines[1] else ("over trigger" if x >= lines[0] else "within appetite")


def nearest_line(F):
    """The variant battery's closest approach to any channel's trigger or limit: (gap, channel, kind, line)."""
    best = None
    for m, vals in F["family"].items():
        for kind, ln in zip(("trigger", "limit"), F["lines"][m]):
            d = min(abs(v - ln) for v in list(vals) + [F["rate"][m]])
            if best is None or d < best[0]:
                best = (d, m, kind, ln)
    assert abs(best[0] - F["margin_to_line"]) < 0.0015, (best, F["margin_to_line"])
    return best


def independence(F):
    """Each component with another step lost, or both others, read in every frame the made steps can be rebuilt in:
    stated in words, since those figures move with the frame while staying inside the band."""
    fr, band = F["frames"], F["band"]
    own = {"branch": "S1", "online": "S2", "broker": "S3"}
    for m, s_ in own.items():
        for k, v in fr.items():
            if s_ not in k.split("+"):
                assert band[m][0] <= v[m][0] and v[m][1] <= band[m][1], (m, k, v[m], band[m])
    return ("Each critical component stays inside its band whenever its own step is made, whichever of the other "
            "two steps is lost, and with both lost.")


def rng1(lo, hi):
    """A lost-step figure that moves with the frame, as the tenths it spans."""
    a, b = f1(lo), f1(hi)
    return a if a == b else "%s to %s" % (a, b)

def write(path, F):
    r, b, L, call = F["rate"], F["band"], F["lines"], F["call"]
    r1 = F["rate_1dp"]
    rt, sg = F["routes"], F["singles"]
    k = F["counts"]
    ck = F["check"]
    rv = ck["rivals"]
    lat = F["lattice"]
    near = nearest_line(F)
    cv = F["conventions"]
    reflex = rt["reflex"]
    cz = F["closures"]
    pop, rr = cz["population"], cz["ratio"]

    def line_txt(m):
        if call[m] == "over limit":
            return "over its %s limit" % f2(L[m][1])
        if call[m] == "over trigger":
            return "over its %s trigger, under its %s limit" % (f2(L[m][0]), f2(L[m][1]))
        return "within appetite, under its %s trigger" % f2(L[m][0])

    out = []
    out.append("# task29: Northmere Financial, channel credit default under Lending Standard 2027\n")
    out.append("## Tags\n")
    out.append("**Domain:** Banking, Credit & Financial Risk, Credit scoring & underwriting.")
    out.append("**Analytical objective:** Forecasting & Predictive Modeling.\n")

    out.append("## Final Recommendation\n")
    out.append(
        "Under Lending Standard 2027, branch (%s per cent against a %s trigger), online (%s against %s) and broker "
        "(%s against %s) go over their triggers and motor dealer goes over its limit (%s against %s), while "
        "comparison site (%s) and retail partner (%s) stay within appetite. This rejects the reference book read on "
        "its recorded fields, which puts branch within appetite at %s and the other five channels over their limits, "
        "because it prices the 560 to 619 band at the approved referrals' rate, counts unconfirmed application fraud "
        "as credit default and tests affordability on income as introducers submitted it.\n" % (
            f1(r1["branch"]), f2(L["branch"][0]), f1(r1["online"]), f2(L["online"][0]), f1(r1["broker"]),
            f2(L["broker"][0]), f1(r1["motor"]), f2(L["motor"][1]), f1(r1["comparison"]), f1(r1["retail"]),
            f1(F["routes_1dp"]["reflex"]["branch"])))

    out.append("## Supplementary Questions\n")
    out.append("### ls27_channel_default_forecast.xlsx\n")
    out.append("First sheet: six rows, one per channel, with the 2027 credit default rate in per cent, its band, the "
               "trigger, the limit and the appetite call, and a bar chart of rate against trigger and limit; the "
               "backup sheets carry the 2027 book, the refer band by underwriter, the fraud share by cell, the "
               "introducers' income conventions, the checks and the other readings.\n")
    out.append("1. Each channel's 2027 credit default rate, per cent, beside its appetite call:")
    for i, m in enumerate(CH):
        out.append("   %s. %s %s per cent (band %s to %s), %s." % ("abcdef"[i], CAP[m], f3(r[m]), f3(b[m][0]),
                                                                  f3(b[m][1]), line_txt(m)))
    out.append("")
    out.append("### ls27_credit_risk_committee.pptx\n")
    out.append("Five slides; the first leads with the four channels over trigger or limit (motor dealer %s over "
               "its %s limit; branch %s, online %s and broker %s over their triggers) and the two within appetite "
               "(comparison site %s, retail partner %s); one slide each on the refer band, application fraud, "
               "introducers' income and the checks.\n" % (f1(r1["motor"]), f2(L["motor"][1]), f1(r1["branch"]),
                                                          f1(r1["online"]), f1(r1["broker"]), f1(r1["comparison"]),
                                                          f1(r1["retail"])))

    out.append("## Critical Components\n")
    out.append("1. Branch's 2027 credit default rate is **%s per cent** (band **%s to %s**), over its %s trigger." % (
        f3(r["branch"]), f3(b["branch"][0]), f3(b["branch"][1]), f2(L["branch"][0])))
    out.append("2. Online's 2027 credit default rate is **%s per cent** (band **%s to %s**), over its %s trigger." % (
        f3(r["online"]), f3(b["online"][0]), f3(b["online"][1]), f2(L["online"][0])))
    out.append("3. Broker's 2027 credit default rate is **%s per cent** (band **%s to %s**), over its %s trigger.\n" % (
        f3(r["broker"]), f3(b["broker"][0]), f3(b["broker"][1]), f2(L["broker"][0])))

    out.append("## Step-by-Step\n")
    steps = [
        "Assembled the reference book: `applications_2024_2025.csv` holds %s rows, of which %s are repeats "
        "inside 120 days (Credit Policy 2024, section 2.4), leaving %s first applications, their ids carrying a "
        "channel prefix from the March 2025 release while the other records cite the bare number; "
        "`loan_accounts.csv` holds %s rows, the June 2025 bookings delivered twice, "
        "leaving %s standard loans and %s credit-or-fraud defaults on the Statement's 90-day flag; "
        "`hub_decisions.csv` holds %s referrals (%s approved, %s declined) across %s underwriters, two reissued ids "
        "told apart by `underwriter_rota.csv`; `starter_loans.csv` holds %s Starter Loans; "
        "`fraud_investigations.csv` holds %s cases, %s confirmed. The records run to %s, the investigations "
        "register's latest closure, every account still active or in collections carrying all twelve months of "
        "days past due; the latest standard loan was booked on %s and the latest Starter Loan on %s, so every "
        "reference loan's twelve loan months are closed." % (
            c(k["applications_rows"]), c(k["repeat_rows"]), c(k["first_applications"]), c(k["loan_rows"]),
            c(k["standard_loans"]), c(k["standard_defaults"]), c(k["referrals"]), c(k["approved"]),
            c(k["declined"]), k["underwriters"], c(k["starter_loans"]), c(k["investigations"]),
            c(k["confirmed"]), F["dates"]["last_closure"], F["dates"]["last_standard"], F["dates"]["last_starter"]),
        "Re-decided every first application as the Standard does (score %d and over; %d to %d in branch, "
        "comparison site, motor dealer and retail partner; %d per cent of income on both bases) and read the book "
        "on its recorded fields, the hurried route: the refer band at the approved referrals' rate, confirmed fraud "
        "removed, income as submitted files branch %s within appetite and online %s, broker %s, comparison site "
        "%s, motor dealer %s and retail partner %s over their limits, and a hold-out of the same book reproduces "
        "it, so that check cannot tell it from the truth." % (
            F["score_bands"][2], F["score_bands"][0], F["score_bands"][1], F["cap_pct"], f3(reflex["branch"]),
            f3(reflex["online"]), f3(reflex["broker"]), f3(reflex["comparison"]), f3(reflex["motor"]),
            f3(reflex["retail"])),
        "Income against the verification basis (broker): %s customers applied twice inside 120 days through two "
        "sources, the Credit Hub second on %s; solving every source's convention jointly over that web of pairs "
        "with the Northmere basis at zero, thin introducers drawn to their type, puts %d of %d brokers %d log "
        "points or more above the basis (customer scatter %s), and each introducer loan then carries its chance of "
        "passing %d per cent on the basis: broker's 2027 rate is %s, where income as submitted files %s, one "
        "haircut from the Credit Hub pairs %s, the Hub pairs alone %s, and each introducer's recorded ratios read "
        "against the direct channels' %s, since an introducer's customers do not carry the direct channels' "
        "commitments." % (
            c(k["pairs"]), c(k["pairs_hub_second"]), cv["broker"]["high"], cv["broker"]["n"], F["conv_threshold"],
            f3(F["scatter"]), F["cap_pct"], f3(r["broker"]), f3(lat["S3"]["broker"]),
            f3(sg["S3 one haircut"]["broker"]), f3(sg["S3 hub-checked pairs"]["broker"]),
            f3(sg["S3 introducer ratios against the direct channels"]["broker"])),
        "Application fraud among recorded defaults (online): the register opens cases only on defaults with "
        "fewer than two instalments paid on loans of CAD %s or more and on applications linked to four or more "
        "others, so a two-profile mixture of instalments paid before default (credit from branch and broker single "
        "applications by score band, fraud from the linked rings), fitted by channel, linked class and score band, "
        "puts fraud at %s per cent of the online book against %s confirmed: online's 2027 rate is %s, where "
        "confirmed fraud only files %s, a cut at fewer than two instalments %s and the investigations' "
        "confirmation rate carried %s." % (
            c(F["big_cad"]), f2(F["fraud_est"]["online"]), f2(F["fraud_conf"]["online"]), f3(r["online"]),
            f3(lat["S2"]["online"]), f3(sg["S2 one payment or fewer"]["online"]),
            f3(sg["S2 confirmation rate carried"]["online"])),
        "The 560 to 619 band with every referral approved (branch): no declined referral holds a standard loan "
        "and the Starter Loan is a fifth of the amount on weekly instalments, but the Hubs allocate by rota, so per "
        "referral the standard-loan defaults plus a ratio times Starter accounts two or more behind (grossed up for "
        "take-up of %s, %s, %s and %s) must be the same for every underwriter; fitted across %d underwriters with "
        "approval shares of %s to %s it is %s (jackknife standard error %s), and the band defaults at %s per cent "
        "in branch against the %s its approved referrals show (comparison site %s, motor dealer %s, retail partner "
        "%s): branch's 2027 rate is %s, where the approved referrals' rate files %s, the declines at their Starter "
        "default rate %s, at their Starter arrears rate %s and the six most lenient underwriters' approvals %s." % (
            f3(F["takeup"]["branch"]), f3(F["takeup"]["comparison"]), f3(F["takeup"]["motor"]),
            f3(F["takeup"]["retail"]), k["underwriters"], f3(F["approval_share"]["min"]),
            f3(F["approval_share"]["max"]), f3(F["ratio"]), "%.4f" % F["ratio_se"], f2(F["refer_rate"]["branch"]),
            f2(F["approved_rate"]["branch"]), f2(F["refer_rate"]["comparison"]), f2(F["refer_rate"]["motor"]),
            f2(F["refer_rate"]["retail"]), f3(r["branch"]), f3(lat["S1"]["branch"]),
            f3(sg["S1 starter default rate"]["branch"]), f3(sg["S1 starter arrears rate"]["branch"]),
            f3(sg["S1 six most lenient, approvals only"]["branch"])),
        "Carried the three estimates together into the partner channels, where a channel's rate is its expected "
        "genuine defaults over its expected genuine accounts under the Standard, each account counted by its "
        "chance of being genuine times its chance of passing the %d per cent test on the verification basis and "
        "the refer band's accounts at the fitted refer rate: comparison site %s, motor dealer %s and retail "
        "partner %s. The fraud share and the two-book ratio are fitted on those same weights, because the "
        "accounts the Standard drops are not like the ones it keeps: confirmed frauds pass on the verification "
        "basis with chance %s against the other defaults' %s (z %s), so the mixture's fraud share among the "
        "defaults the 2027 book keeps is %s against %s among those it drops (comparison site, motor dealer and "
        "retail partner in that order); and the ratio is %s on the referrals weighted as the 2027 book against "
        "%s on the referrals as recorded (z %s), and in the partner channels %s of the dropped referrals' Starter "
        "loans fell two instalments behind against %s of the kept." % (
            F["cap_pct"], f3(r["comparison"]), f3(r["motor"]), f3(r["retail"]),
            ", ".join(f3(pop[m]["conf"]) for m in PART), ", ".join(f3(pop[m]["other"]) for m in PART),
            ", ".join(f1(pop[m]["z"]) for m in PART), ", ".join(f3(pop[m]["kept"]) for m in PART),
            ", ".join(f3(pop[m]["dropped"]) for m in PART), f3(rr["kept"]), f3(rr["recorded"]), f2(rr["z"]),
            f3(rr["arrears_dropped"]), f3(rr["arrears_kept"])),
        "Checked each fit on the random half of the book it did not use, in standard errors: the two books' total "
        "per referral, lenient less strict underwriters, %s; the share of online defaults with four or more "
        "instalments paid, %s; the same customer's income gap between the brokers ranked highest and lowest, %s; "
        "the sum %s sits under %s (chi-square, three degrees of freedom, 95 per cent), against %s for the declines "
        "at their Starter default rate, %s at their arrears rate, %s for the approved referrals' rate, %s for a "
        "cut at fewer than two instalments, %s for confirmed fraud only and %s for income as submitted." % (
            f2(ck["f1"]), f2(ck["f2"]), f2(ck["f3"]), f2(ck["golden"]), f2(ck["critical_95"]),
            f1(rv["S1 raw (the declined at their starter-loan rate)"]),
            f1(rv["S1 over (the declined at their starter loans' arrears rate)"]),
            f1(rv["S1 lost (the approved loans' rate for everyone referred)"]),
            f1(rv["S2 cut (two payments or fewer is fraud)"]), f1(rv["S2 lost (confirmed fraud only)"]),
            "{:,.1f}".format(rv["S3 lost (income at face value)"])),
        "Rebuilt the three estimates under %d defensible variants of their conventions: every one files the same "
        "call, the nearest figure %s from a line (%s against its %s %s), the %d stacked rebuilds and the %s "
        "corners with every switch pushed one way hold every call too, and the ratio moved two standard errors "
        "either way puts branch at %s and %s. Five other rebuilds are refused by the files: one fraud share for "
        "the defaults the book keeps and drops and the ratio on the referrals as recorded (the figures above); "
        "one fraud share for a whole channel (likelihood ratio %s to %s on %d degrees of freedom against a share "
        "for each linked class and score band); the frauds taken out of the defaults and the accounts at full "
        "weight (it leaves %s of the partner channels' %s defaults with a weight under zero); and one Starter "
        "take-up for every channel (the four take-ups above differ, chi-square %s on 3 degrees of freedom)." % (
            F["n_variants"], f2(near[0]), NAME[near[1]], f2(near[3]), near[2], F["stacks"]["n"],
            WORD[len(F["corners"])], f2(F["perturb"]["-2"]["branch"]), f2(F["perturb"]["+2"]["branch"]),
            "{:,.0f}".format(min(cz["linked classes"]["lr"].values())),
            "{:,.0f}".format(max(cz["linked classes"]["lr"].values())), cz["linked classes"]["df"],
            c(cz["negative"]["n"]), c(cz["negative"]["of"]), "{:,.0f}".format(cz["take-up"]["chi_channels"])),
        "Placed each rate against the Risk Appetite Statement 2027, section 4: branch, online and broker over "
        "trigger, motor dealer over limit, comparison site and retail partner within appetite.",
    ]
    for i, s in enumerate(steps, 1):
        out.append("%d. %s" % (i, s))
    out.append("")
    fr = F["frames"]
    for lost_, m in (("S1", "branch"), ("S2", "online"), ("S3", "broker")):
        assert fr[lost_][m][2] and abs(fr[lost_][m][1] - fr[lost_][m][0]) < 0.02, (lost_, m, fr[lost_][m])
    for lost_ in ("S2", "S3"):
        assert all(fr[lost_][m][2] and fr[lost_][m][0] >= L[m][1] for m in PART), (lost_, fr[lost_])
    assert cls_of(lat["S1"]["branch"], L["branch"]) == "within appetite"
    assert cls_of(lat["S2"]["online"], L["online"]) == cls_of(lat["S3"]["broker"], L["broker"]) == "over limit"
    out.append(
        "No other conclusion survives. Each reading that keeps one record as it stands scores %s or more on the "
        "same check and files a different wrong call: with the refer band at the approved referrals' rate and the "
        "other two steps made, branch is %s, within appetite; with confirmed fraud only, online is %s and "
        "comparison site, motor dealer and retail partner run %s, %s and %s, all over their limits; with income as "
        "submitted, broker is %s and the three partner channels run %s, %s and %s, all over their limits. %s" % (
            f1(min(rv.values())), f2(lat["S1"]["branch"]), f2(lat["S2"]["online"]),
            rng1(*fr["S2"]["comparison"][:2]), rng1(*fr["S2"]["motor"][:2]), rng1(*fr["S2"]["retail"][:2]),
            f2(lat["S3"]["broker"]), rng1(*fr["S3"]["comparison"][:2]), rng1(*fr["S3"]["motor"][:2]),
            rng1(*fr["S3"]["retail"][:2]), independence(F)))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
