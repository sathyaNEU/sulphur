#!/usr/bin/env python3
"""The proof of the core for the housing equalization settlement (two cohesion regions, one reserve class each).

One seeded simulation of the register system: the provisional count by municipality, the inspection campaign's case
files, the three offices' late postings with the households they move, and three years of physical stock events as
four registers record them. Every figure below is a count over simulated dwellings, households and events; nothing is
fitted and no column is written from a form an analysis recovers. The policy values of the settlement circular (the
share of the provisional count the advances were paid on, the amount per dwelling, the step of the reserve classes)
are typed here as the circular files them. The margin is designed in two places and no third: those three policy
values, and the campaign's waiting times (scale 53 / 65), which the author set with the counts in view and ruled to
keep. The inspection campaign is drawn on a stream of its own, order by order (the reason on file, the day of the
call, the day the household left), and a finding is the dwelling's state on the day of the call.

Every date an office makes (a call, a lodging, a referral's item, a cadastre posting) is drawn on that office's
working days; none is drawn on the calendar and moved to the working day beside it. The records behind step 1's
states (each person's day of leaving, the statements and the month each names, a second order's item and the person
and day it names, mail that came back not collected or refused) are drawn here too, on a stream of their own, so that
the build writes each record as what it is and no record dates a person against the states the counts rest on.

The file prints the calibration table, the world, each step's figures on every route, the variant battery with the
test that admits or refuses each rebuild, the three conditions set at the design review (the ownership route on step
2, step 1's short route against the classes, the recount of the unplaced households), the setting grids of the
shortcuts, and ends on the checker.
"""
import datetime
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 20261211
REGIONS = ("Zahodna Slovenija", "Vzhodna Slovenija")
Z, V = 0, 1

# day numbers counted from 1 January 2023 (day 0)
D_2024, D_2025, D_REF = 365, 731, 1096            # 1 Jan 2024, 1 Jan 2025, 1 Jan 2026 (the reference date)
D_READ_PREV, D_READ, D_CUT = 743, 1107, 1429      # 13 Jan 2025, 12 Jan 2026 (the provisional reading), 30 Nov 2026

# ---- the circular's policy values (filed; round by policy, fixed apart from the records) ----
ADVANCE_SHARE = 0.94        # the advances were paid on 94 per cent of the provisional count
EUR_PER_DWELLING = 450      # the equalization amount per occupied dwelling
CLASS_STEP_EUR = 250_000    # the reserve classes run in steps of EUR 250 thousand of amount due

# ---- calibration: every magnitude with its source, or flagged where no published figure is held ----
CAL = [
    ("occupied dwellings, 2021 register census, Zahodna / Vzhodna", "332,279 / 366,468", "published (Statistical Office, 2021 register-based census)"),
    ("growth of occupied dwellings 2021 to 2026", "2.40 / 1.70 per cent", "assumed from completions of about 5,000 a year on a stock of 864,323; flagged"),
    ("municipalities, Zahodna / Vzhodna", "64 / 148", "from the 212 municipalities and the four western statistical regions; flagged (from memory)"),
    ("dwellings completed in 2025", "4,843 new build, 175 extension, 69 change of use", "published (Statistical Office, dwellings completed 2025)"),
    ("dwellings completed in 2023 and 2024", "4,919 and 5,165 in all", "published; split by kind in the 2025 proportions"),
    ("share of new-build dwellings in one-dwelling houses", "0.45", "assumed; flagged"),
    ("divisions of a dwelling into two, a year", "240", "no published figure held; assumed order of magnitude; flagged"),
    ("mergers of two dwellings, a year", "110", "no published figure held; assumed; flagged"),
    ("dwellings demolished, a year", "380", "no published figure held; assumed order of magnitude (a few hundred); flagged"),
    ("whole dwellings registered as accommodation establishments, a year", "1,150", "no published figure held; assumed from the growth of the accommodation register; flagged"),
    ("dwellings changed to business use, a year", "160", "no published figure held; assumed; flagged"),
    ("whole-dwelling establishments deregistered back to housing, a year", "310", "no published figure held; assumed; flagged"),
    ("cadastre posting lag and eventual coverage by kind of event", "see EVENT_KINDS", "assumed from the cadastre's practice (use codes seldom updated, self-built houses posted late); flagged"),
    ("campaign: dwellings visited, Zahodna / Vzhodna", "about 24,600 / 23,400", "assumed; no published campaign; flagged"),
    ("campaign: orders issued on referral, share of a region's orders", "0.28 / 0.24 (the rest on an area proposal)", "assumed; flagged"),
    ("campaign: referral orders on returned official mail / on an owner's or landlord's notice", "0.58 / 0.42", "assumed; flagged"),
    ("campaign: the household had left when the mail came back / when the owner gave notice", "0.58 / 0.80", "assumed; flagged"),
    ("campaign: households of a proposed area that left with no deregistration between July 2024 and the cut-off", "0.090 / 0.075", "assumed; flagged"),
    ("campaign: days from a referral's lodging to the call that recorded the finding", "12 and a gamma of shape 2, scale 53 / 65", "assumed; the scale set by the author with the counts in view and kept on the author's ruling; counted on the unit's working days at the calendar's share of them (0.69); flagged"),
    ("campaign: days from a referral's item to its lodging", "2 to 30, counted on working days (1 to 21)", "assumed; flagged"),
    ("found dwellings with mail not collected or refused on a referral without an order", "0.0128 / 0.0104 a dwelling, 0.30 of it refused", "the rate of the register's other referrals (15,800 / 14,100 a year, 0.55 returned mail, half of it not collected or refused, over the provisional counts); flagged"),
    ("a statement taken beside a decision's stated date or the referral's item", "0.30 of the cases (the same draw as the row above on another dated fact)", "assumed; flagged"),
    ("campaign: decision states the date / owner's notice names the day / another dated fact in the case", "0.35 / 0.80 / 0.30", "assumed (the evidence mix this world was first drawn on: 0.35, 0.42, 0.23); flagged"),
    ("campaign: share found without a registered resident (an outcome of the rows above)", "about 0.24 / 0.21", "outcome; was assumed outright at 0.240 / 0.205"),
    ("late-posted arrivals through the foreigners' office (households, event on or before 1 January)", "about 3,300", "assumed from immigration of the order of 25 to 30 thousand persons a year; flagged"),
    ("late-posted arrivals at counters and by e-filing (households)", "about 4,000", "assumed; flagged"),
    ("late-posted departures of whole households and deaths of last members", "about 2,250", "assumed; flagged"),
    ("late arrivals posted with no dwelling number whose consenting person is the first-listed owner of one part", "0.56 (0.75 where the dwelling is lived in)", "assumed; flagged"),
    ("the same, consenting person matches no first-listed owner / owns several parts at the address", "0.38 / 0.06", "assumed; flagged"),
    ("household with a later counter record carrying the dwelling number, by the cut-off", "0.50 (foreigners' office) / 0.62 (counter)", "assumed; flagged"),
    ("accommodation register rows / addresses with registered persons and no dwelling part", "about 19 thousand / about 11 thousand", "assumed pack sizes; flagged"),
]

# kind: (sign, published or assumed yearly count, share in Zahodna, share eventually posted to the cadastre,
#        gamma shape and scale in days of the posting lag, share on the construction returns, share with a municipal
#        decision or notice, share on the accommodation register, share with a registered household on 1 January 2026)
EVENT_KINDS = {
    "new house":          (+1, 2179, 0.47, 0.82, 1.3, 190.0, 0.97, 0.00, 0.00, 0.62),
    "new flat":           (+1, 2664, 0.58, 0.995, 2.0, 60.0, 0.97, 0.00, 0.00, 0.38),
    "extension":          (+1, 175, 0.50, 0.80, 1.3, 180.0, 0.95, 0.00, 0.00, 0.50),
    "change into housing": (+1, 69, 0.55, 0.60, 1.2, 220.0, 0.90, 0.85, 0.00, 0.45),
    "division":           (+1, 240, 0.55, 1.00, 1.5, 110.0, 0.00, 0.00, 0.00, 0.70),
    "back from accommodation": (+1, 310, 0.66, 0.25, 1.2, 240.0, 0.00, 0.00, 1.00, 0.35),
    "merger":             (-1, 110, 0.55, 1.00, 1.5, 110.0, 0.00, 0.00, 0.00, 0.50),
    "demolition":         (-1, 380, 0.42, 0.75, 1.3, 200.0, 0.00, 0.88, 0.00, 0.10),
    "to accommodation":   (-1, 1150, 0.68, 0.28, 1.2, 240.0, 0.00, 0.25, 1.00, 0.30),
    "to business":        (-1, 160, 0.60, 0.70, 1.3, 210.0, 0.00, 0.90, 0.00, 0.12),
}
YEAR_SCALE = {2023: 4919 / 5087.0, 2024: 5165 / 5087.0, 2025: 1.0}   # the completions of each year over 2025's


def municipalities(rng):
    """The provisional count of occupied dwellings by municipality (the Office's supply to the Directorate)."""
    target = (332279 * 1.0240, 366468 * 1.0170)
    out = []
    for r, n in ((Z, 64), (V, 148)):
        w = rng.lognormal(0.0, 1.15, n)
        w[0] *= 14.0 if r == Z else 6.0          # the capital, and the second city
        cnt = np.rint(target[r] * w / w.sum() * np.exp(rng.normal(0.0, 0.004, n))).astype(int)
        out.append(cnt)
    return out


def workdays():
    """The offices' working days by day number: Monday to Friday less the public holidays."""
    base = datetime.date(2023, 1, 1)
    free = set()
    for year, easter_monday in ((2023, (4, 10)), (2024, (4, 1)), (2025, (4, 21)), (2026, (4, 6))):
        for m, d in ((1, 1), (1, 2), (2, 8), easter_monday, (4, 27), (5, 1), (5, 2), (6, 25), (8, 15), (10, 31),
                     (11, 1), (12, 25), (12, 26)):
            free.add((datetime.date(year, m, d) - base).days)
    day = np.arange((datetime.date(2026, 12, 31) - base).days + 1)
    return ((day + 6) % 7 < 5) & ~np.isin(day, sorted(free))     # day 0 is a Sunday


WORK = workdays()
WD = np.flatnonzero(WORK)                 # the offices' working days, in order
WD_UPTO = np.cumsum(WORK)                 # working days up to and including each day
# A span drawn in calendar days is counted on an office's working days at the calendar's own share of working days
# (1 January 2025 to the cut-off). The share is measured from the calendar above, not set.
WORK_SHARE = float(WORK[D_2025:D_CUT + 1].mean())
# the month of each day, counted from January 2023 (0): December 2025 is 35, January 2026 is 36
MONTH = np.array([(d.year - 2023) * 12 + d.month - 1 for d in
                  (datetime.date(2023, 1, 1) + datetime.timedelta(days=int(k)) for k in range(WORK.size))])
# The meaning of the month a statement names, as the campaign report and the code list file it (the build quotes it).
STATEMENT_MONTH_MEANS = ("Month in which, by the statement of the neighbour or the building manager, the registered "
                         "person moved away from the dwelling")
# Every date an office makes is drawn on that office's working days. No date is drawn on the calendar and then moved
# to the working day before or after it, so no Monday, Friday or day next to a holiday carries its neighbours' load.


def wd_index(day):
    """The place of a working day among the working days."""
    return WD_UPTO[day] - 1


def wd_span(days):
    """A span of calendar days as the working days an office counts in it (one at the least)."""
    return np.maximum(1, np.rint(np.asarray(days, float) * WORK_SHARE)).astype(int)


def wd_between(u, lo, hi):
    """A uniform draw u (0 to 1) placed on the working days from day lo to day hi, both included."""
    a, b = WD_UPTO[lo - 1], WD_UPTO[hi] - 1
    return WD[a + np.floor(u * (b - a + 1)).astype(int)]


def office_days(t, anchors, not_before=None):
    """Moments on the calendar clock (day numbers with a fraction) put on an office's working days. Between two
    anchor days the office's working days share the calendar time equally, which is the office's own clock: no
    working day takes the weekend or the holiday beside it. A moment on or before an anchor stays on or before it,
    so a count taken at an anchor is the same on either clock. Moments after the last anchor are not placed (-1).
    Where the working day would fall before not_before (the day of the event the record posts), the clock runs from
    that day to the next anchor instead."""
    t = np.asarray(t, float)
    out = np.full(t.shape, -1)
    a = sorted(anchors)
    for lo, hi in zip(a[:-1], a[1:]):
        m = np.isfinite(t) & (t > lo) & (t <= hi)
        days = WD[(WD > lo) & (WD <= hi)]
        out[m] = days[np.minimum(days.size - 1, np.floor((t[m] - lo) / (hi - lo) * days.size).astype(int))]
        if not_before is not None:
            for k in np.flatnonzero(m & (out < not_before)):
                later = days[days >= not_before[k]]
                if later.size:
                    span = max(1e-9, hi - (not_before[k] - 1))
                    out[k] = later[min(later.size - 1, int((t[k] - (not_before[k] - 1)) / span * later.size))]
    return out


def clock_profile(days, lo=None, hi=None):
    """How an office's dates sit on its working days: (dates on a day off, the highest weekday's median daily count
    over the median of all its working days, the load of the working days next to a day off that is no weekend over
    the load of the ten working days about each of them)."""
    days = np.asarray(days, int)
    days = days[days >= 0]
    lo, hi = (int(days.min()) if lo is None else lo), (int(days.max()) if hi is None else hi)
    days = days[(days >= lo) & (days <= hi)]
    off = int((~WORK[days]).sum())
    wd = WD[(WD >= lo) & (WD <= hi)]
    cnt = np.bincount(days, minlength=hi + 1)[wd].astype(float)
    med = max(1.0, float(np.median(cnt)))
    by_weekday = [float(np.median(cnt[(wd + 6) % 7 == k])) for k in range(5)]
    free = np.flatnonzero(~WORK & ((np.arange(WORK.size) + 6) % 7 < 5))
    beside = np.flatnonzero(np.isin(wd, [WD[WD < f][-1] for f in free if (WD < f).any()] + [WD[WD > f][0] for f in free if (WD > f).any()]))
    near = sum(float(np.median(cnt[max(0, k - 5):k + 6])) for k in beside)
    return off, max(by_weekday) / med, (float(cnt[beside].sum()) / near if near else 1.0)


# The inspection campaign (every value assumed, no published campaign held; flagged in the calibration table).
# An order is issued on a referral (official mail came back, or an owner or landlord gave notice) or on an area
# proposal, under which every dwelling of the proposed area is visited.
D_CAMPAIGN = (1135, 1400)       # the calls that record a finding fall on working days from 9 February to 30 October 2026
D_REFERRALS_FROM = 912          # the campaign took up referrals lodged since 1 July 2025
CAMPAIGN = {
    "units": (20, 39),                    # administrative units with orders
    "referral_share": (0.28, 0.24),       # of a region's orders, those issued on referral
    "areas_per_unit": 1.6,                # areas a unit proposed (Poisson; a unit with none has referral orders only)
    "returned_mail": 0.58,                # of referral orders, those on returned mail (the rest an owner's notice)
    "cause_holds": (0.58, 0.80),          # the household had left when the mail came back / when the owner gave
                                          # notice; where it had not (the mail came back for another reason, owner
                                          # and tenant are in dispute) it lives there on the day of the visit
    "left_unnoticed": (0.090, 0.075),     # of the households in a proposed area, those that left with no
                                          # deregistration between July 2024 and the cut-off (the day spread evenly)
    "wait": (12, 2.0, (53.0, 65.0)),      # days from the lodging of a referral to the finding call: floor, gamma
                                          # shape and scale (four months in the west, nearer five in the east); the
                                          # scale is the author's ruling and is not moved here
    "lag_mail": (5, 1.4, 55.0),           # days from the departure to the returned mail: floor, gamma
    "lag_notice": (3, 1.2, 35.0),         # days from the departure to the owner's notice: floor, gamma
    "decision_dates": 0.35,               # the decision states the date from which the person did not live there
    "notice_names_day": 0.80,             # the owner's notice names the day the person left
    "other_dated_fact": 0.30,             # a neighbour's or manager's statement, or other occupants' moving-in day
    "struck_before": 0.17,                # where the referral's item, or in a proposed area the departure, lies two
                                          # months or more before the reference date: the persons a procedure had
                                          # already struck before the provisional reading
    # Mail that came back not collected or refused, on a referral no order was issued on. The rate is the one the
    # register's other referrals run at: about 15,800 / 14,100 referrals lodged in the year from 1 July 2025 with no
    # order behind them, 0.55 of them on returned mail, half of that not collected (0.35) or refused (0.15), over the
    # provisional counts of 340,509 / 372,659 dwellings.
    "other_mail": {"rate": (15800 * 0.55 * 0.50 / 340509, 14100 * 0.55 * 0.50 / 372659), "refused": 0.30},
}


def step1_world(rng, r):
    """The inspection campaign, one row per order: the reason on file, the day of the call that recorded the finding,
    and the dwelling's real state on that day, from which the finding follows. Then, for the dwellings found without
    a registered resident, what each case file records."""
    C = CAMPAIGN
    visited = int(rng.poisson((24600, 23400)[r]))
    # The campaign runs on a stream of its own, so that the other offices' records do not depend on what the
    # campaign draws. The main stream is moved on by the draws the findings took from it when they were one draw a
    # region, and every other record stays as it was drawn.
    spent = int(rng.binomial(visited, (0.240, 0.205)[r]))
    spent_p = int(rng.choice([1, 2, 3, 4], spent, p=[0.62, 0.22, 0.10, 0.06]).sum())
    rng.choice(4, spent, p=[0.83, 0.06, 0.04, 0.07]), rng.random(spent), rng.choice(3, spent, p=[0.35, 0.42, 0.23])
    rng.random(spent_p), rng.random(spent_p), rng.choice(3, spent_p, p=[0.35, 0.42, 0.23]), rng.random(spent_p)
    c = np.random.default_rng([SEED, 1, r])

    # ---- the orders: which unit, on what reason, and the day of the call that recorded the finding ----
    U = C["units"][r]
    size = c.lognormal(0.0, 1.0, U)
    size[0] *= (9.0, 4.0)[r]                                   # the unit of the capital, and of the second city
    size = np.sort(size)[::-1]                                 # unit 0 is the region's largest, and so on down
    w_ref = size * np.exp(c.normal(0.0, 0.35, U))              # referrals follow the unit's population
    w_area = size * np.array([c.lognormal(0.0, 0.8, k).sum() for k in c.poisson(C["areas_per_unit"], U)])
    cell = c.choice(2 * U, visited, p=np.r_[C["referral_share"][r] * w_ref / w_ref.sum(),
                                            (1 - C["referral_share"][r]) * w_area / w_area.sum()])
    unit, on_ref = cell % U, cell < U
    basis = np.where(on_ref, np.where(c.random(visited) < C["returned_mail"], 1, 2), 0)   # 0 area, 1 mail, 2 notice
    day = c.choice(np.flatnonzero(WORK[D_CAMPAIGN[0]:D_CAMPAIGN[1] + 1]) + D_CAMPAIGN[0], visited)
    # ---- a referral's history: lodged, the item it rests on, and the departure where the cause holds ----
    # The call is on a working day. The wait back to the lodging and the days from the item to the lodging are spans
    # of the unit's working days, so the lodging and the item are drawn on working days and never moved onto one. A
    # wait that would reach back past the day the campaign took referrals from is drawn again, evenly over the
    # working days from that day to the shortest wait before the call.
    i_day = wd_index(day)
    i_lodged = i_day - wd_span(C["wait"][0] + c.gamma(C["wait"][1], C["wait"][2][r], visited))
    i_from, i_last = WD_UPTO[D_REFERRALS_FROM - 1], i_day - wd_span(C["wait"][0])
    i_lodged = np.where(i_lodged < i_from, i_from + np.floor(c.random(visited) * (i_last - i_from + 1)).astype(int),
                        i_lodged)
    lodged = WD[i_lodged]
    item = WD[i_lodged - wd_span(c.integers(2, 31, visited))]
    lag = np.where(basis == 1, C["lag_mail"][0] + c.gamma(C["lag_mail"][1], C["lag_mail"][2], visited),
                   C["lag_notice"][0] + c.gamma(C["lag_notice"][1], C["lag_notice"][2], visited))
    holds = on_ref & (c.random(visited) < np.where(basis == 1, C["cause_holds"][0], C["cause_holds"][1]))
    # ---- the dwelling's real state: the day the registered household left, if it has ----
    unnoticed = ~on_ref & (c.random(visited) < C["left_unnoticed"][r])
    left = np.floor(np.where(holds, item - lag, np.where(unnoticed, c.uniform(D_2025 - 180, D_CUT, visited), np.inf)))
    found = left < day                                         # nobody registered there lives there on that day
    lodged, item = np.where(on_ref, lodged, -1), np.where(on_ref, item, -1)

    # ---- the case files of the dwellings found without a registered resident ----
    row = np.flatnonzero(found)
    n = row.size
    f_basis, f_item, f_left, f_day, f_unit = basis[row], item[row], left[row], day[row], unit[row]
    npers = c.choice([1, 2, 3, 4], n, p=[0.62, 0.22, 0.10, 0.06])
    hh_before = f_left < D_REF                                 # the household was gone before the reference date
    # 0 nothing in the way, 1 persons struck before the provisional reading, 2 the same dwelling under a second
    # order, 3 the person appeared or an appeal succeeded
    early = np.where(f_basis > 0, f_item, f_left) < D_REF - 60
    flag = np.where(early & (c.random(n) < C["struck_before"]), 1,
                    c.choice([0, 2, 3], n, p=[0.83 / 0.94, 0.04 / 0.94, 0.07 / 0.94]))
    first_drawn = np.full(n, -1)                               # a second order is on a dwelling of the same unit
    for i in np.flatnonzero(flag == 2):                        # that another order also found empty, its household
        seen = f_item[i] if f_basis[i] > 0 else f_day[i]       # gone before this order's own item or call
        pool = np.flatnonzero((flag == 0) & (f_unit == f_unit[i]) & (f_left < seen) & ~np.isin(np.arange(n), first_drawn))
        if pool.size:                                          # (which dwelling it is, is settled below, once the
            first_drawn[i] = int(pool[c.integers(pool.size)])  # persons' records are drawn)
        else:
            flag[i] = 0
    # what dates the departure in the case: 0 the decision states the date, 1 dated facts elsewhere in the case,
    # 2 nothing dates it but the visit. The referral's own item is a dated fact where it is dated before the
    # reference date (it could not have come about had the person still lived there), and so is an owner's notice
    # that names the day the person left.
    names_day = (f_basis == 2) & (c.random(n) < C["notice_names_day"])
    item_dates = ((f_basis > 0) & (f_item < D_REF)) | names_day
    decision_states = c.random(n) < C["decision_dates"]
    other_fact = c.random(n) < C["other_dated_fact"]           # a neighbour or the manager gave a statement, or new
    case_ev = np.where(decision_states, 0, np.where(item_dates | other_fact, 1, 2))    # occupants gave their day
    idx = np.repeat(np.arange(n), npers)
    first = np.r_[True, idx[1:] != idx[:-1]]
    stag = (~first) & (c.random(idx.size) < 0.15)       # a later member whose date falls on the other side
    p_before = np.where(stag, ~hh_before[idx], hh_before[idx])
    # the referral names the first-listed person; another member's records may differ from the case's
    drift = (c.random(idx.size) < 0.10) & ~(first & (f_basis[idx] > 0))
    p_ev = np.where(drift, c.choice(3, idx.size, p=[0.35, 0.42, 0.23]), case_ev[idx])
    conflict = (p_ev == 1) & (c.random(idx.size) < 0.07)   # the dated facts disagree across the reference date

    def every(mask):
        return np.bincount(idx, weights=mask.astype(float), minlength=n) == npers

    def some(mask):
        return np.bincount(idx, weights=mask.astype(float), minlength=n) > 0
    clean = flag == 0
    off = clean & every((p_ev < 2) & p_before & ~conflict)
    stated_only = clean & every((p_ev == 0) & p_before)
    after = clean & some((p_ev < 2) & ~p_before & ~conflict) & ~some(conflict)
    # the same count where a case that also holds a disagreeing record for another person is still read as a later
    # departure (a defensible form of the figure; the circular's test is failed either way)
    after_wide = clean & some((p_ev < 2) & ~p_before & ~conflict)

    # ---- the records behind these states, on a stream of their own: nothing above depends on a draw below ----
    d = np.random.default_rng([SEED, 2, r])
    pstart = np.r_[0, np.cumsum(npers)[:-1]]
    f_left, f_day = f_left.astype(int), f_day.astype(int)
    # Each person's own day of leaving. It is the household's, except for a member whose date falls on the other
    # side of the reference date: one who left in 2025 before the household did, or one who stayed on after the
    # household and left between the reference date and the call.
    p_left = np.where(~stag, f_left[idx], np.where(p_before, d.integers(D_2025 + 14, D_REF, idx.size),
                                                   d.integers(D_REF, f_day[idx], idx.size)))
    assert ((p_left < D_REF) == p_before).all() and (p_left < f_day[idx]).all()
    # A statement names a month, and its meaning is STATEMENT_MONTH_MEANS: the month in which, by the statement, the
    # registered person moved away. The neighbour or manager names the month the person did leave; where a person's
    # dated facts disagree, a second voice names a month on the other side of the reference date. A statement is
    # taken wherever one was to be had (other_fact), also where a decision or the referral's item dates the person,
    # and wherever nothing else stands behind a person's dated fact.
    in_case = np.isin(flag, (0, 3))[idx]                       # registered at the reading, a procedure opened
    by_item = first & item_dates[idx] & (f_basis[idx] > 0)     # the referral's own item dates its named person
    lone = (p_ev == 1) & ~by_item
    room = p_left + 6 < np.minimum(D_REF, f_day[idx]) - 1
    occupants = in_case & lone & ~conflict & first & (npers[idx] == 1) & p_before & room & (d.random(idx.size) < 0.35)
    moved_in = np.full(n, -1)                                  # the day other occupants say they moved in: after
    g = np.flatnonzero(occupants)                              # the registered person left, before the reference date
    moved_in[idx[g]] = d.integers(p_left[g] + 5, np.minimum(D_REF, f_day[idx[g]]) - 1)
    states = in_case & ~occupants & (lone | ((p_ev < 2) & ~lone & ~conflict & other_fact[idx]))
    stmt_month = np.where(states, MONTH[p_left], -1)
    stmt_other = np.where(in_case & conflict, np.where(p_before, d.integers(36, MONTH[f_day[idx]] + 1),
                                                       d.integers(24, 36, idx.size)), -1)
    told = states & ((p_ev == 0) | by_item)                    # a statement beside a decision's date or the item

    # A second order is on a dwelling another order also found empty. Where it rests on a referral, its item is a
    # record of the first order's case and names one of the persons registered there, so it must be true of that
    # person: the person had left before the item was made. An item made before the reference date, and an owner's
    # notice that names the day the person left, date the person, so they name a person whose other records date the
    # leaving too. Mail that came back with the addressee moved or unknown is written as returned mail and an owner's
    # notice as an owner's notice. The dwelling is drawn among those of the unit whose persons the item is true of.
    first_of = np.full(n, -1)
    second_person = np.full(n, -1)          # the person the item names (an index into the persons)
    second_day = np.full(n, -1)             # the day of leaving an owner's notice names, where it names one
    second_shows = np.zeros(n, int)         # 0 the day it was made only, 1 gone before the reference date, 2 after it
    late_second = np.zeros(n, bool)
    unpaired = 0
    taken = np.zeros(n, bool)
    for i in np.flatnonzero(flag == 2):
        referred, made = f_basis[i] > 0, int(f_item[i])
        base = (flag == 0) & (f_left < (made if referred else f_day[i]))
        fits = (p_left < made) & ((p_ev < 2) if (made < D_REF or names_day[i]) else True) if referred else None
        pool = np.zeros(0, int)
        for scope in ((f_unit == f_unit[i]) & ~taken, f_unit == f_unit[i], ~taken):
            cand = base & scope
            if referred:
                cand &= some(fits & cand[idx])
            pool = np.flatnonzero(cand)
            if pool.size:
                break
        if not pool.size:                   # no dwelling's records agree with the item: counted, and refused in main
            unpaired += 1
            first_of[i] = first_drawn[i]
            second_person[i] = pstart[first_drawn[i]] if referred else -1
            continue
        j = int(pool[d.integers(pool.size)])
        first_of[i], taken[j] = j, True
        if referred:
            who = pstart[j] + int(np.flatnonzero(fits[pstart[j]:pstart[j] + npers[j]])[0])
            second_person[i] = who
            if names_day[i]:
                second_day[i] = p_left[who]
            second_shows[i] = 1 if (made < D_REF or 0 <= second_day[i] < D_REF) else (2 if names_day[i] else 0)
            late_second[j] |= (made >= D_REF) and not names_day[i]
    # the short reading of a referral's item: one dated on or after the reference date (mail that came back then, a
    # notice given then that names no day) taken to show that the person left on or after it
    late_item = ((f_basis > 0) & (f_item >= D_REF) & ~names_day) | late_second
    after_item = after | (clean & ~off & ~some(conflict) & late_item)

    # Mail to a registered person that came back not collected or refused, on a referral no order was issued on, at
    # the rate of the register's other referrals. A refused item is one the person was there to refuse, so it is made
    # before that person left; an item not collected shows nothing of where the person was.
    M = C["other_mail"]
    has_mail = np.isin(flag, (0, 3)) & (d.random(n) < M["rate"][r])
    mail_person = pstart + np.floor(d.random(n) * npers).astype(int)
    mail_lodged = wd_between(d.random(n), D_REFERRALS_FROM, D_REFERRALS_FROM + 364)
    mail_item = WD[wd_index(mail_lodged) - wd_span(d.integers(3, 40, n))]
    mail_refused = has_mail & (mail_item < p_left[mail_person]) & (d.random(n) < M["refused"])
    # the two readings of such mail a file must not turn on: taken as showing the person gone on the day it came back
    # (a dwelling comes off where every person is then shown gone before the reference date), and a refused item on
    # or after the reference date taken as showing a later departure
    mailed = np.zeros(idx.size, bool)
    mailed[mail_person[has_mail & (mail_item < D_REF)]] = True
    off_mail = clean & every((((p_ev < 2) & p_before) | (mailed & ((p_ev == 2) | p_before))) & ~conflict
                             & ~(mailed & (p_ev < 2) & ~p_before))
    refused_late = np.zeros(idx.size, bool)
    refused_late[mail_person[mail_refused & (mail_item >= D_REF)]] = True
    after_refused = after | (clean & ~off & ~some(conflict) & some(refused_late))

    by_basis = [(int((basis == k).sum()), int((found & (basis == k)).sum())) for k in (0, 1, 2)]
    share_u = np.array([on_ref[unit == u].mean() for u in range(U) if (unit == u).any()])
    rate_u = [(found[(unit == u) & on_ref].mean(), found[(unit == u) & ~on_ref].mean()) for u in range(U)
              if min(((unit == u) & on_ref).sum(), ((unit == u) & ~on_ref).sum()) >= 100]
    sec = (flag == 2) & (f_basis > 0)
    return {"visited": visited, "found": n, "off": int(off.sum()), "stated_only": int(stated_only.sum()),
            "after": int(after.sum()), "after_wide": int(after_wide.sum()),
            "visit_only": int((clean & some(p_ev == 2) & ~off & ~after & ~some(conflict)).sum()),
            "disagree": int((clean & some(conflict)).sum()),
            "flags": [int((flag == k).sum()) for k in (1, 2, 3)],
            "stated_cases": int((clean & every(p_ev == 0)).sum()),
            "by_basis": by_basis, "before": int(hh_before.sum()), "after_item": int(after_item.sum()),
            "item_only": int((clean & every(p_ev == 2) & late_item).sum()),
            "off_by_basis": [int((off & (f_basis == k)).sum()) for k in (0, 1, 2)],
            "unit_referral_share": (float(share_u.min()), float(np.median(share_u)), float(share_u.max())),
            "units_referral_only": int((share_u == 1.0).sum()), "units_compared": len(rate_u),
            "units_referral_higher": int(sum(a > b for a, b in rate_u)),
            # second orders: on an area proposal, on returned mail, on an owner's notice; items that show the day
            # they were made only, the person gone before the reference date, the person left after it; items with
            # no dwelling whose records agree; dwellings other than the first pass drew
            "second": [int(((flag == 2) & (f_basis == k)).sum()) for k in (0, 1, 2)]
            + [int((sec & (second_shows == k)).sum()) for k in (0, 1, 2)]
            + [unpaired, int(((flag == 2) & (first_of != first_drawn)).sum())],
            # statements: persons with one, of them beside a decision's date or the referral's item, persons with a
            # second statement on the other side, dwellings where other occupants gave their moving-in day
            "statements": [int(states.sum()), int(told.sum()), int((stmt_other >= 0).sum()), int((moved_in >= 0).sum())],
            # mail not collected or refused on the found persons: items, refused, made before the reference date
            "mail": [int(has_mail.sum()), int(mail_refused.sum()), int((has_mail & (mail_item < D_REF)).sum())],
            "off_mail": int(off_mail.sum()), "after_refused": int(after_refused.sum()),
            # the short reading of a late item held throughout: the person it names is taken to have left on or
            # after the reference date, so a dwelling otherwise shown gone before it has records that disagree
            "off_item": int((off & ~late_item).sum()),
            # the state the build writes its records around: one row per order, then one per finding and per person
            "orders": {"unit": unit, "basis": basis, "day": day, "lodged": lodged, "item": item, "left": left,
                       "found": found},
            "findings": {"order": row, "npers": npers, "flag": flag, "first_of": first_of, "names_day": names_day,
                         "case_ev": case_ev, "off": off, "after": after, "after_wide": after_wide,
                         "stated_only": stated_only, "other_fact": other_fact, "moved_in": moved_in,
                         # a second order's item: the person it names, the day of leaving a notice names (-1 where
                         # it names none), and what it shows of that person. Its kind is the order's basis and its
                         # own day the order's item day: returned mail (the addressee moved or unknown) or an
                         # owner's notice, never mail that was not collected.
                         "second_person": second_person, "second_day": second_day, "second_shows": second_shows,
                         # mail not collected or refused on a referral without an order: whether the dwelling has
                         # one, the person it names, the days it came back and was lodged, and whether refused
                         "has_mail": has_mail, "mail_person": mail_person, "mail_item": mail_item,
                         "mail_lodged": mail_lodged, "mail_refused": mail_refused},
            # p_left is the person's own day of leaving. stmt_month is the month a statement names for the person
            # (STATEMENT_MONTH_MEANS; months counted from January 2023, -1 where there is no statement) and
            # stmt_other the month a second, disagreeing statement names.
            "persons": {"finding": idx, "p_before": p_before, "p_ev": p_ev, "conflict": conflict, "p_left": p_left,
                        "stmt_month": stmt_month, "stmt_other": stmt_other}}


def step2_world(rng, r):
    """Dwellings reached by a late-posted arrival (event on or before 1 January 2026, posted after the reading) and
    the households whose departure or death was posted late. One row per dwelling that receives arrivals."""
    cols = {k: [] for k in ("src", "multi", "has_dn", "status", "nhh", "consent", "e1", "whole_empty", "k", "e_other",
                            "u_wrong", "truth_status", "gap", "uniq_vac", "false_vac", "n_e1", "empties_avail")}
    for src, nat, zshare, p_multi, p_status, sizes in (
            (0, 3300, 0.64, (0.80, 0.55), (0.52, 0.40, 0.08), (0.70, 0.14, 0.08, 0.05, 0.03)),
            (1, 4000, 0.50, (0.58, 0.34), (0.60, 0.28, 0.12), (0.93, 0.07, 0.0, 0.0, 0.0))):
        n = int(rng.poisson(nat * (zshare if r == Z else 1 - zshare)))
        multi = rng.random(n) < p_multi[r]
        has_dn = (src == 1) & (rng.random(n) < 0.80)
        status = rng.choice(3, n, p=p_status)                    # 0 nobody registered, 1 occupied and stays so, 2 the
        nhh = rng.choice([1, 2, 3, 4, 5], n, p=sizes)            # household there left with a late-posted departure
        pc = np.where(status[:, None] == 1, [0.75, 0.20, 0.05], [0.56, 0.38, 0.06])
        u = rng.random(n)
        consent = (u > pc[:, 0]).astype(int) + (u > pc[:, 0] + pc[:, 1]).astype(int)   # 0 the owner's only part,
        p_e1 = 0.50 if src == 0 else 0.62                        # 1 no first-listed owner matches, 2 several parts
        n_e1 = rng.binomial(nhh, p_e1)
        kk = rng.integers(2, 9, n)
        e_other = rng.binomial(kk - 1, 0.35)
        u_wrong = rng.random(n) < 0.015
        truth_status = np.where(u_wrong, rng.choice(3, n, p=[0.45, 0.50, 0.05]), status)
        for k, v in (("src", np.full(n, src)), ("multi", multi), ("has_dn", has_dn), ("status", status), ("nhh", nhh),
                     ("consent", consent), ("e1", n_e1 > 0), ("n_e1", n_e1), ("whole_empty", rng.random(n) < 0.03),
                     ("k", kk), ("e_other", e_other), ("u_wrong", u_wrong), ("truth_status", truth_status),
                     ("gap", rng.exponential(35.0, n)), ("uniq_vac", rng.random(n) < 0.90),
                     ("false_vac", rng.random(n)), ("empties_avail", rng.random(n) < 0.75)):
            cols[k].append(v)
    w = {k: np.concatenate(v) for k, v in cols.items()}
    n_dep = int(rng.poisson(2250 * (0.47 if r == Z else 0.53)))
    w["sole_dep"] = int(rng.binomial(n_dep, 0.93)) + int((w["status"] == 2).sum())   # each replaced household left
    w["n_dep"] = n_dep + int((w["status"] == 2).sum())
    w["extra"] = rng.binomial(w["nhh"] - 1, 0.7)
    return w


def step2_counts(w, evidence="strict", window=None, truth=False):
    """(dwellings newly occupied, dwellings vacated) under one reading of which households the registers place."""
    addr_only = w["multi"] & ~w["has_dn"]
    trivial = ~addr_only
    U, M = w["consent"] == 0, w["consent"] == 2
    status = w["truth_status"] if truth else w["status"]
    if evidence == "address":                       # the posting read alone
        placed = trivial
        gain = (status == 0) & (trivial | w["whole_empty"])
    else:
        placed = trivial.copy()
        if evidence in ("strict", "owner", "owner_first_empty", "elim"):
            placed |= addr_only & U
        if evidence in ("strict", "later", "elim"):
            placed |= addr_only & w["e1"]
        gain = (status == 0) & placed
    gains = int(gain.sum())
    vac = w["sole_dep"] - int(((status == 2) & placed).sum())
    if evidence == "elim":                           # the only part of the consenting owner with nobody registered
        open_m = addr_only & M & ~placed
        gains += int((open_m & (w["status"] == 0) & (w["e_other"] == 0)).sum())
        gains += int((open_m & (w["status"] == 1) & (w["e_other"] == 1)).sum())
    if evidence == "owner_first_empty":              # the owner's first part with nobody registered, per household
        open_m = addr_only & M & ~placed
        gains += int(np.minimum(w["nhh"], 1 + w["e_other"])[open_m & (w["status"] == 0)].sum())
        gains += int(np.minimum(w["nhh"], w["e_other"])[open_m & (w["status"] == 1)].sum())
    if window is not None:                           # an arrival put in the dwelling a household had just left
        open_r = addr_only & ~placed
        vac -= int((open_r & (w["status"] == 2) & (w["gap"] <= window) & w["uniq_vac"]).sum())
        vac -= int((open_r & (w["status"] != 2) & (w["false_vac"] < 0.0004 * window)).sum())
    return gains, vac


def step2_over(w):
    """Every household posted without a dwelling number handed a dwelling of its own with nobody registered."""
    addr_only = w["multi"] & ~w["has_dn"]
    trivial = ~addr_only
    g = int(((w["status"] == 0) & trivial).sum())
    per = 1 + w["extra"]
    g += int(per[addr_only & (w["status"] == 0)].sum())
    g += int(per[addr_only & (w["status"] == 1) & w["empties_avail"]].sum())
    g += int(per[addr_only & (w["status"] == 2)].sum())
    vac = w["sole_dep"] - int(((w["status"] == 2) & trivial).sum())
    return g, vac


def step2_calibrated(w):
    """The households a later record places, read as a sample of all households posted without a dwelling number."""
    addr_only = w["multi"] & ~w["has_dn"]
    trivial = ~addr_only
    hh, hh_e1 = w["nhh"][addr_only], w["n_e1"][addr_only]
    st = w["status"][addr_only]
    x_gain = hh_e1[st == 0].sum() / max(1, hh_e1.sum())
    x_repl = hh_e1[st == 2].sum() / max(1, hh_e1.sum())
    g = int(((w["status"] == 0) & trivial).sum()) + x_gain * hh.sum()
    vac = w["sole_dep"] - int(((w["status"] == 2) & trivial).sum()) - x_repl * hh.sum()
    return float(g), float(vac)


def step2_residual(w):
    """The households the registers narrow to a consenting owner's several parts and no further: the recount of the
    graded figures with each left at its address and with each put in every part still open to it."""
    addr_only = w["multi"] & ~w["has_dn"]
    placed = ~addr_only | (addr_only & (w["consent"] == 0)) | (addr_only & w["e1"])
    open_m = addr_only & (w["consent"] == 2) & ~placed
    up = int((open_m & (w["status"] == 0)).sum()) + int((open_m & (w["status"] == 1) & (w["e_other"] >= 1)).sum())
    down_vac = int((open_m & (w["status"] == 2)).sum())
    return int(open_m.sum()), up, down_vac


def step3_world(rng, r):
    """Three years of physical events to the stock, each with the registers that record it and when the cadastre
    posts it. One row per dwelling gained or lost."""
    cols = {k: [] for k in ("kind", "sign", "year", "event", "posted", "ret", "mun", "acc", "occ", "u_pair", "u_merge",
                            "u_loc")}
    for ki, (name, (sign, n_year, zshare, p_ever, shape, scale, p_ret, p_mun, p_acc, p_occ)) in enumerate(EVENT_KINDS.items()):
        for year, start in ((2023, 0), (2024, D_2024), (2025, D_2025)):
            lam = n_year * YEAR_SCALE[year] * (zshare if r == Z else 1 - zshare)
            n = int(rng.poisson(lam))
            event = start + rng.integers(0, 365, n)
            lag = rng.gamma(shape, scale, n)
            posted = np.where(rng.random(n) < p_ever, event + lag, np.inf)
            occ_p = min(0.9, p_occ * (1.0 if year == 2025 else 1.2))
            for k, v in (("kind", np.full(n, ki)), ("sign", np.full(n, sign)), ("year", np.full(n, year)),
                         ("event", event), ("posted", posted), ("ret", rng.random(n) < p_ret),
                         ("mun", rng.random(n) < p_mun), ("acc", rng.random(n) < p_acc), ("occ", rng.random(n) < occ_p),
                         ("u_pair", rng.random(n)), ("u_merge", rng.random(n)), ("u_loc", rng.random(n))):
                cols[k].append(v)
    w = {k: np.concatenate(v) for k, v in cols.items()}
    # The day the cadastre posts on, on its own working days. "posted" above is the moment on the calendar clock and
    # every count of this step is taken on it; the posting day agrees with it at every reading and cut (CADASTRE_READ),
    # so the records the build writes from the day give the same counts.
    w["posted_day"] = office_days(w["posted"], CADASTRE_READ, not_before=w["event"])
    # addresses with registered persons and no dwelling part that are no dwelling at all (collective and statutory
    # addresses, buildings not yet complete, holiday buildings), and accommodation units of a household that lets
    # rooms in its own dwelling or has deregistered: neither is a stock event
    w["no_dwelling_addresses"] = int(rng.poisson((4700, 3900)[r]))
    w["rooms_units_occupied"] = int(rng.poisson((3350, 1420)[r]))
    return w


# the days the cadastre is read or counted at: last year's reading and cut-off, this year's reading, the cuts of the
# change-log grid, the cut-off (and the day before the calendar starts)
CADASTRE_READ = (-1, D_READ_PREV, D_CUT - 365, D_READ, D_REF + 90, D_REF + 181, D_REF + 273, D_CUT)

PAIR_MISS = {90: 0.035, 180: 0.012, 365: 0.003}     # two records of one event left unpaired at this date window
PAIR_MERGE = {90: 0.001, 180: 0.003, 365: 0.006}    # two events at one place taken for one at this date window


def step3_counts(w, route="account", window=180, parcel_only=False, cut=D_CUT, truth=False):
    """(dwellings standing on 1 January 2026 that the cadastre frame lacks, those of them with a registered
    household, occupied dwellings in the frame that are out of the stock, net movement of the stock in 2025) on one
    route. The frame is the cadastre as posted by the reading."""
    y25 = w["year"] == 2025
    p_read = w["posted"] <= D_READ
    p_prev = w["posted"] <= D_READ_PREV
    p_cut = w["posted"] <= cut
    known = p_cut | w["ret"] | w["mun"] | w["acc"]
    standing = ~y25 & ~p_prev                         # events before 2025 the cadastre had not posted a year ago
    if truth:
        known = np.ones_like(known)
    plus, minus = w["sign"] > 0, w["sign"] < 0
    if route == "frame":                              # the frame's own change between the two readings, no items
        mov = int(w["sign"][(y25 & p_read) | (standing & p_read)].sum())
        return 0, 0, 0, mov
    if route == "cadastre":                           # the change log by event date, as posted by the cut
        sel = y25 & p_cut
        return (int((sel & plus & ~p_read).sum()), int((sel & plus & w["occ"] & ~p_read).sum()),
                int((sel & minus & w["occ"] & ~p_read).sum()), int(w["sign"][sel].sum()))
    if route == "sum":                                # every register's events added, none paired
        nrec = p_cut.astype(int) + w["ret"] + w["mun"] + w["acc"]
        return None, None, None, int((w["sign"] * nrec)[y25].sum())
    sel = y25 & known
    mov = int(w["sign"][sel].sum())
    lack = (sel | (standing & known)) & ~p_read
    n_lack = int((lack & plus).sum())
    if not truth:
        twice = sel & ((p_cut.astype(int) + w["ret"] + w["mun"] + w["acc"]) >= 2)
        miss = twice & (w["u_pair"] < PAIR_MISS[window] + (0.010 if parcel_only else 0.0))
        merge = sel & (w["u_merge"] < PAIR_MERGE[window])
        mov += int(w["sign"][miss].sum()) - int(w["sign"][merge].sum())
        n_lack += int((miss & lack & plus).sum()) - int((merge & lack & plus).sum())
    item = lack & w["occ"]
    return n_lack, int((item & plus).sum()), int((item & minus).sum()), mov


def step3_remainder(w, route):
    """The falsification statistic: opening settled stock plus the movements a route books, less the frame and the
    dwellings the route names one by one as standing but unposted or posted but gone. A true account leaves zero."""
    y25 = w["year"] == 2025
    p_read, p_prev, p_cut = w["posted"] <= D_READ, w["posted"] <= D_READ_PREV, w["posted"] <= D_CUT
    known = p_cut | w["ret"] | w["mun"] | w["acc"]
    standing = ~y25 & ~p_prev & known                 # last year's list of settled items
    opening_less_frame0 = int(w["sign"][standing].sum())
    frame_change = int(w["sign"][(y25 & p_read)].sum()) + int(w["sign"][(standing & p_read)].sum())
    if route == "truth":
        mov = int(w["sign"][y25 & known].sum())
        items = int(w["sign"][(y25 & known & ~p_read) | (standing & ~p_read)].sum())
    elif route == "account":
        mov = step3_counts(w)[3]
        items = int(w["sign"][(y25 & known & ~p_read) | (standing & ~p_read)].sum())
    elif route == "frame":
        mov, items = frame_change, 0
    elif route == "cadastre":
        mov = int(w["sign"][y25 & p_cut].sum())
        items = int(w["sign"][y25 & p_cut & ~p_read].sum())
    else:                                             # every register's events added
        mov = step3_counts(w, "sum")[3]
        items = int(w["sign"][(y25 & known & ~p_read) | (standing & ~p_read)].sum())
    return opening_less_frame0 + mov - frame_change - items


def due(settled, provisional):
    return EUR_PER_DWELLING * (settled - ADVANCE_SHARE * provisional)


def main():
    rng = np.random.default_rng(SEED)
    prov = [int(c.sum()) for c in municipalities(rng)]
    w1 = [step1_world(rng, r) for r in (Z, V)]
    w2 = [step2_world(rng, r) for r in (Z, V)]
    w3 = [step3_world(rng, r) for r in (Z, V)]
    # both13: dwellings two reconciliation items touch (a whole dwelling let to tourists whose registered owner the
    # campaign also found gone by the reference date): in step 1's list and in step 3's, booked once, under stock.
    # late3: dwellings standing but missing from the frame whose first registered household arrived by a late
    # posting: no part in the frame for step 2 to place the household in, so they are stock items and nothing else.
    gold3 = [step3_counts(w) for w in w3]
    both13 = [int(rng.binomial(gold3[r][2], 0.08)) for r in (Z, V)]
    late3 = [int(rng.poisson((18, 12)[r])) for r in (Z, V)]

    def with_late(t, r, share=1.0):
        return (t[0], t[1] + int(round(share * late3[r])), t[2], t[3])

    print("CALIBRATION (every magnitude: its source, or flagged where no published figure is held)")
    for name, value, src in CAL:
        print("  %-88s %-48s %s" % (name, value, src))
    print("\nPOLICY VALUES (the circular's): advances on %.0f%% of the provisional count; EUR %d per occupied dwelling; "
          "reserve classes in steps of EUR %s" % (100 * ADVANCE_SHARE, EUR_PER_DWELLING, format(CLASS_STEP_EUR, ",")))

    # ---------------- each step's figures on each route ----------------
    def s1(r, route="golden"):
        w = w1[r]
        return {"golden": (w["off"], w["after"]), "all": (w["found"], 0),
                "stated": (w["stated_only"], w["after"])}[route]

    def s2(r, route="strict", **kw):
        if route == "over":
            return step2_over(w2[r])
        if route == "calibrated":
            return step2_calibrated(w2[r])
        return step2_counts(w2[r], route, **kw)

    def s3(r, route="account", **kw):
        w = w3[r]
        g = step3_counts(w)
        if route == "all_differences":                 # every address without a part added, every unit struck
            return (g[0] + w["no_dwelling_addresses"], g[1] + late3[r] + w["no_dwelling_addresses"],
                    g[2] + w["rooms_units_occupied"], step3_counts(w, "sum")[3])
        if route == "scaled":                          # the change log scaled by the returns' count of completions
            c = step3_counts(w, "cadastre")
            y25 = w["year"] == 2025
            comp = np.isin(w["kind"], (0, 1, 2))
            k = (y25 & comp & w["ret"]).sum() / max(1, (y25 & comp & (w["posted"] <= D_CUT)).sum())
            return with_late(tuple(k * x for x in c), r, k * c[1] / max(1, g[1]))
        if route == "frame":
            return step3_counts(w, route, **kw)
        c = step3_counts(w, route, **kw)               # a route finds the late-posted households' dwellings in the
        return with_late(c, r, c[1] / max(1, g[1]))    # share it finds the other occupied dwellings the frame lacks

    def settled(r, f1, f2, f3, stock_done=True):
        cross = both13[r] if stock_done else 0
        return prov[r] - f1[0] + (f2[0] - f2[1]) + (f3[1] - f3[2]) + cross

    def amount(r, f1, f2, f3, stock_done=True):
        return due(settled(r, f1, f2, f3, stock_done), prov[r])

    G1 = [s1(r) for r in (Z, V)]
    G2 = [s2(r) for r in (Z, V)]
    G3 = [s3(r) for r in (Z, V)]
    T2 = [step2_counts(w2[r], "strict", truth=True) for r in (Z, V)]
    T3 = [with_late(step3_counts(w3[r], truth=True), r) for r in (Z, V)]
    golden = [amount(r, G1[r], G2[r], G3[r]) for r in (Z, V)]
    truth = [amount(r, G1[r], T2[r], T3[r]) for r in (Z, V)]
    lines = [k * CLASS_STEP_EUR for k in range(1, 60)]

    def klass(x):
        return sum(1 for l in lines if x >= l)

    def room(x):
        return min(abs(x - l) for l in lines) / EUR_PER_DWELLING

    print("\nTHE WORLD")
    for r in (Z, V):
        w = w1[r]
        print("  %s: provisional count %d; campaign visited %d dwellings, found %d without a registered resident"
              % (REGIONS[r], prov[r], w["visited"], w["found"]))
        b = w["by_basis"]
        print("    step 1  orders on an area proposal %d, of them found without a registered resident %d (%.1f%%); on "
              "returned mail %d, found %d (%.1f%%); on an owner's notice %d, found %d (%.1f%%); on referral together "
              "%.1f%% of the orders and %.1f%% of the findings" % (
                  b[0][0], b[0][1], 100.0 * b[0][1] / b[0][0], b[1][0], b[1][1], 100.0 * b[1][1] / b[1][0],
                  b[2][0], b[2][1], 100.0 * b[2][1] / b[2][0], 100.0 * (b[1][0] + b[2][0]) / w["visited"],
                  100.0 * (b[1][1] + b[2][1]) / w["found"]))
        print("            share of a unit's orders issued on referral from %.0f%% to %.0f%% across the %d units "
              "(median %.0f%%, %d units with referral orders only); in %d of the %d units with 100 orders or more of "
              "each kind the referral orders find nobody more often; households gone before the reference date %d of "
              "the %d found; come off by reason of the order: area %d, returned mail %d, owner's notice %d" % (
                  100 * w["unit_referral_share"][0], 100 * w["unit_referral_share"][2], CAMPAIGN["units"][r],
                  100 * w["unit_referral_share"][1], w["units_referral_only"], w["units_referral_higher"],
                  w["units_compared"], w["before"], w["found"], *w["off_by_basis"]))
        print("    step 1  come off %d | shown gone after the reference date %d | the visit only %d | records "
              "disagree %d | struck before the reading %d | second order %d | appeared or appeal %d | decisions with "
              "a stated date only %d" % (w["off"], w["after"], w["visit_only"], w["disagree"], w["flags"][0],
                                         w["flags"][1], w["flags"][2], w["stated_only"]))
        a = w2[r]
        ao = a["multi"] & ~a["has_dn"]
        print("    step 2  dwellings reached by late-posted arrivals %d (households %d), of them posted with no "
              "dwelling number in a building of several %d (households %d); late-posted whole-household departures "
              "and last deaths %d, sole household of the dwelling %d" % (
                  a["multi"].size, int(a["nhh"].sum()), int(ao.sum()), int(a["nhh"][ao].sum()), a["n_dep"], a["sole_dep"]))
        print("            newly occupied %d, vacated %d, net %+d (the world's own placement: %d, %d)" % (
            G2[r][0], G2[r][1], G2[r][0] - G2[r][1], T2[r][0], T2[r][1]))
        e = w3[r]
        y25 = e["year"] == 2025
        print("    step 3  events of 2025: %d gained, %d lost; posted to the cadastre by the reading %d, by the "
              "cut-off %d; in no register %d" % (
                  int((y25 & (e["sign"] > 0)).sum()), int((y25 & (e["sign"] < 0)).sum()),
                  int((y25 & (e["posted"] <= D_READ)).sum()), int((y25 & (e["posted"] <= D_CUT)).sum()),
                  int((y25 & ~((e["posted"] <= D_CUT) | e["ret"] | e["mun"] | e["acc"])).sum())))
        print("            net movement of the stock in 2025 %+d; standing but missing from the frame %d, of them "
              "occupied %d; occupied and out of the stock %d; net on the count %+d (the world's own: %d, %d, %d); "
              "of the occupied dwellings the frame lacks, first household posted late %d; occupied dwellings out of "
              "the stock that verification also takes off (booked once, under stock) %d" % (
                  G3[r][3], G3[r][0], G3[r][1], G3[r][2], G3[r][1] - G3[r][2], T3[r][0], T3[r][1], T3[r][2],
                  late3[r], both13[r]))
        st = (e["year"] != 2025) & ~(e["posted"] <= D_READ_PREV) & ((e["posted"] <= D_CUT) | e["ret"] | e["mun"] | e["acc"]) \
            & ~(e["posted"] <= D_READ) & e["occ"]
        print("            of these, from events before 2025 that last year's settlement already listed and the "
              "cadastre had still not posted at the reading: %d of the occupied dwellings the frame lacks, %d of those "
              "out of the stock" % (int((st & (e["sign"] > 0)).sum()), int((st & (e["sign"] < 0)).sum())))
        print("    settled count %d; amount due EUR %s; class %d (limits EUR %s and %s; nearest limit %.0f dwellings "
              "away)" % (settled(r, G1[r], G2[r], G3[r]), format(int(round(golden[r])), ","), klass(golden[r]),
                         format(klass(golden[r]) * CLASS_STEP_EUR, ","),
                         format((klass(golden[r]) + 1) * CLASS_STEP_EUR, ","), room(golden[r])))

    # ---------------- the variant battery ----------------
    variants, refused = [], []
    for ev, win in (("strict", None), ("elim", None), ("strict", 30), ("strict", 60), ("strict", 90),
                    ("elim", 30), ("elim", 60), ("elim", 90)):
        for pw in (90, 180, 365):
            for parcel in (False, True):
                variants.append(("placement %s%s; events paired within %d days on %s" % (
                    {"strict": "by a later record or the owner's only part",
                     "elim": "also by the owner's only part with nobody registered"}[ev],
                    "" if win is None else ", an arrival within %d days put in the dwelling just left" % win,
                    pw, "the parcel" if parcel else "the parcel or the address"),
                    dict(evidence=ev, window=win), dict(window=pw, parcel_only=parcel)))
    refused.append(("a household whose owner has several parts with nobody registered counted as one dwelling newly "
                    "occupied", "refused: the circular says a household the registers do not place makes no dwelling "
                    "newly occupied"))
    refused.append(("only decisions that state a date taken as established", "refused: the circular says the decision "
                    "need not state the date"))
    refused.append(("events dated by the cadastre's posting date", "refused: the circular books a movement on the "
                    "date it happened"))
    refused.append(("postings with an event date after 1 January 2026 brought in", "refused: the circular counts the "
                    "state on the reference date"))
    fam = {"m": [[], []], "F2a": [[], []], "F2b": [[], []], "F3a": [[], []], "F3b": [[], []], "F3c": [[], []]}
    for label, k2, k3 in variants:
        for r in (Z, V):
            f2 = step2_counts(w2[r], **k2)
            f3 = with_late(step3_counts(w3[r], **k3), r)
            fam["m"][r].append(amount(r, G1[r], f2, f3))
            fam["F2a"][r].append(f2[0]); fam["F2b"][r].append(f2[1])
            fam["F3a"][r].append(f3[0]); fam["F3b"][r].append(f3[1]); fam["F3c"][r].append(f3[2])
    gcall = (klass(golden[Z]), klass(golden[V]))
    print("\nVARIANT BATTERY: %d rebuilds admitted (test: the rebuild contradicts no sentence of the circular and uses "
          "only records in the pack), %d refused" % (len(variants), len(refused)))
    moved = [v[0] for i, v in enumerate(variants) if (klass(fam["m"][Z][i]), klass(fam["m"][V][i])) != gcall]
    for r in (Z, V):
        sp = max(abs(x - golden[r]) for x in fam["m"][r]) / EUR_PER_DWELLING
        print("  %s: settled count from %+.0f to %+.0f dwellings about the golden (spread %.0f); nearest class limit "
              "%.0f dwellings away, %.1f times the spread" % (
                  REGIONS[r], (min(fam["m"][r]) - golden[r]) / EUR_PER_DWELLING,
                  (max(fam["m"][r]) - golden[r]) / EUR_PER_DWELLING, sp, room(golden[r]), room(golden[r]) / max(sp, 1e-9)))
    for i in (0, 6, 12, 18, 24, 30, 36, 47):
        print("  admitted  %s" % variants[i][0])
    print("  ... and %d more admitted on the same test; every admitted rebuild files classes %s: %s" % (
        len(variants) - 8, gcall, "yes" if not moved else "NO (%d move it)" % len(moved)))
    for label, why in refused:
        print("  %s  (%s)" % (why, label))

    own_ok = not moved
    spread_d = [max(abs(x - golden[r]) for x in fam["m"][r]) / EUR_PER_DWELLING for r in (Z, V)]
    if min(room(golden[r]) / max(spread_d[r], 1e-9) for r in (Z, V)) < 2.0:
        print("OWN CHECK FAIL: a class limit sits within twice the spread of the defensible forms")
        own_ok = False

    # ---------------- routes ----------------
    short2 = [s2(r, "address") for r in (Z, V)]
    over2 = [s2(r, "over") for r in (Z, V)]
    own2 = [s2(r, "owner") for r in (Z, V)]
    own2b = [s2(r, "owner_first_empty") for r in (Z, V)]
    later2 = [s2(r, "later") for r in (Z, V)]
    cal2 = [s2(r, "calibrated") for r in (Z, V)]
    short3 = [s3(r, "frame") for r in (Z, V)]
    cad3 = [s3(r, "cadastre") for r in (Z, V)]
    over3 = [s3(r, "all_differences") for r in (Z, V)]
    scaled3 = [s3(r, "scaled") for r in (Z, V)]
    all1 = [s1(r, "all") for r in (Z, V)]
    stated1 = [s1(r, "stated") for r in (Z, V)]

    def bands(key, r, g):
        f = fam[key][r] + [g]
        lo, hi = min(f), max(f)
        lo, hi = lo - 0.25 * (hi - lo), hi + 0.25 * (hi - lo)
        graded = (min(g - 1.5 * (g - lo), g - 0.03 * abs(g)), max(g + 1.5 * (hi - g), g + 0.03 * abs(g)))
        plain = (min(lo, g - 0.03 * abs(g)), max(hi, g + 0.03 * abs(g)))
        return plain, graded

    def inside(key, r, g, x, graded=True):
        b = bands(key, r, g)[1 if graded else 0]
        return b[0] <= x <= b[1]

    print("\nSTEP FIGURES BY ROUTE (Zahodna / Vzhodna)")
    print("  step 1 come off: golden %d / %d | net of the dwellings booked under stock %d / %d (a defensible form, "
          "inside the graded interval) | every finding struck %d / %d | decisions with a stated date only %d / %d"
          % (G1[Z][0], G1[V][0], G1[Z][0] - both13[Z], G1[V][0] - both13[V], all1[Z][0], all1[V][0],
             stated1[Z][0], stated1[V][0]))
    print("  step 1 left on or after the reference date: golden %d / %d | keeping cases that also hold a disagreeing "
          "record %d / %d (a defensible form, inside the graded interval) | with the persons who appeared or won an "
          "appeal added %d / %d (not a departure; outside) | with every referral item dated on or after the reference "
          "date read as a later departure %d / %d (it shows the day it was made; outside); findings on referral with "
          "nothing dated but such an item and the visit %d / %d" % (
              G1[Z][1], G1[V][1], w1[Z]["after_wide"], w1[V]["after_wide"],
              G1[Z][1] + w1[Z]["flags"][2], G1[V][1] + w1[V]["flags"][2], w1[Z]["after_item"], w1[V]["after_item"],
              w1[Z]["item_only"], w1[V]["item_only"]))
    for name, key, i, rows in (
            ("step 2 newly occupied", "F2a", 0, (("golden", G2), ("posting read alone", short2), ("handed an empty dwelling", over2),
                                                 ("owner's only part alone", own2), ("owner's first empty part", own2b),
                                                 ("later record alone", later2), ("later records read as a sample", cal2))),
            ("step 2 vacated", "F2b", 1, (("golden", G2), ("posting read alone", short2), ("handed an empty dwelling", over2),
                                          ("owner's only part alone", own2), ("owner's first empty part", own2b),
                                          ("later record alone", later2), ("later records read as a sample", cal2))),
            ("step 3 standing, missing from the frame", "F3a", 0, (("golden", G3), ("frame as the stock", short3), ("change log by event date", cad3),
                                               ("every difference applied", over3), ("change log scaled by the returns", scaled3))),
            ("step 3 of them occupied", "F3b", 1, (("golden", G3), ("frame as the stock", short3),
                                                                   ("change log by event date", cad3), ("every difference applied", over3),
                                                                   ("change log scaled by the returns", scaled3))),
            ("step 3 occupied, out of the stock", "F3c", 2, (("golden", G3), ("frame as the stock", short3),
                                                             ("change log by event date", cad3), ("every difference applied", over3),
                                                             ("change log scaled by the returns", scaled3)))):
        gz, gv = rows[0][1][Z][i], rows[0][1][V][i]
        bz, bv = bands(key, Z, gz)[1], bands(key, V, gv)[1]
        print("  %s: graded interval %.0f to %.0f / %.0f to %.0f" % (name, bz[0], bz[1], bv[0], bv[1]))
        for label, vals in rows:
            x, y = vals[Z][i], vals[V][i]
            tag = "" if label == "golden" else ("  inside" if inside(key, Z, gz, x) and inside(key, V, gv, y) else "  outside")
            print("      %-34s %9.0f / %9.0f%s" % (label, x, y, tag))

    # the full account of 2025 with last year's outstanding items forgotten (a sub-route inside step 3)
    yo = []
    for r in (Z, V):
        e = w3[r]
        st = (e["year"] != 2025) & ~(e["posted"] <= D_READ_PREV) & ((e["posted"] <= D_CUT) | e["ret"] | e["mun"] | e["acc"]) \
            & ~(e["posted"] <= D_READ) & e["occ"]
        yo.append((G3[r][0], G3[r][1] - int((st & (e["sign"] > 0)).sum()), G3[r][2] - int((st & (e["sign"] < 0)).sum()), G3[r][3]))
    am = [amount(r, G1[r], G2[r], yo[r]) for r in (Z, V)]
    print("  step 3 with the year's account closed and last year's outstanding items forgotten: occupied dwellings the "
          "frame lacks %d / %d (%s), out of the stock %d / %d (%s); classes %d / %d against %d / %d (Zahodna %.0f "
          "dwellings %s its lower limit; both of the step's figures are lost on it either way)" % (
              yo[Z][1], yo[V][1], "inside" if all(inside("F3b", r, G3[r][1], yo[r][1]) for r in (Z, V)) else "outside",
              yo[Z][2], yo[V][2], "inside" if all(inside("F3c", r, G3[r][2], yo[r][2]) for r in (Z, V)) else "outside",
              klass(am[Z]), klass(am[V]), gcall[0], gcall[1],
              abs(klass(golden[Z]) * CLASS_STEP_EUR - am[Z]) / EUR_PER_DWELLING,
              "past" if am[Z] < klass(golden[Z]) * CLASS_STEP_EUR else "inside"))

    # ---------------- condition (a): the ownership basis extended to every arrival with a consenting owner ----------------
    print("\nCONDITION (a): the Office's ownership basis extended to every arrival with a consenting owner, the rest "
          "left at the address")
    a_fail = False
    for label, vals in (("the owner's only part", own2), ("the owner's first empty part where there are several", own2b)):
        ins_a = all(inside("F2a", r, G2[r][0], vals[r][0]) for r in (Z, V))
        ins_b = all(inside("F2b", r, G2[r][1], vals[r][1]) for r in (Z, V))
        am = [amount(r, G1[r], vals[r], G3[r]) for r in (Z, V)]
        print("  %s: newly occupied %d / %d (golden %d / %d) %s; vacated %d / %d (golden %d / %d) %s; classes filed "
              "%d / %d (golden %d / %d): %s" % (
                  label, vals[Z][0], vals[V][0], G2[Z][0], G2[V][0], "INSIDE the band" if ins_a else "outside the band",
                  vals[Z][1], vals[V][1], G2[Z][1], G2[V][1], "inside the band" if ins_b else "outside the band",
                  klass(am[Z]), klass(am[V]), gcall[0], gcall[1],
                  "a wrong class" if (klass(am[Z]), klass(am[V])) != gcall else "the golden's classes"))
        a_fail |= ins_a
    if a_fail:
        print("OWN CHECK FAIL: the ownership route lands step 2's first figure, so step 2 is not hard")
        own_ok = False

    # ---------------- condition (b): step 1's short route against the classes ----------------
    b1 = [amount(r, all1[r], G2[r], G3[r]) for r in (Z, V)]
    print("\nCONDITION (b): step 1's short route alone (every finding struck) files classes %d / %d against %d / %d: "
          "it %s a class by itself, so no missed call may be credited to step 1" % (
              klass(b1[Z]), klass(b1[V]), gcall[0], gcall[1],
              "MOVES" if (klass(b1[Z]), klass(b1[V])) != gcall else "does not move"))
    if klass(b1[Z]) == gcall[0] or klass(b1[V]) == gcall[1]:
        print("OWN CHECK FAIL: step 1's short route leaves a region in its class")
        own_ok = False

    # ---------------- the campaign: a finding follows from the reason of the order ----------------
    print("\nTHE CAMPAIGN'S ORDERS (a finding is the dwelling's state on the day of the call; the reason on file for "
          "the order decides how often that state is empty)")
    for r in (Z, V):
        w = w1[r]
        (na, fa), (nm, fm), (no, fo) = w["by_basis"]
        ref_rate, area_rate = (fm + fo) / (nm + no), fa / na
        ok = ref_rate > 5 * area_rate and w["units_referral_higher"] == w["units_compared"] >= 5 \
            and w["unit_referral_share"][2] - w["unit_referral_share"][0] > 0.5
        print("  %s: nobody registered found living there at %.1f%% of the orders on referral and %.1f%% of the orders "
              "on an area proposal (%.1f times); in %d of %d units compared; a unit's share of orders on referral runs "
              "from %.0f%% to %.0f%%: %s" % (
                  REGIONS[r], 100 * ref_rate, 100 * area_rate, ref_rate / area_rate, w["units_referral_higher"],
                  w["units_compared"], 100 * w["unit_referral_share"][0], 100 * w["unit_referral_share"][2],
                  "holds" if ok else "FAILS"))
        own_ok &= ok
    # ---- the records behind step 1's states (drawn in core, so that the build writes each record as what it is) ----
    print("\nSTEP 1'S RECORDS (the build writes them from core's rows; none dates a person against the states above)")
    for r in (Z, V):
        w = w1[r]
        sc, st, ml = w["second"], w["statements"], w["mail"]
        print("  %s: second orders on an area proposal %d, on returned mail %d, on an owner's notice %d; of the %d "
              "items, %d show only the day they were made, %d name a person the case's other records also show gone "
              "before the reference date, %d are notices naming a day on or after it; items with no dwelling whose "
              "records agree %d" % (REGIONS[r], sc[0], sc[1], sc[2], sc[1] + sc[2], sc[3], sc[4], sc[5], sc[6]))
        print("      statements (each names the month in which, by the statement, the registered person moved away): "
              "%d persons, %d of them beside a decision's stated date or the referral's item and on the same side of "
              "the reference date; %d persons with a second statement on the other side; other occupants' moving-in "
              "day in %d dwellings" % (st[0], st[1], st[2], st[3]))
        print("      mail that came back not collected or refused, on a referral without an order: %d found dwellings "
              "(rate %.4f a dwelling, the register's other referrals'), %d refused, %d made before the reference "
              "date; read as showing the person gone, %d dwellings would come off (golden %d, %s the graded "
              "interval; the classes then filed %d / %d); a refused item on or after the reference "
              "date read as a later departure gives %d (golden %d)" % (
                  ml[0], CAMPAIGN["other_mail"]["rate"][r], ml[1], ml[2], w["off_mail"], w["off"],
                  "inside" if abs(w["off_mail"] - w["off"]) <= 0.03 * w["off"] else "OUTSIDE",
                  *[klass(amount(q, (w1[q]["off_mail"], 0), G2[q], G3[q])) for q in (Z, V)],
                  w["after_refused"], w["after"]))
        print("      a referral item dated on or after the reference date read throughout as a later departure of the "
              "person it names (the circular: it shows the day it was made): %d dwellings would come off (golden %d, "
              "%s the graded interval), class %d against %d" % (
                  w["off_item"], w["off"], "inside" if abs(w["off_item"] - w["off"]) <= 0.03 * w["off"] else "outside",
                  klass(amount(r, (w["off_item"], 0), G2[r], G3[r])), gcall[r]))
        if sc[6] or (klass(amount(r, (w["off_mail"], 0), G2[r], G3[r])) != gcall[r]):
            print("OWN CHECK FAIL: a second order's item dates a person against the case, or uncollected mail moves a class")
            own_ok = False

    # ---- the offices' clocks: every date an office makes sits on its working days, none carries a neighbour's load ----
    print("\nTHE OFFICES' CLOCKS (dates on a day off; the highest weekday's median daily count over the median of all "
          "working days; the days next to a holiday over the ten working days about them)")
    ref = [w1[r]["orders"]["basis"] > 0 for r in (Z, V)]
    clocks = (("inspection calls that record a finding", np.concatenate([w1[r]["orders"]["day"] for r in (Z, V)]), None, None),
              ("referrals lodged with the administrative units", np.concatenate([w1[r]["orders"]["lodged"][ref[r]] for r in (Z, V)]), None, None),
              ("referral items (the post's return, the owner's notice)", np.concatenate([w1[r]["orders"]["item"][ref[r]] for r in (Z, V)]), None, None),
              ("cadastre postings from 1 January 2025 to the cut-off", np.concatenate([w3[r]["posted_day"] for r in (Z, V)]), D_2025, D_CUT))
    for label, days, lo, hi in clocks:
        n_off, wk, hol = clock_profile(days, lo, hi)
        print("  %-58s %d on a day off; weekday %.2f; beside a holiday %.2f: %s" % (
            label, n_off, wk, hol, "holds" if n_off == 0 and max(wk, hol) <= 1.3 else "FAILS"))
        own_ok &= n_off == 0 and max(wk, hol) <= 1.3
    for r in (Z, V):
        e = w3[r]
        same = all((((e["posted"] <= a) == ((e["posted_day"] >= 0) & (e["posted_day"] <= a))).all()) for a in CADASTRE_READ[1:])
        early = int(((e["posted_day"] >= 0) & (e["posted_day"] < e["event"])).sum())
        print("  %s: the cadastre's posting day agrees with the posting moment at every reading and cut: %s; postings "
              "dated before their event %d of %d" % (REGIONS[r], "yes" if same else "NO", early, int((e["posted_day"] >= 0).sum())))
        own_ok &= same

    # the waiting time of a referral is assumed, and step 1's counts move with it: what the settings about the filed
    # one would file, on this draw (the other steps' figures do not depend on it)
    filed = CAMPAIGN["wait"]
    print("  the days from a referral's lodging to the call are assumed (12 and a gamma of shape 2, scale %.0f / %.0f); "
          "dwellings that come off, classes and dwellings to the nearest limit at the settings about it:" % filed[2])
    for step in (-3, -2, -1, 0, 1, 2, 3):
        CAMPAIGN["wait"] = (filed[0], filed[1], (filed[2][Z] + step, filed[2][V] + step))
        again = np.random.default_rng(SEED)
        municipalities(again)
        t = [step1_world(again, r) for r in (Z, V)]
        am = [amount(r, (t[r]["off"], t[r]["after"]), G2[r], G3[r]) for r in (Z, V)]
        am_yo = [amount(r, (t[r]["off"], t[r]["after"]), G2[r], yo[r]) for r in (Z, V)]
        print("      scale %2.0f / %2.0f: come off %d / %d, classes %d / %d, nearest limit %.0f / %.0f dwellings away; "
              "step 3's account with last year's outstanding items forgotten files %d / %d%s" % (
                  filed[2][Z] + step, filed[2][V] + step, t[Z]["off"], t[V]["off"], klass(am[Z]), klass(am[V]),
                  room(am[Z]), room(am[V]), klass(am_yo[Z]), klass(am_yo[V]), "  (filed)" if step == 0 else ""))
    CAMPAIGN["wait"] = filed

    # ---------------- condition (c): the recount of the unplaced households ----------------
    print("\nCONDITION (c): households the registers narrow to a consenting owner's several parts and no further")
    for r in (Z, V):
        n_open, up, down = step2_residual(w2[r])
        pa, pb = bands("F2a", r, G2[r][0])[0], bands("F2b", r, G2[r][1])[0]
        ok = pa[0] <= G2[r][0] <= G2[r][0] + up <= pa[1] and pb[0] <= G2[r][1] - down <= G2[r][1] <= pb[1]
        print("  %s: %d such dwellings; newly occupied recounts from %d (all left at the address) to %d (each in a "
              "part with nobody registered), band %.0f to %.0f; vacated recounts from %d to %d, band %.0f to %.0f: %s"
              % (REGIONS[r], n_open, G2[r][0], G2[r][0] + up, pa[0], pa[1], G2[r][1] - down, G2[r][1], pb[0], pb[1],
                 "every recount inside" if ok else "A RECOUNT LEAVES THE BAND"))
        own_ok &= ok

    # ---------------- setting grids of the shortcuts ----------------
    print("\nSETTING GRIDS (no one setting lands two of a step's graded figures)")
    for win in (15, 30, 60, 90, 180):
        vals = [step2_counts(w2[r], "address", window=win) for r in (Z, V)]
        la = all(inside("F2a", r, G2[r][0], vals[r][0]) for r in (Z, V))
        lb = all(inside("F2b", r, G2[r][1], vals[r][1]) for r in (Z, V))
        print("  step 2, the posting read alone with an arrival within %3d days put in the dwelling just left: newly "
              "occupied %d / %d %s, vacated %d / %d %s" % (win, vals[Z][0], vals[V][0], "lands" if la else "misses",
                                                             vals[Z][1], vals[V][1], "lands" if lb else "misses"))
        own_ok &= not (la and lb)
    for cut, label in ((D_READ, "12 January"), (D_REF + 90, "31 March"), (D_REF + 181, "30 June"),
                       (D_REF + 273, "30 September"), (D_CUT, "30 November")):
        vals = [s3(r, "cadastre", cut=cut) for r in (Z, V)]
        land = [all(inside(k, r, G3[r][i], vals[r][i]) for r in (Z, V)) for i, k in enumerate(("F3a", "F3b", "F3c"))]
        print("  step 3, the change log by event date as posted by %-12s: missing from the frame %d / %d %s, of "
              "them occupied %d / %d %s, out of the stock %d / %d %s" % (
                  label, vals[Z][0], vals[V][0], "lands" if land[0] else "misses", vals[Z][1], vals[V][1],
                  "lands" if land[1] else "misses", vals[Z][2], vals[V][2], "lands" if land[2] else "misses"))
        own_ok &= not (land[1] and land[2])

    # ---------------- the falsification check ----------------
    rem = {k: sum(step3_remainder(w3[r], k) for r in (Z, V)) for k in ("truth", "account", "frame", "cadastre", "sum")}
    print("\nFALSIFICATION CHECK (opening settled stock plus the movements booked, less the frame and the dwellings "
          "named one by one; a true account leaves zero): the account %d; the frame as the stock %d; the change log "
          "by event date %d; every register's events added %d" % (rem["account"], rem["frame"], rem["cadastre"], rem["sum"]))

    if not own_ok:
        print("CORE FAIL  ag_task2: an own check failed")
        sys.exit(1)

    # ---------------- the spec ----------------
    def member_map(f1, f2, f3, stock_done=True):
        return {REGIONS[r]: amount(r, f1[r], f2[r], f3[r], stock_done) for r in (Z, V)}

    lat_m = {"S2": member_map(G1, short2, G3), "S3": member_map(G1, G2, short3, False),
             "S2+S3": member_map(G1, short2, short3, False)}
    rig_m = member_map(G1, own2, cad3)
    direct_m = {REGIONS[r]: due(prov[r] - w1[r]["found"], prov[r]) for r in (Z, V)}
    # the demanding step is made on every run route; the routes differ on the two hard steps
    generous_m = member_map(G1, over2, over3)
    calibrated_m = member_map(G1, cal2, scaled3)
    hedge_m = {REGIONS[r]: due(prov[r], prov[r]) for r in (Z, V)}
    cutoff_m = member_map(G1, short2, cad3)
    members = {REGIONS[r]: {"lines": lines, "truth": truth[r], "golden": golden[r], "family": fam["m"][r],
                            "routes": {"direct": direct_m[REGIONS[r]], "rigorous": rig_m[REGIONS[r]]}} for r in (Z, V)}

    figures = []
    SENT = {
        "F1a": "%s: dwellings that come off because the case's records show every person registered there gone before "
               "1 January 2026",
        "F1b": "%s: dwellings the campaign found without a registered resident whose records show the departure on or "
               "after 1 January 2026",
        "F2a": "%s: dwellings that gained their first registered household, as at the start of 2026, through postings "
               "made after the provisional reading",
        "F2b": "%s: dwellings that lost their last registered household, as at the start of 2026, through postings made "
               "after the provisional reading",
        "F3b": "%s: occupied dwellings standing at the start of 2026 that the cadastre as read for the provisional count "
               "did not hold",
        "F3c": "%s: occupied dwellings in the cadastre as read for the provisional count that had left the housing "
               "stock before 1 January 2026",
    }

    def fig(fid, step, sentence, weight, r, g, family, s2v, s3v, routes):
        figures.append({"id": "%s_%s" % (fid, "ZS" if r == Z else "VS"), "step": step, "sentence": sentence,
                        "weight": weight, "golden": float(g), "family": [float(x) for x in family],
                        "lattice": {"S2": float(s2v), "S3": float(s3v), "S2+S3": float(s2v if step == "R2" else s3v if step == "R3" else g)},
                        "routes": {k: float(v) for k, v in routes.items()}})
    for r in (Z, V):
        for i, fid in enumerate(("F1a", "F1b")):
            g = G1[r][i]
            # F1a's family holds the line net of dwellings booked under stock; F1b's the count that keeps a case
            # with a disagreeing record for another person
            net = [g - both13[r]] if fid == "F1a" else [w1[r]["after_wide"]]
            fig(fid, "R1", SENT[fid] % REGIONS[r], 1.0, r, g, [g] * (len(variants) - len(net)) + net, g, g,
                {"rigorous": g, "generous": g, "calibrated": g, "hedge": g, "cutoff": g})
        for i, (fid, wgt) in enumerate((("F2a", 1.5), ("F2b", 1.0))):
            g = G2[r][i]
            fig(fid, "R2", SENT[fid] % REGIONS[r], wgt, r, g, fam[fid][r], short2[r][i], g,
                {"rigorous": own2[r][i], "generous": over2[r][i], "calibrated": cal2[r][i], "hedge": short2[r][i], "cutoff": short2[r][i]})
        for i, fid in ((1, "F3b"), (2, "F3c")):     # the gross list of missing dwellings is printed, not graded
            g = G3[r][i]
            fig(fid, "R3", SENT[fid] % REGIONS[r], 1.0, r, g, fam[fid][r], g, short3[r][i],
                {"rigorous": cad3[r][i], "generous": over3[r][i], "calibrated": scaled3[r][i], "hedge": short3[r][i], "cutoff": cad3[r][i]})

    def ofs(f2, f3, step):
        figs = {}
        for r in (Z, V):
            tag = "ZS" if r == Z else "VS"
            if step == "R2":
                figs["F2a_" + tag], figs["F2b_" + tag] = float(f2[r][0]), float(f2[r][1])
            else:
                figs["F3b_" + tag], figs["F3c_" + tag] = float(f3[r][1]), float(f3[r][2])
        return {"members": member_map(G1, f2, f3), "figures": figs}
    # the obvious one-step fix once each problem is named: for step 2 whichever single join comes closer
    best2 = min((own2, later2), key=lambda v: sum(abs(v[r][0] - G2[r][0]) for r in (Z, V)))
    stumps = {
        "S2": {"axis": "unit", "opens": REGIONS[Z],
               "said_out_loud": "Occupancy is counted per dwelling, and many late arrivals are posted to an apartment "
                                "building with no dwelling number, so each has to be placed before a dwelling can be "
                                "called newly occupied or vacated.",
               "steps_left": 5, "precedents": ["N27", "L03"],
               "sides": {"over": member_map(G1, over2, G3)}, "one_fact_shortcut": ofs(best2, G3, "R2")},
        "S3": {"axis": "when", "opens": REGIONS[V],
               "said_out_loud": "The cadastre as read for the provisional count is not the stock on 1 January: the "
                                "stock has to be carried from last year's settled figure through the year's events, "
                                "each once, whichever register holds it.",
               "steps_left": 5, "precedents": ["L70", "L44"],
               "sides": {"over": member_map(G1, G2, over3)}, "one_fact_shortcut": ofs(G2, cad3, "R3")},
    }
    spec = {
        "task": "ag_task2", "rubric": "v6", "call": "lines", "profile": "each",
        "members": members, "stumps": stumps, "lattice": lat_m,
        "falsification": {"check": "opening settled stock plus the movements booked, less the cadastre frame and the "
                                   "dwellings named one by one; a true account leaves zero",
                          "observes_target": False, "truth": float(rem["truth"]), "golden": float(rem["account"]),
                          "rivals": {"frame as the stock": float(rem["frame"]), "change log by event date": float(rem["cadastre"]),
                                     "every register added": float(rem["sum"])}},
        "run_routes": {"generous": generous_m, "calibrated": calibrated_m, "hedge": hedge_m, "cutoff": cutoff_m},
        "steps": {"R1": {"title": "dwellings that come off on the campaign's case files", "stumps": [], "share": 20.0},
                  "R2": {"title": "dwellings newly occupied and vacated through late postings", "stumps": ["S2"], "share": 28.0},
                  "R3": {"title": "the 2025 stock account and its occupied dwellings", "stumps": ["S3"], "share": 27.0}},
        "figures": figures,
    }
    print("\nGRADED INTERVALS (the family's range widened by a quarter, stretched by half about the golden, never "
          "narrower than 3 per cent each side)")
    for f in figures:
        fm = f["family"] + [f["golden"]]
        lo, hi = min(fm), max(fm)
        lo, hi = lo - 0.25 * (hi - lo), hi + 0.25 * (hi - lo)
        g = f["golden"]
        print("  %-7s golden %5.0f  interval %5.0f to %5.0f" % (
            f["id"], g, min(g - 1.5 * (g - lo), 0.97 * g), max(g + 1.5 * (hi - g), 1.03 * g)))
    print("\nVALID ROUTES (admitted forms; newly occupied, vacated, settled count, class; Zahodna / Vzhodna)")
    for label, kw in (("a later record or the owner's only part (the golden)", dict(evidence="strict")),
                      ("also the owner's only part with nobody registered", dict(evidence="elim")),
                      ("the golden's evidence and an arrival within 30 days put in the dwelling just left", dict(evidence="strict", window=30)),
                      ("the golden's evidence and an arrival within 90 days put in the dwelling just left", dict(evidence="strict", window=90)),
                      ("elimination and the 90 day match together", dict(evidence="elim", window=90))):
        v = [step2_counts(w2[r], **kw) for r in (Z, V)]
        am = [amount(r, G1[r], v[r], G3[r]) for r in (Z, V)]
        print("  %-82s %d / %d, %d / %d, %d / %d, %d / %d" % (
            label, v[Z][0], v[V][0], v[Z][1], v[V][1], settled(Z, G1[Z], v[Z], G3[Z]), settled(V, G1[V], v[V], G3[V]),
            klass(am[Z]), klass(am[V])))
    print("  the pairing of two records of one event at 90, 180 or 365 days, on the parcel or on the parcel or the "
          "address, moves no graded figure and no class; the net movement of the stock in 2025 runs from %s to %s "
          "in Zahodna and %s to %s in Vzhodna" % tuple(
              f(step3_counts(w3[r], window=wn, parcel_only=po)[3] for wn in (90, 180, 365) for po in (False, True))
              for r in (Z, V) for f in (min, max)))
    print("\nROUTES AGAINST THE CLASSES (amount due in EUR; class)")
    for label, mp in (("golden", {REGIONS[r]: golden[r] for r in (Z, V)}), ("the world's own", {REGIONS[r]: truth[r] for r in (Z, V)}),
                      ("step 2 short route alone", lat_m["S2"]), ("step 3 short route alone", lat_m["S3"]),
                      ("both short routes", lat_m["S2+S3"]), ("step 2 over-corrected alone", stumps["S2"]["sides"]["over"]),
                      ("step 3 over-corrected alone", stumps["S3"]["sides"]["over"]), ("direct", direct_m), ("rigorous", rig_m),
                      ("generous", generous_m), ("calibrated", calibrated_m), ("hedge", hedge_m), ("cut-off", cutoff_m)):
        print("  %-28s %12s (%d)   %12s (%d)   %s" % (
            label, format(int(round(mp[REGIONS[Z]])), ","), klass(mp[REGIONS[Z]]),
            format(int(round(mp[REGIONS[V]])), ","), klass(mp[REGIONS[V]]),
            "" if label in ("golden", "the world's own") else (
                "wrong" if (klass(mp[REGIONS[Z]]), klass(mp[REGIONS[V]])) != gcall else "THE GOLDEN'S CLASSES")))
    print()
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
