"""submission.md, the answer blocks, written from figures.json alone: the tags, the Final Recommendation (the call and
what it rejects, no figure), the Supplementary Questions (the six actions and the sixteen graded figures with their
ranges, grouped by file), the Step-by-Step (Independent step 1 to 3, each ending on its result, then Combine with the
expected credit loss, the independence as figures and why no other conclusion survives) and the Alternative Answers /
Paths box. Every number is formatted from a figures.json value; none is typed."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS = ["Variable owner-occupier", "First home", "Construction and land", "Investor", "Rural and lifestyle",
         "Eastlake legacy"]
IO_BOOKS = ["First home", "Construction and land", "Investor", "Rural and lifestyle"]
KEY = {"voo": "Variable owner-occupier", "fhb": "First home", "con": "Construction and land", "inv": "Investor",
       "rur": "Rural and lifestyle", "est": "Eastlake legacy"}
CODE_OF = {v: k for k, v in KEY.items()}
WB, CSV = "allowance_review_2026-12-31.xlsx", "book_allowance_2026-12-31.csv"
# CR-POL-14 6.4, quoted word for word (docs.py files it; checks.py reads it back through three extractors)
Q64A = ("The loss on a default is the expected shortfall of the price the security would fetch at a mortgagee sale, "
        "taken as a distribution about the security's indexed valuation")
Q64B = ("Loss rates realised on past cases, whether by segment or from a fitted model of realised losses, are evidence "
        "for those parameters and are not themselves carried to the performing book")
# the two-stage specifications (core.TWO_STAGE, in order) as the box's list names them
TS_SHORT = {"covariates at default, logit, linear severity": "the model as stated",
            "a probit for the chance of a shortfall": "the probit",
            "log loan-to-value squared added": "the log loan-to-value squared",
            "valuation age read at the sale": "valuation age at the sale",
            "region alone, no term for units": "region alone",
            "every settled sale, not the resolved cohorts": "every settled sale",
            "loan-to-value indexed to the sale month": "loan-to-value indexed to the sale month",
            "valuation age and loan-to-value both at the sale": "both at the sale",
            "loan-to-value by valuation age added": "loan-to-value by valuation age",
            "the size of a shortfall fitted in logs": "the size in logs",
            "no valuation age": "no valuation age",
            "no valuation age, log loan-to-value squared added": "no valuation age with the square"}


def n0(x):
    return "{:,.0f}".format(x)


def f1(x):
    return "{:,.1f}".format(x)


def f4(x):
    return "%.4f" % x


def f3(x):
    return "%.3f" % x


WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def nw(n):
    return WORDS[n] if 0 <= n < len(WORDS) else n0(n)


def pr(x):
    """a range [lo, hi] at three decimals"""
    return "%s to %s" % (f3(x[0]), f3(x[1]))


def pp(x):
    """a range [lo, hi] of per cent of carried at one decimal"""
    return "%s to %s" % (f1(x[0]), f1(x[1]))


def ranged(F, pre, b):
    lo, hi = F[pre + "_band"][b]
    return "%s %s (range %s to %s)" % (b, f3(F[pre][b]), f3(lo), f3(hi))


def listing(items):
    return ", ".join(items[:-1]) + " and " + items[-1] if len(items) > 1 else items[0]


def words(call):
    return {"release": "release", "hold": "hold", "top up": "top up"}[call]


def blocks(F):
    D, B = F["derived"], F["backup"]
    act = F["call"]
    up = [b for b in BOOKS if act[b] == "top up"]
    rel = [b for b in BOOKS if act[b] == "release"]
    hold = [b for b in BOOKS if act[b] == "hold"]
    # the Final Recommendation's rejected reading, as the figures file it: every step read off its own history
    reflex = dict(zip(BOOKS, [a.split(": ")[1] for a in F["lattice"]["S1+S2+S3"]["answer"]]))
    assert [b for b in BOOKS if reflex[b] != act[b]] == ["Variable owner-occupier", "Investor", "Eastlake legacy"] \
        and (reflex["Variable owner-occupier"], reflex["Investor"], reflex["Eastlake legacy"]) == ("top up", "release", "release"), reflex
    L = []
    w = L.append
    w("# Home lending allowance review at 31 December 2026")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** Banking, Credit & Financial Risk, Expected credit loss & allowance modeling.")
    w("**Analytical objective:** Forecasting & Predictive Modeling.")
    w("")
    # ------------------------------------------------------------------------------------------------ 1
    w("## Final Recommendation")
    w("")
    w("Top up the allowance on %s, release it on %s, and hold it on %s. Reading 2027 straight off the books' default "
      "and loss history is rejected: it would top up Variable owner-occupier and release Investor and Eastlake "
      "legacy, on a record written before today's instalments in advance, before the 2027 wave of interest-only "
      "conversions and on younger valuations than the books now rest on." % (listing(up), listing(rel), listing(hold)))
    w("")
    # ------------------------------------------------------------------------------------------------ 2
    w("## Supplementary Questions")
    w("")
    w("### %s" % WB)
    w("")
    w("First sheet: each book's action with its 2027 expected credit loss and the allowance carried, and a chart of "
      "the books against the amount carried with the 80 and 120 per cent lines; then one backup sheet for each "
      "estimate below.")
    w("")
    w("1. The action on each book's allowance at 31 December 2026:")
    for i, b in enumerate(BOOKS):
        w("   %s. %s: %s." % ("abcdef"[i], b, words(act[b])))
    w("2. The 2027 default rate of principal-and-interest loans by book, per cent of performing balance:")
    w("   a. %s." % "; ".join(ranged(F, "pd_pi", b) for b in BOOKS[:3]))
    w("   b. %s." % "; ".join(ranged(F, "pd_pi", b) for b in BOOKS[3:]))
    w("3. The 2027 default rate of interest-only loans by book, per cent of performing balance:")
    w("   a. %s." % "; ".join(ranged(F, "pd_io", b) for b in IO_BOOKS[:2]))
    w("   b. %s." % "; ".join(ranged(F, "pd_io", b) for b in IO_BOOKS[2:]))
    w("4. The loss given default by book, per cent of balance:")
    w("   a. The four books secured on metropolitan property: %s." % "; ".join(ranged(F, "sev", b) for b in BOOKS[:4]))
    w("   b. The two books secured on regional property: %s." % "; ".join(ranged(F, "sev", b) for b in BOOKS[4:]))
    w("")
    w("### %s" % CSV)
    w("")
    w("One row per book and repayment type, ten in all, in the policy's schedule layout: book code, book, repayment "
      "type, performing balance, twelve-month default rate and loss given default as above, expected credit loss, "
      "allowance carried and action.")
    w("")
    # ------------------------------------------------------------------------------------------------ 3
    st = B["state"]
    fit = B["fitted"]
    g = {x["months"]: x for x in B["refused_one_resume"]["groups"]}
    fm = F["first_miss_check"]
    op = B["over_payers"]
    bl = op["by_line"]
    k_same = 0
    while k_same < len(bl["dollars"]) and bl["standing"][k_same] == op["standing"]:
        k_same += 1
    assert k_same >= 3 and bl["dollars"][1] == 0.02, bl          # 1.5 cents, the rule's 2 cents and wider agree

    def line_words(d):
        return "%g cents" % (100 * d) if d < 1 else ("1 dollar" if d == 1 else "%g dollars" % d)
    sweep = "every line from %s to %s gives the same count" % (line_words(bl["dollars"][0]),
                                                               line_words(bl["dollars"][k_same - 1]))
    if k_same < len(bl["dollars"]):
        sweep += "; " + ", ".join("%s at %s" % (n0(n), line_words(d))
                                  for d, n in zip(bl["dollars"][k_same:], bl["standing"][k_same:]))
    oc = {r["kind"]: r for r in op["after_cut"]}
    w("## Step-by-Step")
    w("")
    w("### Independent step 1: The 2027 default rate of principal-and-interest loans, by book")
    w("")
    w("1. Rebuilt one row per loan and month from `servicing_tape_2022_2026.csv` (repeated rate-change rows dropped, "
      "legacy status codes mapped, Eastlake loans joined across their re-key on `loan_register.csv`) and replayed "
      "`payment_exceptions_ledger.csv` on it: a loan stops in a month whose value dates carry an instalment not "
      "received (MIS) or a direct debit dishonoured (DDD) that no re-presented debit cleared (RPC), neither one "
      "reversed (REV), resumes in its first month with neither, and redraws on each unreversed RDW. "
      "%s principal-and-interest loans perform at "
      "31 December 2026; %s performing loans have stopped paying, %s still shown current."
      % (n0(D["pi_loans"]), n0(F["r1_panel"]["stopped_loans"]), n0(st["stopped_shown_current"])))
    w("2. The hurried route, each book's twelve-month default rate of principal-and-interest loans on the December "
      "2021 to 2025 cohorts, weighted by balance, files Variable owner-occupier at %s per cent. That record "
      "predates today's advances: %s per cent of %s standard variable borrowers hold one or more instalments ahead "
      "(mean %.2f), drawn down before arrears start."
      % (f3(F["step1_routes"]["hurried"]["Variable owner-occupier"]), f1(D["advance_share_pct"]),
         n0(st["variable_loans"]), st["advance_mean"]))
    po = B["payouts"]
    assert all(abs(po[b]["book_2023_26"] - B["fitted"]["payout_by_book"][b]) < 1e-9 for b in po), po
    assert all(po[b]["io_2022"] is None or po[b]["io_2022"] > 3 * po[b]["io_2023_26"] for b in po), po
    w("3. Fitted on the tape and ledger a monthly chance of stopping by book, with multipliers of %.2f and %.2f for "
      "grades 1 and 3, %.2f for standing over-payers and %.2f for borrowers already behind, and a resume rate by "
      "months stopped (%s of %s resumed in the first month, %s of %s in the second). A standing over-payer is a "
      "standard variable loan whose repayment instruction, in some month on the tape, sat more than two cents above "
      "the instalment due and more than two cents from the highest instalment due the tape had shown for that loan "
      "up to that month (%s): %s of today's %s "
      "standard variable loans, while %s hold an instruction above today's instalment, most only because the 2026 "
      "cuts left it where it was. Those stop at the base rate: from August to December 2026, %d stops in %s of their "
      "loan-months paying on time against %.1f expected at the base rate and %.1f under the over-payer multiplier, "
      "and %d stops by standing over-payers in %s against %.1f under it. A loan also leaves by paying out: each "
      "book's monthly payout rate is the share of its loan-months from January 2023 to December 2026 that end in a "
      "payout, both repayment types (%s to %s, %s on Construction and land); interest-only loans paid out at %s to %s "
      "a month in 2022, while they were rolled into new terms, and at their book's principal-and-interest rate since "
      "(Construction and land %s against %s)."
      % (fit["grade"][0], fit["grade"][2], fit["over_payer"], fit["behind"], n0(g["1"]["resumed"]),
         n0(g["1"]["stopped"]), n0(g["2"]["resumed"]), n0(g["2"]["stopped"]), sweep, n0(op["standing"]),
         n0(op["variable_loans"]), n0(op["instruction_above"]), oc["cut_only"]["stops"],
         n0(oc["cut_only"]["loan_months"]), oc["cut_only"]["expected_base"], oc["cut_only"]["expected_multiplier"],
         oc["standing"]["stops"], n0(oc["standing"]["loan_months"]), oc["standing"]["expected_multiplier"],
         f4(min(po[b]["book_2023_26"] for b in po if b != "con")),
         f4(max(po[b]["book_2023_26"] for b in po if b != "con")),
         f4(po["con"]["book_2023_26"]),
         f3(min(po[b]["io_2022"] for b in po if po[b]["io_2022"] is not None)),
         f3(max(po[b]["io_2022"] for b in po if po[b]["io_2022"] is not None)),
         f4(po["con"]["io_2023_26"]), f4(po["con"]["pi_2023_26"])))
    pn = B["pinned_no_gain"]
    assert pn["others_same"], pn
    w("4. Ran each loan through 2027 from its own advance, months stopped and arrears at balance-date settings, "
      "since the policy has \"the standard variable rate, the dwelling price indices and each customer's repayment "
      "instruction are held at their levels at the reporting date for the twelve months\" (section 7.1): each direct "
      "debit stays where it stands, so a loan paying above its instalment keeps adding to its advance (every "
      "instruction reset to the instalment due, which the clause does not allow, puts Variable owner-occupier at "
      "%s per cent of the amount carried). %d replications, seed %d. Check: of the %d first stops (a stop month after a month without "
      "one) from January 2025 to October 2026 on standard variable loans holding one instalment or more in advance "
      "at the end of the month before, %d reached default "
      "(%d days past due) within five months, or by 31 December 2026 if sooner; the model fitted on months to "
      "December 2024 expects %.1f, the tape's roll rate %.1f." % (
          f1(D["refused_pct"]["reset_to_due_voo"]), F["seeds"]["replications_step1"], F["seeds"]["simulation"], fm["n"], fm["observed"],
          D["days_past_due"],
          fm["predicted"], F["first_miss_roll"]))
    w("5. Result: the 2027 default rate of principal-and-interest loans, per cent of performing balance: %s."
      % "; ".join(ranged(F, "pd_pi", b) for b in BOOKS))
    w("")
    cy = {c["year"]: c for c in B["conversions_by_year"]}
    cs = B["conv_by_stepup"]
    w("### Independent step 2: The 2027 default rate of interest-only loans, by book")
    w("")
    w("1. From `loan_register.csv` and the tape, %s interest-only loans perform at 31 December 2026, staying in their "
      "line for life (CR-POL-14, section 5.1). Expiry dates put %s of them into conversion in 2027, against %s "
      "conversions in 2025 (loans still on the tape in the month their interest-only period ended); with `variable_rate_history.csv` the product terms give "
      "a mean step-up of %.3f in 2027 against %.3f, %.3f and %.3f for the tape's conversions of 2023, 2024 and 2025."
      % (n0(D["io_loans"]), n0(cy[2027]["loans"]), n0(cy[2025]["loans"]), cy[2027]["stepup_mean"],
         cy[2023]["stepup_mean"], cy[2024]["stepup_mean"], cy[2025]["stepup_mean"]))
    assert all(0.25 < cy[y]["stepup_mean"] / cy[2027]["stepup_mean"] < 0.42 for y in (2024, 2025)), cy   # "a third"
    w("2. The hurried route, each book's twelve-month default rate of interest-only loans on the December 2021 to "
      "2025 cohorts, weighted by balance, files Investor at %s per cent: every year it learns from converted fewer loans than 2027 "
      "will, those of 2024 and 2025 at a third of today's step-up, so the 2027 wave is seen and left as a "
      "sensitivity." % f3(F["step2_routes"]["hurried"]["Investor"]))
    assert all(cy[y]["loans"] < cy[2027]["loans"] for y in (2022, 2023, 2024, 2025, 2026)), cy
    fa, fl, fo = cs["forms"]["as_filed"], cs["forms"]["loglin"], cs["forms"]["one_effect"]
    assert not fa["refused"] and fo["refused"] and fl["refused"], (fa, fl, fo)
    w("3. Fitted the chance of stopping after conversion jointly on step-up and months since conversion: %.1f per "
      "unit of step-up (two standard errors %.1f), decaying over %.1f months. Checked on the first twelve months "
      "after each conversion (interest-only loans paying on time and not behind at the end of the month before, "
      "January 2022 to December 2026, the step-up at the rate in force at the end of the conversion month): by "
      "step-up %s, the stops run %s against %s expected under this fit, %.1f standard errors at most. One effect "
      "whatever the step-up, refitted in this stop model, expects %s there (%.1f standard errors off) and files "
      "Investor %s; a rate ratio log-linear in the step-up expects %s (%.1f off) and files Investor %s."
      % (fit["conv_A"], D["conv_A_2se"], fit["conv_tau"], ", ".join(cs["bands"]), ", ".join(map(str, cs["stops"])),
         ", ".join("%.1f" % e for e in fa["expected"]), fa["worst_se"], ", ".join("%.1f" % e for e in fo["expected"]),
         fo["worst_se"], f3(B["refused_timing_only"]["rate"]["inv"]), ", ".join("%.1f" % e for e in fl["expected"]),
         fl["worst_se"], f3(B["refused_loglin"]["rate"]["inv"])))
    io_ = B["io_instruction"]
    assert (io_["at_due"] == io_["loan_months"] and io_["below_due"] == 0 and io_["rises_at_due"] == io_["rises"]
            and io_["conversions_at_due"] == io_["conversions"] > 0 and io_["cuts_at_due"] == io_["cuts"]), io_
    w("4. Followed each performing interest-only loan month by month through 2027, its conversion at its expiry date "
      "with the instalment over %d years at the rate held at its balance-date level and the direct debit moving to "
      "the new instalment, as an interest-only loan's does: on the tape its repayment instruction is its instalment "
      "due in all %s of its loan-months, through %s rises (%s of them conversions) and %s cuts. The stop, resume "
      "and payout rates are fitted on the same tape; %d replications on seed %d."
      % (25, n0(io_["loan_months"]), n0(io_["rises"]), n0(io_["conversions"]), n0(io_["cuts"]),
         F["seeds"]["replications_step2"], F["seeds"]["simulation"]))
    hz = B["hazard_io"]
    ob = F["off_basis"]
    ir = ob["inv_room"]
    assert ir["one_hazard_low13_pct"] >= 80.0 and ir["io_rate_at_80"] < F["pd_io_band"]["Investor"][0], ir
    h0, h1 = hz["check"][0], hz["check"][1]
    hinv = [hz["rate"][f]["inv"] for f in ("B", "C", "D")]
    npo = [B["refused_no_payouts"]["rate"][f]["con"] for f in ("B", "C", "D")]
    w("5. Check: defaults fitted directly instead, a Poisson hazard on the %s interest-only loan-months of 2022 to 2026 "
      "(%s defaults) with terms for book, grades 1 and 3 and months since conversion (0 to 5, 6 to 11, 12 to 23, 24 "
      "to 59, 60 on), each loan then followed through 2027 with its book's payout rate (the share of the book's loan-months of "
      "2023 to 2026 that end in a payout), lands inside the ranges when "
      "the step-up's effect is held to the first two years after conversion, decays with months since conversion "
      "(over %.0f months, the best fit) or is fitted band by band (Investor %s to %s). One effect for every month "
      "since conversion is refused: in months 24 to 59 after the conversion month (a default being a month the tape "
      "shows in default, the step-up at the rate in force at the end of the conversion month) it expects %.1f "
      "defaults at step-ups to %.2f and %.1f above %.2f, against %d and %d recorded, and files Investor %s, %s per "
      "cent of the amount carried (%s with the lowest rebuilds of steps 1 and 3), still a hold: Investor reaches the 80 "
      "per cent line only at an interest-only rate of %s per cent with the other figures as reviewed, %s with those "
      "lowest rebuilds. A loan repaid in 2027 leaves the count "
      "(section 5.2, loans reaching default), so the payouts stay in; left out, Construction and land reads %s to %s."
      % (n0(hz["loan_months"]), n0(hz["defaults"]), hz["tau"], f3(min(hinv)), f3(max(hinv)), h0["one_effect_expects"],
         h0["stepup_to"], h1["one_effect_expects"], h1["stepup_from"], h0["defaults"], h1["defaults"],
         f3(B["refused_one_hazard"]["rate"]["inv"]), f1(ir["one_hazard_pct"]), f1(ir["one_hazard_low13_pct"]),
         f3(ir["io_rate_at_80"]), f3(ir["io_rate_at_80_low13"]), f3(min(npo)), f3(max(npo))))
    w("6. Result: the 2027 default rate of interest-only loans, per cent of performing balance: %s."
      % "; ".join(ranged(F, "pd_io", b) for b in IO_BOOKS))
    w("")
    sf = B["shortfall"]
    ages = sorted(sf[k]["age"] for k in sf if k != "est")
    sg = {x["years"]: x for x in B["stray_by_gap"]}
    sv = B["severity_fit"]
    tc = B["table_cuts"]
    assert tc["resolved_cases"] == B["resolved"]["cases"], (tc["resolved_cases"], B["resolved"]["cases"])
    w("### Independent step 3: The loss given default, by book")
    w("")
    w("1. The basis is the policy's: \"%s\", and \"%s\" (CR-POL-14, section 6.4). Indexed each security's latest "
      "valuation in `valuation_register.csv` to 31 December 2026 on its region's series in `dwelling_price_index.csv` "
      "(section 6.3): weighted by balance, Eastlake legacy's securities were last valued %.1f years ago, against %.1f "
      "to %.1f years on the other books. The realised loss on the %s cases in `collections_recoveries.db` that "
      "defaulted by June 2024, every exit on file (%s of them sold), the write-offs over the balances at default (a "
      "reinstated case at nil) by region and by loan-to-value at default (the balance over the latest valuation "
      "indexed to the default month) cut at %s, a band of fewer than %d cases taking its region's rate, applied to "
      "today's loans at their indexed loan-to-value, would file Eastlake legacy at %s per cent: a loss rate realised "
      "on past cases, which section 6.4 takes as evidence for the parameters below and does not carry to the "
      "performing book."
      % (Q64A, Q64B, sf["est"]["age"], ages[0], ages[-1], n0(B["resolved"]["cases"]), n0(B["resolved"]["sales"]),
         listing(["%g" % x for x in tc["lvr_cuts"]]), tc["min_cases"],
         f3(F["step3_routes"]["hurried"]["Eastlake legacy"])))
    w("2. Measured the stray on %s repeat valuations (a same-day repeat taken once): the mean squared log gap to the "
      "indexed earlier value rises from %.4f under three years apart to %.4f at eleven and over. Least squares of the "
      "squared gap on years apart, a slope for each class over one intercept (twice the valuer's error variance), "
      "gives the valuer's error variance %.4f and the stray %.4f a year for regional dwellings against %.4f and %.4f "
      "metropolitan. One sale spread for each class whatever the valuation's age fails that table and files Eastlake "
      "legacy %s." % (
          n0(B["counts"]["repeat_valuations"]), sg["0-3"]["mean_sq"], sg["11+"]["mean_sq"], D["valuer_error_var"],
          sv["stray_var_per_year"][2], sv["stray_var_per_year"][0], sv["stray_var_per_year"][1],
          f3(B["refused_one_spread"]["sev"]["est"])))
    sc, rm = B["sale_clock"], B["ratio_month"]
    mx, rd = B["refused_clock_mixed"]["sev"], B["refused_ratio_default"]["sev"]
    sal = [f["values"]["Eastlake legacy"] for f in F["step3_family"] if f["label"].startswith("the spread read from the sales")]
    cl = [f["values"] for f in F["step3_family"] if f["label"] == "the cure share on every case closed by the balance date"]
    assert len(cl) == 1 and abs(ob["cure_resolved"] - sv["cure"]) < 0.0006, (cl, ob["cure_resolved"], sv["cure"])
    w("3. Priced each loan's expected shortfall on a default dated at the balance date and a sale after a workout "
      "drawn from the cases defaulted by June 2024: the calendar months from the default month to the month each "
      "closed on its sale, taken over their distribution (mean %.1f months). The sale price is lognormal about the "
      "class's ratio to the indexed value "
      "(Metropolitan house %.3f, Metropolitan unit %.3f, Regional dwelling %.3f: over the %s sales on file, the "
      "geometric mean of the price over the latest valuation indexed to the sale month, section 6.3 holding the "
      "indices from today to the sale). Its variance is the valuer's error, the stray for the valuation's age at the "
      "sale (today's age plus the months to the sale) and one pooled sale noise of %.4f (the sales' mean squared "
      "residual less the valuer's error and the stray at each sale's age at its sale). Default interest at %d per "
      "cent a year on the balance at default for each of those months, as the cases' own default-interest postings "
      "run (one a calendar month to the sale month on %s of %s sales; a day count to the sale proceeds' posting, mean "
      "%.2f months, books less interest than they show); costs of AUD %s plus %.1f per cent of the price, a line "
      "fitted on the sales; nil on the share those cases reinstated, %.3f."
      % (sv["months_to_sale_mean"], sv["sale_ratio"][0], sv["sale_ratio"][1], sv["sale_ratio"][2], n0(sc["sales"]),
         sc["noise_var_sale"], 8, n0(sc["din_match"]), n0(sc["sales"]), sc["day_count_mean_early"],
         n0(sv["cost_fix"]), D["cost_pct_pct"], sv["cure"]))
    mid = [f["values"] for f in F["step3_family"] if f["label"].startswith("each 2027 default dated at the middle")]
    assert len(mid) == 1 and all(F["sev_band"][b][0] <= mid[0][b] <= F["sev_band"][b][1] for b in BOOKS), mid
    w("4. Check, the clock: read at today's age instead, the stray needs the sale noise refitted at each sale's age "
      "at default (%.4f), and the losses stay inside the ranges; keeping the noise fitted at the sale while reading "
      "today's age expects a mean squared sale residual of %.4f against %.4f observed, and files Variable "
      "owner-occupier %s and Investor %s. Each 2027 default dated at the middle of the year instead, every valuation "
      "half a year older at the sale, stays inside the ranges (Variable owner-occupier %s, Rural and lifestyle %s). A "
      "valuation indexed to the default month lifts the ratios %.1f per cent, the index's mean move over a workout, "
      "which section 6.3 holds still; it files Variable owner-occupier %s and Investor %s."
      % (sc["noise_var_default"], sc["mean_sq_mixed"], sc["mean_sq_observed"], f3(mx["voo"]), f3(mx["inv"]),
         f3(mid[0]["Variable owner-occupier"]), f3(mid[0]["Rural and lifestyle"]),
         100 * (rm["ratio_default"][0] / rm["ratio_sale"][0] - 1), f3(rd["voo"]), f3(rd["inv"])))
    mc = B["mean_centred"]
    mc_out = [b for b in BOOKS if not F["sev_band"][b][0] <= mc["sev"][CODE_OF[b]] <= F["sev_band"][b][1]]
    assert (mc["same_call"] and mc_out and all(s > 0 for s in mc["slope"]) and all(z > 2 for z in mc["z"])
            and all(abs(n + f) < 1e-12 for n, f in zip(mc["needs"], mc["fall_needed"]))), mc
    cuts = ["at %s" % listing(["%g" % x for x in e]) for e in tc["sales_cuts"]]
    w("5. Check, the spread: read from the sales themselves instead (the squared sale residual on years from "
      "valuation to sale as a line by class, with one intercept, or as a table by class with years cut %s, %s, %s or "
      "%s, each cell of %d sales or more read at its sales' mean years, joined linearly and held flat past the end "
      "cells; what that spread leaves of the sales' mean squared residual, where above nil, as the sale noise), the "
      "spread lands inside the ranges (Eastlake legacy %s to %s), and so does the share reinstated taken "
      "on every case closed by the balance date (%.3f) rather than on the cases defaulted by June 2024 (Variable "
      "owner-occupier %s, Investor %s, Eastlake legacy %s). A lognormal centred so that its mean, not its median, is "
      "the indexed valuation times the class's arithmetic sale ratio (%.3f, %.3f, %.3f) at every valuation age needs "
      "the log of the price over "
      "the indexed valuation to fall by half the stray for each year of the valuation's age at the sale (%.4f, %.4f "
      "and %.4f a year); on the sales it rises %.4f, %.4f and %.4f a year (standard errors %.4f, %.4f and %.4f), and "
      "that form files %s, outside the ranges, with the same six actions."
      % (cuts[0], cuts[1], cuts[2], cuts[3], tc["min_sales"], f3(min(sal)), f3(max(sal)), ob["cure_closed"],
         f3(cl[0]["Variable owner-occupier"]), f3(cl[0]["Investor"]), f3(cl[0]["Eastlake legacy"]),
         mc["arith_ratio"][0], mc["arith_ratio"][1], mc["arith_ratio"][2], mc["fall_needed"][0],
         mc["fall_needed"][1], mc["fall_needed"][2], mc["slope"][0], mc["slope"][1], mc["slope"][2], mc["se"][0],
         mc["se"][1], mc["se"][2], listing(["%s %s" % (b, f3(mc["sev"][CODE_OF[b]])) for b in mc_out])))
    w("6. Result: the loss given default, per cent of balance: %s." % "; ".join(ranged(F, "sev", b) for b in BOOKS))
    w("")
    # Combine
    lp = D["lattice_pct"]
    bp = D["battery_pct"]
    w("### Combine")
    w("")
    w("1. Each book's 2027 expected credit loss is its principal-and-interest balance times that rate plus its "
      "interest-only balance times that rate, times its loss given default (CR-POL-14, section 5.3), set against "
      "`allowance_carried_2026-12-31.xlsx`: %s." % "; ".join(
          "%s AUD %s million against %s (%s per cent)" % (b, f3(F["ecl_m"][b]), f3(F["carried_m"][b]),
                                                         f1(F["ratio_pct"][b])) for b in BOOKS))
    w("2. Held between 80 and 120 per cent, released below and topped up above (section 8.2), that is %s. All %s "
      "crossings of the three sets of rebuilds file the same six actions (Variable owner-occupier %s to %s per cent "
      "of carried, Investor %s to %s, Eastlake legacy %s to %s), and so does every fitted input moved two standard "
      "errors either way." % ("; ".join("%s %s" % (b, words(act[b])) for b in BOOKS), n0(F["battery"]["n"]),
                              f1(bp["Variable owner-occupier"][0]), f1(bp["Variable owner-occupier"][1]),
                              f1(bp["Investor"][0]), f1(bp["Investor"][1]), f1(bp["Eastlake legacy"][0]),
                              f1(bp["Eastlake legacy"][1])))
    lat_moved = {k: [b for b, a in zip(BOOKS, v["answer"]) if a.split(": ")[1] != act[b]] for k, v in F["lattice"].items()}
    assert (lat_moved["S1"] == ["Variable owner-occupier"] and lat_moved["S2"] == ["Investor"]
            and lat_moved["S3"] == ["Eastlake legacy"] and all(len(lat_moved[k]) == 2 for k in ("S1+S2", "S1+S3", "S2+S3"))
            and act["Variable owner-occupier"] == act["Investor"] == act["Eastlake legacy"] == "hold"), lat_moved
    w("3. The three estimates are independent and each moves one book: the principal-and-interest rates read off the "
      "history alone top up Variable owner-occupier (%s per cent of carried), the interest-only rates alone release "
      "Investor (%s), and the loss given default read off the loss record, off section 6.4's basis, releases "
      "Eastlake legacy (%s). Any two together move two books, and all three file %s." % (f1(lp["S1"]["Variable owner-occupier"]), f1(lp["S2"]["Investor"]),
                                  f1(lp["S3"]["Eastlake legacy"]),
                                  "; ".join("%s %s" % (b, a.split(": ")[1]) for b, a in
                                            zip(BOOKS, F["lattice"]["S1+S2+S3"]["answer"]))))
    def kept(b):
        i = BOOKS.index(b)
        return all(v["answer"][i].split(": ")[1] == act[b] for v in F["lattice"].values())
    keepers = [b for b in BOOKS if kept(b)]
    assert F["battery"]["same_call"] and keepers == ["First home", "Construction and land", "Rural and lifestyle"], keepers

    def margin(b):
        v = F["ratio_pct"][b]
        if v < 80.0:
            return "%s points below the release line" % f1(80.0 - v)
        if v > 120.0:
            return "%s points above the top-up line" % f1(v - 120.0)
        return ("%s points above the release line" % f1(v - 80.0) if v - 80.0 <= 120.0 - v
                else "%s points below the top-up line" % f1(120.0 - v))
    near = sorted(BOOKS, key=lambda b: D["margin_pts"][b])[:3]
    w("4. No other conclusion survives: the cohort and roll rates fail the first-miss check, counting every "
      "instruction above today's instalment as a standing over-payer fails the stops after the cut, the "
      "interest-only history and one conversion effect fail the stops by step-up, a loss table or a fitted model of "
      "realised losses is off section 6.4's basis, and one sale spread whatever the valuation's age fails the repeat "
      "valuations' stray by age. %s keep their action under every rebuild and under each "
      "estimate's shortcut, alone or with the others; the closest margins are %s."
      % (listing(keepers), listing(["%s %s" % (b, margin(b)) for b in near])))
    w("")
    # ------------------------------------------------------------------------------------------------ 4
    def two_widest(k, book):
        fam = F["step%d_family" % k][1:]
        gold = F["step%d_family" % k][0]["values"][book]
        return sorted(fam, key=lambda f: -abs(f["values"][book] - gold))[:2]
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes, each with the other two estimates as above; every one files the same six actions. Each range "
      "runs from the lowest of its step's rebuilds less half a per cent of the figure to the highest plus half a per "
      "cent, and at least 3 per cent either side of the figure.")
    w("")
    i = 0
    for k, name, book, pre in ((1, "Principal-and-interest default rate", "Variable owner-occupier", "pd_pi"),
                               (2, "Interest-only default rate", "Investor", "pd_io"),
                               (3, "Loss given default", "Eastlake legacy", "sev")):
        for fam in two_widest(k, book):
            i += 1
            w("%d. %s with %s: %s %s per cent, inside its range of %s to %s." % (
                i, name, fam["label"], book, f3(fam["values"][book]), f3(F[pre + "_band"][book][0]),
                f3(F[pre + "_band"][book][1])))
    w("")
    w("Tempting wrong approaches.")
    w("")
    tb_, ag_, ua_ = ob["tables"], ob["aged"], ob["unaged"]
    sa = ob["sales"]
    E_ = "Eastlake legacy"
    assert ag_["n"] == 10 and ua_["n"] == 2 and all(c == "release" for c in ua_["calls"][E_]), (ag_["n"], ua_)
    VI = ("Variable owner-occupier", "Investor")
    assert all(ag_["top_up"][b] == 0 for b in BOOKS if act[b] != "top up" and b not in VI), ag_["top_up"]
    assert tb_["hurried"]["call"][E_] == "release", tb_["hurried"]
    assert all(x["ratio_lo_pct"][b] >= 80.0 for x in ob["two_stage"] for b in VI), "a refused route releases"
    assert [x["label"] for x in ob["two_stage"]] == list(TS_SHORT), [x["label"] for x in ob["two_stage"]]
    movers = [x for x in ob["two_stage"] if any(x["ratio_hi_pct"][b] > 120.0 for b in VI)]
    assert movers and all(x["aged"] for x in movers), movers
    assert all(ag_["moved_wide"][b] == sum(1 for x in movers if x["ratio_hi_pct"][b] > 120.0) for b in VI), ag_

    def mover(x):
        pt = [b for b in VI if x["call"][b] == "top up"]
        wd = [b for b in VI if b not in pt and x["ratio_hi_pct"][b] > 120.0]
        said = ["tops up %s with steps 1 and 2 as reviewed" % listing(pt)] if pt else []
        if wd:
            said.append(("%s under some of their rebuilds" if pt else "tops up %s under some of the rebuilds of "
                         "steps 1 and 2") % listing(wd))
        return "%s, %s (%s)" % (TS_SHORT[x["label"]], " and ".join(said), ", ".join(
            "%s %s to %s" % (b, f1(x["ratio_lo_pct"][b]), f1(x["ratio_hi_pct"][b])) for b in VI
            if x["ratio_hi_pct"][b] > 120.0))
    inv_words = "%s of them, %s" % (nw(len(movers)), "; ".join(mover(x) for x in movers))
    w("1. Each estimate read off its own history (each book's twelve-month default rate on the December 2021 to 2025 "
      "cohorts weighted by balance, principal-and-interest and interest-only, and the loss record by region and "
      "loan-to-value band as in step 3, sub-step 1): Variable "
      "owner-occupier %s, Investor %s and Eastlake legacy %s per cent, filing %s. Ruled out by two data checks and "
      "the policy's basis: the roll rate expects %.1f of the %d first stops in advance to reach %d days past due "
      "within five months, %d did; %d first-year stops after conversions at step-ups of %s against %.1f at the paying "
      "rate; and the loss record is a loss rate realised on past cases, which CR-POL-14 section 6.4 does not carry to "
      "the performing book (with steps 1 and 2 as reviewed it files Eastlake legacy at %s per cent of carried, a "
      "release). The same clause rules out every other realised-loss route: each book's own realised loss rate on "
      "the %s cases closed by 31 December 2026 (the write-offs over the balances at default, a reinstated case at "
      "nil), Eastlake legacy %s per cent, %s per cent of carried, a %s; the loss record with the valuation's age at "
      "default also cut at %s years (a cell of fewer than %d cases taking its region-and-band rate), %s per cent, "
      "%s per cent of carried, a %s; and a two-stage "
      "model of realised losses (the chance of a shortfall, logit, times its size, least squares, each on the log of "
      "the indexed loan-to-value at default, the valuation's age at default, region and a term for units, fitted on "
      "the sales of the cases defaulted by June 2024 and carried to today's loans at their share reinstated) in "
      "twelve specifications (as stated; a probit; the log loan-to-value squared; valuation age at the sale; region "
      "alone; every settled sale; loan-to-value indexed to the sale month; both at the sale; loan-to-value by "
      "valuation age; the size in logs; no valuation age, alone or with the square). The %s that carry valuation age "
      "read Eastlake legacy at %s per cent (%s per cent of carried, %s of them a release), Variable owner-occupier at "
      "%s per cent of carried and Investor at %s over the rebuilds of steps 1 and 2, and %s; the %s without it read "
      "Eastlake legacy at %s and %s, a release. The settled "
      "sales alone do not rule between that model and section 6.4's basis where Eastlake legacy sits: %s regional "
      "sales of the cases defaulted by June 2024 on a valuation ten years old or more at default, %s with a loss, "
      "realised %s per cent of balance against %s expected on the filed basis and %s and %s on the two-stage model "
      "with its size linear and in logs; the %s at ten to thirteen years %s against %s, %s and %s; the %s at thirteen "
      "and over %s against %s, %s and %s; all %s sales %s against %s, %s and %s. The policy rules between them."
      % (f3(F["step1_routes"]["hurried"]["Variable owner-occupier"]), f3(F["step2_routes"]["hurried"]["Investor"]),
         f3(F["step3_routes"]["hurried"][E_]), moves(F["lattice"]["S1+S2+S3"]["answer"], act),
         F["first_miss_roll"], fm["n"], D["days_past_due"], fm["observed"], cs["stops"][-1], cs["bands"][-1],
         cs["expected_paying"][-1], f1(tb_["hurried"]["ratio_pct"][E_]), n0(tc["closed_cases"]),
         f3(tb_["direct"]["sev"][E_]), f1(tb_["direct"]["ratio_pct"][E_]), tb_["direct"]["call"][E_],
         listing(["%g" % x for x in tc["age_cuts"]]), tc["min_cases"],
         f3(tb_["shortcut"]["sev"][E_]), f1(tb_["shortcut"]["ratio_pct"][E_]), tb_["shortcut"]["call"][E_],
         nw(ag_["n"]), pr(ag_["sev"][E_]), pp(ag_["ratio_pct"][E_]), nw(ag_["release"][E_]),
         pp(ag_["wide_pct"]["Variable owner-occupier"]), pp(ag_["wide_pct"]["Investor"]),
         inv_words, nw(ua_["n"]), f3(min(ua_["sev"][E_])), f3(max(ua_["sev"][E_])),
         n0(sa["regional_10plus"]["sales"]), n0(sa["regional_10plus"]["with_loss"]),
         "%.2f" % sa["regional_10plus"]["realised_pct"], "%.2f" % sa["regional_10plus"]["filed_pct"],
         "%.2f" % sa["regional_10plus"]["two_stage_linear_pct"], "%.2f" % sa["regional_10plus"]["two_stage_log_pct"],
         n0(sa["regional_10_13"]["sales"]), "%.2f" % sa["regional_10_13"]["realised_pct"],
         "%.2f" % sa["regional_10_13"]["filed_pct"], "%.2f" % sa["regional_10_13"]["two_stage_linear_pct"],
         "%.2f" % sa["regional_10_13"]["two_stage_log_pct"],
         n0(sa["regional_13plus"]["sales"]), "%.2f" % sa["regional_13plus"]["realised_pct"],
         "%.2f" % sa["regional_13plus"]["filed_pct"], "%.2f" % sa["regional_13plus"]["two_stage_linear_pct"],
         "%.2f" % sa["regional_13plus"]["two_stage_log_pct"],
         n0(sa["every_sale"]["sales"]), "%.2f" % sa["every_sale"]["realised_pct"],
         "%.2f" % sa["every_sale"]["filed_pct"], "%.2f" % sa["every_sale"]["two_stage_linear_pct"],
         "%.2f" % sa["every_sale"]["two_stage_log_pct"]))
    ev_ = B["refused_every_over"]
    ah = B["advance_holders"]
    sr1 = F["stump_routes"]["S1"]["shortcut"]
    assert (ah["cohort_not_standing"] == 0 and 0 < ah["today_not_standing"] < ah["today_ahead"]
            and sr1["answer"][0] == "Variable owner-occupier: top up"
            and D["refused_pct"]["advance_band_voo"] > 120.0), (ah, sr1["answer"])
    w("2. Each model one notch short. Principal-and-interest cohort default rates with a band for instalments held "
      "in advance (each book's twelve-month default rate on the December 2021 to 2025 cohorts, weighted by balance, "
      "scaled by a bank-wide relativity for none, up to one, more than one and up to three, or more than three "
      "instalments ahead, or one, two, or three or more months behind, rebased so the book's own cohorts, weighted "
      "by balance, average a relativity of one): Variable owner-occupier %s per cent, %s per cent of carried, a top "
      "up; ruled out because every principal-and-interest loan holding an advance in those cohorts was a standing "
      "over-payer (%s to %s a year, none other), while %s of today's %s are not, and loans paying above their "
      "instalment only because the 2026 cuts left the instruction where it was stop at the base rate (%d stops "
      "against %.1f expected). Every standard variable loan with an instruction above today's instalment "
      "counted as a standing over-payer: Variable owner-occupier %s per cent, %s per cent of carried, a top up; ruled "
      "out by the %d stops after the cut on loans above only because of it, against %.1f expected at the base rate "
      "and %.1f under the multiplier. The stop model of step 2, sub-steps 3 and 4, refitted with one conversion "
      "effect whatever the step-up: Investor %s per cent, %s per cent of carried, a release; ruled out by the "
      "first-year stops by step-up (%s), %s against %s expected under it. One sale spread for every "
      "valuation age: Eastlake legacy %s per cent, %s per cent of carried, a release; ruled out by the stray table "
      "above." % (
          f3(F["step1_routes"]["shortcut"]["Variable owner-occupier"]), f1(D["refused_pct"]["advance_band_voo"]),
          n0(ah["cohort_ahead_lo"]), n0(ah["cohort_ahead_hi"]), n0(ah["today_not_standing"]), n0(ah["today_ahead"]),
          oc["cut_only"]["stops"], oc["cut_only"]["expected_base"],
          f3(ev_["rate"]["voo"]), f1(D["refused_pct"]["every_over_voo"]), oc["cut_only"]["stops"],
          oc["cut_only"]["expected_base"], oc["cut_only"]["expected_multiplier"],
          f3(B["refused_timing_only"]["rate"]["inv"]), f1(D["refused_pct"]["timing_only_inv"]), ", ".join(cs["bands"]),
          ", ".join(map(str, cs["stops"])), ", ".join("%.1f" % e for e in cs["forms"]["one_effect"]["expected"]),
          f3(B["refused_one_spread"]["sev"]["est"]), f1(D["refused_pct"]["one_spread_est"])))
    w("")
    return "\n".join(L)


def moves(answer, act):
    """the books a route files differently from the review, in words"""
    diff = [(b, a.split(": ")[1]) for b, a in zip(BOOKS, answer) if a.split(": ")[1] != act[b]]
    by = {}
    for b, c in diff:
        by.setdefault(c, []).append(b)
    return " and ".join("a %s on %s" % (c, listing(bs)) if len(bs) == 1 else "%ss on %s" % (c, listing(bs))
                        for c, bs in by.items())


def write(path, F):
    with open(path, "w", encoding="utf-8") as f:
        f.write(blocks(F))


if __name__ == "__main__":
    F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "submission.md")
    write(out, F)
    print("wrote", out)
