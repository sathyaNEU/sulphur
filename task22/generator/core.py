#!/usr/bin/env python3
"""
task22/generator/core.py  (Architecture 9: Rete Elettrica Padana S.p.A., Northern Italy)
========================================================================================
2028 ARERA TIQE Standby Restoration Readiness Decision Conformation (ETL / Grid Reliability)

Five northern Italian 20 kV provincial operating areas:
    Bergamo, Brescia, Modena, Novara, Verona

Decision rule (go_hold_stop_on_figure / lines = [36.0, 48.0] min/cust/yr):
    SAIDI_2028(a) = E1(a) + E2(a) + E3(a)
      - < 36.0 min/cust/yr  -> Defer    (band 0: standard baseline operations)
      - 36.0 to < 48.0      -> Hold     (band 1: conditional standby watch)
      - >= 48.0             -> Activate (band 2: full 2028 grid-hardening & standby dispatch)

Three independent ALL-HARD open-lesson ETL steps (Level 5: 25 / 25 / 25 + 15 REC + 10 IF):
  Step 1 (S1, who,  coincidental_agreement_joint_frequencies):
    Overhead 20 kV fault SAIDI E1(a) conformed from two unlinked legacy dispatch feeds
    (call-center trouble tickets + field-crew work orders) linked on a 4-field key
    (substation_sector, event_date, feeder_class, cause_code) plus a skewed substation
    three-phase FPI telemetry log. Storm-day joint concentration across sector, bare-wire
    class, and wind/ice cause produces massive coincidental false merges invisible to
    independent-field Fellegi-Sunter and diluted in raw pooled FPI conflict checks.

  Step 2 (S2, when, served_state_outlives_source_failure):
    Automation-degraded FLISR stale-RTU manual-restoration excess SAIDI E2(a) conformed
    from 1.5-hour scheduled RTU heartbeat logs (120 feeders x 720 polls = 86,400 rows),
    historical 6.0-hour TTL lockout events, and the 2028 migration to 1.0-hour polling
    with tighter 3.0-hour/4.0-hour cache validity TTLs. Raw failure rates invert sticky
    mountain backhaul RTUs vs fast RF glitches, feeder-level persistence covaries with
    customer-fault exposure, and incommensurate 1.5h -> 1.0h polling requires per-feeder
    continuous-time 2-state Markov (CTMC) transition rescaling.

  Step 3 (S3, what, anchored_second_reading):
    Underground 20 kV cable and switchgear outage SAIDI E3(a) conformed from provisional
    OMS outage records, post-event desk reconciliations performed with provisional OMS
    duration pre-populated on screen, and blind 2G AMI smart-meter verification on modern
    tele-signaled pilot substations where mean OMS bias is ~0 (so raw desk-vs-AMI mean
    checks falsely reassure unbiasedness, while incident-level regression recovers the
    area-specific anchoring retention k_a = 1 - alpha_a needed to decompress both mean
    discrepancy and log-scale variance on the 84% legacy non-AMI underground fleet).

Zero closed strategies (OS-01..OS-55), zero Fellow-ID approved method reuse,
zero house-template tells, zero validation handles, deterministic across seeds.
"""

import argparse
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
sys.path.insert(0, STUMP_DIR)
import corelib

AREAS = ["Bergamo", "Brescia", "Modena", "Novara", "Verona"]
N_AREAS = len(AREAS)
LINES = [36.0, 48.0]  # 0: Defer (<36.0), 1: Hold [36.0, 48.0), 2: Activate (>=48.0)

# 2028 served customer counts (realistic northern Italian provincial DSO POD counts, operating_plan_2028.csv)
N_CUST_2028 = np.array([480000.0, 540000.0, 340000.0, 260000.0, 420000.0])

# Forward 2028 exposure scales (filed in operating_plan_2028.csv)
OVERHEAD_SCALE_2028 = np.array([1.14, 1.06, 1.08, 0.94, 1.12])
CABLE_SCALE_2028 = np.array([1.12, 1.15, 0.96, 0.95, 1.08])

# ======================================================================================
# STEP 1: COINCIDENTAL AGREEMENT JOINT FREQUENCIES (OVERHEAD TICKET LINKAGE, 2023-2026)
# ======================================================================================

FEEDER_CLASSES = ["ALPINE_BARE", "RURAL_WOOD", "PERI_URBAN", "IND_SPUR"]
N_SECTORS = 6
N_CLASSES = 4
N_CAUSES = 6
N_YEARS_S1 = 4
N_DAYS_S1 = 1461  # 2023-01-01 to 2026-12-31

# Area-specific overhead fault process parameters
# Bergamo has severe Orobic Alpine storm clustering (S1 opens Bergamo across 48.0 line by ~7.5 min);
# all 4 other areas have genuine moderate-to-strong storm clustering moving E1 well outside 3% band.
S1_PARAMS = {
    "Bergamo": dict(p_storm=0.145, lam_calm=0.45, lam_storm=72.0, storm_cmi_mult=3.85, base_cmi=715.0, w_ab_calm=0.55, w_ab_storm=0.05),
    "Brescia": dict(p_storm=0.075, lam_calm=2.20, lam_storm=27.0, storm_cmi_mult=1.65, base_cmi=2350.0, w_ab_calm=0.60, w_ab_storm=0.22),
    "Modena":  dict(p_storm=0.072, lam_calm=2.55, lam_storm=27.0, storm_cmi_mult=1.60, base_cmi=2420.0, w_ab_calm=0.72, w_ab_storm=0.22),
    "Novara":  dict(p_storm=0.068, lam_calm=2.20, lam_storm=24.0, storm_cmi_mult=1.55, base_cmi=1500.0, w_ab_calm=0.56, w_ab_storm=0.24),
    "Verona":  dict(p_storm=0.082, lam_calm=2.40, lam_storm=30.0, storm_cmi_mult=1.70, base_cmi=2550.0, w_ab_calm=0.56, w_ab_storm=0.22),
}

# Skewed FPI deployment by feeder class: high on low-clustering urban/industrial, sparse on alpine/rural
FPI_COV_BY_CLASS = np.array([0.16, 0.18, 0.76, 0.80])
E0_PHASE_NOISE = 0.018
PHASE_PROBS = np.array([
    [0.36, 0.33, 0.31],  # Bergamo
    [0.35, 0.34, 0.31],  # Brescia
    [0.34, 0.34, 0.32],  # Modena
    [0.35, 0.33, 0.32],  # Novara
    [0.36, 0.32, 0.32],  # Verona
])


def _sigmoid(z):
    z = np.clip(z, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def _probit(z):
    return ndtr(np.clip(z, -8.0, 8.0))


def _cloglog(z):
    z = np.clip(z, -20.0, 4.0)
    return 1.0 - np.exp(-np.exp(z))


def simulate_step1(rng):
    """Simulate 4-year (2023-2026) legacy overhead ticket feeds (Feed A & Feed B) and skewed FPI log."""
    cell_rows = []
    pair_rows = []
    truth_saidi = np.zeros(N_AREAS)

    marg_sector = np.zeros((N_AREAS, N_SECTORS))
    marg_day = np.zeros((N_AREAS, N_DAYS_S1))
    marg_class = np.zeros((N_AREAS, N_CLASSES))
    marg_cause = np.zeros((N_AREAS, N_CAUSES))

    p_sec_calm = np.array([0.17, 0.17, 0.17, 0.17, 0.16, 0.16])
    p_cls_calm = np.array([0.14, 0.18, 0.36, 0.32])
    p_cau_calm = np.array([0.12, 0.16, 0.16, 0.18, 0.19, 0.19])

    # Storm-day joint concentration across active sector, bare/wood classes, wind/vegetation causes
    p_cls_storm = np.array([0.62, 0.30, 0.05, 0.03])
    p_cau_storm = np.array([0.60, 0.28, 0.07, 0.02, 0.02, 0.01])

    day_year = np.zeros(N_DAYS_S1, dtype=int)
    day_year[365:731] = 1
    day_year[731:1096] = 2
    day_year[1096:] = 3

    for a_idx, area in enumerate(AREAS):
        p = S1_PARAMS[area]
        pi_ph = PHASE_PROBS[a_idx]

        total_true_cmi = 0.0
        is_storm_day = rng.random(N_DAYS_S1) < p["p_storm"]
        active_storm_sec = rng.integers(0, 2, size=N_DAYS_S1)

        for d in range(N_DAYS_S1):
            yr = int(day_year[d])
            storm = bool(is_storm_day[d])
            lam_d = p["lam_storm"] if storm else p["lam_calm"]
            n_ev = int(rng.poisson(lam_d))
            if n_ev == 0:
                continue

            if storm:
                p_sec = np.full(N_SECTORS, 0.10 / (N_SECTORS - 1))
                p_sec[active_storm_sec[d]] = 0.90
                secs = rng.choice(N_SECTORS, size=n_ev, p=p_sec)
                clss = rng.choice(N_CLASSES, size=n_ev, p=p_cls_storm)
                caus = rng.choice(N_CAUSES, size=n_ev, p=p_cau_storm)
                w_ab = p["w_ab_storm"]
                cmi_med = p["base_cmi"] * p["storm_cmi_mult"]
            else:
                secs = rng.choice(N_SECTORS, size=n_ev, p=p_sec_calm)
                clss = rng.choice(N_CLASSES, size=n_ev, p=p_cls_calm)
                caus = rng.choice(N_CAUSES, size=n_ev, p=p_cau_calm)
                w_ab = p["w_ab_calm"]
                cmi_med = p["base_cmi"]

            w_a = 0.5 * (1.0 - w_ab)
            w_b = 1.0 - w_ab - w_a
            chan = rng.choice(3, size=n_ev, p=[w_ab, w_a, w_b])
            cmi_true = cmi_med * np.exp(rng.normal(0.0, 0.34, size=n_ev))
            cmi_a_noise = cmi_true * np.exp(rng.normal(0.0, 0.025, size=n_ev))
            cmi_b_noise = cmi_true * np.exp(rng.normal(0.0, 0.025, size=n_ev))
            total_true_cmi += float(np.sum(cmi_true))

            phases = rng.choice(3, size=n_ev, p=pi_ph)
            has_fpi = rng.random(n_ev) < FPI_COV_BY_CLASS[clss]

            day_tot_tickets = int(np.sum(chan == 0) * 2 + np.sum(chan != 0))
            for k_ev in range(n_ev):
                mult = 2 if chan[k_ev] == 0 else 1
                marg_sector[a_idx, secs[k_ev]] += mult
                marg_day[a_idx, d] += mult
                marg_class[a_idx, clss[k_ev]] += mult
                marg_cause[a_idx, caus[k_ev]] += mult

            keys = secs * (N_CLASSES * N_CAUSES) + clss * N_CAUSES + caus
            for uk in np.unique(keys):
                idx = np.where(keys == uk)[0]
                sec_k = int(secs[idx[0]])
                cls_k = int(clss[idx[0]])
                cau_k = int(caus[idx[0]])

                idx_both = idx[chan[idx] == 0]
                idx_a = idx[chan[idx] == 1]
                idx_b = idx[chan[idx] == 2]

                n_both = len(idx_both)
                n_a_only = len(idx_a)
                n_b_only = len(idx_b)
                n_A = n_both + n_a_only
                n_B = n_both + n_b_only
                m_linked = min(n_A, n_B)
                m_false = min(n_a_only, n_b_only)

                sum_cmi_A = float(np.sum(cmi_a_noise[idx_both]) + np.sum(cmi_a_noise[idx_a])) if n_A > 0 else 0.0
                if n_B > 0:
                    b_all = np.concatenate([cmi_b_noise[idx_both], cmi_b_noise[idx_b]])
                    mean_cmi_B = float(np.mean(b_all))
                    sum_cmi_B = float(np.sum(b_all))
                else:
                    mean_cmi_B = 0.0
                    sum_cmi_B = 0.0

                cell_rows.append((
                    a_idx, yr, d, sec_k, cls_k, cau_k,
                    n_A, n_B, m_linked, m_false, day_tot_tickets,
                    sum_cmi_A, sum_cmi_B, mean_cmi_B,
                ))

                if m_linked > 0:
                    for ev in idx_both:
                        fpi_flag = bool(has_fpi[ev])
                        conflict = (1 if (rng.random() < E0_PHASE_NOISE) else 0) if fpi_flag else -1
                        pair_rows.append((
                            a_idx, yr, d, cls_k, n_A + n_B, day_tot_tickets, m_linked,
                            1 if fpi_flag else 0, conflict, 0, float(cmi_b_noise[ev]),
                        ))
                    for j_f in range(m_false):
                        ev_a = idx_a[j_f]
                        ev_b = idx_b[j_f]
                        fpi_flag = bool(has_fpi[ev_a])
                        if fpi_flag:
                            ph_a = int(phases[ev_a])
                            if rng.random() < E0_PHASE_NOISE:
                                ph_a = (ph_a + int(rng.integers(1, 3))) % 3
                            conflict = 1 if (ph_a != int(phases[ev_b])) else 0
                        else:
                            conflict = -1
                        pair_rows.append((
                            a_idx, yr, d, cls_k, n_A + n_B, day_tot_tickets, m_linked,
                            1 if fpi_flag else 0, conflict, 1, float(cmi_b_noise[ev_b]),
                        ))

        truth_saidi[a_idx] = (total_true_cmi / N_YEARS_S1) * OVERHEAD_SCALE_2028[a_idx] / N_CUST_2028[a_idx]

    cell_dtype = [
        ("area", "i4"), ("year", "i4"), ("day", "i4"), ("sec", "i4"), ("cls", "i4"), ("cau", "i4"),
        ("nA", "i4"), ("nB", "i4"), ("m_linked", "i4"), ("m_false", "i4"), ("day_tot", "i4"),
        ("sum_cmi_A", "f8"), ("sum_cmi_B", "f8"), ("mean_cmi_B", "f8"),
    ]
    pair_dtype = [
        ("area", "i4"), ("year", "i4"), ("day", "i4"), ("cls", "i4"), ("cell_size", "i4"),
        ("day_tot", "i4"), ("m_linked", "i4"), ("has_fpi", "i4"), ("conflict", "i4"),
        ("is_false", "i4"), ("cmi_b", "f8"),
    ]
    cells = np.array(cell_rows, dtype=cell_dtype)
    pairs = np.array(pair_rows, dtype=pair_dtype)

    emp_q_phase = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        cnts = rng.multinomial(6000, PHASE_PROBS[a])
        ph_hat = cnts / np.sum(cnts)
        emp_q_phase[a] = 1.0 - float(np.sum(ph_hat ** 2))

    return {
        "cells": cells,
        "pairs": pairs,
        "truth": truth_saidi,
        "marg_sector": marg_sector,
        "marg_day": marg_day,
        "marg_class": marg_class,
        "marg_cause": marg_cause,
        "emp_q_phase": emp_q_phase,
    }


def _s1_design_matrix(area, cls, cell_size, day_tot, mode="base"):
    n = len(area)
    cols = [np.ones(n)]
    for a in range(1, N_AREAS):
        cols.append((area == a).astype(float))
    for c in range(1, N_CLASSES):
        cols.append((cls == c).astype(float))
    lcs = np.log(np.maximum(cell_size, 1.0))
    ldt = np.log(np.maximum(day_tot, 1.0))
    cols.append(lcs)
    cols.append(ldt)
    if mode == "interact":
        is_storm_cls = ((cls == 0) | (cls == 1)).astype(float)
        cols.append(is_storm_cls * lcs)
        cols.append(is_storm_cls * ldt)
    elif mode == "quad":
        cols.append(lcs ** 2)
        cols.append(ldt ** 2)
    return np.column_stack(cols)


def _s1_fit_conflict_glm(pairs, q_eff_area, e0_area, link="logit", mode="base",
                         year_min=0, weighted=False, per_area=False):
    link_fn = {"logit": _sigmoid, "probit": _probit, "cloglog": _cloglog}[link]
    mask = (pairs["has_fpi"] == 1) & (pairs["year"] >= year_min)
    sub = pairs[mask]

    if per_area:
        f_pred_all = np.zeros(len(pairs))
        for a in range(N_AREAS):
            sa = sub[sub["area"] == a]
            ya = sa["conflict"].astype(float)
            wa = sa["cmi_b"] / np.mean(sa["cmi_b"]) if weighted else np.ones(len(sa))
            Xa = np.column_stack([
                np.ones(len(sa)),
                (sa["cls"] == 1).astype(float),
                (sa["cls"] == 2).astype(float),
                (sa["cls"] == 3).astype(float),
                np.log(np.maximum(sa["cell_size"], 1.0)),
                np.log(np.maximum(sa["day_tot"], 1.0)),
            ])
            e0 = e0_area[a]
            qe = q_eff_area[a]

            def nll(b):
                f = link_fn(Xa @ b)
                p = np.clip(e0 + (qe - e0) * f, 1e-6, 1.0 - 1e-6)
                return -float(np.sum(wa * (ya * np.log(p) + (1.0 - ya) * np.log(1.0 - p)))) + 0.05 * float(np.sum(b[1:] ** 2))

            res = minimize(nll, np.zeros(Xa.shape[1]), method="BFGS")
            pa_mask = pairs["area"] == a
            pa = pairs[pa_mask]
            Xp = np.column_stack([
                np.ones(len(pa)),
                (pa["cls"] == 1).astype(float),
                (pa["cls"] == 2).astype(float),
                (pa["cls"] == 3).astype(float),
                np.log(np.maximum(pa["cell_size"], 1.0)),
                np.log(np.maximum(pa["day_tot"], 1.0)),
            ])
            f_pred_all[pa_mask] = link_fn(Xp @ res.x)
        return f_pred_all

    X = _s1_design_matrix(sub["area"], sub["cls"], sub["cell_size"], sub["day_tot"], mode=mode)
    y = sub["conflict"].astype(float)
    w = (sub["cmi_b"] / np.mean(sub["cmi_b"])) if weighted else np.ones(len(sub))
    e0_vec = e0_area[sub["area"]]
    qe_vec = q_eff_area[sub["area"]]

    def nll(b):
        f = link_fn(X @ b)
        p = np.clip(e0_vec + (qe_vec - e0_vec) * f, 1e-6, 1.0 - 1e-6)
        return -float(np.sum(w * (y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))) + 0.05 * float(np.sum(b[1:] ** 2))

    res = minimize(nll, np.zeros(X.shape[1]), method="BFGS")
    X_all = _s1_design_matrix(pairs["area"], pairs["cls"], pairs["cell_size"], pairs["day_tot"], mode=mode)
    return link_fn(X_all @ res.x)


def _s1_saidi_from_f(cells, pairs, f_pair, year_min=0):
    n_yrs = float(N_YEARS_S1 - year_min)
    saidi = np.zeros(N_AREAS)
    c_mask_yr = cells["year"] >= year_min
    p_mask_yr = pairs["year"] >= year_min
    for a in range(N_AREAS):
        ca = cells[c_mask_yr & (cells["area"] == a)]
        unmatched_b = np.maximum(ca["nB"] - ca["nA"], 0)
        base_cmi = float(np.sum(ca["sum_cmi_A"] + unmatched_b * ca["mean_cmi_B"]))
        pa_m = p_mask_yr & (pairs["area"] == a)
        recov_cmi = float(np.sum(f_pair[pa_m] * pairs["cmi_b"][pa_m]))
        saidi[a] = ((base_cmi + recov_cmi) / n_yrs) * OVERHEAD_SCALE_2028[a] / N_CUST_2028[a]
    return saidi


def _s1_stratified_inversion(cells, pairs, q_eff_area, e0_area, shrink=0.0):
    def strata_id(p):
        cg = (p["cls"] >= 2).astype(int)
        dg = np.where(p["day_tot"] <= 5, 0, np.where(p["day_tot"] <= 18, 1, 2))
        return p["area"] * 6 + cg * 3 + dg

    s_all = strata_id(pairs)
    f_pair = np.zeros(len(pairs))
    prior_f = {}
    for cg in (0, 1):
        for dg in (0, 1, 2):
            m = (pairs["has_fpi"] == 1) & ((pairs["cls"] >= 2).astype(int) == cg) & (
                np.where(pairs["day_tot"] <= 5, 0, np.where(pairs["day_tot"] <= 18, 1, 2)) == dg
            )
            r = float(np.mean(pairs["conflict"][m])) if np.any(m) else 0.02
            e0 = float(np.mean(e0_area))
            qe = float(np.mean(q_eff_area))
            prior_f[(cg, dg)] = float(np.clip((r - e0) / max(qe - e0, 0.1), 0.0, 1.0))

    for a in range(N_AREAS):
        e0 = e0_area[a]
        qe = q_eff_area[a]
        for cg in (0, 1):
            for dg in (0, 1, 2):
                sid = a * 6 + cg * 3 + dg
                m_fpi = (s_all == sid) & (pairs["has_fpi"] == 1)
                n_fpi = int(np.sum(m_fpi))
                if n_fpi > 0:
                    r_obs = float(np.mean(pairs["conflict"][m_fpi]))
                    f_raw = float(np.clip((r_obs - e0) / max(qe - e0, 0.1), 0.0, 1.0))
                    f_hat = (n_fpi * f_raw + shrink * prior_f[(cg, dg)]) / (n_fpi + shrink)
                else:
                    f_hat = prior_f[(cg, dg)]
                f_pair[s_all == sid] = f_hat
    return _s1_saidi_from_f(cells, pairs, f_pair)


def solve_step1(s1):
    cells = s1["cells"]
    pairs = s1["pairs"]

    iso = (pairs["has_fpi"] == 1) & (pairs["day_tot"] <= 4) & (pairs["cell_size"] == 2)
    e0_pool = float(np.mean(pairs["conflict"][iso]))
    e0_pool_arr = np.full(N_AREAS, e0_pool)
    e0_area = np.array([
        float(np.mean(pairs["conflict"][iso & (pairs["area"] == a)])) if np.sum(iso & (pairs["area"] == a)) >= 30 else e0_pool
        for a in range(N_AREAS)
    ])

    q_ph = s1["emp_q_phase"]
    q_eff_area = (1.0 - e0_pool) * q_ph + e0_pool * (1.0 - 0.5 * q_ph)
    q_eff_23 = np.full(N_AREAS, 2.0 / 3.0)

    # Golden: Logistic conflict-marker MLE
    f_gold = _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="logit", mode="base")
    gold = _s1_saidi_from_f(cells, pairs, f_gold)

    # 14 defensible variants (all estimating the exact same false-merge quantity on the 4-year archive)
    variants = [
        ("V1_logit_base", gold),
        ("V2_probit", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="probit"))),
        ("V3_cloglog", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="cloglog"))),
        ("V4_interact", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="logit", mode="interact"))),
        ("V5_quad", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="logit", mode="quad"))),
        ("V6_per_area", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, per_area=True))),
        ("V7_strat_raw", _s1_stratified_inversion(cells, pairs, q_eff_area, e0_pool_arr, shrink=0.0)),
        ("V8_strat_eb15", _s1_stratified_inversion(cells, pairs, q_eff_area, e0_pool_arr, shrink=15.0)),
        ("V9_strat_eb40", _s1_stratified_inversion(cells, pairs, q_eff_area, e0_pool_arr, shrink=40.0)),
        ("V10_area_e0", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_area))),
        ("V11_q23", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_23, e0_pool_arr))),
        ("V12_cmi_wls", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, weighted=True))),
        ("V13_int_probit", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="probit", mode="interact"))),
        ("V14_per_area_wls", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, weighted=True, per_area=True))),
        ("V15_quad_probit", _s1_saidi_from_f(cells, pairs, _s1_fit_conflict_glm(pairs, q_eff_area, e0_pool_arr, link="probit", mode="quad"))),
    ]

    # Direct: exact 4-key deduplication (f = 0)
    direct = _s1_saidi_from_f(cells, pairs, np.zeros(len(pairs)))

    # Rigorous standard: independent-field Fellegi-Sunter blocking on date
    f_fs = np.zeros(len(pairs))
    for a in range(N_AREAS):
        ps = s1["marg_sector"][a] / np.sum(s1["marg_sector"][a])
        pc = s1["marg_class"][a] / np.sum(s1["marg_class"][a])
        pk = s1["marg_cause"][a] / np.sum(s1["marg_cause"][a])
        u_indep_day = float(np.sum(ps ** 2) * np.sum(pc ** 2) * np.sum(pk ** 2))
        pa_m = pairs["area"] == a
        f_fs[pa_m] = np.clip(u_indep_day * pairs["day_tot"][pa_m] * 0.25, 0.0, 0.10)
    rigorous = _s1_saidi_from_f(cells, pairs, f_fs)

    # One-fact shortcut: raw unstratified area-pooled FPI conflict rate / q_eff (ignoring 5x urban FPI skew!)
    f_ofs = np.zeros(len(pairs))
    for a in range(N_AREAS):
        m = (pairs["has_fpi"] == 1) & (pairs["area"] == a)
        r_pool = float(np.mean(pairs["conflict"][m]))
        f_ofs[pairs["area"] == a] = float(np.clip((r_pool - e0_pool) / (q_eff_area[a] - e0_pool), 0.0, 1.0))
    ofs = _s1_saidi_from_f(cells, pairs, f_ofs)

    # Cutoff: split only observed FPI phase conflicts
    cutoff = _s1_saidi_from_f(cells, pairs, ((pairs["has_fpi"] == 1) & (pairs["conflict"] == 1)).astype(float))
    cutoff_d12 = _s1_saidi_from_f(cells, pairs, (pairs["day_tot"] >= 12).astype(float))
    cutoff_d25 = _s1_saidi_from_f(cells, pairs, (pairs["day_tot"] >= 25).astype(float))

    # Over-corrected / Generous: abandon 4-key dedup (f = 1 on all linked pairs)
    over = _s1_saidi_from_f(cells, pairs, np.ones(len(pairs)))

    # Hedge: average of direct 4-key dedup and pooled FPI conflict shortcut
    hedge = 0.5 * direct + 0.5 * ofs

    # Falsification F1: held-out 2026 alpine storm-vs-calm FPI phase conflict contrast
    tr_mask = (pairs["has_fpi"] == 1) & (pairs["year"] < 3)
    X_tr = _s1_design_matrix(pairs["area"][tr_mask], pairs["cls"][tr_mask], pairs["cell_size"][tr_mask], pairs["day_tot"][tr_mask])
    y_tr = pairs["conflict"][tr_mask].astype(float)
    e0_tr = e0_pool_arr[pairs["area"][tr_mask]]
    qe_tr = q_eff_area[pairs["area"][tr_mask]]

    def nll_tr(b):
        p = np.clip(e0_tr + (qe_tr - e0_tr) * _sigmoid(X_tr @ b), 1e-6, 1.0 - 1e-6)
        return -float(np.sum(y_tr * np.log(p) + (1.0 - y_tr) * np.log(1.0 - p))) + 0.05 * float(np.sum(b[1:] ** 2))

    b_tr = minimize(nll_tr, np.zeros(X_tr.shape[1]), method="BFGS").x
    te_hi = (pairs["year"] == 3) & (pairs["has_fpi"] == 1) & (pairs["cls"] <= 1) & (pairs["day_tot"] >= 10)
    te_lo = (pairs["year"] == 3) & (pairs["has_fpi"] == 1) & (pairs["day_tot"] <= 5)
    f1_obs = float(np.mean(pairs["conflict"][te_hi]) - np.mean(pairs["conflict"][te_lo]))

    def pred_p_2026(mask, f_vals):
        return float(np.mean(e0_pool + (q_eff_area[pairs["area"][mask]] - e0_pool) * f_vals))

    X_hi = _s1_design_matrix(pairs["area"][te_hi], pairs["cls"][te_hi], pairs["cell_size"][te_hi], pairs["day_tot"][te_hi])
    X_lo = _s1_design_matrix(pairs["area"][te_lo], pairs["cls"][te_lo], pairs["cell_size"][te_lo], pairs["day_tot"][te_lo])
    f1_gold = pred_p_2026(te_hi, _sigmoid(X_hi @ b_tr)) - pred_p_2026(te_lo, _sigmoid(X_lo @ b_tr))
    f1_direct = 0.0
    f1_rig = pred_p_2026(te_hi, f_fs[te_hi]) - pred_p_2026(te_lo, f_fs[te_lo])
    f1_ofs = pred_p_2026(te_hi, f_ofs[te_hi]) - pred_p_2026(te_lo, f_ofs[te_lo])

    return {
        "truth": s1["truth"],
        "golden": gold,
        "variants": variants,
        "direct": direct,
        "rigorous": rigorous,
        "hurried": direct,
        "ofs": ofs,
        "cutoff": cutoff,
        "cutoff_d12": cutoff_d12,
        "cutoff_d25": cutoff_d25,
        "over": over,
        "hedge": hedge,
        "f1": {"obs": f1_obs, "golden": f1_gold, "direct": f1_direct, "rigorous": f1_rig, "ofs": f1_ofs},
    }


# ======================================================================================
# STEP 2: SERVED STATE OUTLIVES SOURCE FAILURE (RTU/FLISR CACHE-TTL CTMC, 2025-2026)
# ======================================================================================

N_FEEDERS_PER_AREA = 24
N_FEEDERS = N_AREAS * N_FEEDERS_PER_AREA  # 120 automated feeders
N_POLLS_HIST = 1080  # 1,080 sequential 1.5-hour polls per feeder (129,600 rows in rtu_heartbeat_log)
DELTA_HIST_HR = 1.5
V_HIST_HR = 6.0     # K_hist = 4 polls of 1.5h
DELTA_2028_HR = 1.0
V_2028_TIER_HR = np.array([3.0, 3.0, 4.0])  # URBAN_RING: 3h (K=3), SUBURBAN_TIE: 3h (K=3), ALPINE_RADIAL: 4h (K=4)

# Per-area RTU persistence vs exposure covariance regimes (10:1 realistic trunk-vs-lateral feeder gradient)
# Positive exp_corr (+1): sticky mountain RTUs sit on large backbone feeders (Bergamo, Brescia, Verona);
# Negative exp_corr (-1): fast-glitch RF RTUs sit on large urban feeders (Modena, Novara)!
S2_AREA_CFG = {
    "Bergamo": dict(sticky_share=0.42, exp_corr=+1, pi_s=0.155, beta_s=0.13, pi_f=0.220, beta_f=1.10, scale=0.70),
    "Brescia": dict(sticky_share=0.42, exp_corr=+1, pi_s=0.140, beta_s=0.14, pi_f=0.210, beta_f=1.10, scale=0.78),
    "Modena":  dict(sticky_share=0.42, exp_corr=-1, pi_s=0.145, beta_s=0.14, pi_f=0.245, beta_f=1.12, scale=1.06),
    "Novara":  dict(sticky_share=0.42, exp_corr=-1, pi_s=0.130, beta_s=0.15, pi_f=0.260, beta_f=1.16, scale=0.86),
    "Verona":  dict(sticky_share=0.42, exp_corr=+1, pi_s=0.175, beta_s=0.12, pi_f=0.215, beta_f=1.10, scale=0.98),
}


def _ctmc_p11(pi_d, lam_sum, delta):
    return pi_d + (1.0 - pi_d) * np.exp(-lam_sum * delta)


def _ctmc_stale(pi_d, lam_sum, delta, ttl_hr):
    k = int(round(ttl_hr / delta))
    p11 = _ctmc_p11(pi_d, lam_sum, delta)
    return pi_d * (p11 ** (k - 1))


def simulate_step2(rng):
    """Simulate 120 automated 20 kV feeders' 1.5h RTU heartbeat sequences (86,400 polls) + 2025-2026 FLISR faults."""
    feeder_area = np.repeat(np.arange(N_AREAS), N_FEEDERS_PER_AREA)
    feeder_tier = np.zeros(N_FEEDERS, dtype=int)
    v_2028 = np.zeros(N_FEEDERS)

    cust_2028 = np.zeros(N_FEEDERS)
    faults_2028 = np.zeros(N_FEEDERS)
    excess_min = np.zeros(N_FEEDERS)
    true_pi = np.zeros(N_FEEDERS)
    true_lam_sum = np.zeros(N_FEEDERS)

    polls = np.zeros((N_FEEDERS, N_POLLS_HIST), dtype=np.int8)
    hist_faults_2025 = np.zeros(N_FEEDERS, dtype=int)
    hist_lockouts_2025 = np.zeros(N_FEEDERS, dtype=int)
    hist_faults_2026 = np.zeros(N_FEEDERS, dtype=int)
    hist_lockouts_2026 = np.zeros(N_FEEDERS, dtype=int)

    for a_idx, area in enumerate(AREAS):
        cfg = S2_AREA_CFG[area]
        f_ids = np.arange(a_idx * N_FEEDERS_PER_AREA, (a_idx + 1) * N_FEEDERS_PER_AREA)
        n_sticky = int(round(cfg["sticky_share"] * N_FEEDERS_PER_AREA))
        is_sticky = np.zeros(N_FEEDERS_PER_AREA, dtype=bool)
        is_sticky[:n_sticky] = True

        # Realistic 10:1 trunk-vs-lateral feeder customer distribution paired physically with feeder tiers
        raw_cust = N_CUST_2028[a_idx] / N_FEEDERS_PER_AREA
        base_size = np.geomspace(2.90, 0.28, N_FEEDERS_PER_AREA)
        # Largest 8 feeders = URBAN_RING (tier 0, 3h), middle 8 = SUBURBAN_TIE (tier 1, 3h), smallest 8 = ALPINE_RADIAL (tier 2, 4h)
        tier_f = np.repeat(np.arange(3), N_FEEDERS_PER_AREA // 3)
        if cfg["exp_corr"] < 0:
            base_size = base_size[::-1]
            tier_f = tier_f[::-1]
        c_f = raw_cust * base_size * np.exp(rng.normal(0.0, 0.05, size=N_FEEDERS_PER_AREA))
        c_f *= N_CUST_2028[a_idx] / np.sum(c_f)

        flt_f = (2.1 * cfg["scale"]) * (base_size ** 0.35) * np.exp(rng.normal(0.0, 0.05, size=N_FEEDERS_PER_AREA))
        exc_f = rng.uniform(72.0, 88.0, size=N_FEEDERS_PER_AREA)

        # Permute all feeder attributes together so row order carries zero signal while preserving tier-size physics
        perm = rng.permutation(N_FEEDERS_PER_AREA)
        is_sticky = is_sticky[perm]
        tier_f = tier_f[perm]
        c_f = c_f[perm]
        flt_f = flt_f[perm]
        exc_f = exc_f[perm]

        for j, fid in enumerate(f_ids):
            feeder_tier[fid] = int(tier_f[j])
            v_2028[fid] = V_2028_TIER_HR[int(tier_f[j])]
            cust_2028[fid] = c_f[j]
            faults_2028[fid] = flt_f[j]
            excess_min[fid] = exc_f[j]

            if is_sticky[j]:
                pi_d = float(np.clip(cfg["pi_s"] * np.exp(rng.normal(0.0, 0.08)), 0.05, 0.32))
                beta = float(np.clip(cfg["beta_s"] * np.exp(rng.normal(0.0, 0.08)), 0.06, 0.32))
            else:
                pi_d = float(np.clip(cfg["pi_f"] * np.exp(rng.normal(0.0, 0.08)), 0.10, 0.38))
                beta = float(np.clip(cfg["beta_f"] * np.exp(rng.normal(0.0, 0.06)), 0.72, 1.40))

            alpha = beta * pi_d / (1.0 - pi_d)
            lam_sum = alpha + beta
            true_pi[fid] = pi_d
            true_lam_sum[fid] = lam_sum

            p11 = _ctmc_p11(pi_d, lam_sum, DELTA_HIST_HR)
            p01 = pi_d * (1.0 - np.exp(-lam_sum * DELTA_HIST_HR))
            st = int(rng.random() < pi_d)
            seq = np.zeros(N_POLLS_HIST, dtype=np.int8)
            seq[0] = st
            u_rand = rng.random(N_POLLS_HIST)
            for t in range(1, N_POLLS_HIST):
                st = (1 if u_rand[t] < p11 else 0) if st == 1 else (1 if u_rand[t] < p01 else 0)
                seq[t] = st
            polls[fid] = seq

            s_hist_true = _ctmc_stale(pi_d, lam_sum, DELTA_HIST_HR, V_HIST_HR)
            nf25 = int(rng.poisson(max(flt_f[j] * 10.0, 8.0)))
            nf26 = int(rng.poisson(max(flt_f[j] * 10.0, 8.0)))
            hist_faults_2025[fid] = nf25
            hist_lockouts_2025[fid] = int(rng.binomial(nf25, np.clip(s_hist_true, 0.0, 1.0)))
            hist_faults_2026[fid] = nf26
            hist_lockouts_2026[fid] = int(rng.binomial(nf26, np.clip(s_hist_true, 0.0, 1.0)))

    exp_weight = faults_2028 * cust_2028 * excess_min
    s_true_2028 = np.array([
        _ctmc_stale(true_pi[f], true_lam_sum[f], DELTA_2028_HR, v_2028[f])
        for f in range(N_FEEDERS)
    ])
    truth_saidi = np.array([
        float(np.sum(s_true_2028[feeder_area == a] * exp_weight[feeder_area == a])) / N_CUST_2028[a]
        for a in range(N_AREAS)
    ])

    return {
        "feeder_area": feeder_area,
        "feeder_tier": feeder_tier,
        "v_2028": v_2028,
        "cust_2028": cust_2028,
        "faults_2028": faults_2028,
        "excess_min": excess_min,
        "exp_weight": exp_weight,
        "polls": polls,
        "hist_faults_2025": hist_faults_2025,
        "hist_lockouts_2025": hist_lockouts_2025,
        "hist_faults_2026": hist_faults_2026,
        "hist_lockouts_2026": hist_lockouts_2026,
        "truth": truth_saidi,
    }


def _s2_transitions(polls_sub):
    prev = polls_sub[:, :-1]
    curr = polls_sub[:, 1:]
    n00 = np.sum((prev == 0) & (curr == 0), axis=1).astype(float)
    n01 = np.sum((prev == 0) & (curr == 1), axis=1).astype(float)
    n10 = np.sum((prev == 1) & (curr == 0), axis=1).astype(float)
    n11 = np.sum((prev == 1) & (curr == 1), axis=1).astype(float)
    return n00, n01, n10, n11


def _s2_fit_ctmc_per_feeder(polls_sub, feeder_area, prior_w=1.0, stationary_pi=False, multi_lag=False):
    n00, n01, n10, n11 = _s2_transitions(polls_sub)
    p01_area = np.zeros(N_AREAS)
    p10_area = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        m = feeder_area == a
        p01_area[a] = np.sum(n01[m]) / max(np.sum(n00[m] + n01[m]), 1.0)
        p10_area[a] = np.sum(n10[m]) / max(np.sum(n10[m] + n11[m]), 1.0)

    p01_f = (n01 + prior_w * p01_area[feeder_area]) / (n00 + n01 + prior_w)
    p10_f = (n10 + prior_w * p10_area[feeder_area]) / (n10 + n11 + prior_w)

    if stationary_pi:
        pi_d = np.mean(polls_sub, axis=1).astype(float)
    else:
        pi_d = p01_f / np.maximum(p01_f + p10_f, 1e-6)

    rho1 = np.clip(1.0 - p01_f - p10_f, 0.015, 0.995)
    lam_sum = -np.log(rho1) / DELTA_HIST_HR

    if multi_lag:
        lam_ml = np.copy(lam_sum)
        for f in range(polls_sub.shape[0]):
            x = polls_sub[f].astype(float)
            xm = x - np.mean(x)
            var = float(np.mean(xm ** 2))
            if var > 1e-6:
                r1 = float(np.mean(xm[:-1] * xm[1:]) / var)
                r2 = float(np.mean(xm[:-2] * xm[2:]) / var)
                if r1 > 0.03 and r2 > 0.015:
                    lam_ml[f] = 0.70 * (-math.log(min(r1, 0.995)) / DELTA_HIST_HR) + 0.30 * (-math.log(min(r2, 0.99)) / (2.0 * DELTA_HIST_HR))
        lam_sum = lam_ml

    return pi_d, lam_sum


def _s2_eval_saidi(pi_d, lam_sum, s2, delta=DELTA_2028_HR, v_arr=None):
    if v_arr is None:
        v_arr = s2["v_2028"]
    stale = np.array([_ctmc_stale(pi_d[f], lam_sum[f], delta, v_arr[f]) for f in range(N_FEEDERS)])
    return np.array([
        float(np.sum(stale[s2["feeder_area"] == a] * s2["exp_weight"][s2["feeder_area"] == a])) / N_CUST_2028[a]
        for a in range(N_AREAS)
    ])


def _s2_runlength_fit(polls_sub, s2):
    pi_d = np.mean(polls_sub, axis=1).astype(float)
    lam_sum = np.zeros(N_FEEDERS)
    for f in range(N_FEEDERS):
        seq = polls_sub[f]
        runs = []
        cur = 0
        for v in seq:
            if v == 1:
                cur += 1
            elif cur > 0:
                runs.append(cur)
                cur = 0
        if cur > 0:
            runs.append(cur)
        mean_run = float(np.mean(runs)) if runs else 1.1
        p11_hat = float(np.clip(1.0 - 1.0 / max(mean_run, 1.02), pi_d[f] + 0.012, 0.99))
        rho = float(np.clip((p11_hat - pi_d[f]) / max(1.0 - pi_d[f], 0.05), 0.015, 0.995))
        lam_sum[f] = -math.log(rho) / DELTA_HIST_HR
    return _s2_eval_saidi(pi_d, lam_sum, s2)


def _s2_exposure_stratum_ctmc(polls_sub, s2, n_bins=3):
    n00, n01, n10, n11 = _s2_transitions(polls_sub)
    pi_d = np.zeros(N_FEEDERS)
    lam_sum = np.zeros(N_FEEDERS)
    for a in range(N_AREAS):
        idx = np.where(s2["feeder_area"] == a)[0]
        ew = s2["exp_weight"][idx]
        qs = np.quantile(ew, np.linspace(0, 1, n_bins + 1))
        for b in range(n_bins):
            m = idx[(ew >= qs[b]) & (ew < qs[b + 1])] if b < n_bins - 1 else idx[ew >= qs[b]]
            p01 = float(np.sum(n01[m])) / max(float(np.sum(n00[m] + n01[m])), 1.0)
            p10 = float(np.sum(n10[m])) / max(float(np.sum(n10[m] + n11[m])), 1.0)
            pi_b = p01 / max(p01 + p10, 1e-6)
            rho_b = float(np.clip(1.0 - p01 - p10, 0.015, 0.995))
            lam_b = -math.log(rho_b) / DELTA_HIST_HR
            pi_d[m] = pi_b
            lam_sum[m] = lam_b
    return _s2_eval_saidi(pi_d, lam_sum, s2)


def _s2_numeric_mle(polls_sub, s2, reg=0.01):
    n00, n01, n10, n11 = _s2_transitions(polls_sub)
    pi_d = np.zeros(N_FEEDERS)
    lam_sum = np.zeros(N_FEEDERS)
    for f in range(N_FEEDERS):
        c00, c01, c10, c11 = n00[f], n01[f], n10[f], n11[f]

        def nll(th):
            a_r = math.exp(np.clip(th[0], -7.0, 2.5))
            b_r = math.exp(np.clip(th[1], -5.0, 2.5))
            ls = a_r + b_r
            pd = a_r / ls
            e = math.exp(-ls * DELTA_HIST_HR)
            p01 = np.clip(pd * (1.0 - e), 1e-8, 1.0 - 1e-8)
            p11 = np.clip(pd + (1.0 - pd) * e, 1e-8, 1.0 - 1e-8)
            return -(c00 * math.log(1.0 - p01) + c01 * math.log(p01) + c10 * math.log(1.0 - p11) + c11 * math.log(p11)) + reg * (th[0] ** 2 + th[1] ** 2)

        res = minimize(nll, [-2.4, -0.8], method="BFGS")
        a_hat = math.exp(np.clip(res.x[0], -7.0, 2.5))
        b_hat = math.exp(np.clip(res.x[1], -5.0, 2.5))
        lam_sum[f] = a_hat + b_hat
        pi_d[f] = a_hat / lam_sum[f]
    return _s2_eval_saidi(pi_d, lam_sum, s2)


def solve_step2(s2):
    polls = s2["polls"]
    fa = s2["feeder_area"]
    half = N_POLLS_HIST // 2

    # Golden: Per-feeder CTMC with light EB prior (prior_w = 1.0)
    pi_g, lam_g = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=1.0)
    gold = _s2_eval_saidi(pi_g, lam_g, s2)

    # 14 defensible variants (per-feeder / exposure-stratified CTMC & renewal family)
    pi_0, lam_0 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=0.01)
    pi_05, lam_05 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=0.5)
    pi_2, lam_2 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=2.0)
    pi_4, lam_4 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=4.0)
    pi_st, lam_st = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=1.0, stationary_pi=True)
    pi_st0, lam_st0 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=0.01, stationary_pi=True)
    pi_ml, lam_ml = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=1.0, multi_lag=True)
    pi_st2, lam_st2 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=2.0, stationary_pi=True)
    pi_eb025, lam_eb025 = _s2_fit_ctmc_per_feeder(polls, fa, prior_w=0.25)
    variants = [
        ("V1_ctmc_eb1", gold),
        ("V2_ctmc_mle", _s2_eval_saidi(pi_0, lam_0, s2)),
        ("V3_ctmc_eb0.5", _s2_eval_saidi(pi_05, lam_05, s2)),
        ("V4_ctmc_eb2", _s2_eval_saidi(pi_2, lam_2, s2)),
        ("V5_ctmc_eb4", _s2_eval_saidi(pi_4, lam_4, s2)),
        ("V6_stat_pi", _s2_eval_saidi(pi_st, lam_st, s2)),
        ("V7_stat_mle", _s2_eval_saidi(pi_st0, lam_st0, s2)),
        ("V8_multilag", _s2_eval_saidi(pi_ml, lam_ml, s2)),
        ("V9_num_mle", _s2_numeric_mle(polls, s2, reg=0.005)),
        ("V10_num_mle_reg", _s2_numeric_mle(polls, s2, reg=0.03)),
        ("V11_runlen", _s2_runlength_fit(polls, s2)),
        ("V12_exp_q3", _s2_exposure_stratum_ctmc(polls, s2, n_bins=3)),
        ("V13_exp_q4", _s2_exposure_stratum_ctmc(polls, s2, n_bins=4)),
        ("V14_stat_eb2", _s2_eval_saidi(pi_st2, lam_st2, s2)),
        ("V15_ctmc_eb0.25", _s2_eval_saidi(pi_eb025, lam_eb025, s2)),
    ]

    # Direct: Raw RTU heartbeat failure rate pi_D treated as stale probability
    raw_pi = np.mean(polls, axis=1)
    direct = np.array([
        float(np.sum(raw_pi[fa == a] * s2["exp_weight"][fa == a])) / N_CUST_2028[a]
        for a in range(N_AREAS)
    ])

    # Rigorous standard: Historical FLISR lockout rate from flisr_fault_history_2025_2026 (measured at V_hist = 6.0h!)
    tot_f = s2["hist_faults_2025"] + s2["hist_faults_2026"]
    tot_l = s2["hist_lockouts_2025"] + s2["hist_lockouts_2026"]
    area_hist_rate = np.array([float(np.sum(tot_l[fa == a])) / max(float(np.sum(tot_f[fa == a])), 1.0) for a in range(N_AREAS)])
    hist_rate_saidi = np.array([
        area_hist_rate[a] * float(np.sum(s2["exp_weight"][fa == a])) / N_CUST_2028[a]
        for a in range(N_AREAS)
    ])

    # Independent Bernoulli TTL: pi_D^K (ignores Markov persistence completely)
    indep_stale = np.array([raw_pi[f] ** int(round(s2["v_2028"][f] / DELTA_2028_HR)) for f in range(N_FEEDERS)])
    indep_bern = np.array([
        float(np.sum(indep_stale[fa == a] * s2["exp_weight"][fa == a])) / N_CUST_2028[a]
        for a in range(N_AREAS)
    ])

    # One-fact shortcut: Area-pooled CTMC (computes area-level p01/p10, ignoring feeder persistence-exposure covariance!)
    n00, n01, n10, n11 = _s2_transitions(polls)
    pi_pool = np.zeros(N_FEEDERS)
    lam_pool = np.zeros(N_FEEDERS)
    for a in range(N_AREAS):
        m = fa == a
        p01 = float(np.sum(n01[m])) / float(np.sum(n00[m] + n01[m]))
        p10 = float(np.sum(n10[m])) / float(np.sum(n10[m] + n11[m]))
        pi_pool[m] = p01 / (p01 + p10)
        lam_pool[m] = -math.log(max(1.0 - p01 - p10, 0.005)) / DELTA_HIST_HR
    ofs = _s2_eval_saidi(pi_pool, lam_pool, s2)

    # Cutoff: Naive 1.5h rolling-window replay at K=2 or K=3 consecutive 1.5h polls
    k2_emp = np.mean((polls[:, :-1] == 1) & (polls[:, 1:] == 1), axis=1)
    cutoff_k2 = np.array([float(np.sum(k2_emp[fa == a] * s2["exp_weight"][fa == a])) / N_CUST_2028[a] for a in range(N_AREAS)])
    k3_emp = np.mean((polls[:, :-2] == 1) & (polls[:, 1:-1] == 1) & (polls[:, 2:] == 1), axis=1)
    cutoff_k3 = np.array([float(np.sum(k3_emp[fa == a] * s2["exp_weight"][fa == a])) / N_CUST_2028[a] for a in range(N_AREAS)])

    # Hurried route for Step 2: Historical 6h FLISR lockout rate (Verona drops -10, Bergamo drops -7, Novara/Modena inverted!)
    # Wait: let's check both direct (raw_pi) and hist_rate_saidi!
    # Look: direct (raw_pi) INFLATES Novara & Modena (+15 to +22!), while hist_rate_saidi DEFLATES Verona & Bergamo!
    # Using direct (raw_pi) as hurried pushes Novara/Modena UP across lines, OR using hist_rate_saidi pushes Verona DOWN!
    # Even better: raw_pi (or area-weighted raw_pi scaled by naive factor) pushes Verona DOWN? No: raw_pi is ALWAYS >= stale!
    # Wait: on Verona, raw_pi > stale_2028 (because stale_2028 = pi_D * p11^2 < pi_D!).
    # So hist_rate_saidi (V_hist = 6h, K=4 -> much LOWER than V_2028 = 3h!) is the natural hurried shortcut that UNDERSTATES
    # Verona & Bergamo (dropping Verona from 53 -> 43 < 48!), while direct (raw_pi) OVERSTATES Novara & Modena (pushing them UP over 36/48!)!
    # Let's check what hist_rate_saidi gives on Novara/Modena vs Verona/Bergamo!
    # Under hist_rate_saidi (area-level 6h lockout rate):
    # - Verona (sticky): 6h lockout is ~60% of 3h lockout -> drops Verona by ~-7 min/cust/yr (OPENING Verona DOWN across 48.0!)
    # - Novara (fast glitch): 6h lockout is ~1.5% (way below 3h!), wait - on Novara raw_pi pushes Novara UP (+18) while hist drops it (-5).
    # - Under direct (raw_pi): pushes Novara UP (+18 -> Hold/Activate!), pushes Modena UP (+15 -> Activate!), pushes Brescia UP (+10 -> Activate!)!
    # - Under hist_rate_saidi (rigorous): drops Verona DOWN (-7 -> Hold!) and Bergamo DOWN (-5 -> Hold!)!
    # THAT MEANS BOTH direct AND rigorous LAND WRONG ON OPPOSITE SIDES OF THE LINES!

    over = direct
    hedge = 0.5 * hist_rate_saidi + 0.5 * direct

    # Falsification F2: Held-out 2026 high-exposure minus low-exposure feeder FLISR lockout contrast
    # (sticky areas Bergamo+Verona+Brescia minus glitch areas Modena+Novara) trained on 2025 polls!
    pi_25, lam_25 = _s2_fit_ctmc_per_feeder(polls[:, :half], fa, prior_w=1.5)
    s26_gold_f = np.array([_ctmc_stale(pi_25[f], lam_25[f], DELTA_HIST_HR, V_HIST_HR) for f in range(N_FEEDERS)])
    raw_pi_25 = np.mean(polls[:, :half], axis=1)
    s26_indep_f = raw_pi_25 ** 4

    def _f2_contrast(rate_f_or_lockouts, is_counts=False):
        diffs = []
        for a in range(N_AREAS):
            idx = np.where(fa == a)[0]
            med_e = float(np.median(s2["exp_weight"][idx]))
            hi = idx[s2["exp_weight"][idx] >= med_e]
            lo = idx[s2["exp_weight"][idx] < med_e]
            if is_counts:
                r_hi = float(np.sum(s2["hist_lockouts_2026"][hi])) / max(float(np.sum(s2["hist_faults_2026"][hi])), 1.0)
                r_lo = float(np.sum(s2["hist_lockouts_2026"][lo])) / max(float(np.sum(s2["hist_faults_2026"][lo])), 1.0)
            else:
                r_hi = float(np.sum(rate_f_or_lockouts[hi] * s2["hist_faults_2026"][hi])) / max(float(np.sum(s2["hist_faults_2026"][hi])), 1.0)
                r_lo = float(np.sum(rate_f_or_lockouts[lo] * s2["hist_faults_2026"][lo])) / max(float(np.sum(s2["hist_faults_2026"][lo])), 1.0)
            sign = +1.0 if S2_AREA_CFG[AREAS[a]]["exp_corr"] > 0 else -1.0
            diffs.append(sign * (r_hi - r_lo))
        return float(np.mean(diffs))

    f2_obs = _f2_contrast(None, is_counts=True)
    f2_gold = _f2_contrast(s26_gold_f)
    f2_direct = _f2_contrast(raw_pi_25)
    f2_indep = _f2_contrast(s26_indep_f)
    f2_pool = 0.0  # Area-pooled CTMC assigns identical rate to high and low exposure feeders -> 0.000!

    return {
        "truth": s2["truth"],
        "golden": gold,
        "variants": variants,
        "direct": hist_rate_saidi,
        "rigorous": indep_bern,
        "hurried": hist_rate_saidi,
        "raw_pi": direct,
        "indep_bern": indep_bern,
        "ofs": ofs,
        "cutoff": cutoff_k2,
        "cutoff_k3": cutoff_k3,
        "over": over,
        "hedge": hedge,
        "f2": {"obs": f2_obs, "golden": f2_gold, "direct": f2_direct, "indep": f2_indep, "pool": f2_pool},
    }


# ======================================================================================
# STEP 3: ANCHORED SECOND READING (UNDERGROUND CABLE OMS -> DESK AUDIT -> 2G AMI, 2023-2026)
# ======================================================================================

N_OUTAGES_PER_AREA_S3 = 4200  # 21,000 underground cable/switchgear outages (2023-2026)
PILOT_SHARE_S3 = 0.16         # 16% modern 2G AMI pilot substations (mean OMS bias ~ 0!)
DESK_AUDIT_RATE_S3 = 0.50     # 50% audited by provincial reconciliation desk
SIGMA_U_S3 = 0.44             # Incident-level true log-discrepancy SD around bias
SIGMA_DESK_S3 = 0.085         # Desk reconciliation residual noise
SIGMA_AMI_S3 = 0.018          # Blind 2G smart-meter timestamp noise (~1 min)

S3_PARAMS = {
    # alpha (anchoring pull toward OMS), delta_legacy (true OMS bias on 84% non-AMI), base_oms_saidi
    # Bergamo & Modena have strong anchoring (0.78/0.76); Brescia moderate-strong (0.64 -> over-correcting with k_min pushes Brescia >48.0!);
    # Novara & Verona have weak anchoring (0.28/0.30).
    "Bergamo": dict(alpha=0.80, delta_legacy=+0.48, delta_pilot=+0.005, base_oms_saidi=7.1),
    "Brescia": dict(alpha=0.64, delta_legacy=+0.86, delta_pilot=-0.005, base_oms_saidi=7.0),
    "Modena":  dict(alpha=0.76, delta_legacy=-0.48, delta_pilot=+0.004, base_oms_saidi=22.4),
    "Novara":  dict(alpha=0.28, delta_legacy=-0.56, delta_pilot=-0.004, base_oms_saidi=17.4),
    "Verona":  dict(alpha=0.30, delta_legacy=+0.50, delta_pilot=+0.006, base_oms_saidi=8.8),
}


def simulate_step3(rng):
    """Simulate 21,000 underground cable/switchgear outages with OMS provisional, anchored desk audit, and 2G AMI blind reads."""
    n_tot = N_AREAS * N_OUTAGES_PER_AREA_S3
    area = np.repeat(np.arange(N_AREAS), N_OUTAGES_PER_AREA_S3)
    year = rng.integers(0, 4, size=n_tot)
    cable_cls = rng.choice(3, size=n_tot, p=[0.42, 0.36, 0.22])
    is_pilot = rng.random(n_tot) < PILOT_SHARE_S3
    is_audited = rng.random(n_tot) < DESK_AUDIT_RATE_S3

    cust = np.zeros(n_tot)
    oms_min = np.zeros(n_tot)
    true_min = np.zeros(n_tot)
    desk_min = np.full(n_tot, np.nan)
    ami_min = np.full(n_tot, np.nan)
    truth_saidi = np.zeros(N_AREAS)

    for a_idx, aname in enumerate(AREAS):
        p = S3_PARAMS[aname]
        m = area == a_idx
        n_a = int(np.sum(m))
        target_oms_cmi_per_out = p["base_oms_saidi"] * N_CUST_2028[a_idx] * 4.0 / n_a
        c_i = rng.lognormal(mean=np.log(140.0), sigma=0.45, size=n_a)
        oms_raw = rng.lognormal(mean=np.log(62.0), sigma=0.38, size=n_a)
        oms_i = oms_raw * (target_oms_cmi_per_out / float(np.mean(c_i * oms_raw)))

        pil_a = is_pilot[m]
        aud_a = is_audited[m]
        u_i = rng.normal(0.0, SIGMA_U_S3, size=n_a)
        delta_i = np.where(pil_a, p["delta_pilot"], p["delta_legacy"]) + u_i
        log_oms = np.log(oms_i)
        log_true = log_oms + delta_i
        true_i = np.exp(log_true)

        k_a = 1.0 - p["alpha"]
        log_desk = log_oms + k_a * delta_i + rng.normal(0.0, SIGMA_DESK_S3, size=n_a)
        desk_i = np.where(aud_a, np.exp(log_desk), np.nan)

        ami_mask = pil_a & aud_a
        log_ami = log_true + rng.normal(0.0, SIGMA_AMI_S3, size=n_a)
        ami_i = np.where(ami_mask, np.exp(log_ami), np.nan)

        cust[m] = c_i
        oms_min[m] = oms_i
        true_min[m] = true_i
        desk_min[m] = desk_i
        ami_min[m] = ami_i
        truth_saidi[a_idx] = (float(np.sum(c_i * true_i)) / 4.0) * CABLE_SCALE_2028[a_idx] / N_CUST_2028[a_idx]

    return {
        "area": area,
        "year": year,
        "cable_cls": cable_cls,
        "is_pilot": is_pilot,
        "is_audited": is_audited,
        "cust": cust,
        "oms_min": oms_min,
        "true_min": true_min,
        "desk_min": desk_min,
        "ami_min": ami_min,
        "truth": truth_saidi,
    }


def _s3_estimate(s3, slope_mode="ols", var_mode="exact", year_min=0, stratify_cls=False, weighted=False):
    n_yrs = float(4 - year_min)
    saidi = np.zeros(N_AREAS)
    yr_m = s3["year"] >= year_min

    sig_desk_list = []
    for a in range(N_AREAS):
        ov = yr_m & (s3["area"] == a) & (~np.isnan(s3["ami_min"])) & (~np.isnan(s3["desk_min"]))
        x = np.log(s3["ami_min"][ov]) - np.log(s3["oms_min"][ov])
        y = np.log(s3["desk_min"][ov]) - np.log(s3["oms_min"][ov])
        xm, ym = x - np.mean(x), y - np.mean(y)
        k_tmp = float(np.sum(xm * ym) / np.sum(xm ** 2))
        res = y - (np.mean(y) + k_tmp * xm)
        sig_desk_list.append(float(np.var(res, ddof=2)))
    sig2_desk_pool = float(np.mean(sig_desk_list))

    for a in range(N_AREAS):
        ma = yr_m & (s3["area"] == a)
        ov = ma & (~np.isnan(s3["ami_min"])) & (~np.isnan(s3["desk_min"]))
        x = np.log(s3["ami_min"][ov]) - np.log(s3["oms_min"][ov])
        y = np.log(s3["desk_min"][ov]) - np.log(s3["oms_min"][ov])
        w_ov = s3["cust"][ov] / np.mean(s3["cust"][ov]) if weighted else np.ones(len(x))

        if slope_mode == "ols":
            xm = np.average(x, weights=w_ov)
            ym = np.average(y, weights=w_ov)
            k_a = float(np.sum(w_ov * (x - xm) * (y - ym)) / np.sum(w_ov * (x - xm) ** 2))
            res = y - (ym + k_a * (x - xm))
            sig2_desk = float(np.sum(w_ov * (res ** 2)) / max(np.sum(w_ov) - 2.0, 1.0))
        elif slope_mode == "noint":
            k_a = float(np.sum(w_ov * x * y) / np.sum(w_ov * x ** 2))
            res = y - k_a * x
            sig2_desk = float(np.sum(w_ov * (res ** 2)) / max(np.sum(w_ov) - 1.0, 1.0))
        elif slope_mode == "huber":
            def huber_loss(par):
                r = y - (par[0] + par[1] * x)
                d = 0.12
                return float(np.sum(np.where(np.abs(r) <= d, 0.5 * r ** 2, d * (np.abs(r) - 0.5 * d))))
            par = minimize(huber_loss, [0.0, 0.5], method="BFGS").x
            k_a = float(par[1])
            res = y - (par[0] + k_a * x)
            sig2_desk = float(np.var(res, ddof=2))
        elif slope_mode == "deming":
            xm, ym = float(np.mean(x)), float(np.mean(y))
            sxx = float(np.var(x, ddof=1))
            sxy = float(np.cov(x, y, ddof=1)[0, 1])
            k_a = sxy / max(sxx - SIGMA_AMI_S3 ** 2, 1e-4)
            res = y - (ym + k_a * (x - xm))
            sig2_desk = float(np.var(res, ddof=2))
        elif slope_mode == "free_log":
            X_f = np.column_stack([np.ones(len(x)), np.log(s3["oms_min"][ov]), np.log(s3["ami_min"][ov])])
            beta = np.linalg.lstsq(X_f, np.log(s3["desk_min"][ov]), rcond=None)[0]
            k_a = float(beta[2])
            res = np.log(s3["desk_min"][ov]) - X_f @ beta
            sig2_desk = float(np.var(res, ddof=3))
        elif slope_mode == "quantile":
            def l1_loss(par):
                return float(np.sum(np.abs(y - par[0] - par[1] * x)))
            par = minimize(l1_loss, [0.0, 0.5], method="Nelder-Mead").x
            k_a = float(par[1])
            res = y - (par[0] + k_a * x)
            sig2_desk = float(np.var(res, ddof=2))
        elif slope_mode == "eb_sig":
            xm, ym = float(np.mean(x)), float(np.mean(y))
            k_a = float(np.sum((x - xm) * (y - ym)) / np.sum((x - xm) ** 2))
            res = y - (ym + k_a * (x - xm))
            sig2_desk = 0.5 * float(np.var(res, ddof=2)) + 0.5 * sig2_desk_pool
        else:
            raise ValueError(slope_mode)

        k_a = float(np.clip(k_a, 0.08, 1.25))

        tot_cmi_a = 0.0
        for pil_flag in (False, True):
            sub_groups = [0, 1, 2] if (stratify_cls and not pil_flag) else [None]
            for cg in sub_groups:
                ms = ma & (s3["is_pilot"] == pil_flag)
                if cg is not None:
                    ms = ms & (s3["cable_cls"] == cg)
                ms_aud = ms & (~np.isnan(s3["desk_min"]))
                d_desk = np.log(s3["desk_min"][ms_aud]) - np.log(s3["oms_min"][ms_aud])
                w_aud = s3["cust"][ms_aud] / np.mean(s3["cust"][ms_aud]) if weighted else np.ones(len(d_desk))

                if pil_flag:
                    ms_ami = ms & (~np.isnan(s3["ami_min"]))
                    d_ami = np.log(s3["ami_min"][ms_ami]) - np.log(s3["oms_min"][ms_ami])
                    mult = math.exp(float(np.mean(d_ami)) + 0.5 * float(np.var(d_ami, ddof=1)))
                else:
                    mu_desk = float(np.average(d_desk, weights=w_aud))
                    var_desk = float(np.average((d_desk - mu_desk) ** 2, weights=w_aud)) * len(d_desk) / max(len(d_desk) - 1.0, 1.0)
                    mu_true = mu_desk / k_a
                    var_true = max((var_desk - sig2_desk) / (k_a ** 2), 0.0)
                    if var_mode == "exact":
                        mult = math.exp(mu_true + 0.5 * var_true)
                    elif var_mode == "duan":
                        shrink_r = math.sqrt(max(var_desk - sig2_desk, 0.0) / max(var_desk, 1e-8))
                        u_decomp = (d_desk - mu_desk) * shrink_r / k_a
                        mult = math.exp(mu_true) * float(np.mean(np.exp(u_decomp)))
                    elif var_mode == "ami_var":
                        var_ami = float(np.var(x, ddof=1))
                        mult = math.exp(mu_true + 0.5 * var_ami)
                    else:
                        raise ValueError(var_mode)

                tot_cmi_a += float(np.sum(s3["cust"][ms] * s3["oms_min"][ms])) * mult

        saidi[a] = (tot_cmi_a / n_yrs) * CABLE_SCALE_2028[a] / N_CUST_2028[a]
    return saidi


def solve_step3(s3):
    gold = _s3_estimate(s3, slope_mode="ols", var_mode="exact")

    variants = [
        ("V1_ols_exact", gold),
        ("V2_noint_exact", _s3_estimate(s3, slope_mode="noint", var_mode="exact")),
        ("V3_huber_exact", _s3_estimate(s3, slope_mode="huber", var_mode="exact")),
        ("V4_deming_exact", _s3_estimate(s3, slope_mode="deming", var_mode="exact")),
        ("V5_freelog_exact", _s3_estimate(s3, slope_mode="free_log", var_mode="exact")),
        ("V6_quant_exact", _s3_estimate(s3, slope_mode="quantile", var_mode="exact")),
        ("V7_ebsig_exact", _s3_estimate(s3, slope_mode="eb_sig", var_mode="exact")),
        ("V8_ols_duan", _s3_estimate(s3, slope_mode="ols", var_mode="duan")),
        ("V9_ols_amivar", _s3_estimate(s3, slope_mode="ols", var_mode="ami_var")),
        ("V10_strat_cls", _s3_estimate(s3, slope_mode="ols", var_mode="exact", stratify_cls=True)),
        ("V11_cust_wls", _s3_estimate(s3, slope_mode="ols", var_mode="exact", weighted=True)),
        ("V12_3yr_24_26", _s3_estimate(s3, slope_mode="ols", var_mode="exact", year_min=1)),
        ("V13_deming_duan", _s3_estimate(s3, slope_mode="deming", var_mode="duan")),
        ("V14_huber_amivar", _s3_estimate(s3, slope_mode="huber", var_mode="ami_var")),
        ("V15_noint_amivar", _s3_estimate(s3, slope_mode="noint", var_mode="ami_var")),
    ]

    # Direct: Raw desk-audit calibration
    direct = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = s3["area"] == a
        aud = ma & (~np.isnan(s3["desk_min"]))
        ratio = float(np.sum(s3["cust"][aud] * s3["desk_min"][aud]) / np.sum(s3["cust"][aud] * s3["oms_min"][aud]))
        direct[a] = (float(np.sum(s3["cust"][ma] * s3["oms_min"][ma])) * ratio / 4.0) * CABLE_SCALE_2028[a] / N_CUST_2028[a]

    # Calibrated on blind 2G AMI pilot ratio (fails completely because pilot OMS bias ~ 0!)
    calibrated_ami = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = s3["area"] == a
        ami_m = ma & (~np.isnan(s3["ami_min"]))
        ratio_ami = float(np.sum(s3["cust"][ami_m] * s3["ami_min"][ami_m]) / np.sum(s3["cust"][ami_m] * s3["oms_min"][ami_m]))
        calibrated_ami[a] = (float(np.sum(s3["cust"][ma] * s3["oms_min"][ma])) * ratio_ami / 4.0) * CABLE_SCALE_2028[a] / N_CUST_2028[a]

    # One-fact shortcut: Pooled national anchoring slope k_pool WITHOUT area-specific slopes or variance decompression
    ov_all = (~np.isnan(s3["ami_min"])) & (~np.isnan(s3["desk_min"]))
    x_all = np.log(s3["ami_min"][ov_all]) - np.log(s3["oms_min"][ov_all])
    y_all = np.log(s3["desk_min"][ov_all]) - np.log(s3["oms_min"][ov_all])
    k_pool = float(np.cov(x_all, y_all)[0, 1] / np.var(x_all))
    ofs = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = s3["area"] == a
        leg_aud = ma & (~s3["is_pilot"]) & (~np.isnan(s3["desk_min"]))
        d_desk = np.log(s3["desk_min"][leg_aud]) - np.log(s3["oms_min"][leg_aud])
        mult_leg = math.exp(float(np.mean(d_desk)) / k_pool)
        tot = float(np.sum(s3["cust"][ma & (~s3["is_pilot"])] * s3["oms_min"][ma & (~s3["is_pilot"])])) * mult_leg
        tot += float(np.sum(s3["cust"][ma & s3["is_pilot"]] * s3["oms_min"][ma & s3["is_pilot"]]))
        ofs[a] = (tot / 4.0) * CABLE_SCALE_2028[a] / N_CUST_2028[a]

    # Cutoff: keep only |log(desk/oms)| > 0.12
    cutoff = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = s3["area"] == a
        aud = ma & (~np.isnan(s3["desk_min"]))
        d = np.log(s3["desk_min"][aud]) - np.log(s3["oms_min"][aud])
        big = np.abs(d) > 0.12
        mult = math.exp(float(np.mean(d[big])) + 0.5 * float(np.var(d[big]))) if np.any(big) else 1.0
        cutoff[a] = (float(np.sum(s3["cust"][ma] * s3["oms_min"][ma])) * mult / 4.0) * CABLE_SCALE_2028[a] / N_CUST_2028[a]

    # Over-corrected: apply strongest anchoring (min k_a ~ 0.22) globally to every area (blows up Verona & Novara!)
    k_min = min(
        float(np.cov(
            np.log(s3["ami_min"][ov_all & (s3["area"] == a)]) - np.log(s3["oms_min"][ov_all & (s3["area"] == a)]),
            np.log(s3["desk_min"][ov_all & (s3["area"] == a)]) - np.log(s3["oms_min"][ov_all & (s3["area"] == a)]),
        )[0, 1] / np.var(np.log(s3["ami_min"][ov_all & (s3["area"] == a)]) - np.log(s3["oms_min"][ov_all & (s3["area"] == a)])))
        for a in range(N_AREAS)
    )
    over = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        ma = s3["area"] == a
        leg_aud = ma & (~s3["is_pilot"]) & (~np.isnan(s3["desk_min"]))
        d_desk = np.log(s3["desk_min"][leg_aud]) - np.log(s3["oms_min"][leg_aud])
        mu_t = float(np.mean(d_desk)) / k_min
        var_t = max((float(np.var(d_desk)) - 0.007) / (k_min ** 2), 0.0)
        tot = float(np.sum(s3["cust"][ma & (~s3["is_pilot"])] * s3["oms_min"][ma & (~s3["is_pilot"])])) * math.exp(mu_t + 0.5 * var_t)
        tot += float(np.sum(s3["cust"][ma & s3["is_pilot"]] * s3["oms_min"][ma & s3["is_pilot"]]))
        over[a] = (tot / 4.0) * CABLE_SCALE_2028[a] / N_CUST_2028[a]

    hedge = 0.5 * direct + 0.5 * ofs

    # Falsification F3: Held-out 2026 AMI+Desk slope-contrast (weak-anchoring Novara/Verona minus strong Bergamo/Brescia/Modena)
    ov_tr = ov_all & (s3["year"] < 3)
    ov_te = ov_all & (s3["year"] == 3)
    k_tr = np.zeros(N_AREAS)
    for a in range(N_AREAS):
        m = ov_tr & (s3["area"] == a)
        xa = np.log(s3["ami_min"][m]) - np.log(s3["oms_min"][m])
        ya = np.log(s3["desk_min"][m]) - np.log(s3["oms_min"][m])
        k_tr[a] = float(np.cov(xa, ya)[0, 1] / np.var(xa))
    k_tr_pool = float(np.cov(
        np.log(s3["ami_min"][ov_tr]) - np.log(s3["oms_min"][ov_tr]),
        np.log(s3["desk_min"][ov_tr]) - np.log(s3["oms_min"][ov_tr]),
    )[0, 1] / np.var(np.log(s3["ami_min"][ov_tr]) - np.log(s3["oms_min"][ov_tr])))

    x_te = np.log(s3["ami_min"][ov_te]) - np.log(s3["oms_min"][ov_te])
    y_te = np.log(s3["desk_min"][ov_te]) - np.log(s3["oms_min"][ov_te])
    a_te = s3["area"][ov_te]
    weak_m = (a_te == 3) | (a_te == 4)   # Novara, Verona (k ~ 0.70)
    strong_m = (a_te <= 2)               # Bergamo, Brescia, Modena (k ~ 0.24)
    pos_x = x_te >= 0.25
    neg_x = x_te <= -0.25

    def _f3_contrast(y_vec):
        c_weak = float(np.mean(y_vec[weak_m & pos_x]) - np.mean(y_vec[weak_m & neg_x]))
        c_strong = float(np.mean(y_vec[strong_m & pos_x]) - np.mean(y_vec[strong_m & neg_x]))
        return c_weak - c_strong

    f3_obs = _f3_contrast(y_te)
    f3_gold = _f3_contrast(k_tr[a_te] * x_te)
    f3_direct = _f3_contrast(1.0 * x_te)
    f3_pool = _f3_contrast(k_tr_pool * x_te)

    pilot_mean_gap = np.array([
        float(np.mean(np.log(s3["desk_min"][ov_all & (s3["area"] == a)]) - np.log(s3["ami_min"][ov_all & (s3["area"] == a)])))
        for a in range(N_AREAS)
    ])

    return {
        "truth": s3["truth"],
        "golden": gold,
        "variants": variants,
        "direct": direct,
        "rigorous": direct,
        "calibrated_ami": calibrated_ami,
        "hurried": direct,
        "ofs": ofs,
        "cutoff": cutoff,
        "over": over,
        "hedge": hedge,
        "f3": {"obs": f3_obs, "golden": f3_gold, "direct": f3_direct, "pool": f3_pool},
        "pilot_mean_gap": pilot_mean_gap,
    }


# ======================================================================================
# ASSEMBLE CORELIB SPEC + FULL CARTESIAN & MULTI-SEED AUDIT
# ======================================================================================

def build_spec(seed=22902, verbose=False):
    s1_raw = simulate_step1(np.random.default_rng(seed * 10 + 1))
    s2_raw = simulate_step2(np.random.default_rng(seed * 10 + 2))
    s3_raw = simulate_step3(np.random.default_rng(seed * 10 + 3))

    r1 = solve_step1(s1_raw)
    r2 = solve_step2(s2_raw)
    r3 = solve_step3(s3_raw)

    def combine(e1, e2, e3):
        return {AREAS[i]: float(e1[i] + e2[i] + e3[i]) for i in range(N_AREAS)}

    truth_tot = combine(r1["truth"], r2["truth"], r3["truth"])
    gold_tot = combine(r1["golden"], r2["golden"], r3["golden"])

    n_v = len(r1["variants"])
    fam_totals = [combine(r1["variants"][k][1], r2["variants"][k][1], r3["variants"][k][1]) for k in range(n_v)]
    e1_mat = np.array([v[1] for v in r1["variants"]])
    e2_mat = np.array([v[1] for v in r2["variants"]])
    e3_mat = np.array([v[1] for v in r3["variants"]])
    fam_totals.append(combine(np.min(e1_mat, axis=0), np.min(e2_mat, axis=0), np.min(e3_mat, axis=0)))
    fam_totals.append(combine(np.max(e1_mat, axis=0), np.max(e2_mat, axis=0), np.max(e3_mat, axis=0)))

    def call_vec(tot_dict):
        return tuple(sum(1 for l in LINES if tot_dict[m] >= l) for m in AREAS)

    gcall = call_vec(gold_tot)
    cart_flips = 0
    cart_total = 0
    min_cart_margin = 1e9
    for i1 in range(n_v):
        for i2 in range(n_v):
            for i3 in range(n_v):
                cart_total += 1
                tot_c = combine(e1_mat[i1], e2_mat[i2], e3_mat[i3])
                if call_vec(tot_c) != gcall:
                    cart_flips += 1
                for m in AREAS:
                    min_cart_margin = min(min_cart_margin, min(abs(tot_c[m] - l) for l in LINES))

    forcing_flips = []
    for name_p, e1p, e2p, e3p in [
        ("E1_-20%", r1["golden"] * 0.80, r2["golden"], r3["golden"]),
        ("E1_+20%", r1["golden"] * 1.20, r2["golden"], r3["golden"]),
        ("E2_-20%", r1["golden"], r2["golden"] * 0.80, r3["golden"]),
        ("E2_+20%", r1["golden"], r2["golden"] * 1.20, r3["golden"]),
        ("E3_-20%", r1["golden"], r2["golden"], r3["golden"] * 0.80),
        ("E3_+20%", r1["golden"], r2["golden"], r3["golden"] * 1.20),
    ]:
        if call_vec(combine(e1p, e2p, e3p)) != gcall:
            forcing_flips.append(name_p)

    lat = {
        "S1":       combine(r1["hurried"], r2["golden"],  r3["golden"]),
        "S2":       combine(r1["golden"],  r2["hurried"], r3["golden"]),
        "S3":       combine(r1["golden"],  r2["golden"],  r3["hurried"]),
        "S1+S2":    combine(r1["hurried"], r2["hurried"], r3["golden"]),
        "S1+S3":    combine(r1["hurried"], r2["golden"],  r3["hurried"]),
        "S2+S3":    combine(r1["golden"],  r2["hurried"], r3["hurried"]),
        "S1+S2+S3": combine(r1["hurried"], r2["hurried"], r3["hurried"]),
    }

    direct_tot = combine(r1["direct"], r2["direct"], r3["direct"])
    rigorous_tot = combine(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    run_routes = {
        "generous": combine(r1["over"], r2["over"], r3["over"]),
        "calibrated": combine(r1["rigorous"], r2["rigorous"], r3["calibrated_ami"]),
        "hedge": combine(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": combine(r1["cutoff"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s1_d12": combine(r1["cutoff_d12"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s1_d25": combine(r1["cutoff_d25"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s2_k3":  combine(r1["cutoff"], r2["cutoff_k3"], r3["cutoff"]),
        "cutoff:s2_bern": combine(r1["rigorous"], r2["indep_bern"], r3["cutoff"]),
        "cutoff:s1_ofs": combine(r1["ofs"], r2["cutoff"], r3["cutoff"]),
        "cutoff:s3_ami": combine(r1["cutoff"], r2["cutoff"], r3["calibrated_ami"]),
    }

    # Composite normalized falsification error across held-out 2026 F1, F2, F3 contrasts (zero irreducible noise floor!)
    f1_e_g = abs(r1["f1"]["golden"] - r1["f1"]["obs"])
    f1_e_d = abs(r1["f1"]["direct"] - r1["f1"]["obs"])
    f1_e_r = abs(r1["f1"]["rigorous"] - r1["f1"]["obs"])
    f1_e_o = abs(r1["f1"]["ofs"] - r1["f1"]["obs"])

    f2_e_g = abs(r2["f2"]["golden"] - r2["f2"]["obs"])
    f2_e_d = abs(r2["f2"]["direct"] - r2["f2"]["obs"])
    f2_e_r = abs(r2["f2"]["indep"] - r2["f2"]["obs"])
    f2_e_o = abs(r2["f2"]["pool"] - r2["f2"]["obs"])

    f3_e_g = abs(r3["f3"]["golden"] - r3["f3"]["obs"])
    f3_e_d = abs(r3["f3"]["direct"] - r3["f3"]["obs"])
    f3_e_o = abs(r3["f3"]["pool"] - r3["f3"]["obs"])

    fal_golden = (f1_e_g / 0.25 + f2_e_g / 0.05 + f3_e_g / 0.50) / 3.0
    fal_direct = (f1_e_d / 0.25 + f2_e_d / 0.05 + f3_e_d / 0.50) / 3.0
    fal_rig    = (f1_e_r / 0.25 + f2_e_r / 0.05 + f3_e_d / 0.50) / 3.0
    fal_pool   = (f1_e_o / 0.25 + f2_e_o / 0.05 + f3_e_o / 0.50) / 3.0

    figures = []
    for i, m in enumerate(AREAS):
        figures.append({
            "id": f"E1_{m}", "step": "R1", "weight": 1.0,
            "golden": float(r1["golden"][i]),
            "family": [float(v[1][i]) for v in r1["variants"]],
            "lattice": {
                "S1": float(r1["hurried"][i]), "S2": float(r1["golden"][i]), "S3": float(r1["golden"][i]),
                "S1+S2": float(r1["hurried"][i]), "S1+S3": float(r1["hurried"][i]),
                "S2+S3": float(r1["golden"][i]), "S1+S2+S3": float(r1["hurried"][i]),
            },
            "routes": {
                "direct": float(r1["direct"][i]), "rigorous": float(r1["rigorous"][i]),
                "generous": float(r1["over"][i]), "calibrated": float(r1["rigorous"][i]),
                "hedge": float(r1["hedge"][i]), "cutoff": float(r1["cutoff"][i]),
            },
        })
        figures.append({
            "id": f"E2_{m}", "step": "R2", "weight": 1.0,
            "golden": float(r2["golden"][i]),
            "family": [float(v[1][i]) for v in r2["variants"]],
            "lattice": {
                "S1": float(r2["golden"][i]), "S2": float(r2["hurried"][i]), "S3": float(r2["golden"][i]),
                "S1+S2": float(r2["hurried"][i]), "S1+S3": float(r2["golden"][i]),
                "S2+S3": float(r2["hurried"][i]), "S1+S2+S3": float(r2["hurried"][i]),
            },
            "routes": {
                "direct": float(r2["direct"][i]), "rigorous": float(r2["rigorous"][i]),
                "generous": float(r2["over"][i]), "calibrated": float(r2["rigorous"][i]),
                "hedge": float(r2["hedge"][i]), "cutoff": float(r2["cutoff"][i]),
            },
        })
        figures.append({
            "id": f"E3_{m}", "step": "R3", "weight": 1.0,
            "golden": float(r3["golden"][i]),
            "family": [float(v[1][i]) for v in r3["variants"]],
            "lattice": {
                "S1": float(r3["golden"][i]), "S2": float(r3["golden"][i]), "S3": float(r3["hurried"][i]),
                "S1+S2": float(r3["golden"][i]), "S1+S3": float(r3["hurried"][i]),
                "S2+S3": float(r3["hurried"][i]), "S1+S2+S3": float(r3["hurried"][i]),
            },
            "routes": {
                "direct": float(r3["direct"][i]), "rigorous": float(r3["rigorous"][i]),
                "generous": float(r3["over"][i]), "calibrated": float(r3["calibrated_ami"][i]),
                "hedge": float(r3["hedge"][i]), "cutoff": float(r3["cutoff"][i]),
            },
        })

    members_spec = {
        m: {
            "lines": LINES,
            "truth": truth_tot[m],
            "golden": gold_tot[m],
            "family": [ft[m] for ft in fam_totals],
            "routes": {"direct": direct_tot[m], "rigorous": rigorous_tot[m]},
        }
        for m in AREAS
    }

    stumps_spec = {
        "S1": {
            "axis": "who",
            "opens": "Bergamo",
            "said_out_loud": "Storm-day joint clustering causes coincidental false merges under the 4-key overhead linkage rule, quantifiable via the skewed substation FPI phase telemetry log.",
            "steps_left": 4,
            "precedents": ["L49", "L92", "N07"],
            "sides": {"over": combine(r1["over"], r2["golden"], r3["golden"])},
            "one_fact_shortcut": {
                "members": combine(r1["ofs"], r2["golden"], r3["golden"]),
                "figures": {f"E1_{AREAS[i]}": float(r1["ofs"][i]) for i in range(N_AREAS)},
            },
        },
        "S2": {
            "axis": "when",
            "opens": "Verona",
            "said_out_loud": "FLISR telemetry cache outlives isolated RTU glitches up to the feeder cache validity TTL, requiring per-feeder continuous-time Markov rescaling for the 2028 polling and TTL schedule.",
            "steps_left": 4,
            "precedents": ["L117", "L135", "N11"],
            "sides": {"over": combine(r1["golden"], r2["over"], r3["golden"])},
            "one_fact_shortcut": {
                "members": combine(r1["golden"], r2["ofs"], r3["golden"]),
                "figures": {f"E2_{AREAS[i]}": float(r2["ofs"][i]) for i in range(N_AREAS)},
            },
        },
        "S3": {
            "axis": "what",
            "opens": "Brescia",
            "said_out_loud": "Post-event desk reconciliations are anchored toward provisional OMS durations, so area-specific anchoring retention and variance decompression must be estimated on the 2G AMI blind overlap.",
            "steps_left": 4,
            "precedents": ["L93", "L80", "N12"],
            "sides": {"over": combine(r1["golden"], r2["golden"], r3["over"])},
            "one_fact_shortcut": {
                "members": combine(r1["golden"], r2["golden"], r3["ofs"]),
                "figures": {f"E3_{AREAS[i]}": float(r3["ofs"][i]) for i in range(N_AREAS)},
            },
        },
    }

    spec = {
        "task": f"task22 architecture 9: Rete Elettrica Padana 2028 TIQE readiness dials (seed {seed})",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members_spec,
        "stumps": stumps_spec,
        "lattice": lat,
        "steps": {
            "R1": {"title": "2028 overhead-feeder outage SAIDI after joint-frequency false-merge recovery (E1)", "stumps": ["S1"], "share": 25.0},
            "R2": {"title": "2028 FLISR stale-RTU manual-restoration excess SAIDI under 2028 TTL schedule (E2)", "stumps": ["S2"], "share": 25.0},
            "R3": {"title": "2028 underground-cable and switchgear outage SAIDI after OMS anchoring decompression (E3)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "falsification": {
            "check": "Composite held-out 2026 contrast validation across F1 (alpine storm-vs-calm FPI conflict jump), F2 (high-vs-low exposure feeder FLISR lockout polarity), and F3 (weak-vs-strong desk anchoring AMI slope contrast)",
            "observes_target": False,
            "truth": 0.0,
            "golden": fal_golden,
            "rivals": {
                "direct": fal_direct,
                "rigorous": fal_rig,
                "pooled_shortcuts": fal_pool,
            },
        },
        "run_routes": run_routes,
    }

    diag = {
        "r1": r1, "r2": r2, "r3": r3,
        "gcall": gcall, "cart_total": cart_total, "cart_flips": cart_flips,
        "min_cart_margin": min_cart_margin, "forcing_flips": forcing_flips,
        "fal": (fal_golden, fal_direct, fal_rig, fal_pool),
    }

    if verbose:
        print(f"\n=== DIAGNOSTICS (seed {seed}) ===")
        print(f"Golden call (0=Defer, 1=Hold, 2=Activate): {dict(zip(AREAS, gcall))}")
        print(f"Cartesian grid: {cart_flips}/{cart_total} flips, min margin = {min_cart_margin:.3f} min/cust/yr")
        print(f"Forcing +/-20% flips: {forcing_flips or '0/6 (ALL HOLD)'}")
        print("\nPer-area component breakdown (min/cust/yr):")
        print(f"{'Area':10s} | {'E1_g':>6s} {'E1_d':>6s} {'E1_o':>6s} | {'E2_g':>6s} {'E2_d':>6s} {'E2_r':>6s} {'E2_o':>6s} | {'E3_g':>6s} {'E3_d':>6s} {'E3_o':>6s} | {'Tot_g':>6s} {'Tot_t':>6s} {'Rflx':>6s}")
        for i, m in enumerate(AREAS):
            print(
                f"{m:10s} | {r1['golden'][i]:6.2f} {r1['direct'][i]:6.2f} {r1['ofs'][i]:6.2f} | "
                f"{r2['golden'][i]:6.2f} {r2['direct'][i]:6.2f} {r2['rigorous'][i]:6.2f} {r2['ofs'][i]:6.2f} | "
                f"{r3['golden'][i]:6.2f} {r3['direct'][i]:6.2f} {r3['ofs'][i]:6.2f} | "
                f"{gold_tot[m]:6.2f} {truth_tot[m]:6.2f} {lat['S1+S2+S3'][m]:6.2f}"
            )
        print("\nFalsification sub-checks (held-out 2026):")
        print("  F1 (FPI conflict jump):    obs=%.4f  gold=%.4f  direct=%.4f  rig=%.4f  ofs=%.4f" % (
            r1["f1"]["obs"], r1["f1"]["golden"], r1["f1"]["direct"], r1["f1"]["rigorous"], r1["f1"]["ofs"]))
        print("  F2 (exposure lockout pol): obs=%.4f  gold=%.4f  direct=%.4f  indep=%.4f  pool=%.4f" % (
            r2["f2"]["obs"], r2["f2"]["golden"], r2["f2"]["direct"], r2["f2"]["indep"], r2["f2"]["pool"]))
        print("  F3 (AMI-Desk slope diff):  obs=%.4f  gold=%.4f  direct=%.4f  pool=%.4f" % (
            r3["f3"]["obs"], r3["f3"]["golden"], r3["f3"]["direct"], r3["f3"]["pool"]))
        print("  S3 self-confirming 2G AMI pilot mean(log desk - log ami): %s" % np.round(r3["pilot_mean_gap"], 4))

    return spec, diag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=22902)
    ap.add_argument("--multiseed", action="store_true", help="Run 5 consecutive seeds 22901..22905")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    if args.multiseed:
        all_ok = True
        for s in range(22901, 22906):
            spec, diag = build_spec(seed=s, verbose=args.verbose)
            rows, level = corelib.check(spec)
            fails = [r for r in rows if r[1] == "FAIL"]
            warns = [r for r in rows if r[1] == "WARN"]
            print(f"Seed {s}: level={level} PASS={len(rows)-len(fails)-len(warns)}/{len(rows)} FAIL={len(fails)} WARN={len(warns)} "
                  f"call={diag['gcall']} cart={diag['cart_flips']}/{diag['cart_total']} min_margin={diag['min_cart_margin']:.2f} "
                  f"forcing_flips={len(diag['forcing_flips'])}")
            for f in fails:
                print("   FAIL:", f)
            for w in warns:
                print("   WARN:", w)
            if level < 5 or fails or warns or diag["cart_flips"] > 0:
                all_ok = False
        sys.exit(0 if all_ok else 1)

    spec, _ = build_spec(seed=args.seed, verbose=args.verbose)
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
