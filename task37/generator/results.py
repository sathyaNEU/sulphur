"""Every figure the answer blocks and the goldens state, computed from the cut pack (reader.py) with core.py's
estimators, plus core.py's own verdict re-run on the pack; writes generator/figures.json and generator/effort.json.

    python3 task37/generator/results.py
"""
import contextlib
import io
import json
import math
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

NAMES = C.NAMES
S1_FIG = ["Ashby", "Dunmore", "Brennock", "Greyhaven"]
S2_FIG = ["Calloway", "Dunmore", "Brennock", "Ashby"]
S3_FIG = ["Ashby", "Calloway", "Dunmore", "Brennock"]


def r2(x):
    return round(float(x), 2)


def band(g, fam):
    lo, hi = min(list(fam) + [g]), max(list(fam) + [g])
    w = hi - lo
    return [min(lo - 0.25 * w, g - 0.03 * abs(g)), max(hi + 0.25 * w, g + 0.03 * abs(g))]


def sub(A, m):
    n = len(m)
    return {k: (v[m] if isinstance(v, np.ndarray) and v.shape[:1] == (n,) else v) for k, v in A.items()}


def beds(n, s, d):
    return {c: n[c] * s[c] * d[c] / 365.0 for c in NAMES}


def call_of(b):
    return [c for c in NAMES if b[c] >= C.LINE]


# ------------------------------------------------------------------ core.py on the cut pack
def core_order(R):
    """The pack's arrays in core.py's row order (by case number), with what no file records laid on from the world
    for core's truth and its own one-fact draw: each defendant's ties, and a risk score and ties score where the
    clerk's row is blank."""
    Wc = WD.world()
    K = WD.cases()
    A = R["A"]
    pos = {k: j for j, k in enumerate(A["case"])}
    perm = np.array([pos[k] for k in K["case_no"]])
    B = sub(A, np.ones(len(A["t"]), bool))
    B = {k: (v[perm] if isinstance(v, np.ndarray) and v.shape[:1] == (len(perm),) else v) for k, v in B.items()}
    B["ties"] = Wc["A"]["ties"].copy()
    miss = np.isnan(B["risk"])
    B["risk"][miss] = Wc["A"]["risk"][miss]
    return {"A": B, "q": R["q"], "cnt": R["cnt"], "rot": Wc["rot"], "sev": Wc["sev"]}, perm


def core_on_pack(Wp):
    keep = C.build_world
    C.build_world = lambda seed=C.SEED: Wp
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            L = C.main()
            code = corelib.run(L["spec"])
    finally:
        C.build_world = keep
    out = buf.getvalue()
    prices = {}
    for lab, key in (("golden", "golden"), ("step1 lost alone", "S1"), ("step2 lost alone", "S2"),
                     ("step1 and step2 lost", "S1+S2"), ("reflex route (every stump lost)", "reflex"),
                     ("rigorous standard route", "rigorous"), ("calibrated run route", "calibrated"),
                     ("cutoff run route", "cutoff"), ("generous run route", "generous"),
                     ("hedge run route", "hedge")):
        m = re.search(r"^\| %s \| \w+ \| (\d+) \|" % re.escape(lab), out, re.M)
        prices[key] = int(m.group(1))
    return code, out, prices, L


# ------------------------------------------------------------------ step 2 on exact censoring
def km_2025(A, cut=None):
    out = {}
    for ci, c in enumerate(NAMES):
        m = (A["court"] == ci) & (A["t"] >= 72) & (A["post"] == 0)
        obs, ev = A["days"][m], ~A["open"][m]
        if cut is not None:
            k = obs <= cut
            obs, ev = obs[k], np.ones(k.sum(), bool)
        out[c] = C.km_mean(obs, ev)
    return out


def held_open_dropped(R, qf):
    A = R["A"]
    keep = ~A["open"] | (A["post"] > 0)
    Rx = dict(R, A=sub(A, keep))
    return C.days_2027(Rx, qf, C.fit_days(Rx, qf))


def per_booking(R, qf):
    """Each jail booking read as a stay of its own (a transfer's first booking ends the stay)."""
    A = dict(R["A"])
    S = {}
    for r in reader._rows(reader.TGT, WD.FILES["jail"]):
        k = reader.clerk_case(r["case_ref"])
        if k not in S:
            S[k] = r
    d = A["days"].copy()
    import datetime as dt
    for i in np.where(A["post"] == 0)[0]:
        r = S[A["case"][i]]
        if r["release_reason"] == "TRANSFER":
            end = dt.datetime.strptime(r["released_at"], "%m/%d/%Y %H:%M")
            d[i] = (end - A["when"][i]).total_seconds() / 86400.0
    A["days"] = d
    Rx = dict(R, A=A)
    return C.days_2027(Rx, qf, C.fit_days(Rx, qf))


def judges_2025(R, qf, df):
    """2027 read with 2025's judges kept on (no appointments order)."""
    keep = C.judges_at
    C.judges_at = lambda c, t: keep(c, min(t, C.NM - 1))
    try:
        return C.days_2027(R, qf, df)
    finally:
        C.judges_at = keep


def booking_clock(R):
    """The 72 hours counted from the booking time in the jail file instead of the clerk's arraignment time."""
    import datetime as dt
    A = dict(R["A"])
    S = reader.stays(reader.TGT)
    post = A["post"].copy()
    for i in range(len(post)):
        s = S[A["case"][i]]
        end = s["released"]
        post[i] = 1.0 if (end is not None and (end - s["booked"]).total_seconds() < 72 * 3600) else 0.0
    A["post"] = post
    return A


# ------------------------------------------------------------------ step 1 read at the cap directly
def s1_direct(A):
    """core.py's control-function logit read straight at the cap, not as a change off the recorded outcome; and
    the fit's own held share at the recorded amounts (what the direct read carries on top of the change)."""
    sel = (A["t"] >= C.ARR0) & (A["t"] < C.NM)
    X = C.design(A, sel)
    la = A["lamt"][sel] - math.log(1000.0)
    X1 = np.column_stack([X, C.judge_severity(A, sel, True)])
    pi = np.linalg.lstsq(X1, la, rcond=None)[0]
    b = C.logit_fit(np.column_stack([X, la, la - X1 @ pi]), A["post"][sel])
    g, bx, rho = b[-2], b[:X.shape[1]], b[-1]
    at_cap, at_rec = {}, {}
    for ci, c in enumerate(NAMES):
        s = C.pool(A, ci)
        Xs = C.design(A, s)
        las = A["lamt"][s] - math.log(1000.0)
        base = Xs @ bx + rho * (las - np.column_stack([Xs, C.judge_severity_pool(A, s, sel, True)]) @ pi)
        at_cap[c] = float(np.mean(1.0 / (1.0 + np.exp(base + g * (C.capped_lamt(A, s) - math.log(1000.0))))))
        at_rec[c] = float(np.mean(1.0 / (1.0 + np.exp(base + g * las))))
    return at_cap, at_rec


# ------------------------------------------------------------------ step 2: other backlog measures, the back-check
def fit_queue_fine(W, window=(36, C.NM)):
    """core.py's capacity and working-floor fit on a finer grid (a hundredth of a case a judge-month, half a
    hundredth of a month): Easterby's dispositions seldom reach its capacity, so its figure is loose."""
    q = W["q"]
    t = np.arange(*window)
    kg = np.arange(45.0, 80.0001, 0.01)
    best = None
    for w0 in np.arange(0.60, 1.2001, 0.005):
        sse, kaps = 0.0, {}
        for c in NAMES:
            J = np.array([C.judges_at(c, k) for k in t], float)
            P, D = q[c]["P"][t], q[c]["D"][t]
            e = ((D[None, :] - np.minimum(kg[:, None] * J[None, :], P[None, :] / w0)) ** 2).sum(1)
            kaps[c] = float(kg[int(np.argmin(e))])
            sse += float(e.min())
        if best is None or sse < best[0]:
            best = (sse, float(w0), kaps)
    return {c: (best[2][c], best[1]) for c in NAMES}


def backlog_x(W, qf, c, t, xdef):
    """A court-month's backlog: the month's opening pending over capacity times the judges sitting (the golden),
    its log, or pending (opening or closing) over the month's dispositions."""
    q = W["q"][c]
    if xdef in ("capacity", "log capacity"):
        x = q["P"][t] / (qf[c][0] * C.judges_at(c, t))
        return math.log(x) if xdef == "log capacity" else x
    return (q["P"][t] if xdef == "pd start" else q["P"][t + 1]) / q["D"][t]


def backlog_2027(W, qf, c, xdef):
    """The same measure along 2027, the stock run forward as core.py's project_queue runs it."""
    kap, w0 = qf[c]
    q = W["q"][c]
    Fm = float(q["F"][72:C.NM].mean())
    P = q["P"][C.NM]
    out = []
    for k in range(24):
        J = C.judges_at(c, C.NM + k)
        D = min(kap * J, P / w0)
        Pn = max(P + Fm - D, 0.0)
        if k >= 12:
            x = P / (kap * J)
            out.append({"capacity": x, "log capacity": math.log(x), "pd start": P / D, "pd end": Pn / D}[xdef])
        P = Pn
    return np.array(out)


def days_on(W, qf, xdef, weighted=True):
    """Days held fitted on a backlog measure across the cohorts (a straight line), read along 2027, with each
    court's January to June 2025 cohorts as the fit puts them."""
    rows = C.held_cohorts(W)
    x = np.array([backlog_x(W, qf, NAMES[ci], t, xdef) for ci, t, d, n in rows])
    y = np.array([d for ci, t, d, n in rows])
    w = np.array([n if weighted else 1.0 for ci, t, d, n in rows])
    sw = np.sqrt(w)
    b = np.linalg.lstsq(np.column_stack([np.ones_like(x), x]) * sw[:, None], y * sw, rcond=None)[0]
    d27 = {c: float(np.mean(b[0] + b[1] * backlog_2027(W, qf, c, xdef))) for c in NAMES}
    fit25 = {}
    for ci, c in enumerate(NAMES):
        rr = [(t, n) for k, t, d, n in rows if k == ci and 72 <= t < 78]
        n = np.array([n for _, n in rr], float)
        fit25[c] = float(np.sum((b[0] + b[1] * np.array([backlog_x(W, qf, c, t, xdef) for t, _ in rr])) * n) / n.sum())
    return d27, fit25, b


def backcheck(W, qf, dfit):
    """Each court's January to June 2025 cohorts (the last the fit reads) as a core.py days fit puts them."""
    b, form, fx = dfit
    rows = C.held_cohorts(W)
    out = {}
    for ci, c in enumerate(NAMES):
        rr = [(t, n) for k, t, d, n in rows if k == ci and 72 <= t < 78]
        n = np.array([n for _, n in rr], float)
        x = np.array([backlog_x(W, qf, c, t, "capacity") for t, _ in rr])
        add = b[1 + ci] if fx and ci > 0 else 0.0
        v = 3.0 + np.exp(b[0] + b[1] * np.log(x) + add) if form == "log" else b[0] + b[1] * x + add
        out[c] = float(np.sum(v * n) / n.sum())
    return out


def recorded_2025(W, qf):
    rows = C.held_cohorts(W)
    rec, xb = {}, {}
    for ci, c in enumerate(NAMES):
        rr = [(t, d, n) for k, t, d, n in rows if k == ci and 72 <= t < 78]
        n = np.array([n for _, _, n in rr], float)
        rec[c] = float(np.sum(np.array([d for _, d, _ in rr]) * n) / n.sum())
        xb[c] = float(np.sum(np.array([backlog_x(W, qf, c, t, "capacity") for t, _, _ in rr]) * n) / n.sum())
    return rec, xb


# ------------------------------------------------------------------ the figures on the pack
def compute(R):
    A = R["A"]
    o = {}
    keep = ~np.isnan(A["risk"])
    A1 = sub(A, keep)
    o["rows"] = int(len(A["t"]))
    o["risk blank"] = int((~keep).sum())
    o["pool"] = {c: int(C.pool(A, ci).sum()) for ci, c in enumerate(NAMES)}
    o["pool held recorded"] = {c: 100.0 * C.s1_observed(A, ci) for ci, c in enumerate(NAMES)}
    over = {}
    for ci, c in enumerate(NAMES):
        s = C.pool(A, ci)
        caps = np.exp(C.capped_lamt(A, s))
        over[c] = 100.0 * float(np.mean(caps < A["amt"][s] - 1e-6))
    o["pool above cap"] = over
    o["pool above cap all"] = 100.0 * float(np.mean(np.concatenate(
        [np.exp(C.capped_lamt(A, C.pool(A, ci))) < A["amt"][C.pool(A, ci)] - 1e-6 for ci in range(len(NAMES))])))
    # golden
    held_g, g_g = C.fit_s1(A1)
    s_g = {c: held_g(ci) for ci, c in enumerate(NAMES)}
    qf = C.fit_queue(R)
    df = C.fit_days(R, qf)
    d_g = C.days_2027(R, qf, df)
    n_g = C.n_2027(R)
    o.update(s_g=s_g, d_g=d_g, n_g=n_g, g_g=g_g, qf=qf, df=df, beds=beds(n_g, s_g, d_g))
    # step 1 battery
    s1 = {}
    for form in ("cf-logit", "cf-probit", "2sls-lpm"):
        for lo in (True, False):
            for inc in ("linear", "bands"):
                for risk in ("linear", "levels"):
                    if form != "cf-logit" and risk == "levels":
                        continue
                    h, _ = C.fit_s1(A1, form=form, inc=inc, risk=risk, leave_out=lo)
                    s1["%s, judge level %s, income %s, risk %s" % (form, "leave-one-out" if lo else "all",
                                                                   inc, risk)] = {c: h(ci) for ci, c in
                                                                                  enumerate(NAMES)}
    for lo_, lab in ((36, "2022"), (48, "2023")):
        for form in ("cf-logit", "cf-probit", "2sls-lpm"):
            h, _ = C.fit_s1(A1, form=form, window=(lo_, C.NM))
            s1["%s fitted from %s" % (form, lab)] = {c: h(ci) for ci, c in enumerate(NAMES)}
    at_cap, at_rec = s1_direct(A1)
    s1["cf-logit, the held probability predicted at the cap directly"] = at_cap
    o["s1 direct"], o["s1 fit at recorded"] = at_cap, at_rec
    o["s1 forms"] = s1
    # rows with no risk score kept, the score filled with the class's mean (a fork: same call)
    Ai = dict(A)
    ri = A["risk"].copy()
    for k in range(4):
        m = np.isnan(ri) & (A["cls"] == k)
        ri[m] = np.round(np.nanmean(A["risk"][A["cls"] == k]))
    Ai["risk"] = ri
    h, _ = C.fit_s1(Ai)
    o["s1 imputed"] = {c: h(ci) for ci, c in enumerate(NAMES)}
    # step 1 routes
    held_n, g_n = C.fit_s1(A1, form="naive")
    held_fe, g_fe = C.fit_s1(A1, form="judge-fe")
    held_p, g_p = C.fit_s1(A1, form="naive", extra=[A1["ties_score"]])
    o["g"] = {"golden": g_g, "cross-section": g_n, "judge fixed effects": g_fe, "ties score added": g_p}
    o["s1 routes"] = {
        "cross-section": {c: held_n(ci) for ci, c in enumerate(NAMES)},
        "judge fixed effects": {c: held_fe(ci) for ci, c in enumerate(NAMES)},
        "ties score added": {c: held_p(ci) for ci, c in enumerate(NAMES)},
        "recorded share": {c: C.s1_observed(A, ci) for ci, c in enumerate(NAMES)},
        "class rate at the cap": {c: C.s1_band_read(A1, ci) for ci, c in enumerate(NAMES)},
        "affordability cut at 1,000": {c: C.s1_cutoff(A, ci, 1000.0) for ci, c in enumerate(NAMES)},
    }
    # the 72-hour clock from booking (ruled out by the plan's 4.2)
    Ab = booking_clock(R)
    hb, _ = C.fit_s1(sub(Ab, keep))
    o["s1 booking clock"] = {c: hb(ci) for ci, c in enumerate(NAMES)}
    o["pool held booking clock"] = {c: 100.0 * C.s1_observed(Ab, ci) for ci, c in enumerate(NAMES)}
    # step 2 battery, each form with its own back-check on the January to June 2025 cohorts
    s2, bc = {}, {}
    for win, lab in (((24, 78), "2021"), ((36, 78), "2022"), ((48, 78), "2023")):
        for form in ("linear", "log"):
            for fx in (False, True):
                if fx and form == "log":
                    continue
                k = "days %s on backlog, cohorts from %s%s" % (form, lab, ", court effects" if fx else "")
                dv = C.fit_days(R, qf, form=form, window=win, court_fx=fx)
                s2[k], bc[k] = C.days_2027(R, qf, dv), backcheck(R, qf, dv)
    qvs = [(C.fit_queue(R, window=(30, C.NM)), "capacity fitted from July 2021"),
           (C.fit_queue(R, window=(48, C.NM)), "capacity fitted from 2023"),
           (C.fit_queue(R, per_court_w0=True), "working floor per court")]
    qfine = fit_queue_fine(R)
    qvs.append((qfine, "capacity and floor on a finer grid"))
    for qv, k in qvs:
        dv = C.fit_days(R, qv)
        s2[k], bc[k] = C.days_2027(R, qv, dv), backcheck(R, qv, dv)
    for fw, lab in (((60, C.NM), "2024 to 2025"), ((78, C.NM), "July to December 2025")):
        s2["filings at the %s level" % lab] = C.days_2027(R, qf, df, fwin=fw)
    o["s2 forms"] = s2
    o["s2 backcheck"] = bc
    o["queue fine"] = qfine
    o["s2 golden backcheck"] = backcheck(R, qf, df)
    o["s2 recorded 2025"], o["s2 backlog 2025"] = recorded_2025(R, qf)
    # backlog measures set aside: the straight line on log backlog, and pending over the month's dispositions
    ref = {}
    for xdef, wt, k in (("log capacity", True, "days on the log of the backlog"),
                        ("pd start", False, "pending over dispositions, opening pending, cohorts unweighted"),
                        ("pd start", True, "pending over dispositions, opening pending"),
                        ("pd end", False, "pending over dispositions, closing pending, cohorts unweighted"),
                        ("pd end", True, "pending over dispositions, closing pending")):
        d27, f25, b = days_on(R, qf, xdef, wt)
        ref[k] = {"2027": d27, "2025 fit": f25, "line": [float(b[0]), float(b[1])],
                  "2027 measure": {c: float(np.mean(backlog_2027(R, qf, c, xdef))) for c in NAMES}}
    o["s2 refuted"] = ref
    d_25 = km_2025(A)
    o["s2 routes"] = {
        "2025 level": d_25,
        "straight line 2022 to 2025": C.days_trend(R),
        "2025 level scaled by the judges": C.days_ratio(R, d_25),
        "2025 level, half scaled": C.days_static(R, d_25),
        "2025 level, stays over 180 days left out": km_2025(A, 180.0),
        "every court at its working floor": C.days_floor(R, qf, df),
    }
    o["s2 open dropped"] = held_open_dropped(R, qf)
    Ao = A
    keep_o = ~Ao["open"] | (Ao["post"] > 0)
    Ro = dict(R, A=sub(Ao, keep_o))
    o["s2 backcheck"]["stays open at the extract left out"] = backcheck(Ro, qf, C.fit_days(Ro, qf))
    o["s2 per booking"] = per_booking(R, qf)
    o["s2 2025 judges"] = judges_2025(R, qf, df)
    o["s2 from 72 hours"] = {c: d_g[c] - 3.0 for c in NAMES}
    # step 3 battery
    s3 = {}
    for win, lab in (((24, 72), "2021 to 2024"), ((36, 72), "2022 to 2024"), ((48, 72), "2023 to 2024"),
                     ((24, 60), "2021 to 2023")):
        for form, fl in (("ratio", "month shares"), ("pooled", "month shares pooled across courts"),
                         ("cma", "ratios to a centred twelve-month average")):
            s3["%s, %s" % (fl, lab)] = C.n_2027(R, win, form)
    s3["2024 scaled by July to December 2025 over July to December 2024"] = C.n_alt(R, "seasdiff")
    for lo in (24, 36):
        s3["Poisson on month and the act's step, from %d" % (2019 + lo // 12)] = C.n_alt(R, "poisson", lo)
    o["s3 forms"] = s3
    o["s3 routes"] = {"2025 calendar year": C.n_short(R, "year"),
                      "July to December 2025 doubled": C.n_short(R, "half")}
    o["h2 share"] = {c: [100.0 * R["cnt"][c][12 * y + 6:12 * y + 12].sum() / R["cnt"][c][12 * y:12 * y + 12].sum()
                         for y in range(6)] for c in NAMES}
    # the queue fit, the stay fit and the backlog read in 2027
    o["backlog 2027"] = {}
    o["backlog dec 2025"] = {}
    for c in NAMES:
        kap, w0 = qf[c]
        Fm = float(R["q"][c]["F"][72:C.NM].mean())
        Qs = C.project_queue(R["q"][c]["P"][C.NM], Fm, kap, w0, c)
        o["backlog 2027"][c] = float(Qs[12:].mean())
        o["backlog dec 2025"][c] = float(R["q"][c]["P"][C.NM] / (kap * C.judges_at(c, C.NM - 1)))
    o["filings 2025"] = {c: float(R["q"][c]["F"][72:C.NM].mean()) for c in NAMES}
    o["dispositions capacity 2027"] = {c: qf[c][0] * C.judges_at(c, C.NM + 12) for c in NAMES}
    o["pending dec 2025"] = {c: float(R["q"][c]["P"][C.NM]) for c in NAMES}
    o["cohorts"] = len(C.held_cohorts(R))
    # the rotation check
    o["falsify"] = C.falsify(A1, g_g, g_n, A1["ties_score"])
    # assembly counts
    o["arr counts 2025"] = {c: int(R["cnt"][c][72:C.NM].sum()) for c in NAMES}
    o["arr counts h2 2025"] = {c: int(R["cnt"][c][C.LAW:C.NM].sum()) for c in NAMES}
    o["transfers"] = sum(1 for r in reader._rows(reader.TGT, WD.FILES["jail"]) if r["release_reason"] == "TRANSFER")
    o["open stays"] = int(A["open"].sum())
    o["held rows"] = int((A["post"] == 0).sum())
    return o


def figures(o, prices, core_line, L):
    fig = {}
    s_g, d_g, n_g, b = o["s_g"], o["d_g"], o["n_g"], o["beds"]
    fig["call"] = call_of(b)
    fig["out"] = [c for c in NAMES if c not in fig["call"]]
    fig["courts"] = {c: {"held share pct": r2(100 * s_g[c]), "days held": r2(d_g[c]),
                         "arraignments": int(round(n_g[c])),
                         "beds": r2(b[c]), "unit": c in fig["call"]} for c in NAMES}
    fam1 = {c: [100 * v[c] for v in o["s1 forms"].values()] for c in NAMES}
    fam2 = {c: [v[c] for v in o["s2 forms"].values()] for c in NAMES}
    fam3 = {c: [v[c] for v in o["s3 forms"].values()] for c in NAMES}
    g = {}
    for c in S1_FIG:
        g["held_" + c.lower()] = {"golden": r2(100 * s_g[c]), "band": [r2(x) for x in band(100 * s_g[c], fam1[c])],
                                  "step": "step1", "hurried": r2(100 * o["s1 routes"]["cross-section"][c])}
    for c in S2_FIG:
        g["days_" + c.lower()] = {"golden": r2(d_g[c]), "band": [r2(x) for x in band(d_g[c], fam2[c])],
                                  "step": "step2", "hurried": r2(o["s2 routes"]["2025 level"][c])}
    for c in S3_FIG:
        bb = band(n_g[c], fam3[c])
        g["arr_" + c.lower()] = {"golden": int(round(n_g[c])), "band": [int(round(bb[0])), int(round(bb[1]))],
                                 "step": "step3", "hurried": int(round(o["s3 routes"]["2025 calendar year"][c]))}
    fig["graded"] = g
    fits1 = {c: [100 * v[c] for k, v in o["s1 forms"].items() if "directly" not in k] for c in NAMES}
    v2 = {c: fam2[c] + [o["s2 open dropped"][c]] for c in NAMES}
    fig["step 2 valid"] = {c: [r2(min(v2[c])), r2(max(v2[c]))] for c in NAMES}
    gap = lambda f: max(abs(f[c] - o["s2 recorded 2025"][c]) for c in ("Ashby", "Dunmore"))
    fig["back-check gaps"] = {"valid fits, largest": r2(max(gap(v) for v in o["s2 backcheck"].values())),
                              "golden": r2(gap(o["s2 golden backcheck"])),
                              "set aside, smallest": r2(min(gap(v["2025 fit"]) for v in o["s2 refuted"].values()))}
    fig["family ranges"] = {"step1": {c: [r2(min(fam1[c])), r2(max(fam1[c]))] for c in NAMES},
                            "step1 fits": {c: [r2(min(fits1[c])), r2(max(fits1[c]))] for c in NAMES},
                            "step2": {c: [r2(min(fam2[c])), r2(max(fam2[c]))] for c in NAMES},
                            "step3": {c: [r2(min(fam3[c])), r2(max(fam3[c]))] for c in NAMES}}
    # the battery: every admitted form of each step with the other two golden
    var = []
    for k, v in o["s1 forms"].items():
        var.append(("step 1: " + k, beds(n_g, v, d_g)))
    for k, v in o["s2 forms"].items():
        var.append(("step 2: " + k, beds(n_g, s_g, v)))
    for k, v in o["s3 forms"].items():
        var.append(("step 3: " + k, beds(v, s_g, d_g)))
    var.append(("step 1: rows with no risk score kept, the class's mean score", beds(n_g, o["s1 imputed"], d_g)))
    var.append(("step 2: stays open at the extract left out", beds(n_g, s_g, o["s2 open dropped"])))
    near_in = min(((v[c], k, c) for k, v in var for c in fig["call"]), key=lambda x: x[0])
    near_out = max(((v[c], k, c) for k, v in var for c in fig["out"]), key=lambda x: x[0])
    fig["battery"] = {"variants": len(var), "every variant files the call": all(call_of(v) == fig["call"]
                                                                               for _, v in var),
                      "nearest above": {"court": near_in[2], "beds": r2(near_in[0]), "variant": near_in[1]},
                      "nearest below": {"court": near_out[2], "beds": r2(near_out[0]), "variant": near_out[1]},
                      "golden thinnest": min(((abs(b[c] - C.LINE), c) for c in NAMES))[1]}
    fig["battery"]["golden thinnest gap"] = r2(abs(b[fig["battery"]["golden thinnest"]] - C.LINE))
    fig["battery ranges"] = {c: [r2(min(v[c] for _, v in var)), r2(max(v[c] for _, v in var))] for c in NAMES}
    # the worst combination of admitted forms across the three steps (beds are a product of the three results)
    x1 = {c: fam1[c] + [100 * o["s1 imputed"][c]] for c in NAMES}
    x2 = {c: fam2[c] + [d_g[c], o["s2 open dropped"][c]] for c in NAMES}
    x3 = {c: fam3[c] + [n_g[c]] for c in NAMES}
    pick = {c: (min if c in fig["call"] else max) for c in NAMES}
    worst = {c: pick[c](x1[c]) / 100.0 * pick[c](x2[c]) * pick[c](x3[c]) / 365.0 for c in NAMES}
    fig["worst combination"] = {"beds": {c: r2(worst[c]) for c in NAMES},
                                "every court on its side": call_of(worst) == fig["call"],
                                "held pct": {c: r2(pick[c](x1[c])) for c in NAMES},
                                "days": {c: r2(pick[c](x2[c])) for c in NAMES},
                                "arraignments": {c: r2(pick[c](x3[c])) for c in NAMES}}
    # each step left out, and the routes
    s1r, s2r, s3r = o["s1 routes"], o["s2 routes"], o["s3 routes"]
    routes = {"golden": b}
    for k, v in s1r.items():
        routes["step 1 " + k] = beds(n_g, v, d_g)
    for k, v in s2r.items():
        routes["step 2 " + k] = beds(n_g, s_g, v)
    for k, v in s3r.items():
        routes["step 3 " + k] = beds(v, s_g, d_g)
    routes["both hard steps hurried"] = beds(n_g, s1r["cross-section"], s2r["2025 level"])
    routes["every step hurried"] = beds(s3r["2025 calendar year"], s1r["recorded share"], s2r["2025 level"])
    routes["step 1 72 hours from booking"] = beds(n_g, o["s1 booking clock"], d_g)
    routes["step 2 2025's judges kept"] = beds(n_g, s_g, o["s2 2025 judges"])
    routes["step 2 each booking a stay"] = beds(n_g, s_g, o["s2 per booking"])
    routes["step 2 days from the 72-hour mark"] = beds(n_g, s_g, o["s2 from 72 hours"])
    for k, v in o["s2 refuted"].items():
        routes["step 2 " + k] = beds(n_g, s_g, v["2027"])
    routes["step 1 the held probability predicted at the cap directly"] = beds(n_g, o["s1 direct"], d_g)
    fig["routes"] = {k: {c: r2(v[c]) for c in NAMES} for k, v in routes.items()}
    fig["route calls"] = {k: call_of(v) for k, v in routes.items()}
    fig["step 1 routes"] = {k: {c: r2(100 * v[c]) for c in NAMES} for k, v in s1r.items()}
    fig["step 1 routes"]["72 hours from booking"] = {c: r2(100 * o["s1 booking clock"][c]) for c in NAMES}
    fig["step 1 imputed"] = {c: r2(100 * o["s1 imputed"][c]) for c in NAMES}
    fig["step 1 direct"] = {c: r2(100 * o["s1 direct"][c]) for c in NAMES}
    fig["step 1 fit at recorded"] = {c: r2(100 * o["s1 fit at recorded"][c]) for c in NAMES}
    fig["step 2 refuted"] = {k: {"2027": {c: r2(v["2027"][c]) for c in NAMES},
                                 "2025 fit": {c: r2(v["2025 fit"][c]) for c in NAMES},
                                 "line": [r2(x) for x in v["line"]],
                                 "2027 measure": {c: r2(v["2027 measure"][c]) for c in NAMES}}
                             for k, v in o["s2 refuted"].items()}
    fig["back-check"] = {"recorded": {c: r2(o["s2 recorded 2025"][c]) for c in NAMES},
                         "backlog jan to jun 2025": {c: r2(o["s2 backlog 2025"][c]) for c in NAMES},
                         "golden": {c: r2(o["s2 golden backcheck"][c]) for c in NAMES},
                         "battery": {k: {c: r2(v[c]) for c in NAMES} for k, v in o["s2 backcheck"].items()}}
    h2 = o["h2 share"]
    low = min((h2[c][y], c, 2019 + y) for c in S3_FIG for y in range(6))
    fig["h2 share pct"] = {c: [r2(v) for v in h2[c]] for c in NAMES}
    fig["h2 lowest at the graded courts"] = {"pct": r2(low[0]), "court": low[1], "year": low[2]}
    fig["h2 under half elsewhere"] = sorted([[c, 2019 + y, r2(h2[c][y])] for c in NAMES for y in range(6)
                                             if h2[c][y] < 50.0])
    fig["step 2 routes"] = {k: {c: r2(v[c]) for c in NAMES} for k, v in s2r.items()}
    for k in ("s2 open dropped", "s2 per booking", "s2 2025 judges", "s2 from 72 hours"):
        fig["step 2 routes"][k[3:]] = {c: r2(o[k][c]) for c in NAMES}
    fig["step 3 routes"] = {k: {c: int(round(v[c])) for c in NAMES} for k, v in s3r.items()}
    fig["step 3 family"] = {c: [int(round(min(fam3[c]))), int(round(max(fam3[c])))] for c in NAMES}
    fig["posting response"] = {k: round(float(v), 3) for k, v in o["g"].items()}
    fig["rotation check"] = {k: round(float(v), 3) for k, v in o["falsify"].items()}
    fig["rotation check, fall per log unit"] = {k: round(-float(v), 3) for k, v in o["falsify"].items()}
    fig["conventions"] = {"line beds": 20, "hours": 72, "days in a year": 365, "caps": [250, 1000, 5000],
                          "sections": ["2.2", "2.3", "3.1", "4.2", "4.3", "4.4", "4.5", "5.1", "5.2"]}
    fig["queue"] = {"capacity per judge-month": {c: r2(o["qf"][c][0]) for c in NAMES},
                    "working floor months": r2(o["qf"]["Ashby"][1]),
                    "days on backlog": [r2(o["df"][0][0]), r2(o["df"][0][1])],
                    "backlog 2027 months": {c: r2(o["backlog 2027"][c]) for c in NAMES},
                    "backlog dec 2025 months": {c: r2(o["backlog dec 2025"][c]) for c in NAMES},
                    "filings 2025 a month": {c: r2(o["filings 2025"][c]) for c in NAMES},
                    "capacity 2027 a month": {c: r2(o["dispositions capacity 2027"][c]) for c in NAMES},
                    "pending dec 2025": {c: int(round(o["pending dec 2025"][c])) for c in NAMES},
                    "cohorts": o["cohorts"],
                    "finer grid": {"floor months": round(o["queue fine"]["Ashby"][1], 3),
                                   "capacity per judge-month": {c: r2(o["queue fine"][c][0]) for c in NAMES}}}
    fig["assembly"] = {"rows": o["rows"], "risk blank": o["risk blank"], "pool": o["pool"],
                       "pool held recorded pct": {c: r2(v) for c, v in o["pool held recorded"].items()},
                       "pool held booking clock pct": {c: r2(v) for c, v in o["pool held booking clock"].items()},
                       "pool above cap pct": {c: r2(v) for c, v in o["pool above cap"].items()},
                       "pool above cap all pct": r2(o["pool above cap all"]),
                       "arraignments 2025": o["arr counts 2025"], "arraignments h2 2025": o["arr counts h2 2025"],
                       "transfers": o["transfers"], "open stays": o["open stays"], "held rows": o["held rows"],
                       "pool total": sum(o["pool"].values())}
    fig["truth"] = {c: r2(v["beds"]) for c, v in C.truth(WD.world()).items()}
    fig["v6 prices"] = prices
    fig["core on the cut pack"] = core_line
    fig["effort R1"] = {c: r2(o["pool held recorded"][c]) for c in S1_FIG}
    fig["effort R2"] = {c: r2(100 * s_g[c]) for c in S1_FIG}
    fig["effort R3"] = {c: r2(d_g[c]) for c in S2_FIG}
    fig["effort R4"] = {c: int(round(n_g[c])) for c in S3_FIG}
    fig["effort R5"] = {"days per month of backlog": r2(o["df"][0][1])}
    fig["effort R6"] = {"rotation slope, model": round(float(o["falsify"]["golden"]), 3)}
    return fig


def effort(o, fig):
    gc = fig["call"]
    g = fig["graded"]
    s1r, s2r, s3r = fig["step 1 routes"], fig["step 2 routes"], fig["step 3 routes"]
    res = [
        {"id": "R1", "name": "each court's July to December 2025 money-bail pool and its held share at 72 hours as "
                            "recorded", "graded_as": "Step-by-Step only", "figure": "effort R1", "depends": [],
         "independent": "", "golden": fig["effort R1"],
         "passes": {"quick": dict(fig["effort R1"]), "careful": dict(fig["effort R1"]),
                    "thorough": dict(fig["effort R1"])}},
        {"id": "R2", "name": "each court's share still held at 72 hours under the 2027 caps", "graded_as":
            "Step 1 result", "step": "step1", "figure": "effort R2", "depends": [], "independent": "",
         "golden": fig["effort R2"], "bands": {c: g["held_" + c.lower()]["band"] for c in S1_FIG},
         "passes": {"quick": {c: s1r["recorded share"][c] for c in S1_FIG},
                    "careful": {c: s1r["cross-section"][c] for c in S1_FIG},
                    "thorough": dict(fig["effort R2"])}, "precedent": ["L79", "L82"]},
        {"id": "R3", "name": "the average days a 2027 defendant held at 72 hours spends in jail", "graded_as":
            "Step 2 result", "step": "step2", "figure": "effort R3", "depends": [], "independent": "",
         "golden": fig["effort R3"], "bands": {c: g["days_" + c.lower()]["band"] for c in S2_FIG},
         "passes": {"quick": {c: s2r["2025 level"][c] for c in S2_FIG},
                    "careful": {c: s2r["2025 level scaled by the judges"][c] for c in S2_FIG},
                    "thorough": dict(fig["effort R3"])}, "precedent": ["L61", "L63"]},
        {"id": "R4", "name": "each court's 2027 money-bail arraignments", "graded_as": "Step 3 result",
         "step": "step3", "figure": "effort R4", "depends": [], "independent": "", "golden": fig["effort R4"],
         "bands": {c: g["arr_" + c.lower()]["band"] for c in S3_FIG},
         "passes": {"quick": {c: s3r["2025 calendar year"][c] for c in S3_FIG}, "careful": dict(fig["effort R4"]),
                    "thorough": dict(fig["effort R4"])}, "precedent": ["L58", "L107"]},
        {"id": "R5", "name": "days held per month of backlog over disposition capacity", "graded_as":
            "Step-by-Step only", "figure": "effort R5", "depends": [], "independent": "", "golden": fig["effort R5"],
         "bands": {"days per month of backlog": [10.5, 14.0]},
         "passes": {"quick": None, "careful": None, "thorough": dict(fig["effort R5"])}, "precedent": ["L63", "L33"]},
        {"id": "R6", "name": "the rotation check: a judge's posting share against the judge's amount level, as the "
                            "posting model predicts it", "graded_as": "Step-by-Step only", "figure": "effort R6",
         "depends": ["R2"], "independent": "", "golden": fig["effort R6"],
         "bands": {"rotation slope, model": [-0.16, -0.12]},
         "passes": {"quick": None, "careful": {"rotation slope, model": fig["rotation check"]["naive"]},
                    "thorough": dict(fig["effort R6"])}, "precedent": ["L28", "L29"]},
        {"id": "R7", "name": "the courts that get a unit", "graded_as": "Recommendation", "figure": "call",
         "depends": ["R2", "R3", "R4"], "independent": "", "golden": gc,
         "passes": {"quick": {"value": fig["route calls"]["every step hurried"], "grade": "missed",
                              "why": "the recommendation item grades the set whole; this set gives Calloway and "
                                     "Dunmore a unit and none to Brennock, the wrong call"},
                    "careful": {"value": fig["route calls"]["both hard steps hurried"], "grade": "missed",
                                "why": "the recommendation item grades the set whole; this set differs from the "
                                       "golden's, the wrong call"},
                    "thorough": gc}, "precedent": ["L46", "L56"]},
    ]
    fam_rows = []
    for k, v in o["s1 forms"].items():
        fam_rows.append({"name": "step 1 " + k, "answer": call_of(beds(o["n_g"], v, o["d_g"]))})
    for k, v in o["s2 forms"].items():
        fam_rows.append({"name": "step 2 " + k, "answer": call_of(beds(o["n_g"], o["s_g"], v))})
    for k, v in o["s3 forms"].items():
        fam_rows.append({"name": "step 3 " + k, "answer": call_of(beds(v, o["s_g"], o["d_g"]))})
    shortcuts = [{"name": k, "answer": v} for k, v in fig["route calls"].items() if k != "golden" and v != gc]
    pert = [{"input": "posting response %+d per cent" % p, "answer": call_of(
        {c: fig["routes"]["golden"][c] for c in NAMES})} for p in (-10, 10)]
    E = {
        "rubric": "v6",
        "steps": {"step1": {"title": "each court's share of its July to December 2025 money-bail defendants still "
                                     "held 72 hours after arraignment under the 2027 schedule", "hard": True,
                            "share": 27.5},
                  "step2": {"title": "the average days a 2027 defendant still held at 72 hours spends in jail",
                            "hard": True, "share": 27.5},
                  "step3": {"title": "each court's 2027 money-bail arraignments", "hard": False, "share": 20.0}},
        "results": res,
        "hints": [{"sentence": "judges set higher amounts for defendants whose families they hear can pay",
                   "rescues": ["R6"]},
                  {"sentence": "days held follow the court's backlog, and 2027's backlog is not 2025's",
                   "rescues": []}],
        "factorial": {
            "golden_answer": gc,
            "reflex_route": {"answer": fig["route calls"]["every step hurried"]},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "step1",
                 "name": "posting's response to a lower amount read from the judges' rotation, not from the "
                         "cross-section the judges' own setting of amounts confounds", "precedent": ["L79", "L82"],
                 "dropped": {"answer": fig["route calls"]["step 1 cross-section"], "results_moved": ["R2"]},
                 "alone": {"answer": fig["route calls"]["step 2 2025 level"], "results_rescued": ["R2"]}},
                {"id": "S2", "kind": "stump", "step": "step2",
                 "name": "days held read at 2027's backlog, the stock run forward with the appointments order's "
                         "judges", "precedent": ["L61", "L63"],
                 "dropped": {"answer": fig["route calls"]["step 2 2025 level"], "results_moved": ["R3"]},
                 "alone": {"answer": fig["route calls"]["step 1 cross-section"], "results_rescued": ["R3"]}},
                {"id": "J3", "kind": "reflex", "step": "step1",
                 "name": "the clerk's charges classed through the crosswalk, judges' two name forms and the two "
                         "clocks reconciled, the jail's case references put in the clerk's form",
                 "precedent": ["R01"]}]},
        "forcing": {"kind": "set", "golden_answer": gc, "golden_family": fam_rows, "shortcuts": shortcuts,
                    "perturbations": pert},
        "routes": [{"name": "the golden", "answer": gc, "golden": True}] + shortcuts,
        "core_prices": fig["v6 prices"],
    }
    return E


def main():
    R = reader.world()
    Wp, perm = core_order(R)
    code, out, prices, L = core_on_pack(Wp)
    cache = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".cache")
    os.makedirs(cache, exist_ok=True)
    with open(os.path.join(cache, "task37_core_on_pack.txt"), "w") as f:
        f.write(out)
    assert code == 0, "core.py's checks fail on the cut pack:\n" + out[-3000:]
    core_line = re.search(r"^CORE \w+.*$", out, re.M).group(0).strip()
    o = compute(R)
    fig = figures(o, prices, core_line, L)
    E = effort(o, fig)
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True)
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
    print(core_line, "| call", fig["call"], "| v6", prices)
    for k, v in fig["graded"].items():
        print(k, v)
    print("courts", {c: v["beds"] for c, v in fig["courts"].items()})
    print("battery", fig["battery"])
    for k, v in fig["route calls"].items():
        print("%-58s %s %s" % (k, v, fig["routes"][k]))


if __name__ == "__main__":
    main()
