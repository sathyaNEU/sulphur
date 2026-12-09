"""The Judicial Branch of the State of Halvern's systems around core.py's world: the file names, the courts' codes,
the twenty arraignment judges' names, case and booking numbers, the date and clock time of each arraignment inside its
quarter-month, the booking before it and the release after it, and the jail's own record of each stay. Nothing here
moves a month, an amount, a posting or a stay core.py draws; every estimator lives in core.py.
"""
import calendar
import datetime as dt
import functools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Judicial Branch of the State of Halvern"
AOC = "Administrative Office of the Courts"
PEOPLE = {"pretrial": "Haley Lambert", "analyst": "Justin Allen", "cca": "Robert Preston",
          "chief": "Jonathan Lewis", "stats": "Karen Harrison", "counsel": "Patricia Harris",
          "jail": "Sonia Thompson", "aoc": "Amy Butler"}
AS_OF = "2026-02-09"
EXTRACT = dt.datetime(2026, 1, 9, 5, 42)          # the clerk's and the jail's extracts, 9 January 2026
UPGRADE = dt.datetime(2023, 6, 12)                 # the clerk's case management upgrade
FILES = {
    "arr": "arraignments_2021_2025.csv",
    "jail": "jail_releases_2021_2025.csv",
    "cal": "arraignment_calendar_2021_2025.csv",
    "judges": "judges.csv",
    "case": "caseload_statistics_2019_2025.csv",
    "report": "pretrial_monthly_report_2019_2025.xlsx",
    "sched": "bail_schedule_2027.pdf",
    "plan": "pretrial_plan_2027.pdf",
    "order": "judicial_appointments_order_2026.pdf",
    "bulletin": "legislative_bulletin_2025.pdf",
    "xwalk": "charge_class_crosswalk.csv",
    "fta": "failure_to_appear_2023_2025.csv",
    "staff": "pretrial_staffing_2025.xlsx",
}
DISTRACTORS = ["fta", "staff"]
CODE = {"Ashby": "ASH", "Brennock": "BRN", "Calloway": "CAL", "Dunmore": "DUN", "Easterby": "EAS",
        "Fallowfield": "FAL", "Greyhaven": "GRY"}
NAMES = C.NAMES
# the rotation's twenty arraignment judges (guard.py names --geo us --seed 3738), index = core's judge number
JUDGES = ["Kenneth Martin", "Benjamin Williams", "Kimberly Reed", "Antonio Phillips", "Marissa Sexton",
          "Tracy Harrington", "Lisa Estes", "Elizabeth Hunt", "Wendy Miller", "Michelle Anderson", "Christina Forbes",
          "Alison Mathews", "Wanda Perkins", "Michaela Wright", "Andrea Sutton", "Vincent Roy", "Stacy Alvarez",
          "Mary Johnson", "Suzanne Howard", "Kristina Gonzalez"]
JUDGE_ID = ["J-%04d" % v for v in (1187, 1203, 1046, 1311, 1268, 1092, 1354, 1129, 1240, 1077, 1336, 1015, 1295,
                                   1162, 1371, 1224, 1058, 1149, 1283, 1110)]
APPOINTED = [2009, 2016, 2004, 2019, 2013, 2007, 2021, 2011, 2015, 2006, 2020, 2002, 2017, 2010, 2022, 2014, 2005,
             2012, 2018, 2008]
HOME = ["Ashby", "Greyhaven", "Dunmore", "Fallowfield", "Ashby", "Greyhaven", "Brennock", "Calloway", "Dunmore",
        "Greyhaven", "Easterby", "Fallowfield", "Ashby", "Calloway", "Greyhaven", "Dunmore", "Fallowfield",
        "Brennock", "Easterby", "Greyhaven"]
# the Halvern Criminal Code sections a custody arraignment's top charge sits under, by class (the crosswalk)
SECTIONS = {
    "M": ["HCC 46-2-104", "HCC 46-3-211", "HCC 46-5-302", "HCC 46-6-108", "HCC 46-7-115", "HCC 47-1-120",
          "HCC 47-2-213", "HCC 48-4-101"],
    "FD": ["HCC 46-2-301", "HCC 46-3-405", "HCC 46-5-410", "HCC 46-6-307", "HCC 47-2-402", "HCC 48-4-310",
           "HCC 48-6-205"],
    "FC": ["HCC 46-2-502", "HCC 46-3-610", "HCC 46-5-601", "HCC 47-2-604", "HCC 48-4-512", "HCC 48-6-410"],
    "FB": ["HCC 46-2-701", "HCC 46-3-802", "HCC 46-4-705", "HCC 48-4-720", "HCC 48-6-702"],
}
LETTER = {"M": "M", "FD": "D", "FC": "C", "FB": "B"}
CLASS_NAME = {"M": "Misdemeanor", "FD": "Class D felony", "FC": "Class C felony", "FB": "Class B felony"}
FACILITY = {"Ashby": "Ashby County Detention Center", "Brennock": "Northern Regional Jail",
            "Calloway": "Calloway County Jail", "Dunmore": "Ashby County Detention Center",
            "Easterby": "Northern Regional Jail", "Fallowfield": "Fallowfield County Jail",
            "Greyhaven": "Greyhaven County Detention Center"}
ANNEX = "State Pretrial Annex"


def month_of(t):
    return 2019 + t // 12, t % 12 + 1


def _rs(*key):
    return np.random.default_rng([C.SEED, 700] + [int(k) for k in key])


@functools.lru_cache(maxsize=1)
def world():
    return C.build_world()


@functools.lru_cache(maxsize=1)
def ties_score():
    """The pretrial interview's community-ties score, 0 to 10, as core.main() draws it (stream SEED + 1)."""
    A = world()["A"]
    rng2 = np.random.default_rng(C.SEED + 1)
    return np.clip(np.round(5.0 + 1.5 * (0.45 * A["ties"] + rng2.normal(0.0, 1.0, len(A["ties"])))), 0.0, 10.0)


@functools.lru_cache(maxsize=1)
def cases():
    """One record per money-bail arraignment, in core's row order, with the organisation's fields."""
    W = world()
    A = W["A"]
    n = len(A["t"])
    rs = _rs(1)
    arr = []
    for i in range(n):
        y, m = month_of(int(A["t"][i]))
        last = calendar.monthrange(y, m)[1]
        lo, hi = [(1, 7), (8, 14), (15, 21), (22, last)][int(A["qtr"][i])]
        day = int(rs.integers(lo, hi + 1))
        d = dt.date(y, m, day)
        if d.weekday() >= 5:
            mins = int(rs.integers(9 * 60, 12 * 60 + 31))
        else:
            mins = int(rs.integers(8 * 60 + 45, 16 * 60 + 51))
        arr.append(dt.datetime(y, m, day) + dt.timedelta(minutes=mins))
    arr = np.array(arr, dtype=object)
    rb = _rs(2)
    booked = np.array([a - dt.timedelta(minutes=int(v)) for a, v in zip(arr, rb.integers(4 * 60, 28 * 60, n))],
                      dtype=object)
    rr = _rs(3)
    post_h = np.minimum(0.5 + rr.gamma(1.3, 9.0, n), 71.0)
    release = []
    for i in range(n):
        if A["post"][i] > 0:
            release.append(arr[i] + dt.timedelta(hours=float(post_h[i])))
        else:
            release.append(arr[i] + dt.timedelta(days=float(A["days"][i])))
    release = np.array(release, dtype=object)
    open_ = np.array([r > EXTRACT for r in release])
    # reasons for leaving custody (a posted bond inside 72 hours; afterwards a late bond, a reduction at the bail
    # review, a dismissal, a sentence, or another ground)
    rz = _rs(4)
    reasons = []
    for i in range(n):
        if open_[i]:
            reasons.append("")
        elif A["post"][i] > 0:
            reasons.append("BOND POSTED")
        else:
            p = [0.42, 0.28, 0.12, 0.10, 0.08] if A["days"][i] < 14 else [0.22, 0.18, 0.17, 0.38, 0.05]
            reasons.append(["BOND POSTED", "BAIL REDUCED AT REVIEW", "DISMISSED", "SENTENCED", "OTHER"][
                int(rz.choice(5, p=p))])
    # clerk case numbers: by court and year in arraignment order, with the court's other filings between them
    case_no = np.empty(n, dtype=object)
    jail_case = np.empty(n, dtype=object)
    rc = _rs(5)
    years = np.array([a.year for a in arr])
    for ci, c in enumerate(NAMES):
        for y in range(2021, 2026):
            idx = np.where((A["court"] == ci) & (years == y))[0]
            idx = idx[np.argsort([arr[k] for k in idx], kind="stable")]
            seq = int(rc.integers(40, 420))
            for k in idx:
                seq += int(rc.integers(1, 6))
                case_no[k] = "%d-CR-%s-%05d" % (y, CODE[c], seq)
                jail_case[k] = "%s%02d-%d" % (CODE[c], y % 100, seq)
    return {"arr": arr, "booked": booked, "release": release, "open": open_, "reason": np.array(reasons, dtype=object),
            "case_no": case_no, "jail_case": jail_case, "ties_score": ties_score()}


@functools.lru_cache(maxsize=1)
def bookings():
    """The jail's rows: one per money-bail booking; a held defendant moved to the pretrial annex is re-booked there
    (the first booking closes as a transfer and a new number opens at the same minute)."""
    W = world()
    A = W["A"]
    K = cases()
    n = len(A["t"])
    rt = _rs(6)
    rows = []
    for i in range(n):
        c = NAMES[int(A["court"][i])]
        fac = FACILITY[c]
        cls = C.CLASSES[int(A["cls"][i])]
        if A["post"][i] == 0 and A["days"][i] > 25 and rt.random() < 0.015:
            cut = K["arr"][i] + dt.timedelta(days=float(A["days"][i]) * float(rt.uniform(0.25, 0.75)))
            if cut < EXTRACT:
                rows.append([i, K["booked"][i], fac, cut, "TRANSFER"])
                rows.append([i, cut, ANNEX, None if K["open"][i] else K["release"][i], K["reason"][i]])
                continue
        rows.append([i, K["booked"][i], fac, None if K["open"][i] else K["release"][i], K["reason"][i]])
    rows.sort(key=lambda r: (r[1], r[0]))
    rn = _rs(7)
    seqs = {}
    out = []
    for i, b, fac, rel, why in rows:
        y = b.year
        seqs[y] = seqs.get(y, int(rn.integers(1200, 2600))) + int(rn.integers(1, 8))
        out.append({"i": i, "booking": "%02d-%06d" % (y % 100, seqs[y]), "booked": b, "facility": fac,
                    "released": rel, "reason": why if rel is not None else ""})
    return out


def judge_label(j, when, rs):
    """The clerk's judge field: 'Martin, Kenneth' before the upgrade; afterwards 'K. MARTIN' on most new entries."""
    first, last = JUDGES[j].split(" ", 1)
    if when >= UPGRADE and rs.random() < 0.7:
        return "%s. %s" % (first[0], last.upper())
    return "%s, %s" % (last, first)


def queue_rows():
    """The administrative office's monthly caseload statistics, court by month, 2019 to 2025."""
    W = world()
    out = []
    for c in NAMES:
        q = W["q"][c]
        for t in range(C.NM):
            y, m = month_of(t)
            out.append({"court": c, "month": "%d-%02d" % (y, m), "filings": int(q["F"][t]),
                        "dispositions": int(q["D"][t]), "pending": int(round(q["P"][t + 1])),
                        "judges": int(C.judges_at(c, t))})
    return out


def frac(x):
    return x - math.floor(x)
