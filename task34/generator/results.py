"""Every figure the answer blocks and the goldens state, computed from the cut pack (reader.py) with core.py's
estimators, and core.py's own verdict re-run on the pack; writes generator/figures.json and generator/effort.json.

    python3 task34/generator/results.py
"""
import contextlib
import io
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import corelib  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
CACHE = os.path.join(os.path.dirname(TASK), ".cache")
BOOKS = C.BOOKS
NAME = C.TITLE
STEP = {"east": "step1", "north": "step1", "trade": "step2", "agri": "step2", "green": "step3", "online": "step3"}
# the industry-code reading of the hint route: ANZSIC classes that earn in foreign currency and classes that buy in it
EXPORT = ("F3311", "F3312", "F3602", "F3604", "F3605", "C1111", "C1131", "C1133", "C1140", "C1214")
IMPORT = ("F3491", "F3494", "F3712", "F3501", "F3731", "F3411", "C1831", "F3323", "C1921")


def band(g, fam):
    """The range the answer stands behind: the defensible forms' spread, never under 3 per cent each side."""
    return [min(min(fam), g * 0.97), max(max(fam), g * 1.03)]


def call_of(rates, lines):
    return [b for b in BOOKS if rates[b] > lines[b]]


def names(bs):
    return [NAME[b] for b in bs]


# ------------------------------------------------------------------ core.py on the cut pack
def pack_world(R):
    """The pack's arrays in core.py's form; each loan's 2027 hazards laid on from the world for core.py's truth (no
    file records 2027) and the hint route's industry reading from the register's class."""
    W, X = WD.world()
    Wp = {}
    for b in BOOKS:
        p = dict(R["W"][b])
        perm = np.argsort(X[b]["loan_no"])
        assert np.array_equal(X[b]["loan_no"][perm], p["loan_no"]), b
        p["h27"] = W[b]["h27"][perm]
        p["e"] = W[b]["e"][perm]
        if b in ("trade", "agri"):
            p["ind"] = np.array([1 if c in EXPORT else 2 if c in IMPORT else 0 for c in p["anzsic"]])
        else:
            p["ind"] = np.zeros(p["n"], int)
        Wp[b] = p
    return Wp


def own_2026(W, b):
    """The book's own 2026 default rate: the loans performing at December 2025 that defaulted in 2026, by their
    December 2025 scheduled balance."""
    w = W[b]
    on = w["perf83"]
    d26 = w["defaulted"] & (w["exit_t"] >= C.T_OBS - 12) & (w["exit_t"] < C.T_OBS)
    return 100.0 * float(np.sum(w["bal83"][on] * d26[on]) / np.sum(w["bal83"][on]))


@contextlib.contextmanager
def on_pack(Wp, fx, fd=None):
    """core.py's estimators on the cut pack: its arrays, its index (fd reads the index as shipped, before 2019
    included)."""
    saved = (C.build_world, C.FX, C.own_2026, C.fx_delta)
    C.build_world = lambda seed=C.SEED: Wp
    C.FX = fx
    C.own_2026 = own_2026
    if fd is not None:
        C.fx_delta = fd
    try:
        yield
    finally:
        C.build_world, C.FX, C.own_2026, C.fx_delta = saved


def prices_of(out):
    prices = {}
    for lab, key in (("golden", "golden"), ("step1 lost alone", "S1"), ("step2 lost alone", "S2"),
                     ("step1 and step2 lost", "S1+S2"), ("reflex route (every stump lost)", "reflex"),
                     ("rigorous standard route", "rigorous"), ("calibrated run route", "calibrated"),
                     ("cutoff run route", "cutoff"), ("generous run route", "generous"),
                     ("hedge run route", "hedge")):
        m = re.search(r"^\| %s \| \w+ \| (\d+) \|" % re.escape(lab), out, re.M)
        prices[key] = int(m.group(1))
    return prices


def rate_at_default(W, b, h27, q, back):
    """Fork SF9's other reading: the 2027 rate with each default counted at its scheduled balance `back` months before
    the month it defaults (0, the month itself; 3, about where the ledger holds a defaulted loan's balance), over the
    balance owed on 31 December 2026."""
    w = W[b]
    pf = w["perf"]
    h, o, amt, bal = h27[pf], w["o"][pf], w["amount"][pf], w["bal"][pf]
    s = np.ones(len(bal))
    num = 0.0
    for k in range(h.shape[1]):
        a = C.T_OBS + k - back - o
        num += float(np.sum(np.where(a < C.TERM, WD.annuity_balance(amt, a), 0.0) * s * h[:, k]))
        s *= np.clip(1.0 - h[:, k] - q * (h[:, k] > 0), 0, 1)
    return 100.0 * num / float(np.sum(bal))


# ------------------------------------------------------------------ rivals beyond core.py's battery
def decay_mle(O, E, m, floor=False):
    """The Northern excess as an exponential decay (to a floor if asked), by Poisson likelihood on the raw months:
    observed ~ expected x (1 + c + exp(a + b m)); returns (a, b, c)."""
    from scipy.optimize import minimize
    r = np.where(E > 0, O / E - 1.0, 0.0)
    ok = r > 0
    sl, ic = np.polyfit(m[ok], np.log(r[ok]), 1, w=np.sqrt(E[ok]))

    def nll(th):
        c = np.exp(th[2]) if floor else 0.0
        mu = E * (1.0 + c + np.exp(th[0] + th[1] * m))
        return -float(np.sum(O * np.log(mu) - mu))
    x0 = [ic, sl] + ([np.log(0.05)] if floor else [])
    res = minimize(nll, x0, method="Nelder-Mead", options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 40000,
                                                           "maxfev": 40000})
    th = res.x
    return float(th[0]), float(th[1]), float(np.exp(th[2])) if floor else 0.0


def falsify_loans(W, Gm, Bm):
    """The 2022 check on each borrower's own share: importers (net share under minus 0.4) over exporters (over 0.4),
    defaults per loan-month at risk in the business books in 2022, observed and as each fit predicts."""
    n = {"imp": 0.0, "exp": 0.0}
    y = {"imp": 0.0, "exp": 0.0}
    mu = {m: {"imp": 0.0, "exp": 0.0} for m in ("borrower", "book")}
    for b in ("trade", "agri"):
        bi = BOOKS.index(b)
        w = W[b]
        ii, tt = np.nonzero(w["at_risk"][:, 36:48])
        tt = tt + 36
        e = w["e_obs12"][ii]
        dy = w["dflt"][ii, tt].astype(float)
        age = tt - w["o"][ii]
        gr = w["grade"][ii]
        for side, sel in (("imp", e < -0.4), ("exp", e > 0.4)):
            n[side] += float(sel.sum())
            y[side] += float(dy[sel].sum())
            for nm, M in (("borrower", Gm), ("book", Bm)):
                ab = np.minimum(age[sel] // M.bin_w, M.nb - 1)
                xs = e[sel] * C.fx_delta(tt[sel]) if M.fx == "borrower" else C.fx_delta(tt[sel])
                X = M.design(np.full(int(sel.sum()), bi), gr[sel], ab, tt[sel] // 12, xs)
                mu[nm][side] += float(np.exp(X @ M.beta).sum())

    def ratio(d):
        return (d["imp"] / n["imp"]) / (d["exp"] / n["exp"])
    return ratio(y), ratio(mu["borrower"]), ratio(mu["book"])


def rivals(W, P, base, G, q, gold):
    """The forms a careful reader runs that core.py's battery does not: step 1 on a base without the business
    books' dollar term, the Northern tail by likelihood, to a floor, from later peaks and on 2026's own trend; step 2
    fitted from 2020 or 2021; step 3 with each young book's own age slope. Each with the other steps at the golden."""
    f1, f2, f3 = {}, {}, {}
    Mn = C.Model(P, base, fx=None)
    for k, v in C.flood_forms(W, P, Mn).items():
        f1["no dollar term in the base, " + k] = v
    On, En = C.oe_by_month(P, G, 1, C.DIALS["north"]["event"])
    hn = G.hazard27(W, "north")
    m27 = np.arange(C.T_OBS, C.T_ALL) - C.DIALS["north"]["event"]
    k3 = np.ones(3) / 3
    rn = np.convolve(On, k3, "same") / np.convolve(En, k3, "same") - 1.0
    for m0 in (17, 18, 20, 22, 24, 26, 28, 30):
        mm = np.arange(m0, len(On))
        a, b, _ = decay_mle(On[mm], En[mm], mm)
        f1["Northern decay by likelihood from month %d" % m0] = {
            "east": gold["east"], "north": C.book_rate(W, "north", hn * (1.0 + np.exp(a + b * m27))[None, :], q)}
        ok = rn[mm] > 0
        sl, ic = np.polyfit(mm[ok], np.log(rn[mm][ok]), 1, w=np.sqrt(En[mm][ok]))
        f1["Northern decay by weighted least squares from month %d" % m0] = {
            "east": gold["east"], "north": C.book_rate(W, "north", hn * (1.0 + np.exp(ic + sl * m27))[None, :], q)}
    for m0 in (18, 24):
        mm = np.arange(m0, len(On))
        a, b, c = decay_mle(On[mm], En[mm], mm, floor=True)
        f1["Northern decay to a floor by likelihood from month %d" % m0] = {
            "east": gold["east"],
            "north": C.book_rate(W, "north", hn * (1.0 + c + np.exp(a + b * m27))[None, :], q)}
    mm = np.arange(36, 48)
    sl, ic = np.polyfit(mm, On[mm] / En[mm], 1, w=np.sqrt(En[mm]))
    f1["Northern observed over expected on 2026's straight-line trend"] = {
        "east": gold["east"], "north": C.book_rate(W, "north", hn * np.clip(ic + sl * m27, 1.0, None)[None, :], q)}
    for y0 in (1, 2):
        mdl = C.Model(P, base & (P["t"] >= 12 * y0), fx="borrower")
        f2["fitted from January %d" % (2019 + y0)] = {b: C.book_rate(W, b, mdl.hazard27(W, b), q)
                                                       for b in ("trade", "agri")}
    nb = G.nb
    ac = np.concatenate([[0.0], G.beta[len(BOOKS) + 2:len(BOOKS) + 1 + nb]])
    o3 = {}
    for b in ("green", "online"):
        bi = BOOKS.index(b)
        msk = base & (P["book"] == bi)
        E = G.expected(P, msk)
        z = ac[np.minimum(P["age"][msk] // G.bin_w, nb - 1)]
        w = W[b]
        age = np.arange(C.T_OBS, C.T_ALL)[None, :] - w["o"][:, None]
        z27 = ac[np.minimum(np.clip(age, 0, None) // G.bin_w, nb - 1)]
        h = G.hazard27(W, b)
        y = P["y"][msk]
        for lev in (True, False):
            if lev:
                d, g = C.poisson_fit(np.stack([np.ones(len(z)), z], 1), y, np.log(E))
            else:
                from scipy.optimize import minimize_scalar
                d = 0.0
                g = minimize_scalar(lambda gg: -float(np.sum(y * gg * z - E * np.exp(gg * z))), bounds=(-3.0, 3.0),
                                    method="bounded", options={"xatol": 1e-10}).x
            key = "each young book's own age slope%s" % (" and level" if lev else "")
            f3.setdefault(key, {})[b] = C.book_rate(W, b, h * np.exp(d + g * z27), q)
            o3["%s %s" % (b, "slope with its own level" if lev else "slope alone")] = float(1.0 + g)
    return {"f1": f1, "f2": f2, "f3": f3, "young scales": o3}


def compute(R):
    W0, _ = WD.world()
    Wp = pack_world(R)
    fx = WD.fx_for_core(R["twi"])
    o = {"R": R}
    buf = io.StringIO()
    with on_pack(Wp, fx, WD.fx_delta_on(R["twi"])):
        with contextlib.redirect_stdout(buf):
            Cc = C.core()
            C.report(Cc)
            code = corelib.run(Cc["spec"])
        o["core_exit"] = code
        o["core_out"] = buf.getvalue()
        W = Cc["W"]
        P = C.panel(W)
        base = C.event_mask(P)
        G = Cc["G"]
        q = Cc["q"]
        o["q"] = q
        o["cells"] = {"loan_months": int(P["n"].sum()), "defaults": int(P["y"].sum())}
        # the golden's hazards, for the settings and payout checks
        fl = Cc["fl"]
        On, En, Oe, Ee = fl["On"], fl["En"], fl["Oe"], fl["Ee"]
        k3 = np.ones(3) / 3
        rn = np.convolve(On, k3, "same") / np.convolve(En, k3, "same") - 1.0
        A = (Oe.sum() - Ee.sum()) / np.sum(Ee * rn[:len(Oe)])
        m27e = np.arange(C.T_OBS, C.T_ALL) - C.DIALS["east"]["event"]
        m27n = np.arange(C.T_OBS, C.T_ALL) - C.DIALS["north"]["event"]
        mm = np.arange(18, len(On))
        ok = rn[mm] > 0
        sl, ic = np.polyfit(mm[ok], np.log(rn[mm][ok]), 1, w=np.sqrt(En[mm][ok]))
        H = {b: G.hazard27(W, b) for b in BOOKS}
        H["east"] = H["east"] * (1.0 + A * rn[np.clip(m27e, 0, len(rn) - 1)])[None, :]
        H["north"] = H["north"] * (1.0 + np.exp(ic + sl * m27n))[None, :]
        gold = Cc["gold"]
        for b in BOOKS:
            assert abs(C.book_rate(W, b, H[b], q) - gold[b]) < 1e-9, b
        o["no_payout"] = {b: C.book_rate(W, b, H[b], 0.0) for b in BOOKS}
        o["payout_x2"] = {b: C.book_rate(W, b, H[b], 2 * q) for b in BOOKS}
        o["at_default"] = {b: rate_at_default(W, b, H[b], q, 0) for b in BOOKS}
        o["at_default_held"] = {b: rate_at_default(W, b, H[b], q, 3) for b in BOOKS}
        o["flood"] = {"On": On, "En": En, "Oe": Oe, "Ee": Ee, "A": float(A), "half": float(-np.log(2) / sl),
                      "halves": [float(v) for v in C.flood_forms.halves], "rn": rn,
                      "east_mult27": (1.0 + A * rn[np.clip(m27e, 0, len(rn) - 1)]).tolist(),
                      "north_mult27": (1.0 + np.exp(ic + sl * m27n)).tolist()}
        o["rivals"] = rivals(W, P, base, G, q, Cc["gold"])
        for nm in ("f1", "f2", "f3"):
            for k, v in o["rivals"][nm].items():
                assert k not in Cc[nm], k
                Cc[nm][k] = v
                for b, x in v.items():
                    if x != Cc["gold"][b]:
                        Cc["spec"]["members"][b]["family"].append(x)
        o["fx_beta"] = float(G.beta[-1])
        o["lagtest"] = {str(k): (float(d), bool(okk)) for k, (d, okk) in Cc["lagtest"].items()}
        o["fal"] = falsify_loans(W, G, C.Model(P, base, fx="book"))
        # the borrower shares the flows give, and the spread of the dollar's move the 2027 months read
        o["shares"] = {b: {"customers": int(W[b]["n"]), "mean12": float(np.mean(W[b]["e_obs12"])),
                           "sd12": float(np.std(W[b]["e_obs12"])),
                           "exporters": int(np.sum(W[b]["e_obs12"] > 0.4)),
                           "importers": int(np.sum(W[b]["e_obs12"] < -0.4)),
                           "perf_mean12": float(np.sum(W[b]["bal"] * W[b]["e_obs12"]) / np.sum(W[b]["bal"]))}
                       for b in ("trade", "agri")}
        o["fx27"] = [float(C.fx_delta(t)) for t in range(C.T_OBS, C.T_ALL)]
        o["e24_gap"] = {b: float(np.max(np.abs(W[b]["e_obs24"] - W0[b]["e_obs24"][np.argsort(
            WD.world()[1][b]["loan_no"])]))) for b in ("trade", "agri")}
        # the seasoning curve the golden reads: each age bin's multiplier over the first, by book group
        nb = G.nb
        o["season"] = [float(np.exp(G.beta[len(BOOKS) + 1 + j])) if j else 1.0 for j in range(nb)]
        o["young_age27"] = {b: (int(C.T_OBS - W[b]["o"][W[b]["perf"]].max()),
                                int(C.T_ALL - 1 - W[b]["o"][W[b]["perf"]].min()))
                            for b in ("green", "online")}
        o["young_2026"] = Cc["s3_short"]
        o["record_age"] = {b: int(C.T_OBS - 1 - W[b]["o"].min()) for b in ("green", "online")}
        o["perf"] = {b: {"loans": int(W[b]["perf"].sum()), "balance": float(W[b]["bal"].sum())} for b in BOOKS}
        o["approval"] = {b: 100.0 * float(np.sum(W[b]["bal"] * W[b]["p_app"]) / np.sum(W[b]["bal"])) for b in BOOKS}
    o["Cc"] = Cc
    o["prices"] = prices_of(o["core_out"])
    return o


# ------------------------------------------------------------------ figures.json
def figures(o):
    Cc = o["Cc"]
    lines, gold, truth = Cc["lines"], Cc["gold"], Cc["truth"]
    fam = {b: Cc["spec"]["members"][b]["family"] for b in BOOKS}
    call = call_of(gold, lines)
    routes = {
        "golden": gold,
        "flood as a level shift over all its months": Cc["r1"]["step"],
        "flood held at its latest three months": Cc["r1"]["latest"],
        "a trend on the Eastern flood's own months": Cc["r1"]["trend"],
        "floods left out": Cc["r1"]["cut"],
        "the Northern peak held all year": Cc["r1"]["over"],
        "a hump read from the Eastern flood's own months": Cc["s1_fact"],
        "one sensitivity to the dollar per book": Cc["s2_book"],
        "no exchange-rate term": Cc["s2_none"],
        "exporter and importer flags from the industry code": Cc["s2_flag"],
        "the response doubled": Cc["s2_over"],
        "the book's own 2026 rate": Cc["direct"],
        "one pooled hazard, 2026 held": Cc["rigorous"],
        "no early payout": o["no_payout"],
        "early payout doubled": o["payout_x2"],
    }
    lattice = Cc["spec"]["lattice"]
    rc = {"golden": call, "step 1 lost": call_of(lattice["S1"], lines), "step 2 lost": call_of(lattice["S2"], lines),
          "both hard steps lost": call_of(lattice["S1+S2"], lines),
          "the book's own 2026 rate": call_of(Cc["direct"], lines),
          "one pooled hazard, 2026 held": call_of(Cc["rigorous"], lines)}
    for k, v in Cc["spec"]["run_routes"].items():
        rc["run route " + k] = call_of(v, lines)
    fl = o["flood"]
    On, En, Oe, Ee = fl["On"], fl["En"], fl["Oe"], fl["Ee"]

    def oe(O, E, a, b):
        return float(O[a:b + 1].sum() / E[a:b + 1].sum())
    win = {"northern tail peak months": [17, 30], "northern months early": [0, 10], "northern months wave": [11, 22], "northern months peak": [18, 20],
           "northern months late": [45, 47], "northern months in 2027": [48, 59], "eastern months in 2027": [11, 22],
           "eastern months observed": [0, 10]}
    books = {}
    for b in BOOKS:
        bd = band(gold[b], fam[b])
        books[b] = {"name": NAME[b], "code": WD.BOOK_CODE[b], "step": STEP[b], "rate": gold[b], "band": bd,
                    "family": [min(fam[b]), max(fam[b])], "forms": len(fam[b]), "line": lines[b],
                    "approval": o["approval"][b], "over_line": gold[b] / lines[b], "moves": b in call,
                    "truth": truth[b], "loans": o["perf"][b]["loans"], "balance_m": o["perf"][b]["balance"] / 1e6}
    lt = o["lagtest"]
    fig = {
        "task": "task34",
        "call": names(call),
        "stay": names([b for b in BOOKS if b not in call]),
        "books": books,
        "graded": {"pd_" + b: {"value": gold[b], "band": books[b]["band"], "step": STEP[b]} for b in BOOKS},
        "routes": {k: {b: float(v[b]) for b in v} for k, v in routes.items()},
        "route calls": {k: names(v) for k, v in rc.items()},
        "panel": {"performing loans": sum(o["perf"][b]["loans"] for b in BOOKS),
                  "performing balance NZD m": sum(o["perf"][b]["balance"] for b in BOOKS) / 1e6,
                  "loan-months at risk": o["cells"]["loan_months"], "defaults 2019 to 2026": o["cells"]["defaults"],
                  "early payout a month pct": 100.0 * o["q"], "ledger rows": o["R"]["n_rows"],
                  "re-run rows": o["R"]["n_dup"], "loans moved to a new number": o["R"]["n_moved"],
                  "summary rows": o["R"]["n_flow_rows"], "summary customers": o["R"]["n_customers"],
                  "summary first quarter": o["R"]["flow_quarters"][0],
                  "summary last quarter": o["R"]["flow_quarters"][1]},
        "battery": battery(Cc, lines, gold, fam, call),
        "windows": win,
        "forks": {"SF9 at the scheduled balance in the month of default": {NAME[b]: o["at_default"][b] for b in BOOKS},
                  "SF9 at the balance held at default": {NAME[b]: o["at_default_held"][b] for b in BOOKS},
                  "SF9 calls": {"at default": names(call_of(o["at_default"], lines)),
                                "held at default": names(call_of(o["at_default_held"], lines))}},
        "conventions": {"default days past due": 90, "staging multiple of the approval rate": C.THRESH,
                        "term months": C.TERM, "importer net share under": -0.4, "exporter net share over": 0.4},
        "district books": {NAME[b]: gold[b] for b in ("east", "north")},
        "business books": {NAME[b]: gold[b] for b in ("trade", "agri")},
        "young books": {NAME[b]: gold[b] for b in ("green", "online")},
        "performing book": {"performing loans": sum(o["perf"][b]["loans"] for b in BOOKS),
                            "performing balance NZD m": round(sum(o["perf"][b]["balance"] for b in BOOKS) / 1e6, 1)},
        "importer check": {"observed": round(o["fal"][0], 3), "golden fit": round(o["fal"][1], 3)},
        "step 1": {"northern oe 0 to 10": oe(On, En, 0, 10), "northern oe 11 to 22": oe(On, En, 11, 22),
                   "northern oe 18 to 20": oe(On, En, 18, 20), "northern oe 45 to 47": oe(On, En, 45, 47),
                   "eastern oe 0 to 10": oe(Oe, Ee, 0, 10), "eastern oe 8 to 10": oe(Oe, Ee, 8, 10),
                   "eastern oe 0 to 2": oe(Oe, Ee, 0, 2), "northern oe 0 to 2": oe(On, En, 0, 2),
                   "scale": fl["A"], "half-life": fl["half"], "half-life lo": min(fl["halves"]),
                   "half-life hi": max(fl["halves"]),
                   "eastern 2027 multiplier lo": min(fl["east_mult27"]), "eastern 2027 multiplier hi":
                       max(fl["east_mult27"]), "northern 2027 multiplier lo": min(fl["north_mult27"]),
                   "northern 2027 multiplier hi": max(fl["north_mult27"]),
                   "eastern oe by month": [float(a / b) for a, b in zip(Oe, Ee)],
                   "northern oe by quarter": [oe(On, En, i, i + 2) for i in range(0, 48, 3)]},
        "step 2": {"coefficient": o["fx_beta"], "lag test": lt,
                   "admitted": [k for k, (d, ok) in lt.items() if ok],
                   "refused gap lo": min(-d for d, ok in lt.values() if not ok),
                   "refused gap hi": max(-d for d, ok in lt.values() if not ok),
                   "importer over exporter 2022 observed": o["fal"][0],
                   "importer over exporter 2022 golden fit": o["fal"][1],
                   "importer over exporter 2022 book-level fit": o["fal"][2],
                   "shares": o["shares"], "log move 2027 lo": min(o["fx27"]), "log move 2027 hi": max(o["fx27"]),
                   "twi december 2026": float(o["R"]["twi"][-1]), "twi march 2026": float(o["R"]["twi"][-10]),
                   "twi rise 2026 pct": 100.0 * (float(o["R"]["twi"][-4]) / float(o["R"]["twi"][-11]) - 1.0)},
        "step 3": {"season": o["season"], "young ages 2027": o["young_age27"], "own 2026": o["young_2026"],
                   "season peak months": [3 * int(np.argmax(o["season"])), 3 * int(np.argmax(o["season"])) + 2],
                   "record ages": o["record_age"]},
        "rival forms": {k: {NAME[b]: float(x) for b, x in v.items()} for nm in ("f1", "f2", "f3")
                        for k, v in o["rivals"][nm].items()},
        "route ranges": route_ranges(Cc),
        "young scales": o["rivals"]["young scales"],
        "v6 prices": o["prices"],
        "core exit": o["core_exit"],
    }
    return fig


def route_ranges(Cc):
    """Each valid route's range in the box: the forms grouped as the box names them."""
    groups = {"district profile": (Cc["f1"], ("east", "north"), lambda k: not k.startswith("Northern ")),
              "northern tail": (Cc["f1"], ("north",), lambda k: k.startswith("Northern ")),
              "no dollar term in the base": (Cc["f1"], ("east", "north"),
                                             lambda k: k.startswith("no dollar term in the base")),
              "business": (Cc["f2"], ("trade", "agri"), lambda k: True),
              "business fit start": (Cc["f2"], ("trade", "agri"), lambda k: k.startswith("fitted from")),
              "young": (Cc["f3"], ("green", "online"), lambda k: True),
              "young own slope": (Cc["f3"], ("green", "online"), lambda k: k.startswith("each young book"))}
    out = {}
    for g, (forms, bs, keep) in groups.items():
        ks = [k for k in forms if keep(k)]
        out[g] = {"forms": len(ks)}
        for b in bs:
            vals = [forms[k][b] for k in ks]
            out[g][NAME[b]] = [float(min(vals)), float(max(vals))]
    return out


def battery(Cc, lines, gold, fam, call):
    """The defensible forms of the three steps, each with the other steps at the golden: the sets they file and the
    nearest any form comes to its book's line."""
    sets, near = [], None
    for forms, bs in ((Cc["f1"], ("east", "north")), (Cc["f2"], ("trade", "agri")), (Cc["f3"], ("green", "online"))):
        for k, v in forms.items():
            r = dict(gold)
            r.update({b: v[b] for b in bs})
            sets.append(call_of(r, lines) == call)
            for b in bs:
                gap = abs(v[b] - lines[b])
                if near is None or gap < near["gap"]:
                    near = {"book": NAME[b], "form": k, "value": float(v[b]), "line": float(lines[b]),
                            "gap": float(gap)}
    return {"forms": len(sets), "same set": int(sum(sets)), "nearest": near,
            "gap golden": {NAME[b]: abs(gold[b] - lines[b]) for b in BOOKS}}


# ------------------------------------------------------------------ effort.json
def effort(o, fig):
    Cc = o["Cc"]
    gc = fig["call"]
    rt = fig["routes"]
    bks = fig["books"]

    def cells(route, bs):
        return {NAME[b]: rt[route][b] for b in bs}

    def golden(bs):
        return {NAME[b]: bks[b]["rate"] for b in bs}

    def bands(bs):
        return {NAME[b]: bks[b]["band"] for b in bs}
    s1, s2, s3 = ("east", "north"), ("trade", "agri"), ("green", "online")
    panel = {"performing loans": fig["panel"]["performing loans"],
             "performing balance NZD m": round(fig["panel"]["performing balance NZD m"], 1)}
    res = [
        {"id": "R1", "name": "the loans performing at 31 December 2026 and their balance, rebuilt from the ledger and "
                             "the register", "graded_as": "Step-by-Step only", "figure": "performing book", "depends": [],
         "independent": "", "golden": panel,
         "passes": {"quick": {"value": None, "grade": "partly",
                              "why": "the quick pass reads the December 2026 rows but counts loans in arrears as "
                                     "defaulted and leaves moved loans under their old numbers"},
                    "careful": dict(panel), "thorough": dict(panel)}},
        {"id": "R2", "name": "the 2027 default rate of the two district books", "graded_as": "Step 1 result",
         "step": "step1", "figure": "district books", "depends": ["R1"], "independent": "", "golden": golden(s1),
         "bands": bands(s1),
         "passes": {"quick": cells("the book's own 2026 rate", s1),
                    "careful": cells("flood as a level shift over all its months", s1),
                    "thorough": golden(s1)}, "precedent": ["L99", "L61"]},
        {"id": "R3", "name": "the 2027 default rate of the two business books", "graded_as": "Step 2 result",
         "step": "step2", "figure": "business books", "depends": ["R1"], "independent": "", "golden": golden(s2),
         "bands": bands(s2),
         "passes": {"quick": cells("the book's own 2026 rate", s2),
                    "careful": cells("one sensitivity to the dollar per book", s2),
                    "thorough": golden(s2)}, "precedent": ["L85", "L75"]},
        {"id": "R4", "name": "the 2027 default rate of the two young books", "graded_as": "Step 3 result",
         "step": "step3", "figure": "young books", "depends": ["R1"], "independent": "", "golden": golden(s3),
         "bands": bands(s3),
         "passes": {"quick": cells("the book's own 2026 rate", s3),
                    "careful": cells("one pooled hazard, 2026 held", s3), "thorough": golden(s3)},
         "precedent": ["L58", "L107"]},
        {"id": "R5", "name": "the importer-over-exporter check after the 2021 fall in the dollar",
         "graded_as": "Step-by-Step only", "figure": "importer check", "depends": ["R1", "R3"], "independent": "",
         "golden": {"observed": round(fig["step 2"]["importer over exporter 2022 observed"], 3),
                    "golden fit": round(fig["step 2"]["importer over exporter 2022 golden fit"], 3)},
         "passes": {"quick": None, "careful": None,
                    "thorough": {"observed": round(fig["step 2"]["importer over exporter 2022 observed"], 3),
                                 "golden fit": round(fig["step 2"]["importer over exporter 2022 golden fit"], 3)}},
         "precedent": ["L93", "L37"]},
        {"id": "R6", "name": "the books that move to lifetime measurement", "graded_as": "Recommendation",
         "figure": "call", "depends": ["R2", "R3", "R4"], "independent": "", "golden": gc,
         "passes": {"quick": {"value": fig["route calls"]["the book's own 2026 rate"], "grade": "missed",
                              "why": "the recommendation item grades the set whole; each book's own 2026 rate "
                                     "against its line gives a different set"},
                    "careful": {"value": fig["route calls"]["both hard steps lost"], "grade": "missed",
                                "why": "the recommendation item grades the set whole; with both hard steps short the "
                                       "set differs from the golden's"},
                    "thorough": gc}, "precedent": ["L63", "L76"]},
    ]
    lines = Cc["lines"]
    gold = Cc["gold"]
    fam_rows = []
    for nm, forms, bs in (("step 1", Cc["f1"], s1), ("step 2", Cc["f2"], s2), ("step 3", Cc["f3"], s3)):
        for k, v in forms.items():
            r = dict(gold)
            r.update({b: v[b] for b in bs})
            fam_rows.append({"name": "%s %s" % (nm, k), "answer": names(call_of(r, lines))})
    shortcuts = [{"name": k, "answer": v} for k, v in fig["route calls"].items() if k != "golden" and v != gc]
    pert = [{"input": "early payout left out", "answer": names(call_of(o["no_payout"], lines))},
            {"input": "early payout doubled", "answer": names(call_of(o["payout_x2"], lines))}]
    rc = fig["route calls"]
    E = {
        "rubric": "v6",
        "steps": {"step1": {"title": "the 2027 default rate of the two district books", "hard": True, "share": 27.5},
                  "step2": {"title": "the 2027 default rate of the two business books", "hard": True, "share": 27.5},
                  "step3": {"title": "the 2027 default rate of the two young books", "hard": False, "share": 20.0}},
        "results": res,
        "hints": [{"sentence": Cc["spec"]["stumps"]["S1"]["said_out_loud"], "rescues": ["R2"]},
                  {"sentence": Cc["spec"]["stumps"]["S2"]["said_out_loud"], "rescues": ["R3"]}],
        "factorial": {
            "golden_answer": gc,
            "reflex_route": {"answer": rc["both hard steps lost"]},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "step1",
                 "name": "the floods' excess read on the Northern flood's whole profile by months since the event and "
                         "scaled on the Eastern flood's months, not as a level shift", "precedent": ["L59", "L65"],
                 "dropped": {"answer": rc["step 1 lost"], "results_moved": ["R2"]},
                 "alone": {"answer": rc["step 2 lost"], "results_rescued": ["R2"]}},
                {"id": "S2", "kind": "stump", "step": "step2",
                 "name": "the dollar's effect read through each borrower's own net foreign-currency share, not one "
                         "sensitivity per book", "precedent": ["L85", "L75"],
                 "dropped": {"answer": rc["step 2 lost"], "results_moved": ["R3"]},
                 "alone": {"answer": rc["step 1 lost"], "results_rescued": ["R3"]}},
                {"id": "J3", "kind": "reflex", "step": "step3",
                 "name": "the ledger's two date forms and status vocabularies, the re-run rows and the moved loan "
                         "numbers reconciled, the books joined from the register", "precedent": ["R01"]}]},
        "forcing": {"kind": "set", "golden_answer": gc, "golden_family": fam_rows, "shortcuts": shortcuts,
                    "perturbations": pert},
        "routes": [{"name": "the golden", "answer": gc, "golden": True}] + shortcuts,
        "core_prices": fig["v6 prices"],
    }
    return E


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return [jsonable(v) for v in x.tolist()]
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return x


def main(tgt=reader.TGT):
    R = reader.read(tgt)
    o = compute(R)
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "task34_core_on_pack.txt"), "w") as f:
        f.write(o["core_out"])
    assert o["core_exit"] == 0, "core.py's verdict fails on the cut pack: see .cache/task34_core_on_pack.txt"
    fig = jsonable(figures(o))
    E = jsonable(effort(o, fig))
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
        f.write("\n")
    return fig


if __name__ == "__main__":
    fig = main()
    print("call:", fig["call"])
    for b, v in fig["books"].items():
        print("%-18s %6.3f  band %6.3f to %6.3f  line %6.3f  %s" % (v["name"], v["rate"], v["band"][0], v["band"][1],
                                                                  v["line"], "moves" if v["moves"] else "stays"))
    print("v6 prices", fig["v6 prices"])
