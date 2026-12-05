"""The box excess under the coordinator's two-check admission rule (pipeline.json `ruling_s2_box_excess`), measured
on the road logs as the pack holds them. S2 in its crudest form: all entry and far-end exit pairs in a box at the
transit, less a straight level read from two flank boxes, admitted only where both checks pass on every road and
direction:

  check 1, the box holds the whole peak: the pairs in a strip one bell deviation wide just outside the box on each
           side, over the chance level there, within two standard errors of nil;
  check 2, the straight level is the chance level at the transit: the shift predictor's own bend between the flank
           boxes and the box at the transit, times the straight level, within two standard errors of the box's excess.

The shift predictor: each survey day's entries at one end against the exits at the other end on every other survey
day of the same grouping (weekday; weekend flag; all days), at the same lags, summed and divided by the number of
other days, so it holds only pairs chance makes; scaled to the observed count by the ratio of sums over the off-peak
lags (0.2 to 1.8 transits, more than four bell deviations from the transit).

This mirrors the coordinator's shift.py, partition2.py and robust.py line for line; it reads the transit, the bell's
width, the golden through vehicles and the entries from core.estimate run on the pack."""
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import render as R  # noqa: E402

GROUPINGS = ("weekday", "weekend flag", "all days")
OFFS = [("f", x) for x in (0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7)] + \
       [("s", x) for x in (180., 240., 300., 360., 420.)]
HWS = [("d", x) for x in (2.0, 2.5, 3.0, 3.5, 4.0, 5.0)] + [("s", x) for x in (60., 90., 120., 150.)]
RIVAL_BOXES = [("s", 60.), ("s", 90.), ("d", 2.0), ("d", 2.5), ("d", 3.0), ("d", 3.5), ("d", 4.0), ("d", 5.0),
               ("s", 120.), ("s", 150.), ("s", 180.), ("s", 240.)]
Z = 2.0


def _xc(x, y, nb, maxlag):
    return np.fft.irfft(np.conj(np.fft.rfft(x, 2 * nb)) * np.fft.rfft(y, 2 * nb), 2 * nb)[:maxlag]


def correlograms(Wp):
    """{(valley, direction, bin): {"acc": the pair count by lag over the survey, "sp": {grouping: shift predictor},
    "n": days}} from the pack's road arrays."""
    dow = np.array([d.weekday() for d in R.survey_dates()])
    out = {}
    for v in core.VALLEYS:
        days = Wp[v]["road"]
        n = len(days)
        for d, a, b in (("WE", "inW", "outE"), ("EW", "inE", "outW")):
            for B in (5.0, 10.0):
                nb = int((core.S1_ - core.S0) / B)
                maxlag = int(core.MAXLAG_S / B)
                xs = np.array([np.bincount(((ev[a] - core.S0) // B).astype(int), minlength=nb)[:nb] for ev, _ in days],
                              float)
                ys = np.array([np.bincount(((ev[b] - core.S0) // B).astype(int), minlength=nb)[:nb] for ev, _ in days],
                              float)
                own = np.array([_xc(xs[i], ys[i], nb, maxlag) for i in range(n)])
                acc = own.sum(axis=0)
                sps = {}
                for tname, types in (("weekday", dow), ("weekend flag", (dow >= 5).astype(int)),
                                     ("all days", np.zeros(n, int))):
                    sp = np.zeros(maxlag)
                    for t in np.unique(types):
                        idx = np.where(types == t)[0]
                        sp += (_xc(xs[idx].sum(0), ys[idx].sum(0), nb, maxlag) - own[idx].sum(0)) / (len(idx) - 1)
                    sps[tname] = sp
                out[(v, d, B)] = {"acc": acc, "sp": sps, "n": n}
    return out


def _bsum(arr, c_s, h_s, B):
    m = int(round(c_s / B))
    h = int(round(h_s / B))
    return float(arr[max(m - h, 0):m + h + 1].sum()), 2 * h + 1


def _strip(arr, c_s, h_s, w_s, B):
    m = int(round(c_s / B))
    h = int(round(h_s / B))
    w = max(int(round(w_s / B)), 1)
    return float(arr[m - h - w:m - h].sum() + arr[m + h + 1:m + h + 1 + w].sum()), 2 * w


class Box:
    """The partition and the rival on one cut: X (core.estimate's per-valley record on the pack), T and P (the golden
    arrivals and busiest hours), the graded bands and the golden call from core.main's spec."""

    def __init__(self, cg, T, P, X, spec):
        self.cg, self.T, self.P, self.X = cg, T, P, X
        self.figs = {f["id"]: f["band"] for f in spec["figures"]}
        self.members = {m: spec["members"][m]["golden"] for m in core.MEMBERS}
        self.gcall = tuple(self.klass(self.members[m]) for m in core.MEMBERS)

    @staticmethod
    def klass(x):
        return sum(1 for line in core.LINES if x >= line)

    def figures(self, sh):
        site, vals = {}, {}
        for v in core.VALLEYS:
            site[v + " West"] = self.T[v]["golden"] * sh[v]
            site[v + " East"] = self.T[v]["golden"] * (1 - sh[v])
        for m in core.MEMBERS:
            vals["users_" + m.replace(" ", "_")] = site[m]
            fid = "busiest_hour_" + m.replace(" ", "_")
            if fid in self.figs:
                v = m.split()[0]
                vals[fid] = self.P[v]["golden"] * (sh[v] if m.endswith("West") else 1 - sh[v])
        for v in core.VALLEYS:
            if v == "Thrangill":
                vals["C2_thrangill_east_split_pct"] = 100 * (1 - sh[v])
            else:
                vals["west_gateway_split_" + v] = 100 * sh[v]
        outside = [(k, x) for k, x in vals.items() if not self.figs[k][0] <= x <= self.figs[k][1]]
        call = tuple(self.klass(site[m]) for m in core.MEMBERS)
        return outside, call != self.gcall, vals

    def share_w(self, v, th):
        x = self.X[v]
        dw, de = max(x["in_w"] - th[0], 0.0), max(x["in_e"] - th[1], 0.0)
        return dw / max(dw + de, 1e-9)

    def road(self, v, j, B, typ):
        x = self.X[v]
        o = self.cg[(v, ("WE", "EW")[j], B)]
        acc, sp = o["acc"], o["sp"][typ]
        big = 0 if x["through_golden"][0] >= x["through_golden"][1] else 1
        sd = x["bell_sd"][big]
        tau = x["transit"][j]
        L = np.arange(len(acc)) * B
        sel = (L >= 0.2 * tau) & (L <= 1.8 * tau) & (np.abs(L - tau) > 4 * sd)
        r = acc[sel].sum() / sp[sel].sum()
        return acc, sp, r, o["n"], sd, tau, sel

    def partition(self, typ):
        rows = []
        for B in (5.0, 10.0):
            for ok, o in OFFS:
                for hk, h in HWS:
                    sh, c1, c2, ok_all = {}, [], [], True
                    for v in core.VALLEYS:
                        th = []
                        for j in (0, 1):
                            acc, sp, r, n, sd, tau, _ = self.road(v, j, B, typ)
                            hs = h * sd if hk == "d" else h
                            os_ = o * tau if ok == "f" else o
                            if os_ - hs < 3 * sd or tau - os_ - hs < 0:
                                ok_all = False
                                break
                            b0, nb0 = _bsum(acc, tau, hs, B)
                            f1, _ = _bsum(acc, tau - os_, hs, B)
                            f2, _ = _bsum(acc, tau + os_, hs, B)
                            chord = 0.5 * (f1 + f2)
                            th.append((b0 - chord) / n)
                            s0, _ = _bsum(sp, tau, hs, B)
                            sf1, _ = _bsum(sp, tau - os_, hs, B)
                            sf2, _ = _bsum(sp, tau + os_, hs, B)
                            bend = s0 / (0.5 * (sf1 + sf2)) - 1.0
                            se_ex = np.sqrt(b0 + 0.25 * (f1 + f2)) / n
                            c2.append((v, j, (chord / n) * bend / se_ex, (chord / n) * bend))
                            st, nst = _strip(acc, tau, hs, sd, B)
                            sst, _ = _strip(sp, tau, hs, sd, B)
                            ex_st = (st - chord * sst / (0.5 * (sf1 + sf2))) / n
                            c1.append((v, j, ex_st / (np.sqrt(st + 0.25 * (f1 + f2) * (nst / nb0) ** 2) / n), ex_st))
                        if not ok_all:
                            break
                        sh[v] = self.share_w(v, th)
                    if not ok_all:
                        continue
                    outside, flip, vals = self.figures(sh)
                    p1 = all(abs(z[2]) < Z for z in c1)
                    p2 = all(abs(z[2]) < Z for z in c2)
                    margin = min(min(x - self.figs[k][0], self.figs[k][1] - x) / (0.5 * (self.figs[k][1] - self.figs[k][0]))
                                 for k, x in vals.items())
                    rows.append(dict(B=B, off=(ok, o), hw=(hk, h), outside=outside, flip=flip, p1=p1, p2=p2,
                                     margin=margin, z1=max(c1, key=lambda z: abs(z[2])),
                                     z2=max(c2, key=lambda z: abs(z[2])), C2=vals["C2_thrangill_east_split_pct"],
                                     vals=vals, sh=sh))
        return rows

    def rival(self, B, hk, h, typ, form):
        sh, z1s = {}, []
        for v in core.VALLEYS:
            th = []
            for j in (0, 1):
                acc, sp, r, n, sd, tau, sel = self.road(v, j, B, typ)
                if form == "ratio":
                    a_, c_ = acc[sel].sum() / sp[sel].sum(), 0.0
                else:
                    (a_, c_), *_ = np.linalg.lstsq(np.column_stack([sp[sel], np.ones(sel.sum())]), acc[sel], rcond=None)
                hs = h * sd if hk == "d" else h
                b0, nb0 = _bsum(acc, tau, hs, B)
                s0, _ = _bsum(sp, tau, hs, B)
                th.append((b0 - a_ * s0 - c_ * nb0) / n)
                st, nst = _strip(acc, tau, hs, sd, B)
                sst, _ = _strip(sp, tau, hs, sd, B)
                z1s.append(((st - a_ * sst - c_ * nst) / n) / (np.sqrt(st) / n))
            sh[v] = self.share_w(v, th)
        outside, flip, vals = self.figures(sh)
        return outside, flip, vals, max(z1s, key=abs)

    def strip60(self, typ="weekday"):
        """Thrangill's east-to-west road, a box of 60 s either side, flanks half a transit out: the pairs a day over
        chance in the strip one deviation wide just outside the box, its z, and the box's excess against the bell's."""
        v, j, B = "Thrangill", 1, 5.0
        acc, sp, r, n, sd, tau, _ = self.road(v, j, B, typ)
        hs = 60.0
        b0, nb0 = _bsum(acc, tau, hs, B)
        st, nst = _strip(acc, tau, hs, sd, B)
        sst, _ = _strip(sp, tau, hs, sd, B)
        f1, _ = _bsum(acc, tau - 0.5 * tau, hs, B)
        f2, _ = _bsum(acc, tau + 0.5 * tau, hs, B)
        sf1, _ = _bsum(sp, tau - 0.5 * tau, hs, B)
        sf2, _ = _bsum(sp, tau + 0.5 * tau, hs, B)
        chord = 0.5 * (f1 + f2)
        ex = (st - chord * sst / (0.5 * (sf1 + sf2))) / n
        return {"strip_excess": ex, "z": ex / (np.sqrt(st) / n), "box_excess": (b0 - chord) / n,
                "bell": self.X[v]["through_golden"][j], "sd": sd}

    def bend(self, v, j, B, fo, k=3.0, typ="weekday"):
        """The chance level at the transit above the straight level between flank boxes at fo and 2 - fo transits,
        a box of k deviations: pairs a day, z, the box's excess, the bell's, and the box less the bend."""
        acc, sp, r, n, sd, tau, _ = self.road(v, j, B, typ)
        hs = k * sd
        os_ = (1 - fo) * tau
        b0, nb0 = _bsum(acc, tau, hs, B)
        f1, _ = _bsum(acc, tau - os_, hs, B)
        f2, _ = _bsum(acc, tau + os_, hs, B)
        s0, _ = _bsum(sp, tau, hs, B)
        sf1, _ = _bsum(sp, tau - os_, hs, B)
        sf2, _ = _bsum(sp, tau + os_, hs, B)
        chord = 0.5 * (f1 + f2)
        bend = s0 / (0.5 * (sf1 + sf2)) - 1.0
        se = np.sqrt(b0 + 0.25 * (f1 + f2)) / n
        return {"bend": chord / n * bend, "z": chord / n * bend / se, "box_excess": (b0 - chord) / n,
                "bell": self.X[v]["through_golden"][j], "less_bend": (b0 - chord) / n - chord / n * bend}


def measure(Wp, T, P, X, spec):
    """Everything the checks, the blocks and the hand-back read about the box rule on this cut."""
    bx = Box(correlograms(Wp), T, P, X, spec)
    out = {"groupings": {}, "rival": {}}
    for typ in GROUPINGS:
        rows = bx.partition(typ)
        adm = [r for r in rows if r["p1"] and r["p2"]]
        bad = [r for r in rows if r["outside"] or r["flip"]]
        out["groupings"][typ] = {
            "settings": len(rows), "admitted": adm, "admitted_outside": [r for r in adm if r["outside"] or r["flip"]],
            "outside_or_flip": bad, "unrefused": [r for r in bad if r["p1"] and r["p2"]],
            "flips": [r for r in rows if r["flip"]], "flips_pass_check1": [r for r in rows if r["flip"] and r["p1"]],
            "refused_by_1": sum(1 for r in bad if not r["p1"]), "refused_by_2": sum(1 for r in bad if not r["p2"]),
            "rows": rows}
        for form in ("ratio", "affine"):
            res = []
            for B in (5.0, 10.0):
                for hk, h in RIVAL_BOXES:
                    o_, f_, vals, z1 = bx.rival(B, hk, h, typ, form)
                    res.append(dict(B=B, hw=(hk, h), outside=o_, flip=f_, C2=vals["C2_thrangill_east_split_pct"],
                                    z1=z1, vals=vals))
            out["rival"][(typ, form)] = res
    out["strip60"] = bx.strip60()
    out["bend"] = {(v, j, B, fo): bx.bend(v, j, B, fo) for v, j in (("Corvendale", 0), ("Thrangill", 1))
                   for B in (5.0, 10.0) for fo in (0.5, 0.6)}
    # the weakest refusals the ruling names: flanks of 360 s with a box of 3 deviations or 120 to 150 s
    weak = []
    for typ in GROUPINGS:
        for r in out["groupings"][typ]["rows"]:
            if r["off"] == ("s", 360.0) and r["hw"] in (("d", 3.0), ("s", 120.0), ("s", 150.0)):
                weak.append((typ, r))
    out["weak"] = weak
    return out
