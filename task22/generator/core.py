#!/usr/bin/env python3
"""task22 architecture 7: 2027 regional grid reliability standby reserve certification (seed 22701).

World: Red Austral de Transmision S.A., a regional high-voltage transmission and renewable-integration
grid operator serving six transmission zones in Chile (Atacama, Biobio, Coquimbo, Los Lagos, Maule,
Valparaiso). Under Grid Reliability Standard RS-2027, each zone's expected 2027 Net Unserved Energy
Exposure (MWh) conforms three disjoint operational record systems:
  Net_EUE(z) = E1(z) + E2(z) - E3(z)
where:
  E1(z) (Step 1, hard, S1, 25 pts): 2027 expected forced-outage MWh across the Dec 2026 condition-watch
        HV substation bay fleet under Day-1 automated condition-protection upgrade (ACPU). Historical
        2021-2026 watch-list spells received ACPU at staggered commissioning months (months 2 to 9);
        early benign self-clearances (Group A) and early catastrophic forced trips (Group B) occur
        before commissioning, so static ever-commissioned T-learners/GLMs suffer severe opposing
        immortal-time bias (L123).
  E2(z) (Step 2, hard, S2, 25 pts): 2027 expected transmission-corridor forced-outage MWh under the
        filed 2027 corridor load-transfer plan. Across 2021-2026, historical zone mean load shifts
        are balanced and every zone holds a 50/50 mix of net-importing thermal corridors (+slope)
        and net-exporting renewable corridors (-slope), so unconditional zone averages look flat
        within ~1% AND both pooled and per-zone regressions on load shift yield zero slope (L127 +
        customer_specific_response) until corridor bus flows (load - gen)/rating are conformed.
  E3(z) (Step 3, hard, S3, 25 pts): 2027 expected deliverable industrial Fast-Frequency-Response (FFR)
        firming relief MWh from the Dec 2026 active roster during filed peak-contingency hours.
        The permanent 2021-2026 enrollment register and monthly settlement telemetry reveal steep,
        zone- and tenure-varying ongoing unscheduled contract attrition; projecting the survivor-
        selected Dec 2026 live roster with contractual roll-offs but zero ongoing attrition (L124,
        L125) massively overstates deliverable relief and flips breaching zones to false compliance.

Decision (RS-2027): Each zone whose Net_EUE(z) >= L_z (40.0 MWh per TWh of filed 2027 zone demand)
breaches certification and must contract its filed N-1 contingency standby reserve block B_z MWh;
zones below L_z contract 0 MWh.
"""

import os
import sys
import time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 22701

ZONES = ["Atacama", "Biobio", "Coquimbo", "Los Lagos", "Maule", "Valparaiso"]
NZ = len(ZONES)
Z_IDX = {z: i for i, z in enumerate(ZONES)}

# Filed RS-2027 statutory parameters (pinned in rs_2027_reliability_standard.pdf)
# Statutory ceiling L_z = 40.0 MWh per TWh of filed 2027 zone demand (40 ppm EUE standard)
LOAD_TWH_2027 = np.array([12.5, 36.5, 11.5, 34.5, 14.5, 39.5])
CEILING_MWH = 40.0 * LOAD_TWH_2027  # [500, 1460, 460, 1380, 580, 1580]
# Statutory N-1 standby reserve block B_z = 4 hours x largest single contingency unit MW
STANDBY_BLOCK_MWH = np.array([260.0, 480.0, 310.0, 370.0, 290.0, 540.0])

# =============================================================================
# STEP 1 (S1): HV Substation Condition-Watch & Staggered ACPU Commissioning
# =============================================================================
S1_N_HIST_PER_ZONE = 6000    # 36,000 historical spells (2021-2025 full 12m + 2026 right-censored)
S1_N_FLEET_BY_ZONE = np.array([390, 450, 390, 440, 400, 460])  # 2,530 active Dec 2026 condition-watch bays
S1_HORIZON = 12              # 12-month monitoring cycle

# Group A (Atacama=0, Coquimbo=2, Maule=4): high early self-clearance (m1..4), escalating late trip hazard, strong ACPU protection
# Group B (Biobio=1, Los Lagos=3, Valparaiso=5): high early forced-trip hazard (m1..4), low early clearance, moderate ACPU protection
S1_TRIP_BASE_M1_4 = np.array([-4.45, -1.25, -4.50, -1.35, -4.40, -1.20])   # log-odds baseline m=1..4
S1_TRIP_BASE_M5_12 = np.array([-2.05, -3.15, -2.10, -3.25, -2.00, -3.10])  # log-odds baseline m=5..12
S1_TRIP_ACPU = np.array([-1.05, -0.48, -1.00, -0.50, -1.10, -0.46])        # true causal log-odds shift of ACPU (Z=1)
S1_CLEAR_BASE_M1_4 = np.array([-0.82, -3.85, -0.78, -3.80, -0.85, -3.90])  # early benign self-clearance
S1_CLEAR_BASE_M5_12 = np.array([-3.30, -3.40, -3.25, -3.35, -3.30, -3.45]) # late self-clearance
S1_CLEAR_ACPU = 0.08  # tiny benign stabilization under ACPU

# Covariate effects on trip and clear log-odds: [age_std, load_std, dga_std, is_220, is_500]
S1_BETA_TRIP = np.array([0.22, 0.28, 0.42, 0.15, 0.30])
S1_BETA_CLEAR = np.array([-0.18, -0.24, -0.38, -0.05, -0.10])

# Severity per forced trip (MWh): lognormal with mean depending on voltage, loading, zone scale
S1_SEV_BASE_LOG = np.array([1.22, 1.05, 1.18, 0.92, 1.24, 1.12])
S1_SEV_BETA = np.array([0.08, 0.20, 0.12, 0.32, 0.65])  # [age_std, load_std, dga_std, is_220, is_500]
S1_SEV_SIGMA = 0.28


def _s1_draw_covariates(rng, n):
    age = rng.uniform(4.0, 36.0, size=n)
    load = rng.uniform(48.0, 92.0, size=n)
    dga = rng.gamma(shape=4.0, scale=0.65, size=n).clip(0.8, 5.5)
    v_cat = rng.choice([0, 1, 2], size=n, p=[0.40, 0.40, 0.20])  # 110, 220, 500 kV
    age_s = (age - 20.0) / 10.0
    load_s = (load - 70.0) / 12.0
    dga_s = (dga - 2.6) / 1.1
    is220 = (v_cat == 1).astype(float)
    is500 = (v_cat == 2).astype(float)
    X = np.column_stack([age_s, load_s, dga_s, is220, is500])
    return X, age, load, dga, v_cat


def _s1_month_probs(z_arr, m, X, z_acpu):
    """Exact multinomial monthly transition probabilities (p_trip, p_clear) at spell month m (1..12)."""
    # Smooth transition between early phase (m=1..4) and late phase (m=5..12) so there is no step cliff
    w_early = 1.0 / (1.0 + np.exp((m - 4.5) / 0.55))
    b_trip = w_early * S1_TRIP_BASE_M1_4[z_arr] + (1.0 - w_early) * S1_TRIP_BASE_M5_12[z_arr]
    b_clear = w_early * S1_CLEAR_BASE_M1_4[z_arr] + (1.0 - w_early) * S1_CLEAR_BASE_M5_12[z_arr]
    eta_t = b_trip + X @ S1_BETA_TRIP + S1_TRIP_ACPU[z_arr] * z_acpu
    eta_c = b_clear + X @ S1_BETA_CLEAR + S1_CLEAR_ACPU * z_acpu
    # Softmax over (stay=0, trip=eta_t, clear=eta_c)
    mx = np.maximum(0.0, np.maximum(eta_t, eta_c))
    e0 = np.exp(-mx)
    et = np.exp(eta_t - mx)
    ec = np.exp(eta_c - mx)
    denom = e0 + et + ec
    return et / denom, ec / denom


def _s1_true_day1_e1(z_fleet, X_fleet):
    """Exact expected 12-month Day-1 ACPU forced-outage MWh by zone under true DGP."""
    n = len(z_fleet)
    surv = np.ones(n)
    p_trip_cum = np.zeros(n)
    for m in range(1, S1_HORIZON + 1):
        pt, pc = _s1_month_probs(z_fleet, m, X_fleet, np.ones(n))
        p_trip_cum += surv * pt
        surv *= (1.0 - pt - pc)
    exp_sev = np.exp(S1_SEV_BASE_LOG[z_fleet] + X_fleet @ S1_SEV_BETA + 0.5 * S1_SEV_SIGMA ** 2)
    out = np.zeros(NZ)
    for zi in range(NZ):
        mask = z_fleet == zi
        out[zi] = np.sum(p_trip_cum[mask] * exp_sev[mask])
    return out


def s1_world():
    rng = np.random.default_rng([SEED, 1])
    n_tot = NZ * S1_N_HIST_PER_ZONE
    z_arr = np.repeat(np.arange(NZ), S1_N_HIST_PER_ZONE)
    X, age, load, dga, v_cat = _s1_draw_covariates(rng, n_tot)
    # Entry years 2021..2026 (2021-2025 full 12m follow-up; 2026 right-censored at Dec 2026)
    entry_year = rng.choice([2021, 2022, 2023, 2024, 2025, 2026], size=n_tot,
                            p=[0.17, 0.17, 0.17, 0.17, 0.17, 0.15])
    entry_month_yr = rng.integers(1, 13, size=n_tot)
    max_obs_m = np.where(entry_year < 2026, S1_HORIZON, 13 - entry_month_yr)

    # Staggered ACPU commissioning schedule (months 3..9, zero commissioning in m=1,2 due to outage-window clearance)
    # Slight covariate dependence (dga & voltage) -> ignorable given (X, still active)
    comm_month = np.zeros(n_tot, dtype=int)  # 0 = never commissioned during spell
    end_month = np.zeros(n_tot, dtype=int)
    outcome = np.zeros(n_tot, dtype=int)  # 0=open/censored at max_obs_m, 1=FORCED_TRIP, 2=CLEARED_NO_TRIP
    sev_mwh = np.zeros(n_tot)

    active = np.ones(n_tot, dtype=bool)
    z_acpu = np.zeros(n_tot)

    # Monthly commissioning hazard for m=3..9 among active uncommissioned bays
    comm_base = {1: -99.0, 2: -99.0, 3: -2.15, 4: -1.45, 5: -1.10, 6: -1.05, 7: -1.35, 8: -1.75, 9: -2.20,
                 10: -99.0, 11: -99.0, 12: -99.0}

    for m in range(1, S1_HORIZON + 1):
        elig_obs = active & (m <= max_obs_m)
        # Censor those whose max_obs_m < m
        cens_now = active & (m > max_obs_m)
        if np.any(cens_now):
            end_month[cens_now] = max_obs_m[cens_now]
            outcome[cens_now] = 0
            active[cens_now] = False

        if not np.any(elig_obs):
            break

        # Commissioning happens at start of month m for eligible active uncommissioned bays
        if m >= 3 and m <= 9:
            elig_c = elig_obs & (z_acpu == 0)
            if np.any(elig_c):
                p_c = expit(comm_base[m] + 0.18 * X[elig_c, 2] + 0.15 * X[elig_c, 3] + 0.25 * X[elig_c, 4])
                got_c = rng.random(np.sum(elig_c)) < p_c
                idx_c = np.where(elig_c)[0][got_c]
                z_acpu[idx_c] = 1.0
                comm_month[idx_c] = m

        # Outcomes during month m
        idx_a = np.where(elig_obs)[0]
        pt, pc = _s1_month_probs(z_arr[idx_a], m, X[idx_a], z_acpu[idx_a])
        u = rng.random(len(idx_a))
        is_trip = u < pt
        is_clear = (~is_trip) & (u < pt + pc)

        t_idx = idx_a[is_trip]
        c_idx = idx_a[is_clear]
        if len(t_idx):
            outcome[t_idx] = 1
            end_month[t_idx] = m
            active[t_idx] = False
            mu_s = S1_SEV_BASE_LOG[z_arr[t_idx]] + X[t_idx] @ S1_SEV_BETA
            sev_mwh[t_idx] = np.exp(rng.normal(mu_s, S1_SEV_SIGMA))
        if len(c_idx):
            outcome[c_idx] = 2
            end_month[c_idx] = m
            active[c_idx] = False

    # Remaining active spells finish censored at max_obs_m
    rem = active
    if np.any(rem):
        end_month[rem] = max_obs_m[rem]
        outcome[rem] = 0

    # 2027 active Dec 2026 condition-watch fleet
    n_fl = int(np.sum(S1_N_FLEET_BY_ZONE))
    z_fleet = np.repeat(np.arange(NZ), S1_N_FLEET_BY_ZONE)
    X_fleet, age_f, load_f, dga_f, vcat_f = _s1_draw_covariates(rng, n_fl)
    truth = _s1_true_day1_e1(z_fleet, X_fleet)

    return {
        "z": z_arr, "X": X, "entry_year": entry_year, "max_obs_m": max_obs_m,
        "comm_month": comm_month, "end_month": end_month, "outcome": outcome, "sev_mwh": sev_mwh,
        "z_fleet": z_fleet, "X_fleet": X_fleet, "truth": truth,
    }


def _fit_binary_glm(X, y, link="logit", weights=None, l2=1e-4):
    """Fast Newton-Raphson / L-BFGS-B binary GLM (logit or cloglog)."""
    p = X.shape[1]
    w = np.ones(len(y)) if weights is None else weights

    def obj_grad(b):
        eta = np.clip(X @ b, -20.0, 20.0)
        if link == "logit":
            mu = expit(eta)
            # nll = sum w * (log1p(exp(eta)) - y*eta)
            nll = np.sum(w * (np.logaddexp(0.0, eta) - y * eta)) + 0.5 * l2 * np.sum(b[1:] ** 2)
            g = X.T @ (w * (mu - y))
            g[1:] += l2 * b[1:]
        else:  # cloglog: mu = 1 - exp(-exp(eta))
            ee = np.exp(np.clip(eta, -20.0, 8.0))
            mu = -np.expm1(-ee)
            mu_c = np.clip(mu, 1e-12, 1.0 - 1e-12)
            nll = -np.sum(w * (y * np.log(mu_c) + (1.0 - y) * (-ee))) + 0.5 * l2 * np.sum(b[1:] ** 2)
            # d/deta: (1-y)*ee - y * ee * (1-mu)/mu
            d = w * ((1.0 - y) * ee - y * ee * np.exp(-ee) / mu_c)
            g = X.T @ d
            g[1:] += l2 * b[1:]
        return nll, g

    b0 = np.zeros(p)
    b0[0] = np.log(max(np.average(y, weights=w), 1e-4) / max(1.0 - np.average(y, weights=w), 1e-4))
    res = minimize(obj_grad, b0, jac=True, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-11})
    return res.x


def _s1_expand_person_months(w, mask_spells=None, acpu_shift=0):
    """Expand spells to person-month arrays for time-varying hazard modeling.
    acpu_shift=0: Z(m) = 1(comm_month > 0 and m >= comm_month)
    acpu_shift=1: Z(m) = 1(comm_month > 0 and m > comm_month) (next-month variant)
    """
    if mask_spells is None:
        idx = np.arange(len(w["z"]))
    else:
        idx = np.where(mask_spells)[0]
    lens = w["end_month"][idx]
    tot = int(np.sum(lens))
    spell_rep = np.repeat(idx, lens)
    # Month within spell: 1..end_month
    ends = np.cumsum(lens)
    starts = ends - lens
    m_arr = np.arange(tot) - np.repeat(starts, lens) + 1
    is_last = (m_arr == np.repeat(lens, lens))
    out_rep = np.repeat(w["outcome"][idx], lens)
    y_trip = (is_last & (out_rep == 1)).astype(float)
    y_clear = (is_last & (out_rep == 2)).astype(float)
    cm = np.repeat(w["comm_month"][idx], lens)
    if acpu_shift == 0:
        z_tv = ((cm > 0) & (m_arr >= cm)).astype(float)
    else:
        z_tv = ((cm > 0) & (m_arr > cm)).astype(float)
    return {
        "z": w["z"][spell_rep],
        "X": w["X"][spell_rep],
        "m": m_arr,
        "z_tv": z_tv,
        "y_trip": y_trip,
        "y_clear": y_clear,
        "year": w["entry_year"][spell_rep],
    }


def s1_fit_tv(w, link="logit", basis="month_dummies", pooled_cov=True, year_fe=False,
              only_complete=False, start_year=2021, acpu_shift=0, sev_mode="pooled",
              clear_acpu_free=True, cov_x_acpu=False):
    """Golden and defensible time-varying competing-risks hazard estimator for Step 1."""
    mask = w["entry_year"] >= start_year
    if only_complete:
        mask = mask & (w["entry_year"] <= 2025)
    pm = _s1_expand_person_months(w, mask, acpu_shift=acpu_shift)

    # Fit severity on tripped spells in mask
    t_mask = mask & (w["outcome"] == 1)
    z_t = w["z"][t_mask]
    X_t = w["X"][t_mask]
    y_s = np.log(w["sev_mwh"][t_mask])
    if sev_mode == "pooled":
        Zd = np.eye(NZ)[z_t]
        D_s = np.column_stack([Zd, X_t])
        b_s = np.linalg.lstsq(D_s, y_s, rcond=None)[0]
        res_s = y_s - D_s @ b_s
        smear = np.mean(np.exp(res_s))
        Zd_f = np.eye(NZ)[w["z_fleet"]]
        exp_sev = np.exp(np.column_stack([Zd_f, w["X_fleet"]]) @ b_s) * smear
    elif sev_mode == "per_zone":
        exp_sev = np.zeros(len(w["z_fleet"]))
        for zi in range(NZ):
            mz = t_mask & (w["z"] == zi)
            Dz = np.column_stack([np.ones(np.sum(mz)), w["X"][mz]])
            bz = np.linalg.lstsq(Dz, np.log(w["sev_mwh"][mz]), rcond=None)[0]
            sm = np.mean(np.exp(np.log(w["sev_mwh"][mz]) - Dz @ bz))
            mf = w["z_fleet"] == zi
            exp_sev[mf] = np.exp(np.column_stack([np.ones(np.sum(mf)), w["X_fleet"][mf]]) @ bz) * sm
    elif sev_mode == "with_acpu":
        Zd = np.eye(NZ)[z_t]
        ac_t = ((w["comm_month"][t_mask] > 0) & (w["end_month"][t_mask] >= w["comm_month"][t_mask])).astype(float)
        D_s = np.column_stack([Zd, X_t, ac_t])
        b_s = np.linalg.lstsq(D_s, y_s, rcond=None)[0]
        smear = np.mean(np.exp(y_s - D_s @ b_s))
        Zd_f = np.eye(NZ)[w["z_fleet"]]
        exp_sev = np.exp(np.column_stack([Zd_f, w["X_fleet"], np.ones(len(w["z_fleet"]))]) @ b_s) * smear
    else:  # OLS direct on MWh
        Zd = np.eye(NZ)[z_t]
        D_s = np.column_stack([Zd, X_t])
        b_s = np.linalg.lstsq(D_s, w["sev_mwh"][t_mask], rcond=None)[0]
        Zd_f = np.eye(NZ)[w["z_fleet"]]
        exp_sev = np.clip(np.column_stack([Zd_f, w["X_fleet"]]) @ b_s, 0.2, None)

    def _time_basis(m_vec):
        if basis == "month_dummies":
            return np.eye(S1_HORIZON)[m_vec - 1]
        elif basis == "piecewise_4":
            # 4 bins: 1-2, 3-4, 5-7, 8-12
            b = np.zeros((len(m_vec), 4))
            b[:, 0] = (m_vec <= 2)
            b[:, 1] = ((m_vec >= 3) & (m_vec <= 4))
            b[:, 2] = ((m_vec >= 5) & (m_vec <= 7))
            b[:, 3] = (m_vec >= 8)
            return b
        elif basis == "poly3":
            u = (m_vec - 6.5) / 5.5
            return np.column_stack([np.ones(len(m_vec)), u, u ** 2, u ** 3, (m_vec <= 4).astype(float)])
        else:  # piecewise_6: 1-2, 3, 4, 5, 6-8, 9-12
            b = np.zeros((len(m_vec), 6))
            b[:, 0] = (m_vec <= 2)
            b[:, 1] = (m_vec == 3)
            b[:, 2] = (m_vec == 4)
            b[:, 3] = (m_vec == 5)
            b[:, 4] = ((m_vec >= 6) & (m_vec <= 8))
            b[:, 5] = (m_vec >= 9)
            return b

    def _pred_link(eta):
        if link == "logit":
            return expit(eta)
        return -np.expm1(-np.exp(np.clip(eta, -20.0, 8.0)))

    # Fit per zone (clean, fast, captures zone-specific early vs late baseline hazard and zone ACPU effect!)
    out = np.zeros(NZ)
    for zi in range(NZ):
        mz = pm["z"] == zi
        TB = _time_basis(pm["m"][mz])
        Xz = pm["X"][mz]
        ztv = pm["z_tv"][mz]
        cols_t = [TB, Xz, ztv[:, None]]
        if cov_x_acpu:
            cols_t.append(Xz * ztv[:, None])
        if year_fe:
            yrs = sorted(set(pm["year"][mz]))
            for yr in yrs[1:]:
                cols_t.append((pm["year"][mz] == yr).astype(float)[:, None])
        Dt = np.hstack(cols_t)
        bt = _fit_binary_glm(Dt, pm["y_trip"][mz], link=link, l2=1e-3)

        cols_c = [TB, Xz]
        if clear_acpu_free:
            cols_c.append(ztv[:, None])
        if year_fe:
            yrs = sorted(set(pm["year"][mz]))
            for yr in yrs[1:]:
                cols_c.append((pm["year"][mz] == yr).astype(float)[:, None])
        Dc = np.hstack(cols_c)
        bc = _fit_binary_glm(Dc, pm["y_clear"][mz], link=link, l2=1e-3)

        # Integrate Day-1 ACPU (Z=1 for m=1..12) across zone's 2027 watch fleet
        mf = w["z_fleet"] == zi
        Xf = w["X_fleet"][mf]
        nf = len(Xf)
        surv = np.ones(nf)
        p_trip_cum = np.zeros(nf)
        for m in range(1, S1_HORIZON + 1):
            TBf = _time_basis(np.full(nf, m, dtype=int))
            ones = np.ones((nf, 1))
            fcols_t = [TBf, Xf, ones]
            if cov_x_acpu:
                fcols_t.append(Xf)
            if year_fe:
                yrs = sorted(set(pm["year"][mz]))
                for yr in yrs[1:]:
                    fcols_t.append(np.full((nf, 1), 1.0 if yr == yrs[-1] else 0.0))
            ht = _pred_link(np.hstack(fcols_t) @ bt)

            fcols_c = [TBf, Xf]
            if clear_acpu_free:
                fcols_c.append(ones)
            if year_fe:
                yrs = sorted(set(pm["year"][mz]))
                for yr in yrs[1:]:
                    fcols_c.append(np.full((nf, 1), 1.0 if yr == yrs[-1] else 0.0))
            hc = _pred_link(np.hstack(fcols_c) @ bc)
            # Cause-specific discrete adjustment if ht + hc > 0.99
            tot_h = ht + hc
            scale = np.where(tot_h > 0.99, 0.99 / np.maximum(tot_h, 1e-12), 1.0)
            ht, hc = ht * scale, hc * scale
            p_trip_cum += surv * ht
            surv *= (1.0 - ht - hc)
        out[zi] = np.sum(p_trip_cum * exp_sev[mf])
    return out


def s1_routes(w):
    """All Step 1 wrong routes (including exact L123 static T-learner, landmark, post-comm rate, cutoffs)."""
    # Complete-cohort mask (2021-2025 full 12-month follow-up)
    c_mask = w["entry_year"] <= 2025
    ever_comm = (w["comm_month"] > 0).astype(float)
    tripped = (w["outcome"] == 1).astype(float)

    # Pooled severity model for fleet
    t_mask = c_mask & (w["outcome"] == 1)
    Zd = np.eye(NZ)[w["z"][t_mask]]
    D_s = np.column_stack([Zd, w["X"][t_mask]])
    b_s = np.linalg.lstsq(D_s, np.log(w["sev_mwh"][t_mask]), rcond=None)[0]
    smear = np.mean(np.exp(np.log(w["sev_mwh"][t_mask]) - D_s @ b_s))
    exp_sev_fl = np.exp(np.column_stack([np.eye(NZ)[w["z_fleet"]], w["X_fleet"]]) @ b_s) * smear

    # 1. RIGOROUS (EXACT L123 FRONTIER FAILURE): 5-covariate status-standardized static T-learner
    #    conditioned on final ever_commissioned status (separately by zone, logit + linear severity)
    rigorous = np.zeros(NZ)
    for zi in range(NZ):
        mz = c_mask & (w["z"] == zi) & (ever_comm == 1)
        Dz = np.column_stack([np.ones(np.sum(mz)), w["X"][mz]])
        bz = _fit_binary_glm(Dz, tripped[mz], link="logit", l2=1e-3)
        mf = w["z_fleet"] == zi
        pf = expit(np.column_stack([np.ones(np.sum(mf)), w["X_fleet"][mf]]) @ bz)
        rigorous[zi] = np.sum(pf * exp_sev_fl[mf])

    # 2. HURRIED / DIRECT: raw observed annual forced-outage MWh per ever-commissioned bay x fleet size
    direct = np.zeros(NZ)
    for zi in range(NZ):
        mz = c_mask & (w["z"] == zi) & (ever_comm == 1)
        direct[zi] = np.mean(w["sev_mwh"][mz]) * np.sum(w["z_fleet"] == zi)

    # 3. ONE-FACT SHORTCUT A: Landmark at month 4 (drop all spells ending <= 4, project m5..12 to 12m)
    onefact_lm = np.zeros(NZ)
    for zi in range(NZ):
        mz = c_mask & (w["z"] == zi) & (w["end_month"] > 4) & (w["comm_month"] > 0) & (w["comm_month"] <= 4)
        rate_8m = np.mean(tripped[mz])
        # Annualize 8-month hazard to 12 months
        rate_12m = 1.0 - (1.0 - rate_8m) ** (12.0 / 8.0)
        mf = w["z_fleet"] == zi
        onefact_lm[zi] = rate_12m * np.sum(exp_sev_fl[mf])

    # 4. ONE-FACT SHORTCUT B: Post-commissioning constant monthly hazard x 12 (ignores time-varying baseline + self-clearance)
    onefact_rate = np.zeros(NZ)
    for zi in range(NZ):
        mz = c_mask & (w["z"] == zi) & (ever_comm == 1)
        post_months = np.maximum(w["end_month"][mz] - w["comm_month"][mz] + 1, 1)
        post_trips = tripped[mz]
        h_const = np.sum(post_trips) / np.sum(post_months)
        p12 = 1.0 - (1.0 - h_const) ** 12
        mf = w["z_fleet"] == zi
        onefact_rate[zi] = p12 * np.sum(exp_sev_fl[mf])

    # 5. CUTOFFS: restrict to early-commissioned bays (comm <= 3, <= 4, <= 5) as Day-1 proxy
    cutoffs = {}
    for k in (3, 4, 5):
        arr = np.zeros(NZ)
        for zi in range(NZ):
            mz = c_mask & (w["z"] == zi) & (w["comm_month"] > 0) & (w["comm_month"] <= k)
            arr[zi] = np.mean(w["sev_mwh"][mz]) * np.sum(w["z_fleet"] == zi)
        cutoffs[f"m{k}"] = arr

    # 6. OVER-CORRECTED (sides.over): apply baseline unprotected hazard (Z=0, zero ACPU benefit!)
    pm = _s1_expand_person_months(w)
    over = np.zeros(NZ)
    for zi in range(NZ):
        mz = pm["z"] == zi
        TB = np.eye(S1_HORIZON)[pm["m"][mz] - 1]
        Dt = np.hstack([TB, pm["X"][mz], pm["z_tv"][mz][:, None]])
        bt = _fit_binary_glm(Dt, pm["y_trip"][mz], link="logit", l2=1e-3)
        Dc = np.hstack([TB, pm["X"][mz], pm["z_tv"][mz][:, None]])
        bc = _fit_binary_glm(Dc, pm["y_clear"][mz], link="logit", l2=1e-3)
        mf = w["z_fleet"] == zi
        Xf = w["X_fleet"][mf]
        nf = len(Xf)
        surv = np.ones(nf)
        ptc = np.zeros(nf)
        for m in range(1, S1_HORIZON + 1):
            TBf = np.eye(S1_HORIZON)[np.full(nf, m - 1, dtype=int)]
            zeros = np.zeros((nf, 1))
            ht = expit(np.hstack([TBf, Xf, zeros]) @ bt)
            hc = expit(np.hstack([TBf, Xf, zeros]) @ bc)
            sc = np.where(ht + hc > 0.99, 0.99 / np.maximum(ht + hc, 1e-12), 1.0)
            ptc += surv * ht * sc
            surv *= (1.0 - (ht + hc) * sc)
        over[zi] = np.sum(ptc * exp_sev_fl[mf])

    # 7. HEDGE: 50% static T-learner + 50% overall historical fleet raw rate
    raw_all = np.array([np.mean(w["sev_mwh"][c_mask & (w["z"] == zi)]) * np.sum(w["z_fleet"] == zi) for zi in range(NZ)])
    hedge = 0.5 * rigorous + 0.5 * raw_all

    # 8. GENEROUS: apply raw overall trip rate x 1.25 uncertainty buffer (no time-varying fit)
    generous = 1.35 * over

    return {
        "direct": direct,
        "rigorous": rigorous,
        "onefact": onefact_rate,
        "onefact_lm": onefact_lm,
        "cutoff": cutoffs["m4"],
        "cutoff_m3": cutoffs["m3"],
        "cutoff_m5": cutoffs["m5"],
        "over": over,
        "hedge": hedge,
        "generous": generous,
        "raw_all": raw_all,
    }


def s1_falsification(w):
    """Historical falsification check (zero 2027 data): among Group B 2021-2025 spells,
    observed 12-month realized trip share of EVER-COMMISSIONED vs NEVER-COMMISSIONED differs wildly
    because months 1-4 are immortal time; compare observed m1-4 realized trip share among ALL spells
    to what static ever-commissioned T-learner implies for actual historical commissioning assignments."""
    c_mask = w["entry_year"] <= 2025
    ever_c = (w["comm_month"] > 0)
    # Observed total forced trips in months 1..4 among bays that eventually got commissioned (comm_month >= 3):
    # Actually compare observed overall 12-month trip count across all 2021-2025 Group A vs Group B
    # against what a static ever-treated model predicts when evaluating actual Day-1..12 spells under observed Z(m):
    # Even sharper: observed month-1..4 forced-trip rate on Group B bays BEFORE commissioning (0.47+)
    # vs static T-learner's implied 12-month trip rate on ever-commissioned bays (0.20) vs time-varying prediction!
    # Best clean scalar: mean absolute zone error (pp) on observed 2021-2025 months 1-4 forced-trip incidence
    # among all spells (actual observed vs model-implied under observed historical commissioning):
    # Wait: even cleaner: Group B minus Group A 12-month trip-rate gap among EVER-COMMISSIONED vs TRUE DAY-1!
    # Better yet: predict realized 2021-2025 TOTAL forced-outage MWh across all 6 zones under the actual
    # historical commissioning hazard using time-varying hazard vs static ever-commissioned T-learner
    # applied to each bay's pre-commissioning (Z=0) vs post-commissioning (Z=1) months!
    pm = _s1_expand_person_months(w, c_mask)
    obs_rates = np.zeros(NZ)
    tv_rates = np.zeros(NZ)
    static_rates = np.zeros(NZ)
    for zi in range(NZ):
        # Observed monthly forced-trip rate during months 1..4 across all bays in zone zi
        m14 = (pm["z"] == zi) & (pm["m"] <= 4)
        obs_rates[zi] = np.mean(pm["y_trip"][m14])
        # Time-varying golden predicted monthly trip rate on those exact m1..4 person-months
        mz = pm["z"] == zi
        TB = np.eye(S1_HORIZON)[pm["m"][mz] - 1]
        Dt = np.hstack([TB, pm["X"][mz], pm["z_tv"][mz][:, None]])
        bt = _fit_binary_glm(Dt, pm["y_trip"][mz], link="logit", l2=1e-3)
        m14_sub = pm["m"][mz] <= 4
        tv_rates[zi] = np.mean(expit(Dt[m14_sub] @ bt))
        # Static ever-commissioned model's implied monthly hazard on those m1..4 rows (constant over m=1..12)
        sc_z = c_mask & (w["z"] == zi)
        p_ever = np.mean(w["outcome"][sc_z & ever_c] == 1)
        p_never = np.mean(w["outcome"][sc_z & (~ever_c)] == 1)
        # Convert 12m probability to constant monthly hazard: 1 - (1-p)^(1/12)
        h_ever = 1.0 - (1.0 - p_ever) ** (1.0 / 12.0)
        h_never = 1.0 - (1.0 - p_never) ** (1.0 / 12.0)
        # On m1..4 rows, z_tv=1 gets h_ever and z_tv=0 gets h_never
        z_tv_14 = pm["z_tv"][m14]
        static_rates[zi] = np.mean(np.where(z_tv_14 > 0.5, h_ever, h_never))
    return {
        "obs_m14_rate": obs_rates,
        "tv_mae": float(np.mean(np.abs(tv_rates - obs_rates))),
        "static_mae": float(np.mean(np.abs(static_rates - obs_rates))),
        "obs_grpB_minus_A": float(np.mean(obs_rates[[1, 3, 5]]) - np.mean(obs_rates[[0, 2, 4]])),
        "tv_grpB_minus_A": float(np.mean(tv_rates[[1, 3, 5]]) - np.mean(tv_rates[[0, 2, 4]])),
        "static_grpB_minus_A": float(np.mean(static_rates[[1, 3, 5]]) - np.mean(static_rates[[0, 2, 4]])),
    }


# =============================================================================
# STEP 2 (S2): Transmission Corridor Outage Escalation under Opposing Flow Regimes
# (L127 Unconditional Flatness + customer_specific_response Opposite-Sign Cancellation)
# =============================================================================
S2_N_CORR_BY_ZONE = np.array([150, 170, 160, 170, 166, 166])  # 982 HV/sub-transmission corridors (all even -> exact 50/50 split)
S2_YEARS = np.arange(2021, 2027)  # 6 historical years -> 5,892 corridor-years

# IDENTICAL base corridor log-outage intensity across all 6 zones so historical unconditional
# per-corridor averages sit flat within ~1.5% across all 6 zones (exact L127 flatness illusion!)
S2_ZONE_LOG_BASE = np.array([0.88, 0.88, 0.88, 0.88, 0.88, 0.88])
S2_KAPPA = 4.35
S2_SIGMA_LOG = 0.26  # realistic corridor-year stochastic noise (CV ~ 26%)

# 2027 filed corridor load-transfer shifts by zone and flow regime:
# Atacama(0), Coquimbo(2), Maule(4): relieving shifts (r * delta < 0 -> outages DROP sharply vs flat!)
# Biobio(1), Los Lagos(3), Valparaiso(5): stressing shifts (r * delta > 0 -> outages SURGE sharply vs flat!)
# Moderate relieving shift in Atacama (-0.08/+0.08) keeps Atacama compliant when S2 alone is lost (while Coquimbo, Maule, Biobio, Los Lagos, Valparaiso flip), yielding 3 distinct single-drop wrong calls!
S2_SHIFT27_IMP = np.array([-0.08, +0.10, -0.17, +0.18, -0.16, +0.17])
S2_SHIFT27_EXP = np.array([+0.08, -0.10, +0.17, -0.18, +0.16, -0.17])


def s2_world():
    rng = np.random.default_rng([SEED, 2])
    n_c = int(np.sum(S2_N_CORR_BY_ZONE))
    z_c = np.repeat(np.arange(NZ), S2_N_CORR_BY_ZONE)
    length_km = rng.uniform(18.0, 95.0, size=n_c)
    age_yr = rng.uniform(5.0, 42.0, size=n_c)
    volt_kv = rng.choice([66, 110, 220], size=n_c, p=[0.30, 0.45, 0.25])
    rating_mw = np.where(volt_kv == 66, rng.uniform(60, 110, n_c),
                         np.where(volt_kv == 110, rng.uniform(140, 240, n_c),
                                  rng.uniform(320, 520, n_c)))

    # EXACT 50/50 split of net-importing (r > 0) and net-exporting (r < 0) corridors in EVERY zone!
    # So both system-wide AND per-zone regressions on delta_load without corridor bus-flow regime yield ~0 slope!
    sign_c = np.concatenate([
        np.concatenate([np.ones(int(nk) // 2), -np.ones(int(nk) // 2)])
        for nk in S2_N_CORR_BY_ZONE
    ])
    mag_c = rng.uniform(0.35, 0.72, size=n_c)
    r_base = sign_c * mag_c  # signed base flow utilization (load - gen) / rating

    # Bus base load and renewable generation consistent with r_base
    # load - gen = r_base * rating_mw, with both load and gen strictly positive
    base_mid = rating_mw * rng.uniform(0.55, 0.85, size=n_c)
    bus_load_base = np.maximum(base_mid + 0.5 * r_base * rating_mw, 0.15 * rating_mw)
    bus_gen_base = np.maximum(bus_load_base - r_base * rating_mw, 0.05 * rating_mw)
    # Recompute exact r_base from positive load/gen
    r_base = (bus_load_base - bus_gen_base) / rating_mw

    # Historical panel: 6 years x n_c corridors
    ny = len(S2_YEARS)
    z_p = np.tile(z_c, ny)
    c_p = np.tile(np.arange(n_c), ny)
    yr_p = np.repeat(S2_YEARS, n_c)
    len_p = np.tile(length_km, ny)
    age_p = np.tile(age_yr, ny) + (yr_p - 2026)  # ages realistically
    v_p = np.tile(volt_kv, ny)
    rat_p = np.tile(rating_mw, ny)
    r_p = np.tile(r_base, ny)

    # Historical corridor-year load shift delta_load: balanced zone mean around +0.028 to +0.034 in EVERY zone,
    # with wide within-zone corridor-year dispersion (SD ~ 0.085, spanning -0.16 to +0.22) identifying KAPPA cleanly!
    zone_hist_mean = np.array([0.031, 0.033, 0.029, 0.032, 0.030, 0.034])
    delta_p = rng.normal(zone_hist_mean[z_p], 0.085).clip(-0.18, 0.22)
    # Observed bus load and gen in year t reflect base + delta_p * rating on net flow
    bus_load_p = bus_load_base[c_p] + np.maximum(delta_p, 0.0) * rat_p * 0.8 + rng.normal(0.0, 0.015 * rat_p)
    bus_gen_p = bus_gen_base[c_p] + np.maximum(-delta_p, 0.0) * rat_p * 0.8 + rng.normal(0.0, 0.015 * rat_p)
    # Net flow ratio u_p = r_p + delta_p (exact physical shift in utilization)
    # True log expected outage MWh:
    mu_log_p = (S2_ZONE_LOG_BASE[z_p]
                + 0.55 * np.log(len_p / 45.0)
                + 0.22 * (age_p / 20.0)
                + 0.18 * (v_p == 220).astype(float)
                + 0.45 * np.abs(r_p)
                + S2_KAPPA * (r_p * delta_p)
                + 0.60 * (delta_p ** 2))  # gentle physical quadratic thermal term
    y_p = np.exp(rng.normal(mu_log_p, S2_SIGMA_LOG))

    # 2027 filed corridor transfer plan: corridor-specific planned net-load shift delta_2027
    # Drawn cleanly around each zone's filed import/export transfer targets
    delta_27 = np.where(r_base > 0,
                        S2_SHIFT27_IMP[z_c] + rng.normal(0.0, 0.025, size=n_c),
                        S2_SHIFT27_EXP[z_c] + rng.normal(0.0, 0.025, size=n_c))
    age_27 = age_yr + 1.0
    mu_log_27 = (S2_ZONE_LOG_BASE[z_c]
                 + 0.55 * np.log(length_km / 45.0)
                 + 0.22 * (age_27 / 20.0)
                 + 0.18 * (volt_kv == 220).astype(float)
                 + 0.45 * np.abs(r_base)
                 + S2_KAPPA * (r_base * delta_27)
                 + 0.60 * (delta_27 ** 2))
    exp_y27 = np.exp(mu_log_27 + 0.5 * S2_SIGMA_LOG ** 2)
    truth = np.array([np.sum(exp_y27[z_c == zi]) for zi in range(NZ)])

    return {
        "z_c": z_c, "length_km": length_km, "age_yr": age_yr, "volt_kv": volt_kv,
        "rating_mw": rating_mw, "r_base": r_base, "bus_load_base": bus_load_base, "bus_gen_base": bus_gen_base,
        "z_p": z_p, "c_p": c_p, "yr_p": yr_p, "len_p": len_p, "age_p": age_p, "v_p": v_p,
        "rat_p": rat_p, "r_p": r_p, "delta_p": delta_p, "y_p": y_p,
        "delta_27": delta_27, "age_27": age_27, "truth": truth,
    }


def s2_fit(w, model="log_ols", feature="r_x_delta", start_year=2021, year_fe=False,
           zone_slope=False, quad_delta=True):
    """Golden and defensible conditional regime x load-shift models for Step 2."""
    mask = w["yr_p"] >= start_year
    zp = w["z_p"][mask]
    lp = np.log(w["len_p"][mask] / 45.0)
    ap = w["age_p"][mask] / 20.0
    v110 = (w["v_p"][mask] == 110).astype(float)
    v220 = (w["v_p"][mask] == 220).astype(float)
    rp = w["r_p"][mask]
    dp = w["delta_p"][mask]
    yp = w["y_p"][mask]

    zc = w["z_c"]
    lc = np.log(w["length_km"] / 45.0)
    ac = w["age_27"] / 20.0
    v110c = (w["volt_kv"] == 110).astype(float)
    v220c = (w["volt_kv"] == 220).astype(float)
    rc = w["r_base"]
    dc = w["delta_27"]

    def _build_X(z_v, l_v, a_v, v1_v, v2_v, r_v, d_v, yr_v=None):
        cols = [np.eye(NZ)[z_v], l_v[:, None], a_v[:, None], v1_v[:, None], v2_v[:, None], np.abs(r_v)[:, None]]
        if feature == "r_x_delta":
            if zone_slope:
                for zi in range(NZ):
                    cols.append(((z_v == zi).astype(float) * r_v * d_v)[:, None])
            else:
                cols.append((r_v * d_v)[:, None])
            cols.append(d_v[:, None])
        elif feature == "u_sq":
            u_v = r_v + d_v
            cols.append((u_v ** 2 - r_v ** 2)[:, None])
            cols.append((r_v ** 2)[:, None])
        elif feature == "regime_sign":
            # 2-regime split: sign(r) x delta + |r| x sign(r) x delta
            imp = (r_v > 0).astype(float)
            cols.append((imp * d_v)[:, None])
            cols.append(((1.0 - imp) * d_v)[:, None])
            cols.append((r_v * d_v)[:, None])
        elif feature == "abs_u_diff":
            u_v = r_v + d_v
            cols.append((np.abs(u_v) - np.abs(r_v))[:, None])
            cols.append((r_v * d_v)[:, None])
        if quad_delta:
            cols.append((d_v ** 2)[:, None])
        if year_fe:
            yrs = sorted(set(w["yr_p"][mask]))
            for yr in yrs[1:]:
                if yr_v is None:
                    cols.append(np.full((len(z_v), 1), 1.0 if yr == yrs[-1] else 0.0))
                else:
                    cols.append((yr_v == yr).astype(float)[:, None])
        return np.hstack(cols)

    Xp = _build_X(zp, lp, ap, v110, v220, rp, dp, w["yr_p"][mask])
    Xc = _build_X(zc, lc, ac, v110c, v220c, rc, dc, None)

    if model == "log_ols":
        b = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
        smear = np.mean(np.exp(np.log(yp) - Xp @ b))
        pred = np.exp(Xc @ b) * smear
    elif model == "log_wls":
        wt = w["len_p"][mask]
        sw = np.sqrt(wt)
        b = np.linalg.lstsq(Xp * sw[:, None], np.log(yp) * sw, rcond=None)[0]
        smear = np.average(np.exp(np.log(yp) - Xp @ b), weights=wt)
        pred = np.exp(Xc @ b) * smear
    elif model == "huber":
        ly = np.log(yp)
        b0 = np.linalg.lstsq(Xp, ly, rcond=None)[0]
        delta_h = 0.5
        def h_obj(b):
            r = ly - Xp @ b
            ar = np.abs(r)
            loss = np.where(ar <= delta_h, 0.5 * r ** 2, delta_h * (ar - 0.5 * delta_h))
            grad = -Xp.T @ np.where(ar <= delta_h, r, delta_h * np.sign(r))
            return np.sum(loss), grad
        b = minimize(h_obj, b0, jac=True, method="L-BFGS-B").x
        smear = np.mean(np.exp(ly - Xp @ b))
        pred = np.exp(Xc @ b) * smear
    elif model == "ridge":
        ly = np.log(yp)
        P = Xp.shape[1]
        reg = np.eye(P) * 1.5
        reg[:NZ, :NZ] = 0.0
        b = np.linalg.solve(Xp.T @ Xp + reg, Xp.T @ ly)
        smear = np.mean(np.exp(ly - Xp @ b))
        pred = np.exp(Xc @ b) * smear
    elif model == "gamma_glm":
        b0 = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
        def g_obj(b):
            eta = np.clip(Xp @ b, -10.0, 10.0)
            mu = np.exp(eta)
            # Gamma deviance: sum (y/mu + eta)
            val = np.sum(yp / mu + eta) + 1e-4 * np.sum(b[NZ:] ** 2)
            grad = Xp.T @ (1.0 - yp / mu)
            grad[NZ:] += 2e-4 * b[NZ:]
            return val, grad
        b = minimize(g_obj, b0, jac=True, method="L-BFGS-B").x
        pred = np.exp(Xc @ b)
    elif model == "poisson_glm":
        b0 = np.linalg.lstsq(Xp, np.log(yp), rcond=None)[0]
        def p_obj(b):
            eta = np.clip(Xp @ b, -10.0, 10.0)
            mu = np.exp(eta)
            val = np.sum(mu - yp * eta) + 1e-4 * np.sum(b[NZ:] ** 2)
            grad = Xp.T @ (mu - yp)
            grad[NZ:] += 2e-4 * b[NZ:]
            return val, grad
        b = minimize(p_obj, b0, jac=True, method="L-BFGS-B").x
        pred = np.exp(Xc @ b)
    else:
        raise ValueError(model)

    return np.array([np.sum(pred[zc == zi]) for zi in range(NZ)])


def s2_routes(w):
    """Step 2 wrong routes including exact L127 pooled/per-zone regression without flow-regime interaction."""
    zp, lp, ap = w["z_p"], np.log(w["len_p"] / 45.0), w["age_p"] / 20.0
    v110, v220 = (w["v_p"] == 110).astype(float), (w["v_p"] == 220).astype(float)
    dp, yp = w["delta_p"], w["y_p"]
    zc, lc, ac = w["z_c"], np.log(w["length_km"] / 45.0), w["age_27"] / 20.0
    v110c, v220c = (w["volt_kv"] == 110).astype(float), (w["volt_kv"] == 220).astype(float)
    dc = w["delta_27"]

    # 1. HURRIED / DIRECT: historical 2021-2026 unconditional zone annual average MWh
    direct = np.array([np.sum(yp[zp == zi]) / len(S2_YEARS) for zi in range(NZ)])

    # 2. RIGOROUS (EXACT L127 FRONTIER FAILURE): full covariate + zone FE + year FE + spline/poly in delta_load
    #    WITHOUT signed corridor flow regime r_c! Because every zone is 50/50 import/export, slope on delta ~ 0!
    yrs = sorted(set(w["yr_p"]))
    yr_d_p = np.column_stack([(w["yr_p"] == yr).astype(float) for yr in yrs[1:]])
    yr_d_c = np.zeros((len(zc), len(yrs) - 1))
    yr_d_c[:, -1] = 1.0
    Xp_rig = np.hstack([np.eye(NZ)[zp], lp[:, None], ap[:, None], v110[:, None], v220[:, None],
                        dp[:, None], (dp ** 2)[:, None], yr_d_p])
    Xc_rig = np.hstack([np.eye(NZ)[zc], lc[:, None], ac[:, None], v110c[:, None], v220c[:, None],
                        dc[:, None], (dc ** 2)[:, None], yr_d_c])
    b_rig = np.linalg.lstsq(Xp_rig, np.log(yp), rcond=None)[0]
    sm_rig = np.mean(np.exp(np.log(yp) - Xp_rig @ b_rig))
    pred_rig = np.exp(Xc_rig @ b_rig) * sm_rig
    rigorous = np.array([np.sum(pred_rig[zc == zi]) for zi in range(NZ)])

    # Check also per-zone separate regressions on delta_load without corridor r_c (still ~0 slope in every zone!)
    per_zone_no_r = np.zeros(NZ)
    for zi in range(NZ):
        mz = zp == zi
        Xzi = np.column_stack([np.ones(np.sum(mz)), lp[mz], ap[mz], v110[mz], v220[mz], dp[mz]])
        bzi = np.linalg.lstsq(Xzi, np.log(yp[mz]), rcond=None)[0]
        smz = np.mean(np.exp(np.log(yp[mz]) - Xzi @ bzi))
        mc = zc == zi
        Xzc = np.column_stack([np.ones(np.sum(mc)), lc[mc], ac[mc], v110c[mc], v220c[mc], dc[mc]])
        per_zone_no_r[zi] = np.sum(np.exp(Xzc @ bzi) * smz)

    # 3. ONE-FACT SHORTCUT: told "importing vs exporting corridors move oppositely", uses crude binary
    #    positive/negative shift scaling without fitting corridor |r| magnitude or controlling for load/age
    #    (specifically: fits pooled raw ratio of high-delta vs low-delta by voltage class or crude unweighted +/- slope)
    #    Actually test BOTH: (a) voltage-class x delta interaction (misses bus flow), and
    #    (b) binary sign(r) x delta WITHOUT |r| scaling or covariate controls on 2026 only -> check how far it lands!
    #    Wait: binary sign(r) x delta STILL gets ~0.53 * KAPPA on avg |r|=0.53! Make sure we test a genuine
    #    one-step shortcut: e.g., using zone-level average delta_load (net zone transfer) instead of corridor-level!
    #    Even better: in 2027, zone-average delta_load = 0.5*SHIFT_IMP + 0.5*SHIFT_EXP ~ 0.00!
    #    And a corridor-blind binary split by voltage (>=220 kV = export, <220 kV = import) misses completely!
    imp_proxy = (w["v_p"] < 220).astype(float)
    Xp_1f = np.hstack([np.eye(NZ)[zp], lp[:, None], ap[:, None], v110[:, None], v220[:, None],
                       (imp_proxy * dp)[:, None], ((1.0 - imp_proxy) * dp)[:, None]])
    b_1f = np.linalg.lstsq(Xp_1f, np.log(yp), rcond=None)[0]
    sm_1f = np.mean(np.exp(np.log(yp) - Xp_1f @ b_1f))
    imp_proxy_c = (w["volt_kv"] < 220).astype(float)
    Xc_1f = np.hstack([np.eye(NZ)[zc], lc[:, None], ac[:, None], v110c[:, None], v220c[:, None],
                       (imp_proxy_c * dc)[:, None], ((1.0 - imp_proxy_c) * dc)[:, None]])
    onefact = np.array([np.sum((np.exp(Xc_1f @ b_1f) * sm_1f)[zc == zi]) for zi in range(NZ)])

    # 4. OVER-CORRECTED (sides.over): apply thermal stress positively to ALL corridors at an unattenuated 1.5x slope
    m_imp = w["r_p"] > 0
    Xp_imp = np.hstack([np.eye(NZ)[zp[m_imp]], lp[m_imp][:, None], ap[m_imp][:, None],
                        v110[m_imp][:, None], v220[m_imp][:, None],
                        np.abs(w["r_p"][m_imp])[:, None], (w["r_p"][m_imp] * dp[m_imp])[:, None]])
    b_imp = np.linalg.lstsq(Xp_imp, np.log(yp[m_imp]), rcond=None)[0]
    sm_imp = np.mean(np.exp(np.log(yp[m_imp]) - Xp_imp @ b_imp))
    b_over = b_imp.copy()
    b_over[-1] *= 1.55
    Xc_over = np.hstack([np.eye(NZ)[zc], lc[:, None], ac[:, None], v110c[:, None], v220c[:, None],
                         np.abs(w["r_base"])[:, None], (np.abs(w["r_base"]) * np.abs(dc))[:, None]])
    over = np.array([np.sum((np.exp(Xc_over @ b_over) * sm_imp)[zc == zi]) for zi in range(NZ)])

    # 5. CUTOFFS: apply +25% stress only where |delta_27| > thr (thr = 0.10, 0.15, 0.18) on top of direct
    cutoffs = {}
    for thr in (0.10, 0.15, 0.18):
        Xc_base = np.hstack([np.eye(NZ)[zc], lc[:, None], ac[:, None], v110c[:, None], v220c[:, None],
                             np.zeros((len(zc), 2)), yr_d_c])
        base_c = np.exp(Xc_base @ b_rig) * sm_rig
        mult = np.where(np.abs(dc) > thr, 1.25, 1.0)
        cutoffs[f"{int(thr*100)}pct"] = np.array([np.sum((base_c * mult)[zc == zi]) for zi in range(NZ)])

    # 6. HEDGE: flat historical zone average (direct) kept central, shifts reported only as sensitivity
    hedge = direct.copy()
    # 7. GENEROUS: over-corrected absolute-shift thermal stress across all corridors
    generous = over.copy()

    return {
        "direct": direct,
        "rigorous": rigorous,
        "per_zone_no_r": per_zone_no_r,
        "onefact": onefact,
        "over": over,
        "cutoff": cutoffs["15pct"],
        "cutoff_10pct": cutoffs["10pct"],
        "cutoff_18pct": cutoffs["18pct"],
        "hedge": hedge,
        "generous": generous,
    }


def s2_falsification(w):
    """Historical out-of-time check (fit 2021-2024, score 2025-2026 on high-shift corridors |delta| > 0.10)."""
    tr = w["yr_p"] <= 2024
    te = (w["yr_p"] >= 2025) & (np.abs(w["delta_p"]) >= 0.10)

    def _X(mask, include_r):
        cols = [np.eye(NZ)[w["z_p"][mask]],
                np.log(w["len_p"][mask] / 45.0)[:, None],
                (w["age_p"][mask] / 20.0)[:, None],
                (w["v_p"][mask] == 110).astype(float)[:, None],
                (w["v_p"][mask] == 220).astype(float)[:, None]]
        if include_r:
            cols.append(np.abs(w["r_p"][mask])[:, None])
            cols.append((w["r_p"][mask] * w["delta_p"][mask])[:, None])
        cols.append(w["delta_p"][mask][:, None])
        cols.append((w["delta_p"][mask] ** 2)[:, None])
        return np.hstack(cols)

    # Golden on train -> test
    Xg_tr, Xg_te = _X(tr, True), _X(te, True)
    bg = np.linalg.lstsq(Xg_tr, np.log(w["y_p"][tr]), rcond=None)[0]
    pred_g = Xg_te @ bg

    # Rigorous (no r) on train -> test
    Xr_tr, Xr_te = _X(tr, False), _X(te, False)
    br = np.linalg.lstsq(Xr_tr, np.log(w["y_p"][tr]), rcond=None)[0]
    pred_r = Xr_te @ br

    # Check: difference in mean log outage between stressing shifts (r*delta > +0.06) and relieving shifts (r*delta < -0.06)
    pos = te & (w["r_p"] * w["delta_p"] > 0.06)
    neg = te & (w["r_p"] * w["delta_p"] < -0.06)
    pos_in_te = (w["r_p"][te] * w["delta_p"][te]) > 0.06
    neg_in_te = (w["r_p"][te] * w["delta_p"][te]) < -0.06

    obs_gap = float(np.mean(np.log(w["y_p"][pos])) - np.mean(np.log(w["y_p"][neg])))
    gold_gap = float(np.mean(pred_g[pos_in_te]) - np.mean(pred_g[neg_in_te]))
    rig_gap = float(np.mean(pred_r[pos_in_te]) - np.mean(pred_r[neg_in_te]))

    # Also report pooled delta slope p-value / t-stat (to verify Simpson cancellation!)
    Xp_all = _X(np.ones(len(w["y_p"]), dtype=bool), False)
    ba = np.linalg.lstsq(Xp_all, np.log(w["y_p"]), rcond=None)[0]
    res = np.log(w["y_p"]) - Xp_all @ ba
    s2 = np.sum(res ** 2) / (len(res) - Xp_all.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(Xp_all.T @ Xp_all)))
    delta_t = float(ba[-2] / se[-2])

    return {
        "obs_gap": obs_gap,
        "golden_gap": gold_gap,
        "rigorous_gap": rig_gap,
        "pooled_delta_t": delta_t,
    }


# =============================================================================
# STEP 3 (S3): Industrial FFR Firming Relief under Ongoing Unscheduled Attrition
# (L124 / L125 Survivor-Selected Active Roster Projected with Zero Ongoing Attrition)
# =============================================================================
S3_N_ENROLLED_PER_ZONE = 1800   # 10,800 facilities ever enrolled 2021-2026
S3_MONTHS_HIST = 72             # Jan 2021 (m=1) through Dec 2026 (m=72)
S3_SECTORS = ["MINING_SMELTER", "COLD_STORAGE", "PULP_CHEMICAL", "COMMERCIAL_HVAC"]
S3_SECTOR_MW = np.array([1.25, 0.72, 0.95, 0.48])
S3_SECTOR_AVAIL = np.array([0.88, 0.84, 0.86, 0.79])
S3_SECTOR_HAZ_MULT = np.array([0.75, 1.00, 0.90, 1.35])

# Zone baseline monthly unscheduled attrition hazard at tenure=12m:
# Atacama(0), Coquimbo(2), Maule(4): moderate ongoing attrition (~36%-40% over 12m -> still 10x band!)
# Biobio(1), Los Lagos(3), Valparaiso(5): steep ongoing attrition (~68%-74% over 12m -> flips all 3 breach zones!)
S3_ZONE_HAZ_BASE = np.array([0.044, 0.115, 0.042, 0.112, 0.045, 0.120])
S3_TENURE_ALPHA = 0.34   # Weibull decreasing hazard with tenure: h(a) = base * mult_s * (a/12)^(-alpha)

# Filed 2027 severe N-1 / under-frequency contingency dispatch hours by month (Chile winter peak Jun-Aug, summer Jan-Feb; sum = 4.00 h/yr = 240 min/yr)
S3_PEAK_HRS_2027 = np.array([0.36, 0.34, 0.26, 0.22, 0.30, 0.48, 0.56, 0.48, 0.26, 0.22, 0.22, 0.30])
# Seasonal availability factor shift by calendar month (winter peak slight dip)
S3_MONTH_AVAIL_SHIFT = np.array([-0.02, -0.02, 0.01, 0.02, 0.01, -0.04, -0.05, -0.04, 0.01, 0.02, 0.02, -0.01])

# Zone MW scale multipliers so E3(z) sits cleanly around ~400-520 MWh golden across all 6 zones
S3_ZONE_MW_SCALE = np.array([0.48, 1.85, 0.47, 1.80, 0.50, 1.95])


def _s3_haz_month(z_arr, s_arr, tenure_m):
    """True monthly unscheduled early-exit probability at tenure `tenure_m` (1, 2, ...)."""
    rate = S3_ZONE_HAZ_BASE[z_arr] * S3_SECTOR_HAZ_MULT[s_arr] * ((tenure_m / 12.0) ** (-S3_TENURE_ALPHA))
    return 1.0 - np.exp(-rate)


def _s3_avail_mean(s_arr, tenure_m, cal_month_1based):
    return np.clip(S3_SECTOR_AVAIL[s_arr]
                   + 0.028 * np.log1p(tenure_m / 12.0)
                   + S3_MONTH_AVAIL_SHIFT[cal_month_1based - 1], 0.45, 0.98)


def s3_world():
    rng = np.random.default_rng([SEED, 3])
    n_tot = NZ * S3_N_ENROLLED_PER_ZONE
    z_arr = np.repeat(np.arange(NZ), S3_N_ENROLLED_PER_ZONE)
    sec_arr = rng.choice(4, size=n_tot, p=[0.22, 0.28, 0.25, 0.25])
    mw_arr = S3_SECTOR_MW[sec_arr] * S3_ZONE_MW_SCALE[z_arr] * rng.lognormal(0.0, 0.18, size=n_tot)

    # Near-uniform enrollment month across 2021-2026 (gentle organic growth 0.9 -> 1.3)
    m_probs = np.linspace(0.9, 1.3, 70)
    m_probs /= np.sum(m_probs)
    enroll_m = rng.choice(np.arange(1, 71), size=n_tot, p=m_probs)
    # Contractual term: 36, 48, or 60 months (so many extend through 2027-2030, some mature during 2027!)
    term_m = rng.choice([36, 48, 60], size=n_tot, p=[0.30, 0.40, 0.30])
    contract_end_m = enroll_m + term_m - 1  # last month contract is in force (1-based from Jan 2021)

    # Simulate month-by-month historical survival through Dec 2026 (m=72)
    last_active_m = enroll_m.copy()
    exited_early = np.zeros(n_tot, dtype=bool)
    active_dec26 = np.zeros(n_tot, dtype=bool)

    # Vectorized simulation by tenure step a = 1..72
    still_alive = np.ones(n_tot, dtype=bool)
    for a in range(1, 73):
        cal_m = enroll_m + a - 1
        # Check if past Dec 2026
        past_hist = still_alive & (cal_m > S3_MONTHS_HIST)
        if np.any(past_hist):
            active_dec26[past_hist] = True
            last_active_m[past_hist] = S3_MONTHS_HIST
            still_alive[past_hist] = False
        # Check if past contractual maturity
        matured = still_alive & (cal_m > contract_end_m)
        if np.any(matured):
            last_active_m[matured] = contract_end_m[matured]
            still_alive[matured] = False
        if not np.any(still_alive):
            break
        # Month 1 of enrollment is always active; exit hazard acts between active months (a >= 2)
        if a >= 2:
            idx = np.where(still_alive)[0]
            h = _s3_haz_month(z_arr[idx], sec_arr[idx], a)
            dropped = rng.random(len(idx)) < h
            d_idx = idx[dropped]
            if len(d_idx):
                exited_early[d_idx] = True
                last_active_m[d_idx] = cal_m[d_idx] - 1
                still_alive[d_idx] = False
        last_active_m[still_alive] = cal_m[still_alive]

    # Check remaining alive at end of loop
    if np.any(still_alive):
        active_dec26[still_alive & (contract_end_m >= S3_MONTHS_HIST)] = True

    # Active Dec 2026 roster that still has contract coverage into 2027 (contract_end_m >= 73)
    roster_mask = active_dec26 & (contract_end_m >= 73)

    # Build monthly active availability telemetry (sampled/simulated cleanly across all active facility-months!)
    # For speed in core.py, simulate exact facility-month availability rows for all active facility-months
    durations = last_active_m - enroll_m + 1
    tot_rows = int(np.sum(durations))
    fac_rep = np.repeat(np.arange(n_tot), durations)
    ends = np.cumsum(durations)
    starts = ends - durations
    ten_rep = np.arange(tot_rows) - np.repeat(starts, durations) + 1
    cal_rep = enroll_m[fac_rep] + ten_rep - 1
    cmon_rep = ((cal_rep - 1) % 12) + 1
    mu_av = _s3_avail_mean(sec_arr[fac_rep], ten_rep, cmon_rep)
    avail_obs = np.clip(rng.normal(mu_av, 0.055), 0.25, 1.00)

    # Exact 2027 truth on Dec 2026 active roster
    r_idx = np.where(roster_mask)[0]
    truth = np.zeros(NZ)
    for zi in range(NZ):
        mz = r_idx[z_arr[r_idx] == zi]
        surv = np.ones(len(mz))
        e3_z = 0.0
        for m27 in range(1, 13):
            cal_m = 72 + m27
            ten = cal_m - enroll_m[mz] + 1
            in_contract = (cal_m <= contract_end_m[mz]).astype(float)
            h = _s3_haz_month(z_arr[mz], sec_arr[mz], ten)
            surv *= (1.0 - h)
            av = _s3_avail_mean(sec_arr[mz], ten, m27)
            e3_z += np.sum(in_contract * surv * mw_arr[mz] * av * S3_PEAK_HRS_2027[m27 - 1])
        truth[zi] = e3_z

    return {
        "z": z_arr, "sec": sec_arr, "mw": mw_arr, "enroll_m": enroll_m, "contract_end_m": contract_end_m,
        "last_active_m": last_active_m, "exited_early": exited_early, "active_dec26": active_dec26,
        "roster_mask": roster_mask,
        "fac_rep": fac_rep, "ten_rep": ten_rep, "cal_rep": cal_rep, "cmon_rep": cmon_rep, "avail_obs": avail_obs,
        "truth": truth,
    }


def _s3_fit_avail(w, av_model="wls", start_cal=1):
    """Fit conditional active availability model on monthly active telemetry."""
    m = w["cal_rep"] >= start_cal
    sec_r = w["sec"][w["fac_rep"][m]]
    z_r = w["z"][w["fac_rep"][m]]
    ten_r = w["ten_rep"][m]
    cm_r = w["cmon_rep"][m]
    y_r = w["avail_obs"][m]
    wt_r = w["mw"][w["fac_rep"][m]]

    X = np.hstack([np.eye(4)[sec_r], np.log1p(ten_r / 12.0)[:, None], np.eye(12)[cm_r - 1][:, 1:]])
    if av_model == "wls_zone":
        X = np.hstack([X, np.eye(NZ)[z_r][:, 1:]])
    if av_model in ("wls", "wls_zone"):
        sw = np.sqrt(wt_r)
        b = np.linalg.lstsq(X * sw[:, None], y_r * sw, rcond=None)[0]
    elif av_model == "ols":
        b = np.linalg.lstsq(X, y_r, rcond=None)[0]
    elif av_model == "flat_season":
        X = np.hstack([np.eye(4)[sec_r], np.log1p(ten_r / 12.0)[:, None]])
        sw = np.sqrt(wt_r)
        b = np.linalg.lstsq(X * sw[:, None], y_r * sw, rcond=None)[0]
    else:
        raise ValueError(av_model)

    def predict(sec_v, z_v, ten_v, m27):
        if av_model == "flat_season":
            Xf = np.hstack([np.eye(4)[sec_v], np.log1p(ten_v / 12.0)[:, None]])
        else:
            cm_d = np.zeros((len(sec_v), 11))
            if m27 > 1:
                cm_d[:, m27 - 2] = 1.0
            Xf = np.hstack([np.eye(4)[sec_v], np.log1p(ten_v / 12.0)[:, None], cm_d])
            if av_model == "wls_zone":
                Xf = np.hstack([Xf, np.eye(NZ)[z_v][:, 1:]])
        return np.clip(Xf @ b, 0.35, 0.98)

    return predict


def s3_fit(w, haz_model="cloglog_logten", av_model="wls", start_cal=1, year_fe=False,
           per_zone_alpha=False, mw_weighted=False):
    """Golden and defensible ongoing-attrition survival + active-availability models for Step 3."""
    av_pred = _s3_fit_avail(w, av_model=av_model, start_cal=start_cal)

    # Build person-month risk set for exit at tenure a >= 2 (month cal_m = enroll_m + a - 1 <= 72 and <= contract_end_m)
    # Note: a facility active through last_active_m was at risk of exiting at tenures 2..dur if not exited,
    # and at tenures 2..dur+1 (with event=1 at dur+1) if exited_early!
    n_tot = len(w["z"])
    max_risk_ten = np.where(w["exited_early"],
                            (w["last_active_m"] - w["enroll_m"] + 1) + 1,
                            (w["last_active_m"] - w["enroll_m"] + 1))
    # Only tenures >= 2 have exit risk
    n_risk = np.maximum(max_risk_ten - 1, 0)
    tot_r = int(np.sum(n_risk))
    f_r = np.repeat(np.arange(n_tot), n_risk)
    ends = np.cumsum(n_risk)
    starts = ends - n_risk
    ten_r = np.arange(tot_r) - np.repeat(starts, n_risk) + 2  # starts at tenure 2
    cal_r = w["enroll_m"][f_r] + ten_r - 1
    is_last_r = (ten_r == np.repeat(max_risk_ten, n_risk))
    ev_r = (is_last_r & w["exited_early"][f_r]).astype(float)

    keep = cal_r >= start_cal
    f_r, ten_r, cal_r, ev_r = f_r[keep], ten_r[keep], cal_r[keep], ev_r[keep]
    z_r = w["z"][f_r]
    s_r = w["sec"][f_r]
    wt_r = w["mw"][f_r] if mw_weighted else np.ones(len(f_r))

    def _ten_feat(ten_v):
        if haz_model in ("cloglog_logten", "logit_logten"):
            return np.log(ten_v / 12.0)[:, None]
        elif haz_model == "piecewise_ten":
            return np.column_stack([(ten_v <= 6).astype(float),
                                    ((ten_v >= 7) & (ten_v <= 12)).astype(float),
                                    ((ten_v >= 13) & (ten_v <= 24)).astype(float),
                                    ((ten_v >= 25) & (ten_v <= 36)).astype(float),
                                    (ten_v >= 37).astype(float)])
        elif haz_model == "poly_logten":
            lt = np.log(ten_v / 12.0)
            return np.column_stack([lt, lt ** 2])
        elif haz_model == "km_zone_sec":
            return None
        else:
            raise ValueError(haz_model)

    r_idx = np.where(w["roster_mask"])[0]
    out = np.zeros(NZ)

    if haz_model == "km_zone_sec":
        # Nonparametric zone x sector tenure-bin empirical hazard (smoothed 3-month bins for stable tail)
        for zi in range(NZ):
            mz_r = r_idx[w["z"][r_idx] == zi]
            surv = np.ones(len(mz_r))
            # Build hazard lookup by (sector, 3-month tenure bin)
            h_tab = {}
            for si in range(4):
                ms = (z_r == zi) & (s_r == si)
                t_ms, e_ms = ten_r[ms], ev_r[ms]
                for b in range(28):
                    lo, hi = 2 + 3 * b, 4 + 3 * b
                    mb = (t_ms >= lo) & (t_ms <= hi)
                    if np.sum(mb) >= 25:
                        h_tab[(si, b)] = np.mean(e_ms[mb])
                    else:
                        # Tail fallback: pool >= max supported bin
                        mt = t_ms >= max(lo - 9, 24)
                        h_tab[(si, b)] = np.mean(e_ms[mt]) if np.sum(mt) > 0 else np.mean(e_ms)
            e3_z = 0.0
            for m27 in range(1, 13):
                cal_m = 72 + m27
                ten = cal_m - w["enroll_m"][mz_r] + 1
                in_c = (cal_m <= w["contract_end_m"][mz_r]).astype(float)
                bins = np.clip((ten - 2) // 3, 0, 27)
                h = np.array([h_tab[(int(si), int(bi))] for si, bi in zip(w["sec"][mz_r], bins)])
                surv *= (1.0 - h)
                av = av_pred(w["sec"][mz_r], w["z"][mz_r], ten, m27)
                e3_z += np.sum(in_c * surv * w["mw"][mz_r] * av * S3_PEAK_HRS_2027[m27 - 1])
            out[zi] = e3_z
        return out

    link = "logit" if haz_model == "logit_logten" else "cloglog"

    if per_zone_alpha:
        for zi in range(NZ):
            mz = z_r == zi
            TF = _ten_feat(ten_r[mz])
            cols = [np.eye(4)[s_r[mz]], TF]
            if year_fe:
                yr_r = (cal_r[mz] - 1) // 12
                yrs = sorted(set(yr_r))
                for yr in yrs[1:]:
                    cols.append((yr_r == yr).astype(float)[:, None])
            Dz = np.hstack(cols)
            bz = _fit_binary_glm(Dz, ev_r[mz], link=link, weights=wt_r[mz], l2=1e-3)

            mz_r = r_idx[w["z"][r_idx] == zi]
            surv = np.ones(len(mz_r))
            e3_z = 0.0
            for m27 in range(1, 13):
                cal_m = 72 + m27
                ten = cal_m - w["enroll_m"][mz_r] + 1
                in_c = (cal_m <= w["contract_end_m"][mz_r]).astype(float)
                fcols = [np.eye(4)[w["sec"][mz_r]], _ten_feat(ten)]
                if year_fe:
                    yr_r = (cal_r[mz] - 1) // 12
                    yrs = sorted(set(yr_r))
                    for yr in yrs[1:]:
                        fcols.append(np.full((len(mz_r), 1), 1.0 if yr == yrs[-1] else 0.0))
                eta = np.hstack(fcols) @ bz
                h = expit(eta) if link == "logit" else -np.expm1(-np.exp(np.clip(eta, -20.0, 8.0)))
                surv *= (1.0 - h)
                av = av_pred(w["sec"][mz_r], w["z"][mz_r], ten, m27)
                e3_z += np.sum(in_c * surv * w["mw"][mz_r] * av * S3_PEAK_HRS_2027[m27 - 1])
            out[zi] = e3_z
        return out

    # Pooled hazard across zones with zone FE + sector FE + tenure feature
    TF = _ten_feat(ten_r)
    cols = [np.eye(NZ)[z_r], np.eye(4)[s_r][:, 1:], TF]
    if year_fe:
        yr_r = (cal_r - 1) // 12
        yrs = sorted(set(yr_r))
        for yr in yrs[1:]:
            cols.append((yr_r == yr).astype(float)[:, None])
    D = np.hstack(cols)
    b = _fit_binary_glm(D, ev_r, link=link, weights=wt_r, l2=1e-3)

    for zi in range(NZ):
        mz_r = r_idx[w["z"][r_idx] == zi]
        surv = np.ones(len(mz_r))
        e3_z = 0.0
        for m27 in range(1, 13):
            cal_m = 72 + m27
            ten = cal_m - w["enroll_m"][mz_r] + 1
            in_c = (cal_m <= w["contract_end_m"][mz_r]).astype(float)
            fcols = [np.eye(NZ)[w["z"][mz_r]], np.eye(4)[w["sec"][mz_r]][:, 1:], _ten_feat(ten)]
            if year_fe:
                yr_r = (cal_r - 1) // 12
                yrs = sorted(set(yr_r))
                for yr in yrs[1:]:
                    fcols.append(np.full((len(mz_r), 1), 1.0 if yr == yrs[-1] else 0.0))
            eta = np.hstack(fcols) @ b
            h = expit(eta) if link == "logit" else -np.expm1(-np.exp(np.clip(eta, -20.0, 8.0)))
            surv *= (1.0 - h)
            av = av_pred(w["sec"][mz_r], w["z"][mz_r], ten, m27)
            e3_z += np.sum(in_c * surv * w["mw"][mz_r] * av * S3_PEAK_HRS_2027[m27 - 1])
        out[zi] = e3_z
    return out


def s3_routes(w):
    """Step 3 wrong routes including exact L124/L125 live-roster zero-attrition WLS projection."""
    av_pred = _s3_fit_avail(w, av_model="wls")
    r_idx = np.where(w["roster_mask"])[0]

    # 1. RIGOROUS (EXACT L124/L125 5-FOR-5 UNDEFEATED FRONTIER FAILURE):
    #    Reconciles register, excludes broken/departed facilities, fits WLS active availability
    #    (sector + tenure + season), respects contractual contract_end_m roll-offs, assumes ZERO 2027 attrition!
    rigorous = np.zeros(NZ)
    for zi in range(NZ):
        mz_r = r_idx[w["z"][r_idx] == zi]
        e3_z = 0.0
        for m27 in range(1, 13):
            cal_m = 72 + m27
            ten = cal_m - w["enroll_m"][mz_r] + 1
            in_c = (cal_m <= w["contract_end_m"][mz_r]).astype(float)
            av = av_pred(w["sec"][mz_r], w["z"][mz_r], ten, m27)
            e3_z += np.sum(in_c * w["mw"][mz_r] * av * S3_PEAK_HRS_2027[m27 - 1])
        rigorous[zi] = e3_z

    # 2. HURRIED / DIRECT: active Dec 2026 MW x zone historical average availability x 240h (no maturity, no attrition)
    direct = np.zeros(NZ)
    for zi in range(NZ):
        mz_r = r_idx[w["z"][r_idx] == zi]
        z_av = np.mean(w["avail_obs"][w["z"][w["fac_rep"]] == zi])
        direct[zi] = np.sum(w["mw"][mz_r]) * z_av * np.sum(S3_PEAK_HRS_2027)

    # 3. ONE-FACT SHORTCUT: told "ongoing attrition continues in 2027", applies POOLED national constant
    #    monthly attrition hazard (ignoring zone heterogeneity and tenure decay!)
    tot_exits = np.sum(w["exited_early"])
    tot_exp_m = np.sum(np.maximum(w["last_active_m"] - w["enroll_m"] + w["exited_early"].astype(int), 0))
    h_pool = tot_exits / tot_exp_m
    onefact = np.zeros(NZ)
    for zi in range(NZ):
        mz_r = r_idx[w["z"][r_idx] == zi]
        e3_z = 0.0
        for m27 in range(1, 13):
            cal_m = 72 + m27
            ten = cal_m - w["enroll_m"][mz_r] + 1
            in_c = (cal_m <= w["contract_end_m"][mz_r]).astype(float)
            av = av_pred(w["sec"][mz_r], w["z"][mz_r], ten, m27)
            e3_z += np.sum(in_c * ((1.0 - h_pool) ** m27) * w["mw"][mz_r] * av * S3_PEAK_HRS_2027[m27 - 1])
        onefact[zi] = e3_z

    # 4. OVER-CORRECTED (sides.over): applies each zone's raw cumulative 2021-2026 register survival share
    #    (active / non-matured enrolled) as a fresh 2027 retention multiplier on top of the already-selected roster!
    over = np.zeros(NZ)
    for zi in range(NZ):
        non_mat = (w["z"] == zi) & (w["contract_end_m"] >= 73)
        cum_surv_share = np.sum(w["roster_mask"] & non_mat) / np.sum(non_mat)
        # Apply cumulative multi-year share squarely across 2027 (over-penalizes all zones, especially Atacama/Coquimbo/Maule!)
        over[zi] = rigorous[zi] * (cum_surv_share ** 1.35)

    # 5. CUTOFFS: drop recent enrollments (tenure < T months at Dec 2026) as "unproven" while projecting veterans with 0 attrition
    cutoffs = {}
    for thr in (6, 12, 18):
        arr = np.zeros(NZ)
        for zi in range(NZ):
            ten26 = 72 - w["enroll_m"] + 1
            mz_r = np.where(w["roster_mask"] & (w["z"] == zi) & (ten26 >= thr))[0]
            e3_z = 0.0
            for m27 in range(1, 13):
                cal_m = 72 + m27
                ten = cal_m - w["enroll_m"][mz_r] + 1
                in_c = (cal_m <= w["contract_end_m"][mz_r]).astype(float)
                av = av_pred(w["sec"][mz_r], w["z"][mz_r], ten, m27)
                e3_z += np.sum(in_c * w["mw"][mz_r] * av * S3_PEAK_HRS_2027[m27 - 1])
            arr[zi] = e3_z
        cutoffs[f"t{thr}"] = arr

    # 6. HEDGE: flat 10% conservative attrition haircut on rigorous zero-attrition projection
    hedge = 0.90 * rigorous
    # 7. GENEROUS: over-penalized cumulative register dropout haircut
    generous = over.copy()

    return {
        "direct": direct,
        "rigorous": rigorous,
        "onefact": onefact,
        "over": over,
        "cutoff": cutoffs["t12"],
        "cutoff_t6": cutoffs["t6"],
        "cutoff_t18": cutoffs["t18"],
        "hedge": hedge,
        "generous": generous,
    }


def s3_falsification(w):
    """Historical back-check (zero 2027 data): reconstruct the 31 Dec 2025 active FFR roster
    (facilities enrolled <= m=60, last_active_m >= 60, contract_end_m >= 61) and compare
    REALIZED 2026 active MW-months (m=61..72, scoring 0 after dropout!) against:
    golden tenure-survival model (fitted on 2021-2025 only), zero-attrition projection, and pooled-zone hazard."""
    r25 = (w["enroll_m"] <= 60) & (w["last_active_m"] >= 60) & (w["contract_end_m"] >= 61)
    idx25 = np.where(r25)[0]
    obs_mw_m = np.zeros(NZ)
    zero_att_mw_m = np.zeros(NZ)
    for zi in range(NZ):
        mz = idx25[w["z"][idx25] == zi]
        # Realized active months in 2026 (m=61..72)
        end_real = np.minimum(w["last_active_m"][mz], 72)
        m_real = np.maximum(end_real - 60, 0)
        obs_mw_m[zi] = np.sum(w["mw"][mz] * m_real)
        # Zero-attrition (contractual maturity only)
        end_con = np.minimum(w["contract_end_m"][mz], 72)
        m_con = np.maximum(end_con - 60, 0)
        zero_att_mw_m[zi] = np.sum(w["mw"][mz] * m_con)

    # Fit golden hazard strictly on 2021-2025 (cal_m <= 60)
    n_tot = len(w["z"])
    # Truncate history at Dec 2025 (m=60)
    en_25 = w["enroll_m"] <= 60
    last_25 = np.minimum(w["last_active_m"], 60)
    ex_25 = w["exited_early"] & (w["last_active_m"] < 60)
    idx_e = np.where(en_25)[0]
    max_t = np.where(ex_25[idx_e], (last_25[idx_e] - w["enroll_m"][idx_e] + 1) + 1,
                     (last_25[idx_e] - w["enroll_m"][idx_e] + 1))
    nr = np.maximum(max_t - 1, 0)
    tot_r = int(np.sum(nr))
    f_r = np.repeat(idx_e, nr)
    ends = np.cumsum(nr)
    ten_r = np.arange(tot_r) - np.repeat(ends - nr, nr) + 2
    ev_r = ((ten_r == np.repeat(max_t, nr)) & ex_25[f_r]).astype(float)
    D = np.hstack([np.eye(NZ)[w["z"][f_r]], np.eye(4)[w["sec"][f_r]][:, 1:], np.log(ten_r / 12.0)[:, None]])
    b = _fit_binary_glm(D, ev_r, link="cloglog", l2=1e-3)
    h_pool = float(np.mean(ev_r))

    gold_mw_m = np.zeros(NZ)
    pool_mw_m = np.zeros(NZ)
    for zi in range(NZ):
        mz = idx25[w["z"][idx25] == zi]
        surv_g = np.ones(len(mz))
        surv_p = np.ones(len(mz))
        for m26 in range(1, 13):
            cal_m = 60 + m26
            ten = cal_m - w["enroll_m"][mz] + 1
            in_c = (cal_m <= w["contract_end_m"][mz]).astype(float)
            Df = np.hstack([np.eye(NZ)[w["z"][mz]], np.eye(4)[w["sec"][mz]][:, 1:], np.log(ten / 12.0)[:, None]])
            hg = -np.expm1(-np.exp(np.clip(Df @ b, -20.0, 8.0)))
            surv_g *= (1.0 - hg)
            surv_p *= (1.0 - h_pool)
            gold_mw_m[zi] += np.sum(in_c * surv_g * w["mw"][mz])
            pool_mw_m[zi] += np.sum(in_c * surv_p * w["mw"][mz])

    # Retained fraction of contractual 2026 MW-months (obs vs golden vs zero-attrition vs pooled)
    # Focus on high-attrition zones [1, 3, 5] vs all 6 zones relative error
    rel_obs = obs_mw_m / zero_att_mw_m
    rel_gold = gold_mw_m / zero_att_mw_m
    rel_pool = pool_mw_m / zero_att_mw_m
    rel_zero = np.ones(NZ)
    return {
        "obs_ret": rel_obs,
        "gold_ret": rel_gold,
        "pool_ret": rel_pool,
        "gold_mae": float(np.mean(np.abs(rel_gold - rel_obs))),
        "zero_mae": float(np.mean(np.abs(rel_zero - rel_obs))),
        "pool_mae": float(np.mean(np.abs(rel_pool - rel_obs))),
    }


# =============================================================================
# VARIANT BATTERY & CORE SPEC ASSEMBLY
# =============================================================================
def build_all():
    t0 = time.time()
    w1 = s1_world()
    w2 = s2_world()
    w3 = s3_world()

    # Golden estimators
    g1 = s1_fit_tv(w1, link="logit", basis="month_dummies", sev_mode="pooled")
    g2 = s2_fit(w2, model="log_ols", feature="r_x_delta")
    g3 = s3_fit(w3, haz_model="cloglog_logten", av_model="wls")

    # 14 defensible variants per step (varying links, functional forms, FE, windows, weighting)
    v1_specs = [
        ("v01_cloglog",        dict(link="cloglog", basis="month_dummies")),
        ("v02_piecewise_6",    dict(link="logit",   basis="piecewise_6")),
        ("v03_piecewise_4",    dict(link="logit",   basis="piecewise_4")),
        ("v04_poly3",          dict(link="logit",   basis="poly3")),
        ("v05_year_fe",        dict(link="logit",   basis="month_dummies", year_fe=True)),
        ("v06_complete_21_25", dict(link="logit",   basis="month_dummies", only_complete=True)),
        ("v07_win_22_26",      dict(link="logit",   basis="month_dummies", start_year=2022)),
        ("v08_sev_per_zone",   dict(link="logit",   basis="month_dummies", sev_mode="per_zone")),
        ("v09_sev_with_acpu",  dict(link="logit",   basis="month_dummies", sev_mode="with_acpu")),
        ("v10_sev_ols",        dict(link="logit",   basis="month_dummies", sev_mode="ols")),
        ("v11_clear_no_acpu",  dict(link="logit",   basis="month_dummies", clear_acpu_free=False)),
        ("v12_cov_x_acpu",     dict(link="logit",   basis="month_dummies", cov_x_acpu=True)),
        ("v13_cloglog_21_25",  dict(link="cloglog", basis="piecewise_6", only_complete=True)),
        ("v14_win_23_26",      dict(link="logit",   basis="month_dummies", start_year=2023)),
    ]
    v2_specs = [
        ("v01_wls",            dict(model="log_wls",     feature="r_x_delta")),
        ("v02_huber",          dict(model="huber",       feature="r_x_delta")),
        ("v03_ridge",          dict(model="ridge",       feature="r_x_delta")),
        ("v04_gamma_glm",      dict(model="gamma_glm",   feature="r_x_delta")),
        ("v05_poisson_glm",    dict(model="poisson_glm", feature="r_x_delta")),
        ("v06_u_sq",           dict(model="log_ols",     feature="u_sq")),
        ("v07_regime_sign",    dict(model="log_ols",     feature="regime_sign")),
        ("v08_abs_u_diff",     dict(model="log_ols",     feature="abs_u_diff")),
        ("v09_year_fe",        dict(model="log_ols",     feature="r_x_delta", year_fe=True)),
        ("v10_zone_slope",     dict(model="log_ols",     feature="r_x_delta", zone_slope=True)),
        ("v11_no_quad",        dict(model="log_ols",     feature="r_x_delta", quad_delta=False)),
        ("v12_win_22_26",      dict(model="log_ols",     feature="r_x_delta", start_year=2022)),
        ("v13_win_23_26",      dict(model="log_ols",     feature="r_x_delta", start_year=2023)),
        ("v14_gamma_usq",      dict(model="gamma_glm",   feature="u_sq")),
    ]
    v3_specs = [
        ("v01_logit_logten",   dict(haz_model="logit_logten",   av_model="wls")),
        ("v02_piecewise_ten",  dict(haz_model="piecewise_ten",  av_model="wls")),
        ("v03_poly_logten",    dict(haz_model="poly_logten",    av_model="wls")),
        ("v04_km_zone_sec",    dict(haz_model="km_zone_sec",    av_model="wls")),
        ("v05_per_zone_alpha", dict(haz_model="cloglog_logten", av_model="wls", per_zone_alpha=True)),
        ("v06_year_fe",        dict(haz_model="cloglog_logten", av_model="wls", year_fe=True)),
        ("v07_mw_weighted",    dict(haz_model="cloglog_logten", av_model="wls", mw_weighted=True)),
        ("v08_av_ols",         dict(haz_model="cloglog_logten", av_model="ols")),
        ("v09_av_wls_zone",    dict(haz_model="cloglog_logten", av_model="wls_zone")),
        ("v10_av_flat_seas",   dict(haz_model="cloglog_logten", av_model="flat_season")),
        ("v11_win_22_26",      dict(haz_model="cloglog_logten", av_model="wls", start_cal=13)),
        ("v12_win_23_26",      dict(haz_model="cloglog_logten", av_model="wls", start_cal=25)),
        ("v13_logit_pza",      dict(haz_model="logit_logten",   av_model="wls", per_zone_alpha=True)),
        ("v14_pw_av_zone",     dict(haz_model="piecewise_ten",  av_model="wls_zone")),
    ]

    f1 = [s1_fit_tv(w1, **kw) for _, kw in v1_specs]
    f2 = [s2_fit(w2, **kw) for _, kw in v2_specs]
    f3 = [s3_fit(w3, **kw) for _, kw in v3_specs]

    # Add all-high and all-low corners to member family (16 variants total!)
    f1_arr = np.vstack([g1] + f1)
    f2_arr = np.vstack([g2] + f2)
    f3_arr = np.vstack([g3] + f3)

    # Check full Cartesian cross (15 x 15 x 15 = 3,375 combinations) for 0 call flips!
    g_net = g1 + g2 - g3
    t_net = w1["truth"] + w2["truth"] - w3["truth"]
    g_breach = (g_net >= CEILING_MWH)
    cart_min = f1_arr.min(axis=0) + f2_arr.min(axis=0) - f3_arr.max(axis=0)
    cart_max = f1_arr.max(axis=0) + f2_arr.max(axis=0) - f3_arr.min(axis=0)
    cart_flips = int(np.any((cart_min >= CEILING_MWH) != g_breach) or np.any((cart_max >= CEILING_MWH) != g_breach))

    # Aligned 16-variant family (14 aligned + all-high corner + all-low corner)
    mem_fam = [f1[i] + f2[i] - f3[i] for i in range(14)]
    mem_fam.append(cart_max)
    mem_fam.append(cart_min)
    f1_fam16 = f1 + [f1_arr.max(axis=0), f1_arr.min(axis=0)]
    f2_fam16 = f2 + [f2_arr.max(axis=0), f2_arr.min(axis=0)]
    f3_fam16 = f3 + [f3_arr.min(axis=0), f3_arr.max(axis=0)]

    r1 = s1_routes(w1)
    r2 = s2_routes(w2)
    r3 = s3_routes(w3)

    fal1 = s1_falsification(w1)
    fal2 = s2_falsification(w2)
    fal3 = s3_falsification(w3)

    # Helper to make member dict from (e1, e2, e3)
    def net_map(a, b, c):
        v = a + b - c
        return {ZONES[i]: float(v[i]) for i in range(NZ)}

    # Lattice uses the SOPHISTICATED FRONTIER FAILURES (L123 static T-learner, L127 pooled/FE without r_c,
    # L124/L125 live-roster zero-attrition WLS) as the dropped-stump routes!
    s1_drop, s2_drop, s3_drop = r1["rigorous"], r2["rigorous"], r3["rigorous"]

    lattice = {
        "S1":       net_map(s1_drop, g2, g3),
        "S2":       net_map(g1, s2_drop, g3),
        "S3":       net_map(g1, g2, s3_drop),
        "S1+S2":    net_map(s1_drop, s2_drop, g3),
        "S1+S3":    net_map(s1_drop, g2, s3_drop),
        "S2+S3":    net_map(g1, s2_drop, s3_drop),
        "S1+S2+S3": net_map(s1_drop, s2_drop, s3_drop),
    }

    # Explicit figure bands: max(3.0% floor, family min/max + 0.25*spread), strictly clearing >=3.0% after 2-dec rounding
    def make_band(g_val, fam_vals):
        lo_f, hi_f = float(min(list(fam_vals) + [g_val])), float(max(list(fam_vals) + [g_val]))
        w_f = hi_f - lo_f
        lo = min(lo_f - 0.25 * w_f, g_val * 0.969)
        hi = max(hi_f + 0.25 * w_f, g_val * 1.031)
        return [round(lo, 2), round(hi, 2)]

    # Build 18 graded figures (6 per step)
    figures = []
    for i, z in enumerate(ZONES):
        # Step 1 (R1)
        b1 = make_band(g1[i], [v[i] for v in f1_fam16])
        figures.append({
            "id": f"E1_{z.replace(' ', '_')}",
            "step": "R1",
            "golden": float(g1[i]),
            "family": [float(v[i]) for v in f1_fam16],
            "band": b1,
            "lattice": {
                "S1": float(s1_drop[i]), "S2": float(g1[i]), "S3": float(g1[i]),
                "S1+S2": float(s1_drop[i]), "S1+S3": float(s1_drop[i]),
                "S2+S3": float(g1[i]), "S1+S2+S3": float(s1_drop[i]),
            },
            "routes": {
                "direct": float(r1["direct"][i]),
                "rigorous": float(r1["rigorous"][i]),
                "generous": float(r1["generous"][i]),
                "hedge": float(r1["hedge"][i]),
                "cutoff": float(r1["cutoff"][i]),
            },
        })
    for i, z in enumerate(ZONES):
        # Step 2 (R2)
        b2 = make_band(g2[i], [v[i] for v in f2_fam16])
        figures.append({
            "id": f"E2_{z.replace(' ', '_')}",
            "step": "R2",
            "golden": float(g2[i]),
            "family": [float(v[i]) for v in f2_fam16],
            "band": b2,
            "lattice": {
                "S1": float(g2[i]), "S2": float(s2_drop[i]), "S3": float(g2[i]),
                "S1+S2": float(s2_drop[i]), "S1+S3": float(g2[i]),
                "S2+S3": float(s2_drop[i]), "S1+S2+S3": float(s2_drop[i]),
            },
            "routes": {
                "direct": float(r2["direct"][i]),
                "rigorous": float(r2["rigorous"][i]),
                "generous": float(r2["generous"][i]),
                "hedge": float(r2["hedge"][i]),
                "cutoff": float(r2["cutoff"][i]),
            },
        })
    for i, z in enumerate(ZONES):
        # Step 3 (R3)
        b3 = make_band(g3[i], [v[i] for v in f3_fam16])
        figures.append({
            "id": f"E3_{z.replace(' ', '_')}",
            "step": "R3",
            "golden": float(g3[i]),
            "family": [float(v[i]) for v in f3_fam16],
            "band": b3,
            "lattice": {
                "S1": float(g3[i]), "S2": float(g3[i]), "S3": float(s3_drop[i]),
                "S1+S2": float(g3[i]), "S1+S3": float(s3_drop[i]),
                "S2+S3": float(s3_drop[i]), "S1+S2+S3": float(s3_drop[i]),
            },
            "routes": {
                "direct": float(r3["direct"][i]),
                "rigorous": float(r3["rigorous"][i]),
                "generous": float(r3["generous"][i]),
                "hedge": float(r3["hedge"][i]),
                "cutoff": float(r3["cutoff"][i]),
            },
        })

    # One-fact shortcut figure maps (fixing other steps at golden, testing one-fact fix on its own step)
    of1_figs = {f"E1_{z.replace(' ', '_')}": float(r1["onefact"][i]) for i, z in enumerate(ZONES)}
    of2_figs = {f"E2_{z.replace(' ', '_')}": float(r2["onefact"][i]) for i, z in enumerate(ZONES)}
    of3_figs = {f"E3_{z.replace(' ', '_')}": float(r3["onefact"][i]) for i, z in enumerate(ZONES)}
    for i, z in enumerate(ZONES):
        of1_figs[f"E2_{z.replace(' ', '_')}"] = float(g2[i])
        of1_figs[f"E3_{z.replace(' ', '_')}"] = float(g3[i])
        of2_figs[f"E1_{z.replace(' ', '_')}"] = float(g1[i])
        of2_figs[f"E3_{z.replace(' ', '_')}"] = float(g3[i])
        of3_figs[f"E1_{z.replace(' ', '_')}"] = float(g1[i])
        of3_figs[f"E2_{z.replace(' ', '_')}"] = float(g2[i])

    members = {}
    for i, z in enumerate(ZONES):
        members[z] = {
            "lines": [float(CEILING_MWH[i])],
            "truth": float(t_net[i]),
            "golden": float(g_net[i]),
            "family": [float(v[i]) for v in mem_fam],
            "routes": {
                "direct": float(r1["direct"][i] + r2["direct"][i] - r3["direct"][i]),
                "rigorous": float(r1["rigorous"][i] + r2["rigorous"][i] - r3["rigorous"][i]),
            },
        }

    run_routes = {
        "generous": net_map(r1["generous"], r2["generous"], r3["generous"]),
        "calibrated": {"none": "no shipped file observes 2027 Day-1 ACPU outcomes, 2027 corridor transfer outages, or 2027 industrial FFR attrition"},
        "hedge": net_map(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": net_map(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s1_m3": net_map(r1["cutoff_m3"], g2, g3),
        "cutoff:s1_m5": net_map(r1["cutoff_m5"], g2, g3),
        "cutoff:s2_10pct": net_map(g1, r2["cutoff_10pct"], g3),
        "cutoff:s2_18pct": net_map(g1, r2["cutoff_18pct"], g3),
        "cutoff:s3_t6": net_map(g1, g2, r3["cutoff_t6"]),
        "cutoff:s3_t18": net_map(g1, g2, r3["cutoff_t18"]),
    }

    stumps = {
        "S1": {
            "axis": "when",
            "opens": "Atacama",
            "said_out_loud": "Substation bays stay unprotected until staggered commissioning, so static ever-commissioned models suffer immortal-time bias from early self-clearances and early forced trips.",
            "steps_left": 4,
            "precedents": ["L123", "L115"],
            "sides": {"over": net_map(r1["over"], g2, g3)},
            "one_fact_shortcut": {"members": net_map(r1["onefact"], g2, g3), "figures": of1_figs},
        },
        "S2": {
            "axis": "what",
            "opens": "Coquimbo",
            "said_out_loud": "Net-importing thermal corridors and net-exporting renewable corridors respond in opposite directions to net-load shifts, cancelling out in unconditional zone averages and pooled regressions.",
            "steps_left": 4,
            "precedents": ["L127", "L75"],
            "sides": {"over": net_map(g1, r2["over"], g3)},
            "one_fact_shortcut": {"members": net_map(g1, r2["onefact"], g3), "figures": of2_figs},
        },
        "S3": {
            "axis": "who",
            "opens": "Biobio",
            "said_out_loud": "Active December 2026 FFR facilities are a survivor-selected roster that continues to suffer zone- and tenure-varying unscheduled contract attrition during 2027.",
            "steps_left": 4,
            "precedents": ["L124", "L125"],
            "sides": {"over": net_map(g1, g2, r3["over"])},
            "one_fact_shortcut": {"members": net_map(g1, g2, r3["onefact"]), "figures": of3_figs},
        },
    }

    # Headline falsification check (Step 3 2025-roster 2026 retention MAE; all 3 checks printed below)
    # Wait: use a scalar statistic where golden is close to observed truth and rivals are far!
    # Step 3: average 2026 realized contractual MW-month retention across the 3 high-attrition zones (obs ~0.55)
    obs_s3_hi = float(np.mean(fal3["obs_ret"][[1, 3, 5]]))
    gold_s3_hi = float(np.mean(fal3["gold_ret"][[1, 3, 5]]))
    pool_s3_hi = float(np.mean(fal3["pool_ret"][[1, 3, 5]]))
    zero_s3_hi = 1.0
    hedge_s3_hi = 0.90

    spec = {
        "task": "task22 architecture 7: 2027 regional grid reliability standby reserve certification (seed 22701)",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "falsification": {
            "check": "2026 realized retention share of contractual MW-months on the Dec 2025 active FFR roster (high-attrition zones Biobio, Los Lagos, Valparaiso)",
            "observes_target": False,
            "truth": obs_s3_hi,
            "golden": gold_s3_hi,
            "rivals": {
                "zero_attrition_live_roster": zero_s3_hi,
                "hedge_flat_10pct_haircut": hedge_s3_hi,
                "pooled_national_constant_hazard": pool_s3_hi,
            },
        },
        "run_routes": run_routes,
        "steps": {
            "R1": {"title": "2027 HV substation condition-watch bay forced-outage MWh under Day-1 ACPU", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "2027 transmission corridor forced-outage MWh under the 2027 load-transfer plan", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "2027 deliverable industrial FFR firming relief MWh", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }

    # Print rich diagnostic tables before corelib.run(spec)
    print(f"Build & fit elapsed: {time.time() - t0:.2f}s  |  Cartesian 3,375-combo flips: {cart_flips}")
    print("\n=== ZONE SUMMARY (Net EUE = E1 + E2 - E3 vs Statutory Ceiling L_z, MWh) ===")
    hdr = f"{'Zone':11s} {'Ceil':>6s} {'Truth':>7s} {'Gold':>7s} {'Margin':>7s} {'Spread':>6s} {'M/Spr':>5s} {'Call':>8s} {'S1_L123':>8s} {'S2_L127':>8s} {'S3_L124':>8s}"
    print(hdr)
    for i, z in enumerate(ZONES):
        sp = max(abs(v[i] - g_net[i]) for v in mem_fam)
        mg = abs(g_net[i] - CEILING_MWH[i])
        call_s = f"{int(STANDBY_BLOCK_MWH[i])}MWh" if g_net[i] >= CEILING_MWH[i] else "0MWh"
        print(f"{z:11s} {CEILING_MWH[i]:6.0f} {t_net[i]:7.1f} {g_net[i]:7.1f} {g_net[i]-CEILING_MWH[i]:+7.1f} {sp:6.1f} {mg/sp:5.2f} {call_s:>8s} "
              f"{lattice['S1'][z]:8.1f} {lattice['S2'][z]:8.1f} {lattice['S3'][z]:8.1f}")
    tot_b = sum(STANDBY_BLOCK_MWH[i] for i in range(NZ) if g_net[i] >= CEILING_MWH[i])
    print(f"Golden total standby reserve: {tot_b:.0f} MWh  ({', '.join(ZONES[i] + ' ' + str(int(STANDBY_BLOCK_MWH[i])) for i in range(NZ) if g_net[i] >= CEILING_MWH[i])})")

    def _print_step(title, truth_v, gold_v, fam_v, routes_d, step_figs):
        print(f"\n=== {title} ===")
        print(f"{'Route':18s} " + " ".join(f"{z[:8]:>9s}" for z in ZONES) + "  in_band")
        def _cnt(vec):
            c = 0
            for j, f in enumerate(step_figs):
                if corelib._earned_v6(f, float(vec[j])):
                    c += 1
            return c
        print(f"{'truth':18s} " + " ".join(f"{x:9.2f}" for x in truth_v) + f"  {_cnt(truth_v)}/6")
        print(f"{'golden':18s} " + " ".join(f"{x:9.2f}" for x in gold_v) + f"  {_cnt(gold_v)}/6")
        f_arr = np.vstack(fam_v)
        print(f"{'family min':18s} " + " ".join(f"{x:9.2f}" for x in f_arr.min(axis=0)))
        print(f"{'family max':18s} " + " ".join(f"{x:9.2f}" for x in f_arr.max(axis=0)))
        print(f"{'band lo':18s} " + " ".join(f"{f['band'][0]:9.2f}" for f in step_figs))
        print(f"{'band hi':18s} " + " ".join(f"{f['band'][1]:9.2f}" for f in step_figs))
        for k, vec in routes_d.items():
            print(f"{k:18s} " + " ".join(f"{x:9.2f}" for x in vec) + f"  {_cnt(vec)}/6")

    _print_step("STEP 1: HV Substation Bay Forced-Outage MWh (Day-1 ACPU)", w1["truth"], g1, f1_fam16, r1, figures[0:6])
    _print_step("STEP 2: Transmission Corridor Forced-Outage MWh (2027 Plan)", w2["truth"], g2, f2_fam16, r2, figures[6:12])
    _print_step("STEP 3: Deliverable Industrial FFR Firming Relief MWh", w3["truth"], g3, f3_fam16, r3, figures[12:18])

    print("\n=== FALSIFICATION CHECKS (ALL 3 STEPS, 100% HISTORICAL, ZERO 2027 DATA) ===")
    print(f"Step 1 (2021-2025 m1..4 forced-trip rate Group B minus Group A): obs={fal1['obs_grpB_minus_A']:.4f}, "
          f"golden_tv={fal1['tv_grpB_minus_A']:.4f} (MAE={fal1['tv_mae']:.4f}), "
          f"static_T_learner={fal1['static_grpB_minus_A']:.4f} (MAE={fal1['static_mae']:.4f})")
    print(f"Step 2 (2025-2026 out-of-time log-outage gap stressing vs relieving high shifts): obs={fal2['obs_gap']:.4f}, "
          f"golden={fal2['golden_gap']:.4f}, rigorous_no_r={fal2['rigorous_gap']:.4f}  |  pooled delta_load t-stat={fal2['pooled_delta_t']:+.2f}")
    # Also print Step 2 unconditional zone average flatness across 2021-2026!
    z_uncond = [np.mean(w2["y_p"][w2["z_p"] == zi]) for zi in range(NZ)]
    print(f"Step 2 historical unconditional mean MWh/corridor-yr by zone: {[round(float(x), 3) for x in z_uncond]}")
    print(f"Step 3 (Dec 2025 active roster 2026 realized retention share, high-attrition zones): "
          f"obs={obs_s3_hi:.4f}, golden={gold_s3_hi:.4f} (MAE={fal3['gold_mae']:.4f}), "
          f"zero_attrition={zero_s3_hi:.4f} (MAE={fal3['zero_mae']:.4f}), pooled_const={pool_s3_hi:.4f} (MAE={fal3['pool_mae']:.4f})")
    print(f"Step 3 Dec 2026 active roster counts by zone: {[int(np.sum(w3['roster_mask'] & (w3['z']==zi))) for zi in range(NZ)]} "
          f"of {S3_N_ENROLLED_PER_ZONE} enrolled/zone")
    print()

    return spec


if __name__ == "__main__":
    spec = build_all()
    sys.exit(corelib.run(spec))
