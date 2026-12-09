"""The pack read back the way an analyst reads it: the clerk's arraignment record (charges through the crosswalk, the
judge's two name forms, both clock formats, amounts as typed), the jail's bookings joined to the cases by the case
number in the jail's own form (a stay through a transfer is one stay), the monthly caseload statistics as the
backlog's stock and flows, and pretrial services' monthly counts. Returns arrays in core.py's shapes so core's
estimators run on the shipped files.
"""
import calendar
import csv
import datetime as dt
import math
import os
import re
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

TGT = os.path.join(os.path.dirname(HERE), "target")
NAMES = C.NAMES
EXTRACT = dt.datetime(2026, 1, 9)
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
       "December"]


def _rows(folder, name):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clock(s):
    s = s.strip()
    if "/" in s:
        fmt = "%m/%d/%Y %I:%M %p" if s.endswith(("AM", "PM")) else "%m/%d/%Y %H:%M"
        return dt.datetime.strptime(s, fmt)
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M")


def money(s):
    return float(re.sub(r"[$,]", "", s))


def judges(folder):
    """judge_id by each name form: 'Last, First' and 'F. LAST'."""
    out = {}
    for r in _rows(folder, "judges.csv"):
        last, first = [x.strip() for x in r["name"].split(",", 1)]
        out[r["name"]] = r["judge_id"]
        out["%s. %s" % (first[0], last.upper())] = r["judge_id"]
    return out


def classes(folder):
    out = {"M": 0, "D": 1, "C": 2, "B": 3}
    for r in _rows(folder, "charge_class_crosswalk.csv"):
        out[r["section"]] = {"M": 0, "D": 1, "C": 2, "B": 3}[r["class"]]
    return out


def month_index(d):
    return (d.year - 2019) * 12 + d.month - 1


def quarter_month(d):
    return 0 if d.day <= 7 else 1 if d.day <= 14 else 2 if d.day <= 21 else 3


def arraignments(folder=TGT):
    jid = judges(folder)
    ids = sorted(set(jid.values()))
    jix = {j: k for k, j in enumerate(ids)}
    cls_of = classes(folder)
    rows = _rows(folder, "arraignments_2021_2025.csv")
    n = len(rows)
    A = {k: np.zeros(n) for k in ("court", "t", "qtr", "cls", "risk", "inc", "ties_score", "judge", "amt", "post")}
    A["case"] = np.empty(n, dtype=object)
    A["when"] = np.empty(n, dtype=object)
    for i, r in enumerate(rows):
        w = clock(r["arraigned"])
        A["when"][i] = w
        A["case"][i] = r["case_number"]
        A["court"][i] = NAMES.index(r["court"])
        A["t"][i] = month_index(w)
        A["qtr"][i] = quarter_month(w)
        A["cls"][i] = cls_of[r["top_charge"]]
        A["risk"][i] = float(r["risk_score"]) if r["risk_score"] else np.nan
        A["inc"][i] = math.log(float(r["weekly_income"]) / 400.0)
        A["ties_score"][i] = float(r["ties_score"]) if r["ties_score"] else np.nan
        A["judge"][i] = jix[jid[r["judge"]]]
        A["amt"][i] = money(r["bail_amount"])
        A["post"][i] = 1.0 if r["status_72h"] == "released" else 0.0
    for k in ("court", "t", "qtr", "cls", "judge"):
        A[k] = A[k].astype(int)
    A["lamt"] = np.log(A["amt"])
    A["judge_ids"] = ids
    return A


def clerk_case(ref):
    """The jail's case reference (court code, two-digit year, number) in the clerk's form."""
    m = re.match(r"([A-Z]{3})(\d{2})-(\d+)$", ref)
    return "20%s-CR-%s-%05d" % (m.group(2), m.group(1), int(m.group(3)))


def stays(folder=TGT):
    """Each case's stay: its first booking to its last release; open if any booking of the case is still open at
    the extract (a transfer closes one booking and opens the next at the same minute)."""
    out = {}
    for r in _rows(folder, "jail_releases_2021_2025.csv"):
        k = clerk_case(r["case_ref"])
        b = dt.datetime.strptime(r["booked_at"], "%m/%d/%Y %H:%M")
        rel = dt.datetime.strptime(r["released_at"], "%m/%d/%Y %H:%M") if r["released_at"] else None
        s = out.setdefault(k, {"booked": b, "released": rel, "open": rel is None, "n": 0, "reasons": []})
        s["n"] += 1
        s["booked"] = min(s["booked"], b)
        s["reasons"].append(r["release_reason"])
        if rel is None:
            s["open"] = True
        elif s["released"] is None or rel > s["released"]:
            s["released"] = rel
    for s in out.values():
        if s["open"]:
            s["released"] = None
    return out


def with_days(A, folder=TGT, extract=EXTRACT):
    """Days in jail from arraignment for every defendant held at 72 hours: to release on any ground, or to the
    extract for a stay still open."""
    S = stays(folder)
    n = len(A["t"])
    days = np.full(n, np.nan)
    opn = np.zeros(n, bool)
    for i in range(n):
        if A["post"][i] > 0:
            continue
        s = S[A["case"][i]]
        end = s["released"] if s["released"] is not None else extract
        opn[i] = s["released"] is None
        days[i] = (end - A["when"][i]).total_seconds() / 86400.0
    A["days"] = days
    A["open"] = opn
    A["ext"] = 1e9
    return A


def caseload(folder=TGT):
    rows = _rows(folder, "caseload_statistics_2019_2025.csv")
    q = {c: {"P": np.zeros(C.NM + 1), "F": np.zeros(C.NM), "D": np.zeros(C.NM), "J": np.zeros(C.NM)} for c in NAMES}
    for r in rows:
        y, m = map(int, r["month"].split("-"))
        t = (y - 2019) * 12 + m - 1
        d = q[r["court"]]
        d["F"][t] = float(r["criminal_filings"])
        d["D"][t] = float(r["dispositions"])
        d["P"][t + 1] = float(r["pending_end_of_month"])
        d["J"][t] = float(r["judges_sitting"])
    for c in NAMES:
        d = q[c]
        d["P"][0] = d["P"][1] - d["F"][0] + d["D"][0]
    return q


def counts(folder=TGT):
    wb = load_workbook(os.path.join(folder, "pretrial_monthly_report_2019_2025.xlsx"), read_only=True, data_only=True)
    cnt = {c: np.zeros(C.NM) for c in NAMES}
    for ws in wb.worksheets:
        for row in ws.iter_rows(min_row=5, values_only=True):
            if not row or row[0] is None:
                continue
            mname, y = str(row[0]).rsplit(" ", 1)
            t = (int(y) - 2019) * 12 + MON.index(mname)
            cnt[row[1]][t] = float(row[2])
    return cnt


def world(folder=TGT):
    A = with_days(arraignments(folder), folder)
    return {"A": A, "q": caseload(folder), "cnt": counts(folder)}
