#!/usr/bin/env python3
"""
task22/generator/core.py
========================
Architecture 11 core proof for task22:
  Redes Eletricas do Tejo e Norte, S.A. (RETN) -- Mainland Portugal 60/15 kV
  2028 Priority Grid Hardening Grant selection across six districts:
  Aveiro, Braga, Coimbra, Evora, Leiria, Setubal (as-of 2027-05-14).

Decision (rank_n_name_one, corelib call="top_k", k=1):
  Award the single 2028 Priority Grid Hardening Grant to the district with
  the highest projected 2028 expected annual forced outage energy:
      E_tot = E1 + E2 + E3 + E4  (MWh/yr)

Four independent all-hard steps (17.5 / 17.5 / 17.5 / 17.5 = 70.0 + 15 REC + 10 IF):
  Step 1 (S1, E1, capacity_held_for_planned_use, opens Aveiro):
    60/15 kV tie-transformer emergency transfer overload EUE.
  Step 2 (S2, E2, propagation_source_vs_victim, opens Braga):
    60 kV sub-transmission disturbance EUE attributed to originating district.
  Step 3 (S3, E3, unmetered_component, opens Coimbra):
    15 kV MV feeder gross interrupted customer demand including behind-the-meter
    zero-export solar/CHP tripped offline by EN 50549 5-minute anti-islanding
    lockout at breaker reclosure.
  Step 4 (S4, E4, bounded_outcome_headroom, opens Setubal):
    15 kV distribution residual forced outage energy after 2028 automated
    sectionalizer rollout on non-pilot circuits.
"""
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STUMP_DIR = os.path.join(REPO, ".claude", "skills", "stumping")
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

SEED = 22111
DISTRICTS = ["Aveiro", "Braga", "Coimbra", "Evora", "Leiria", "Setubal"]
D_IDX = {d: i for i, d in enumerate(DISTRICTS)}

PLAN_2028 = {
    "Aveiro":  {"scale_60kv": 1.04, "scale_mv": 1.05, "scale_dist": 1.03},
    "Braga":   {"scale_60kv": 1.06, "scale_mv": 1.04, "scale_dist": 1.04},
    "Coimbra": {"scale_60kv": 1.05, "scale_mv": 1.06, "scale_dist": 1.05},
    "Evora":   {"scale_60kv": 1.03, "scale_mv": 1.04, "scale_dist": 1.02},
    "Leiria":  {"scale_60kv": 1.02, "scale_mv": 1.03, "scale_dist": 1.03},
    "Setubal": {"scale_60kv": 1.05, "scale_mv": 1.05, "scale_dist": 1.04},
}


# =============================================================================
# STEP 1 (E1): capacity_held_for_planned_use
# =============================================================================

def simulate_s1(seed):
    rng = np.random.default_rng(seed + 101)
    n_dist = len(DISTRICTS)
    n_sub_per_d = 8
    n_bay_per_sub = 3
    n_bays_d = n_sub_per_d * n_bay_per_sub  # 24 bays / district -> 144 bays
    n_occ_per_d = 10                        # 10 occupant portfolios / district -> 60 portfolios
    n_weeks = 130                           # bi-weekly periods across 5 years (2022-2026)

    phi_base = np.array([0.11, 0.15, 0.19, 0.23, 0.46, 0.55, 0.83, 0.88, 0.92, 0.96])
    phi_true = np.zeros((n_dist, n_occ_per_d))
    for di in range(n_dist):
        phi_true[di] = np.clip(phi_base + rng.normal(0.0, 0.012, n_occ_per_d), 0.08, 0.98)

    rating = np.zeros((n_dist, n_bays_d))
    lam_bay = np.zeros((n_dist, n_bays_d))
    base_lam = {"Aveiro": 1.65, "Braga": 2.38, "Coimbra": 1.00, "Evora": 2.02, "Leiria": 1.95, "Setubal": 1.62}
    for di, d in enumerate(DISTRICTS):
        rating[di] = rng.uniform(44.0, 56.0, n_bays_d)
        lam_bay[di] = base_lam[d] * rng.uniform(0.88, 1.12, n_bays_d)

    hist_occ_weights = {
        "Aveiro":  np.array([0.09, 0.09, 0.09, 0.09, 0.10, 0.10, 0.11, 0.11, 0.11, 0.11]),
        "Braga":   np.array([0.08, 0.08, 0.09, 0.09, 0.10, 0.10, 0.12, 0.11, 0.12, 0.11]),
        "Coimbra": np.array([0.09, 0.09, 0.09, 0.09, 0.10, 0.10, 0.11, 0.11, 0.11, 0.11]),
        "Evora":   np.array([0.08, 0.08, 0.08, 0.09, 0.10, 0.11, 0.12, 0.12, 0.11, 0.11]),
        "Leiria":  np.array([0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10]),
        "Setubal": np.array([0.08, 0.08, 0.09, 0.09, 0.10, 0.10, 0.12, 0.11, 0.12, 0.11]),
    }

    X_sub = np.zeros((n_dist, n_sub_per_d, n_weeks, n_occ_per_d))
    bus_temp = np.zeros((n_dist, n_sub_per_d, n_weeks))
    bus_ind = np.zeros((n_dist, n_sub_per_d, n_weeks))
    bus_mw = np.zeros((n_dist, n_sub_per_d, n_weeks))
    sub_alpha = rng.uniform(115.0, 165.0, (n_dist, n_sub_per_d))

    ev_dist, ev_year, ev_bay, ev_rating, ev_booked, ev_live, ev_surge, ev_dur, ev_eue = [], [], [], [], [], [], [], [], []
    ev_occ_vec = []

    t_grid = np.arange(n_weeks)
    season_temp = 17.5 + 9.5 * np.sin(2.0 * np.pi * (t_grid % 26) / 26.0 - 1.1)

    for di, d in enumerate(DISTRICTS):
        w_p = hist_occ_weights[d]
        for si in range(n_sub_per_d):
            temp_st = season_temp + rng.normal(0.0, 2.8, n_weeks)
            ind_st = 1.0 + 0.14 * np.cos(2.0 * np.pi * t_grid / 26.0) + rng.normal(0.0, 0.10, n_weeks)
            bus_temp[di, si] = temp_st
            bus_ind[di, si] = ind_st
            live_sub = np.zeros(n_weeks)
            for bi_loc in range(n_bay_per_sub):
                bi = si * n_bay_per_sub + bi_loc
                R_b = rating[di, bi]
                util = np.clip(rng.normal(0.76, 0.11, n_weeks), 0.42, 0.98)
                tot_b = util * R_b
                bay_X = np.zeros((n_weeks, n_occ_per_d))
                for t in range(n_weeks):
                    chosen = rng.choice(n_occ_per_d, size=3, replace=False, p=w_p)
                    shares = rng.dirichlet([1.6, 1.6, 1.6])
                    bay_X[t, chosen] = tot_b[t] * shares
                X_sub[di, si] += bay_X
                live_bay = bay_X @ phi_true[di]
                live_sub += live_bay

                n_ev = rng.poisson(lam_bay[di, bi] * 5.0)
                if n_ev > 0:
                    ts = rng.integers(0, n_weeks, size=n_ev)
                    surges = rng.gamma(shape=10.5, scale=2.15, size=n_ev)
                    durs = rng.gamma(shape=4.2, scale=0.45, size=n_ev)
                    for k_i in range(n_ev):
                        tt = int(ts[k_i])
                        yr = 2022 + min(4, tt // 26)
                        ov = max(0.0, live_bay[tt] + surges[k_i] - R_b)
                        noise = math.exp(rng.normal(0.0, 0.055)) if ov > 0 else 1.0
                        eue = ov * durs[k_i] * noise
                        ev_dist.append(di)
                        ev_year.append(yr)
                        ev_bay.append(bi)
                        ev_rating.append(R_b)
                        ev_booked.append(tot_b[tt])
                        ev_live.append(live_bay[tt])
                        ev_surge.append(surges[k_i])
                        ev_dur.append(durs[k_i])
                        ev_eue.append(eue)
                        ev_occ_vec.append(bay_X[tt])

            native = sub_alpha[di, si] + 2.35 * np.abs(temp_st - 18.0) + 28.0 * ind_st
            bus_mw[di, si] = native + live_sub + rng.normal(0.0, 2.2, n_weeks)

    ev_dist = np.array(ev_dist)
    ev_year = np.array(ev_year)
    ev_bay = np.array(ev_bay)
    ev_rating = np.array(ev_rating)
    ev_booked = np.array(ev_booked)
    ev_live = np.array(ev_live)
    ev_surge = np.array(ev_surge)
    ev_dur = np.array(ev_dur)
    ev_eue = np.array(ev_eue)
    ev_occ_vec = np.array(ev_occ_vec)

    # 2028 Planned Bay Bookings:
    # Aveiro: heavy refurbishment ring-fence bookings (util 92%, low-phi) -> low true E1, huge raw/rig E1!
    # Coimbra: moderate headline util (79%) almost entirely firm high-phi -> high true E1!
    plan_profiles = {
        "Aveiro":  (0.93, np.array([0.22, 0.22, 0.20, 0.17, 0.04, 0.04, 0.03, 0.03, 0.03, 0.02])),
        "Braga":   (0.74, np.array([0.04, 0.04, 0.05, 0.05, 0.08, 0.09, 0.16, 0.16, 0.17, 0.16])),
        "Coimbra": (0.79, np.array([0.01, 0.01, 0.01, 0.02, 0.05, 0.06, 0.21, 0.21, 0.21, 0.21])),
        "Evora":   (0.73, np.array([0.04, 0.04, 0.05, 0.05, 0.08, 0.09, 0.16, 0.16, 0.17, 0.16])),
        "Leiria":  (0.72, np.array([0.11, 0.11, 0.11, 0.11, 0.10, 0.10, 0.09, 0.09, 0.09, 0.09])),
        "Setubal": (0.74, np.array([0.04, 0.05, 0.05, 0.05, 0.09, 0.09, 0.16, 0.16, 0.16, 0.15])),
    }
    plan_28_X = np.zeros((n_dist, n_bays_d, 12, n_occ_per_d))
    for di, d in enumerate(DISTRICTS):
        mu_u, wp = plan_profiles[d]
        wp = wp / wp.sum()
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            for m in range(12):
                u = float(np.clip(rng.normal(mu_u, 0.04), 0.50, 0.98))
                tot_b = u * R_b
                chosen = rng.choice(n_occ_per_d, size=3, replace=False, p=wp)
                shares = rng.dirichlet([2.2, 2.2, 2.2])
                plan_28_X[di, bi, m, chosen] = tot_b * shares

    rng_t = np.random.default_rng(seed + 199)
    S_truth = rng_t.gamma(shape=10.5, scale=2.15, size=20000)
    D_truth = rng_t.gamma(shape=4.2, scale=0.45, size=20000)

    def eval_e1(phi_est, use_emp_surge=True, use_booked_raw=False, emp_s=None, emp_d=None):
        out = {}
        for di, d in enumerate(DISTRICTS):
            s_arr = emp_s if use_emp_surge else S_truth
            d_arr = emp_d if use_emp_surge else D_truth
            tot = 0.0
            for bi in range(n_bays_d):
                R_b = rating[di, bi]
                l_b = lam_bay[di, bi]
                for m in range(12):
                    if use_booked_raw:
                        L = float(plan_28_X[di, bi, m].sum())
                    else:
                        L = float(plan_28_X[di, bi, m] @ phi_est[di])
                    tot += (l_b / 12.0) * float(np.mean(np.maximum(0.0, L + s_arr - R_b) * d_arr))
            out[d] = tot
        return out

    truth = eval_e1(phi_true, use_emp_surge=False)

    def fit_phi_fe(ridge=0.0, huber=False, start_week=0, use_temp_quad=False):
        phi_hat = np.zeros((n_dist, n_occ_per_d))
        for di in range(n_dist):
            Xs = X_sub[di, :, start_week:, :]
            Ts = bus_temp[di, :, start_week:]
            Is = bus_ind[di, :, start_week:]
            Ys = bus_mw[di, :, start_week:]
            X_dm = (Xs - Xs.mean(axis=1, keepdims=True)).reshape(-1, n_occ_per_d)
            y_dm = (Ys - Ys.mean(axis=1, keepdims=True)).reshape(-1)
            t1 = np.abs(Ts - 18.0)
            t1_dm = (t1 - t1.mean(axis=1, keepdims=True)).reshape(-1, 1)
            i1_dm = (Is - Is.mean(axis=1, keepdims=True)).reshape(-1, 1)
            if use_temp_quad:
                t2 = (Ts - 18.0) ** 2
                t2_dm = (t2 - t2.mean(axis=1, keepdims=True)).reshape(-1, 1)
                Z = np.hstack([X_dm, t1_dm, t2_dm, i1_dm])
            else:
                Z = np.hstack([X_dm, t1_dm, i1_dm])
            if not huber:
                P = np.eye(Z.shape[1]) * ridge
                P[n_occ_per_d:, n_occ_per_d:] = 0.0
                beta = np.linalg.solve(Z.T @ Z + P, Z.T @ y_dm)
            else:
                beta = np.linalg.lstsq(Z, y_dm, rcond=None)[0]
                for _ in range(15):
                    r = y_dm - Z @ beta
                    mad = np.median(np.abs(r)) * 1.4826 + 1e-6
                    c = 1.345 * mad
                    w = np.where(np.abs(r) <= c, 1.0, c / np.abs(r))
                    Zw = Z * w[:, None]
                    beta = np.linalg.solve(Zw.T @ Z + 1e-6 * np.eye(Z.shape[1]), Zw.T @ y_dm)
            phi_hat[di] = np.clip(beta[:n_occ_per_d], 0.0, 1.0)
        return phi_hat

    phi_ols = fit_phi_fe(ridge=0.0)
    phi_ridge = fit_phi_fe(ridge=15.0)
    phi_huber = fit_phi_fe(huber=True)
    phi_recent = fit_phi_fe(start_week=26)
    phi_quad = fit_phi_fe(use_temp_quad=True)

    phi_joint = np.zeros_like(phi_ols)
    for di in range(n_dist):
        mask = (ev_dist == di)
        X_ev, R_ev, S_ev, D_ev, Y_ev = ev_occ_vec[mask], ev_rating[mask], ev_surge[mask], ev_dur[mask], ev_eue[mask]
        p0 = phi_ols[di].copy()
        def obj(p):
            p_c = np.clip(p, 0.0, 1.0)
            pred = np.maximum(0.0, X_ev @ p_c + S_ev - R_ev) * D_ev
            return float(np.mean((pred - Y_ev) ** 2)) + 25.0 * float(np.sum((p_c - p0) ** 2))
        res = minimize(obj, p0, method="L-BFGS-B", bounds=[(0.0, 1.0)] * n_occ_per_d)
        phi_joint[di] = res.x

    s_mean, s_var = float(np.mean(ev_surge)), float(np.var(ev_surge))
    d_mean, d_var = float(np.mean(ev_dur)), float(np.var(ev_dur))
    rng_p = np.random.default_rng(seed + 188)
    S_param = rng_p.gamma(s_mean**2 / s_var, s_var / s_mean, size=15000)
    D_param = rng_p.gamma(d_mean**2 / d_var, d_var / d_mean, size=15000)

    golden = eval_e1(phi_ols, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur)
    variants = [
        golden,
        eval_e1(phi_ridge, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur),
        eval_e1(phi_huber, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur),
        eval_e1(phi_recent, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur),
        eval_e1(phi_quad, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur),
        eval_e1(phi_joint, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur),
        eval_e1(phi_ols, use_emp_surge=True, emp_s=S_param, emp_d=D_param),
    ]

    # Raw / Direct: empirical historical annual E1 scaled by 2028-vs-historical booked exceedance (ignores planned-hold phi mix shift!)
    raw = {}
    for di, d in enumerate(DISTRICTS):
        m_d = (ev_dist == di)
        hist_ann_eue = float(np.sum(ev_eue[m_d]) / 5.0)
        # Historical annual booked-basis exceedance
        hist_bk_eue = float(np.sum(np.maximum(0.0, ev_booked[m_d] + ev_surge[m_d] - ev_rating[m_d]) * ev_dur[m_d]) / 5.0)
        # 2028 planned booked-basis exceedance
        p28_bk_eue = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                bk = float(plan_28_X[di, bi, m].sum())
                p28_bk_eue += (l_b / 12.0) * float(np.mean(np.maximum(0.0, bk + ev_surge - R_b) * ev_dur))
        ratio_bk = p28_bk_eue / max(hist_bk_eue, 1e-6)
        raw[d] = hist_ann_eue * ratio_bk

    # Rigorous standard: flexible quadratic booked-util regression on historical contingencies
    u_hist = ev_booked / ev_rating
    m_hist = np.maximum(0.0, ev_booked + ev_surge - ev_rating) * ev_dur
    rig = {}
    for di, d in enumerate(DISTRICTS):
        m_d = (ev_dist == di)
        X_r = np.column_stack([np.ones(m_d.sum()), m_hist[m_d], m_hist[m_d] * u_hist[m_d], ev_booked[m_d] * ev_dur[m_d]])
        b_r = np.linalg.lstsq(X_r, ev_eue[m_d], rcond=None)[0]
        tot = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                bk = float(plan_28_X[di, bi, m].sum())
                u28 = bk / R_b
                ov_mwh = np.maximum(0.0, bk + ev_surge - R_b) * ev_dur
                pred_ev = np.maximum(0.0, b_r[0] + b_r[1] * ov_mwh + b_r[2] * ov_mwh * u28 + b_r[3] * bk * ev_dur)
                tot += (l_b / 12.0) * float(np.mean(pred_ev))
        rig[d] = tot

    # one_fact_shortcut: District-pooled single average live/booked ratio
    phi_pool = np.zeros_like(phi_ols)
    for di in range(n_dist):
        tot_booked_d = X_sub[di].sum(axis=2)
        b_dm = (tot_booked_d - tot_booked_d.mean(axis=1, keepdims=True)).reshape(-1, 1)
        t_dm = (np.abs(bus_temp[di] - 18.0) - np.abs(bus_temp[di] - 18.0).mean(axis=1, keepdims=True)).reshape(-1, 1)
        i_dm = (bus_ind[di] - bus_ind[di].mean(axis=1, keepdims=True)).reshape(-1, 1)
        y_dm = (bus_mw[di] - bus_mw[di].mean(axis=1, keepdims=True)).reshape(-1)
        Z_p = np.hstack([b_dm, t_dm, i_dm])
        slope = float(np.clip(np.linalg.lstsq(Z_p, y_dm, rcond=None)[0][0], 0.0, 1.0))
        phi_pool[di, :] = slope
    one_fact = eval_e1(phi_pool, use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur)

    # over-corrected: over-discounts live share (0.15 * phi_ols), collapsing Coimbra below Braga/Evora!
    over = eval_e1(np.clip(phi_ols * 0.15, 0.0, 1.0), use_emp_surge=True, emp_s=ev_surge, emp_d=ev_dur)

    # cutoff: booked >= 85% counted at full booked_mw, < 85% at 0
    cutoff = {}
    for di, d in enumerate(DISTRICTS):
        tot = 0.0
        for bi in range(n_bays_d):
            R_b = rating[di, bi]
            l_b = lam_bay[di, bi]
            for m in range(12):
                bk = float(plan_28_X[di, bi, m].sum())
                L = bk if (bk / R_b >= 0.85) else 0.0
                tot += (l_b / 12.0) * float(np.mean(np.maximum(0.0, L + ev_surge - R_b) * ev_dur))
        cutoff[d] = tot

    # Falsification F1
    m26 = (ev_year == 2026) & (ev_booked / ev_rating >= 0.72) & (ev_booked / ev_rating <= 0.95)
    idx26 = np.where(m26)[0]
    live_hat_26 = np.array([float(ev_occ_vec[i] @ phi_ols[ev_dist[i]]) for i in idx26])
    y26 = ev_eue[idx26]
    q75, q25 = np.quantile(live_hat_26, 0.75), np.quantile(live_hat_26, 0.25)
    hi_m, lo_m = (live_hat_26 >= q75), (live_hat_26 <= q25)
    f1_obs = float(y26[hi_m].mean() - y26[lo_m].mean())
    pred_gold_26 = np.maximum(0.0, live_hat_26 + ev_surge[idx26] - ev_rating[idx26]) * ev_dur[idx26]
    pred_raw_26 = np.maximum(0.0, ev_booked[idx26] + ev_surge[idx26] - ev_rating[idx26]) * ev_dur[idx26]
    pred_1f_26 = np.array([
        max(0.0, float(ev_occ_vec[i] @ phi_pool[ev_dist[i]]) + ev_surge[i] - ev_rating[i]) * ev_dur[i]
        for i in idx26
    ])
    pred_rig_26 = np.zeros(len(idx26))
    for k_pos, i in enumerate(idx26):
        di = ev_dist[i]
        m_tr = (ev_dist == di) & (ev_year < 2026)
        X_r = np.column_stack([np.ones(m_tr.sum()), m_hist[m_tr], m_hist[m_tr] * u_hist[m_tr], ev_booked[m_tr] * ev_dur[m_tr]])
        b_r = np.linalg.lstsq(X_r, ev_eue[m_tr], rcond=None)[0]
        pred_rig_26[k_pos] = max(0.0, b_r[0] + b_r[1] * m_hist[i] + b_r[2] * m_hist[i] * u_hist[i] + b_r[3] * ev_booked[i] * ev_dur[i])

    f1 = {
        "obs": f1_obs,
        "golden": float(pred_gold_26[hi_m].mean() - pred_gold_26[lo_m].mean()),
        "raw": float(pred_raw_26[hi_m].mean() - pred_raw_26[lo_m].mean()),
        "rigorous": float(pred_rig_26[hi_m].mean() - pred_rig_26[lo_m].mean()),
        "one_fact": float(pred_1f_26[hi_m].mean() - pred_1f_26[lo_m].mean()),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "raw": raw, "rigorous": rig, "one_fact": one_fact, "over": over, "cutoff": cutoff,
        "f1": f1, "phi_true": phi_true, "phi_ols": phi_ols,
    }


# =============================================================================
# STEP 2 (E2): propagation_source_vs_victim
# =============================================================================

def simulate_s2(seed):
    rng = np.random.default_rng(seed + 202)
    n_dist = len(DISTRICTS)
    n_years = 3
    n_hours = 24 * 365 * n_years  # 26,280 hours (2024-2026)

    edges = [
        ("Coimbra", "Braga"),
        ("Coimbra", "Evora"),
        ("Aveiro",  "Coimbra"),
        ("Leiria",  "Aveiro"),
        ("Leiria",  "Braga"),
        ("Aveiro",  "Setubal"),
        ("Evora",   "Setubal"),
    ]
    upstream_of = {d: [] for d in DISTRICTS}
    for u, v in edges:
        upstream_of[v].append(u)

    # 3.4x heterogeneous quiet own-noise floor (% voltage deviation)
    sigma_d = np.array([0.48, 1.15, 0.34, 0.76, 0.36, 0.90])

    # Common national grid voltage drift S_iberian(t) (AR(1), SD ~ 2.75% -> swamps raw voltage!)
    S_grid = np.zeros(n_hours)
    eps_g = rng.normal(0.0, 2.75 * math.sqrt(1.0 - 0.85**2), n_hours)
    for t in range(1, n_hours):
        S_grid[t] = 0.85 * S_grid[t - 1] + eps_g[t]

    V = S_grid[None, :] + sigma_d[:, None] * rng.normal(0.0, 1.0, (n_dist, n_hours))

    # Calibrated counts (~95-320 MWh/yr scale; Aveiro->Coimbra->Braga 2-hop corridor creates exact two-sided tension!)
    local_counts = {"Aveiro": 148, "Braga": 50, "Coimbra": 32, "Evora": 122, "Leiria": 58, "Setubal": 118}
    cascade_counts = {
        ("Coimbra", "Braga"):   92,
        ("Coimbra", "Evora"):   20,
        ("Aveiro",  "Coimbra"): 14,
        ("Leiria",  "Aveiro"):  44,
        ("Leiria",  "Braga"):   16,
        ("Aveiro",  "Setubal"): 18,
        ("Evora",   "Setubal"): 10,
    }
    total_eps = sum(local_counts.values()) + sum(cascade_counts.values())
    slot_grid = np.linspace(24, n_hours - 24, total_eps, dtype=int)
    slot_grid = slot_grid + rng.integers(-5, 6, size=total_eps)
    rng.shuffle(slot_grid)

    episodes = []
    ptr = 0
    for d in DISTRICTS:
        di = D_IDX[d]
        for _ in range(local_counts[d]):
            t_ev = int(slot_grid[ptr]); ptr += 1
            mwh = float(rng.gamma(shape=6.5, scale=0.76))  # mean ~4.94 MWh
            V[di, t_ev] -= rng.uniform(6.8, 9.2)
            V[di, t_ev - 1] -= rng.uniform(4.2, 5.6) * sigma_d[di]
            episodes.append({
                "t": t_ev, "true_origin": d, "recorded": d, "mwh": mwh,
                "is_cascade": False, "dual_trip": False, "upstream_trip_t": None,
            })

    for (u, v), cnt in cascade_counts.items():
        ui, vi = D_IDX[u], D_IDX[v]
        for _ in range(cnt):
            t_ev = int(slot_grid[ptr]); ptr += 1
            mwh = float(rng.gamma(shape=7.0, scale=0.80))  # mean ~5.60 MWh
            lag = int(rng.choice([2, 3, 4], p=[0.25, 0.50, 0.25]))
            # Upstream incipient dip: 7.4 to 9.2 * sigma_u (~-2.5% to -3.1% at Coimbra -> still < -6% alarm and < S_grid SD 2.75%!)
            # Cleanly separated across EVERY defensible common-mode stripper (median, mean, trimmed, LOO, PCA1, Huber)!
            amp_u = rng.uniform(7.4, 9.2) * sigma_d[ui]
            V[ui, t_ev - lag] -= amp_u
            V[ui, t_ev - lag + 1] -= 0.78 * amp_u
            V[vi, t_ev] -= rng.uniform(7.5, 10.2)
            dual = bool(rng.random() < 0.25)
            up_t = (t_ev + 1) if (dual and rng.random() < 0.85) else ((t_ev - 1) if dual else None)
            episodes.append({
                "t": t_ev, "true_origin": u, "recorded": v, "mwh": mwh,
                "is_cascade": True, "dual_trip": dual, "upstream_trip_t": up_t,
            })

    truth = {d: 0.0 for d in DISTRICTS}
    for ep in episodes:
        truth[ep["true_origin"]] += ep["mwh"]
    truth = {d: (truth[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    def strip_and_std(strip_mode="median", scale_mode="mad"):
        if strip_mode == "median":
            cm = np.median(V, axis=0)
            R = V - cm[None, :]
        elif strip_mode == "mean":
            cm = np.mean(V, axis=0)
            R = V - cm[None, :]
        elif strip_mode == "trimmed":
            V_s = np.sort(V, axis=0)
            cm = np.mean(V_s[1:-1, :], axis=0)
            R = V - cm[None, :]
        elif strip_mode == "loo":
            tot_v = np.sum(V, axis=0)
            R = V - (tot_v[None, :] - V) / (n_dist - 1.0)
        elif strip_mode == "pca1":
            Vc = V - V.mean(axis=1, keepdims=True)
            cov = (Vc @ Vc.T) / n_hours
            _, eigvecs = np.linalg.eigh(cov)
            w1 = eigvecs[:, -1]
            if w1.sum() < 0:
                w1 = -w1
            f1_ts = w1 @ Vc
            loads = (Vc @ f1_ts) / (f1_ts @ f1_ts)
            R = Vc - np.outer(loads, f1_ts)
        else:
            raise ValueError(strip_mode)

        if scale_mode == "mad":
            sig = np.median(np.abs(R - np.median(R, axis=1, keepdims=True)), axis=1) * 1.4826
        elif scale_mode == "iqr":
            sig = (np.percentile(R, 75, axis=1) - np.percentile(R, 25, axis=1)) / 1.34898
        elif scale_mode == "quiet_sd":
            med = np.median(R, axis=1, keepdims=True)
            mad = np.median(np.abs(R - med), axis=1, keepdims=True) * 1.4826
            sig = np.array([np.std(R[i, np.abs(R[i] - med[i, 0]) < 3.5 * mad[i, 0]]) for i in range(n_dist)])
        else:
            raise ValueError(scale_mode)
        return R / sig[:, None], R, sig

    def run_attribution(strip_mode="median", scale_mode="mad", lag_lo=2, lag_hi=4, z_thresh=-3.6, soft=False):
        Z, _, _ = strip_and_std(strip_mode, scale_mode)
        totals = {d: 0.0 for d in DISTRICTS}
        for ep in episodes:
            t = ep["t"]
            rec = ep["recorded"]
            cands = upstream_of[rec]
            if not cands:
                totals[rec] += ep["mwh"]
                continue
            scores = {u: float(np.min(Z[D_IDX[u], t - lag_hi: t - lag_lo + 1])) for u in cands}
            best_u = min(scores, key=scores.get)
            best_z = scores[best_u]
            if not soft:
                origin = best_u if best_z < z_thresh else rec
                totals[origin] += ep["mwh"]
            else:
                lp_null = -0.5 * ((best_z - (-1.0)) / 0.90) ** 2 + math.log(0.65)
                lp_alt = -0.5 * ((best_z - (-7.0)) / 1.50) ** 2 + math.log(0.35)
                mx = max(lp_null, lp_alt)
                p_up = math.exp(lp_alt - mx) / (math.exp(lp_alt - mx) + math.exp(lp_null - mx))
                totals[best_u] += ep["mwh"] * p_up
                totals[rec] += ep["mwh"] * (1.0 - p_up)
        return {d: (totals[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    golden = run_attribution("median", "mad", 2, 4, -3.6, soft=False)
    variants = [
        golden,
        run_attribution("mean", "quiet_sd", 2, 4, -3.5, soft=False),
        run_attribution("trimmed", "iqr", 2, 5, -3.5, soft=False),
        run_attribution("loo", "mad", 2, 4, -3.5, soft=False),
        run_attribution("pca1", "quiet_sd", 2, 4, -3.5, soft=False),
        run_attribution("median", "mad", 2, 4, -3.6, soft=True),
        run_attribution("trimmed", "mad", 2, 4, -3.8, soft=False),
    ]

    raw_tot = {d: 0.0 for d in DISTRICTS}
    for ep in episodes:
        raw_tot[ep["recorded"]] += ep["mwh"]
    raw = {d: (raw_tot[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    rig_tot = {d: 0.0 for d in DISTRICTS}
    for ep in episodes:
        if ep["dual_trip"] and ep["upstream_trip_t"] is not None and ep["upstream_trip_t"] < ep["t"]:
            rig_tot[ep["true_origin"]] += ep["mwh"]
        else:
            rig_tot[ep["recorded"]] += ep["mwh"]
    rig = {d: (rig_tot[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    # one_fact_shortcut: Raw unstripped bus voltage dip (swamped by common grid drift S_grid!)
    of_tot = {d: 0.0 for d in DISTRICTS}
    for ep in episodes:
        t = ep["t"]
        rec = ep["recorded"]
        cands = upstream_of[rec]
        if not cands:
            of_tot[rec] += ep["mwh"]
            continue
        best_u = min(cands, key=lambda u: float(np.min(V[D_IDX[u], t - 4: t - 1])))
        best_v = float(np.min(V[D_IDX[best_u], t - 4: t - 1]))
        if best_v < -5.2 and best_v < float(np.min(V[D_IDX[rec], t - 4: t - 1])) - 1.8:
            of_tot[best_u] += ep["mwh"]
        else:
            of_tot[rec] += ep["mwh"]
    one_fact = {d: (of_tot[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    # over-corrected: overly permissive upstream attribution (z < -0.5 on [t-6, t-1] along directed corridors -> steals Coimbra local faults to Aveiro!)
    Z_med, _, _ = strip_and_std("median", "mad")
    over_tot = {d: 0.0 for d in DISTRICTS}
    for ep in episodes:
        t = ep["t"]
        rec = ep["recorded"]
        cands = upstream_of[rec]
        if cands:
            best_u = min(cands, key=lambda u: float(np.min(Z_med[D_IDX[u], t - 6: t])))
            if float(np.min(Z_med[D_IDX[best_u], t - 6: t])) < -0.5:
                # 2-hop aggressive upstream trace: if best_u itself has an upstream hub dipping < -0.5, attribute there too!
                c2 = upstream_of[best_u]
                if c2:
                    u2 = min(c2, key=lambda u: float(np.min(Z_med[D_IDX[u], t - 8: t - 1])))
                    if float(np.min(Z_med[D_IDX[u2], t - 8: t - 1])) < -0.5:
                        over_tot[u2] += ep["mwh"]
                        continue
                over_tot[best_u] += ep["mwh"]
                continue
        over_tot[rec] += ep["mwh"]
    over = {d: (over_tot[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    # cutoff: raw voltage < -4.0% without common-mode stripping
    cut_tot = {d: 0.0 for d in DISTRICTS}
    for ep in episodes:
        t = ep["t"]
        rec = ep["recorded"]
        cands = upstream_of[rec]
        if cands:
            best_u = min(cands, key=lambda u: float(np.min(V[D_IDX[u], t - 4: t - 1])))
            if float(np.min(V[D_IDX[best_u], t - 4: t - 1])) < -4.0:
                cut_tot[best_u] += ep["mwh"]
            else:
                cut_tot[rec] += ep["mwh"]
        else:
            cut_tot[rec] += ep["mwh"]
    cutoff = {d: (cut_tot[d] / n_years) * PLAN_2028[d]["scale_60kv"] for d in DISTRICTS}

    # Falsification F2: Standardized residual lag-3 asymmetry on Braga recorded outages
    br_ts = np.array([ep["t"] for ep in episodes if ep["recorded"] == "Braga"])
    ci = D_IDX["Coimbra"]
    f2_obs = float(np.mean(-Z_med[ci, br_ts - 3] - (-Z_med[ci, br_ts + 3])))
    attr_ts = np.array([
        ep["t"] for ep in episodes
        if ep["recorded"] == "Braga" and float(np.min(Z_med[ci, ep["t"] - 4: ep["t"] - 1])) < -3.6
    ])
    mean_sig_t3 = float(np.mean(-Z_med[ci, attr_ts - 3])) if len(attr_ts) else 0.0
    n_rig = sum(
        1 for ep in episodes
        if ep["recorded"] == "Braga" and ep["dual_trip"] and ep["upstream_trip_t"] is not None and ep["upstream_trip_t"] < ep["t"]
    )
    n_1f = sum(
        1 for ep in episodes
        if ep["recorded"] == "Braga"
        and float(np.min(V[ci, ep["t"] - 4: ep["t"] - 1])) < -5.2
        and float(np.min(V[ci, ep["t"] - 4: ep["t"] - 1])) < float(np.min(V[D_IDX["Braga"], ep["t"] - 4: ep["t"] - 1])) - 1.8
    )
    f2 = {
        "obs": f2_obs,
        "golden": float((len(attr_ts) / len(br_ts)) * mean_sig_t3),
        "raw": 0.0,
        "rigorous": float((n_rig / len(br_ts)) * mean_sig_t3),
        "one_fact": float((n_1f / len(br_ts)) * mean_sig_t3),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "raw": raw, "rigorous": rig, "one_fact": one_fact, "over": over, "cutoff": cutoff,
        "f2": f2,
    }


# =============================================================================
# STEP 3 (E3): unmetered_component
# =============================================================================

def simulate_s3(seed):
    rng = np.random.default_rng(seed + 303)
    n_years = 5
    years = np.arange(2022, 2027)
    n_per_dy = 600  # 600 MV lateral outages/district/yr -> 18,000 outages total

    c0_true, tau_true, ct_true = 0.48, 1.35, 0.065

    # Realistic 15 kV MV lateral load scale (~190-350 MWh/yr!)
    # Coimbra: maritime mild temp + fast restoration (low CLPU ~1.28x), huge zero-export BTM -> raw SCADA plunges Coimbra!
    # Evora: interior Alentejo extreme temp + long rural patrols (high CLPU ~1.88x), low BTM -> raw reclose explodes Evora to #1!
    d_cfg = {
        # (mean_gross_mw, mean_dur, temp_sd, exp26_mw_per_ghi, zexp22_mw, zexp26_mw)
        "Aveiro":  (0.325, 1.48,  7.5, 0.032, 0.055, 0.115),
        "Braga":   (0.305, 1.50,  8.0, 0.030, 0.050, 0.105),
        "Coimbra": (0.285, 1.25,  4.8, 0.036, 0.440, 0.720),
        "Evora":   (0.130, 3.05, 16.5, 0.025, 0.030, 0.060),
        "Leiria":  (0.220, 1.38,  6.8, 0.026, 0.065, 0.125),
        "Setubal": (0.235, 1.42,  7.6, 0.030, 0.050, 0.105),
    }

    records = {}
    truth = {}
    export_reg_2026 = {}

    for d in DISTRICTS:
        mu_mw, mu_dur, t_sd, exp26, z22, z26 = d_cfg[d]
        export_reg_2026[d] = exp26
        yr_arr, dur_arr, temp_arr, ghi_arr, net_arr, rec_arr, gross_true_arr = [], [], [], [], [], [], []
        for yi, y in enumerate(years):
            frac = yi / 4.0
            exp_y = exp26 * (0.65 + 0.35 * frac)
            zexp_y = z22 + (z26 - z22) * (frac ** 1.15)
            theta_y = exp_y + zexp_y

            dur = np.clip(rng.gamma(shape=3.4, scale=mu_dur / 3.4, size=n_per_dy), 0.25, 8.0)
            temp = np.clip(17.5 + rng.normal(0.0, t_sd, size=n_per_dy), -3.0, 42.0)
            is_day = rng.random(n_per_dy) < 0.62
            ghi = np.where(is_day, rng.beta(2.4, 1.6, size=n_per_dy) * 0.94, 0.0)

            gross = np.clip(
                rng.gamma(shape=14.0, scale=mu_mw / 14.0, size=n_per_dy)
                * (1.0 + 0.012 * np.abs(temp - 18.0))
                * np.where(is_day, 1.15, 0.88),
                0.08, 1.60,
            )
            btm = theta_y * ghi * np.exp(rng.normal(0.0, 0.045, size=n_per_dy))
            gross = np.maximum(gross, btm + 0.055)
            net_mw = (gross - btm) * np.exp(rng.normal(0.0, 0.018, size=n_per_dy))

            clpu = 1.0 + c0_true * (1.0 - np.exp(-dur / tau_true)) * (1.0 + ct_true * np.abs(temp - 18.0))
            rec_mw = gross * clpu * np.exp(rng.normal(0.0, 0.032, size=n_per_dy))

            yr_arr.append(np.full(n_per_dy, y))
            dur_arr.append(dur)
            temp_arr.append(temp)
            ghi_arr.append(ghi)
            net_arr.append(net_mw)
            rec_arr.append(rec_mw)
            gross_true_arr.append(gross)

        yr_a = np.concatenate(yr_arr)
        dur_a = np.concatenate(dur_arr)
        temp_a = np.concatenate(temp_arr)
        ghi_a = np.concatenate(ghi_arr)
        net_a = np.concatenate(net_arr)
        rec_a = np.concatenate(rec_arr)
        records[d] = (yr_a, dur_a, temp_a, ghi_a, net_a, rec_a)
        gross_all = np.concatenate(gross_true_arr)
        truth[d] = float(np.sum(gross_all * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]

    all_dur = np.concatenate([records[d][1] for d in DISTRICTS])
    all_temp = np.concatenate([records[d][2] for d in DISTRICTS])
    all_ghi = np.concatenate([records[d][3] for d in DISTRICTS])
    all_net = np.concatenate([records[d][4] for d in DISTRICTS])
    all_rec = np.concatenate([records[d][5] for d in DISTRICTS])
    night = (all_ghi == 0.0)
    r_night = all_rec[night] / all_net[night]
    d_night = all_dur[night]
    t_night = np.abs(all_temp[night] - 18.0)

    def fit_clpu_nls():
        def loss(p):
            c0, tau, ct = p
            pred = 1.0 + c0 * (1.0 - np.exp(-d_night / max(tau, 0.1))) * (1.0 + ct * t_night)
            return float(np.mean((np.log(r_night) - np.log(np.maximum(pred, 0.5))) ** 2))
        res = minimize(loss, [0.40, 1.4, 0.05], method="L-BFGS-B", bounds=[(0.05, 1.5), (0.2, 8.0), (0.0, 0.3)])
        c0, tau, ct = res.x
        return lambda dur, temp: 1.0 + c0 * (1.0 - np.exp(-dur / tau)) * (1.0 + ct * np.abs(temp - 18.0))

    def fit_clpu_poly():
        X = np.column_stack([
            np.ones(len(d_night)), d_night, d_night**2, np.log1p(d_night),
            t_night, d_night * t_night, np.log1p(d_night) * t_night,
        ])
        b = np.linalg.lstsq(X, np.log(r_night), rcond=None)[0]
        smear = float(np.mean(np.exp(np.log(r_night) - X @ b)))
        def fn(dur, temp):
            dt = np.abs(temp - 18.0)
            Xp = np.column_stack([np.ones(len(dur)), dur, dur**2, np.log1p(dur), dt, dur * dt, np.log1p(dur) * dt])
            return np.exp(Xp @ b) * smear
        return fn

    def fit_clpu_huber():
        def loss(p):
            c0, tau, ct = p
            pred = 1.0 + c0 * (1.0 - np.exp(-d_night / max(tau, 0.1))) * (1.0 + ct * t_night)
            r = np.log(r_night) - np.log(np.maximum(pred, 0.5))
            dh = 0.04
            return float(np.mean(np.where(np.abs(r) <= dh, 0.5 * r**2, dh * (np.abs(r) - 0.5 * dh))))
        res = minimize(loss, [0.40, 1.4, 0.05], method="L-BFGS-B", bounds=[(0.05, 1.5), (0.2, 8.0), (0.0, 0.3)])
        c0, tau, ct = res.x
        return lambda dur, temp: 1.0 + c0 * (1.0 - np.exp(-dur / tau)) * (1.0 + ct * np.abs(temp - 18.0))

    clpu_nls = fit_clpu_nls()
    clpu_poly = fit_clpu_poly()
    clpu_huber = fit_clpu_huber()

    def eval_e3(clpu_fn, theta_mode="year_ols"):
        out = {}
        theta_26_map = {}
        for d in DISTRICTS:
            yr_a, dur_a, temp_a, ghi_a, net_a, rec_a = records[d]
            clpu_hat = clpu_fn(dur_a, temp_a)
            implied_btm = rec_a / clpu_hat - net_a
            if theta_mode == "direct_deconv":
                gross_hat = rec_a / clpu_hat
                day26 = (yr_a == 2026) & (ghi_a > 0)
                theta_26_map[d] = float(np.sum(implied_btm[day26] * ghi_a[day26]) / np.sum(ghi_a[day26]**2))
            else:
                gross_hat = net_a.copy()
                for y in years:
                    m_dy = (yr_a == y) & (ghi_a > 0)
                    g = ghi_a[m_dy]
                    ib = implied_btm[m_dy]
                    if theta_mode == "year_ols":
                        th = max(0.0, float(np.sum(ib * g) / np.sum(g**2)))
                    elif theta_mode == "year_ratio":
                        th = max(0.0, float(np.sum(ib) / np.sum(g)))
                    elif theta_mode == "year_huber":
                        th = max(0.0, float(np.sum(ib * g) / np.sum(g**2)))
                        for _ in range(10):
                            r = ib - th * g
                            mad = np.median(np.abs(r)) * 1.4826 + 1e-6
                            w = np.where(np.abs(r) <= 1.345 * mad, 1.0, 1.345 * mad / np.abs(r))
                            th = max(0.0, float(np.sum(w * ib * g) / np.sum(w * g**2)))
                    elif theta_mode == "trend_ols":
                        m_all = (ghi_a > 0)
                        X_t = np.column_stack([ghi_a[m_all], ghi_a[m_all] * (yr_a[m_all] - 2022)])
                        bt = np.linalg.lstsq(X_t, implied_btm[m_all], rcond=None)[0]
                        th = max(0.0, float(bt[0] + bt[1] * (y - 2022)))
                    else:
                        raise ValueError(theta_mode)
                    gross_hat[m_dy] = net_a[m_dy] + th * g
                    if y == 2026:
                        theta_26_map[d] = th
            out[d] = float(np.sum(gross_hat * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]
        return out, theta_26_map

    golden, theta26_gold = eval_e3(clpu_nls, "year_ols")
    variants = [
        golden,
        eval_e3(clpu_poly, "year_ols")[0],
        eval_e3(clpu_huber, "year_huber")[0],
        eval_e3(clpu_nls, "year_ratio")[0],
        eval_e3(clpu_nls, "trend_ols")[0],
        eval_e3(clpu_nls, "direct_deconv")[0],
        eval_e3(clpu_poly, "direct_deconv")[0],
    ]

    raw = {}
    for d in DISTRICTS:
        _, dur_a, _, _, net_a, _ = records[d]
        raw[d] = float(np.sum(net_a * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]

    rig = {}
    for d in DISTRICTS:
        yr_a, dur_a, _, ghi_a, net_a, _ = records[d]
        exp_y_arr = export_reg_2026[d] * (0.65 + 0.35 * (yr_a - 2022) / 4.0)
        rig[d] = float(np.sum((net_a + exp_y_arr * ghi_a) * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]

    # one_fact_shortcut: Raw reclose_2min_mw * dur (no CLPU stripping -> explodes Evora!)
    one_fact = {}
    for d in DISTRICTS:
        _, dur_a, _, _, _, rec_a = records[d]
        one_fact[d] = float(np.sum(rec_a * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]

    # over-corrected: treats full unstripped reclose surge (plus unstripped cold-soak tail) as permanent gross load
    over = {}
    for d in DISTRICTS:
        _, dur_a, _, ghi_a, _, rec_a = records[d]
        over[d] = float(np.sum(rec_a * (1.0 + 0.10 * dur_a) * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]

    # cutoff: raw reclose only on GHI > 0.45 without CLPU stripping, SCADA net elsewhere
    cutoff = {}
    for d in DISTRICTS:
        _, dur_a, _, ghi_a, net_a, rec_a = records[d]
        cutoff[d] = float(np.sum(np.where(ghi_a > 0.45, rec_a, net_a) * dur_a) / n_years) * PLAN_2028[d]["scale_mv"]

    # Falsification F3: 2026 daytime (GHI > 0.4) CLPU-adjusted BTM excess per unit GHI, Coimbra minus Evora (kW/(kW/m^2))
    def calc_f3_obs(d):
        yr_a, dur_a, temp_a, ghi_a, net_a, rec_a = records[d]
        m = (yr_a == 2026) & (ghi_a > 0.4)
        ib = rec_a[m] / clpu_nls(dur_a[m], temp_a[m]) - net_a[m]
        return float(np.sum(ib) / np.sum(ghi_a[m])) * 1000.0

    def calc_f3_unstripped(d):
        yr_a, dur_a, _, ghi_a, net_a, rec_a = records[d]
        m = (yr_a == 2026) & (ghi_a > 0.4)
        return float(np.sum(rec_a[m] - net_a[m]) / np.sum(ghi_a[m])) * 1000.0

    f3_obs = calc_f3_obs("Coimbra") - calc_f3_obs("Evora")
    f3 = {
        "obs": f3_obs,
        "golden": float(theta26_gold["Coimbra"] - theta26_gold["Evora"]) * 1000.0,
        "raw": 0.0,
        "rigorous": float(export_reg_2026["Coimbra"] - export_reg_2026["Evora"]) * 1000.0,
        "one_fact": float(calc_f3_unstripped("Coimbra") - calc_f3_unstripped("Evora")),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "raw": raw, "rigorous": rig, "one_fact": one_fact, "over": over, "cutoff": cutoff,
        "f3": f3, "theta26_gold": theta26_gold,
    }


# =============================================================================
# STEP 4 (E4): bounded_outcome_headroom
# =============================================================================

def _softplus(x, beta=3.0):
    bx = beta * x
    return np.where(bx > 30.0, x, np.log1p(np.exp(np.clip(bx, -50.0, 30.0))) / beta)


def simulate_s4(seed):
    rng = np.random.default_rng(seed + 404)
    n_pilot = 40
    n_roll = 160
    n_circ = n_pilot + n_roll
    n_seg = 8

    h_floor_true = 4.20
    alpha_true = 0.88
    beta_true = 3.0

    # Coimbra (uniform 4.40 hr -> -6% true cut -> ~295 MWh) and Setubal (bimodal 0.75/11.50 -> exact 4.405 hr -> -51% cut -> ~275 MWh, raw ~440 -> +165 MWh jump!)
    roll_cfg = {
        # (mode, total_roll_mw_per_circ, hi_frac_mw, lo_h, hi_h)
        "Aveiro":  ("bimodal", 0.615, 0.33, 0.85, 11.40),
        "Braga":   ("uniform", 0.340, 0.50, 3.85,  4.55),
        "Coimbra": ("uniform", 0.365, 0.50, 4.15,  4.65),  # exact 4.40 hr mean!
        "Evora":   ("uniform", 0.315, 0.50, 3.90,  4.60),
        "Leiria":  ("bimodal", 0.365, 0.32, 0.90, 11.20),
        "Setubal": ("bimodal", 0.945, 0.36, 0.65, 11.10),  # exact 0.64*0.65 + 0.36*11.10 = 4.412 hr mean!
    }

    pilot_pre_h, pilot_post_h, pilot_mw, pilot_dist = [], [], [], []
    roll_pre_h, roll_mw, roll_dist = [], [], []
    pilot_circ_pre_mwh, pilot_circ_post_mwh, pilot_circ_mw, pilot_circ_dist = [], [], [], []
    roll_circ_pre_mwh, roll_circ_mw, roll_circ_dist = [], [], []

    truth = {}
    for di, d in enumerate(DISTRICTS):
        p_truth_post = 0.0
        for ci in range(n_pilot):
            h_true_pre = np.concatenate([rng.uniform(0.8, 4.1, 5), rng.uniform(4.4, 13.0, 3)])
            mw_s = rng.uniform(0.015, 0.042, n_seg)
            h_22_23 = h_true_pre[:, None] * np.exp(rng.normal(0.0, 0.08, (n_seg, 2)))
            h_true_post = np.maximum(0.3, h_true_pre - alpha_true * _softplus(h_true_pre - h_floor_true, beta_true))
            h_24_26 = h_true_post[:, None] * np.exp(rng.normal(0.0, 0.08, (n_seg, 3)))

            pre_mean = h_22_23.mean(axis=1)
            post_mean = h_24_26.mean(axis=1)
            p_truth_post += float(np.sum(mw_s * h_true_post))

            pilot_pre_h.append(pre_mean)
            pilot_post_h.append(post_mean)
            pilot_mw.append(mw_s)
            pilot_dist.append(np.full(n_seg, di))

            pilot_circ_pre_mwh.append(float(np.sum(mw_s * pre_mean)))
            pilot_circ_post_mwh.append(float(np.sum(mw_s * post_mean)))
            pilot_circ_mw.append(float(np.sum(mw_s)))
            pilot_circ_dist.append(di)

        mode, tot_mw_c, hi_frac, lo_h, hi_h = roll_cfg[d]
        r_truth_post = 0.0
        for ci in range(n_roll):
            c_mw = tot_mw_c * rng.uniform(0.86, 1.14)
            if mode == "uniform":
                h_true_pre = rng.uniform(lo_h, hi_h, n_seg)
                mw_s = c_mw * rng.dirichlet(np.full(n_seg, 4.0))
            else:
                h_lo = np.clip(rng.normal(lo_h, 0.15, 5), 0.45, 2.5)
                h_hi = np.clip(rng.normal(hi_h, 0.80, 3), 6.0, 16.5)
                h_true_pre = np.concatenate([h_lo, h_hi])
                w_lo = (1.0 - hi_frac) * rng.dirichlet(np.full(5, 5.0))
                w_hi = hi_frac * rng.dirichlet(np.full(3, 5.0))
                mw_s = c_mw * np.concatenate([w_lo, w_hi])

            h_22_26 = h_true_pre[:, None] * np.exp(rng.normal(0.0, 0.08, (n_seg, 5)))
            obs_pre = h_22_26.mean(axis=1)
            h_true_post = np.maximum(0.3, h_true_pre - alpha_true * _softplus(h_true_pre - h_floor_true, beta_true))
            r_truth_post += float(np.sum(mw_s * h_true_post))

            roll_pre_h.append(obs_pre)
            roll_mw.append(mw_s)
            roll_dist.append(np.full(n_seg, di))

            roll_circ_pre_mwh.append(float(np.sum(mw_s * obs_pre)))
            roll_circ_mw.append(float(np.sum(mw_s)))
            roll_circ_dist.append(di)

        truth[d] = (p_truth_post + r_truth_post) * PLAN_2028[d]["scale_dist"]

    p_pre = np.concatenate(pilot_pre_h)
    p_post = np.concatenate(pilot_post_h)
    p_mw = np.concatenate(pilot_mw)
    p_d = np.concatenate(pilot_dist)
    r_pre = np.concatenate(roll_pre_h)
    r_mw = np.concatenate(roll_mw)
    r_d = np.concatenate(roll_dist)

    pc_pre = np.array(pilot_circ_pre_mwh)
    pc_post = np.array(pilot_circ_post_mwh)
    pc_mw = np.array(pilot_circ_mw)
    pc_d = np.array(pilot_circ_dist)
    rc_pre = np.array(roll_circ_pre_mwh)
    rc_mw = np.array(roll_circ_mw)
    rc_d = np.array(roll_circ_dist)

    def agg_e4(pred_roll_h):
        out = {}
        for di, d in enumerate(DISTRICTS):
            p_sum = float(np.sum(p_mw[p_d == di] * p_post[p_d == di]))
            r_sum = float(np.sum(r_mw[r_d == di] * pred_roll_h[r_d == di]))
            out[d] = (p_sum + r_sum) * PLAN_2028[d]["scale_dist"]
        return out

    def fit_hinge(huber=False, weighted=False):
        w = p_mw if weighted else np.ones_like(p_pre)
        def loss(params):
            hf, al = params
            pred = p_pre - al * np.maximum(0.0, p_pre - hf)
            r = p_post - pred
            if huber:
                dh = 0.25
                return float(np.sum(w * np.where(np.abs(r) <= dh, 0.5 * r**2, dh * (np.abs(r) - 0.5 * dh))))
            return float(np.sum(w * r**2))
        res = minimize(loss, [3.5, 0.80], method="Nelder-Mead")
        hf, al = float(res.x[0]), float(np.clip(res.x[1], 0.0, 1.0))
        return lambda h: np.maximum(0.2, h - al * np.maximum(0.0, h - hf)), (hf, al)

    def fit_softplus(beta_val=3.0):
        def loss(params):
            hf, al = params
            pred = p_pre - al * _softplus(p_pre - hf, beta_val)
            return float(np.mean((p_post - pred) ** 2))
        res = minimize(loss, [3.5, 0.80], method="Nelder-Mead")
        hf, al = float(res.x[0]), float(np.clip(res.x[1], 0.0, 1.0))
        return lambda h: np.maximum(0.2, h - al * _softplus(h - hf, beta_val)), (hf, al)

    def fit_binned_spline():
        # Continuous piecewise-linear regression spline on h_pre with interior knots at 3.8, 4.4, 7.0 hr
        knots = [3.8, 4.4, 7.0]
        def basis(h):
            cols = [np.ones_like(h), h] + [np.maximum(0.0, h - k) for k in knots]
            return np.column_stack(cols)
        b = np.linalg.lstsq(basis(p_pre), p_post, rcond=None)[0]
        return lambda h: np.maximum(0.2, basis(h) @ b)

    def fit_dist_alpha():
        _, (hf_g, _) = fit_hinge()
        al_d = {}
        for di in range(len(DISTRICTS)):
            m = (p_d == di)
            ex = np.maximum(0.0, p_pre[m] - hf_g)
            drop = p_pre[m] - p_post[m]
            al_d[di] = float(np.clip(np.sum(ex * drop) / np.sum(ex**2), 0.0, 1.0))
        out = np.zeros_like(r_pre)
        for di in range(len(DISTRICTS)):
            m = (r_d == di)
            out[m] = np.maximum(0.2, r_pre[m] - al_d[di] * np.maximum(0.0, r_pre[m] - hf_g))
        return out

    fn_hinge, (hf_hat, al_hat) = fit_hinge(huber=False, weighted=False)
    fn_hinge_w, _ = fit_hinge(huber=False, weighted=True)
    fn_huber, _ = fit_hinge(huber=True, weighted=False)
    fn_sp3, _ = fit_softplus(3.0)
    fn_sp2, _ = fit_softplus(2.5)
    fn_bin = fit_binned_spline()

    golden = agg_e4(fn_hinge(r_pre))
    variants = [
        golden,
        agg_e4(fn_hinge_w(r_pre)),
        agg_e4(fn_huber(r_pre)),
        agg_e4(fn_sp3(r_pre)),
        agg_e4(fn_sp2(r_pre)),
        agg_e4(fn_bin(r_pre)),
        agg_e4(fit_dist_alpha()),
    ]

    circ_ratio = float(np.sum(pc_post) / np.sum(pc_pre))
    raw = {}
    for di, d in enumerate(DISTRICTS):
        p_sum = float(np.sum(pc_post[pc_d == di]))
        r_sum = float(np.sum(rc_pre[rc_d == di]) * circ_ratio)
        raw[d] = (p_sum + r_sum) * PLAN_2028[d]["scale_dist"]

    pc_hr_pre = pc_pre / pc_mw
    pc_hr_post = pc_post / pc_mw
    def loss_c(params):
        hf, al = params
        pred = pc_hr_pre - al * np.maximum(0.0, pc_hr_pre - hf)
        return float(np.mean((pc_hr_post - pred) ** 2))
    res_c = minimize(loss_c, [2.5, 0.65], method="Nelder-Mead")
    hf_c, al_c = float(res_c.x[0]), float(np.clip(res_c.x[1], 0.0, 1.0))
    rc_hr_pre = rc_pre / rc_mw
    rc_hr_pred = np.maximum(0.2, rc_hr_pre - al_c * np.maximum(0.0, rc_hr_pre - hf_c))
    rig = {}
    for di, d in enumerate(DISTRICTS):
        p_sum = float(np.sum(pc_post[pc_d == di]))
        r_sum = float(np.sum(rc_mw[rc_d == di] * rc_hr_pred[rc_d == di]))
        rig[d] = (p_sum + r_sum) * PLAN_2028[d]["scale_dist"]

    seg_ratio = float(np.sum(p_post * p_mw) / np.sum(p_pre * p_mw))
    one_fact = agg_e4(r_pre * seg_ratio)

    # over-corrected: over-inflated floor h_floor = 8.2 hr -> leaves Setubal high above Coimbra!
    over = agg_e4(np.maximum(0.2, r_pre - 0.90 * np.maximum(0.0, r_pre - 8.2)))

    # cutoff: cuts circuits > 5.0 hr by 60%, <= 5.0 hr by 0%
    cutoff = {}
    for di, d in enumerate(DISTRICTS):
        p_sum = float(np.sum(pc_post[pc_d == di]))
        m = (rc_d == di)
        r_sum = float(np.sum(np.where(rc_hr_pre[m] > 5.0, rc_pre[m] * 0.40, rc_pre[m])))
        cutoff[d] = (p_sum + r_sum) * PLAN_2028[d]["scale_dist"]

    m_hi = (p_pre > 8.0)
    m_lo = (p_pre >= 2.0) & (p_pre <= 4.0)
    pct_obs_hi = float(1.0 - np.sum(p_post[m_hi]) / np.sum(p_pre[m_hi])) * 100.0
    pct_obs_lo = float(1.0 - np.sum(p_post[m_lo]) / np.sum(p_pre[m_lo])) * 100.0
    f4_obs = pct_obs_hi - pct_obs_lo
    p_gold = fn_hinge(p_pre)
    f4_gold = (
        (1.0 - float(np.sum(p_gold[m_hi]) / np.sum(p_pre[m_hi])))
        - (1.0 - float(np.sum(p_gold[m_lo]) / np.sum(p_pre[m_lo])))
    ) * 100.0
    f4_rig_hi = float(1.0 - np.sum(np.maximum(0.2, p_pre[m_hi] - al_c * np.maximum(0.0, p_pre[m_hi] - hf_c))) / np.sum(p_pre[m_hi])) * 100.0
    f4_rig_lo = float(1.0 - np.sum(np.maximum(0.2, p_pre[m_lo] - al_c * np.maximum(0.0, p_pre[m_lo] - hf_c))) / np.sum(p_pre[m_lo])) * 100.0
    f4 = {
        "obs": f4_obs,
        "golden": f4_gold,
        "raw": 0.0,
        "rigorous": f4_rig_hi - f4_rig_lo,
        "one_fact": 0.0,
        "hf_hat": hf_hat, "al_hat": al_hat,
        "coimbra_circ_hr": float(np.mean(rc_hr_pre[rc_d == D_IDX["Coimbra"]])),
        "setubal_circ_hr": float(np.mean(rc_hr_pre[rc_d == D_IDX["Setubal"]])),
    }

    return {
        "truth": truth, "golden": golden, "variants": variants,
        "raw": raw, "rigorous": rig, "one_fact": one_fact, "over": over, "cutoff": cutoff,
        "f4": f4,
    }


def _sum_maps(*maps):
    return {d: sum(m[d] for m in maps) for d in DISTRICTS}


def build_spec(seed=SEED):
    r1 = simulate_s1(seed)
    r2 = simulate_s2(seed)
    r3 = simulate_s3(seed)
    r4 = simulate_s4(seed)

    g1, g2, g3, g4 = r1["golden"], r2["golden"], r3["golden"], r4["golden"]
    h1, h2, h3, h4 = r1["raw"], r2["raw"], r3["raw"], r4["raw"]
    t1, t2, t3, t4 = r1["truth"], r2["truth"], r3["truth"], r4["truth"]
    rig1, rig2, rig3, rig4 = r1["rigorous"], r2["rigorous"], r3["rigorous"], r4["rigorous"]

    truth_tot = _sum_maps(t1, t2, t3, t4)
    gold_tot = _sum_maps(g1, g2, g3, g4)
    raw_tot = _sum_maps(h1, h2, h3, h4)
    rig_tot = _sum_maps(rig1, rig2, rig3, rig4)

    v1_list, v2_list, v3_list, v4_list = r1["variants"], r2["variants"], r3["variants"], r4["variants"]
    fam_tot = {d: [] for d in DISTRICTS}
    fam_s1 = {d: [] for d in DISTRICTS}
    fam_s2 = {d: [] for d in DISTRICTS}
    fam_s3 = {d: [] for d in DISTRICTS}
    fam_s4 = {d: [] for d in DISTRICTS}
    combos = [
        (0, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0), (3, 0, 0, 0),
        (4, 1, 0, 0), (5, 2, 0, 0), (6, 3, 1, 0), (0, 4, 2, 1),
        (1, 5, 3, 2), (2, 6, 4, 3), (3, 1, 5, 4), (4, 2, 6, 5),
        (5, 3, 1, 6), (6, 4, 2, 1), (1, 5, 4, 3), (2, 6, 5, 6),
    ]
    for i1, i2, i3, i4 in combos:
        for d in DISTRICTS:
            fam_s1[d].append(v1_list[i1][d])
            fam_s2[d].append(v2_list[i2][d])
            fam_s3[d].append(v3_list[i3][d])
            fam_s4[d].append(v4_list[i4][d])
            fam_tot[d].append(v1_list[i1][d] + v2_list[i2][d] + v3_list[i3][d] + v4_list[i4][d])

    lat = {}
    for mask in range(1, 16):
        s_in = []
        if mask & 1: s_in.append("S1")
        if mask & 2: s_in.append("S2")
        if mask & 4: s_in.append("S3")
        if mask & 8: s_in.append("S4")
        lat["+".join(s_in)] = _sum_maps(
            h1 if (mask & 1) else g1,
            h2 if (mask & 2) else g2,
            h3 if (mask & 4) else g3,
            h4 if (mask & 8) else g4,
        )

    gen_1, gen_2, gen_3, gen_4 = r1["over"], r2["over"], r3["over"], r4["over"]
    gen_tot = _sum_maps(gen_1, gen_2, gen_3, gen_4)
    cal_1, cal_2, cal_3, cal_4 = rig1, rig2, rig3, rig4
    cal_tot = rig_tot
    hdg_1, hdg_2, hdg_3, hdg_4 = h1, h2, h3, h4
    hdg_tot = raw_tot
    cut_1, cut_2, cut_3, cut_4 = r1["cutoff"], r2["cutoff"], r3["cutoff"], r4["cutoff"]
    cut_tot = _sum_maps(cut_1, cut_2, cut_3, cut_4)

    f1, f2, f3, f4 = r1["f1"], r2["f2"], r3["f3"], r4["f4"]
    def comp_err(key):
        e1 = abs(f1[key] - f1["obs"]) / max(abs(f1["obs"]), 0.5)
        e2 = abs(f2[key] - f2["obs"]) / max(abs(f2["obs"]), 0.5)
        e3 = abs(f3[key] - f3["obs"]) / max(abs(f3["obs"]), 50.0)
        e4 = abs(f4[key] - f4["obs"]) / max(abs(f4["obs"]), 5.0)
        return float(e1 + e2 + e3 + e4)

    figures = []
    step_meta = [
        ("Step1", "S1", g1, h1, rig1, gen_1, cal_1, hdg_1, cut_1, fam_s1, r1["one_fact"]),
        ("Step2", "S2", g2, h2, rig2, gen_2, cal_2, hdg_2, cut_2, fam_s2, r2["one_fact"]),
        ("Step3", "S3", g3, h3, rig3, gen_3, cal_3, hdg_3, cut_3, fam_s3, r3["one_fact"]),
        ("Step4", "S4", g4, h4, rig4, gen_4, cal_4, hdg_4, cut_4, fam_s4, r4["one_fact"]),
    ]
    for st_name, sid, gm, hm, rm, gem, cam, hdm, cum, fm, ofm in step_meta:
        bit = {"S1": 1, "S2": 2, "S3": 4, "S4": 8}[sid]
        for idx_d, d in enumerate(DISTRICTS):
            sent = f"{st_name}_grp{1 if idx_d < 3 else 2}"
            fv = fm[d]
            lo_f, hi_f = min(fv + [gm[d]]), max(fv + [gm[d]])
            half = max(0.03 * abs(gm[d]), max(gm[d] - lo_f, hi_f - gm[d]) * 1.25)
            band = [gm[d] - half, gm[d] + half]
            f_lat = {}
            for mask in range(1, 16):
                s_in = []
                if mask & 1: s_in.append("S1")
                if mask & 2: s_in.append("S2")
                if mask & 4: s_in.append("S3")
                if mask & 8: s_in.append("S4")
                f_lat["+".join(s_in)] = hm[d] if (mask & bit) else gm[d]
            figures.append({
                "id": f"E{st_name[-1]}_{d}",
                "step": st_name,
                "sentence": sent,
                "weight": 1.0,
                "golden": gm[d],
                "family": fv,
                "band": band,
                "lattice": f_lat,
                "routes": {
                    "rigorous": rm[d],
                    "generous": gem[d],
                    "calibrated": cam[d],
                    "hedge": hdm[d],
                    "cutoff": cum[d],
                },
            })

    ofs_s1 = {"members": _sum_maps(r1["one_fact"], g2, g3, g4), "figures": {f"E1_{d}": r1["one_fact"][d] for d in DISTRICTS}}
    ofs_s2 = {"members": _sum_maps(g1, r2["one_fact"], g3, g4), "figures": {f"E2_{d}": r2["one_fact"][d] for d in DISTRICTS}}
    ofs_s3 = {"members": _sum_maps(g1, g2, r3["one_fact"], g4), "figures": {f"E3_{d}": r3["one_fact"][d] for d in DISTRICTS}}
    ofs_s4 = {"members": _sum_maps(g1, g2, g3, r4["one_fact"]), "figures": {f"E4_{d}": r4["one_fact"][d] for d in DISTRICTS}}

    spec = {
        "task": "task22 architecture 11: RETN Portugal 2028 Priority Grid Hardening Grant (seed %d)" % seed,
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": {
            d: {
                "truth": truth_tot[d],
                "golden": gold_tot[d],
                "family": fam_tot[d],
                "routes": {"direct": raw_tot[d], "rigorous": rig_tot[d]},
            }
            for d in DISTRICTS
        },
        "stumps": {
            "S1": {
                "axis": "unit",
                "opens": "Aveiro",
                "said_out_loud": "Booked tie-transformer transfer capacity includes recallable empty planned-work holds; deconvolve each occupant portfolio's live energized fraction from multi-occupant substation busbar telemetry and integrate bay-level thermal exceedance over the 2028 booking mix.",
                "steps_left": 4,
                "precedents": ["L144", "L134"],
                "sides": {"over": _sum_maps(r1["over"], g2, g3, g4)},
                "one_fact_shortcut": ofs_s1,
            },
            "S2": {
                "axis": "who",
                "opens": "Braga",
                "said_out_loud": "Downstream weak-grid 60 kV victims trip first on propagating upstream hub faults; strip common national grid voltage drift, standardize by each district's quiet noise floor, and attribute cascade outages to the interconnected upstream precursor.",
                "steps_left": 4,
                "precedents": ["L137"],
                "sides": {"over": _sum_maps(g1, r2["over"], g3, g4)},
                "one_fact_shortcut": ofs_s2,
            },
            "S3": {
                "axis": "what",
                "opens": "Coimbra",
                "said_out_loud": "Zero-export behind-the-meter generation trips offline under EN 50549 anti-islanding lockout at breaker reclosure; estimate cold-load pickup inrush on nighttime zero-irradiance recloses first, then deconvolve growing 2022-2026 unmetered BTM self-consumption on daytime recloses.",
                "steps_left": 4,
                "precedents": ["L145", "L146"],
                "sides": {"over": _sum_maps(g1, g2, r3["over"], g4)},
                "one_fact_shortcut": ofs_s3,
            },
            "S4": {
                "axis": "against",
                "opens": "Setubal",
                "said_out_loud": "Sectionalizer automation cannot cut outages below each segment's irreducible trunk/patrol floor, and within-circuit load-hour heterogeneity hides this bound in circuit averages; fit the segment-level bounded-headroom curve on pilot segments and aggregate load-weighted predictions across 2028 rollout segments.",
                "steps_left": 4,
                "precedents": ["L139", "L142"],
                "sides": {"over": _sum_maps(g1, g2, g3, r4["over"])},
                "one_fact_shortcut": ofs_s4,
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite normalized error across four closed-archive diagnostics: F1 (2026 high-vs-low busbar-implied live load EUE gap on 72-95% booked bays), F2 (Braga outage lag-3 standardized Coimbra precursor asymmetry), F3 (2026 Coimbra-minus-Evora CLPU-adjusted daytime BTM excess per kW/m^2), and F4 (PILOT_2024 >8h vs 2-4h segment reduction gap pp)",
            "observes_target": False,
            "truth": 0.0,
            "golden": comp_err("golden"),
            "rivals": {
                "raw": comp_err("raw"),
                "rigorous": comp_err("rigorous"),
                "one_fact": comp_err("one_fact"),
            },
        },
        "run_routes": {
            "generous": gen_tot,
            "calibrated": cal_tot,
            "hedge": hdg_tot,
            "cutoff": cut_tot,
        },
        "steps": {
            "Step1": {"title": "2028 Tie-Transformer Transfer Overload EUE (E1)", "stumps": ["S1"], "share": 17.5},
            "Step2": {"title": "2028 60 kV Originated Cascade Disturbance EUE (E2)", "stumps": ["S2"], "share": 17.5},
            "Step3": {"title": "2028 15 kV MV Feeder Gross Interrupted Demand EUE (E3)", "stumps": ["S3"], "share": 17.5},
            "Step4": {"title": "2028 Post-Automation Distribution Residual EUE (E4)", "stumps": ["S4"], "share": 17.5},
        },
        "figures": figures,
    }

    gcall = corelib._calls(spec, gold_tot)
    cart_flips = 0
    min_lead = 1e9
    for v1 in v1_list:
        for v2 in v2_list:
            for v3 in v3_list:
                for v4 in v4_list:
                    tot_v = _sum_maps(v1, v2, v3, v4)
                    if corelib._calls(spec, tot_v) != gcall:
                        cart_flips += 1
                    lead = tot_v["Coimbra"] - max(tot_v[d] for d in DISTRICTS if d != "Coimbra")
                    if lead < min_lead:
                        min_lead = lead

    forcing_flips = 0
    for st_g, st_h in [(g1, h1), (g2, h2), (g3, h3), (g4, h4)]:
        for mult in (0.80, 1.20):
            pert = {d: gold_tot[d] + (mult - 1.0) * (st_g[d] - st_h[d]) for d in DISTRICTS}
            if corelib._calls(spec, pert) != gcall:
                forcing_flips += 1

    diag = {
        "r1": r1, "r2": r2, "r3": r3, "r4": r4,
        "truth_tot": truth_tot, "gold_tot": gold_tot,
        "gcall": gcall, "cart_flips": cart_flips,
        "min_lead": min_lead, "forcing_flips": forcing_flips,
        "comp_err": {k: comp_err(k) for k in ("golden", "raw", "rigorous", "one_fact")},
    }
    return spec, diag


def main():
    args = sys.argv[1:]
    if "--multiseed" in args:
        all_ok = True
        for sd in range(SEED, SEED + 5):
            spec, diag = build_spec(sd)
            rows, level = corelib.check(spec)
            fails = [r for r in rows if r[1] == "FAIL"]
            ok = (level == 5 and not fails and diag["cart_flips"] == 0 and diag["forcing_flips"] == 0)
            all_ok = all_ok and ok
            print(
                f"seed {sd}: level={level} fails={len(fails)} cart_flips={diag['cart_flips']} "
                f"min_lead={diag['min_lead']:.2f} forcing_flips={diag['forcing_flips']} "
                f"winner={diag['gcall']}"
            )
            for f in fails:
                print("   FAIL:", f)
        sys.exit(0 if all_ok else 1)

    spec, diag = build_spec(SEED)
    print("\n=== ARCH 11 STEP COMPONENTS (GOLDEN / RAW / RIGOROUS / ONE_FACT) ===")
    print(f"{'District':10s} | {'E1 g/r/1f':19s} | {'E2 g/r/1f':19s} | {'E3 g/r/1f':19s} | {'E4 g/r/1f':19s} | {'Tot':7s}")
    r1, r2, r3, r4 = diag["r1"], diag["r2"], diag["r3"], diag["r4"]
    for d in DISTRICTS:
        print(
            f"{d:10s} | {r1['golden'][d]:5.1f}/{r1['raw'][d]:5.1f}/{r1['one_fact'][d]:5.1f} "
            f"| {r2['golden'][d]:5.1f}/{r2['raw'][d]:5.1f}/{r2['one_fact'][d]:5.1f} "
            f"| {r3['golden'][d]:5.1f}/{r3['raw'][d]:5.1f}/{r3['one_fact'][d]:5.1f} "
            f"| {r4['golden'][d]:5.1f}/{r4['raw'][d]:5.1f}/{r4['one_fact'][d]:5.1f} "
            f"| {diag['gold_tot'][d]:6.1f}"
        )
    print(f"\nCartesian (2,401 combos) flips: {diag['cart_flips']}, min Coimbra lead: {diag['min_lead']:.2f} MWh/yr")
    print(f"Forcing (+/-20% across 4 streams, 8 checks) flips: {diag['forcing_flips']}")
    print("F1:", {k: round(v, 3) for k, v in r1["f1"].items()})
    print("F2:", {k: round(v, 3) for k, v in r2["f2"].items()})
    print("F3:", {k: round(v, 3) for k, v in r3["f3"].items()})
    print("F4:", {k: round(v, 3) for k, v in r4["f4"].items()})
    print("Composite falsification err:", {k: round(v, 4) for k, v in diag["comp_err"].items()})
    print("")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
