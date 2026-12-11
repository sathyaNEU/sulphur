#!/usr/bin/env python3
"""task6/generator/core.py (Architecture 13): Boreal Intermodal Freight Corp. (Canada, CAD, seed 61301).

Proves three independent ALL-HARD silent-diagnostic statistical distribution stumps at Level 5
on seven Canadian regional intermodal rail-port terminals (VAN-01, PRU-02, CGY-03, WPG-04,
TOR-05, MTL-06, HAL-07) sequenced into Wave 1 (2027) under a 110 crew-week capacity cap
(strictly top 3 terminals by unrounded projected 2027 annual operational exposure E_g):

  E_g = 1.00 * S1_g + 0.45 * S2_g + 0.25 * S3_g   (CAD thousands per 1,000 container lifts)

  S1 (opens PRU-02 & VAN-01; guard MTL-06): Expected 2027 Day-0 PRIORITY_LANE residual demurrage
     & rail-cutoff penalty (CAD k / 1,000 containers). Historical activations happen mostly
     mid-stay (32-60h) while early clearances (VAN-01) and early rail-cutoff misses (PRU-02)
     exit into STANDARD beforehand, creating two-way immortal-time bias in static final-lane
     T-learners/IPW/GAM despite clean covariate balance and right-signed fits.
  S2 (opens TOR-05 & CGY-03; guard MTL-06): Expected 2027 yard crane rehandle-overrun hours per
     1,000 lifts under APPROVED_2027 window compression and shipper-class mix. Contract-year
     window_compression_pct sits in a separate agreement register tightly balanced near +3%
     across all 7 terminals, while EXPRESS_REEFER and HEAVY_BULK respond with opposite-signed
     curved slopes that cancel in pooled linear and class-pooled quadratic regressions until
     2027 terminal plans diverge (+16% on TOR-05 vs -14% on CGY-03).
  S3 (opens HAL-07 & WPG-04; guard MTL-06): Expected 2027 diverted TEU volume per 1,000 baseline
     lifts under APPROVED_2027 simultaneous multi-window gate surcharges across PEAK_DAY,
     EVENING, and OVERNIGHT. Effective-dated tariffs vary staggered one-window-at-a-time in
     2024-2025 so single-window own-price log-log regression fits with R^2 > 0.88 and near-zero
     omitted-variable bias while missing WPG-04 cross-window substitution and HAL-07 dual-turn
     complementarity under asymmetric simultaneous 2027 surcharge shifts.

Zero validation handle, 12 valid estimators per step (1,728 Cartesian crosses -> 0 flips),
and chronological 2024-2025 -> 2026 observable falsification checks (F1, F2, F3).
"""
import itertools
import os
import sys
import numpy as np
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
STUMP_DIR = os.path.join(REPO, ".claude", "skills", "stumping")
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

SEED = 61301
TERMINALS = ["VAN-01", "PRU-02", "CGY-03", "WPG-04", "TOR-05", "MTL-06", "HAL-07"]
CREW_WEEKS = {
    "VAN-01": 35, "PRU-02": 36, "CGY-03": 34, "WPG-04": 35,
    "TOR-05": 38, "MTL-06": 35, "HAL-07": 34,
}
WAVE1_CAP_WEEKS = 110  # every 3 terminals sum to 103-109 <= 110; every 4 >= 138 > 110

W1 = 1.00   # CAD k per CAD k S1 penalty per 1,000 lifts
W2 = 0.45   # CAD 450 per crane-rehandle hour -> 0.45 CAD k / hr
W3 = 0.25   # CAD 250 net margin loss per diverted TEU -> 0.25 CAD k / TEU

S1_GRADED = ["VAN-01", "PRU-02", "MTL-06"]
S2_GRADED = ["CGY-03", "TOR-05", "MTL-06"]
S3_GRADED = ["WPG-04", "HAL-07", "MTL-06"]

# ==============================================================================
# STEP 1: Mid-Stay PRIORITY_LANE Activation & Two-Way Immortal-Time Dwell Model
# ==============================================================================
S1_N_SPELLS = 6000  # 42,000 container spells across 7 terminals
S1_BINS = 18        # 18 x 4h = 72h; surviving past bin 17 -> EXTENDED_STORAGE
S1_BIN_HRS = 4.0

S1_PEN_CUT_BASE = 270.0
S1_PEN_EXT_BASE = 220.0

S1_PARAMS = {
    # VAN-01 (S1 Trap Impostor): strong early EXPRESS_CLEAR + strong true PRIORITY speedup,
    # slow late clearance for survivors past bin 8 -> True Day-0 LOW (~26k), static final_lane HIGH (~115k)
    "VAN-01": dict(
        clr_early=0.115, clr_late=0.016, cut_early=0.015, cut_late=0.022,
        b_clr_prio=1.35, b_cut_prio=-1.10, act_p0=0.042, act_late=0.220, act_start=8,
    ),
    # PRU-02 (S1 True Wave-1 Winner): heavy early RAIL_CUTOFF_MISS in k=1..8 + weak true PRIORITY effect,
    # fast late clearance for survivors past bin 9 -> True Day-0 HIGH (~132k), static final_lane LOW (~50k)
    "PRU-02": dict(
        clr_early=0.018, clr_late=0.380, cut_early=0.120, cut_late=0.005,
        b_clr_prio=0.12, b_cut_prio=-0.08, act_p0=0.024, act_late=0.340, act_start=9,
    ),
    # Neutral terminals (~56k)
    "CGY-03": dict(
        clr_early=0.068, clr_late=0.046, cut_early=0.032, cut_late=0.017,
        b_clr_prio=0.95, b_cut_prio=-0.80, act_p0=0.044, act_late=0.165, act_start=7,
    ),
    "WPG-04": dict(
        clr_early=0.068, clr_late=0.046, cut_early=0.032, cut_late=0.017,
        b_clr_prio=0.95, b_cut_prio=-0.80, act_p0=0.044, act_late=0.165, act_start=7,
    ),
    "TOR-05": dict(
        clr_early=0.068, clr_late=0.046, cut_early=0.032, cut_late=0.017,
        b_clr_prio=0.95, b_cut_prio=-0.80, act_p0=0.044, act_late=0.165, act_start=7,
    ),
    # MTL-06 (Over-Correction Guard): moderate true Day-0 (~65k), very high no-prio STANDARD (~165k)
    "MTL-06": dict(
        clr_early=0.042, clr_late=0.028, cut_early=0.056, cut_late=0.028,
        b_clr_prio=1.35, b_cut_prio=-1.20, act_p0=0.044, act_late=0.175, act_start=7,
    ),
    "HAL-07": dict(
        clr_early=0.068, clr_late=0.046, cut_early=0.032, cut_late=0.017,
        b_clr_prio=0.95, b_cut_prio=-0.80, act_p0=0.044, act_late=0.165, act_start=7,
    ),
}


def _sigmoid(z):
    return special.expit(np.clip(z, -25.0, 25.0))


def _ols(X, y, w=None):
    if w is not None:
        sw = np.sqrt(np.maximum(w, 1e-12))
        return np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    return np.linalg.lstsq(X, y, rcond=None)[0]


def _huber_irls(X, y, w_base=None, c=1.345, iters=18):
    w = np.ones(len(y)) if w_base is None else np.asarray(w_base, float).copy()
    b = _ols(X, y, w)
    for _ in range(iters):
        r = y - X @ b
        s = float(np.median(np.abs(r - np.median(r))) * 1.4826) + 1e-9
        u = np.abs(r) / s
        hw = np.where(u <= c, 1.0, c / np.maximum(u, 1e-9))
        w_eff = hw if w_base is None else hw * w_base
        b_new = _ols(X, y, w_eff)
        if np.max(np.abs(b_new - b)) < 1e-7:
            b = b_new
            break
        b = b_new
    return b


def _ridge(X, y, alpha, pen_mask=None):
    p = X.shape[1]
    P = np.eye(p) * alpha
    if pen_mask is not None:
        P = np.diag(np.where(pen_mask, alpha, 0.0))
    return np.linalg.solve(X.T @ X + P, X.T @ y)


def _s1_bin_hazards(p, k):
    early_wt = 1.0 / (1.0 + np.exp((k - 6.5) / 1.3))
    h_clr0 = early_wt * p["clr_early"] + (1.0 - early_wt) * p["clr_late"]
    cut_bump = np.exp(-0.5 * ((k - 3.8) / 2.2) ** 2)
    h_cut0 = cut_bump * p["cut_early"] + (1.0 - cut_bump) * p["cut_late"]
    return h_clr0, h_cut0


def s1_analytical_truth(g):
    """Exact DGP population expected Day-0 PRIORITY_LANE penalty on N=40,000 deterministic grid."""
    rng = np.random.default_rng(SEED + 9001 + TERMINALS.index(g))
    p = S1_PARAMS[g]
    N = 40000
    w1 = rng.normal(0.0, 1.0, N)
    w2 = rng.normal(0.0, 1.0, N)
    w3 = (rng.random(N) < 0.35).astype(float)
    w4 = (rng.random(N) < 0.25).astype(float)
    eta_clr_w = -0.55 * w1 - 0.45 * w2 + 0.16 * w3 - 0.22 * w4
    eta_cut_w = 0.58 * w1 + 0.48 * w2 + 0.18 * w3 + 0.24 * w4
    S = np.ones(N)
    P_cut = np.zeros(N)
    for k in range(S1_BINS):
        h_clr0, h_cut0 = _s1_bin_hazards(p, k)
        lc = np.log(h_clr0 / (1.0 - h_clr0)) + eta_clr_w + p["b_clr_prio"]
        lk = np.log(h_cut0 / (1.0 - h_cut0)) + eta_cut_w + p["b_cut_prio"]
        ec, ek = np.exp(np.clip(lc, -15, 10)), np.exp(np.clip(lk, -15, 10))
        sm = 1.0 + ec + ek
        P_cut += S * (ek / sm)
        S *= (1.0 / sm)
    mu_cut = S1_PEN_CUT_BASE + 22.0 * w1 + 18.0 * w2 + 20.0 * w3
    mu_ext = S1_PEN_EXT_BASE + 18.0 * w1 + 15.0 * w2 + 16.0 * w3 + 1.8 * (2.2 * 8.5)
    return float(np.mean(P_cut * mu_cut + S * mu_ext))


def simulate_step1(seed):
    rng = np.random.default_rng(seed)
    data = {}
    for g in TERMINALS:
        p = S1_PARAMS[g]
        N = S1_N_SPELLS
        year = rng.choice([2024, 2025, 2026], size=N, p=[0.33, 0.33, 0.34])
        w1 = rng.normal(0.0, 1.0, N)                # customs_risk_score (std)
        w2 = rng.normal(0.0, 1.0, N)                # vessel_delay_std
        w3 = (rng.random(N) < 0.35).astype(float)   # reefer_flag
        w4 = (rng.random(N) < 0.25).astype(float)   # winter_qtr

        eta_clr_w = -0.55 * w1 - 0.45 * w2 + 0.16 * w3 - 0.22 * w4
        eta_cut_w = 0.58 * w1 + 0.48 * w2 + 0.18 * w3 + 0.24 * w4

        alive = np.ones(N, dtype=bool)
        active_prio = np.zeros(N, dtype=bool)
        act_bin = np.full(N, -1, dtype=int)
        exit_bin = np.full(N, S1_BINS, dtype=int)
        outcome = np.full(N, 2, dtype=int)  # 0=EXPRESS_CLEAR, 1=RAIL_CUTOFF_MISS, 2=EXTENDED_STORAGE

        for k in range(S1_BINS):
            if not np.any(alive):
                break
            cand = alive & (~active_prio)
            if np.any(cand):
                if k == 0:
                    base_q = p["act_p0"]
                    sel_w = 0.85 * w1[cand] + 0.70 * w2[cand]
                elif k < p["act_start"]:
                    base_q = 0.0025
                    sel_w = 0.12 * w1[cand] + 0.10 * w2[cand]
                elif k <= 14:
                    base_q = p["act_late"]
                    sel_w = 0.12 * w1[cand] + 0.10 * w2[cand]
                else:
                    base_q = 0.03
                    sel_w = 0.12 * w1[cand] + 0.10 * w2[cand]
                q_k = _sigmoid(np.log(base_q / (1.0 - base_q)) + sel_w)
                newly = rng.random(np.sum(cand)) < q_k
                idx_new = np.flatnonzero(cand)[newly]
                active_prio[idx_new] = True
                act_bin[idx_new] = k

            idx_a = np.flatnonzero(alive)
            ap = active_prio[idx_a].astype(float)
            h_clr0, h_cut0 = _s1_bin_hazards(p, k)
            lc = np.log(h_clr0 / (1.0 - h_clr0)) + eta_clr_w[idx_a] + p["b_clr_prio"] * ap
            lk = np.log(h_cut0 / (1.0 - h_cut0)) + eta_cut_w[idx_a] + p["b_cut_prio"] * ap
            ec, ek = np.exp(np.clip(lc, -15, 10)), np.exp(np.clip(lk, -15, 10))
            denom = 1.0 + ec + ek
            pr_clr = ec / denom
            pr_cut = ek / denom

            u = rng.random(len(idx_a))
            ev_clr = u < pr_clr
            ev_cut = (u >= pr_clr) & (u < pr_clr + pr_cut)
            i_clr = idx_a[ev_clr]
            i_cut = idx_a[ev_cut]
            outcome[i_clr] = 0
            exit_bin[i_clr] = k
            alive[i_clr] = False
            outcome[i_cut] = 1
            exit_bin[i_cut] = k
            alive[i_cut] = False

        u_ex = rng.uniform(0.15, 0.92, N)
        dwell_hrs = np.where(
            outcome == 2,
            72.0 + rng.gamma(2.2, 8.5, N),
            (exit_bin + u_ex) * S1_BIN_HRS,
        )
        act_hrs = np.full(N, np.nan)
        m_act = act_bin >= 0
        u_ac = rng.uniform(0.02, 0.12, N)
        act_hrs[m_act] = (act_bin[m_act] + u_ac[m_act]) * S1_BIN_HRS
        act_hrs[m_act] = np.minimum(act_hrs[m_act], dwell_hrs[m_act] - 0.08)

        pen_cut = np.maximum(140.0, S1_PEN_CUT_BASE + 22.0 * w1 + 18.0 * w2 + 20.0 * w3 + rng.normal(0.0, 14.0, N))
        pen_ext = np.maximum(110.0, S1_PEN_EXT_BASE + 18.0 * w1 + 15.0 * w2 + 16.0 * w3 + 1.8 * np.maximum(dwell_hrs - 72.0, 0.0) + rng.normal(0.0, 12.0, N))
        penalty = np.where(outcome == 0, 0.0, np.where(outcome == 1, pen_cut, pen_ext))

        data[g] = dict(
            year=year, w1=w1, w2=w2, w3=w3, w4=w4,
            act_bin=act_bin, exit_bin=exit_bin, outcome=outcome,
            dwell_hrs=dwell_hrs, act_hrs=act_hrs,
            ever_prio=(act_bin >= 0).astype(float),
            penalty=penalty,
        )
    return data


def _fit_multinom_3(X, y_code, maxiter=85):
    """Fast L-BFGS-B 3-class multinomial logit (0=stay, 1=clr, 2=cut) with exact gradient."""
    p = X.shape[1]
    y1 = (y_code == 1).astype(float)
    y2 = (y_code == 2).astype(float)
    reg = 1e-4

    def nll_grad(theta):
        b1 = theta[:p]
        b2 = theta[p:]
        l1 = np.clip(X @ b1, -18.0, 18.0)
        l2 = np.clip(X @ b2, -18.0, 18.0)
        m = np.maximum(0.0, np.maximum(l1, l2))
        e0 = np.exp(-m)
        e1 = np.exp(l1 - m)
        e2 = np.exp(l2 - m)
        s = e0 + e1 + e2
        p1 = e1 / s
        p2 = e2 / s
        nll = -float(np.sum(y1 * l1 + y2 * l2 - (m + np.log(s)))) + 0.5 * reg * float(theta @ theta)
        g1 = X.T @ (p1 - y1) + reg * b1
        g2 = X.T @ (p2 - y2) + reg * b2
        return nll, np.concatenate([g1, g2])

    res = optimize.minimize(nll_grad, np.zeros(2 * p), jac=True, method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 1e-8})
    return res.x[:p], res.x[p:]


def _fit_bin_link(X, y, link="logit", maxiter=85):
    p = X.shape[1]
    reg = 1e-4

    def nll_grad(b):
        eta = np.clip(X @ b, -15.0, 15.0)
        if link == "logit":
            pr = _sigmoid(eta)
            nll = float(np.sum(np.logaddexp(0.0, eta) - y * eta)) + 0.5 * reg * float(b @ b)
            g = X.T @ (pr - y) + reg * b
        else:
            ee = np.exp(np.clip(eta, -12.0, 3.0))
            pr = np.clip(1.0 - np.exp(-ee), 1e-12, 1.0 - 1e-12)
            nll = -float(np.sum(y * np.log(pr) + (1.0 - y) * (-ee))) + 0.5 * reg * float(b @ b)
            d_eta = ee * (y * (1.0 - pr) / pr - (1.0 - y))
            g = -(X.T @ d_eta) + reg * b
        return nll, g

    res = optimize.minimize(nll_grad, np.zeros(p), jac=True, method="L-BFGS-B", options={"maxiter": maxiter, "ftol": 1e-8})
    return res.x


def _s1_expand_person_period(d, bin_hrs=4.0, mask=None):
    """Vectorized person-period expansion with exact fractional exposure in the activation bin."""
    idx = np.arange(len(d["year"])) if mask is None else np.flatnonzero(mask)
    n_bins = int(round(72.0 / bin_hrs))
    dh = d["dwell_hrs"][idx]
    ah = d["act_hrs"][idx]
    out = d["outcome"][idx]

    ex_b = np.where(out == 2, n_bins - 1, np.minimum(n_bins - 1, np.floor(dh / bin_hrs).astype(int)))
    ah_safe = np.where(np.isnan(ah), 9999.0, ah)

    lengths = ex_b + 1
    tot = int(np.sum(lengths))
    spell_pos = np.repeat(idx, lengths)
    starts = np.cumsum(lengths) - lengths
    k_vec = np.arange(tot) - np.repeat(starts, lengths)
    is_last = k_vec == (np.repeat(lengths, lengths) - 1)

    ah_rep = np.repeat(ah_safe, lengths)
    dh_rep = np.repeat(np.minimum(dh, 72.0), lengths)
    out_rep = np.repeat(out, lengths)
    # Exact share of time spent under PRIORITY_LANE inside bin k (eliminates coarse-bin immortal-time rounding)
    b_lo = k_vec * bin_hrs
    b_hi = np.minimum((k_vec + 1.0) * bin_hrs, dh_rep)
    b_dur = np.maximum(b_hi - b_lo, 1e-6)
    ap_vec = np.clip((b_hi - np.maximum(b_lo, ah_rep)) / b_dur, 0.0, 1.0)
    y_code = np.zeros(tot, dtype=int)
    y_code[is_last & (out_rep == 0)] = 1
    y_code[is_last & (out_rep == 1)] = 2
    return spell_pos, k_vec, ap_vec, y_code, n_bins


def _s1_predict_day0_dt(d, bin_hrs=4.0, link="multinom", spline_t=False, quad_w=False,
                        huber_pen=False, mask=None, W_ref_d=None):
    spell_pos, k_vec, ap_vec, y_code, n_bins = _s1_expand_person_period(d, bin_hrs=bin_hrs, mask=mask)
    ref = d if W_ref_d is None else W_ref_d
    N_ref = len(ref["year"])

    def build_t_feats(kv):
        if not spline_t:
            T = np.zeros((len(kv), n_bins))
            T[np.arange(len(kv)), kv] = 1.0
            return T
        t_s = (kv + 0.5) / n_bins
        cols = [np.ones(len(kv)), t_s, t_s ** 2, t_s ** 3]
        for kn in (0.25, 0.50, 0.75):
            cols.append(np.maximum(0.0, t_s - kn) ** 3)
        return np.column_stack(cols)

    def build_w_feats(src, ids):
        cols = [src["w1"][ids], src["w2"][ids], src["w3"][ids], src["w4"][ids]]
        if quad_w:
            cols += [src["w1"][ids] ** 2, src["w2"][ids] ** 2, src["w1"][ids] * src["w2"][ids]]
        return np.column_stack(cols)

    X = np.column_stack([build_t_feats(k_vec), build_w_feats(d, spell_pos), ap_vec])
    if link == "multinom":
        b1, b2 = _fit_multinom_3(X, y_code)
    else:
        b1 = _fit_bin_link(X, (y_code == 1).astype(float), link=link)
        b2 = _fit_bin_link(X, (y_code == 2).astype(float), link=link)

    m_tr = np.ones(len(d["year"]), dtype=bool) if mask is None else mask
    W_all_tr = np.column_stack([np.ones(len(d["year"])), d["w1"], d["w2"], d["w3"], d["w4"]])
    fit_fn = _huber_irls if huber_pen else _ols
    b_pcut = fit_fn(W_all_tr[m_tr & (d["outcome"] == 1)], d["penalty"][m_tr & (d["outcome"] == 1)])
    b_pext = fit_fn(W_all_tr[m_tr & (d["outcome"] == 2)], d["penalty"][m_tr & (d["outcome"] == 2)])

    ids_ref = np.arange(N_ref)
    W_ref_pen = np.column_stack([np.ones(N_ref), ref["w1"], ref["w2"], ref["w3"], ref["w4"]])
    mu_cut = W_ref_pen @ b_pcut
    mu_ext = W_ref_pen @ b_pext
    W_ref_hz = build_w_feats(ref, ids_ref)

    S = np.ones(N_ref)
    P_cut = np.zeros(N_ref)
    p_t = build_t_feats(np.zeros(1, dtype=int)).shape[1]
    for k in range(n_bins):
        tk = build_t_feats(np.full(1, k, dtype=int))[0]
        l1 = float(tk @ b1[:p_t]) + W_ref_hz @ b1[p_t:-1] + b1[-1]
        l2 = float(tk @ b2[:p_t]) + W_ref_hz @ b2[p_t:-1] + b2[-1]
        if link == "multinom":
            m = np.maximum(0.0, np.maximum(l1, l2))
            e0, e1, e2 = np.exp(-m), np.exp(l1 - m), np.exp(l2 - m)
            sm = e0 + e1 + e2
            h1, h2 = e1 / sm, e2 / sm
        else:
            if link == "logit":
                h1, h2 = _sigmoid(l1), _sigmoid(l2)
            else:
                h1 = 1.0 - np.exp(-np.exp(np.clip(l1, -12.0, 3.0)))
                h2 = 1.0 - np.exp(-np.exp(np.clip(l2, -12.0, 3.0)))
            tot_h = h1 + h2
            sc = np.where(tot_h > 0.98, 0.98 / np.maximum(tot_h, 1e-9), 1.0)
            h1, h2 = h1 * sc, h2 * sc
        P_cut += S * h2
        S *= np.maximum(1.0 - h1 - h2, 0.0)

    return float(np.mean(P_cut * mu_cut + S * mu_ext)), (b1, b2, b_pcut, b_pext, n_bins, p_t)


def _s1_ag_cox_td(d):
    spell_pos, k_vec, ap_vec, y_code, n_bins = _s1_expand_person_period(d, bin_hrs=4.0)
    Z = np.column_stack([d["w1"][spell_pos], d["w2"][spell_pos], d["w3"][spell_pos], d["w4"][spell_pos], ap_vec])
    p = Z.shape[1]

    def fit_cause_cox(ev_target):
        ev = (y_code == ev_target)
        bins_Z = [Z[k_vec == k] for k in range(n_bins)]
        bins_d = [int(np.sum(ev[k_vec == k])) for k in range(n_bins)]
        bins_Zev = [np.sum(Z[(k_vec == k) & ev], axis=0) for k in range(n_bins)]

        def nll_grad(b):
            val = 0.5 * 1e-4 * float(b @ b)
            grad = 1e-4 * b
            for k in range(n_bins):
                dk = bins_d[k]
                if dk == 0:
                    continue
                eta = np.clip(bins_Z[k] @ b, -15.0, 15.0)
                m = float(np.max(eta))
                ew = np.exp(eta - m)
                sw = float(np.sum(ew))
                val += -float(bins_Zev[k] @ b) + dk * (m + np.log(sw))
                grad += -bins_Zev[k] + dk * (bins_Z[k].T @ ew) / sw
            return val, grad

        b = optimize.minimize(nll_grad, np.zeros(p), jac=True, method="L-BFGS-B", options={"maxiter": 85}).x
        h0 = np.array([bins_d[k] / max(float(np.sum(np.exp(np.clip(bins_Z[k] @ b, -15.0, 15.0)))), 1e-12) for k in range(n_bins)])
        return b, h0

    b_clr, h0_clr = fit_cause_cox(1)
    b_cut, h0_cut = fit_cause_cox(2)
    N = len(d["year"])
    W_p = np.column_stack([np.ones(N), d["w1"], d["w2"], d["w3"], d["w4"]])
    b_pcut = _ols(W_p[d["outcome"] == 1], d["penalty"][d["outcome"] == 1])
    b_pext = _ols(W_p[d["outcome"] == 2], d["penalty"][d["outcome"] == 2])
    Z_day0 = np.column_stack([d["w1"], d["w2"], d["w3"], d["w4"], np.ones(N)])
    rc = np.exp(np.clip(Z_day0 @ b_clr, -15.0, 15.0))
    rk = np.exp(np.clip(Z_day0 @ b_cut, -15.0, 15.0))
    S = np.ones(N)
    P_cut = np.zeros(N)
    for k in range(n_bins):
        hc, hk = h0_clr[k] * rc, h0_cut[k] * rk
        tot = hc + hk
        P_cut += S * (1.0 - np.exp(-tot)) * np.where(tot > 1e-12, hk / tot, 0.0)
        S *= np.exp(-tot)
    return float(np.mean(P_cut * (W_p @ b_pcut) + S * (W_p @ b_pext)))


def _s1_pwe_td_mle(d):
    N = len(d["year"])
    knots = np.array([0.0, 12.0, 24.0, 36.0, 48.0, 60.0, 72.0])
    n_iv = len(knots) - 1
    rows_iv, rows_ap, rows_dt, rows_ev, rows_i = [], [], [], [], []
    dh = np.minimum(d["dwell_hrs"], 72.0)
    ah = d["act_hrs"]
    out = d["outcome"]
    for iv in range(n_iv):
        lo, hi = knots[iv], knots[iv + 1]
        m = dh > lo
        if not np.any(m):
            continue
        ii = np.flatnonzero(m)
        end_t = np.minimum(dh[ii], hi)
        a_t = ah[ii]
        has_split = (~np.isnan(a_t)) & (a_t > lo) & (a_t < end_t)
        already_act = (~np.isnan(a_t)) & (a_t <= lo)
        m_pre = (~has_split) & (~already_act)
        if np.any(m_pre):
            jj = ii[m_pre]
            rows_iv.append(np.full(len(jj), iv))
            rows_ap.append(np.zeros(len(jj)))
            rows_dt.append(end_t[m_pre] - lo)
            rows_ev.append(np.where((dh[jj] <= hi) & (out[jj] < 2), out[jj] + 1, 0))
            rows_i.append(jj)
        if np.any(already_act):
            jj = ii[already_act]
            rows_iv.append(np.full(len(jj), iv))
            rows_ap.append(np.ones(len(jj)))
            rows_dt.append(end_t[already_act] - lo)
            rows_ev.append(np.where((dh[jj] <= hi) & (out[jj] < 2), out[jj] + 1, 0))
            rows_i.append(jj)
        if np.any(has_split):
            jj = ii[has_split]
            rows_iv.append(np.full(len(jj), iv))
            rows_ap.append(np.zeros(len(jj)))
            rows_dt.append(a_t[has_split] - lo)
            rows_ev.append(np.zeros(len(jj), dtype=int))
            rows_i.append(jj)
            rows_iv.append(np.full(len(jj), iv))
            rows_ap.append(np.ones(len(jj)))
            rows_dt.append(end_t[has_split] - a_t[has_split])
            rows_ev.append(np.where((dh[jj] <= hi) & (out[jj] < 2), out[jj] + 1, 0))
            rows_i.append(jj)

    iv_v = np.concatenate(rows_iv)
    ap_v = np.concatenate(rows_ap)
    dt_v = np.maximum(np.concatenate(rows_dt), 1e-6)
    ev_v = np.concatenate(rows_ev)
    id_v = np.concatenate(rows_i)

    T = np.zeros((len(iv_v), n_iv))
    T[np.arange(len(iv_v)), iv_v] = 1.0
    X = np.column_stack([T, d["w1"][id_v], d["w2"][id_v], d["w3"][id_v], d["w4"][id_v], ap_v])
    p = X.shape[1]
    log_dt = np.log(dt_v)

    def fit_pois(target):
        y = (ev_v == target).astype(float)
        def nll_g(b):
            eta = np.clip(X @ b + log_dt, -15.0, 12.0)
            mu = np.exp(eta)
            return float(np.sum(mu - y * eta)) + 0.5 * 1e-4 * float(b @ b), X.T @ (mu - y) + 1e-4 * b
        return optimize.minimize(nll_g, np.zeros(p), jac=True, method="L-BFGS-B", options={"maxiter": 85}).x

    b_clr = fit_pois(1)
    b_cut = fit_pois(2)
    W_p = np.column_stack([np.ones(N), d["w1"], d["w2"], d["w3"], d["w4"]])
    b_pcut = _ols(W_p[out == 1], d["penalty"][out == 1])
    b_pext = _ols(W_p[out == 2], d["penalty"][out == 2])
    W_h = W_p[:, 1:]
    S = np.ones(N)
    P_cut = np.zeros(N)
    for iv in range(n_iv):
        dur = knots[iv + 1] - knots[iv]
        lam_c = np.exp(b_clr[iv] + W_h @ b_clr[n_iv:-1] + b_clr[-1]) * dur
        lam_k = np.exp(b_cut[iv] + W_h @ b_cut[n_iv:-1] + b_cut[-1]) * dur
        tot = lam_c + lam_k
        P_cut += S * (1.0 - np.exp(-tot)) * (lam_k / np.maximum(tot, 1e-12))
        S *= np.exp(-tot)
    return float(np.mean(P_cut * (W_p @ b_pcut) + S * (W_p @ b_pext)))


def _s1_ccw_dr(d, dt_fit):
    """Doubly-robust Clone-Censor-Weight (CCW) target-trial estimator anchored on dt_fit + Day-0 compliers."""
    b1, b2, b_pcut, b_pext, n_bins, p_t = dt_fit
    N = len(d["year"])
    W = np.column_stack([np.ones(N), d["w1"], d["w2"], d["w3"], d["w4"]])
    y_a0 = (d["act_bin"] == 0).astype(float)
    b_ps = _fit_bin_link(W, y_a0, link="logit")
    ps = np.clip(_sigmoid(W @ b_ps), 0.01, 0.99)
    W_h = W[:, 1:]
    S = np.ones(N)
    P_cut = np.zeros(N)
    for k in range(n_bins):
        l1 = b1[k] + W_h @ b1[p_t:-1] + b1[-1]
        l2 = b2[k] + W_h @ b2[p_t:-1] + b2[-1]
        m = np.maximum(0.0, np.maximum(l1, l2))
        e0, e1, e2 = np.exp(-m), np.exp(l1 - m), np.exp(l2 - m)
        sm = e0 + e1 + e2
        P_cut += S * (e2 / sm)
        S *= np.maximum(1.0 - (e1 + e2) / sm, 0.0)
    m_hat = P_cut * (W @ b_pcut) + S * (W @ b_pext)
    ipw_w = np.clip(y_a0 / ps, 0.0, 30.0)
    # Hajek-normalized doubly robust augmentation
    return float(np.mean(m_hat) + np.sum(ipw_w * (d["penalty"] - m_hat)) / max(np.sum(ipw_w), 1.0) * min(1.0, float(np.mean(ipw_w))))


def fit_step1_all(s1_data):
    est_names = [
        "dt_logit_4h", "dt_logit_6h", "dt_logit_8h", "dt_logit_12h",
        "dt_cloglog_4h", "dt_bin_logit_4h", "dt_spline_t", "ag_cox_td",
        "pwe_td_mle", "ccw_dr", "dt_quad_w", "dt_huber_pen",
    ]
    valid = {nm: {} for nm in est_names}
    traps = {k: {} for k in [
        "direct_final_lane", "rigorous_tlearner", "static_ipw", "static_gam_final",
        "ofs_pooled_td", "cutoff_landmark_48", "over_no_prio_std",
        "calibrated_day0_raw", "generous", "hedge",
    ]}
    diag = {}

    # Pooled time-dependent hazard (one_fact_shortcut: shares PRIORITY_LANE slope across all 7 terminals)
    all_X, all_y, all_X_tr, all_y_tr = [], [], [], []
    for i, g in enumerate(TERMINALS):
        d = s1_data[g]
        sp, kv, ap, yc, nb = _s1_expand_person_period(d, bin_hrs=4.0)
        fe = np.zeros((len(kv), len(TERMINALS)))
        fe[:, i] = 1.0
        T = np.zeros((len(kv), nb))
        T[np.arange(len(kv)), kv] = 1.0
        Xm = np.column_stack([fe, T[:, 1:], d["w1"][sp], d["w2"][sp], d["w3"][sp], d["w4"][sp], ap])
        all_X.append(Xm)
        all_y.append(yc)
        m_tr = d["year"][sp] <= 2025
        all_X_tr.append(Xm[m_tr])
        all_y_tr.append(yc[m_tr])
    b1_pool, b2_pool = _fit_multinom_3(np.vstack(all_X), np.concatenate(all_y), maxiter=70)
    b1_pool_tr, b2_pool_tr = _fit_multinom_3(np.vstack(all_X_tr), np.concatenate(all_y_tr), maxiter=70)

    f1_sq = {k: [] for k in ["golden", "rigorous_tlearner", "static_ipw", "direct_final_lane", "ofs_pooled_td", "over_no_prio_std"]}
    cv26_r2_static = []

    for i, g in enumerate(TERMINALS):
        d = s1_data[g]
        N = len(d["year"])
        # ---- 12 VALID ESTIMATORS ----
        valid["dt_logit_4h"][g], dt_fit = _s1_predict_day0_dt(d, bin_hrs=4.0, link="multinom")
        valid["dt_logit_6h"][g], _ = _s1_predict_day0_dt(d, bin_hrs=6.0, link="multinom")
        valid["dt_logit_8h"][g], _ = _s1_predict_day0_dt(d, bin_hrs=8.0, link="multinom")
        valid["dt_logit_12h"][g], _ = _s1_predict_day0_dt(d, bin_hrs=12.0, link="multinom")
        valid["dt_cloglog_4h"][g], _ = _s1_predict_day0_dt(d, bin_hrs=4.0, link="cloglog")
        valid["dt_bin_logit_4h"][g], _ = _s1_predict_day0_dt(d, bin_hrs=4.0, link="logit")
        valid["dt_spline_t"][g], _ = _s1_predict_day0_dt(d, bin_hrs=4.0, link="multinom", spline_t=True)
        valid["ag_cox_td"][g] = _s1_ag_cox_td(d)
        valid["pwe_td_mle"][g] = _s1_pwe_td_mle(d)
        valid["ccw_dr"][g] = _s1_ccw_dr(d, dt_fit)
        valid["dt_quad_w"][g], _ = _s1_predict_day0_dt(d, bin_hrs=4.0, link="multinom", quad_w=True)
        valid["dt_huber_pen"][g], _ = _s1_predict_day0_dt(d, bin_hrs=4.0, link="multinom", huber_pen=True)

        # ---- TRAPS ----
        m_p = d["ever_prio"] > 0.5
        W_lin = np.column_stack([np.ones(N), d["w1"], d["w2"], d["w3"], d["w4"]])
        W_q = np.column_stack([W_lin, d["w1"] ** 2, d["w2"] ** 2, d["w1"] * d["w2"], d["w1"] * d["w3"], d["w2"] * d["w4"]])

        traps["direct_final_lane"][g] = float(np.mean(d["penalty"][m_p]))
        b_tl = _ols(W_q[m_p], d["penalty"][m_p])
        traps["rigorous_tlearner"][g] = float(np.mean(W_q @ b_tl))

        b_ps_st = _fit_bin_link(W_q, d["ever_prio"], link="logit")
        ps_st = np.clip(_sigmoid(W_q @ b_ps_st), 0.05, 0.95)
        w_ipw = d["ever_prio"] / ps_st
        traps["static_ipw"][g] = float(np.sum(w_ipw * d["penalty"]) / np.sum(w_ipw))

        W_gam = np.column_stack([W_q, np.maximum(0.0, d["w1"]) ** 2, np.maximum(0.0, d["w2"]) ** 2])
        traps["static_gam_final"][g] = float(np.mean(W_gam @ _ols(W_gam[m_p], d["penalty"][m_p])))

        # One-fact shortcut: pooled time-dependent hazard (shared PRIORITY_LANE effect)
        b_pcut = _ols(W_lin[d["outcome"] == 1], d["penalty"][d["outcome"] == 1])
        b_pext = _ols(W_lin[d["outcome"] == 2], d["penalty"][d["outcome"] == 2])
        S_pl, P_pl = np.ones(N), np.zeros(N)
        W_h = W_lin[:, 1:]
        n_t = len(TERMINALS)
        for k in range(S1_BINS):
            t1_k = b1_pool[i] + (0.0 if k == 0 else b1_pool[n_t + k - 1])
            t2_k = b2_pool[i] + (0.0 if k == 0 else b2_pool[n_t + k - 1])
            l1 = t1_k + W_h @ b1_pool[n_t + S1_BINS - 1:-1] + b1_pool[-1]
            l2 = t2_k + W_h @ b2_pool[n_t + S1_BINS - 1:-1] + b2_pool[-1]
            m = np.maximum(0.0, np.maximum(l1, l2))
            e0, e1, e2 = np.exp(-m), np.exp(l1 - m), np.exp(l2 - m)
            sm = e0 + e1 + e2
            P_pl += S_pl * (e2 / sm)
            S_pl *= np.maximum(1.0 - (e1 + e2) / sm, 0.0)
        traps["ofs_pooled_td"][g] = float(np.mean(P_pl * (W_lin @ b_pcut) + S_pl * (W_lin @ b_pext)))

        traps["cutoff_landmark_48"][g] = float(np.mean(d["penalty"][(d["dwell_hrs"] >= 36.0) & m_p]))

        # Over-correction: no-PRIORITY_LANE / STANDARD baseline expected penalty
        b1_dt, b2_dt, _, _, nb_dt, pt_dt = dt_fit
        S_np, P_np = np.ones(N), np.zeros(N)
        for k in range(nb_dt):
            l1 = b1_dt[k] + W_h @ b1_dt[pt_dt:-1]
            l2 = b2_dt[k] + W_h @ b2_dt[pt_dt:-1]
            m = np.maximum(0.0, np.maximum(l1, l2))
            e0, e1, e2 = np.exp(-m), np.exp(l1 - m), np.exp(l2 - m)
            sm = e0 + e1 + e2
            P_np += S_np * (e2 / sm)
            S_np *= np.maximum(1.0 - (e1 + e2) / sm, 0.0)
        traps["over_no_prio_std"][g] = float(np.mean(P_np * (W_lin @ b_pcut) + S_np * (W_lin @ b_pext)))

        traps["calibrated_day0_raw"][g] = float(np.mean(d["penalty"][d["act_bin"] == 0]))
        traps["generous"][g] = traps["over_no_prio_std"][g]
        traps["hedge"][g] = 0.65 * traps["rigorous_tlearner"][g] + 0.35 * traps["ofs_pooled_td"][g]

        # ---- 2026 CHRONOLOGICAL FALSIFICATION (F1) ----
        tr = d["year"] <= 2025
        te = d["year"] == 2026
        X_st_all = np.column_stack([W_q, d["ever_prio"], d["ever_prio"] * d["w1"], d["ever_prio"] * d["w2"]])
        pr_st_te = X_st_all[te] @ _ols(X_st_all[tr], d["penalty"][tr])
        cv26_r2_static.append(1.0 - float(np.mean((d["penalty"][te] - pr_st_te) ** 2) / np.var(d["penalty"][te])))

        _, (b1_tr, b2_tr, bpc_tr, bpe_tr, nb_tr, pt_tr) = _s1_predict_day0_dt(d, bin_hrs=4.0, link="multinom", mask=tr)
        b_tl_p_tr = _ols(W_q[tr & m_p], d["penalty"][tr & m_p])
        b_ps_tr = _fit_bin_link(W_q[tr], d["ever_prio"][tr], link="logit")
        ps_tr = np.clip(_sigmoid(W_q[tr] @ b_ps_tr), 0.05, 0.95)
        ipw_p_tr = float(np.sum((d["ever_prio"][tr] / ps_tr) * d["penalty"][tr]) / np.sum(d["ever_prio"][tr] / ps_tr))
        dir_p_tr = float(np.mean(d["penalty"][tr & m_p]))

        idx_te = np.flatnonzero(te)
        sub = d["act_bin"][idx_te] == 0
        obs_pen = float(np.mean(d["penalty"][idx_te[sub]]))
        W_sub_l = W_lin[idx_te[sub]]
        Wh_sub = W_sub_l[:, 1:]
        mu_c_s, mu_e_s = W_sub_l @ bpc_tr, W_sub_l @ bpe_tr
        S_g, P_g = np.ones(np.sum(sub)), np.zeros(np.sum(sub))
        S_p, P_p = np.ones(np.sum(sub)), np.zeros(np.sum(sub))
        S_n, P_n = np.ones(np.sum(sub)), np.zeros(np.sum(sub))
        for k in range(S1_BINS):
            l1, l2 = b1_tr[k] + Wh_sub @ b1_tr[pt_tr:-1] + b1_tr[-1], b2_tr[k] + Wh_sub @ b2_tr[pt_tr:-1] + b2_tr[-1]
            m = np.maximum(0.0, np.maximum(l1, l2))
            e0, e1, e2 = np.exp(-m), np.exp(l1 - m), np.exp(l2 - m)
            sm = e0 + e1 + e2
            P_g += S_g * (e2 / sm)
            S_g *= np.maximum(1.0 - (e1 + e2) / sm, 0.0)

            t1k = b1_pool_tr[i] + (0.0 if k == 0 else b1_pool_tr[n_t + k - 1])
            t2k = b2_pool_tr[i] + (0.0 if k == 0 else b2_pool_tr[n_t + k - 1])
            l1p = t1k + Wh_sub @ b1_pool_tr[n_t + S1_BINS - 1:-1] + b1_pool_tr[-1]
            l2p = t2k + Wh_sub @ b2_pool_tr[n_t + S1_BINS - 1:-1] + b2_pool_tr[-1]
            mp = np.maximum(0.0, np.maximum(l1p, l2p))
            e0p, e1p, e2p = np.exp(-mp), np.exp(l1p - mp), np.exp(l2p - mp)
            smp = e0p + e1p + e2p
            P_p += S_p * (e2p / smp)
            S_p *= np.maximum(1.0 - (e1p + e2p) / smp, 0.0)

            l1n, l2n = b1_tr[k] + Wh_sub @ b1_tr[pt_tr:-1], b2_tr[k] + Wh_sub @ b2_tr[pt_tr:-1]
            mn = np.maximum(0.0, np.maximum(l1n, l2n))
            e0n, e1n, e2n = np.exp(-mn), np.exp(l1n - mn), np.exp(l2n - mn)
            smn = e0n + e1n + e2n
            P_n += S_n * (e2n / smn)
            S_n *= np.maximum(1.0 - (e1n + e2n) / smn, 0.0)

        f1_sq["golden"].append((float(np.mean(P_g * mu_c_s + S_g * mu_e_s)) - obs_pen) ** 2)
        f1_sq["rigorous_tlearner"].append((float(np.mean(W_q[idx_te[sub]] @ b_tl_p_tr)) - obs_pen) ** 2)
        f1_sq["static_ipw"].append((ipw_p_tr - obs_pen) ** 2)
        f1_sq["direct_final_lane"].append((dir_p_tr - obs_pen) ** 2)
        f1_sq["ofs_pooled_td"].append((float(np.mean(P_p * mu_c_s + S_p * mu_e_s)) - obs_pen) ** 2)
        f1_sq["over_no_prio_std"].append((float(np.mean(P_n * mu_c_s + S_n * mu_e_s)) - obs_pen) ** 2)

        diag[g] = dict(
            ever_prio_share=float(np.mean(m_p)),
            day0_prio_share=float(np.mean(d["act_bin"] == 0)),
            b_clr_dt=float(dt_fit[0][-1]),
            b_cut_dt=float(dt_fit[1][-1]),
            min_pen=float(np.min(d["penalty"])),
        )

    diag["F1_rmse"] = {k: float(np.sqrt(np.mean(v))) for k, v in f1_sq.items()}
    diag["cv26_mean_r2_static"] = float(np.mean(cv26_r2_static))
    return valid, traps, diag


# ==============================================================================
# STEP 2: Cross-Grain Balanced-History Opposite-Signed Curved Window Compression
# ==============================================================================
S2_N_AGREEMENTS = 600   # 600 contract-years per terminal (200/yr)
S2_EVENTS_PER_AGR = 10  # 6,000 turnaround events per terminal (42,000 total)
S2_CLASSES = ["EXPRESS_REEFER", "STANDARD_DOMESTIC", "HEAVY_BULK"]

S2_PARAMS = {
    "VAN-01": dict(hist_c=2.8, comp_2027=4.0,  mix_hist=(0.45, 0.10, 0.45), mix_2027=(0.45, 0.15, 0.40),
                   a_exp=120.0, a_std=125.0, a_blk=145.0, b1_exp=56.0, b2_exp=16.0, b1_std=8.0, b1_blk=-48.0, b2_blk=-7.0),
    "PRU-02": dict(hist_c=2.9, comp_2027=4.0,  mix_hist=(0.45, 0.10, 0.45), mix_2027=(0.45, 0.15, 0.40),
                   a_exp=82.0, a_std=87.0, a_blk=107.0, b1_exp=56.0, b2_exp=16.0, b1_std=8.0, b1_blk=-48.0, b2_blk=-7.0),
    # CGY-03 (S2 Trap Impostor): high historical (~230 hrs -> 104k), 2027 decompresses to -14.0% with 82% EXP -> ~115 hrs (52k)
    "CGY-03": dict(hist_c=3.0, comp_2027=-14.0, mix_hist=(0.46, 0.08, 0.46), mix_2027=(0.82, 0.10, 0.08),
                   a_exp=200.0, a_std=210.0, a_blk=238.0, b1_exp=96.0, b2_exp=14.0, b1_std=10.0, b1_blk=-84.0, b2_blk=-12.0),
    "WPG-04": dict(hist_c=2.8, comp_2027=4.0,  mix_hist=(0.45, 0.10, 0.45), mix_2027=(0.45, 0.15, 0.40),
                   a_exp=120.0, a_std=125.0, a_blk=145.0, b1_exp=56.0, b2_exp=16.0, b1_std=8.0, b1_blk=-48.0, b2_blk=-7.0),
    # TOR-05 (S2 True Wave-1 Winner): modest historical (~142 hrs -> 64k), 2027 compresses to +16.0% with 82% EXP -> ~290 hrs (130k)
    "TOR-05": dict(hist_c=2.9, comp_2027=16.0, mix_hist=(0.46, 0.08, 0.46), mix_2027=(0.82, 0.10, 0.08),
                   a_exp=98.0, a_std=108.0, a_blk=198.0, b1_exp=84.0, b2_exp=36.0, b1_std=10.0, b1_blk=-74.0, b2_blk=-10.0),
    # MTL-06 (Over-Correction Guard): +16.0% compression, 82% HEAVY_BULK -> true ~157 hrs (71k, Tot ~180k);
    # applying EXP slope uniformly blows it up to ~400 hrs (180k -> Wave 1!)
    "MTL-06": dict(hist_c=3.1, comp_2027=16.0, mix_hist=(0.46, 0.08, 0.46), mix_2027=(0.10, 0.08, 0.82),
                   a_exp=142.0, a_std=148.0, a_blk=292.0, b1_exp=86.0, b2_exp=30.0, b1_std=10.0, b1_blk=-76.0, b2_blk=-14.0),
    "HAL-07": dict(hist_c=2.9, comp_2027=4.0,  mix_hist=(0.45, 0.10, 0.45), mix_2027=(0.45, 0.15, 0.40),
                   a_exp=120.0, a_std=125.0, a_blk=145.0, b1_exp=56.0, b2_exp=16.0, b1_std=8.0, b1_blk=-48.0, b2_blk=-7.0),
}


def s2_analytical_truth(g):
    p = S2_PARAMS[g]
    c = p["comp_2027"] / 10.0
    m0 = p["a_exp"] + p["b1_exp"] * c + p["b2_exp"] * (c ** 2)
    m1 = p["a_std"] + p["b1_std"] * c + 4.0 * (c ** 2)
    m2 = p["a_blk"] + p["b1_blk"] * c + p["b2_blk"] * (c ** 2)
    return float(p["mix_2027"][0] * m0 + p["mix_2027"][1] * m1 + p["mix_2027"][2] * m2)


def simulate_step2(seed):
    rng = np.random.default_rng(seed)
    data = {}
    for g in TERMINALS:
        p = S2_PARAMS[g]
        M = S2_N_AGREEMENTS
        E = M * S2_EVENTS_PER_AGR
        agr_yr = np.repeat([2024, 2025, 2026], M // 3)
        agr_cls = rng.choice([0, 1, 2], size=M, p=p["mix_hist"])
        agr_comp = np.clip(rng.normal(p["hist_c"], 7.6, M), -19.0, 19.5)
        for yr in (2024, 2025, 2026):
            my = agr_yr == yr
            agr_comp[my] = np.clip(agr_comp[my] - np.mean(agr_comp[my]) + p["hist_c"], -19.0, 19.5)

        ev_agr = np.repeat(np.arange(M), S2_EVENTS_PER_AGR)
        ev_yr = agr_yr[ev_agr]
        ev_cls = agr_cls[ev_agr]
        ev_comp = agr_comp[ev_agr]
        c = ev_comp / 10.0

        w1 = rng.normal(0.0, 1.0, E)
        w2 = rng.normal(0.0, 1.0, E)

        mu = np.zeros(E)
        m0, m1, m2 = ev_cls == 0, ev_cls == 1, ev_cls == 2
        mu[m0] = p["a_exp"] + p["b1_exp"] * c[m0] + p["b2_exp"] * (c[m0] ** 2)
        mu[m1] = p["a_std"] + p["b1_std"] * c[m1] + 4.0 * (c[m1] ** 2)
        mu[m2] = p["a_blk"] + p["b1_blk"] * c[m2] + p["b2_blk"] * (c[m2] ** 2)
        mu += 8.5 * w1 + 11.0 * w2 + rng.normal(0.0, 14.0, E)
        y = np.maximum(22.0, mu)

        data[g] = dict(
            agr_yr=agr_yr, agr_cls=agr_cls, agr_comp=agr_comp,
            ev_agr=ev_agr, year=ev_yr, cls=ev_cls, comp=ev_comp,
            w1=w1, w2=w2, Y=y,
        )
    return data


def _s2_eval_class_model(d, p, basis="quad", method="ols", mask=None, by_agr=False):
    c27 = p["comp_2027"] / 10.0
    m = np.ones(len(d["Y"]), dtype=bool) if mask is None else mask
    w1_bar, w2_bar = float(np.mean(d["w1"])), float(np.mean(d["w2"]))

    def feat(c_v):
        if basis == "quad":
            return np.column_stack([np.ones(len(c_v)), c_v, c_v ** 2])
        if basis == "cubic":
            return np.column_stack([np.ones(len(c_v)), c_v, c_v ** 2, c_v ** 3])
        if basis == "hinge":
            return np.column_stack([np.ones(len(c_v)), c_v, np.maximum(0.0, c_v) ** 2, np.maximum(0.0, -c_v) ** 2])
        if basis == "bspline":
            cols = [np.ones(len(c_v)), c_v, c_v ** 2]
            for kn in (-0.8, 0.0, 0.8):
                cols.append(np.maximum(0.0, c_v - kn) ** 2)
            return np.column_stack(cols)
        if basis == "quartic":
            return np.column_stack([np.ones(len(c_v)), c_v, c_v ** 2, c_v ** 3, c_v ** 4])
        raise ValueError(basis)

    preds = []
    f27 = feat(np.array([c27]))[0]
    for ci in range(3):
        mc = m & (d["cls"] == ci)
        if by_agr:
            aids = np.unique(d["ev_agr"][mc])
            c_a = d["agr_comp"][aids] / 10.0
            y_a = np.array([np.mean(d["Y"][mc & (d["ev_agr"] == a)]) for a in aids])
            w1_a = np.array([np.mean(d["w1"][mc & (d["ev_agr"] == a)]) for a in aids])
            w2_a = np.array([np.mean(d["w2"][mc & (d["ev_agr"] == a)]) for a in aids])
            X = np.column_stack([feat(c_a), w1_a, w2_a])
            y = y_a
        else:
            X = np.column_stack([feat(d["comp"][mc] / 10.0), d["w1"][mc], d["w2"][mc]])
            y = d["Y"][mc]

        if method == "ols":
            b = _ols(X, y)
        elif method == "huber":
            b = _huber_irls(X, y)
        elif method == "ridge":
            pm = np.ones(X.shape[1], dtype=bool)
            pm[0] = False
            b = _ridge(X, y, alpha=1.2, pen_mask=pm)
        elif method == "local_quad":
            c_v = d["comp"][mc] / 10.0
            kw = np.exp(-0.5 * ((c_v - c27) / 0.85) ** 2)
            Xl = np.column_stack([np.ones(len(c_v)), c_v - c27, (c_v - c27) ** 2, d["w1"][mc], d["w2"][mc]])
            b = _ols(Xl, y, w=kw)
            preds.append(float(b[0] + b[3] * w1_bar + b[4] * w2_bar))
            continue
        elif method == "wls_invvar":
            b0 = _ols(X, y)
            r0 = np.abs(y - X @ b0)
            wk = 1.0 / np.maximum(r0 + 8.0, 8.0)
            b = _ols(X, y, w=wk)
        preds.append(float(f27 @ b[:-2] + b[-2] * w1_bar + b[-1] * w2_bar))

    return float(sum(p["mix_2027"][ci] * preds[ci] for ci in range(3))), preds


def fit_step2_all(s2_data):
    est_names = [
        "cls_quad_ols", "cls_cubic_ols", "cls_hinge_ols", "cls_bspline_ols",
        "cls_quartic_ols", "cls_quad_huber", "cls_bspline_ridge", "cls_quad_agr",
        "cls_cubic_agr", "cls_local_quad", "cls_quad_wls", "cls_recent_2526",
    ]
    valid = {nm: {} for nm in est_names}
    traps = {k: {} for k in [
        "direct_term_mean", "rigorous_cls_mix", "additive_lin_comp",
        "ofs_pooled_quad_nocls", "pooled_cls_lin_only", "over_apply_exp_all",
        "cutoff_high_comp_only", "calibrated_2026_mean", "generous", "hedge",
    ]}
    diag = {}
    f2_sq = {k: [] for k in ["golden", "rigorous_cls_mix", "additive_lin_comp", "ofs_pooled_quad_nocls", "direct_term_mean", "over_apply_exp_all"]}

    for g in TERMINALS:
        d = s2_data[g]
        p = S2_PARAMS[g]
        c = d["comp"] / 10.0
        c27 = p["comp_2027"] / 10.0
        w1_bar, w2_bar = float(np.mean(d["w1"])), float(np.mean(d["w2"]))

        valid["cls_quad_ols"][g], _ = _s2_eval_class_model(d, p, basis="quad", method="ols")
        valid["cls_cubic_ols"][g], _ = _s2_eval_class_model(d, p, basis="cubic", method="ols")
        valid["cls_hinge_ols"][g], _ = _s2_eval_class_model(d, p, basis="hinge", method="ols")
        valid["cls_bspline_ols"][g], _ = _s2_eval_class_model(d, p, basis="bspline", method="ols")
        valid["cls_quartic_ols"][g], _ = _s2_eval_class_model(d, p, basis="quartic", method="ols")
        valid["cls_quad_huber"][g], _ = _s2_eval_class_model(d, p, basis="quad", method="huber")
        valid["cls_bspline_ridge"][g], _ = _s2_eval_class_model(d, p, basis="bspline", method="ridge")
        valid["cls_quad_agr"][g], _ = _s2_eval_class_model(d, p, basis="quad", method="ols", by_agr=True)
        valid["cls_cubic_agr"][g], _ = _s2_eval_class_model(d, p, basis="cubic", method="ols", by_agr=True)
        valid["cls_local_quad"][g], _ = _s2_eval_class_model(d, p, basis="quad", method="local_quad")
        valid["cls_quad_wls"][g], _ = _s2_eval_class_model(d, p, basis="quad", method="wls_invvar")
        valid["cls_recent_2526"][g], _ = _s2_eval_class_model(d, p, basis="quad", method="ols", mask=(d["year"] >= 2025))

        traps["direct_term_mean"][g] = float(np.mean(d["Y"]))
        c_means = [float(np.mean(d["Y"][d["cls"] == ci])) for ci in range(3)]
        traps["rigorous_cls_mix"][g] = float(sum(p["mix_2027"][ci] * c_means[ci] for ci in range(3)))

        I0, I1, I2 = (d["cls"] == 0).astype(float), (d["cls"] == 1).astype(float), (d["cls"] == 2).astype(float)
        X_add = np.column_stack([I0, I1, I2, c, d["w1"], d["w2"]])
        b_add = _ols(X_add, d["Y"])
        traps["additive_lin_comp"][g] = float(
            sum(p["mix_2027"][ci] * b_add[ci] for ci in range(3)) + b_add[3] * c27 + b_add[4] * w1_bar + b_add[5] * w2_bar
        )

        X_pq = np.column_stack([I0, I1, I2, c, c ** 2, d["w1"], d["w2"]])
        b_pq = _ols(X_pq, d["Y"])
        traps["ofs_pooled_quad_nocls"][g] = float(
            sum(p["mix_2027"][ci] * b_pq[ci] for ci in range(3)) + b_pq[3] * c27 + b_pq[4] * (c27 ** 2) + b_pq[5] * w1_bar + b_pq[6] * w2_bar
        )

        preds_pl = []
        for ci in range(3):
            mc = d["cls"] == ci
            bl = _ols(np.column_stack([np.ones(np.sum(mc)), c[mc], d["w1"][mc], d["w2"][mc]]), d["Y"][mc])
            preds_pl.append(float(bl[0] + bl[1] * c27 + bl[2] * w1_bar + bl[3] * w2_bar))
        traps["pooled_cls_lin_only"][g] = float(sum(p["mix_2027"][ci] * preds_pl[ci] for ci in range(3)))

        mc0 = d["cls"] == 0
        b_exp = _ols(np.column_stack([np.ones(np.sum(mc0)), c[mc0], c[mc0] ** 2, d["w1"][mc0], d["w2"][mc0]]), d["Y"][mc0])
        c_shift_exp = b_exp[1] * (c27 - np.mean(c)) + b_exp[2] * (c27 ** 2 - np.mean(c ** 2))
        traps["over_apply_exp_all"][g] = float(traps["rigorous_cls_mix"][g] + c_shift_exp)

        m_cut = (d["comp"] >= 8.0) if p["comp_2027"] > 0 else (d["comp"] <= -8.0)
        traps["cutoff_high_comp_only"][g] = float(np.mean(d["Y"][m_cut]))
        traps["calibrated_2026_mean"][g] = float(np.mean(d["Y"][d["year"] == 2026]))
        traps["generous"][g] = traps["over_apply_exp_all"][g]
        traps["hedge"][g] = 0.65 * traps["rigorous_cls_mix"][g] + 0.35 * traps["ofs_pooled_quad_nocls"][g]

        # ---- 2026 CHRONOLOGICAL FALSIFICATION (F2) ----
        tr = d["year"] <= 2025
        b_gold_tr = {}
        for ci in range(3):
            mc = tr & (d["cls"] == ci)
            b_gold_tr[ci] = _ols(np.column_stack([np.ones(np.sum(mc)), c[mc], c[mc] ** 2, d["w1"][mc], d["w2"][mc]]), d["Y"][mc])
        c_means_tr = [float(np.mean(d["Y"][tr & (d["cls"] == ci)])) for ci in range(3)]
        t_mean_tr = float(np.mean(d["Y"][tr]))
        b_add_tr = _ols(X_add[tr], d["Y"][tr])
        b_pq_tr = _ols(X_pq[tr], d["Y"][tr])
        mc0_tr = tr & (d["cls"] == 0)
        b_exp_tr = _ols(np.column_stack([np.ones(np.sum(mc0_tr)), c[mc0_tr], c[mc0_tr] ** 2, d["w1"][mc0_tr], d["w2"][mc0_tr]]), d["Y"][mc0_tr])
        c_tr_m, c2_tr_m = float(np.mean(c[tr])), float(np.mean(c[tr] ** 2))

        tail_agrs = np.flatnonzero((d["agr_yr"] == 2026) & (np.abs(d["agr_comp"]) >= 10.0))
        for aid in tail_agrs:
            ma = d["ev_agr"] == aid
            ci = int(d["agr_cls"][aid])
            ca = float(d["agr_comp"][aid]) / 10.0
            w1a, w2a = float(np.mean(d["w1"][ma])), float(np.mean(d["w2"][ma]))
            obs_a = float(np.mean(d["Y"][ma]))
            bg = b_gold_tr[ci]
            f2_sq["golden"].append((float(bg[0] + bg[1] * ca + bg[2] * (ca ** 2) + bg[3] * w1a + bg[4] * w2a) - obs_a) ** 2)
            f2_sq["rigorous_cls_mix"].append((c_means_tr[ci] - obs_a) ** 2)
            f2_sq["additive_lin_comp"].append((float(b_add_tr[ci] + b_add_tr[3] * ca + b_add_tr[4] * w1a + b_add_tr[5] * w2a) - obs_a) ** 2)
            f2_sq["ofs_pooled_quad_nocls"].append((float(b_pq_tr[ci] + b_pq_tr[3] * ca + b_pq_tr[4] * (ca ** 2) + b_pq_tr[5] * w1a + b_pq_tr[6] * w2a) - obs_a) ** 2)
            f2_sq["direct_term_mean"].append((t_mean_tr - obs_a) ** 2)
            f2_sq["over_apply_exp_all"].append((float(c_means_tr[ci] + b_exp_tr[1] * (ca - c_tr_m) + b_exp_tr[2] * (ca ** 2 - c2_tr_m)) - obs_a) ** 2)

        yr_means = [float(np.mean(d["Y"][d["year"] == yr])) for yr in (2024, 2025, 2026)]
        diag[g] = dict(
            hist_comp_mean=float(np.mean(d["agr_comp"])),
            yr_mean_span=float(max(yr_means) - min(yr_means)),
            beta_add_pooled=float(b_add[3]),
            beta_pq_c=float(b_pq[3]),
            beta_pq_c2=float(b_pq[4]),
            min_Y=float(np.min(d["Y"])),
        )

    diag["F2_rmse"] = {k: float(np.sqrt(np.mean(v))) for k, v in f2_sq.items()}
    return valid, traps, diag


# ==============================================================================
# STEP 3: Multi-Window 3x3 Cross-Price Substitution & Dual-Turn Complementarity
# ==============================================================================
S3_DAYS = 1096  # 2024-01-01 to 2026-12-31 (daily x 3 windows x 7 terminals = 23,016 rows)
S3_WINDOWS = ["PEAK_DAY", "EVENING", "OVERNIGHT"]

# Asymmetric simultaneous 2027 surcharge shifts + asymmetric adjacent-window cross-elasticity matrix E
# so BOTH single-window own-price, aggregate mean-fee, AND lockstep-sim-only regressions fail!
S3_PARAMS = {
    # Share-weighted Slutsky symmetry holds on every terminal: base_v[k] * E[k, j] == base_v[j] * E[j, k]
    "VAN-01": dict(
        base_v=(440.0, 320.0, 240.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(60.0, 44.1, 31.4),
        E=((-1.85, 0.20, 0.10), (0.2750, -1.80, 0.10), (0.1833, 0.1333, -1.75)),
    ),
    "PRU-02": dict(
        base_v=(440.0, 320.0, 240.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(60.0, 44.1, 31.4),
        E=((-1.85, 0.20, 0.10), (0.2750, -1.80, 0.10), (0.1833, 0.1333, -1.75)),
    ),
    "CGY-03": dict(
        base_v=(440.0, 320.0, 240.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(60.0, 44.1, 31.4),
        E=((-1.85, 0.20, 0.10), (0.2750, -1.80, 0.10), (0.1833, 0.1333, -1.75)),
    ),
    # WPG-04 (S3 Trap Impostor): STRONG SUBSTITUTES, asymmetric hike (+36% PEAK, +22% EVE, +4% NIGHT)
    # Own-price predicts massive drop (~440 TEU -> 110k Wave 1!); true 3x3 ~188 TEU (47k Wave 2!)
    "WPG-04": dict(
        base_v=(460.0, 320.0, 220.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(68.0, 46.4, 29.1),
        E=((-2.75, 1.28, 0.36), (1.8400, -2.85, 0.38), (0.7527, 0.5527, -2.25)),
    ),
    "TOR-05": dict(
        base_v=(440.0, 320.0, 240.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(60.0, 44.1, 31.4),
        E=((-1.85, 0.20, 0.10), (0.2750, -1.80, 0.10), (0.1833, 0.1333, -1.75)),
    ),
    # MTL-06 (Over-Correction Guard): mild substitutes, asymmetric shift (+34% PEAK, +24% EVE, -6% NIGHT)
    # True 3x3 ~198 TEU (49.5k Wave 2); applying HAL-07 negative complementarity pushes it ~490 TEU (122k Wave 1!)
    "MTL-06": dict(
        base_v=(460.0, 320.0, 220.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(67.0, 47.1, 26.3),
        E=((-1.80, 0.40, 0.14), (0.5750, -1.70, 0.14), (0.2927, 0.2036, -1.55)),
    ),
    # HAL-07 (S3 True Wave-1 Winner): DUAL-TURN COMPLEMENTS, asymmetric hike (+36% PEAK, +24% EVE, +4% NIGHT)
    # Own-price predicts small drop (~208 TEU -> 52k Wave 2); true 3x3 ~436 TEU (109k Wave 1!)
    "HAL-07": dict(
        base_v=(460.0, 320.0, 220.0), base_fee=(50.0, 38.0, 28.0), plan_fee=(68.0, 47.1, 29.1),
        E=((-1.10, -1.04, -0.34), (-1.4950, -1.06, -0.32), (-0.7109, -0.4655, -1.02)),
    ),
}


def s3_analytical_truth(g):
    p = S3_PARAMS[g]
    bv = np.array(p["base_v"], dtype=float)
    bf = np.array(p["base_fee"], dtype=float)
    pf = np.array(p["plan_fee"], dtype=float)
    E = np.array(p["E"], dtype=float)
    lp = np.log(pf / bf)
    vp = bv * np.exp(E @ lp)
    return float(1000.0 * (np.sum(bv) - np.sum(vp)) / np.sum(bv))


def simulate_step3(seed):
    rng = np.random.default_rng(seed)
    data = {}
    days = np.arange(S3_DAYS)
    year = np.where(days < 366, 2024, np.where(days < 731, 2025, 2026))
    sin_y = np.sin(2.0 * np.pi * days / 365.25)
    cos_y = np.cos(2.0 * np.pi * days / 365.25)

    for g in TERMINALS:
        p = S3_PARAMS[g]
        bf = np.array(p["base_fee"], dtype=float)
        log_mult = np.zeros((S3_DAYS, 3))
        for k in range(3):
            pos = 0
            while pos < 996:
                dur = int(rng.integers(24, 44))
                end = min(pos + dur, 996)
                log_mult[pos:end, k] = rng.uniform(-0.20, 0.20)
                pos = end
        # Last 100 days of 2026: 6 x 12-day lockstep simultaneous multi-window episodes (exact collinearity along (1,1,1))
        sim_mask = np.zeros(S3_DAYS, dtype=bool)
        sim_steps = [0.12, -0.10, 0.14, -0.11, 0.13, -0.09]
        for idx_ep, st in enumerate(sim_steps):
            s0 = 996 + idx_ep * 15
            s1 = min(s0 + 12, S3_DAYS)
            log_mult[s0:s1, :] = st
            sim_mask[s0:s1] = True

        fees = np.round(bf[None, :] * np.exp(log_mult) * 10.0) / 10.0
        lp = np.log(fees / bf[None, :])
        E = np.array(p["E"], dtype=float)
        freight = rng.normal(0.0, 1.0, S3_DAYS)
        holiday = (rng.random(S3_DAYS) < 0.04).astype(float)

        bv = np.array(p["base_v"], dtype=float)
        log_v = np.zeros((S3_DAYS, 3))
        for k in range(3):
            log_v[:, k] = (
                np.log(bv[k]) + lp @ E[k, :]
                + 0.14 * freight - 0.22 * holiday + 0.07 * sin_y + 0.05 * cos_y
                + rng.normal(0.0, 0.045, S3_DAYS)
            )
        vol = np.maximum(15.0, np.exp(log_v))
        data[g] = dict(
            days=days, year=year, sin_y=sin_y, cos_y=cos_y,
            freight=freight, holiday=holiday, sim_mask=sim_mask,
            fees=fees, vol=vol,
        )
    return data


def _s3_diversion_from_B(B_mat, intercepts, theta_W, W_mean, base_fee, plan_fee):
    v_base = np.exp(intercepts + B_mat @ np.log(base_fee) + theta_W @ W_mean)
    v_plan = np.exp(intercepts + B_mat @ np.log(plan_fee) + theta_W @ W_mean)
    Vb, Vp = float(np.sum(v_base)), float(np.sum(v_plan))
    return 1000.0 * max(Vb - Vp, 0.0) / max(Vb, 1e-9)


def _s3_fit_mv_3p(d, p, method="ols", mask=None, quad_w=False):
    m = np.ones(S3_DAYS, dtype=bool) if mask is None else mask
    lp = np.log(d["fees"][m])
    lv = np.log(d["vol"][m])
    bf = np.array(p["base_fee"], dtype=float)
    pf = np.array(p["plan_fee"], dtype=float)
    W_cols = [d["freight"][m], d["holiday"][m], d["sin_y"][m], d["cos_y"][m]]
    W_all_cols = [d["freight"], d["holiday"], d["sin_y"], d["cos_y"]]
    if quad_w:
        W_cols += [d["freight"][m] ** 2, np.sin(4.0 * np.pi * d["days"][m] / 365.25)]
        W_all_cols += [d["freight"] ** 2, np.sin(4.0 * np.pi * d["days"] / 365.25)]
    if method == "quarterly_fe":
        q_idx = np.minimum(11, (d["days"] // 92).astype(int))
        for q in range(1, 12):
            W_cols.append((q_idx[m] == q).astype(float))
            W_all_cols.append((q_idx == q).astype(float))
    W = np.column_stack(W_cols)
    W_mean = np.mean(np.column_stack(W_all_cols), axis=0)
    n_w = W.shape[1]

    if method == "first_diff":
        X = np.column_stack([np.diff(lp, axis=0), np.diff(W, axis=0)])
        B_mat, th_W, a_vec = np.zeros((3, 3)), np.zeros((3, n_w)), np.zeros(3)
        d_lv = np.diff(lv, axis=0)
        for k in range(3):
            b = _ols(X, d_lv[:, k])
            B_mat[k, :], th_W[k, :] = b[:3], b[3:]
            a_vec[k] = float(np.mean(lv[:, k] - lp @ B_mat[k, :] - W @ th_W[k, :]))
        return _s3_diversion_from_B(B_mat, a_vec, th_W, W_mean, bf, pf), (B_mat, a_vec, th_W)

    X = np.column_stack([np.ones(np.sum(m)), lp, W])
    B_mat, th_W, a_vec = np.zeros((3, 3)), np.zeros((3, n_w)), np.zeros(3)

    for k in range(3):
        if method in ("ols", "sur", "sym_cross", "quarterly_fe"):
            b = _ols(X, lv[:, k])
        elif method == "wls_vol":
            b = _ols(X, lv[:, k], w=d["vol"][m, k])
        elif method == "huber":
            b = _huber_irls(X, lv[:, k])
        elif method == "ridge":
            pm = np.ones(X.shape[1], dtype=bool)
            pm[0] = False
            b = _ridge(X, lv[:, k], alpha=0.05, pen_mask=pm)
        elif method in ("poisson", "gamma"):
            yk = d["vol"][m, k]
            b0 = _ols(X, lv[:, k])
            def nll_g(th):
                eta = np.clip(X @ th, 0.5, 9.0)
                mu = np.exp(eta)
                if method == "poisson":
                    return float(np.sum(mu - yk * eta)) + 0.5 * 1e-4 * float(th @ th), X.T @ (mu - yk) + 1e-4 * th
                return float(np.sum(yk / mu + eta)) + 0.5 * 1e-4 * float(th @ th), X.T @ (1.0 - yk / mu) + 1e-4 * th
            b = optimize.minimize(nll_g, b0, jac=True, method="L-BFGS-B", options={"maxiter": 100}).x
        a_vec[k], B_mat[k, :], th_W[k, :] = b[0], b[1:4], b[4:]

    if method == "sur":
        for k in range(3):
            wk = 1.0 / np.maximum(0.5 + 0.5 * (d["vol"][m, k] / np.mean(d["vol"][m, k])), 0.25)
            b = _ols(X, lv[:, k], w=wk)
            a_vec[k], B_mat[k, :], th_W[k, :] = b[0], b[1:4], b[4:]
    elif method == "sym_cross":
        sh = np.mean(d["vol"][m], axis=0)
        sh = sh / np.sum(sh)
        for k in range(3):
            for j in range(k + 1, 3):
                avg_s = 0.5 * (sh[k] * B_mat[k, j] + sh[j] * B_mat[j, k])
                B_mat[k, j], B_mat[j, k] = avg_s / sh[k], avg_s / sh[j]
        for k in range(3):
            a_vec[k] = float(np.mean(lv[:, k] - lp @ B_mat[k, :] - W @ th_W[k, :]))

    return _s3_diversion_from_B(B_mat, a_vec, th_W, W_mean, bf, pf), (B_mat, a_vec, th_W)


def fit_step3_all(s3_data):
    est_names = [
        "mv_log_ols", "sur_log", "poisson_glm_3p", "gamma_glm_3p",
        "mv_huber_3p", "mv_ridge_3p", "first_diff_3p", "sym_cross_3p",
        "wls_vol_3p", "quarterly_fe_3p", "quad_ctrl_3p", "recent_2526_3p",
    ]
    valid = {nm: {} for nm in est_names}
    traps = {k: {} for k in [
        "direct_own_price", "rigorous_own_quad", "own_poisson_glm",
        "ofs_pooled_cross", "agg_mean_fee", "over_apply_hal_comp",
        "calibrated_sim_only", "cutoff_peak_only", "generous", "hedge",
    ]}
    diag = {}

    all_X_pl, all_y_pl, all_X_pl_tr, all_y_pl_tr = [], [], [], []
    for i, g in enumerate(TERMINALS):
        d = s3_data[g]
        lp, lv = np.log(d["fees"]), np.log(d["vol"])
        W = np.column_stack([d["freight"], d["holiday"], d["sin_y"], d["cos_y"]])
        tr_m = d["year"] <= 2025
        for k in range(3):
            other_lp = np.sum(lp, axis=1) - lp[:, k]
            fe = np.zeros((S3_DAYS, 21))
            fe[:, i * 3 + k] = 1.0
            own_c = np.zeros((S3_DAYS, 7))
            own_c[:, i] = lp[:, k]
            X_row = np.column_stack([fe, own_c, other_lp, W])
            all_X_pl.append(X_row)
            all_y_pl.append(lv[:, k])
            all_X_pl_tr.append(X_row[tr_m])
            all_y_pl_tr.append(lv[tr_m, k])
    b_pl_cross = _ols(np.vstack(all_X_pl), np.concatenate(all_y_pl))
    b_pl_cross_tr = _ols(np.vstack(all_X_pl_tr), np.concatenate(all_y_pl_tr))

    f3_sq = {k: [] for k in ["golden", "rigorous_own_quad", "direct_own_price", "ofs_pooled_cross", "agg_mean_fee", "over_apply_hal_comp"]}
    own_r2_list, own_t_list = [], []

    _, (B_hal_full, _, _) = _s3_fit_mv_3p(s3_data["HAL-07"], S3_PARAMS["HAL-07"], method="ols")
    _, (B_hal_tr, _, _) = _s3_fit_mv_3p(s3_data["HAL-07"], S3_PARAMS["HAL-07"], method="ols", mask=(s3_data["HAL-07"]["year"] <= 2025))

    for i, g in enumerate(TERMINALS):
        d = s3_data[g]
        p = S3_PARAMS[g]
        bf, pf = np.array(p["base_fee"], dtype=float), np.array(p["plan_fee"], dtype=float)
        lp, lv = np.log(d["fees"]), np.log(d["vol"])
        W = np.column_stack([d["freight"], d["holiday"], d["sin_y"], d["cos_y"]])
        W_mean = np.mean(W, axis=0)

        valid["mv_log_ols"][g], (B_g, _, _) = _s3_fit_mv_3p(d, p, method="ols")
        valid["sur_log"][g], _ = _s3_fit_mv_3p(d, p, method="sur")
        valid["poisson_glm_3p"][g], _ = _s3_fit_mv_3p(d, p, method="poisson")
        valid["gamma_glm_3p"][g], _ = _s3_fit_mv_3p(d, p, method="gamma")
        valid["mv_huber_3p"][g], _ = _s3_fit_mv_3p(d, p, method="huber")
        valid["mv_ridge_3p"][g], _ = _s3_fit_mv_3p(d, p, method="ridge")
        valid["first_diff_3p"][g], _ = _s3_fit_mv_3p(d, p, method="first_diff")
        valid["sym_cross_3p"][g], _ = _s3_fit_mv_3p(d, p, method="sym_cross")
        valid["wls_vol_3p"][g], _ = _s3_fit_mv_3p(d, p, method="wls_vol")
        valid["quarterly_fe_3p"][g], _ = _s3_fit_mv_3p(d, p, method="quarterly_fe")
        valid["quad_ctrl_3p"][g], _ = _s3_fit_mv_3p(d, p, method="ols", quad_w=True)
        valid["recent_2526_3p"][g], _ = _s3_fit_mv_3p(d, p, method="ols", mask=(d["year"] >= 2025))

        # Traps
        B_own, a_own, th_own = np.zeros((3, 3)), np.zeros(3), np.zeros((3, 4))
        for k in range(3):
            Xk = np.column_stack([np.ones(S3_DAYS), lp[:, k], W])
            bk = _ols(Xk, lv[:, k])
            a_own[k], B_own[k, k], th_own[k, :] = bk[0], bk[1], bk[2:]
            rk = lv[:, k] - Xk @ bk
            own_r2_list.append(1.0 - float(np.var(rk) / np.var(lv[:, k])))
            sek = float(np.sqrt((float(rk @ rk) / (S3_DAYS - Xk.shape[1])) * np.linalg.inv(Xk.T @ Xk)[1, 1]))
            own_t_list.append(abs(float(bk[1])) / sek)
        traps["direct_own_price"][g] = _s3_diversion_from_B(B_own, a_own, th_own, W_mean, bf, pf)

        W_q = np.column_stack([W, d["freight"] ** 2, np.sin(4.0 * np.pi * d["days"] / 365.25)])
        W_q_m = np.mean(W_q, axis=0)
        B_oq, a_oq, th_oq = np.zeros((3, 3)), np.zeros(3), np.zeros((3, W_q.shape[1]))
        for k in range(3):
            Xk = np.column_stack([np.ones(S3_DAYS), lp[:, k], W_q])
            bk = _ols(Xk, lv[:, k])
            a_oq[k], B_oq[k, k], th_oq[k, :] = bk[0], bk[1], bk[2:]
        traps["rigorous_own_quad"][g] = _s3_diversion_from_B(B_oq, a_oq, th_oq, W_q_m, bf, pf)

        B_op, a_op, th_op = np.zeros((3, 3)), np.zeros(3), np.zeros((3, 4))
        for k in range(3):
            Xk = np.column_stack([np.ones(S3_DAYS), lp[:, k], W])
            yk = d["vol"][:, k]
            b0 = _ols(Xk, lv[:, k])
            def nll_p(th):
                eta = np.clip(Xk @ th, 0.5, 9.0)
                mu = np.exp(eta)
                return float(np.sum(mu - yk * eta)) + 0.5 * 1e-4 * float(th @ th), Xk.T @ (mu - yk) + 1e-4 * th
            bk = optimize.minimize(nll_p, b0, jac=True, method="L-BFGS-B", options={"maxiter": 90}).x
            a_op[k], B_op[k, k], th_op[k, :] = bk[0], bk[1], bk[2:]
        traps["own_poisson_glm"][g] = _s3_diversion_from_B(B_op, a_op, th_op, W_mean, bf, pf)

        B_pl = np.full((3, 3), float(b_pl_cross[28]))
        np.fill_diagonal(B_pl, float(b_pl_cross[21 + i]))
        a_pl = np.array([float(b_pl_cross[i * 3 + k]) for k in range(3)])
        th_pl = np.tile(b_pl_cross[29:], (3, 1))
        traps["ofs_pooled_cross"][g] = _s3_diversion_from_B(B_pl, a_pl, th_pl, W_mean, bf, pf)

        tot_v = np.sum(d["vol"], axis=1)
        mean_lp = np.mean(lp, axis=1)
        b_ag = _ols(np.column_stack([np.ones(S3_DAYS), mean_lp, W]), np.log(tot_v))
        vb_ag = float(np.exp(b_ag[0] + b_ag[1] * np.mean(np.log(bf)) + b_ag[2:] @ W_mean))
        vp_ag = float(np.exp(b_ag[0] + b_ag[1] * np.mean(np.log(pf)) + b_ag[2:] @ W_mean))
        traps["agg_mean_fee"][g] = 1000.0 * max(vb_ag - vp_ag, 0.0) / max(vb_ag, 1e-9)

        # Over-correction: copy HAL-07's off-diagonal complementarity matrix onto every terminal
        B_ov = B_hal_full.copy()
        for k in range(3):
            B_ov[k, k] = B_own[k, k]
        a_ov = np.array([float(np.mean(lv[:, k] - lp @ B_ov[k, :] - W @ th_own[k, :])) for k in range(3)])
        traps["over_apply_hal_comp"][g] = _s3_diversion_from_B(B_ov, a_ov, th_own, W_mean, bf, pf)

        # Calibrated ONLY on the 72 lockstep simultaneous days in late 2026 (collinear along (1,1,1)!)
        m_sim = d["sim_mask"]
        traps["calibrated_sim_only"][g], _ = _s3_fit_mv_3p(d, p, method="ols", mask=m_sim)

        pk_drop = 1.0 - float(np.exp(B_own[0, 0] * np.log(pf[0] / bf[0])))
        traps["cutoff_peak_only"][g] = 1000.0 * max(pk_drop, 0.0)
        traps["generous"][g] = traps["over_apply_hal_comp"][g]
        traps["hedge"][g] = 0.65 * traps["rigorous_own_quad"][g] + 0.35 * traps["ofs_pooled_cross"][g]

        # ---- 2026 CHRONOLOGICAL FALSIFICATION (F3) ----
        tr = d["year"] <= 2025
        te_sim = d["sim_mask"]
        _, (B_tr, a_tr, th_tr) = _s3_fit_mv_3p(d, p, method="ols", mask=tr)
        B_own_tr, a_own_tr, th_own_tr = np.zeros((3, 3)), np.zeros(3), np.zeros((3, 4))
        for k in range(3):
            bk = _ols(np.column_stack([np.ones(np.sum(tr)), lp[tr, k], W[tr]]), lv[tr, k])
            a_own_tr[k], B_own_tr[k, k], th_own_tr[k, :] = bk[0], bk[1], bk[2:]
        B_oq_tr, a_oq_tr, th_oq_tr = np.zeros((3, 3)), np.zeros(3), np.zeros((3, W_q.shape[1]))
        for k in range(3):
            bk = _ols(np.column_stack([np.ones(np.sum(tr)), lp[tr, k], W_q[tr]]), lv[tr, k])
            a_oq_tr[k], B_oq_tr[k, k], th_oq_tr[k, :] = bk[0], bk[1], bk[2:]
        B_pl_tr = np.full((3, 3), float(b_pl_cross_tr[28]))
        np.fill_diagonal(B_pl_tr, float(b_pl_cross_tr[21 + i]))
        a_pl_tr = np.array([float(b_pl_cross_tr[i * 3 + k]) for k in range(3)])
        th_pl_tr = np.tile(b_pl_cross_tr[29:], (3, 1))
        b_ag_tr = _ols(np.column_stack([np.ones(np.sum(tr)), mean_lp[tr], W[tr]]), np.log(tot_v[tr]))
        B_ov_tr = B_hal_tr.copy()
        for k in range(3):
            B_ov_tr[k, k] = B_own_tr[k, k]
        a_ov_tr = np.array([float(np.mean(lv[tr, k] - lp[tr] @ B_ov_tr[k, :] - W[tr] @ th_own_tr[k, :])) for k in range(3)])

        obs_te = np.sum(d["vol"][te_sim], axis=1)
        scale_1k = 1000.0 / float(np.mean(tot_v[tr]))

        def _pred_tot(Bm, av, thv, W_use):
            return np.sum(np.exp(av[None, :] + lp[te_sim] @ Bm.T + W_use @ thv.T), axis=1)

        pr_g = _pred_tot(B_tr, a_tr, th_tr, W[te_sim])
        pr_o = _pred_tot(B_own_tr, a_own_tr, th_own_tr, W[te_sim])
        pr_oq = _pred_tot(B_oq_tr, a_oq_tr, th_oq_tr, W_q[te_sim])
        pr_pl = _pred_tot(B_pl_tr, a_pl_tr, th_pl_tr, W[te_sim])
        pr_ag = np.exp(b_ag_tr[0] + b_ag_tr[1] * mean_lp[te_sim] + W[te_sim] @ b_ag_tr[2:])
        pr_ov = _pred_tot(B_ov_tr, a_ov_tr, th_own_tr, W[te_sim])

        for ep in range(6):
            sl = slice(ep * 12, (ep + 1) * 12)
            o_ep = float(np.mean(obs_te[sl])) * scale_1k
            f3_sq["golden"].append((float(np.mean(pr_g[sl])) * scale_1k - o_ep) ** 2)
            f3_sq["direct_own_price"].append((float(np.mean(pr_o[sl])) * scale_1k - o_ep) ** 2)
            f3_sq["rigorous_own_quad"].append((float(np.mean(pr_oq[sl])) * scale_1k - o_ep) ** 2)
            f3_sq["ofs_pooled_cross"].append((float(np.mean(pr_pl[sl])) * scale_1k - o_ep) ** 2)
            f3_sq["agg_mean_fee"].append((float(np.mean(pr_ag[sl])) * scale_1k - o_ep) ** 2)
            f3_sq["over_apply_hal_comp"].append((float(np.mean(pr_ov[sl])) * scale_1k - o_ep) ** 2)

        diag[g] = dict(
            own_eta=float(np.mean(np.diag(B_g))),
            cross_eta=float(np.mean([B_g[k, j] for k in range(3) for j in range(3) if k != j])),
            min_vol=float(np.min(d["vol"])),
        )

    diag["F3_rmse"] = {k: float(np.sqrt(np.mean(v))) for k, v in f3_sq.items()}
    diag["own_mean_r2"] = float(np.mean(own_r2_list))
    diag["own_min_t"] = float(np.min(own_t_list))
    return valid, traps, diag


def combine(s1, s2, s3):
    return {g: W1 * s1[g] + W2 * s2[g] + W3 * s3[g] for g in TERMINALS}


def wave1_call(tot):
    order = sorted(TERMINALS, key=lambda g: (-tot[g], g))
    chosen = []
    used = 0
    for g in order:
        if used + CREW_WEEKS[g] <= WAVE1_CAP_WEEKS:
            chosen.append(g)
            used += CREW_WEEKS[g]
    return tuple(sorted(chosen))


def _band_v6(gold, fam):
    lo0, hi0 = min(fam + [gold]), max(fam + [gold])
    b0 = lo0 - 0.25 * (hi0 - lo0)
    b1 = hi0 + 0.25 * (hi0 - lo0)
    lo = min(gold - 1.5 * (gold - b0), gold - 0.03 * abs(gold))
    hi = max(gold + 1.5 * (b1 - gold), gold + 0.03 * abs(gold))
    return (lo, hi)


def build_spec():
    s1_data = simulate_step1(SEED + 1)
    s2_data = simulate_step2(SEED + 2)
    s3_data = simulate_step3(SEED + 3)

    s1_valid, s1_traps, d1 = fit_step1_all(s1_data)
    s2_valid, s2_traps, d2 = fit_step2_all(s2_data)
    s3_valid, s3_traps, d3 = fit_step3_all(s3_data)

    g1 = s1_valid["dt_logit_4h"]
    g2 = s2_valid["cls_quad_ols"]
    g3 = s3_valid["mv_log_ols"]
    t1 = {g: s1_analytical_truth(g) for g in TERMINALS}
    t2 = {g: s2_analytical_truth(g) for g in TERMINALS}
    t3 = {g: s3_analytical_truth(g) for g in TERMINALS}

    gold_tot = combine(g1, g2, g3)
    truth_tot = combine(t1, t2, t3)
    gold_call = wave1_call(gold_tot)

    s1_keys, s2_keys, s3_keys = list(s1_valid), list(s2_valid), list(s3_valid)
    cart_flips = 0
    worst_cart_margin = 1e9
    cart_max_dev = {g: 0.0 for g in TERMINALS}
    fam_tot = {g: [] for g in TERMINALS}

    for k1, k2, k3 in itertools.product(s1_keys, s2_keys, s3_keys):
        ct = combine(s1_valid[k1], s2_valid[k2], s3_valid[k3])
        if wave1_call(ct) != gold_call:
            cart_flips += 1
        vs = sorted(ct.values(), reverse=True)
        worst_cart_margin = min(worst_cart_margin, vs[2] - vs[3])
        for g in TERMINALS:
            cart_max_dev[g] = max(cart_max_dev[g], abs(ct[g] - gold_tot[g]))

    for k1 in s1_keys:
        t = combine(s1_valid[k1], g2, g3)
        for g in TERMINALS:
            fam_tot[g].append(t[g])
    for k2 in s2_keys:
        t = combine(g1, s2_valid[k2], g3)
        for g in TERMINALS:
            fam_tot[g].append(t[g])
    for k3 in s3_keys:
        t = combine(g1, g2, s3_valid[k3])
        for g in TERMINALS:
            fam_tot[g].append(t[g])

    g_vals = sorted(gold_tot.values(), reverse=True)
    cut_mid = 0.5 * (g_vals[2] + g_vals[3])
    mrg_ratios = {}
    for g in TERMINALS:
        others = sorted((gold_tot[h] for h in TERMINALS if h != g), reverse=True)
        mrg_ratios[g] = abs(gold_tot[g] - others[2]) / max(cart_max_dev[g], 1e-9)
    min_mrg_ring = min(TERMINALS, key=lambda g: mrg_ratios[g])

    h1 = s1_traps["rigorous_tlearner"]
    h2 = s2_traps["rigorous_cls_mix"]
    h3 = s3_traps["rigorous_own_quad"]

    rr_direct = combine(s1_traps["direct_final_lane"], s2_traps["direct_term_mean"], s3_traps["direct_own_price"])
    rr_rigorous = combine(h1, h2, h3)
    rr_generous = combine(s1_traps["generous"], s2_traps["generous"], s3_traps["generous"])
    rr_calibrated = combine(s1_traps["calibrated_day0_raw"], s2_traps["calibrated_2026_mean"], s3_traps["calibrated_sim_only"])
    rr_hedge = combine(s1_traps["hedge"], s2_traps["hedge"], s3_traps["hedge"])
    rr_cutoff = combine(s1_traps["cutoff_landmark_48"], s2_traps["cutoff_high_comp_only"], s3_traps["cutoff_peak_only"])
    rr_frontier_b = combine(s1_traps["static_ipw"], s2_traps["additive_lin_comp"], s3_traps["own_poisson_glm"])
    rr_frontier_c = combine(s1_traps["ofs_pooled_td"], s2_traps["ofs_pooled_quad_nocls"], s3_traps["ofs_pooled_cross"])

    ofs_s1_m = combine(s1_traps["ofs_pooled_td"], g2, g3)
    ofs_s2_m = combine(g1, s2_traps["ofs_pooled_quad_nocls"], g3)
    ofs_s3_m = combine(g1, g2, s3_traps["ofs_pooled_cross"])
    over_s1 = combine(s1_traps["over_no_prio_std"], g2, g3)
    over_s2 = combine(g1, s2_traps["over_apply_exp_all"], g3)
    over_s3 = combine(g1, g2, s3_traps["over_apply_hal_comp"])

    fam1 = {g: [s1_valid[k][g] for k in s1_keys] for g in TERMINALS}
    fam2 = {g: [s2_valid[k][g] for k in s2_keys] for g in TERMINALS}
    fam3 = {g: [s3_valid[k][g] for k in s3_keys] for g in TERMINALS}

    def hits_in_band(vals, graded, gold_d, fam_d):
        return sum(1 for g in graded if _band_v6(gold_d[g], fam_d[g])[0] <= vals[g] <= _band_v6(gold_d[g], fam_d[g])[1])

    g_s1_blend = max(hits_in_band({g: a * s1_traps["ofs_pooled_td"][g] + (1 - a) * h1[g] for g in TERMINALS}, S1_GRADED, g1, fam1)
                     for a in np.linspace(0.0, 1.5, 31))
    g_s2_blend = max(hits_in_band({g: a * s2_traps["ofs_pooled_quad_nocls"][g] + (1 - a) * h2[g] for g in TERMINALS}, S2_GRADED, g2, fam2)
                     for a in np.linspace(0.0, 1.5, 31))
    g_s3_blend = max(hits_in_band({g: a * s3_traps["ofs_pooled_cross"][g] + (1 - a) * h3[g] for g in TERMINALS}, S3_GRADED, g3, fam3)
                     for a in np.linspace(0.0, 1.5, 31))

    # corelib convention: lattice key lists stumps LOST! ("S1+S2+S3" = reflex, "S1" = S1 alone lost)
    lattice = {}
    lat_keys_list = ["S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"]
    for lost1, lost2, lost3 in itertools.product((False, True), repeat=3):
        if not (lost1 or lost2 or lost3):
            continue
        key = "+".join([k for k, lost in (("S1", lost1), ("S2", lost2), ("S3", lost3)) if lost])
        lattice[key] = combine(h1 if lost1 else g1, h2 if lost2 else g2, h3 if lost3 else g3)

    f1g, f2g, f3g = d1["F1_rmse"]["golden"], d2["F2_rmse"]["golden"], d3["F3_rmse"]["golden"]
    def comp_f(r1, r2, r3):
        return (r1 / f1g + r2 / f2g + r3 / f3g) / 3.0

    f_rivals = {
        "direct": comp_f(d1["F1_rmse"]["direct_final_lane"], d2["F2_rmse"]["direct_term_mean"], d3["F3_rmse"]["direct_own_price"]),
        "rigorous": comp_f(d1["F1_rmse"]["rigorous_tlearner"], d2["F2_rmse"]["rigorous_cls_mix"], d3["F3_rmse"]["rigorous_own_quad"]),
        "frontier_comb_b": comp_f(d1["F1_rmse"]["static_ipw"], d2["F2_rmse"]["additive_lin_comp"], d3["F3_rmse"]["direct_own_price"]),
        "one_fact_pooled": comp_f(d1["F1_rmse"]["ofs_pooled_td"], d2["F2_rmse"]["ofs_pooled_quad_nocls"], d3["F3_rmse"]["ofs_pooled_cross"]),
        "over_all": comp_f(d1["F1_rmse"]["over_no_prio_std"], d2["F2_rmse"]["over_apply_exp_all"], d3["F3_rmse"]["over_apply_hal_comp"]),
    }

    figures = []
    for g in S1_GRADED:
        figures.append({
            "id": f"S1_{g}", "step": "Step1", "golden": g1[g], "family": fam1[g],
            "lattice": {k: (h1[g] if "S1" in k.split("+") else g1[g]) for k in lat_keys_list},
            "routes": {"direct": s1_traps["direct_final_lane"][g], "rigorous": h1[g],
                       "generous": s1_traps["generous"][g], "calibrated": s1_traps["calibrated_day0_raw"][g],
                       "hedge": s1_traps["hedge"][g], "cutoff": s1_traps["cutoff_landmark_48"][g]},
        })
    for g in S2_GRADED:
        figures.append({
            "id": f"S2_{g}", "step": "Step2", "golden": g2[g], "family": fam2[g],
            "lattice": {k: (h2[g] if "S2" in k.split("+") else g2[g]) for k in lat_keys_list},
            "routes": {"direct": s2_traps["direct_term_mean"][g], "rigorous": h2[g],
                       "generous": s2_traps["generous"][g], "calibrated": s2_traps["calibrated_2026_mean"][g],
                       "hedge": s2_traps["hedge"][g], "cutoff": s2_traps["cutoff_high_comp_only"][g]},
        })
    for g in S3_GRADED:
        figures.append({
            "id": f"S3_{g}", "step": "Step3", "golden": g3[g], "family": fam3[g],
            "lattice": {k: (h3[g] if "S3" in k.split("+") else g3[g]) for k in lat_keys_list},
            "routes": {"direct": s3_traps["direct_own_price"][g], "rigorous": h3[g],
                       "generous": s3_traps["generous"][g], "calibrated": s3_traps["calibrated_sim_only"][g],
                       "hedge": s3_traps["hedge"][g], "cutoff": s3_traps["cutoff_peak_only"][g]},
        })

    print("=== task6 ARCHITECTURE 13: BOREAL INTERMODAL FREIGHT CORP. (CANADA, CAD, SEED 61301) ===")
    print("Term   | S1_g  S1_tl S1_pl | S2_g  S2_cm S2_ad S2_pq | S3_g  S3_ow S3_pl | Tot_g  Tot_t  Wave1  MaxDev Mrg/D")
    for g in TERMINALS:
        w1_lbl = "WAVE1" if g in gold_call else "wave2"
        print(f"{g} | {g1[g]:5.1f} {h1[g]:5.1f} {s1_traps['ofs_pooled_td'][g]:5.1f} | "
              f"{g2[g]:5.1f} {h2[g]:5.1f} {s2_traps['additive_lin_comp'][g]:5.1f} {s2_traps['ofs_pooled_quad_nocls'][g]:5.1f} | "
              f"{g3[g]:5.1f} {h3[g]:5.1f} {s3_traps['ofs_pooled_cross'][g]:5.1f} | "
              f"{gold_tot[g]:6.1f} {truth_tot[g]:6.1f} {w1_lbl:5s}  {cart_max_dev[g]:5.2f}  {mrg_ratios[g]:5.2f}x")
    print(f"Golden Wave 1: {gold_call}  (truth={wave1_call(truth_tot)}, crew-weeks={sum(CREW_WEEKS[g] for g in gold_call)}/{WAVE1_CAP_WEEKS})")
    print(f"Cartesian 1,728 crosses: flips={cart_flips}, worst_gap34=CAD {worst_cart_margin:.2f}k, min_mrg/dev={mrg_ratios[min_mrg_ring]:.2f}x ({min_mrg_ring})")
    print("Shortcut calls:")
    for nm, rt in [
        ("direct", rr_direct), ("rigorous", rr_rigorous), ("drop_S1", lattice["S1"]),
        ("drop_S2", lattice["S2"]), ("drop_S3", lattice["S3"]),
        ("ofs_S1", ofs_s1_m), ("ofs_S2", ofs_s2_m), ("ofs_S3", ofs_s3_m),
        ("over_S1", over_s1), ("over_S2", over_s2), ("over_S3", over_s3),
        ("calibrated", rr_calibrated), ("cutoff", rr_cutoff), ("generous", rr_generous),
        ("hedge", rr_hedge), ("frontier_b", rr_frontier_b), ("frontier_c", rr_frontier_c),
        ("s3_agg_mean_fee", combine(g1, g2, s3_traps["agg_mean_fee"])),
    ]:
        print(f"  {nm:18s}: {wave1_call(rt)}  (MTL-06={rt['MTL-06']:.1f})")
    print("Step shortcut band hits (out of 3):")
    print("  S1:", {k: hits_in_band(s1_traps[k], S1_GRADED, g1, fam1) for k in s1_traps})
    print("  S2:", {k: hits_in_band(s2_traps[k], S2_GRADED, g2, fam2) for k in s2_traps})
    print("  S3:", {k: hits_in_band(s3_traps[k], S3_GRADED, g3, fam3) for k in s3_traps})
    print(f"Layer-A lures: S1 static 2026 CV R2={d1['cv26_mean_r2_static']:.3f}; "
          f"S2 max yr-mean span={max(d2[g]['yr_mean_span'] for g in TERMINALS):.2f} hrs, pooled lin beta={np.mean([d2[g]['beta_add_pooled'] for g in TERMINALS]):.2f}; "
          f"S3 own-price mean R2={d3['own_mean_r2']:.3f}, min_t={d3['own_min_t']:.1f}")
    print(f"F1 (2026 Day-0 obs RMSE): { {k: round(v, 2) for k, v in d1['F1_rmse'].items()} }")
    print(f"F2 (2026 tail-agr RMSE):  { {k: round(v, 2) for k, v in d2['F2_rmse'].items()} }")
    print(f"F3 (2026 sim-wk RMSE):    { {k: round(v, 2) for k, v in d3['F3_rmse'].items()} }")
    print(f"Composite F ratios: { {k: round(v, 2) for k, v in f_rivals.items()} }")
    print(f"Blend grid max hits: S1={g_s1_blend}/3, S2={g_s2_blend}/3, S3={g_s3_blend}/3")

    spec = {
        "task": "task6 architecture 13 (seed 61301)",
        "call": "top_k",
        "k": 3,
        "profile": "each",
        "members": {
            g: {
                "golden": gold_tot[g],
                "truth": truth_tot[g],
                "lines": [cut_mid],
                "family": fam_tot[g],
                "routes": {"direct": rr_direct[g], "rigorous": rr_rigorous[g]},
            }
            for g in TERMINALS
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "PRU-02",
                "said_out_loud": "Historical priority-lane activations occur mid-stay only on containers still in the yard, so static covariate-adjusted models conditioned on final lane suffer two-way immortal-time bias from early express clearances and early rail-cutoff misses when projecting Day-0 enrollment.",
                "steps_left": 4,
                "precedents": ["L123", "L115", "L09"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": ofs_s1_m,
                    "figures": {f"S1_{g}": s1_traps["ofs_pooled_td"][g] for g in S1_GRADED},
                },
            },
            "S2": {
                "axis": "who",
                "opens": "TOR-05",
                "said_out_loud": "Train-block crane rehandle overruns follow opposite-signed curved shipper-class responses to contract-year window compression stored in a separate agreement register whose historical terminal means sit tightly balanced near +3%.",
                "steps_left": 4,
                "precedents": ["L127", "L15", "L09"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": ofs_s2_m,
                    "figures": {f"S2_{g}": s2_traps["ofs_pooled_quad_nocls"][g] for g in S2_GRADED},
                },
            },
            "S3": {
                "axis": "against",
                "opens": "HAL-07",
                "said_out_loud": "Gate volume demand across daily windows carries terminal-specific cross-window substitution and dual-turn complementarity that single-window own-price elasticities miss under asymmetric simultaneous 2027 multi-window surcharge changes.",
                "steps_left": 4,
                "precedents": ["L118", "L16", "L09"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": ofs_s3_m,
                    "figures": {f"S3_{g}": s3_traps["ofs_pooled_cross"][g] for g in S3_GRADED},
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Three-part chronological 2024-2025 -> 2026 observable verification suite: F1 held-out 2026 Day-0 activated cohort penalty RMSE; F2 held-out 2026 outer-tail compression agreement turnaround RMSE; F3 held-out late-2026 simultaneous multi-window surcharge total-TEU RMSE (composite ratio vs golden=1.00).",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": f_rivals,
        },
        "run_routes": {
            "generous": rr_generous,
            "calibrated": rr_calibrated,
            "hedge": rr_hedge,
            "cutoff": rr_cutoff,
            "generous:frontier_comb_b": rr_frontier_b,
            "generous:frontier_comb_c": rr_frontier_c,
            "calibrated:s1_pooled_td": ofs_s1_m,
            "calibrated:s2_additive_lin": combine(g1, s2_traps["additive_lin_comp"], g3),
            "calibrated:s2_pooled_quad": ofs_s2_m,
            "calibrated:s3_pooled_cross": ofs_s3_m,
        },
        "steps": {
            "Step1": {"title": "2027 Day-0 PRIORITY_LANE residual container demurrage and rail-cutoff penalty (CAD k / 1,000 lifts)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 yard crane rehandle-overrun hours per 1,000 lifts under approved window compression and shipper mix", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 diverted TEU volume per 1,000 baseline lifts under approved simultaneous multi-window gate surcharges", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }
    return spec, dict(
        cart_flips=cart_flips, worst_cart_margin=worst_cart_margin,
        min_mrg_ratio=mrg_ratios[min_mrg_ring],
        grids=(g_s1_blend, g_s2_blend, g_s3_blend),
        d1=d1, d2=d2, d3=d3,
    )


if __name__ == "__main__":
    spec, meta = build_spec()
    rc = corelib.run(spec)
    extra_ok = True
    if meta["cart_flips"] != 0:
        print(f"FAIL extra: Cartesian flips = {meta['cart_flips']}")
        extra_ok = False
    if meta["worst_cart_margin"] < 15.0:
        print(f"FAIL extra: worst Cartesian gap34 = {meta['worst_cart_margin']:.2f} < 15.0")
        extra_ok = False
    if meta["min_mrg_ratio"] < 3.0:
        print(f"FAIL extra: nearest margin/dev = {meta['min_mrg_ratio']:.2f}x < 3.0x")
        extra_ok = False
    if max(meta["grids"]) > 1:
        print(f"FAIL extra: blend grid max hits = {max(meta['grids'])} > 1 ({meta['grids']})")
        extra_ok = False
    sys.exit(0 if (rc == 0 and extra_ok) else 1)
