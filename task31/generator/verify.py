"""The independent verifier: target/ read with the csv module and pypdf only (no reader.py, no core.py), the golden
re-derived by a second implementation (the arrivals from the squared changes with a centred seven-mark drift; the
pair count by lag from sorted searches, not a transform; the bell and quadratic fitted by scipy), and compared with
figures.json and the golden CSV. Positive controls show each parse finds what it should and misses what is absent.

    python3 task31/generator/verify.py
"""
import csv
import datetime as dt
import json
import os
import re
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from scipy.optimize import curve_fit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
VALLEYS = ["Corvendale", "Thrangill", "Wythebeck", "Stanraw"]
FAILS = []


def check(label, ok, detail=""):
    print("%s %s%s" % ("PASS" if ok else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not ok:
        FAILS.append(label)


def stamp(ts):
    if ts[4] == "-":
        return ts[:10], int(ts[11:13]) * 60 + int(ts[14:16])
    d = dt.date(int(ts[7:11]), MON[ts[3:6]], int(ts[0:2]))
    return d.isoformat(), int(ts[12:14]) * 60 + int(ts[15:17])


def arrivals():
    reg = list(csv.DictReader(open(os.path.join(T, "car_park_register.csv"), encoding="utf-8")))
    park = {r["controller"]: (r["valley"], r["car_park_code"]) for r in reg if r["scheme"] == "yes"}
    seen, grid = set(), {}
    for r in csv.DictReader(open(os.path.join(T, "bay_counts_2026.csv"), encoding="utf-8")):
        day, mn = stamp(r["timestamp"])
        key = (r["controller_id"], day, mn)
        if key in seen or mn < 300 or mn > 1380:
            continue
        seen.add(key)
        grid.setdefault(r["controller_id"], {}).setdefault(day, {})[mn] = int(r["occupied"])
    out = {v: 0.0 for v in VALLEYS}
    rises = {v: 0.0 for v in VALLEYS}
    n = 0
    for cid, days in grid.items():
        v = park[cid][0]
        rows = []
        for day in sorted(days):
            o = days[day]
            rows.append([o[300 + 5 * k] for k in range(217)])
        a = np.array(rows, float)
        n += a.size
        d = np.diff(a, axis=1)
        pad = np.concatenate([np.repeat(d[:, :1], 3, axis=1), d, np.repeat(d[:, -1:], 3, axis=1)], axis=1)
        ma = sum(pad[:, i:i + d.shape[1]] for i in range(7)) / 7.0
        out[v] += float((0.5 * ((d - ma) ** 2 / (6.0 / 7.0)).sum(axis=1)).mean())
        rises[v] += float(np.clip(d, 0, None).sum(axis=1).mean())
    return out, rises, n, len(grid)


SITES = {"Corvendale": ("03", "07"), "Thrangill": ("01", "05"), "Wythebeck": ("08", "02"), "Stanraw": ("04", "06")}


def road(site, west):
    """{day: (inbound seconds, outbound seconds)}: the report's bearing per station, site 06 back from UTC."""
    inb = ("E" if west else "W") if site in ("02", "07") else ("+" if west else "-")
    shift = 3600 if site == "06" else 0
    days = {}
    for r in csv.DictReader(open(os.path.join(T, "atc_site_%s.csv" % site), encoding="utf-8")):
        t = r["date_time"]
        s = int(t[11:13]) * 3600 + int(t[14:16]) * 60 + int(t[17:19]) + shift
        days.setdefault(t[:10], ([], []))[0 if r["dir"] == inb else 1].append(s)
    return {d: (np.sort(np.array(a, float)), np.sort(np.array(b, float))) for d, (a, b) in days.items()}


def lag_counts(ins, outs, bin_s=5.0, maxlag=2400.0):
    edges = np.arange(0.0, maxlag + bin_s, bin_s)
    tot = np.zeros(len(edges) - 1)
    for d in ins:
        x, y = ins[d], outs[d]
        x = np.floor((x - 18000) / bin_s)
        y = np.floor((y - 18000) / bin_s)
        c = np.searchsorted(y, x[:, None] + edges[None, :] / bin_s, side="left")
        tot += (c[:, 1:] - c[:, :-1]).sum(axis=0)
    return tot


def through(cnt, n, bin_s=5.0):
    L = np.arange(len(cnt), dtype=float)
    k = 6
    sm = np.convolve(cnt, np.ones(k) / k, mode="same")
    lo = int(240 / bin_s)
    res = sm[lo:-k] - np.polyval(np.polyfit(L[lo:-k], sm[lo:-k], 2), L[lo:-k])
    pk = float(np.argmax(res) + lo)
    a, b = max(int(pk * 0.2), 1), min(int(pk * 1.8), len(cnt) - 1)
    x, y = L[a:b + 1], cnt[a:b + 1]

    def f(x, A, c, s, q0, q1, q2):
        u = (x - pk) / pk
        return A * np.exp(-0.5 * ((x - c) / s) ** 2) + q0 + q1 * u + q2 * u * u

    p0 = [max(y.max() - np.median(y), 1.0), pk, 0.06 * pk, np.median(y), 0.0, 0.0]
    p, _ = curve_fit(f, x, y, p0=p0, maxfev=20000)
    return p[0] * abs(p[2]) * np.sqrt(2 * np.pi) / n, p[1] * bin_s


def main():
    from pypdf import PdfReader
    g = re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in PdfReader(os.path.join(T, "vg2_sizing_guidance.pdf")).pages))
    check("control: the guidance's module rule is found in its text",
          "one module for every full 500 users a season day" in g)
    check("control: a sentence the guidance does not carry is not found", "per cent of the entries pass" not in g)
    arr, rises, n, ctrl = arrivals()
    check("control: 22 controllers and 22 x 153 x 217 marks after the conforming", ctrl == 22 and n == 22 * 153 * 217, n)
    for v in VALLEYS:
        check("arrivals %s recomputed equal figures.json" % v, abs(arr[v] - F["arrivals"][v]) < 1e-6,
              "%.3f against %.3f" % (arr[v], F["arrivals"][v]))
        check("rises %s recomputed equal figures.json" % v, abs(rises[v] - F["s1_rivals"]["rises"][v]) < 1e-6)
    loads = {}
    for v in VALLEYS:
        w, e = SITES[v]
        RW, RE = road(w, True), road(e, False)
        days = sorted(RW)
        check("control: %s has 84 survey days at both stations" % v, len(days) == 84 and sorted(RE) == days)
        ent_w = np.mean([len(RW[d][0]) for d in days])
        ent_e = np.mean([len(RE[d][0]) for d in days])
        check("%s entries a day equal figures.json" % v, abs(ent_w - F["entries"][v][0]) < 1e-9 and
              abs(ent_e - F["entries"][v][1]) < 1e-9)
        t_we, tau_we = through(lag_counts({d: RW[d][0] for d in days}, {d: RE[d][1] for d in days}), len(days))
        t_ew, tau_ew = through(lag_counts({d: RE[d][0] for d in days}, {d: RW[d][1] for d in days}), len(days))
        dw, de = ent_w - t_we, ent_e - t_ew
        share = dw / (dw + de)
        pct = 100 * (1 - share) if v == "Thrangill" else 100 * share
        lo, hi = F["split_band"][v]
        check("%s split by a second fit inside its band" % v, lo <= pct <= hi, "%.2f in %.2f to %.2f (golden %.2f); "
              "transit %.0f / %.0f s" % (pct, lo, hi, F["split"][v], tau_we, tau_ew))
        loads[v + " West"], loads[v + " East"] = F["arrivals"][v] * share, F["arrivals"][v] * (1 - share)
    gold = list(csv.DictReader(open(os.path.join(TASK, "golden", "gateway_hub_sizing_2027.csv"), encoding="utf-8")))
    for r in gold:
        m = "%s %s" % (r["valley"], r["end"])
        lo, hi = int(r["users_low"]), int(r["users_high"])
        check("%s: the second route's load inside the golden CSV's range, the same modules" % m,
              lo <= loads[m] <= hi and min(int(loads[m] // 500), 3) == int(r["modules"]),
              "%.0f in %d to %d" % (loads[m], lo, hi))
    print("%s  task31 verify: %d FAIL" % ("FAIL" if FAILS else "PASS", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
