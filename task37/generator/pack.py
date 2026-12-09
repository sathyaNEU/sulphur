"""The system exports in target/, written around core.py's world (world.py adds the organisation's fields):

  arraignments_2021_2025.csv          the clerk's money-bail arraignment record
  jail_releases_2021_2025.csv         the sheriff's jail management system, money-bail bookings and releases
  arraignment_calendar_2021_2025.csv  the Chief Court Administrator's arraignment calendar
  judges.csv                          the rotation's judges
  caseload_statistics_2019_2025.csv   the administrative office's monthly caseload statistics
  charge_class_crosswalk.csv          Halvern Criminal Code sections and their classes
  failure_to_appear_2023_2025.csv     pretrial services' appearance statistics (never read by the golden)
"""
import csv
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
NAMES = C.NAMES
TITLES = {
    "HCC 46-2-104": "Theft in the third degree", "HCC 46-3-211": "Criminal trespass",
    "HCC 46-5-302": "Assault in the third degree", "HCC 46-6-108": "Disorderly conduct",
    "HCC 46-7-115": "Resisting arrest", "HCC 47-1-120": "Driving under the influence, first offense",
    "HCC 47-2-213": "Criminal mischief in the third degree", "HCC 48-4-101": "Possession of drug paraphernalia",
    "HCC 46-2-301": "Theft in the second degree", "HCC 46-3-405": "Burglary in the third degree",
    "HCC 46-5-410": "Assault in the second degree", "HCC 46-6-307": "Forgery",
    "HCC 47-2-402": "Unauthorized use of a motor vehicle", "HCC 48-4-310": "Possession of a controlled substance",
    "HCC 48-6-205": "Violation of a protective order, third offense",
    "HCC 46-2-502": "Theft in the first degree", "HCC 46-3-610": "Burglary in the second degree",
    "HCC 46-5-601": "Aggravated assault", "HCC 47-2-604": "Robbery in the second degree",
    "HCC 48-4-512": "Distribution of a controlled substance", "HCC 48-6-410": "Unlawful possession of a firearm",
    "HCC 46-2-701": "Robbery in the first degree", "HCC 46-3-802": "Burglary in the first degree",
    "HCC 46-4-705": "Assault in the first degree", "HCC 48-4-720": "Trafficking in a controlled substance",
    "HCC 48-6-702": "Kidnapping in the second degree",
}


def _write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


def _clock(t, rs, upgraded):
    """The clerk's clock: ISO with a 24-hour time before the upgrade; afterwards most entries in the new screens'
    month-first form with AM and PM, the rest keyed through the old screens."""
    if upgraded and rs.random() < 0.8:
        return t.strftime("%m/%d/%Y %I:%M %p")
    return t.strftime("%Y-%m-%d %H:%M")


def _amount(a, rs, upgraded):
    v = int(a)
    if not upgraded:
        return str(v)
    u = rs.random()
    if u < 0.45:
        return "${:,.2f}".format(v)
    if u < 0.75:
        return "{:,}".format(v)
    return str(v)


def arraignments(out):
    W = WD.world()
    A = W["A"]
    K = WD.cases()
    n = len(A["t"])
    rs = np.random.default_rng([C.SEED, 801])
    rsec = np.random.default_rng([C.SEED, 802])
    order = sorted(range(n), key=lambda i: (K["arr"][i], K["case_no"][i]))
    rows = []
    for i in order:
        when = K["arr"][i]
        up = when >= WD.UPGRADE
        cls = C.CLASSES[int(A["cls"][i])]
        if when < dt.datetime(2022, 1, 1):
            charge = WD.SECTIONS[cls][int(rsec.integers(len(WD.SECTIONS[cls])))]
        else:
            charge = WD.LETTER[cls]
        blank = when < dt.datetime(2022, 1, 1) and when.weekday() >= 5 and rs.random() < 0.35
        rows.append([K["case_no"][i], NAMES[int(A["court"][i])], _clock(when, rs, up),
                     WD.judge_label(int(A["judge"][i]), when, rs), charge,
                     "" if blank else str(int(A["risk"][i])), str(int(round(400.0 * np.exp(A["inc"][i])))),
                     "" if blank else str(int(K["ties_score"][i])), _amount(A["amt"][i], rs, up),
                     "released" if A["post"][i] > 0 else "held"])
    return _write(os.path.join(out, F["arr"]),
                  ["case_number", "court", "arraigned", "judge", "top_charge", "risk_score", "weekly_income",
                   "ties_score", "bail_amount", "status_72h"], rows)


def jail(out):
    W = WD.world()
    A = W["A"]
    K = WD.cases()
    rows = []
    for b in WD.bookings():
        i = b["i"]
        c = NAMES[int(A["court"][i])]
        rows.append([b["booking"], K["jail_case"][i], WD.CODE[c], WD.LETTER[C.CLASSES[int(A["cls"][i])]],
                     b["facility"], b["booked"].strftime("%m/%d/%Y %H:%M"),
                     "" if b["released"] is None else b["released"].strftime("%m/%d/%Y %H:%M"), b["reason"]])
    return _write(os.path.join(out, F["jail"]),
                  ["booking_no", "case_ref", "court_code", "charge_class", "facility", "booked_at", "released_at",
                   "release_reason"], rows)


def calendar_(out):
    W = WD.world()
    rows = []
    for t in range(C.ARR0, C.NM):
        y, m = WD.month_of(t)
        last = __import__("calendar").monthrange(y, m)[1]
        for k, (lo, hi) in enumerate([(1, 7), (8, 14), (15, 21), (22, last)]):
            for ci, c in enumerate(NAMES):
                j = int(W["rot"][t, k, ci])
                first, lastn = WD.JUDGES[j].split(" ", 1)
                rows.append([dt.date(y, m, lo).isoformat(), dt.date(y, m, hi).isoformat(), c, WD.JUDGE_ID[j],
                             "%s, %s" % (lastn, first)])
    return _write(os.path.join(out, F["cal"]), ["period_start", "period_end", "court", "judge_id", "judge"], rows)


def judges(out):
    order = sorted(range(C.NJ), key=lambda j: WD.JUDGE_ID[j])
    rows = []
    for j in order:
        first, last = WD.JUDGES[j].split(" ", 1)
        rows.append([WD.JUDGE_ID[j], "%s, %s" % (last, first), WD.APPOINTED[j], WD.HOME[j]])
    return _write(os.path.join(out, F["judges"]), ["judge_id", "name", "appointed", "home_court"], rows)


def caseload(out):
    rows = [[r["court"], r["month"], r["filings"], r["dispositions"], r["pending"], r["judges"]]
            for r in sorted(WD.queue_rows(), key=lambda r: (r["month"], r["court"]))]
    return _write(os.path.join(out, F["case"]),
                  ["court", "month", "criminal_filings", "dispositions", "pending_end_of_month", "judges_sitting"],
                  rows)


def crosswalk(out):
    rows = []
    for cls in C.CLASSES:
        for s in WD.SECTIONS[cls]:
            rows.append([s, TITLES[s], WD.LETTER[cls]])
    rows.sort(key=lambda r: r[0])
    return _write(os.path.join(out, F["xwalk"]), ["section", "offense", "class"], rows)


def fta(out):
    """Appearance statistics by court, quarter and class (pretrial services; the golden never reads them)."""
    rs = np.random.default_rng([C.SEED, 811])
    W = WD.world()
    rate = {"M": 0.19, "FD": 0.14, "FC": 0.11, "FB": 0.08}
    rows = []
    for yq in range(12):
        y, q = 2023 + yq // 4, yq % 4 + 1
        for ci, c in enumerate(NAMES):
            t0 = 48 + 3 * yq
            base = float(W["cnt"][c][t0:t0 + 3].sum()) * 2.6
            for cls, share in zip(C.CLASSES, C.COURTS[c]["mix"]):
                due = int(rs.poisson(base * share))
                miss = int(rs.binomial(due, min(0.9, rate[cls] * float(rs.uniform(0.8, 1.25)))))
                rows.append(["%dQ%d" % (y, q), c, WD.CLASS_NAME[cls], due, miss])
    return _write(os.path.join(out, F["fta"]),
                  ["quarter", "court", "class", "court_dates_set", "failures_to_appear"], rows)


def write_all(out):
    n = {}
    n["arr"] = arraignments(out)
    n["jail"] = jail(out)
    n["cal"] = calendar_(out)
    n["judges"] = judges(out)
    n["case"] = caseload(out)
    n["xwalk"] = crosswalk(out)
    n["fta"] = fta(out)
    return n
