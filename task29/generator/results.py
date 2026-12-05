"""Every owed figure, computed from the cut pack: the pack is read back by reader.py and core.py's estimators run on
what it holds (the golden, the variant battery, the lattice of lost stumps, the hurried and run routes, the three
checks), never on the world. Writes nothing; make.py writes figures.json and effort.json from run()."""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import reader  # noqa: E402

CH = core.CH
REFER_CH = [c for c, r in zip(core.CH, core.REFER) if r]
CLASS = ["within appetite", "over trigger", "over limit"]
BAND_ROOM, NEAR_MISS = 0.25, 1.5
G = ("gold", {})
LOST = {"S1": ("lost", {}), "S2": ("lost", {}), "S3": ("lost", {})}


def cls(x, m):
    return sum(1 for l in sorted(core.LINES[m]) if x >= l)


def call_of(fig):
    return {m: CLASS[cls(fig[m], m)] for m in CH}


def answer(fig):
    """The recommendation as a list of '<channel>: <class>' strings, the form effort.py compares as a set."""
    return ["%s: %s" % (m, CLASS[cls(fig[m], m)]) for m in CH]


def r3(x):
    return float(round(float(x), 3))


def run(target):
    R = reader.read(target)
    C = core.Core(R)
    gold = {m: float(v) for m, v in C.figures().items()}

    def fig(**kw):
        return {m: float(v) for m, v in C.figures(**kw).items()}

    def lat(lost):
        return fig(s1=LOST["S1"] if "S1" in lost else G, s2=LOST["S2"] if "S2" in lost else G,
                   s3=LOST["S3"] if "S3" in lost else G)
    lattice = {k: lat(k.split("+")) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
    battery = [fig(s1=("gold", a1), s2=("gold", a2), s3=("gold", a3)) for a1, a2, a3 in core.battery_settings()]
    family = {m: [b[m] for b in battery] for m in CH}
    band, partly = {}, {}
    for m in CH:
        lo, hi = min(family[m] + [gold[m]]), max(family[m] + [gold[m]])
        b = [lo - BAND_ROOM * (hi - lo), hi + BAND_ROOM * (hi - lo)]
        band[m] = [r3(b[0]), r3(b[1])]
        partly[m] = [r3(gold[m] - NEAR_MISS * (gold[m] - b[0])), r3(gold[m] + NEAR_MISS * (b[1] - gold[m]))]

    routes = {
        "reflex": lattice["S1+S2+S3"],
        "direct": fig(s1=("lost", {}), s2=("raw", {}), s3=("lost", {})),
        "rigorous": fig(s1=("raw", {}), s2=("lost", {}), s3=("lost", {})),
        "generous": fig(s1=("over", {}), s2=("over", {}), s3=("over", {})),
        "calibrated": fig(s1=("cal", {}), s2=("cal", {}), s3=("cal", {})),
        "cutoff": fig(s1=("short", {}), s2=("cut", {"tcut": 1}), s3=("cut", {"cut": 0.40})),
    }
    singles = {   # one estimate hurried, the other two at the golden
        "S1 starter default rate": fig(s1=("raw", {})),
        "S1 starter arrears rate": fig(s1=("over", {})),
        "S1 six most lenient, approvals only": fig(s1=("lenient", {"k": 6, "fill": "none"})),
        "S1 six most lenient, declines at the starter default rate": fig(s1=("lenient", {"k": 6, "fill": "default"})),
        "S1 standard book carried to everyone approved": fig(s1=("extrap", {})),
        "S2 one payment or fewer": fig(s2=("cut", {"tcut": 1})),
        "S2 confirmation rate carried": fig(s2=("cal", {})),
        "S3 one haircut": fig(s3=("flat", {})),
        "S3 hub-checked pairs": fig(s3=("cal", {})),
        "S3 introducer ratios against the direct channels": fig(s3=("ratio", {})),
    }
    fz = core.falsification(R, C)
    e1, e2, e3 = fz["parts"]
    cz = core.closures(R, C)                   # the rebuilds the battery leaves out, each with its ruling figure
    rf = ratio_fits(R, C)                      # the ratio by least squares beside the instrument's
    _, fm_ = core.fit_fraud(R, a=C.a("gold"))
    late = float(fm_["Fh"][2:].sum())          # the fitted fraud profile's share at two or more instalments
    lo_b, hi_b = R["types"][0]
    brk_ = (R["pa"] >= lo_b) & (R["pa"] < hi_b)
    nhub = np.bincount(R["pa"][brk_ & (R["pb"] == core.SRC_HUB)] - lo_b, minlength=hi_b - lo_b)
    nall = np.bincount(R["pa"][brk_] - lo_b, minlength=hi_b - lo_b)
    hubpairs = {"brokers": int(hi_b - lo_b), "median_hub": float(np.median(nhub)), "ge8_hub": int((nhub >= 8).sum()),
                "ge10_hub": int((nhub >= 10).sum()), "ge10_all": int((nall >= 10).sum()),
                "median_all": float(np.median(nall))}
    # each lost-step figure read in the frames the two made steps can be rebuilt in (core.py's CORE_DIAG frames):
    # the answer blocks state a lost-step figure only where every frame agrees on it
    frames_kw = [({}, {}), ({"split": "iv"}, {}), ({"rw": "recorded"}, {}), ({"rw": "recorded", "split": "iv"}, {}),
                 ({"phi_by": "uwch"}, {}), ({}, core.SPEC4), ({}, {"bins": core.BINS3}),
                 ({}, {"weights": "all", "groups": 2}), ({}, {"weights": "all"}),
                 ({"rw": "recorded"}, dict(core.SPEC4, weights="all")), ({"r_scale": rf["r_pool"] / rf["r_iv"]}, {})]
    frames = {}
    for lost_ in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3"):
        ls_ = lost_.split("+")
        rows_ = [fig(s1=LOST["S1"] if "S1" in ls_ else ("gold", f1), s2=LOST["S2"] if "S2" in ls_ else ("gold", f2),
                     s3=LOST["S3"] if "S3" in ls_ else G) for f1, f2 in frames_kw]
        frames[lost_] = {m: [min(r_[m] for r_ in rows_), max(r_[m] for r_ in rows_),
                             len({cls(r_[m], m) for r_ in rows_}) == 1] for m in CH}
    dates = extract_dates(target)
    stacks = [fig(s1=("gold", a1), s2=("gold", a2), s3=("gold", a3)) for a1, a2, a3 in core.stack_settings()]
    corners = [(lab, fig(s1=("gold", a1), s2=("gold", a2), s3=("gold", a3)))
               for lab, a1, a2, a3 in core.corner_settings()]

    # the two-book fit, on the golden's weights
    w = C.g("gold") * C.a("gold")
    bref, fr = core.fit_refer(R, w)
    _, fs = core.fit_refer(R, w, r_by="shrunk")
    ratio = float(fr["r"][(0, 0)])
    se = float(fs["se0"])
    perturb = {}
    for k in (-2, -1, 1, 2):
        perturb["%+d" % k] = fig(s1=("gold", {"r_scale": 1.0 + k * se / ratio}))
    apr = 100 * fr["N"].sum(axis=0) / fr["A"].sum(axis=0)
    st_def = 100 * fr["M"].sum(axis=0) / fr["K"].sum(axis=0)
    _, fd_ = core.fit_refer(R, w, outcome="default")
    st_dflt = 100 * fd_["M"].sum(axis=0) / fd_["K"].sum(axis=0)
    p = fr["p"]

    # the fraud mixture, on the golden's pass chance
    g, fm = core.fit_fraud(R, a=C.a("gold"))
    a = C.a("gold")
    booked = R["booked"]
    fraud_est, fraud_conf = {}, {}
    for c, m in enumerate(CH):
        k = booked & (R["ch"] == c)
        fraud_est[m] = 100 * float(1 - g[k].mean())
        fraud_conf[m] = 100 * float(R["confirmed"][k].mean())

    # the convention fit
    d, sig, s2, deg = core.fit_delta(R)
    lo_b, hi_b = R["types"][0]
    conv = {}
    names = ["broker", "comparison site", "motor dealer", "retail partner"]
    for (lo, hi), nm in zip(R["types"], names):
        dd = d[lo:hi]
        conv[nm] = {"n": int(hi - lo), "near": int((dd < 0.10).sum()), "mid": int(((dd >= 0.10) & (dd < 0.20)).sum()),
                    "high": int((dd >= 0.20).sum()),
                    "min": float(dd.min()), "max": float(dd.max())}

    # the 2027 book: the refer band's share of each refer channel's book, on the golden's weights
    share = {}
    for c in np.flatnonzero(core.REFER):
        auto = booked & (R["band"] == 2) & (R["ch"] == c)
        ref = R["isref"] & R["rec_pass"] & (R["ch"] == c)
        share[CH[c]] = float(w[ref].sum() / (w[ref].sum() + w[auto].sum()))
    recorded = {}
    for c, m in enumerate(CH):
        k = booked & (R["ch"] == c)
        recorded[m] = 100 * float(R["bad"][k].mean())

    # the 2027 book by channel: the automatic band and the 560 to 619 band, accounts counted by their weights
    book = {}
    ridx = {c: i for i, c in enumerate(np.flatnonzero(core.REFER))}
    for c, m in enumerate(CH):
        auto = booked & (R["band"] == 2) & (R["ch"] == c)
        row = {"auto_n": float(w[auto].sum()), "auto_rate": 100 * float((w * R["bad"])[auto].sum() / w[auto].sum())}
        if core.REFER[c]:
            ref = R["isref"] & R["rec_pass"] & (R["ch"] == c)
            row.update(ref_n=float(w[ref].sum()), ref_rate=100 * float(bref[ridx[c]]))
        book[m] = row
    # the two-book tables by underwriter (counts, unweighted, as the records hold them)
    E0, A0, N0, K0, Md0, Ma0 = core.refer_tables(R, np.ones(R["n"]))
    uw_table = []
    for k, prow in R["people"].iterrows():
        uw_table.append({"hub": prow["credit_hub"], "id": prow["underwriter_id"], "since": prow["in_role_since"],
                         "referrals": int(E0[k].sum()), "approved": int(A0[k].sum()), "defaults": int(N0[k].sum()),
                         "starter": int(K0[k].sum()), "starter_arrears": int(Ma0[k].sum()),
                         "starter_defaults": int(Md0[k].sum()), "share": float(A0[k].sum() / E0[k].sum())})
    # the fraud mixture by cell
    cells = []
    bad = R["bad"]
    for c, m in enumerate(CH):
        for kk, kl in enumerate(["none", "one", "two or three", "four or more"]):
            for sb, sl in enumerate(["under 620", "620 to 679", "680 and over"]):
                ci = c * 12 + kk * 3 + sb
                q = bad & (fm["cell"] == ci)
                if q.sum() == 0:
                    continue
                cells.append({"channel": m, "linked": kl, "score": sl, "defaults": int(q.sum()),
                              "confirmed": int((q & R["confirmed"]).sum()), "share": float(fm["pi"][ci]),
                              "fraud_est": float((1 - g)[q].sum())})
    # each introducer's convention and its loans' pass chance
    pairs_n = np.bincount(R["pa"], minlength=R["nsrc"]) + np.bincount(R["pb"], minlength=R["nsrc"])
    intro_rows = []
    for j, (iid, ityp) in enumerate(zip(R["src_ids"], R["src_types"])):
        sidx = 2 + j
        lb = booked & (R["src"] == sidx)
        intro_rows.append({"id": iid, "type": ityp, "pairs": int(pairs_n[sidx]), "conv": float(d[sidx]),
                           "booked": int(lb.sum()), "pass": float(a[lb].mean()) if lb.any() else None})
    hub = R["isref"] & R["rec_pass"] & (R["uw"] >= 0)
    counts = {
        "applications_rows": int(R["n"] + R["n_pairs_all"]),
        "first_applications": int(R["n"]),
        "repeat_rows": int(R["n_pairs_all"]),
        "standard_loans": int(R["in_book"].sum()),
        "standard_defaults": int(R["bad"].sum()),
        "referrals": int(hub.sum()),
        "approved": int((hub & R["approved"]).sum()),
        "declined": int((hub & ~R["approved"]).sum()),
        "starter_loans": int(R["cb"].sum()),
        "starter_defaults": int(R["cb_bad"].sum()),
        "starter_arrears": int(R["cb_arr"].sum()),
        "investigations": int(R["investigated"].sum()),
        "confirmed": int(R["confirmed"].sum()),
        "pairs": int(len(R["gap"])),
        "pairs_hub_second": int((R["pb"] == core.SRC_HUB).sum()),
        "underwriters": int(len(R["tau"])),
        "loan_rows": int(R["loan_rows"]),
        "introducers": int(R["nsrc"] - 2),
    }
    return dict(R=R, gold=gold, lattice=lattice, battery=battery, family=family, band=band, partly=partly,
                routes=routes, singles=singles, fz=fz, parts=(e1, e2, e3), bref=bref, ratio=ratio, se=se,
                perturb=perturb, phi=fr["phi"][0], apr=apr, st_arr=st_def, st_def=st_dflt, leniency=p,
                fraud_est=fraud_est, fraud_conf=fraud_conf, conv=conv, sig=sig, share=share, recorded=recorded,
                counts=counts, book=book, uw_table=uw_table, cells=cells, intro_rows=intro_rows, cz=cz,
                stacks=stacks, corners=corners, frames=frames, dates=dates, rf=rf, late=late, hubpairs=hubpairs)


def ratio_fits(R, C, n_halves=40, n_rel=20):
    """The two-book ratio by least squares beside the golden's instrument. The slope of the standard defaults per
    referral on the grossed-up Starter accounts two or more behind per referral, across underwriters inside each
    Hub with the channels pooled, and across underwriter and channel cells inside each Hub and channel; each scored
    on the hold-out balance check (lenient half of underwriters less strict half, on the half of the book the fit
    did not use) over the shipped half and forty random halves; and the arrears rate's reliability at each grain,
    from two random halves of every cell's referrals."""
    w = C.g("gold") * C.a("gold")
    hub = R["uwhub"]

    def tables(mask=None):
        E, A, N, K, Md, Ma = core.refer_tables(R, w, mask)
        phi = K.sum(axis=0) / np.maximum((E - A).sum(axis=0), 1e-9)
        return E, N, Ma / phi[None, :]

    def ols(E, N, Cp, cells):
        if not cells:
            y, x = N.sum(axis=1) / E.sum(axis=1), Cp.sum(axis=1) / E.sum(axis=1)
            X = np.column_stack([x, hub == 0, hub == 1]).astype(float)
            return float(-np.linalg.lstsq(X, y, rcond=None)[0][0])
        ys, xs, ws = [], [], []
        for h in (0, 1):
            idx = np.flatnonzero(hub == h)
            for c in range(E.shape[1]):
                e = E[idx, c]
                ok = e > 0
                yy, xx, ee = N[idx, c][ok] / e[ok], Cp[idx, c][ok] / e[ok], e[ok]
                ys.append(yy - (ee * yy).sum() / ee.sum())
                xs.append(xx - (ee * xx).sum() / ee.sum())
                ws.append(ee)
        y2, x2, w2 = map(np.concatenate, (ys, xs, ws))
        return float(-(w2 * x2 * y2).sum() / (w2 * x2 * x2).sum())

    def contrast(RR, fa, rfix):
        Eb, Ab, Nb, Kb, Mdb, Mb = core.refer_tables(RR, w, ~RR["half"])
        p = fa["p"]
        num = var = 0.0
        for h in (0, 1):
            idx = np.flatnonzero(hub == h)
            order = idx[np.argsort(p[idx])]
            k = len(order) // 2
            for c in range(4):
                r_ = fa["r"][(c, h)] if rfix is None else rfix
                t, v = [], []
                for grp in (order[-k:], order[:k]):
                    e, n_ = Eb[grp, c].sum(), Nb[grp, c].sum()
                    m_ = (Mb[grp, c] / fa["phi"][grp, c]).sum()
                    m2 = (Mb[grp, c] / fa["phi"][grp, c] ** 2).sum()
                    t.append((n_ + r_ * m_) / e)
                    v.append((n_ + r_ ** 2 * m2) / e ** 2)
                wt = 1.0 / (v[0] + v[1])
                num += wt * (t[0] - t[1])
                var += wt
        return float(num / np.sqrt(var) / np.sqrt(2.0))

    def scored(RR):
        _, fa = core.fit_refer(RR, w, mask=RR["half"])
        Ea, Na, Ca = tables(RR["half"])
        return {"iv": contrast(RR, fa, None), "pool": contrast(RR, fa, ols(Ea, Na, Ca, False)),
                "cell": contrast(RR, fa, ols(Ea, Na, Ca, True))}
    r_iv = float(core.fit_refer(R, w)[1]["r"][(0, 0)])
    E, N, Cp = tables()
    r_pool, r_cell = ols(E, N, Cp, False), ols(E, N, Cp, True)
    shipped = scored(R)
    zs = {"iv": [], "pool": [], "cell": []}
    for seed in range(n_halves):
        RR = dict(R)
        RR["half"] = np.random.default_rng(1000 + seed).random(R["n"]) < 0.5
        for k, v in scored(RR).items():
            zs[k].append(v)
    rel = {"pool": [], "cell": []}
    for seed in range(n_rel):
        m = np.random.default_rng(2000 + seed).random(R["n"]) < 0.5
        (Ea, _, Ca), (Eb, _, Cb) = tables(m), tables(~m)
        xa, xb = Ca.sum(1) / Ea.sum(1), Cb.sum(1) / Eb.sum(1)
        for h in (0, 1):
            j = hub == h
            xa[j] -= xa[j].mean()
            xb[j] -= xb[j].mean()
        rho = np.corrcoef(xa, xb)[0, 1]
        rel["pool"].append(2 * rho / (1 + rho))
        sa, sb = [], []
        for h in (0, 1):
            idx = np.flatnonzero(hub == h)
            for c in range(4):
                ok = (Ea[idx, c] > 0) & (Eb[idx, c] > 0)
                u_, v_ = Ca[idx, c][ok] / Ea[idx, c][ok], Cb[idx, c][ok] / Eb[idx, c][ok]
                sa.append(u_ - u_.mean())
                sb.append(v_ - v_.mean())
        rho = np.corrcoef(np.concatenate(sa), np.concatenate(sb))[0, 1]
        rel["cell"].append(2 * rho / (1 + rho))
    fig_ = {k: {m: float(v) for m, v in C.figures(s1=("gold", {"r_scale": r / r_iv})).items()}
            for k, r in (("pool", r_pool), ("cell", r_cell))}
    return dict(r_iv=r_iv, r_pool=r_pool, r_cell=r_cell, fig_pool=fig_["pool"], fig_cell=fig_["cell"],
                z_shipped=shipped, z=zs, rel={k: float(np.mean(v)) for k, v in rel.items()})


def to_day(s):
    """A date column in any of the systems' layouts: ISO, day-first with a time, or the migration week's eight
    digits."""
    s = pd.Series(s, dtype=str).str.slice(0, 10)
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    for pat, fmt in ((r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"), (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
                     (r"^\d{8}$", "%Y%m%d")):
        hit = s.str.match(pat)
        out[hit] = pd.to_datetime(s[hit], format=fmt)
    return out


def extract_dates(target):
    """The dates the files themselves carry for the extract: the latest booking in each loan book and the
    investigations register's latest closure."""
    def col(name, c):
        return to_day(pd.read_csv(os.path.join(target, name), dtype=str, keep_default_na=False, usecols=[c])[c])
    def day(t):
        return "%d %s %d" % (t.day, t.strftime("%B"), t.year)
    return {"last_standard": day(col("loan_accounts.csv", "booking_date").max()),
            "last_starter": day(col("starter_loans.csv", "booking_date").max()),
            "last_closure": day(col("fraud_investigations.csv", "closed").max())}


def plain(o):
    """numpy scalars and tuples as JSON numbers and lists, floats to six decimals."""
    if isinstance(o, dict):
        return {str(k): plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), 6)
    return o


# ------------------------------------------------------------------------------------------------ figures.json
def figures(X):
    gold, band = X["gold"], X["band"]
    rate = {m: r3(gold[m]) for m in CH}
    fz = X["fz"]
    e1, e2, e3 = X["parts"]
    F = {
        "cc_branch": rate["branch"], "cc_online": rate["online"], "cc_broker": rate["broker"],
        "rate": rate, "rate_1dp": {m: round(gold[m], 1) for m in CH}, "band": band, "partly": X["partly"],
        "partner_rates": {m: rate[m] for m in ("comparison", "motor", "retail")},
        "call": call_of(gold), "answer": answer(gold),
        "lines": {m: list(core.LINES[m]) for m in CH},
        "family": {m: [r3(min(X["family"][m])), r3(max(X["family"][m]))] for m in CH},
        "n_variants": len(X["battery"]),
        "margin_to_line": r3(min(min(abs(v - l) for v in X["family"][m] + [gold[m]] for l in core.LINES[m])
                                 for m in CH)),
        "routes": {k: {m: r3(v[m]) for m in CH} for k, v in X["routes"].items()},
        "routes_1dp": {k: {m: round(v[m], 1) for m in CH} for k, v in X["routes"].items()},
        "route_calls": {k: call_of(v) for k, v in X["routes"].items()},
        "lattice": {k: {m: r3(v[m]) for m in CH} for k, v in X["lattice"].items()},
        "singles": {k: {m: r3(v[m]) for m in CH} for k, v in X["singles"].items()},
        "singles_2dp": {k: {m: round(v[m], 2) for m in CH} for k, v in X["singles"].items()},
        "check": {"golden": round(fz["golden"], 2), "critical_95": 7.81,
                  "rivals": {k: round(v, 1) for k, v in fz["rivals"].items()},
                  "f1": round(float(e1["fit"]), 2), "f2": round(float(e2["fit"]), 2), "f3": round(float(e3["fit"]), 2),
                  "f1_rivals": {k: round(float(e1[k]), 1) for k in ("flat", "raw", "arr")},
                  "f2_rivals": {k: round(float(e2[k]), 1) for k in ("flag", "cut")},
                  "f3_face": round(float(e3["face"]), 1)},
        "ratio": round(X["ratio"], 3), "ratio_se": round(X["se"], 4),
        "ratio_pct_se": round(100 * X["se"] / X["ratio"], 1),
        "perturb": {k: {m: round(v[m], 2) for m in CH} for k, v in X["perturb"].items()},
        "takeup": {m: round(float(X["phi"][i]), 3) for i, m in enumerate(REFER_CH)},
        "refer_rate": {m: round(100 * float(X["bref"][i]), 2) for i, m in enumerate(REFER_CH)},
        "approved_rate": {m: round(float(X["apr"][i]), 2) for i, m in enumerate(REFER_CH)},
        "starter_arrears_rate": {m: round(float(X["st_arr"][i]), 2) for i, m in enumerate(REFER_CH)},
        "starter_default_rate": {m: round(float(X["st_def"][i]), 2) for i, m in enumerate(REFER_CH)},
        "approval_share": {"min": round(float(X["leniency"].min()), 3), "max": round(float(X["leniency"].max()), 3)},
        "fraud_est": {m: round(v, 2) for m, v in X["fraud_est"].items()},
        "fraud_conf": {m: round(v, 2) for m, v in X["fraud_conf"].items()},
        "conventions": {k: {"n": v["n"], "near": v["near"], "mid": v["mid"], "high": v["high"], "min": round(v["min"], 3),
                            "max": round(v["max"], 3)} for k, v in X["conv"].items()},
        "scatter": round(float(X["sig"]), 3),
        "refer_share": {m: round(100 * v, 1) for m, v in X["share"].items()},
        "recorded_rate": {m: round(v, 2) for m, v in X["recorded"].items()},
        "counts": X["counts"],
    }
    F.update(score_bands=[560, 619, 620], cap_pct=45, conv_threshold=20, big_cad=10000, repeat_days=120,
             dpd_default=90, conf_95=95)
    F["r1_counts"] = {k: F["counts"][k] for k in ("first_applications", "standard_loans", "referrals", "approved",
                                                   "declined", "starter_loans", "investigations", "confirmed", "pairs")}
    F["check_golden"] = F["check"]["golden"]
    F["closures"] = plain(X["cz"])
    F["frames"] = {k: {m: [r3(v[m][0]), r3(v[m][1]), bool(v[m][2])] for m in CH} for k, v in X["frames"].items()}
    rf = X["rf"]
    F["ratio_fits"] = {
        "r_iv": round(rf["r_iv"], 4), "r_pool": round(rf["r_pool"], 4), "r_cell": round(rf["r_cell"], 4),
        "pool": {m: r3(rf["fig_pool"][m]) for m in CH}, "cell": {m: r3(rf["fig_cell"][m]) for m in CH},
        "z_shipped": {k: round(v, 2) for k, v in rf["z_shipped"].items()},
        "z_halves": {k: {"n": len(v), "median": round(float(np.median(v)), 2), "min_abs": round(float(np.abs(v).min()), 2),
                         "max_abs": round(float(np.abs(v).max()), 2), "share_over_196": round(float((np.abs(v) > 1.96).mean()), 3)}
                     for k, v in rf["z"].items()},
        "reliability": {k: round(v, 3) for k, v in rf["rel"].items()}}
    F["fraud_late_share"] = round(X["late"], 3)
    # the refusal figures the blocks state as a floor, so either estimator of the weights reproduces them
    F["closure_floors"] = {"lr": int(min(X["cz"]["linked classes"]["lr"].values()) // 1000 * 1000),
                           "chi": int(X["cz"]["take-up"]["chi_channels"] // 1000 * 1000)}
    F["hub_pairs"] = X["hubpairs"]
    F["dates"] = X["dates"]
    gc = call_of(gold)
    F["stacks"] = {"n": len(X["stacks"]),
                   "range": {m: [r3(min(s_[m] for s_ in X["stacks"])), r3(max(s_[m] for s_ in X["stacks"]))]
                             for m in CH},
                   "calls_moved": sum(1 for s_ in X["stacks"] if call_of(s_) != gc),
                   "outside_band": sum(1 for s_ in X["stacks"] for m in CH
                                       if not band[m][0] <= s_[m] <= band[m][1])}
    F["corners"] = [{"label": lab, "rate": {m: r3(v[m]) for m in CH}, "same_call": call_of(v) == gc}
                    for lab, v in X["corners"]]
    return F


# ------------------------------------------------------------------------------------------------- effort.json
def _grade(v, b, p):
    return "right" if b[0] <= v <= b[1] else ("partly" if p[0] <= v <= p[1] else "missed")


def effort(X, F):
    gold, band, partly = F["rate"], F["band"], F["partly"]
    reflex = X["routes"]["reflex"]
    quick = X["recorded"]                      # ten minutes: the book's recorded rate against the lines
    fz = X["fz"]
    partners = ("comparison", "motor", "retail")
    chk_band, chk_partly = [0.0, 7.81], [0.0, 11.34]
    cnt = X["counts"]
    r1_gold = {k: cnt[k] for k in ("first_applications", "standard_loans", "referrals", "approved", "declined",
                                   "starter_loans", "investigations", "confirmed", "pairs")}
    r1_quick = dict(r1_gold)                   # every row counted: repeats as applications, the doubled month twice,
    r1_quick.update(first_applications=cnt["applications_rows"], standard_loans=cnt["loan_rows"], pairs=0)  # no pairs

    def rnd(d):
        return {m: r3(d[m]) for m in partners}

    def moved(fig_, chk):
        out = []
        for rid, m in (("R2", "broker"), ("R3", "online"), ("R4", "branch")):
            if not band[m][0] <= fig_[m] <= band[m][1]:
                out.append(rid)
        if not chk_band[0] <= chk <= chk_band[1]:
            out.append("R5")
        if any(not band[m][0] <= fig_[m] <= band[m][1] for m in partners):
            out.append("R6")
        if answer(fig_) != F["answer"]:
            out.append("R7")
        return out

    rv = fz["rivals"]
    results = [
        {"id": "R1", "name": "the reference book assembled", "graded_as": "Step-by-Step", "figure": "r1_counts",
         "depends": [], "independent": "", "golden": r1_gold, "partly_share": 0.5,
         "passes": {"quick": r1_quick, "careful": r1_gold, "thorough": r1_gold}},
        {"id": "R2", "name": "income conventions and broker's rate", "graded_as": "Component 3, Ask 1",
         "figure": "cc_broker", "depends": ["R1"], "independent": "the two income readings of customers evidenced twice",
         "golden": gold["broker"], "band": band["broker"], "partly": partly["broker"],
         "precedent": ["L07", "N14", "N35"],
         "passes": {"quick": r3(quick["broker"]), "careful": r3(reflex["broker"]), "thorough": gold["broker"]}},
        {"id": "R3", "name": "the fraud share and online's rate", "graded_as": "Component 2, Ask 1",
         "figure": "cc_online", "depends": ["R1"], "independent": "payments made before default on the loan book",
         "golden": gold["online"], "band": band["online"], "partly": partly["online"],
         "precedent": ["L57", "L56", "L53"],
         "passes": {"quick": r3(quick["online"]), "careful": r3(reflex["online"]), "thorough": gold["online"]}},
        {"id": "R4", "name": "the two-book ratio and branch's rate", "graded_as": "Component 1, Ask 1",
         "figure": "cc_branch", "depends": ["R1"], "independent": "the two loan books' outcomes by underwriter",
         "golden": gold["branch"], "band": band["branch"], "partly": partly["branch"],
         "precedent": ["L13", "L51", "N40"],
         "passes": {"quick": r3(quick["branch"]), "careful": r3(reflex["branch"]), "thorough": gold["branch"]}},
        {"id": "R5", "name": "the three checks", "graded_as": "Step-by-Step", "figure": "check_golden",
         "depends": ["R2", "R3", "R4"], "independent": "", "golden": F["check"]["golden"], "band": chk_band,
         "partly": chk_partly, "precedent": ["L51"],
         "passes": {"quick": None, "careful": round(rv["direct"], 1), "thorough": F["check"]["golden"]}},
        {"id": "R6", "name": "the partner channels' rates", "graded_as": "Ask 1", "figure": "partner_rates",
         "depends": ["R2", "R3", "R4"], "independent": "", "golden": F["partner_rates"],
         "bands": {m: band[m] for m in partners}, "partly_share": 0.5, "precedent": ["L63", "L11"],
         "passes": {"quick": rnd(quick), "careful": rnd(reflex), "thorough": F["partner_rates"]}},
        {"id": "R7", "name": "each channel's class", "graded_as": "Recommendation", "figure": "answer",
         "depends": ["R6"], "independent": "", "golden": F["answer"], "precedent": ["L26"],
         "passes": {"quick": answer(quick), "careful": answer(reflex), "thorough": F["answer"]}},
    ]
    lat = X["lattice"]
    chk_of = {"S1": rv["S1 lost (the approved loans' rate for everyone referred)"],
              "S2": rv["S2 lost (confirmed fraud only)"], "S3": rv["S3 lost (income at face value)"]}
    alone_fig = {"S1": lat["S2+S3"], "S2": lat["S1+S3"], "S3": lat["S1+S2"]}
    alone_chk = {}
    e1, e2, e3 = X["parts"]
    alone_chk["S1"] = float(e1["fit"] ** 2 + e2["flag"] ** 2 + e3["face"] ** 2)
    alone_chk["S2"] = float(e1["flat"] ** 2 + e2["fit"] ** 2 + e3["face"] ** 2)
    alone_chk["S3"] = float(e1["flat"] ** 2 + e2["flag"] ** 2 + e3["fit"] ** 2)

    def rescued(fig_, chk):
        # a hint rescues a result its route earns on the rubric: inside the band stretched by NEAR_MISS (corelib)
        base = set(moved(reflex, rv["direct"]))
        kept = set(moved(fig_, chk))
        for rid, m in (("R2", "broker"), ("R3", "online"), ("R4", "branch")):
            if partly[m][0] <= fig_[m] <= partly[m][1]:
                kept.discard(rid)
        return sorted(base - kept)
    judg = []
    names = {"S1": "the refer band's default rate with everyone approved, from both loan books across underwriters",
             "S2": "the application fraud share of recorded defaults by channel, linked class and score band",
             "S3": "each introducer's income convention and each loan's chance of passing on the verification basis"}
    prec = {"S1": ["L13", "L51", "N40"], "S2": ["L57", "L56", "L53"], "S3": ["L07", "N14", "N35"]}
    for s in ("S1", "S2", "S3"):
        judg.append({"id": s, "name": names[s], "kind": "stump", "precedent": prec[s],
                     "dropped": {"answer": answer(lat[s]), "results_moved": moved(lat[s], chk_of[s])},
                     "alone": {"answer": answer(alone_fig[s]), "results_rescued": rescued(alone_fig[s], alone_chk[s])}})
    judg += [
        {"id": "J4", "name": "repeat applications inside 120 days out of the reference population", "kind": "reflex",
         "precedent": ["R01"]},
        {"id": "J5", "name": "the default flag and the fraud exclusion as the Statement defines them", "kind": "reflex",
         "precedent": ["R01"]},
        {"id": "J6", "name": "the Standard's score rules and the recorded test applied row by row", "kind": "reflex",
         "precedent": ["R01"]},
        {"id": "J7", "name": "a hold-out, a bootstrap interval and a placebo month on every rate", "kind": "reflex",
         "precedent": ["R03", "R04"]},
    ]
    route_list = [{"name": "the golden", "answer": F["answer"], "golden": True}]
    for k in ("reflex", "direct", "rigorous", "generous", "calibrated", "cutoff"):
        route_list.append({"name": k, "answer": answer(X["routes"][k])})
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3"):
        route_list.append({"name": "lost " + k, "answer": answer(lat[k])})
    fam = [{"name": "variant %d" % i, "answer": answer(b)} for i, b in enumerate(X["battery"])]
    pert = [{"input": "the two loans' ratio moved %s standard errors" % k, "answer": answer(v)}
            for k, v in X["perturb"].items()]
    E = {
        "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
        "results": results,
        "hints": [{"sentence": "the declined referrals' outcomes sit on the starter book, at another rate than the "
                               "standard loan's", "rescues": ["R4"]}],
        "routes": route_list,
        "forcing": {"kind": "set", "golden_answer": F["answer"], "golden_family": fam, "perturbations": pert},
        "factorial": {"golden_answer": F["answer"], "reflex_route": {"answer": answer(reflex)}, "judgments": judg},
    }
    return E
