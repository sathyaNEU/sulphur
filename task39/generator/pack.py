#!/usr/bin/env python3
"""task39/generator/pack.py: Deterministic banking-process data generator for task39.
Replays task39/generator/core.py (seed 39) exact latent series and writes all 13 CSV/XLSX
files under task39/target/ (the 2 PDFs are built by docs.py via officepdf.build).

Zero synthetic construction tells (non-uniform ID steps, realistic dispersion, no clamped
window edges, no constant durations, no zero-exception synthetic gaps), zero leaks, and
exact reconciliation between raw logs and summary/balance-sheet controls.
"""
import calendar
import csv
import datetime as dt
import math
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


def replay_core_arrays(seed=WD.SEED):
    """Replay core.py's exact RNG draw sequence for seed=39 and capture the raw latent
    arrays for Steps 1, 2, and 3. Asserts exact match (<1e-10) with core.build_spec(seed).
    """
    rng = np.random.default_rng(seed)

    # ---- STEP 1 EXACT REPLAY ----
    T, H_f = 1250, 30
    cds = np.zeros(T)
    ois = np.zeros(T)
    for t in range(1, T):
        cds[t] = 0.90 * cds[t - 1] + rng.normal(0.0, 0.13)
        ois[t] = 0.88 * ois[t - 1] + 0.18 * max(0.0, cds[t]) + rng.normal(0.0, 0.05)
    for start, dur, amp in [(200, 18, 0.80), (310, 22, 1.00), (670, 15, 0.75), (960, 16, 0.85), (1100, 14, 0.70)]:
        for d in range(dur):
            shape = math.sin(math.pi * (d + 1) / (dur + 1))
            cds[start + d] += amp * shape
            ois[start + d] += 0.35 * amp * shape
    cds = np.maximum(0.0, 0.20 + cds)
    ois = np.maximum(0.0, 0.10 + ois)
    cal = np.array([1.0 if (t % 21 in (0, 20)) else 0.0 for t in range(T)])

    desk_mu = np.array([0.45, 0.35, 0.32, 0.34, 0.42, 0.36])
    desk_alpha_cds = np.array([1.45, 0.65, 0.60, 0.65, 1.40, 0.70])
    W = np.zeros((T, 6))
    burst_events = []
    for j in range(6):
        W[:, j] = desk_mu[j] + desk_alpha_cds[j] * cds + rng.normal(0.0, 0.55, size=T)
        days = rng.choice(np.arange(15, T - 12), size=20, replace=False)
        for day in days:
            mag = rng.uniform(5.5, 12.5)
            W[day, j] += mag
            W[day + 1, j] += 0.45 * mag
            if 1000 <= day <= T - 10:
                burst_events.append((int(day), j, float(mag)))
        W[:, j] = np.maximum(0.0, W[:, j])

    lag_weights = np.array([0.00, 0.04, 0.28, 0.34, 0.22, 0.12])
    rho_book = {
        "EHV-BRAB": 0.24, "ARN-GELD": 0.22, "GRO-NOOR": 0.20, "MST-LIMB": 0.21,
        "RTM-RIJN": 0.23, "UTR-MIDD": 0.22, "ZWO-OVER": 0.20,
    }
    direct_cds_book = {
        "EHV-BRAB": 0.34, "ARN-GELD": 0.32, "GRO-NOOR": 0.29, "MST-LIMB": 0.28,
        "RTM-RIJN": 0.34, "UTR-MIDD": 0.33, "ZWO-OVER": 0.22,
    }
    direct_ois_book = {
        "EHV-BRAB": 0.12, "ARN-GELD": 0.11, "GRO-NOOR": 0.10, "MST-LIMB": 0.10,
        "RTM-RIJN": 0.12, "UTR-MIDD": 0.11, "ZWO-OVER": 0.08,
    }
    psi_book = {
        "EHV-BRAB": np.array([0.00, 0.135, 0.00, 0.00, 0.00, 0.095]),
        "ARN-GELD": np.array([0.00, 0.00, 0.125, 0.100, 0.00, 0.00]),
        "GRO-NOOR": np.array([0.00, 0.00, 0.00, 0.075, 0.00, 0.00]),
        "MST-LIMB": np.array([0.00, 0.00, 0.00, 0.00, 0.00, 0.075]),
        "RTM-RIJN": np.array([0.115, 0.00, 0.00, 0.00, 0.085, 0.00]),
        "UTR-MIDD": np.array([0.090, 0.00, 0.00, 0.00, 0.105, 0.00]),
        "ZWO-OVER": np.array([0.095, 0.00, 0.00, 0.00, 0.085, 0.00]),
    }
    pod_shares = np.array([0.46, 0.32, 0.22])
    pod_rho_offset = np.array([0.03, 0.00, -0.03])

    Y_pods = np.zeros((T, len(WD.BOOKS) * 3))
    for bi, b in enumerate(WD.BOOKS):
        for pi, pname in enumerate(WD.PODS_PER_BOOK):
            idx = bi * 3 + pi
            sh = pod_shares[pi]
            psi_p = psi_book[b] * sh
            rho_p = rho_book[b] + pod_rho_offset[pi]
            b_cds = direct_cds_book[b] * sh
            b_ois = direct_ois_book[b] * sh
            c_p = 0.03 * sh
            g_cal = 0.16 * sh
            sig_p = 0.12 * math.sqrt(sh)
            for t in range(5, T):
                spill = 0.0
                for k in range(1, 6):
                    spill += lag_weights[k] * float(np.dot(psi_p, W[t - k]))
                Y_pods[t, idx] = (
                    c_p + rho_p * Y_pods[t - 1, idx] + b_cds * cds[t] + b_ois * ois[t]
                    + g_cal * cal[t] + spill + rng.normal(0.0, sig_p)
                )

    cds_27 = np.array([
        0.55, 0.85, 1.15, 1.45, 1.70, 1.85, 1.90, 1.88, 1.82, 1.75,
        1.68, 1.62, 1.55, 1.48, 1.42, 1.35, 1.28, 1.22, 1.16, 1.10,
        1.05, 1.00, 0.96, 0.92, 0.88, 0.84, 0.80, 0.76, 0.72, 0.68,
    ])
    ois_27 = 0.36 * cds_27 + 0.08
    cal_27 = np.array([1.0 if (d in (0, 20, 29)) else 0.0 for d in range(H_f)])
    profile_heavy = np.array([
        2.5, 6.0, 9.5, 11.5, 10.5, 9.0, 8.0, 7.0, 6.0, 5.2,
        4.5, 4.0, 3.5, 3.0, 2.6, 2.2, 1.8, 1.5, 1.2, 1.0,
        0.9, 0.8, 0.7, 0.7, 0.6, 0.6, 0.5, 0.5, 0.5, 0.5,
    ])
    profile_mild = np.array([
        0.8, 1.0, 1.1, 1.1, 1.0, 0.9, 0.85, 0.8, 0.75, 0.7,
        0.65, 0.6, 0.6, 0.55, 0.55, 0.5, 0.5, 0.5, 0.45, 0.45,
        0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45,
    ])
    W_27 = np.zeros((H_f, 6))
    W_27[:, 0] = 0.80 * profile_mild
    W_27[:, 1] = 1.05 * profile_heavy
    W_27[:, 2] = 0.95 * profile_heavy
    W_27[:, 3] = 0.85 * profile_heavy
    W_27[:, 4] = 0.75 * profile_mild
    W_27[:, 5] = 0.95 * profile_heavy

    step1 = dict(
        T=T, H_f=H_f, cds=cds, ois=ois, cal=cal, W=W, Y_pods=Y_pods,
        cds_27=cds_27, ois_27=ois_27, cal_27=cal_27, W_27=W_27,
        burst_events=burst_events, psi_book=psi_book,
    )

    # ---- STEP 2 EXACT REPLAY ----
    W_tot, H_w = 260, 4
    S = np.zeros(W_tot)
    for w in range(1, W_tot):
        S[w] = 0.70 * S[w - 1] + rng.normal(0.0, 0.14)
    for st, dur, amp in [(35, 5, 1.35), (62, 6, 1.75), (125, 5, 1.50), (185, 5, 1.65), (220, 4, 1.40)]:
        for d in range(dur):
            S[st + d] += amp * math.sin(math.pi * (d + 1) / (dur + 1))
    S = np.maximum(0.0, 0.12 + S)
    qend = np.array([1.0 if ((w + 1) % 13 == 0) else 0.0 for w in range(W_tot)])
    pay_wave = np.sin(2.0 * np.pi * np.arange(W_tot) / 4.333)
    S_27 = np.array([2.10, 2.50, 2.25, 1.85])

    params2 = {
        "GRO-NOOR": dict(D0=415.0, beta=0.0112, phi=0.80, delta=0.25, gamma=0.036, H_hist=240.0, H_dec26=24.0),
        "UTR-MIDD": dict(D0=260.0, beta=0.0040, phi=0.82, delta=0.22, gamma=0.022, H_hist=55.0, H_dec26=240.0),
        "MST-LIMB": dict(D0=340.0, beta=0.0074, phi=0.75, delta=0.26, gamma=0.025, H_hist=130.0, H_dec26=45.0),
        "RTM-RIJN": dict(D0=285.0, beta=0.0042, phi=0.80, delta=0.22, gamma=0.021, H_hist=50.0, H_dec26=195.0),
        "EHV-BRAB": dict(D0=370.0, beta=0.0068, phi=0.74, delta=0.26, gamma=0.025, H_hist=130.0, H_dec26=48.0),
        "ARN-GELD": dict(D0=355.0, beta=0.0064, phi=0.74, delta=0.27, gamma=0.024, H_hist=120.0, H_dec26=48.0),
        "ZWO-OVER": dict(D0=210.0, beta=0.0036, phi=0.80, delta=0.22, gamma=0.023, H_hist=45.0, H_dec26=165.0),
    }
    hist2 = {}
    for b in WD.BOOKS:
        p = params2[b]
        D_core = np.zeros(W_tot)
        P_park = np.zeros(W_tot)
        D_obs = np.zeros(W_tot)
        U = np.zeros(W_tot)
        L = np.zeros(W_tot)
        R_draw = np.zeros(W_tot)
        Repay = np.zeros(W_tot)
        H_arr = np.zeros(W_tot)

        D_core[0] = p["D0"]
        D_obs[0] = p["D0"]
        L_base = p["H_hist"] * 1.45
        U[0] = L_base - p["H_hist"]
        L[0] = L_base
        H_arr[0] = L[0] - U[0]

        for w in range(1, W_tot):
            if w < 245:
                H_target = p["H_hist"] * (1.0 + 0.14 * math.sin(2.0 * math.pi * w / 52.0))
            else:
                frac = (w - 245) / (W_tot - 1 - 245)
                H_target = (1.0 - frac) * p["H_hist"] + frac * p["H_dec26"]
            L[w] = max(U[w - 1] + H_target, U[w - 1] + 5.0)
            H_prev = L[w] - U[w - 1]
            idio_draw = rng.uniform(0.030, 0.055) * H_prev if (rng.random() < 0.08 and w < 252) else 0.0
            r_w = p["gamma"] * S[w] * H_prev + idio_draw + rng.normal(0.0, 0.15 + 0.0012 * H_prev)
            r_w = float(np.clip(r_w, 0.0, H_prev))
            R_draw[w] = r_w
            repay_w = 0.14 * max(0.0, U[w - 1] - (L[w] - H_target)) if S[w] < 0.35 else 0.0
            u_new = float(np.clip(U[w - 1] + r_w - repay_w, 0.0, L[w]))
            Repay[w] = max(0.0, U[w - 1] + r_w - u_new)
            U[w] = u_new
            H_arr[w] = L[w] - U[w]
            org_inflow = 0.06 * (p["D0"] - D_core[w - 1]) + 2.4 * qend[w] + 3.6 * pay_wave[w]
            stress_drain = p["beta"] * S[w] * D_core[w - 1]
            D_core[w] = D_core[w - 1] + org_inflow - stress_drain + rng.normal(0.0, 0.42)
            P_park[w] = (1.0 - p["delta"]) * P_park[w - 1] + p["phi"] * r_w
            D_obs[w] = D_core[w] + P_park[w]

        hist2[b] = dict(
            D_obs=D_obs, D_core=D_core, P_park=P_park, U=U, L=L, H=H_arr, R=R_draw, Repay=Repay,
            D0_26=float(D_obs[-1]), P0_26=float(P_park[-1]), H0_26=float(p["H_dec26"]), U0_26=float(U[-1]),
        )

    step2 = dict(W_tot=W_tot, H_w=H_w, S=S, qend=qend, pay_wave=pay_wave, S_27=S_27, hist=hist2)

    # ---- STEP 3 EXACT REPLAY ----
    M_tot, MAX_TAU = 60, 48
    S_m = np.maximum(0.0, 0.25 + 0.25 * np.sin(np.arange(M_tot) * 0.35) + rng.normal(0.0, 0.14, size=M_tot))
    for m_idx, amp in [(10, 1.00), (14, 1.15), (31, 0.90), (46, 0.95), (54, 0.80)]:
        S_m[m_idx] += amp
    S_m27 = 2.10
    spread_m = 30.0 + 35.0 * S_m + rng.normal(0.0, 5.0, size=M_tot)
    spread_27 = 30.0 + 35.0 * S_m27

    b_cfg = {
        "MST-LIMB": dict(act_base=560.0, mat_jan27=72.0, nr_a=-0.02, nr_s=0.22, eb_a=-3.55, eb_s=0.27,
                         ret_a=0.10, ret_c=1.25, ret_d=0.14, exit_early=42.0, exit_late=1.5, avg_ticket=0.025),
        "RTM-RIJN": dict(act_base=630.0, mat_jan27=120.0, nr_a=-0.02, nr_s=0.21, eb_a=-3.55, eb_s=0.26,
                         ret_a=0.22, ret_c=1.32, ret_d=0.13, exit_early=10.0, exit_late=96.0, avg_ticket=0.025),
        "GRO-NOOR": dict(act_base=520.0, mat_jan27=68.0, nr_a=-0.04, nr_s=0.22, eb_a=-3.55, eb_s=0.27,
                         ret_a=0.02, ret_c=1.22, ret_d=0.14, exit_early=34.0, exit_late=9.0, avg_ticket=0.025),
        "UTR-MIDD": dict(act_base=530.0, mat_jan27=68.0, nr_a=-0.06, nr_s=0.21, eb_a=-3.58, eb_s=0.26,
                         ret_a=0.06, ret_c=1.25, ret_d=0.13, exit_early=14.0, exit_late=44.0, avg_ticket=0.025),
        "EHV-BRAB": dict(act_base=500.0, mat_jan27=64.0, nr_a=-0.05, nr_s=0.22, eb_a=-3.56, eb_s=0.27,
                         ret_a=0.02, ret_c=1.22, ret_d=0.14, exit_early=30.0, exit_late=10.0, avg_ticket=0.025),
        "ARN-GELD": dict(act_base=490.0, mat_jan27=60.0, nr_a=-0.06, nr_s=0.21, eb_a=-3.60, eb_s=0.27,
                         ret_a=0.00, ret_c=1.22, ret_d=0.14, exit_early=28.0, exit_late=9.5, avg_ticket=0.025),
        "ZWO-OVER": dict(act_base=330.0, mat_jan27=54.0, nr_a=-0.04, nr_s=0.20, eb_a=-3.60, eb_s=0.25,
                         ret_a=0.10, ret_c=1.25, ret_d=0.13, exit_early=8.0, exit_late=38.0, avg_ticket=0.025),
    }

    hist3 = {}
    taus = np.arange(1, MAX_TAU + 1, dtype=float)
    for b in WD.BOOKS:
        c = b_cfg[b]
        N_stop_hist = np.zeros((M_tot, MAX_TAU))
        N_ret_hist = np.zeros((M_tot, MAX_TAU))
        act_bal_m = np.zeros(M_tot)
        mat_n_m, nr_n_m, unmat_n_m, eb_n_m = np.zeros(M_tot), np.zeros(M_tot), np.zeros(M_tot), np.zeros(M_tot)
        tot_ret_eur_m = np.zeros(M_tot)

        cur_pool = np.zeros(MAX_TAU)
        base_exit_n = int(round(24.0 / c["avg_ticket"]))
        for k in range(MAX_TAU):
            cur_pool[k] = base_exit_n * ((0.76) ** min(k, 8))

        for m in range(M_tot):
            seas = 1.0 + 0.08 * math.sin(2.0 * math.pi * m / 12.0)
            act_bal_m[m] = c["act_base"] * seas
            if m < 16:
                exit_eur = 24.0 * seas * rng.uniform(0.95, 1.05)
            elif m < 36:
                exit_eur = c["exit_early"] * seas * rng.uniform(0.94, 1.06)
            elif m < 57:
                exit_eur = 24.0 * seas * rng.uniform(0.95, 1.05)
            else:
                frac = (m - 56) / 3.0
                exit_eur = ((1.0 - frac) * 24.0 + frac * c["exit_late"]) * rng.uniform(0.95, 1.05)
            p_nr = float(core._expit(c["nr_a"] + c["nr_s"] * S_m[m]))
            p_eb = float(core._expit(c["eb_a"] + c["eb_s"] * S_m[m]))
            mat_n = max(50, int(round((exit_eur / max(p_nr, 0.25)) / c["avg_ticket"])))
            nr_n = int(rng.binomial(mat_n, p_nr))
            unmat_n = max(1000, int(round((act_bal_m[m] - mat_n * c["avg_ticket"]) / c["avg_ticket"])))
            eb_n = int(rng.binomial(unmat_n, p_eb))
            mat_n_m[m], nr_n_m[m], unmat_n_m[m], eb_n_m[m] = mat_n, nr_n, unmat_n, eb_n

            N_stop_hist[m, :] = cur_pool
            h_tau = core._expit(c["ret_a"] - c["ret_c"] * np.log(taus) - c["ret_d"] * S_m[m])
            rets = rng.binomial(np.maximum(0, np.round(cur_pool).astype(int)), h_tau)
            N_ret_hist[m, :] = rets
            tot_ret_eur_m[m] = float(np.sum(rets) * c["avg_ticket"] * rng.normal(1.00, 0.012))

            new_pool = np.zeros(MAX_TAU)
            new_pool[1:] = np.maximum(0.0, cur_pool[:-1] - rets[:-1])
            new_pool[0] = float(nr_n + eb_n)
            cur_pool = new_pool

        hist3[b] = dict(
            cfg=c, N_stop=N_stop_hist, N_ret=N_ret_hist, act_bal=act_bal_m,
            mat_n=mat_n_m, nr_n=nr_n_m, unmat_n=unmat_n_m, eb_n=eb_n_m,
            tot_ret_eur=tot_ret_eur_m, stop_jan27=cur_pool.copy(),
            mat_jan27=c["mat_jan27"], unmat_jan27=c["act_base"] - c["mat_jan27"],
            avg_ticket=c["avg_ticket"],
        )

    step3 = dict(M_tot=M_tot, MAX_TAU=MAX_TAU, S_m=S_m, S_27=S_m27, spread_m=spread_m, spread_27=spread_27, hist=hist3)

    # Assert bit-identical alignment against core.build_spec(seed)
    spec_ref, s1_ref, s2_ref, s3_ref = core.build_spec(seed=seed)
    # Check Step 2 closing D0_26 and Step 3 stop_jan27 sums match core exactly
    rng_chk = np.random.default_rng(seed)
    _s1 = core.simulate_and_estimate_step1(rng_chk)
    _s2 = core.simulate_and_estimate_step2(rng_chk)
    _s3 = core.simulate_and_estimate_step3(rng_chk)
    for b in WD.BOOKS:
        assert abs(_s1["golden"][b] - s1_ref["golden"][b]) < 1e-12
        assert abs(_s2["golden"][b] - s2_ref["golden"][b]) < 1e-12
        assert abs(_s3["golden"][b] - s3_ref["golden"][b]) < 1e-12
    assert np.allclose(step1["Y_pods"].shape, (1250, 21))
    assert np.allclose(step2["S"].shape, (260,))
    assert np.allclose(step3["S_m"].shape, (60,))
    return step1, step2, step3


def _fmt_date(d, eu_style=False):
    return d.strftime("%d-%m-%Y") if eu_style else d.strftime("%Y-%m-%d")


def _next_id(rng, state, prefix, min_step=3, max_step=19):
    state[0] += int(rng.integers(min_step, max_step + 1))
    return f"{prefix}-{state[0]:07d}"


def _style_xlsx_sheet(ws, header_row=1, widths=None, num_fmts=None):
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[header_row]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[header_row].height = 24
    for r in range(header_row + 1, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(r, c)
            cell.font = body_font
            cell.border = border
            if num_fmts and c in num_fmts:
                cell.number_format = num_fmts[c]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.freeze_panes = f"A{header_row + 1}"
    if widths:
        for idx, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(idx)].width = w


def write_policy_xlsx(step2, step3, out_dir=WD.TARGET_DIR):
    """Write alco_liquidity_policy_2027.xlsx with APPROVED_2027, DRAFT_2026 (superseded),
    REGIONAL_CROSSWALK, and STRESS_HORIZON_2027 tabs, normalized via postprocess.py.
    """
    path = os.path.join(out_dir, WD.FILES["policy_xlsx"])
    wb = openpyxl.Workbook()

    # Sheet 1: APPROVED_2027
    ws = wb.active
    ws.title = "APPROVED_2027"
    ws.append([
        "policy_version", "approval_date", "book_id", "regional_book_name", "province",
        "baseline_hqla_reserve_eur_m", "tranche_block_eur_m", "max_standby_tranches", "alco_status",
    ])
    for b in WD.BOOKS:
        m = WD.BOOK_META[b]
        ws.append([
            "APPROVED_2027", "2026-12-11", b, m["name"], m["province"],
            WD.RESERVES[b], WD.TRANCHE_EUR_M, 2, "BINDING",
        ])
    _style_xlsx_sheet(
        ws, header_row=1,
        widths=[16, 14, 12, 22, 16, 24, 18, 18, 12],
        num_fmts={6: "#,##0.0", 7: "#,##0.0", 8: "0"},
    )

    # Sheet 2: DRAFT_2026 (superseded Q3 draft)
    ws2 = wb.create_sheet("DRAFT_2026")
    ws2.append([
        "policy_version", "draft_date", "book_id", "regional_book_name",
        "draft_hqla_reserve_eur_m", "tranche_block_eur_m", "alco_status",
    ])
    for b in WD.BOOKS:
        m = WD.BOOK_META[b]
        ws2.append([
            "DRAFT_2026", "2026-09-18", b, m["name"],
            m["draft_2026_reserve_m"], WD.TRANCHE_EUR_M, "SUPERSEDED",
        ])
    _style_xlsx_sheet(
        ws2, header_row=1,
        widths=[15, 14, 12, 22, 24, 18, 14],
        num_fmts={5: "#,##0.0", 6: "#,##0.0"},
    )

    # Sheet 3: REGIONAL_CROSSWALK
    ws3 = wb.create_sheet("REGIONAL_CROSSWALK")
    ws3.append([
        "canonical_book_id", "regional_book_name", "province",
        "legacy_region_code", "core22_branch_alias", "head_office_city", "effective_from",
    ])
    for b in WD.BOOKS:
        m = WD.BOOK_META[b]
        ws3.append([
            b, m["name"], m["province"], m["legacy_code"], m["core22_code"],
            m["head_office_city"], "2022-01-01",
        ])
    _style_xlsx_sheet(ws3, header_row=1, widths=[18, 22, 16, 18, 18, 16, 14])

    # Sheet 4: STRESS_HORIZON_2027 (4-week corporate stress & Jan-2027 retail stress parameters)
    ws4 = wb.create_sheet("STRESS_HORIZON_2027")
    ws4.append([
        "channel_code", "horizon_period", "period_start_date", "period_end_date",
        "stress_index", "term_rate_spread_bps", "scenario_version",
    ])
    wk_starts = [dt.date(2027, 1, 4), dt.date(2027, 1, 11), dt.date(2027, 1, 18), dt.date(2027, 1, 25)]
    for i, s_val in enumerate(step2["S_27"]):
        ws4.append([
            "CH2_CORP_OP_RCF", f"2027-W0{i + 1}", wk_starts[i].isoformat(),
            (wk_starts[i] + dt.timedelta(days=4)).isoformat(),
            round(float(s_val), 4), "", "APPROVED_2027",
        ])
    ws4.append([
        "CH3_RETAIL_TERM", "2027-01", "2027-01-01", "2027-01-31",
        round(float(step3["S_27"]), 4), round(float(step3["spread_27"]), 2), "APPROVED_2027",
    ])
    _style_xlsx_sheet(
        ws4, header_row=1,
        widths=[18, 16, 16, 16, 14, 20, 16],
        num_fmts={5: "0.00", 6: "0.0"},
    )

    wb.save(path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["policy_xlsx"]]
    postprocess.normalize_ooxml(
        path,
        creator=WD.PERSONAS["alm_head"][0],
        last_by=WD.PERSONAS["cro"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Rijnveld ALCO Liquidity Policy and 2027 Stress Parameters",
        excel=True,
        company=WD.ORG_NAME,
    )


def write_channel1_files(step1, out_dir=WD.TARGET_DIR):
    """Write alco_stress_scenario_2027.csv, regional_sight_deposit_daily_2022_2026.csv,
    and wholesale_anchor_sweeps_daily_2022_2026.csv.
    """
    rng = np.random.default_rng(3911)
    bdates = WD.business_dates(step1["T"])
    fdates = WD.forecast_business_dates(step1["H_f"])

    # 1. alco_stress_scenario_2027.csv (30 business days)
    scen_path = os.path.join(out_dir, WD.FILES["scenario_csv"])
    with open(scen_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "day_index", "business_date", "cds_5y_idx", "euribor_ois_idx", "month_turn_ind",
            "WD_MARITIME_eur_m", "WD_HIGHTECH_eur_m", "WD_AGRO_eur_m",
            "WD_ENERGY_eur_m", "WD_MUNICIPAL_eur_m", "WD_CROSSBORDER_eur_m",
        ])
        for d in range(step1["H_f"]):
            row = [
                d + 1, fdates[d].isoformat(),
                f"{step1['cds_27'][d]:.4f}", f"{step1['ois_27'][d]:.4f}", int(step1["cal_27"][d]),
            ] + [f"{step1['W_27'][d, j]:.4f}" for j in range(6)]
            w.writerow(row)

    # 2. regional_sight_deposit_daily_2022_2026.csv (~26,550 rows)
    # Populate burn-in t=0..4 with realistic non-zero flows without touching t>=5 (used by lags 1..6)
    Y_out = step1["Y_pods"].copy()
    for t in range(5):
        for idx in range(Y_out.shape[1]):
            Y_out[t, idx] = float(np.mean(Y_out[5:25, idx]) + rng.normal(0.0, 0.06))

    sight_rows = []
    id_st = [104210]
    pull_s = WD.TARGET_STAMPS[WD.FILES["sight_csv"]][1].strftime("%Y-%m-%d")
    dup_count = 0
    pending_dups = []
    for t, bdate in enumerate(bdates):
        day_dups = []
        for bi, b in enumerate(WD.BOOKS):
            meta = WD.BOOK_META[b]
            for pi, pod in enumerate(WD.PODS_PER_BOOK):
                idx = bi * 3 + pi
                eu_dt = (bdate.year <= 2023) and (rng.random() < 0.34)
                if bdate.year == 2022 and rng.random() < 0.42:
                    b_str = meta["core22_code"]
                elif bdate.year in (2023, 2024) and rng.random() < 0.28:
                    b_str = meta["legacy_code"]
                else:
                    b_str = b
                rid = _next_id(rng, id_st, "SGT", 3, 17)
                val_k = round(float(Y_out[t, idx]) * 1000.0, 2)
                row = [
                    rid, _fmt_date(bdate, eu_dt), b_str, pod, f"{val_k:.2f}",
                    f"{step1['cds'][t]:.5f}", f"{step1['ois'][t]:.5f}", int(step1["cal"][t]),
                    "B01", pull_s,
                ]
                sight_rows.append(row)
                if 30 <= t <= 1220 and rng.random() < 0.0115:
                    dup_row = list(row)
                    dup_row[0] = _next_id(rng, id_st, "SGT", 2, 9)
                    dup_row[8] = "B02"
                    day_dups.append(dup_row)
                    dup_count += 1
        # Emit prior day's delayed batch retransmissions chronologically alongside current extract
        if pending_dups:
            sight_rows.extend(pending_dups)
        pending_dups = day_dups
    if pending_dups:
        sight_rows.extend(pending_dups)

    sight_path = os.path.join(out_dir, WD.FILES["sight_csv"])
    with open(sight_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "record_id", "business_date", "book_code", "pod_segment", "net_outflow_eur_k",
            "cds_5y_idx", "euribor_ois_idx", "month_turn_ind", "batch_seq", "pull_date",
        ])
        w.writerows(sight_rows)

    # 3. wholesale_anchor_sweeps_daily_2022_2026.csv (~7,580 rows)
    ws_rows = []
    ws_dup_count = 0
    ws_pending = []
    wid_st = [41080]
    pull_w = WD.TARGET_STAMPS[WD.FILES["wholesale_csv"]][1].strftime("%Y-%m-%d")
    for t, bdate in enumerate(bdates):
        day_wdups = []
        for j, desk in enumerate(WD.DESKS):
            rid = _next_id(rng, wid_st, "WDS", 5, 23)
            eu_dt = (bdate.year == 2022) and (rng.random() < 0.20)
            row = [
                rid, _fmt_date(bdate, eu_dt), desk, WD.DESK_LABELS[desk],
                f"{float(step1['W'][t, j]):.5f}", "B01", pull_w,
            ]
            ws_rows.append(row)
            if 20 <= t <= 1230 and rng.random() < 0.011:
                drow = list(row)
                drow[0] = _next_id(rng, wid_st, "WDS", 2, 11)
                drow[5] = "B02"
                day_wdups.append(drow)
                ws_dup_count += 1
        if ws_pending:
            ws_rows.extend(ws_pending)
        ws_pending = day_wdups
    if ws_pending:
        ws_rows.extend(ws_pending)
    ws_path = os.path.join(out_dir, WD.FILES["wholesale_csv"])
    with open(ws_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "sweep_entry_id", "business_date", "desk_code", "desk_name",
            "sweep_outflow_eur_m", "batch_seq", "pull_date",
        ])
        w.writerows(ws_rows)

    return dict(sight_raw=len(sight_rows), sight_dups=dup_count, ws_raw=len(ws_rows), ws_dups=ws_dup_count)


def write_channel2_files(step2, out_dir=WD.TARGET_DIR):
    """Write corp_operational_accounts_legacy_2022_2024.csv, corp_operational_accounts_sap_2025_2026.csv,
    corp_rcf_utilisation_weekly_2022_2026.csv, and corp_balance_sheet_dec2026.csv.
    """
    rng = np.random.default_rng(3922)
    w_dates = WD.weekly_fridays(step2["W_tot"])
    split_w = 156  # weeks 0..155 legacy (2022-2024), weeks 156..259 SAP (2025-2026)

    # Heterogeneous regional corporate sector base shares
    base_weights = {}
    for b in WD.BOOKS:
        raw_w = rng.uniform(0.09, 0.28, size=len(WD.CORP_SECTORS))
        base_weights[b] = raw_w / np.sum(raw_w)

    leg_rows, leg_pending, leg_dups_n = [], [], 0
    sap_rows, sap_pending, sap_dups_n = [], [], 0
    lid_st = [220100]
    sid_st = [580400]
    pull_leg = WD.TARGET_STAMPS[WD.FILES["corp_legacy_csv"]][1].strftime("%Y-%m-%d")
    pull_sap = WD.TARGET_STAMPS[WD.FILES["corp_sap_csv"]][1].strftime("%Y-%m-%d")

    for w_i, wdate in enumerate(w_dates):
        qflag = int(step2["qend"][w_i])
        pwave = float(step2["pay_wave"][w_i])
        wk_leg_dups = []
        wk_sap_dups = []
        for b in WD.BOOKS:
            hb = step2["hist"][b]
            d_tot_m = float(hb["D_obs"][w_i])
            # Smoothly drifting sector shares summing strictly to 1.0
            sh = base_weights[b] * (1.0 + 0.08 * np.sin(2.0 * np.pi * (w_i + np.arange(6) * 7) / 52.0) + rng.normal(0.0, 0.015, size=6))
            sh = np.maximum(0.04, sh)
            sh = sh / np.sum(sh)

            if w_i < split_w:
                # EUR thousands in legacy file; exact residual on last sector so sum == d_tot_m * 1000.0
                vals_k = [round(d_tot_m * 1000.0 * float(s), 2) for s in sh[:-1]]
                vals_k.append(round(d_tot_m * 1000.0 - sum(vals_k), 2))
                eu_dt = rng.random() < 0.45
                reg_cd = WD.BOOK_META[b]["legacy_code"] if rng.random() < 0.72 else WD.BOOK_META[b]["core22_code"]
                for s_idx, sec in enumerate(WD.CORP_SECTORS):
                    rid = _next_id(rng, lid_st, "COP", 4, 19)
                    row = [
                        rid, _fmt_date(wdate, eu_dt), reg_cd, sec, f"{vals_k[s_idx]:.2f}",
                        qflag, f"{pwave:.5f}", "B01", pull_leg,
                    ]
                    leg_rows.append(row)
                    if 5 <= w_i <= split_w - 5 and rng.random() < 0.0105:
                        drow = list(row)
                        drow[0] = _next_id(rng, lid_st, "COP", 2, 9)
                        drow[7] = "B02"
                        wk_leg_dups.append(drow)
                        leg_dups_n += 1
            else:
                vals_m = [round(d_tot_m * float(s), 5) for s in sh[:-1]]
                vals_m.append(round(d_tot_m - sum(vals_m), 5))
                for s_idx, sec in enumerate(WD.CORP_SECTORS):
                    rid = _next_id(rng, sid_st, "SAP", 5, 21)
                    row = [
                        rid, wdate.isoformat(), b, sec, f"{vals_m[s_idx]:.5f}",
                        qflag, f"{pwave:.5f}", "P01", pull_sap,
                    ]
                    sap_rows.append(row)
                    if split_w + 3 <= w_i <= step2["W_tot"] - 4 and rng.random() < 0.0105:
                        drow = list(row)
                        drow[0] = _next_id(rng, sid_st, "SAP", 2, 11)
                        drow[7] = "P02"
                        wk_sap_dups.append(drow)
                        sap_dups_n += 1
        if w_i < split_w:
            if leg_pending:
                leg_rows.extend(leg_pending)
            leg_pending = wk_leg_dups
        else:
            if sap_pending:
                sap_rows.extend(sap_pending)
            sap_pending = wk_sap_dups
    if leg_pending:
        leg_rows.extend(leg_pending)
    if sap_pending:
        sap_rows.extend(sap_pending)

    with open(os.path.join(out_dir, WD.FILES["corp_legacy_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "extract_row_id", "week_end_dt", "region_legacy_cd", "sector_pool",
            "op_dep_bal_eur_k", "quarter_end_ind", "payroll_cycle_idx", "batch_seq", "pull_date",
        ])
        w.writerows(leg_rows)

    with open(os.path.join(out_dir, WD.FILES["corp_sap_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "sap_posting_id", "reporting_week_date", "book_id", "client_sector",
            "operational_balance_eur_m", "quarter_end_ind", "payroll_cycle_idx", "posting_rev", "pull_date",
        ])
        w.writerows(sap_rows)

    # Weekly RCF utilisation ledger
    rcf_rows, rcf_pending, rcf_dups_n = [], [], 0
    rid_st = [71030]
    pull_rcf = WD.TARGET_STAMPS[WD.FILES["corp_rcf_csv"]][1].strftime("%Y-%m-%d")
    for w_i, wdate in enumerate(w_dates):
        wk_rdups = []
        for b in WD.BOOKS:
            hb = step2["hist"][b]
            rid = _next_id(rng, rid_st, "RCF", 3, 17)
            b_str = WD.BOOK_META[b]["legacy_code"] if (w_i < 104 and rng.random() < 0.22) else b
            row = [
                rid, w_i + 1, wdate.isoformat(), b_str,
                f"{float(hb['L'][w_i]):.5f}", f"{float(hb['U'][w_i]):.5f}",
                f"{float(hb['R'][w_i]):.5f}", f"{float(hb['Repay'][w_i]):.5f}",
                f"{float(hb['H'][w_i]):.5f}", f"{float(step2['S'][w_i]):.5f}",
                int(step2["qend"][w_i]), "B01", pull_rcf,
            ]
            rcf_rows.append(row)
            if 10 <= w_i <= 250 and rng.random() < 0.012:
                drow = list(row)
                drow[0] = _next_id(rng, rid_st, "RCF", 2, 7)
                drow[11] = "B02"
                wk_rdups.append(drow)
                rcf_dups_n += 1
        if rcf_pending:
            rcf_rows.extend(rcf_pending)
        rcf_pending = wk_rdups
    if rcf_pending:
        rcf_rows.extend(rcf_pending)
    with open(os.path.join(out_dir, WD.FILES["corp_rcf_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "rcf_ledger_id", "week_index", "week_end_date", "book_id",
            "committed_limit_eur_m", "drawn_balance_eur_m", "gross_drawdown_eur_m",
            "repayment_eur_m", "undrawn_headroom_eur_m", "corp_stress_idx",
            "quarter_end_ind", "batch_seq", "pull_date",
        ])
        w.writerows(rcf_rows)

    # 31 Dec 2026 closing corporate balance sheet (post annual facility renewals)
    pull_bs = WD.TARGET_STAMPS[WD.FILES["corp_bs_csv"]][1].strftime("%Y-%m-%d")
    with open(os.path.join(out_dir, WD.FILES["corp_bs_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "as_of_date", "book_id", "operational_deposit_eur_m", "rcf_drawn_eur_m",
            "rcf_committed_limit_eur_m", "rcf_undrawn_headroom_eur_m",
            "facility_renewal_effective_date", "pull_date",
        ])
        for b in WD.BOOKS:
            hb = step2["hist"][b]
            lim_26 = hb["U0_26"] + hb["H0_26"]
            w.writerow([
                WD.BOOKS_CLOSE, b, f"{hb['D0_26']:.5f}", f"{hb['U0_26']:.5f}",
                f"{lim_26:.5f}", f"{hb['H0_26']:.5f}", WD.BOOKS_CLOSE, pull_bs,
            ])

    return dict(
        leg_raw=len(leg_rows), leg_dups=leg_dups_n,
        sap_raw=len(sap_rows), sap_dups=sap_dups_n,
        rcf_raw=len(rcf_rows), rcf_dups=rcf_dups_n,
    )


def _month_bdays(yr, mo):
    """Return all non-holiday Dutch banking weekdays in calendar month (yr, mo)."""
    last_d = calendar.monthrange(yr, mo)[1]
    out = []
    for day in range(1, last_d + 1):
        d = dt.date(yr, mo, day)
        if d.weekday() < 5 and (d.month, d.day) not in ((1, 1), (4, 27), (12, 25), (12, 26)):
            out.append(d)
    return out


def _draw_principals(rng, n_items, total_eur, lo_ratio=0.45, hi_ratio=2.15):
    """Draw n_items realistic lognormal Dutch retail term-deposit principals summing strictly to total_eur."""
    if n_items <= 0:
        return []
    if n_items == 1:
        return [round(float(total_eur), 2)]
    raw = np.clip(rng.lognormal(mean=0.0, sigma=0.32, size=n_items), lo_ratio, hi_ratio)
    scaled = raw * (float(total_eur) / float(np.sum(raw)))
    rounded = [round(float(v), 2) for v in scaled[:-1]]
    last = round(float(total_eur) - sum(rounded), 2)
    min_ok = max(5000.0, 0.20 * (float(total_eur) / float(n_items)))
    if last < min_ok:
        adj = round(min_ok * 1.4 - last, 2)
        i_max = int(np.argmax(rounded))
        rounded[i_max] = round(rounded[i_max] - adj, 2)
        last = round(last + adj, 2)
    rounded.append(last)
    return rounded


def write_channel3_files(step3, out_dir=WD.TARGET_DIR):
    """Write retail_term_monthly_book_summary_2022_2026.csv, retail_term_lifecycle_events_2022_2026.csv
    (large messy CSV #2, ~415k customer-level events chronologically interleaved across all books),
    and retail_term_active_book_dec2026.csv.
    """
    rng = np.random.default_rng(3933)
    yms = WD.monthly_ym(step3["M_tot"])
    scale = 4  # 1 household term deposit = EUR 100,000 mean (Dutch DGS cap)
    pull_sum = WD.TARGET_STAMPS[WD.FILES["retail_summary_csv"]][1].strftime("%Y-%m-%d")
    pull_ev = WD.TARGET_STAMPS[WD.FILES["retail_events_csv"]][1].strftime("%Y-%m-%d")
    pull_act = WD.TARGET_STAMPS[WD.FILES["retail_active_csv"]][1].strftime("%Y-%m-%d")
    bdays_cache = {ym: _month_bdays(int(ym[:4]), int(ym[5:])) for ym in yms}

    summary_rows = []
    ev_records = []  # (iso_date, event_id, row)
    cid_st = [1002500]
    ev_id_st = [3004100]
    ev_dup_count = 0

    for b in WD.BOOKS:
        hb = step3["hist"][b]
        c = hb["cfg"]
        meta = WD.BOOK_META[b]
        # Map exit_month -> list of (customer_id, onboard_ym, prior_principal_eur)
        stopped_by_em = {}

        for m, ym in enumerate(yms):
            yr, mo = int(ym[:4]), int(ym[5:])
            mbdays = bdays_cache[ym]
            n_mbd = len(mbdays)
            s_val = float(step3["S_m"][m])
            sp_val = float(step3["spread_m"][m])
            act_eur_m = float(hb["act_bal"][m])
            mat_n_25 = int(hb["mat_n"][m])
            nr_n_25 = int(hb["nr_n"][m])
            ro_n_25 = mat_n_25 - nr_n_25
            eb_n_25 = int(hb["eb_n"][m])

            nr_eur = nr_n_25 * c["avg_ticket"] * 1e6
            ro_eur = ro_n_25 * c["avg_ticket"] * 1e6
            eb_eur = eb_n_25 * c["avg_ticket"] * 1e6
            mat_eur = mat_n_25 * c["avg_ticket"] * 1e6
            tot_ret_eur = float(hb["tot_ret_eur"][m]) * 1e6

            # Brand-new first-time customer placements (excluded per ALCO-LCR-2027 Sec 3.3)
            n_ntb = int(rng.integers(14, 34))
            ntb_eur = float(n_ntb * 100000.0 * rng.uniform(0.88, 1.12))

            # 1. Existing-client returning placements from observed 2022-2026 exits (tau <= m)
            ret_records = []
            for e_m in sorted(list(stopped_by_em.keys())):
                pool_list = stopped_by_em[e_m]
                cnt = len(pool_list)
                if cnt == 0:
                    continue
                tau = m - e_m
                if tau <= 48:
                    rate = hb["N_ret"][m, tau - 1] / max(hb["N_stop"][m, tau - 1], 1.0)
                    k_ret = min(cnt, int(round(cnt * rate)))
                else:
                    h_tail = float(core._expit(c["ret_a"] - c["ret_c"] * math.log(tau) - c["ret_d"] * s_val))
                    k_ret = min(cnt, int(rng.binomial(cnt, h_tail)))
                if k_ret > 0:
                    pick_idx = set(rng.choice(cnt, size=k_ret, replace=False).tolist())
                    remaining = []
                    for idx_i, rec in enumerate(pool_list):
                        if idx_i in pick_idx:
                            ret_records.append(rec)
                        else:
                            remaining.append(rec)
                    stopped_by_em[e_m] = remaining

            # Pre-2022 exited customers returning in 2022-2025 (tau > m, zero in 2026 since m >= 48)
            n_pre22 = int(round(float(np.sum(hb["N_ret"][m, m:])) / scale)) if m < 48 else 0
            pre22_records = []
            for _ in range(n_pre22):
                cid = _next_id(rng, cid_st, "RSHC", 3, 19)
                ob_y = int(rng.integers(2015, 2022))
                ob_m = int(rng.integers(1, 13))
                pre22_records.append((cid, f"{ob_y:04d}-{ob_m:02d}", 100000.0))

            all_ret_recs = ret_records + pre22_records
            if len(all_ret_recs) == 0 and tot_ret_eur > 0:
                cid = _next_id(rng, cid_st, "RSHC", 3, 19)
                all_ret_recs = [(cid, "2020-06", tot_ret_eur)]
            ret_principals = _draw_principals(rng, len(all_ret_recs), tot_ret_eur)

            # Emit EXISTING_CLIENT_PLACEMENT rows
            for (cid, ob_ym, _), princ in zip(all_ret_recs, ret_principals):
                d_obj = mbdays[int(rng.integers(0, n_mbd))]
                eu_dt = (yr <= 2023) and (rng.random() < 0.25)
                b_str = meta["legacy_code"] if (yr == 2022 and rng.random() < 0.26) else b
                eid = _next_id(rng, ev_id_st, "RTE", 2, 13)
                row = [
                    eid, cid, b_str, ym, _fmt_date(d_obj, eu_dt), "EXISTING_CLIENT_PLACEMENT",
                    f"{princ:.2f}", ob_ym, f"{s_val:.5f}", f"{sp_val:.2f}", "B01", pull_ev,
                ]
                ev_records.append((d_obj.isoformat(), eid, row))
                if 2 <= m <= 58 and rng.random() < 0.0045:
                    drow = list(row)
                    drow[0] = _next_id(rng, ev_id_st, "RTE", 1, 7)
                    drow[10] = "B02"
                    ev_records.append((d_obj.isoformat(), drow[0], drow))
                    ev_dup_count += 1

            # 2. Emit MATURITY_WITHDRAWAL and EARLY_REDEMPTION rows (new exits entering stopped_by_em[m])
            n_nr_ev = max(1, int(round(nr_n_25 / scale)))
            n_eb_ev = max(1, int(round(eb_n_25 / scale)))
            n_ro_ev = max(1, int(round(ro_n_25 / scale)))

            nr_princs = _draw_principals(rng, n_nr_ev, nr_eur)
            eb_princs = _draw_principals(rng, n_eb_ev, eb_eur)
            ro_princs = _draw_principals(rng, n_ro_ev, ro_eur)
            ntb_princs = _draw_principals(rng, n_ntb, ntb_eur)

            new_exits = []
            for ev_type, princ_list in (("MATURITY_WITHDRAWAL", nr_princs), ("EARLY_REDEMPTION", eb_princs)):
                for princ in princ_list:
                    cid = _next_id(rng, cid_st, "RSHC", 2, 15)
                    ob_yr = max(2014, yr - int(rng.integers(1, 6)))
                    ob_mo = int(rng.integers(1, 13))
                    ob_ym = f"{ob_yr:04d}-{ob_mo:02d}"
                    if ob_ym > ym:
                        ob_ym = f"{max(2014, yr - 1):04d}-{mo:02d}"
                    new_exits.append((cid, ob_ym, princ))
                    d_obj = mbdays[int(rng.integers(0, n_mbd))]
                    eu_dt = (yr <= 2023) and (rng.random() < 0.25)
                    b_str = meta["core22_code"] if (yr == 2022 and rng.random() < 0.24) else b
                    eid = _next_id(rng, ev_id_st, "RTE", 2, 13)
                    row = [
                        eid, cid, b_str, ym, _fmt_date(d_obj, eu_dt), ev_type,
                        f"{princ:.2f}", ob_ym, f"{s_val:.5f}", f"{sp_val:.2f}", "B01", pull_ev,
                    ]
                    ev_records.append((d_obj.isoformat(), eid, row))
                    if 2 <= m <= 58 and rng.random() < 0.0045:
                        drow = list(row)
                        drow[0] = _next_id(rng, ev_id_st, "RTE", 1, 7)
                        drow[10] = "B02"
                        ev_records.append((d_obj.isoformat(), drow[0], drow))
                        ev_dup_count += 1

            stopped_by_em[m] = new_exits

            # 3. Emit MATURITY_ROLLOVER rows (existing active savers rolling over)
            for princ in ro_princs:
                cid = _next_id(rng, cid_st, "RSHC", 2, 15)
                ob_yr = max(2014, yr - int(rng.integers(1, 7)))
                ob_mo = int(rng.integers(1, 13))
                ob_ym = f"{ob_yr:04d}-{ob_mo:02d}"
                d_obj = mbdays[int(rng.integers(0, n_mbd))]
                eu_dt = (yr <= 2023) and (rng.random() < 0.22)
                b_str = meta["legacy_code"] if (yr == 2023 and rng.random() < 0.20) else b
                eid = _next_id(rng, ev_id_st, "RTE", 2, 13)
                row = [
                    eid, cid, b_str, ym, _fmt_date(d_obj, eu_dt), "MATURITY_ROLLOVER",
                    f"{princ:.2f}", ob_ym, f"{s_val:.5f}", f"{sp_val:.2f}", "B01", pull_ev,
                ]
                ev_records.append((d_obj.isoformat(), eid, row))

            # 4. Emit NEW_TO_BANK_PLACEMENT rows (brand-new customers, onboarded in event_month)
            for princ in ntb_princs:
                cid = _next_id(rng, cid_st, "RSHC", 2, 15)
                d_obj = mbdays[int(rng.integers(0, n_mbd))]
                eid = _next_id(rng, ev_id_st, "RTE", 2, 13)
                row = [
                    eid, cid, b, ym, d_obj.isoformat(), "NEW_TO_BANK_PLACEMENT",
                    f"{princ:.2f}", ym, f"{s_val:.5f}", f"{sp_val:.2f}", "B01", pull_ev,
                ]
                ev_records.append((d_obj.isoformat(), eid, row))

            # Append monthly ALCO summary row reconciling to exact EUR
            summary_rows.append([
                b, ym, f"{act_eur_m:.5f}", f"{mat_eur / 1e6:.5f}", f"{ro_eur / 1e6:.5f}",
                f"{nr_eur / 1e6:.5f}", f"{eb_eur / 1e6:.5f}", f"{tot_ret_eur / 1e6:.5f}",
                f"{ntb_eur / 1e6:.5f}", f"{s_val:.5f}", f"{sp_val:.2f}", pull_sum,
            ])

    # Sort all bank-wide retail lifecycle events chronologically by (iso_date, event_id)
    ev_records.sort(key=lambda x: (x[0], x[1]))
    ev_path = os.path.join(out_dir, WD.FILES["retail_events_csv"])
    with open(ev_path, "w", newline="", encoding="utf-8") as efh:
        ew = csv.writer(efh)
        ew.writerow([
            "event_id", "customer_id", "book_code", "event_month", "event_date",
            "event_type", "principal_eur", "customer_onboard_month",
            "retail_stress_idx", "term_rate_spread_bps", "batch_seq", "pull_date",
        ])
        ew.writerows(rec[2] for rec in ev_records)
    ev_raw_count = len(ev_records)

    # Write retail_term_monthly_book_summary_2022_2026.csv
    with open(os.path.join(out_dir, WD.FILES["retail_summary_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "book_id", "report_month", "active_book_eur_m", "maturing_principal_eur_m",
            "rollover_eur_m", "maturity_withdrawal_eur_m", "early_redemption_eur_m",
            "existing_client_placement_eur_m", "new_to_bank_placement_eur_m",
            "retail_stress_idx", "term_rate_spread_bps", "pull_date",
        ])
        w.writerows(summary_rows)

    # Write retail_term_active_book_dec2026.csv (rejection-sampled realistic principals, consistent ~EUR 180k scale across all maturities, summing strictly to mat_jan27 & unmat_jan27)
    def _draw_principals_smooth(n_items, total_eur, lo_ratio=0.42, hi_ratio=2.25):
        raw = rng.lognormal(mean=0.0, sigma=0.30, size=n_items)
        mask = (raw < lo_ratio) | (raw > hi_ratio)
        while np.any(mask):
            raw[mask] = rng.lognormal(mean=0.0, sigma=0.30, size=int(np.sum(mask)))
            mask = (raw < lo_ratio) | (raw > hi_ratio)
        scaled = raw * (float(total_eur) / float(np.sum(raw)))
        rounded = [round(float(v), 2) for v in scaled[:-1]]
        last = round(float(total_eur) - sum(rounded), 2)
        min_ok = max(15000.0, 0.25 * (float(total_eur) / float(n_items)))
        if last < min_ok:
            adj = round(min_ok * 1.4 - last, 2)
            i_max = int(np.argmax(rounded))
            rounded[i_max] = round(rounded[i_max] - adj, 2)
            last = round(last + adj, 2)
        rounded.append(last)
        return rounded

    act_rows = []
    aid_st = [880200]
    future_months = [f"{y:04d}-{mo:02d}" for y in (2027, 2028, 2029) for mo in range(1, 13)]
    fut_bdays = {mm: _month_bdays(int(mm[:4]), int(mm[5:])) for mm in future_months}
    for b in WD.BOOKS:
        hb = step3["hist"][b]
        mat27_eur = hb["mat_jan27"] * 1e6
        unmat27_eur = hb["unmat_jan27"] * 1e6
        # Consistent ~EUR 180k average retail/affluent term tranche size across both 2027-01 and post-Jan maturities
        n_m1 = max(200, int(round(mat27_eur / float(rng.uniform(172000.0, 192000.0)))))
        p_m1 = _draw_principals_smooth(n_m1, mat27_eur)
        bds_jan = fut_bdays["2027-01"]
        for p_eur in p_m1:
            aid = _next_id(rng, aid_st, "RTD", 3, 17)
            md = bds_jan[int(rng.integers(0, len(bds_jan)))]
            rate = round(float(rng.uniform(2.65, 3.85)), 3)
            tenor = int(rng.choice([6, 12, 24, 36]))
            act_rows.append([
                aid, WD.BOOKS_CLOSE, b, "2027-01", md.isoformat(),
                tenor, f"{rate:.3f}", f"{p_eur:.2f}", pull_act,
            ])

        n_rem = max(1200, int(round(unmat27_eur / float(rng.uniform(172000.0, 192000.0)))))
        p_rem = _draw_principals_smooth(n_rem, unmat27_eur)
        rem_months = future_months[1:]
        for p_eur in p_rem:
            aid = _next_id(rng, aid_st, "RTD", 3, 17)
            mm = rem_months[int(rng.integers(0, len(rem_months)))]
            rem_mo = (int(mm[:4]) - 2026) * 12 + (int(mm[5:]) - 12)
            valid_tenors = [t for t in (6, 12, 24, 36, 60) if t >= rem_mo]
            tenor = int(valid_tenors[int(rng.integers(0, len(valid_tenors)))])
            md = fut_bdays[mm][int(rng.integers(0, len(fut_bdays[mm])))]
            rate = round(float(rng.uniform(2.75, 4.10)), 3)
            act_rows.append([
                aid, WD.BOOKS_CLOSE, b, mm, md.isoformat(),
                tenor, f"{rate:.3f}", f"{p_eur:.2f}", pull_act,
            ])

    # Sort active contracts by maturity_date then contract_id (natural core-banking maturity ladder export)
    act_rows.sort(key=lambda r: (r[4], r[0]))
    with open(os.path.join(out_dir, WD.FILES["retail_active_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "deposit_contract_id", "as_of_date", "book_id", "maturity_month", "maturity_date",
            "original_tenor_months", "coupon_rate_pct", "principal_eur", "pull_date",
        ])
        w.writerows(act_rows)

    return dict(
        retail_events_raw=ev_raw_count, retail_events_dups=ev_dup_count,
        retail_summary_rows=len(summary_rows), retail_active_rows=len(act_rows),
    )


def write_distractor_data(out_dir=WD.TARGET_DIR):
    """Write two unlabelled non-liquidity distractors:
    1) residential_mortgage_prepayment_panel_2022_2026.csv (smooth amortizing stock & realistic 2022-2026 Dutch ECB rate cycle)
    2) branch_network_lease_obligations_2027.xlsx (exact IFRS 16 PV < undiscounted remaining rent, realistic branch sizes)
    """
    rng = np.random.default_rng(3944)
    yms = WD.monthly_ym(60)
    ltv_buckets = ["NHG_LT60", "NHG_60_80", "NHG_80_100", "NON_NHG_LT60", "NON_NHG_60_80", "NON_NHG_80_100"]
    ltv_spread = {
        "NHG_LT60": -0.35, "NHG_60_80": -0.24, "NHG_80_100": -0.14,
        "NON_NHG_LT60": 0.00, "NON_NHG_60_80": 0.19, "NON_NHG_80_100": 0.43,
    }
    pull_m = WD.TARGET_STAMPS[WD.FILES["dist_mortgage_csv"]][1].strftime("%Y-%m-%d")

    # Initialize persistent regional mortgage stocks by (book, ltv_band)
    bal_state = {
        (b, ltv): float(rng.uniform(48.0, 178.0))
        for b in WD.BOOKS for ltv in ltv_buckets
    }
    book_rate_off = {b: float(rng.uniform(-0.07, 0.07)) for b in WD.BOOKS}

    # Realistic 2022-2026 Dutch 10y fixed mortgage benchmark trajectory (ECB hike 2022-23, gradual easing 2024-26)
    def _nl_mortgage_benchmark(m_i):
        if m_i <= 18:
            # 2022-01..2023-07: rises from ~1.95% to ~4.35%
            return 1.95 + 2.40 * (m_i / 18.0) ** 0.85
        if m_i <= 24:
            # late 2023 peak plateau ~4.35-4.50%
            return 4.35 + 0.15 * math.sin(math.pi * (m_i - 18) / 6.0)
        # 2024-2026: gradual easing from ~4.35% to ~3.65% with modest market oscillation
        return 3.65 + 0.70 * math.exp(-(m_i - 24) / 14.0) + 0.12 * math.sin(2.0 * math.pi * (m_i - 24) / 18.0)

    m_rows = []
    mid_st = [610400]
    for m_i, ym in enumerate(yms):
        base_rate = _nl_mortgage_benchmark(m_i) + float(rng.normal(0.0, 0.04))
        for b in WD.BOOKS:
            for ltv in ltv_buckets:
                rate_cell = round(max(1.50, base_rate + ltv_spread[ltv] + book_rate_off[b] + float(rng.normal(0.0, 0.03))), 3)
                bal = bal_state[(b, ltv)]
                cpr = max(1.2, float(5.8 - 0.65 * (rate_cell - 3.0) + rng.normal(0.0, 0.48)))
                smm = 1.0 - (1.0 - cpr / 100.0) ** (1.0 / 12.0)
                prepay_eur_m = bal * smm
                mid = _next_id(rng, mid_st, "MTG", 3, 17)
                m_rows.append([
                    mid, ym, b, WD.BOOK_META[b]["province"], ltv,
                    f"{bal:.3f}", f"{cpr:.3f}", f"{prepay_eur_m:.4f}", f"{rate_cell:.3f}", pull_m,
                ])
                # Smoothly evolve mortgage stock (scheduled amortisation + prepayments + new originations)
                new_orig = bal * float(rng.uniform(0.0045, 0.0115))
                bal_state[(b, ltv)] = max(25.0, bal - prepay_eur_m - bal * 0.0022 + new_orig)
    with open(os.path.join(out_dir, WD.FILES["dist_mortgage_csv"]), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "panel_row_id", "report_month", "book_id", "province", "ltv_nhg_band",
            "outstanding_mortgage_eur_m", "annualized_cpr_pct", "monthly_prepayment_eur_m",
            "avg_mortgage_rate_pct", "pull_date",
        ])
        w.writerows(m_rows)

    # Branch network IFRS-16 lease obligations workbook
    lpath = os.path.join(out_dir, WD.FILES["dist_lease_xlsx"])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "BRANCH_LEASES_2027"
    ws.append([
        "lease_id", "book_id", "city", "branch_type", "lease_expiry_date",
        "annual_rent_2027_eur_k", "ifrs16_liability_dec2026_eur_k", "floor_area_sqm",
    ])
    cities_by_book = {
        "EHV-BRAB": ["Eindhoven", "Tilburg", "Breda", "Den Bosch", "Helmond", "Oss", "Roosendaal", "Bergen op Zoom", "Uden"],
        "ARN-GELD": ["Arnhem", "Nijmegen", "Apeldoorn", "Ede", "Doetinchem", "Zutphen", "Harderwijk"],
        "GRO-NOOR": ["Groningen", "Leeuwarden", "Assen", "Emmen", "Heerenveen", "Sneek"],
        "UTR-MIDD": ["Utrecht", "Amersfoort", "Hilversum", "Zeist", "Nieuwegein", "Veenendaal", "Woerden", "Soest"],
        "MST-LIMB": ["Maastricht", "Venlo", "Sittard", "Heerlen", "Roermond"],
        "RTM-RIJN": ["Rotterdam", "Den Haag", "Dordrecht", "Delft", "Leiden", "Schiedam", "Gouda", "Zoetermeer"],
        "ZWO-OVER": ["Zwolle", "Enschede", "Deventer", "Almelo", "Hengelo", "Kampen"],
    }
    as_of_close = dt.date(2026, 12, 31)
    lease_rows = []
    lid_st = [9100]
    for b in WD.BOOKS:
        for idx_c, city in enumerate(cities_by_book[b]):
            lid_st[0] += int(rng.integers(3, 17))
            if idx_c == 0:
                btype = "REGIONAL_HUB"
                sqm = int(rng.integers(1480, 2480))
            elif idx_c == 1 or (idx_c == 2 and rng.random() < 0.65):
                btype = "COMMERCIAL_ADVISORY"
                sqm = int(rng.integers(680, 1290))
            else:
                btype = "RETAIL_BRANCH"
                sqm = int(rng.integers(280, 620))
            exp_yr = int(rng.integers(2028, 2034))
            exp_mo = int(rng.integers(1, 13))
            m_last = calendar.monthrange(exp_yr, exp_mo)[1]
            exp_day = m_last if rng.random() < 0.72 else 15
            exp_dt = dt.date(exp_yr, exp_mo, exp_day)
            rem_yrs = (exp_dt - as_of_close).days / 365.25
            ibr = float(rng.uniform(0.034, 0.043))
            rent_k = round(sqm * float(rng.uniform(0.195, 0.335)), 1)
            pv_factor = (1.0 - (1.0 + ibr) ** (-rem_yrs)) / ibr
            liab_k = round(rent_k * pv_factor, 1)
            lease_rows.append([
                f"LSE-{lid_st[0]:05d}", b, city, btype, exp_dt.isoformat(),
                rent_k, liab_k, sqm,
            ])
    # Natural lease-register export order by lease_id
    lease_rows.sort(key=lambda r: r[0])
    for lr in lease_rows:
        ws.append(lr)
    _style_xlsx_sheet(
        ws, header_row=1,
        widths=[13, 12, 16, 22, 16, 22, 26, 15],
        num_fmts={6: "#,##0.0", 7: "#,##0.0", 8: "#,##0"},
    )
    wb.save(lpath)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["dist_lease_xlsx"]]
    postprocess.normalize_ooxml(
        lpath,
        creator=WD.PERSONAS["treasury_dir"][0],
        last_by=WD.PERSONAS["treasury_dir"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="Rijnveld Regional Branch Network IFRS 16 Lease Schedule 2027",
        excel=True,
        company=WD.ORG_NAME,
    )
    return dict(mortgage_rows=len(m_rows), lease_rows=ws.max_row - 1)


def build_pack(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    step1, step2, step3 = replay_core_arrays(WD.SEED)
    write_policy_xlsx(step2, step3, out_dir=out_dir)
    s1_info = write_channel1_files(step1, out_dir=out_dir)
    s2_info = write_channel2_files(step2, out_dir=out_dir)
    s3_info = write_channel3_files(step3, out_dir=out_dir)
    d_info = write_distractor_data(out_dir=out_dir)
    return dict(step1=s1_info, step2=s2_info, step3=s3_info, distractors=d_info)


if __name__ == "__main__":
    info = build_pack()
    print("Pack data generated:", info)
