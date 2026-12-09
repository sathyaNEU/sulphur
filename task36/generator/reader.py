"""The world as an analyst rebuilds it from target/ alone, in the shape core.py's estimators read (records,
clean_pairs, register_cells, the step functions): homes, tenancies, voids, certificates and works.

Each month is the calendar month of the date the file gives. A tenancy that passed the home on (a succession or a
mutual exchange, read from the end reason or the next tenancy's start) is not a void; a superseded lodgement is not a
reading; a boiler's points follow the boiler it replaced; a tenancy whose start the old system does not hold began
before 1950 and is read as starting in January 1950 (every tenancy-length scheme tops out within 30 years, so no
reading moves).
"""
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

TARGET = os.path.join(os.path.dirname(HERE), "target")
MON = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
                                   "Dec"], 1)}


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_date(s):
    s = s.strip()
    if not s:
        return None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return dt.date(int(s[:4]), int(s[5:7]), int(s[8:10]))
    m = re.fullmatch(r"(\d{1,2})-([A-Za-z]{3})-(\d{4})", s)
    if m:
        return dt.date(int(m.group(3)), MON[m.group(2).title()], int(m.group(1)))
    raise ValueError("date %r" % s)


def month(d):
    return (d.year - 1950) * 12 + d.month - 1


def pass_on(reason):
    r = (reason or "").strip().lower()
    return r.startswith("succ") or r.startswith("mut") or r == "mx"


def table_points(target):
    wb = load_workbook(os.path.join(target, "improvement_table.xlsx"), read_only=True, data_only=True)
    ws = wb["Typical improvement"]
    out = {}
    for r in ws.iter_rows(min_row=5, values_only=True):
        if r[0]:
            out[str(r[0]).strip()] = {"house": float(r[1]), "flat": float(r[2])}
    return out


def table_key(measure, replaced):
    m = measure.strip().lower()
    if m.startswith("gas boiler"):
        return "Gas boiler replacing a %s boiler" % ("non-condensing" if replaced.strip().lower().startswith("non")
                                                      else "condensing")
    names = {"high heat retention storage heaters": "High heat retention storage heaters",
             "loft insulation top-up to 270mm": "Loft insulation top-up to 270mm",
             "cavity wall insulation": "Cavity wall insulation", "external wall insulation": "External wall insulation",
             "double glazing (whole home)": "Double glazing (whole home)", "solar pv": "Solar PV"}
    return names[m]


def read(target=TARGET, keep_superseded=False, lodgement_dates=False):
    props = rows(os.path.join(target, "properties.csv"))
    props.sort(key=lambda r: r["property_ref"])
    idx = {r["property_ref"]: k for k, r in enumerate(props)}
    H = len(props)
    est = np.array([r["estate"] for r in props])
    flat = np.array([r["dwelling_type"].split(" ")[0] in ("Flat", "Maisonette") for r in props])
    arch = np.array(["%s|%s" % (e, "flat" if f else "house") for e, f in zip(est, flat)])
    # tenancies
    reg = rows(os.path.join(target, "tenancy_register.csv"))
    ten = []
    for r in reg:
        i = idx[r["property_ref"]]
        s = parse_date(r["start_date"])
        e = parse_date(r["end_date"])
        by = r["lead_tenant_birth_year"].strip()
        ten.append([i, month(s) if s else C.M0, month(e) if e else None, r["end_reason"], s, e,
                    (int(by) - 1950) * 12 if by else None, r["how_began"]])
    ten.sort(key=lambda t: (t[0], t[4] or dt.date(1900, 1, 1), t[1]))
    # a tenancy passed the home on if its end reason says so or the next tenancy at the home began by succession or
    # exchange on its end date
    by_home = {}
    for k, t in enumerate(ten):
        by_home.setdefault(t[0], []).append(k)
    T = []
    for i, ks in by_home.items():
        for j, k in enumerate(ks):
            t = ten[k]
            reason = None
            if t[2] is not None:
                nxt = ten[ks[j + 1]] if j + 1 < len(ks) else None
                po = pass_on(t[3]) or (nxt is not None and nxt[7] in ("Succession", "Mutual exchange")
                                       and nxt[4] == t[5])
                reason = ("succession" if (t[3].strip().lower().startswith("succ") or (nxt and nxt[7] == "Succession"))
                          else "mutual exchange") if po else (t[3] or "ended")
            T.append([i, t[1], t[2], reason, t[6], t[7].lower()])
    T.sort(key=lambda t: (t[0], t[1]))
    occ = np.zeros(H, bool)
    start = np.full(H, -1)
    for t in T:
        if t[2] is None:
            occ[t[0]] = True
            start[t[0]] = t[1]
    voids = [[t[0], t[2], None] for t in T if t[2] is not None and t[3] not in ("succession", "mutual exchange")]
    voids.sort(key=lambda v: (v[0], v[1]))
    vd = {}
    for v in voids:
        vd.setdefault(v[0], []).append(v)
    # certificates: a superseded lodgement is not a reading
    certs = []
    n_sup = 0
    for r in rows(os.path.join(target, "epc_certificates.csv")):
        if r["lodgement_status"].startswith("superseded"):
            n_sup += 1
            if not keep_superseded:
                continue
        d = parse_date(r["lodgement_date"] if lodgement_dates else r["inspection_date"])
        certs.append([idx[r["property_ref"]], month(d), int(r["current_energy_efficiency"]), r["transaction_type"],
                      d])
    certs.sort(key=lambda c: (c[0], c[4]))
    certs = [c[:4] for c in certs]
    # works, valued by the table for the home's form
    tp = table_points(target)
    works = []
    for r in rows(os.path.join(target, "works_log.csv")):
        i = idx[r["property_ref"]]
        d = parse_date(r["completed"])
        pts = tp[table_key(r["measure"], r["boiler_replaced"])]["flat" if flat[i] else "house"]
        works.append([i, r["measure"], month(d), pts])
    works.sort(key=lambda w: (w[2], w[0]))
    wh = np.array([w[0] for w in works])
    wm = np.array([w[2] for w in works])
    wp = np.array([w[3] for w in works], float)
    bh = {}
    for i_, m_, p_ in zip(wh, wm, wp):
        bh.setdefault(int(i_), []).append((int(m_), float(p_)))
    bh = {i_: (np.array([x[0] for x in v]), np.array([x[1] for x in v])) for i_, v in bh.items()}

    def works_between(i_arr, a, b):
        out = np.zeros(len(i_arr))
        for k, i in enumerate(i_arr):
            if int(i) not in bh:
                continue
            mm, pp = bh[int(i)]
            out[k] = pp[(mm > min(a[k], b[k])) & (mm <= max(a[k], b[k]))].sum() * (1 if b[k] >= a[k] else -1)
        return out

    # the register's tenancies running on or after 1 January 2010, in core.py's shape: [home, start, end, reason,
    # birth month, how it began] (every one of them carries the lead tenant's birth year)
    ten_c = [[t[0], t[1], t[2], t[3], float(t[4]), t[5]] for t in T if t[2] is None or t[2] >= C.M_REG]
    W = {"H": H, "est": est, "arch": arch, "flat": flat, "occ": occ, "start": start, "ten": ten_c, "voids": voids,
         "void_by_home": vd, "certs": certs, "works": works, "w_home": wh, "w_month": wm, "w_pts": wp,
         "works_between": works_between, "refs": [r["property_ref"] for r in props], "seed": None}
    counts = {"homes": H, "register rows": len(reg), "superseded lodgements": n_sup, "certificates": len(certs),
              "works": len(works), "voids from the register": len(voids),
              "tenancies without a start": sum(1 for r in reg if not r["start_date"].strip()),
              "tenancies without a birth year": sum(1 for r in reg if not r["lead_tenant_birth_year"].strip())}
    return W, counts


if __name__ == "__main__":
    W, n = read()
    print(n)
