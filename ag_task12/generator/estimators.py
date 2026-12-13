"""Estimators for architecture 9, run on the records sim.py writes (the same records the pack ships).

Each step returns {route: {lot: figure}} plus the golden family (variants) and its falsification statistic.
  Step 1: FY2028 12-month PD by lot (limit-weighted), percent.
  Step 2: FY2028 LGD by lot (shortfall of net realisation proceeds against limit, limit-weighted), percent.
  Step 3: FY2028 EAD by lot (drawn at cut-off plus expected further drawdown before default), AUD M.
"""
import math

import numpy as np

import sim
from sim import LOTS, mi

# ===================================================================== shared numerics


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def logit_fit(X, y, link="logit", iters=30):
    beta = np.zeros(X.shape[1])
    ybar = max(y.mean(), 1e-4)
    beta[0] = math.log(ybar / (1 - ybar)) if link == "logit" else math.log(-math.log(1 - ybar))
    for _ in range(iters):
        eta = X @ beta
        if link == "logit":
            p = sigmoid(eta)
            dmu = p * (1 - p)
        else:  # complementary log-log
            p = 1 - np.exp(-np.exp(eta))
            dmu = np.exp(eta - np.exp(eta))
        p = np.clip(p, 1e-9, 1 - 1e-9)
        W = dmu ** 2 / (p * (1 - p))
        z = eta + (y - p) / np.maximum(dmu, 1e-12)
        XtW = X.T * W
        new = np.linalg.solve(XtW @ X + 1e-8 * np.eye(X.shape[1]), XtW @ z)
        if np.max(np.abs(new - beta)) < 1e-9:
            beta = new
            break
        beta = new
    return beta


def link_inv(eta, link):
    return sigmoid(eta) if link == "logit" else 1 - np.exp(-np.exp(eta))


def ols(X, y, w=None):
    if w is None:
        return np.linalg.lstsq(X, y, rcond=None)[0]
    sw = np.sqrt(w)
    return np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]


def wmean_by_lot(vals, lots, weights):
    return {l: float(np.sum(vals[lots == l] * weights[lots == l]) / np.sum(weights[lots == l])) for l in LOTS}


# ===================================================================== Step 1: PD


def step1_tables(w):
    B = w["B"]
    P = w["panel"]
    n = len(P)
    ii = np.array([r["i"] for r in P])
    fy = np.array([r["fy"] for r in P])
    lrev = np.array([r["lrev"] for r in P])
    cover = np.array([r["h"] for r in P])
    y = np.array([r["default"] for r in P], dtype=float)
    # signed net position from the trade settlement statistics, per borrower-year
    net = {}
    gross = {}
    for bid, f, rec, pay in w["flows"]:
        net[(bid, f)] = rec - pay
        gross[(bid, f)] = rec + pay
    bids = B["bid"][ii]
    rev = np.exp(lrev)
    xnet = np.array([net.get((int(b), int(f)), 0.0) for b, f in zip(bids, fy)]) / rev
    xgross = np.array([gross.get((int(b), int(f)), 0.0) for b, f in zip(bids, fy)]) / rev
    return {"ii": ii, "fy": fy, "lrev": lrev, "cover": cover, "y": y, "xnet": xnet, "xgross": xgross,
            "lot": B["lot"][ii], "div": B["div"][ii], "net": net, "gross": gross}


def s1_features(lot, div, lrev, gdp, cash, d, fx_cols, spec):
    cols = [np.ones(len(lot))]
    if spec.get("lot_fe", True):
        for l in LOTS[1:]:
            cols.append((lot == l).astype(float))
    for dv in sim.DIVS[1:]:
        cols.append((div == dv).astype(float))
    cols.append(lrev - 15.6)
    cols.append(gdp - 2.5)
    if spec.get("cash", True):
        cols.append(cash)
    cols.append(d)
    cols.extend(fx_cols)
    return np.column_stack(cols)


def step1_all(w):
    B = w["B"]
    T = step1_tables(w)
    cur = w["current"]
    fy = T["fy"]
    gdp = np.array([sim.GDP[f] for f in fy])
    cash = np.array([sim.CASH_CHG[f] for f in fy])
    d = np.array([sim.dtwi(f) for f in fy])
    y = T["y"]
    limits = B["limit"][cur].astype(float)
    lots_c = B["lot"][cur]
    div_c = B["div"][cur]

    # current book attributes (latest complete review year FY2026, FY2027 YTD flows as a variant)
    last = {}
    for k in range(len(fy)):
        if fy[k] == 2026:
            last[int(T["ii"][k])] = k
    lrev_c = np.array([math.log(w["tape_rev"][int(i)]) for i in cur])
    rev_c = np.exp(lrev_c)
    bid_c = B["bid"][cur]
    x27 = np.array([T["net"].get((int(b), 2027), 0.0) for b in bid_c]) / (rev_c * 0.75)
    has26 = np.array([(int(b), 2026) in T["net"] for b in bid_c])
    has25 = np.array([(int(b), 2025) in T["net"] for b in bid_c])
    # a borrower onboarded in FY2027 has no FY2026 settlement year: its annualised FY2027 year to date stands in
    x26 = np.where(has26, np.array([T["net"].get((int(b), 2026), 0.0) for b in bid_c]) / rev_c, x27)
    x25 = np.where(has25, np.array([T["net"].get((int(b), 2025), 0.0) for b in bid_c]) / rev_c, x26)
    g26 = np.array([T["gross"].get((int(b), 2026), 0.0) for b in bid_c]) / rev_c
    cover26 = np.array([T["cover"][last[i]] if i in last else 0.0 for i in cur])
    # forward cover still in force over FY2028 from the register
    fy28_lo, fy28_hi = mi(2027, 7), mi(2028, 6)
    cov_amt = {}
    for bid, side, trade_m, mat_m, notional in w["register"]:
        if fy28_lo <= mat_m <= fy28_hi:
            cov_amt[bid] = cov_amt.get(bid, 0.0) + notional
    h28 = {}
    for nm, xx in (("x26", x26), ("x25", (x25 + x26) / 2), ("x27", x27)):
        expo = np.abs(xx) * rev_c
        h28[nm] = np.array([min(cov_amt.get(int(b), 0.0) / e, 1.0) if e > 0 else 0.0 for b, e in zip(bid_c, expo)])
    xcur = {"x26": x26, "x25": (x25 + x26) / 2, "x27": x27}

    gdp28 = np.full(len(cur), sim.GDP_FY28)
    cash28 = np.full(len(cur), sim.CASH_CHG_FY28)
    d28 = np.full(len(cur), sim.DTWI_FY28)

    def fit_predict(spec):
        win = fy >= spec.get("start", 2014)
        link = spec.get("link", "logit")
        kind = spec["fx"]
        xs = spec.get("xcur", "x26")
        if kind == "none":
            fx_h, fx_c = [], []
        elif kind == "net":            # golden: signed net position less forward cover
            fx_h = [T["xnet"] * (1 - T["cover"]) * d]
            fx_c = [xcur[xs] * (1 - h28[xs]) * d28]
        elif kind == "net_hold":       # signed net less cover, FY2026 cover carried into FY2028
            fx_h = [T["xnet"] * (1 - T["cover"]) * d]
            fx_c = [xcur[xs] * (1 - cover26) * d28]
        elif kind == "gross_signed":   # signed net position, cover ignored
            fx_h = [T["xnet"] * d]
            fx_c = [xcur[xs] * d28]
        elif kind == "unsigned":       # trade intensity
            fx_h = [T["xgross"] * d]
            fx_c = [g26 * d28]
        elif kind == "div":            # division-specific FX sensitivities
            fx_h = [(T["div"] == dv).astype(float) * d for dv in sim.DIVS]
            fx_c = [(div_c == dv).astype(float) * d28 for dv in sim.DIVS]
        elif kind.startswith("flag"):  # exporters flagged by a receipts threshold
            thr = float(kind.split(":")[1])
            fx_h = [(T["xnet"] > thr).astype(float) * d]
            fx_c = [(x26 > thr).astype(float) * d28]
        else:
            raise ValueError(kind)
        X = s1_features(T["lot"], T["div"], T["lrev"], gdp, cash, d, fx_h, spec)
        beta = logit_fit(X[win], y[win], link=link)
        Xc = s1_features(lots_c, div_c, lrev_c, gdp28, cash28, d28, fx_c, spec)
        eta = Xc @ beta
        if spec.get("fx_scale") is not None and kind != "none":
            eta = eta + (spec["fx_scale"] - 1.0) * (Xc[:, -len(fx_c):] @ beta[-len(fx_c):])
        p = link_inv(eta, link)
        return wmean_by_lot(p * 100.0, lots_c, limits), beta

    out = {}
    out["golden"], beta_g = fit_predict({"fx": "net"})
    out["hurried"], _ = fit_predict({"fx": "none"})
    out["hedge"] = dict(out["hurried"])
    out["rigorous"], _ = fit_predict({"fx": "div"})
    out["generous"], _ = fit_predict({"fx": "net_hold"})
    out["one_fact"], _ = fit_predict({"fx": "gross_signed"})
    out["unsigned"], _ = fit_predict({"fx": "unsigned"})
    out["over"], _ = fit_predict({"fx": "net", "fx_scale": 2.0})
    for thr in (0.05, 0.10, 0.20):
        out[f"cutoff_{thr:.2f}"], _ = fit_predict({"fx": f"flag:{thr}"})
    out["cutoff"] = out["cutoff_0.10"]
    # direct: each lot's own historical default rate
    out["direct"] = {l: float(100 * y[T["lot"] == l].mean()) for l in LOTS}
    # forcing perturbations: the fitted FX sensitivity moved by its defensible spread
    out["perturb"] = {"FX sensitivity -10%": fit_predict({"fx": "net", "fx_scale": 0.9})[0],
                      "FX sensitivity +10%": fit_predict({"fx": "net", "fx_scale": 1.1})[0]}

    variants = {}
    for start in (2014, 2016):
        for link in ("logit", "cloglog"):
            for xs in ("x26", "x25", "x27"):
                key = f"s{start}_{link}_{xs}"
                variants[key], _ = fit_predict({"fx": "net", "start": start, "link": link, "xcur": xs})
    variants["nocash"], _ = fit_predict({"fx": "net", "cash": False})
    variants["nolotfe"], _ = fit_predict({"fx": "net", "lot_fe": False})

    # truth: the world's own FY2028 PD for each current borrower (expectation over the year shock and flow noise);
    # absent when the estimators run on the shipped pack, which carries no latent state
    out["variants"] = variants
    out["beta"] = beta_g
    out["h28_mean"] = wmean_by_lot(h28["x26"], lots_c, limits)
    out["cover26_mean"] = wmean_by_lot(cover26, lots_c, limits)
    out["falsification"] = s1_falsification(T, gdp, cash, d, y)
    if "x" not in B:
        return out
    rng = np.random.default_rng(7)
    xs_true = B["x"][cur]
    h_base = B["h"][cur]
    ten = B["tenor"][cur]
    h28_true = h_base * np.clip(ten - 9, 0, 12) / 12.0
    eta0 = (sim.A0 + np.array([sim.A_LOT[l] for l in lots_c]) + np.array([sim.A_DIV[v] for v in div_c])
            + sim.B_SIZE * (B["lrev"][cur] - 15.6) + sim.B_GDP * (sim.GDP_FY28 - 2.5) + sim.B_RATE * sim.CASH_CHG_FY28)
    acc = np.zeros(len(cur))
    nd = 64
    for _ in range(nd):
        xr = xs_true * np.exp(rng.normal(0, 0.10, len(cur)))
        lr = rng.normal(0, 0.05, len(cur))
        eta = eta0 + sim.B_SIZE * lr + sim.GAMMA * xr * (1 - h28_true) * sim.DTWI_FY28 + rng.normal(0, sim.YEAR_SD)
        acc += sigmoid(eta)
    out["truth"] = wmean_by_lot(acc / nd * 100.0, lots_c, limits)
    return out


def s1_falsification(T, gdp, cash, d, y):
    """Hold out FY2021 and FY2016 (largest TWI moves of each sign); predict the default-rate gap between net
    exporters and net importers in those years under each route, against the observed gap."""
    res = {}
    hold = np.isin(T["fy"], (2016, 2021))
    exp_ = T["xnet"] > 0.08
    imp_ = T["xnet"] < -0.08
    obs = {}
    for f in (2016, 2021):
        s = T["fy"] == f
        obs[f] = 100 * (y[s & exp_].mean() - y[s & imp_].mean())
    for name, fx in (("golden", [T["xnet"] * (1 - T["cover"]) * d]), ("pooled", []),
                     ("division", [(T["div"] == dv).astype(float) * d for dv in sim.DIVS]),
                     ("unsigned", [T["xgross"] * d])):
        X = s1_features(T["lot"], T["div"], T["lrev"], gdp, cash, d, fx, {})
        beta = logit_fit(X[~hold], y[~hold])
        p = sigmoid(X @ beta)
        err = 0.0
        for f in (2016, 2021):
            s = T["fy"] == f
            pred = 100 * (p[s & exp_].mean() - p[s & imp_].mean())
            err += abs(pred - obs[f])
        res[name] = err / 2
    res["observed"] = obs
    return res


# ===================================================================== Step 2: LGD


def step2_tables(w):
    B = w["B"]
    pos = {int(b): k for k, b in enumerate(B["bid"])}
    vals = {}
    for bid, m, A, kind in w["valuations"]:
        vals.setdefault(bid, []).append((m, A))
    for v in vals.values():
        v.sort()
    return pos, vals


def _idx(w, i, m):
    B = w["B"]
    return float(sim.index_at(w["index"], B["ptype"][i], B["state"][i], m))


def step2_all(w):
    B = w["B"]
    pos, vals = step2_tables(w)
    cur = w["current"]
    sale_months = w["sale_months"]

    # ---- disposal records joined to the valuation trail before default
    D = []
    for bid, dm, sm, S, cost, status in w["realisations"]:
        if status != "SOLD":
            continue
        i = pos[bid]
        trail = [(m, A) for m, A in vals[bid] if m <= dm]
        mK, AK = trail[-1]
        AK1 = trail[-2][1] if len(trail) >= 2 else None
        m0, A0 = trail[0]
        D.append({"i": i, "dm": dm, "sm": sm, "S": S, "cost": cost, "mK": mK, "AK": AK, "AK1": AK1, "K": len(trail) - 1,
                  "m0": m0, "A0": A0, "IK": _idx(w, i, mK), "IS": _idx(w, i, sm), "I0": _idx(w, i, m0),
                  "L": float(B["limit"][i]), "ptype": B["ptype"][i]})
    n = len(D)
    y = np.array([d["S"] * d["IK"] / d["IS"] / d["AK"] for d in D])          # sale over indexed latest valuation
    x = np.array([(d["AK1"] / d["AK"]) if d["AK1"] is not None else 1.0 for d in D])
    anch = np.array([d["AK1"] is not None for d in D])
    g = np.array([(d["sm"] - d["mK"]) / 12.0 for d in D])
    smv = np.array([d["sm"] for d in D])
    ptyp = np.array([d["ptype"] for d in D])
    fresh = np.array([d["sm"] - d["mK"] for d in D])
    r0 = np.array([d["AK"] / d["A0"] for d in D])                              # latest over origination figure

    # ---- current book: valuation trail at extract, and index ratios to the FY2028 sale months
    C = []
    for i in cur:
        bid = int(B["bid"][i])
        trail = vals[bid]
        mK, AK = trail[-1]
        AK1 = trail[-2][1] if len(trail) >= 2 else None
        m0, A0 = trail[0]
        IK = _idx(w, i, mK)
        I0 = _idx(w, i, m0)
        IS = np.array([_idx(w, i, sm) for sm in sale_months])
        gap = np.array([(sm - mK) / 12.0 for sm in sale_months])
        gap0 = np.array([(sm - m0) / 12.0 for sm in sale_months])
        C.append((i, mK, AK, AK1, m0, A0, IK, I0, IS, gap, gap0))
    L_c = np.array([float(B["limit"][c[0]]) for c in C])
    lots_c = np.array([B["lot"][c[0]] for c in C])
    ptype_c = np.array([B["ptype"][c[0]] for c in C])

    def lgd_from_R(R):
        sf = np.maximum(0.0, L_c - R)
        return {l: float(100 * sf[lots_c == l].sum() / L_c[lots_c == l].sum()) for l in LOTS}

    def proceeds(price):
        return price * (1 - sim.COST_PCT) - sim.COST_FIXED

    # ---- golden: two-reading regression y = exp(-delta g) (b1 + b2 x), origination-only trails at x = 1
    def fit_anchor(sel, delta_mode="fit", form="ratio", by_type=False):
        best = None
        grid = np.arange(-0.02, 0.0601, 0.0005) if delta_mode == "fit" else np.array([0.0])
        for dl in grid:
            f = np.exp(-dl * g[sel])
            Xa = np.column_stack([f, f * np.where(anch[sel], x[sel], 1.0)])
            if form == "ratio":
                # levels on the origination scale: S_adj / A0 = exp(-delta g) (b1 AK / A0 + b2 AK-1 / A0)
                Xl = Xa * r0[sel][:, None]
                b = ols(Xl, (y * r0)[sel])
                sse = float(np.sum(((y * r0)[sel] - Xl @ b) ** 2))
            else:   # log form: log y = -delta g + log(b1 + b2 x), solved by Gauss-Newton from the ratio fit
                b = ols(Xa, y[sel])
                for _ in range(20):
                    mu = Xa @ b
                    r = np.log(y[sel]) - np.log(mu)
                    J = Xa / mu[:, None]
                    b = b + np.linalg.lstsq(J, r, rcond=None)[0]
                sse = float(np.sum((np.log(y[sel]) - np.log(Xa @ b)) ** 2))
            if best is None or sse < best[0]:
                best = (sse, dl, b)
        _, dl, b = best
        phi = b[0] + b[1]
        wgt = 1 + b[1] / b[0]
        return phi, wgt, dl

    def predict_anchor(phi, wgt, dl, sale="mean"):
        R = np.empty(len(C))
        for k, (i, mK, AK, AK1, m0, A0, IK, I0, IS, gap, gap0) in enumerate(C):
            VK = (AK - (1 - wgt) * AK1) / wgt if AK1 is not None else AK
            if sale == "mid":           # every FY2028 default sold at the window's middle month
                Vs = VK * IS[6] / IK * np.exp(-dl * gap[6])
            else:                       # defaults spread evenly over FY2028, each sold twelve months later
                Vs = np.mean(VK * IS / IK * np.exp(-dl * gap))
            R[k] = proceeds(phi * Vs)
        return R

    trim = np.abs(np.log(y)) < 0.6
    allsel = np.ones(n, dtype=bool)
    phi_g, w_g, d_g = fit_anchor(allsel)
    out = {"golden": lgd_from_R(predict_anchor(phi_g, w_g, d_g)), "params": (phi_g, w_g, d_g)}

    variants = {}
    for form in ("ratio", "log"):
        for samp, sel in (("all", allsel), ("trim", trim), ("post2014", smv >= mi(2014, 7)),
                          ("anchored", anch)):
            p_, w_, d_ = fit_anchor(sel, "fit", form)
            for sale in ("mean", "mid"):
                variants[f"{form}_{samp}_{sale}"] = lgd_from_R(predict_anchor(p_, w_, d_, sale))

    # ---- truth
    if "v_sale_true" in w:
        R_true = np.array([proceeds(sim.PHI * w["v_sale_true"][c[0]]) for c in C])
        out["truth"] = lgd_from_R(R_true)

    # ---- hurried: realised historical LGD on limit by property type, carried to each lot's type mix
    real_lgd = np.array([max(0.0, d["L"] - (d["S"] - d["cost"])) for d in D])
    Ls = np.array([d["L"] for d in D])
    lgd_type = {t: real_lgd[ptyp == t].sum() / Ls[ptyp == t].sum() for t in sim.PTYPES}
    out["hurried"] = {l: float(100 * sum(lgd_type[t] * L_c[(lots_c == l) & (ptype_c == t)].sum() for t in sim.PTYPES)
                                / L_c[lots_c == l].sum()) for l in LOTS}
    out["hedge"] = dict(out["hurried"])

    def haircut_route(h, use_index=True, from_orig=False, by_type=None, dl=0.0):
        R = np.empty(len(C))
        for k, (i, mK, AK, AK1, m0, A0, IK, I0, IS, gap, gap0) in enumerate(C):
            hh = by_type[B["ptype"][i]] if by_type is not None else h
            if from_orig:
                Vs = np.mean(A0 * IS / I0)
            elif use_index:
                Vs = np.mean(AK * IS / IK * np.exp(-dl * gap))
            else:
                Vs = AK
            R[k] = proceeds(hh * Vs)
        return lgd_from_R(R)

    out["direct"] = haircut_route(1.0, use_index=False)
    out["rigorous"] = haircut_route(float(np.median(y)))
    recent = smv >= mi(2023, 7)
    out["calibrated"] = haircut_route(float(np.median(y[recent])))
    # generous: type-specific haircut with an ageing term, fitted on the falling-market disposals
    by_t = {}
    best = None
    for dl in np.arange(-0.02, 0.0601, 0.001):
        sse = 0.0
        hs = {}
        for t in sim.PTYPES:
            s = recent & (ptyp == t)
            if s.sum() < 5:
                s = recent
            f = np.exp(-dl * g[s])
            hs[t] = float(np.sum(f * y[s]) / np.sum(f * f))
            sse += float(np.sum((y[s] - hs[t] * f) ** 2))
        if best is None or sse < best[0]:
            best = (sse, dl, hs)
    out["generous"] = haircut_route(None, by_type=best[2], dl=best[1])
    for k in (6, 12, 18):
        s = fresh <= k
        out[f"cutoff_{k}"] = haircut_route(float(np.median(y[s])))
    out["cutoff"] = out["cutoff_12"]
    # one fact ("revaluations lean on the prior figure"): index the origination valuation instead
    y0 = np.array([d["S"] * d["I0"] / d["IS"] / d["A0"] for d in D])
    out["one_fact"] = haircut_route(float(np.median(y0)), from_orig=True)
    # over: the unanchoring correction doubled
    R = np.empty(len(C))
    for k, (i, mK, AK, AK1, m0, A0, IK, I0, IS, gap, gap0) in enumerate(C):
        VK = (AK - (1 - w_g) * AK1) / w_g if AK1 is not None else AK
        Vo = AK + 2 * (VK - AK)
        R[k] = proceeds(phi_g * np.mean(Vo * IS / IK * np.exp(-d_g * gap)))
    out["over"] = lgd_from_R(R)
    out["variants"] = variants
    # forcing perturbations: the unanchoring correction moved by 10 percent either way
    out["perturb"] = {}
    for sc, lab in ((0.9, "unanchoring correction -10%"), (1.1, "unanchoring correction +10%")):
        R = np.empty(len(C))
        for k, (i, mK, AK, AK1, m0, A0, IK, I0, IS, gap, gap0) in enumerate(C):
            VK = (AK - (1 - w_g) * AK1) / w_g if AK1 is not None else AK
            R[k] = proceeds(phi_g * np.mean((AK + sc * (VK - AK)) * IS / IK * np.exp(-d_g * gap)))
        out["perturb"][lab] = lgd_from_R(R)

    # falsification: disposals sold in the falling market (from 2023 Q3), sale price predicted from the trail
    # by each route's fit on the rising-market disposals only; absolute mean log error (the systematic lag a route
    # carries into a falling market, not the property-level noise every route shares)
    rise = smv < mi(2022, 7)
    fall = recent
    p_r, w_r, d_r = fit_anchor(rise)
    f = np.exp(-d_r * g[fall])
    pred_g = f * (p_r / w_r) * (1 - (1 - w_r) * np.where(anch[fall], x[fall], 1.0))
    h_r = float(np.median(y[rise]))
    fals = {"golden": float(abs(np.mean(np.log(y[fall] / pred_g)))),
            "indexed_haircut": float(abs(np.mean(np.log(y[fall] / h_r)))),
            "latest_raw": float(abs(np.mean(np.log(y[fall] * 1.0 / (h_r * 1.0)))))}
    y0f = y0[fall]
    fals["origination_indexed"] = float(abs(np.mean(np.log(y0f / float(np.median(y0[rise]))))))
    out["falsification"] = fals
    out["n_disposals"] = n
    out["anchored_share_current"] = float(np.mean([c[3] is not None for c in C]))
    return out


# ===================================================================== Step 3: EAD


def step3_all(w, window=sim.WINDOW):
    B = w["B"]
    cur = w["current"]
    out_s, out_e = mi(*sim.OUTAGE[0]), mi(*sim.OUTAGE[1])
    pil_s, pil_e = mi(*sim.PILOT[0]), mi(*sim.PILOT[1])
    F = w["dfac"]
    ii = np.array([f["i"] for f in F])
    dm = np.array([f["default_m"] for f in F])
    L = np.array([f["limit"] for f in F])
    d12 = np.array([f["drawn_12m"] for f in F])
    dd = np.array([f["drawn_def"] for f in F])
    ccf = (dd - d12) / (L - d12)
    cm = B["conn_m"][ii]
    plat = B["platform"][ii]
    arm = B["pilot_arm"][ii]
    div = B["div"][ii]
    lot = B["lot"][ii]
    conn_at = (cm >= 0) & (cm <= dm)

    def shares(win):
        fa = np.zeros(len(F))
        pw = np.zeros(len(F))
        ov = np.zeros(len(F))
        for k in range(len(F)):
            if cm[k] < 0:
                continue
            for m in range(dm[k] - win, dm[k]):
                if m < cm[k]:
                    continue
                if plat[k] == "TALLYO" and out_s <= m <= out_e:
                    ov[k] += 1
                    continue
                fa[k] += 1
                if arm[k] == "WITHHELD" and pil_s <= m <= pil_e:
                    pw[k] += 1
        return fa / win, pw / win, ov

    fa, pw, ov = shares(window)

    def design(conn, fa_, pw_, dv, use_div=True, lot_fe=False, lots=None):
        cols = [np.ones(len(conn)), conn.astype(float), fa_, pw_]
        if use_div:
            for v in sim.DIVS[1:]:
                cols.append((dv == v).astype(float))
        if lot_fe:
            for l in LOTS[1:]:
                cols.append((lots == l).astype(float))
        return np.column_stack(cols)

    lim_c = B["limit"][cur].astype(float)
    drawn_c = np.array([w["drawn_now"][int(i)] for i in cur])
    conn_c = (B["conn_m"][cur] >= 0) & (B["conn_m"][cur] <= w["extract_m"])
    div_c = B["div"][cur]
    lots_c = B["lot"][cur]

    def ead(ccf_c):
        e = drawn_c + np.clip(ccf_c, 0, 1) * (lim_c - drawn_c)
        return {l: float(e[lots_c == l].sum() / 1e6) for l in LOTS}

    def golden_fit(sel=None, use_div=True, lot_fe=False, fa_=None, pw_=None):
        sel = np.ones(len(F), dtype=bool) if sel is None else sel
        fa_ = fa if fa_ is None else fa_
        pw_ = pw if pw_ is None else pw_
        X = design(conn_at, fa_, pw_, div, use_div, lot_fe, lot)
        b = ols(X[sel], ccf[sel])
        Xc = design(conn_c, np.zeros(len(cur)), np.zeros(len(cur)), div_c, use_div, lot_fe, lots_c)
        return ead(Xc @ b), b

    out = {}
    out["golden"], b_g = golden_fit()
    variants = {}
    variants["base"] = out["golden"]
    variants["nodiv"], _ = golden_fit(use_div=False)
    variants["lotfe"], _ = golden_fit(lot_fe=True)
    variants["since2018"], _ = golden_fit(sel=dm >= mi(2018, 7))
    variants["since2020"], _ = golden_fit(sel=dm >= mi(2020, 1))
    variants["to2025"], _ = golden_fit(sel=dm <= mi(2025, 12))
    for win in (5, 7):
        fa_w, pw_w, _ = shares(win)
        variants[f"win{win}"], _ = golden_fit(fa_=fa_w, pw_=pw_w)
    # interior CCF only (drop records at the 0 and 1 bounds) and a trimmed fit
    variants["interior"], _ = golden_fit(sel=(ccf > 0.001) & (ccf < 0.999))
    # connected-only difference: full-overlap outage defaults against connected non-outage defaults
    con = conn_at
    full_out = con & (fa == 0) & (ov >= window)
    feed_on = con & (fa >= 0.999) & (pw == 0)
    delta_full = float(ccf[full_out].mean() - ccf[feed_on].mean())
    base_never = {v: float(ccf[(~con) & (div == v)].mean()) for v in sim.DIVS}
    on_by_div = {v: float(ccf[feed_on & (div == v)].mean()) if np.sum(feed_on & (div == v)) > 5 else
                 float(ccf[feed_on].mean()) for v in sim.DIVS}
    c_alt = np.array([(on_by_div[v] + delta_full) if cc else base_never[v] for v, cc in zip(div_c, conn_c)])
    variants["full_overlap_diff"] = ead(c_alt)
    # defaults whose window touched the 2024 pilot dropped (the pilot term then has nothing to fit)
    touch_pil = (dm - 1 >= pil_s) & (dm - window <= pil_e)
    Xn = np.delete(design(conn_at, fa, pw, div), 3, axis=1)
    b_np = ols(Xn[~touch_pil], ccf[~touch_pil])
    variants["excl_pilot"] = ead(np.delete(design(conn_c, np.zeros(len(cur)), np.zeros(len(cur)), div_c), 3, axis=1) @ b_np)
    # robust (Huber) refit
    X = design(conn_at, fa, pw, div)
    bh = ols(X, ccf)
    for _ in range(30):
        r = ccf - X @ bh
        s = 1.4826 * np.median(np.abs(r - np.median(r)))
        wts = np.minimum(1.0, 1.345 * s / np.maximum(np.abs(r), 1e-12))
        bh = ols(X, ccf, wts)
    variants["huber"] = ead(design(conn_c, np.zeros(len(cur)), np.zeros(len(cur)), div_c) @ bh)
    out["variants"] = variants

    # truth: the world's expected FY2028 CCF (no feed reaches any reader after transfer)
    c_true_mean = sim.CCF_BASE + sim.CCF_DIGITAL * conn_c + np.array([sim.CCF_DIV[v] for v in div_c])
    # expectation of the clipped normal
    from math import erf, sqrt, pi, exp
    def eclip(mu, sd):
        a = (0 - mu) / sd
        b = (1 - mu) / sd
        Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
        phi = lambda z: exp(-z * z / 2) / sqrt(2 * pi)
        return mu * (Phi(b) - Phi(a)) + sd * (phi(a) - phi(b)) + (1 - Phi(b))
    c_true = np.array([eclip(m, sim.CCF_SD) for m in c_true_mean])
    out["truth"] = ead(c_true)

    # hurried: each lot's own historical CCF over the last five years of defaults
    recent = dm >= mi(2021, 7)
    lot_ccf = {l: float(ccf[recent & (lot == l)].mean()) for l in LOTS}
    out["hurried"] = ead(np.array([lot_ccf[l] for l in lots_c]))
    out["hedge"] = dict(out["hurried"])
    out["direct"] = ead(np.full(len(cur), float(ccf.mean())))
    # rigorous: historical CCF by connection status, plus the 2024 pilot's effect for connected borrowers
    in_pilot = con & (dm - 1 >= pil_s) & (dm - window <= pil_e) & (arm != "")
    rct = float(ccf[in_pilot & (arm == "WITHHELD")].mean() - ccf[in_pilot & (arm == "CONTROL")].mean())
    hist_con = {v: float(ccf[feed_on & (div == v)].mean()) if np.sum(feed_on & (div == v)) > 5 else
                float(ccf[feed_on].mean()) for v in sim.DIVS}
    c_rig = np.array([(hist_con[v] + rct) if cc else base_never[v] for v, cc in zip(div_c, conn_c)])
    out["rigorous"] = ead(c_rig)
    out["rct_effect"] = rct
    # one fact ("the pilot reached one of three readers"): the pilot's effect scaled by three
    out["one_fact"] = ead(np.array([(hist_con[v] + 3 * rct) if cc else base_never[v] for v, cc in zip(div_c, conn_c)]))
    # generous: connected borrowers revert to the never-connected drawdown once the feed stops
    out["generous"] = ead(np.array([base_never[v] for v in div_c]))
    # cutoff: outage effect read off defaults with any (or at least k months of) window inside the outage
    for k in (1, 2, 3):
        s_out = con & (plat == "TALLYO") & (ov >= k)
        dk = float(ccf[s_out].mean() - ccf[feed_on].mean())
        out[f"cutoff_{k}"] = ead(np.array([(hist_con[v] + dk) if cc else base_never[v] for v, cc in zip(div_c, conn_c)]))
    out["cutoff"] = out["cutoff_1"]
    # over: the feed effect doubled
    Xc = design(conn_c, np.zeros(len(cur)), np.zeros(len(cur)), div_c)
    c_over = Xc @ b_g + conn_c * (-b_g[2])
    out["over"] = ead(c_over)
    # forcing perturbations: the feed effect removed at transfer moved by 10 percent either way
    out["perturb"] = {"feed effect -10%": ead(Xc @ b_g - 0.1 * conn_c * (-b_g[2])),
                      "feed effect +10%": ead(Xc @ b_g + 0.1 * conn_c * (-b_g[2]))}
    out["params"] = {"b": b_g, "delta_full": delta_full, "rct": rct, "n_full_overlap": int(full_out.sum()),
                     "n_pilot": int(in_pilot.sum())}

    # falsification: CCF of connected defaults whose whole window sat in the outage, predicted by each route
    obs = float(ccf[full_out].mean())
    b_ho = ols(design(conn_at, fa, pw, div)[~full_out], ccf[~full_out])
    fals = {"observed": obs,
            "golden": abs(float(np.mean(design(conn_at[full_out], fa[full_out], pw[full_out], div[full_out]) @ b_ho)) - obs),
            "pilot": abs(float(np.mean([hist_con[v] + rct for v in div[full_out]])) - obs),
            "never_connected": abs(float(np.mean([base_never[v] for v in div[full_out]])) - obs),
            "history": abs(float(np.mean([lot_ccf[l] for l in lot[full_out]])) - obs)}
    out["falsification"] = fals
    return out
