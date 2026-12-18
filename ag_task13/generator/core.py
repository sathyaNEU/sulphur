#!/usr/bin/env python3
"""ag_task13/generator/core.py -- Architecture v6 core proof for Wabash Basin Municipal Power Agency (WBMPA).

ONE single integrated, asymmetric Central Indiana regional municipal electric utility & 69 kV subtransmission
operator (Lafayette-West / Tippecanoe-Carroll-Clinton territory, MISO Zone 6, USD, as-of 2028-02-04) over a
19-month unified operational history (2026-07-01 through 2028-01-31 EST; H2 2027 statutory audit window
2027-07-01 through 2027-12-31 EST = 184 days / 4,416 hours).

Three genuinely distinct, independent ALL-HARD steps (Level 5, 25/25/25 + 15 REC + 10 IF) in different units/roles
combining non-additively (ratio composition) into four heterogeneous IURC Cause 46182 / FERC statutory filing
determinations for ONE utility (ZERO coded-unit grids, ZERO parallel additive MWh channels):

  Step 1 (reconciliation_or_entity_linkage, S1, axis=when, MWh retail billing basis):
    Rate-class AMI daily load-profile calendarization reconciling 67 asymmetric staggered CIS retail billing routes
    (60-day bi-monthly residential/municipal, 45-day commercial, 36-day industrial) across the late-Dec 2027 Polar
    Vortex + manufacturing retooling shutdown boundary (beating as-billed, uniform day-count proration, and
    utility-pooled daily weighting).

  Step 2 (definition_or_measurement_judgment, S2, axis=what, USD & MWh DER tariff settlement):
    IURC Cause 46182 (Indiana SEA 309) tariff accounting across WBMPA's single 318-account DER fleet (41 telemetry
    sites): evaluating grandfathering forfeiture (>10% inverter expansion, exporting storage, or account-holder
    transfer -> Instantaneous EDG), excluding dedicated-meter PURPA QF Buy-All/Sell-All sites, unbundling non-export
    Interruptible DR and Power-Factor financial credits from bundled CIS rider credits, inverting statutory
    1.25 * monthly MISO CPNode LMP for gross hourly EDG exports, and reconciling Legacy NEM rollover credit banks.

  Step 3 (model_or_estimator_choice -- ONLY modeling step, honestly declared -- S3, axis=unit, MWh & USD AC physics):
    Hourly 7-bus, 9-branch asymmetric 69 kV AC Newton-Raphson power flow over WBMPA's single regional subtransmission
    loop (Lafayette North, Wea Creek, Delphi, Frankfort, Wildcat Creek, Rossville, Meadow Lake) across co-flow
    Wildcat Creek Co-op wheeling, counter-flow Meadow Lake wind wheeling, reactive power Q, bus voltage sag, and
    two realistic autumn maintenance outages (8-week Lafayette-Wea reconductoring + 3-week Delphi-Wildcat insulator
    replacement), yielding total 69 kV physical losses and hourly-LMP-priced FERC Order 888 incremental co-op
    wheeling loss cost recovery.

Four heterogeneous non-additive statutory determinations (members):
  1. PCA_Tracker_Rate ($/MWh vs [-$1.00, +$1.00]/MWh symmetric IURC FAC Deadband)
  2. DER_Cost_Shift_Ratio (% of Calendarized Retail Revenue vs 2.25% IURC SEA 309 Re-Pricing Cap)
  3. Coop_Wheeling_Loss_Surcharge ($/MWh wheeled vs $2.35/MWh FERC Incremental-Loss Reopener Trigger)
  4. Agency_Native_UFE_Rate (% of Net Native Wholesale Supply vs [1.00%, 3.00%] IURC Distribution Audit Deadband)

Run:
    python3 ag_task13/generator/core.py
    python3 ag_task13/generator/core.py --seeds
"""
import itertools
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STUMPING = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
if STUMPING not in sys.path:
    sys.path.insert(0, STUMPING)
import corelib  # noqa: E402

DEFAULT_SEED = 136001
CLASSES = ("Res_ElecHeat", "Res_GasHeat", "Comm_General", "Ind_ThreeShift", "Muni_Ag_Water")
# Retail energy tariff rates ($/MWh) by rate class (used for calendarized retail revenue & NEM retail cross-subsidy)
CLASS_RETAIL_RATE = {
    "Res_ElecHeat": 124.50,
    "Res_GasHeat": 128.00,
    "Comm_General": 114.20,
    "Ind_ThreeShift": 82.60,
    "Muni_Ag_Water": 96.40,
}

# Calendar layout: 2026-07-01 through 2028-01-31 (580 days = 13,920 hours; organic non-round span)
N_DAYS = 580
N_HOURS = N_DAYS * 24
H2_2027_D0, H2_2027_D1 = 365, 549        # 2027-07-01 .. 2027-12-31 (184 days)
H2_2027_H0, H2_2027_H1 = H2_2027_D0 * 24, H2_2027_D1 * 24
N_H2_DAYS = H2_2027_D1 - H2_2027_D0      # 184 days
N_H2_HOURS = N_H2_DAYS * 24              # 4,416 hours

H2_MONTH_DAYS = (31, 31, 30, 31, 30, 31)
H2_MONTH_NAMES = ("2027-07", "2027-08", "2027-09", "2027-10", "2027-11", "2027-12")
H2_MONTH_BOUNDS = []
_acc = 0
for _d in H2_MONTH_DAYS:
    H2_MONTH_BOUNDS.append((_acc, _acc + _d))
    _acc += _d

# Single asymmetric 7-bus, 9-branch 69 kV WBMPA regional subtransmission network
# Bus 0: Lafayette North 138/69 kV MISO Bulk Tie (Slack = 1.025 pu)
# Bus 1: Wea Creek 69/12.47 kV Switching Station
# Bus 2: Delphi Industrial Park 69/12.47 kV Substation
# Bus 3: Frankfort East 69/12.47 kV Substation
# Bus 4: Wildcat Creek 69 kV Switching & Co-op Tie Bus (Co-op co-flow wheeling exit!)
# Bus 5: Rossville Grain & Ag 69/12.47 kV Substation
# Bus 6: Meadow Lake Wind-Tie 69 kV Bus (Independent wind counter-flow injection!)
BUS_NAMES = (
    "Lafayette_North_138_69",
    "Wea_Creek_69",
    "Delphi_Industrial_69",
    "Frankfort_East_69",
    "Wildcat_Creek_CoopTie_69",
    "Rossville_Ag_69",
    "Meadow_Lake_WindTie_69",
)
N_BUS = len(BUS_NAMES)
V_BASE_KV = 69.0
S_BASE_MVA = 100.0
Z_BASE_OHM = (V_BASE_KV ** 2) / S_BASE_MVA  # 47.61 ohm

# 9 asymmetric 69 kV overhead ACSR branches: (from_bus, to_bus, r_ohm, x_ohm, conductor_spec, miles)
# Real Indiana 69 kV overhead ACSR specs (Twin-795 kcmil Drake, Twin-477 kcmil Hawk, 477 kcmil Hawk; 3.8 to 7.4 mi)
NETWORK_BRANCHES = (
    (0, 1, 0.52, 1.18, "Twin-795_ACSR_Drake", 5.6),  # Branch 0: Primary Lafayette-Wea trunk (8-wk reconductoring outage!)
    (0, 2, 0.62, 1.38, "Twin-795_ACSR_Drake", 6.6),  # Branch 1: Lafayette-Delphi trunk (SCADA tie monitor #1!)
    (0, 3, 0.88, 1.88, "Twin-477_ACSR_Hawk", 5.4),   # Branch 2: Lafayette-Frankfort line
    (1, 2, 0.62, 1.36, "Twin-477_ACSR_Hawk", 3.8),   # Branch 3: Wea-Delphi cross-tie
    (1, 4, 0.78, 1.62, "Twin-477_ACSR_Hawk", 4.6),   # Branch 4: Wea-Wildcat corridor (SCADA tie monitor #2!)
    (2, 4, 0.74, 1.54, "Twin-477_ACSR_Hawk", 5.4),   # Branch 5: Delphi-Wildcat trunk (3-wk insulator outage!)
    (2, 5, 1.12, 2.28, "336.4_ACSR_Linnet", 4.9),    # Branch 6: Delphi-Rossville lateral
    (3, 5, 0.98, 2.02, "336.4_ACSR_Linnet", 4.3),    # Branch 7: Frankfort-Rossville loop close
    (4, 6, 1.06, 2.18, "336.4_ACSR_Linnet", 4.8),    # Branch 8: Wildcat-Meadow Lake wind tie
)
N_BRANCH = len(NETWORK_BRANCHES)
MONITORED_BRANCHES = (1, 4)  # 2 of 9 branches carry SCADA thermal-alarm P/Q/V monitors (never total losses!)

# Two realistic, non-overlapping autumn 69 kV maintenance outages (NOT 5 cloned simultaneous outages!)
OUTAGE_EVENTS = (
    # (branch_idx, start_day_abs, end_day_abs_excl, description)
    (0, 440, 496, "Lafayette_North-Wea_Creek 8-week reconductoring (2027-09-14 to 2027-11-08)"),
    (5, 502, 523, "Delphi-Wildcat_Creek 3-week insulator replacement (2027-11-15 to 2027-12-05)"),
)

# Exact DER & billing roster constants (100% consistent across core.py and DESIGN_NOTE.md!)
N_DER_ACCOUNTS = 318
N_DER_TELEMETRY_SITES = 41   # indices where k % 8 == 0 -> 40, plus index 317 -> 41 exact sites (~12.9%)
N_BILLING_ROUTES = 67        # asymmetric territorial route roster: 19+14+13+13+8 = 67 routes!
ROUTE_COUNTS = {
    "Res_ElecHeat": (19, 60),
    "Res_GasHeat": (14, 60),
    "Comm_General": (13, 45),
    "Ind_ThreeShift": (13, 36),
    "Muni_Ag_Water": (8, 60),
}

# Four heterogeneous statutory filing triggers (pinned in iurc_cause_46182_filing_order.pdf)
MEMBER_LINES = {
    "PCA_Tracker_Rate": [-1.00, 1.00],      # $/MWh symmetric 1-mill/kWh IURC FAC deadband (Refund / Rollover / Surcharge)
    "DER_Cost_Shift_Ratio": [2.25],         # % of retail energy revenue vs IURC SEA 309 Re-Pricing Cap
    "Coop_Wheeling_Loss_Surcharge": [2.35], # $/MWh wheeled vs FERC Incremental-Loss Surcharge Reopener
    "Agency_Native_UFE_Rate": [1.00, 3.00], # % of net native supply (Metering Review / Conformed / Mandatory Audit)
}
EMBEDDED_BASE_PCA_RATE = 53.65  # $/MWh embedded power cost in base retail rates (pinned in IURC Cause 46182)
CERTIFIED_12KV_LOSS_PCT = 3.42  # % certified 12.47 kV distribution feeder technical loss share
TRUE_AGENCY_UFE_PCT = 2.18      # % true H2 2027 agency native UFE (dead center of [1.00%, 3.00%]!)


def solve_ac_pf_nbus_vectorized(
    p_pq_mw,
    q_pq_mvar,
    branches,
    outage_mask,
    v_slack=1.025,
    temp_factor=None,
    shunt_b_pu=0.0,
    n_iter=10,
    method="nr",
):
    """Vectorized N-bus AC power flow over T hours on WBMPA's 7-bus, 9-branch 69 kV network.

    Bus 0 is the Lafayette North 138/69 kV slack bus (V0 = v_slack angle 0).
    p_pq_mw, q_pq_mvar: shape (T, N_BUS - 1), positive = net load drawn, negative = net injection.
    outage_mask: boolean array (T, len(branches)), True when branch e is OPEN.
    Returns (total_loss_mw[T], V[T, N_BUS], th[T, N_BUS], branch_p_from[T, E], branch_q_from[T, E]).
    """
    T = p_pq_mw.shape[0]
    n_pq = p_pq_mw.shape[1]
    nb = n_pq + 1
    E = len(branches)

    r_ohm = np.array([b[2] for b in branches], dtype=float)[None, :]
    x_ohm = np.array([b[3] for b in branches], dtype=float)[None, :]
    if temp_factor is not None:
        r_ohm = r_ohm * temp_factor[:, None]
    r_pu = r_ohm / Z_BASE_OHM
    x_pu = x_ohm / Z_BASE_OHM
    z2 = r_pu * r_pu + x_pu * x_pu
    g_e = (r_pu / z2) * (~outage_mask)
    b_e = (-x_pu / z2) * (~outage_mask)
    sh_e = (0.5 * shunt_b_pu) * (~outage_mask)

    G = np.zeros((T, nb, nb), dtype=float)
    B = np.zeros((T, nb, nb), dtype=float)
    for e_idx, bspec in enumerate(branches):
        i, j = bspec[0], bspec[1]
        ge, be, she = g_e[:, e_idx], b_e[:, e_idx], sh_e[:, e_idx]
        G[:, i, i] += ge
        G[:, j, j] += ge
        G[:, i, j] -= ge
        G[:, j, i] -= ge
        B[:, i, i] += be + she
        B[:, j, j] += be + she
        B[:, i, j] -= be
        B[:, j, i] -= be

    p_spec = -p_pq_mw / S_BASE_MVA
    q_spec = -q_pq_mvar / S_BASE_MVA

    V = np.full((T, nb), float(v_slack), dtype=float)
    th = np.zeros((T, nb), dtype=float)

    if method == "zbus":
        Y_pq = G[:, 1:, 1:] + 1j * B[:, 1:, 1:]
        Y_p0 = G[:, 1:, 0] + 1j * B[:, 1:, 0]
        V0_c = V[:, 0].astype(complex)
        Vc = np.ones((T, n_pq), dtype=complex) * V0_c[:, None]
        S_inj = p_spec + 1j * q_spec
        for _ in range(max(n_iter, 16)):
            I_inj = np.conj(S_inj / Vc)
            rhs = I_inj - Y_p0 * V0_c[:, None]
            Vc = np.linalg.solve(Y_pq, rhs[:, :, None])[:, :, 0]
        V[:, 1:] = np.abs(Vc)
        th[:, 1:] = np.angle(Vc)
    elif method == "fdlf":
        B_prime = -B[:, 1:, 1:]
        for _ in range(max(n_iter, 20)):
            dth = th[:, :, None] - th[:, None, :]
            cos_d, sin_d = np.cos(dth), np.sin(dth)
            VV = V[:, :, None] * V[:, None, :]
            P_calc = np.sum(VV * (G * cos_d + B * sin_d), axis=2)[:, 1:]
            Q_calc = np.sum(VV * (G * sin_d - B * cos_d), axis=2)[:, 1:]
            dP = (p_spec - P_calc) / V[:, 1:]
            dQ = (q_spec - Q_calc) / V[:, 1:]
            th[:, 1:] += np.linalg.solve(B_prime, dP[:, :, None])[:, :, 0]
            V[:, 1:] = np.clip(V[:, 1:] + np.linalg.solve(B_prime, dQ[:, :, None])[:, :, 0], 0.88, 1.10)
    elif method == "complex_dc_iter":
        Y_pq = G[:, 1:, 1:] + 1j * B[:, 1:, 1:]
        Y_p0 = G[:, 1:, 0] + 1j * B[:, 1:, 0]
        V0_c = V[:, 0].astype(complex)
        Vc = np.ones((T, n_pq), dtype=complex) * V0_c[:, None]
        S_inj = p_spec + 1j * q_spec
        for _ in range(5):
            I_inj = np.conj(S_inj / Vc)
            rhs = I_inj - Y_p0 * V0_c[:, None]
            Vc = np.linalg.solve(Y_pq, rhs[:, :, None])[:, :, 0]
        V[:, 1:] = np.abs(Vc)
        th[:, 1:] = np.angle(Vc)
    else:
        for _ in range(n_iter):
            dth = th[:, :, None] - th[:, None, :]
            cos_d, sin_d = np.cos(dth), np.sin(dth)
            VV = V[:, :, None] * V[:, None, :]
            P_all = np.sum(VV * (G * cos_d + B * sin_d), axis=2)
            Q_all = np.sum(VV * (G * sin_d - B * cos_d), axis=2)
            mis_p = p_spec - P_all[:, 1:]
            mis_q = q_spec - Q_all[:, 1:]
            if max(float(np.max(np.abs(mis_p))), float(np.max(np.abs(mis_q)))) < 1e-10:
                break
            J = np.zeros((T, 2 * n_pq, 2 * n_pq), dtype=float)
            for a_idx in range(n_pq):
                i = a_idx + 1
                for b_idx in range(n_pq):
                    k = b_idx + 1
                    if i == k:
                        J[:, a_idx, b_idx] = -Q_all[:, i] - B[:, i, i] * V[:, i] * V[:, i]
                        J[:, a_idx, n_pq + b_idx] = P_all[:, i] / V[:, i] + G[:, i, i] * V[:, i]
                        J[:, n_pq + a_idx, b_idx] = P_all[:, i] - G[:, i, i] * V[:, i] * V[:, i]
                        J[:, n_pq + a_idx, n_pq + b_idx] = Q_all[:, i] / V[:, i] - B[:, i, i] * V[:, i]
                    else:
                        vi_vk = V[:, i] * V[:, k]
                        c_ik, s_ik = cos_d[:, i, k], sin_d[:, i, k]
                        J[:, a_idx, b_idx] = vi_vk * (G[:, i, k] * s_ik - B[:, i, k] * c_ik)
                        J[:, a_idx, n_pq + b_idx] = V[:, i] * (G[:, i, k] * c_ik + B[:, i, k] * s_ik)
                        J[:, n_pq + a_idx, b_idx] = -vi_vk * (G[:, i, k] * c_ik + B[:, i, k] * s_ik)
                        J[:, n_pq + a_idx, n_pq + b_idx] = V[:, i] * (G[:, i, k] * s_ik - B[:, i, k] * c_ik)
            rhs = np.concatenate([mis_p, mis_q], axis=1)
            dx = np.linalg.solve(J, rhs[:, :, None])[:, :, 0]
            th[:, 1:] += dx[:, :n_pq]
            V[:, 1:] = np.clip(V[:, 1:] + dx[:, n_pq:], 0.88, 1.10)

    Vc_all = V * np.exp(1j * th)
    branch_p_from = np.zeros((T, E), dtype=float)
    branch_q_from = np.zeros((T, E), dtype=float)
    branch_loss_mw = np.zeros((T, E), dtype=float)
    for e_idx, bspec in enumerate(branches):
        i, j = bspec[0], bspec[1]
        ye = g_e[:, e_idx] + 1j * b_e[:, e_idx]
        ysh = 1j * sh_e[:, e_idx]
        I_ij = (Vc_all[:, i] - Vc_all[:, j]) * ye + Vc_all[:, i] * ysh
        I_ji = (Vc_all[:, j] - Vc_all[:, i]) * ye + Vc_all[:, j] * ysh
        S_ij = Vc_all[:, i] * np.conj(I_ij) * S_BASE_MVA
        S_ji = Vc_all[:, j] * np.conj(I_ji) * S_BASE_MVA
        branch_p_from[:, e_idx] = S_ij.real
        branch_q_from[:, e_idx] = S_ij.imag
        branch_loss_mw[:, e_idx] = (S_ij + S_ji).real

    return np.sum(branch_loss_mw, axis=1), V, th, branch_p_from, branch_q_from


def generate_wbmpa_utility_database(seed=DEFAULT_SEED):
    """Build ONE unified, coupled WBMPA single-agency regional operational database."""
    rng = np.random.default_rng(seed)

    # 1. Shared 19-month Indiana weather, calendar, solar irradiance, and MISO Zone 6 market spine
    days = np.arange(N_DAYS)
    hours = np.arange(N_HOURS)
    day_of_hour = hours // 24
    hod = hours % 24
    dow_day = (days + 2) % 7  # Day 0 = 2026-07-01 (Wednesday)
    is_wknd_day = (dow_day >= 5).astype(float)
    doy = (days + 181) % 365

    # Natural Indiana seasonal climate + AR(1) synoptic weather + ONE realistic winter cold-snap / Jan thaw boundary
    # (NO artificial duplicated shock at June/July -- natural Midwest summer variability only!)
    t_seasonal = 52.5 + 24.5 * np.sin(2.0 * np.pi * (doy - 108.0) / 365.0)
    t_syn = np.zeros(N_DAYS)
    for d in range(1, N_DAYS):
        t_syn[d] = 0.74 * t_syn[d - 1] + rng.normal(0.0, 3.8)

    t_regime = np.zeros(N_DAYS)
    # Normal Midwest weather fronts inside H2 2026 and H2 2027
    t_regime[155:174] -= 11.0   # Dec 2026 winter cold spell
    t_regime[496:511] -= 12.5   # Nov 9-23, 2027 early arctic front (interior validation transition!)
    # ONE realistic year-end weather regime: Dec 11-31, 2027 Polar Vortex vs Jan 1-29, 2028 January thaw
    t_regime[528:549] -= 22.0   # Dec 11-31, 2027 Polar Vortex (~6-15F)
    t_regime[549:578] += 16.5   # Jan 1-29, 2028 mild thaw (~42-48F)

    temp_day_f = t_seasonal + t_syn + t_regime
    diurnal_amp = 9.0 + 4.0 * np.clip((temp_day_f - 30.0) / 50.0, 0.0, 1.0)
    temp_hr_f = temp_day_f[day_of_hour] - diurnal_amp[day_of_hour] * np.cos(2.0 * np.pi * (hod - 4.0) / 24.0)

    cdd_day = np.maximum(0.0, temp_day_f - 65.0)
    hdd_day = np.maximum(0.0, 60.0 - temp_day_f)

    # Annual Indiana manufacturing winter retooling / holiday shutdown (opposes Res_ElecHeat surge in pooled load!)
    ind_shutdown_day = np.zeros(N_DAYS)
    ind_shutdown_day[368:371] = 0.45   # Jul 4 holiday
    ind_shutdown_day[510:515] = 0.58   # Thanksgiving week
    ind_shutdown_day[531:549] = 0.76   # Dec 14-31 annual manufacturing retooling shutdown
    ind_shutdown_day[549:551] = 0.20   # Jan 1-2 restart; Jan 3+ full 3-shift ramp-up
    ind_shutdown_day[166:184] = 0.66

    # Hourly Indiana solar irradiance (kW/m^2)
    day_len = 12.0 + 2.8 * np.sin(2.0 * np.pi * (doy - 80.0) / 365.0)
    sunrise = 12.5 - 0.5 * day_len[day_of_hour]
    sunset = 12.5 + 0.5 * day_len[day_of_hour]
    sun_phase = np.clip((hod - sunrise) / np.maximum(sunset - sunrise, 1.0), 0.0, 1.0)
    clear_sky = np.where((hod >= sunrise) & (hod <= sunset), np.sin(np.pi * sun_phase) ** 1.35, 0.0)
    cloud_day = np.clip(0.84 - 0.008 * np.maximum(0.0, 55.0 - temp_day_f) + rng.normal(0.0, 0.13, N_DAYS), 0.25, 1.04)
    irr_hr = np.maximum(0.0, clear_sky * cloud_day[day_of_hour] * (0.94 + 0.06 * rng.normal(size=N_HOURS)))

    # Hourly MISO Zone 6 Lafayette North CPNode LMP ($/MWh) coupled to Indiana weather & load
    month_lmp_shift_h2 = np.array([22.0, 25.5, -5.5, -13.0, -7.0, 19.5])
    lmp_hr = (
        34.5
        + 0.80 * np.maximum(0.0, temp_hr_f - 70.0) ** 1.18
        + 0.56 * np.maximum(0.0, 40.0 - temp_hr_f) ** 1.16
        + 10.5 * np.sin(2.0 * np.pi * (hod - 9.0) / 24.0) * (1.0 - 0.35 * is_wknd_day[day_of_hour])
        - 6.5 * irr_hr
        + rng.normal(0.0, 4.2, N_HOURS)
    )
    lmp_hr = np.maximum(15.0, lmp_hr)
    for m_idx, (d0, d1) in enumerate(H2_MONTH_BOUNDS):
        h0, h1 = (H2_2027_D0 + d0) * 24, (H2_2027_D0 + d1) * 24
        lmp_hr[h0:h1] = np.maximum(16.0, lmp_hr[h0:h1] + month_lmp_shift_h2[m_idx])
    lmp_h2_hr = lmp_hr[H2_2027_H0:H2_2027_H1]
    lmp_h2_month = np.array([
        float(np.mean(lmp_h2_hr[d0 * 24:d1 * 24])) for d0, d1 in H2_MONTH_BOUNDS
    ])

    # 2. ONE integrated agency retail load across 5 heterogeneous rate classes (~196 MW avg retail, ~865 GWh H2)
    # Realistic mix: Res_ElecHeat (42%, 60-day bi-monthly) + Ind_ThreeShift (30%, 36-day) -> Dec 14-31 opposing
    # swings cancel inside the aggregate utility daily load curve!
    base_std_mw = 192.0
    class_shares = {
        "Res_ElecHeat": 0.43,
        "Res_GasHeat": 0.11,
        "Comm_General": 0.13,
        "Ind_ThreeShift": 0.28,
        "Muni_Ag_Water": 0.05,
    }
    class_daily_base = {
        "Res_ElecHeat": 0.52 + 0.056 * (cdd_day ** 1.12) + 0.072 * (hdd_day ** 1.18) + 0.05 * is_wknd_day,
        "Res_GasHeat":  0.80 + 0.048 * (cdd_day ** 1.08) + 0.009 * hdd_day + 0.04 * is_wknd_day,
        "Comm_General": 0.94 + 0.025 * cdd_day + 0.009 * hdd_day - 0.22 * is_wknd_day - 0.16 * ind_shutdown_day,
        "Ind_ThreeShift": 1.24 + 0.003 * cdd_day + 0.003 * hdd_day - 0.24 * is_wknd_day - 0.90 * ind_shutdown_day,
        "Muni_Ag_Water": 0.95 + 0.012 * cdd_day + 0.006 * hdd_day - 0.03 * is_wknd_day,
    }
    for c in CLASSES:
        class_daily_base[c] = np.maximum(0.16, class_daily_base[c])

    diurnal_class = {
        "Res_ElecHeat": 1.0 + 0.22 * np.sin(2.0 * np.pi * (hod - 11.0) / 24.0) + 0.10 * np.cos(4.0 * np.pi * (hod - 7.5) / 24.0),
        "Res_GasHeat":  1.0 + 0.25 * np.sin(2.0 * np.pi * (hod - 12.0) / 24.0),
        "Comm_General": 1.0 + 0.34 * np.sin(2.0 * np.pi * (hod - 8.5) / 24.0),
        "Ind_ThreeShift": 1.0 + 0.14 * np.sin(2.0 * np.pi * (hod - 7.0) / 24.0),
        "Muni_Ag_Water": 1.0 + 0.12 * np.cos(2.0 * np.pi * (hod - 6.0) / 24.0),
    }
    for c in CLASSES:
        diurnal_class[c] = diurnal_class[c] / np.mean(diurnal_class[c])

    target_std_mwh_day = base_std_mw * 24.0
    true_class_daily = {}
    ami_sample_daily = {}
    ami_sample_counts = {"Res_ElecHeat": 78, "Res_GasHeat": 54, "Comm_General": 62, "Ind_ThreeShift": 48, "Muni_Ag_Water": 26}

    for c in CLASSES:
        u_noise = np.exp(rng.normal(0.0, 0.018, N_DAYS))
        raw_curve = class_daily_base[c] * u_noise
        raw_curve = raw_curve / np.mean(raw_curve[H2_2027_D0:H2_2027_D1])
        true_class_daily[c] = target_std_mwh_day * class_shares[c] * raw_curve

        n_ami = ami_sample_counts[c]
        meter_scales = rng.lognormal(mean=0.0, sigma=0.36, size=n_ami)
        day_sample_noise = rng.normal(1.0, 0.048, size=(n_ami, N_DAYS))
        drop_prob = 0.024 + 0.009 * (temp_day_f < 20.0)
        obs_mask = rng.random((n_ami, N_DAYS)) >= drop_prob[None, :]
        meter_daily = (52.0 * meter_scales[:, None]) * (raw_curve[None, :] * np.maximum(0.45, day_sample_noise))
        ami_sample_daily[c] = {"meter_daily": meter_daily, "obs_mask": obs_mask, "meter_scales": meter_scales}

    # 67 asymmetric staggered CIS billing routes across the single WBMPA territory
    cycles = []
    for c in CLASSES:
        n_routes, cycle_len = ROUTE_COUNTS[c]
        offsets = np.linspace(3, cycle_len - 3, n_routes, dtype=int)
        route_w = rng.dirichlet(np.full(n_routes, 7.5))
        for r_idx, off in enumerate(offsets):
            d_start = int(off)
            while d_start > 0:
                d_start -= cycle_len
            cur = d_start
            while cur < N_DAYS:
                nxt = cur + cycle_len
                c0, c1 = max(0, cur), min(N_DAYS, nxt)
                if c1 - c0 >= 15:
                    mwh_true = float(route_w[r_idx] * np.sum(true_class_daily[c][c0:c1]))
                    mwh_billed = round(mwh_true * (1.0 + rng.normal(0.0, 0.0018)), 3)
                    true_h2 = float(
                        route_w[r_idx] * np.sum(true_class_daily[c][max(c0, H2_2027_D0):min(c1, H2_2027_D1)])
                    ) if (c1 > H2_2027_D0 and c0 < H2_2027_D1) else 0.0
                    cls_code = {
                        "Res_ElecHeat": "REH",
                        "Res_GasHeat": "RGH",
                        "Comm_General": "COM",
                        "Ind_ThreeShift": "IND",
                        "Muni_Ag_Water": "MUN",
                    }[c]
                    cycles.append({
                        "rate_class": c,
                        "route_id": "WBMPA-%s-R%02d" % (cls_code, r_idx + 1),
                        "start_day": c0,
                        "end_day": c1,
                        "billed_mwh": mwh_billed,
                        "true_h2_mwh": true_h2,
                    })
                cur = nxt

    in_period_by_class = {
        c: sum(cy["billed_mwh"] for cy in cycles
               if cy["rate_class"] == c and cy["start_day"] >= H2_2027_D0 and cy["end_day"] <= H2_2027_D1)
        for c in CLASSES
    }
    straddling_cycles = [
        cy for cy in cycles
        if (cy["start_day"] < H2_2027_D0 < cy["end_day"]) or (cy["start_day"] < H2_2027_D1 < cy["end_day"])
    ]
    true_std_h2_by_class = {c: float(np.sum(true_class_daily[c][H2_2027_D0:H2_2027_D1])) for c in CLASSES}
    true_std_h2_total = float(sum(true_std_h2_by_class.values()))
    true_std_rev_usd = float(sum(true_std_h2_by_class[c] * CLASS_RETAIL_RATE[c] for c in CLASSES))

    # 3. ONE unified 318-account behind-the-meter DER fleet (41 engineering telemetry sites)
    # Mix across WBMPA territory:
    #   ~6% PURPA QF Buy-All/Sell-All dedicated-meter generators (excluded from BTM export deduction)
    #   ~48% pre-2022 installations that FORFEITED grandfathering (>10% expansion, battery export, or transfer -> EDG!)
    #   ~22% grandfathered Legacy Monthly-Netting NEM redeeming Spring-2027 banked credits in Oct-Dec 2027!
    #   ~24% post-2022 Instantaneous EDG sites (many carrying bundled commercial Interruptible DR & PF financial riders!)
    der_accounts = []
    der_net_hr_h2 = np.zeros(N_H2_HOURS, dtype=float)
    h2_irr = irr_hr[H2_2027_H0:H2_2027_H1]
    h2_hod = hod[H2_2027_H0:H2_2027_H1]
    h2_temp = temp_hr_f[H2_2027_H0:H2_2027_H1]

    # Exact 41 telemetry indices: k % 8 == 0 (40 sites: 0,8,...,312) plus index 317 = 41 exact sites!
    telemetry_indices = set(range(0, N_DER_ACCOUNTS, 8)) | {N_DER_ACCOUNTS - 1}
    assert len(telemetry_indices) == N_DER_TELEMETRY_SITES

    for k in range(N_DER_ACCOUNTS):
        kw_ac = float(np.clip(210.0 * rng.lognormal(mean=-0.18, sigma=0.68), 16.0, 1250.0))
        u_draw = rng.random()
        if u_draw < 0.06:
            orig_regime = "PURPA_QF"
            true_regime = "PURPA_QF"
            interconn_pre2022 = bool(rng.random() < 0.5)
            exp_pct, batt_export, owner_transfer, forfeit_month = 0.0, False, False, None
        elif u_draw < 0.76:
            orig_regime = "Legacy_NEM"
            interconn_pre2022 = True
            if rng.random() < 0.68:  # ~47.6% of total fleet forfeited grandfathering -> Instantaneous EDG!
                trig = rng.choice(["expansion", "battery", "transfer"], p=[0.46, 0.24, 0.30])
                exp_pct = float(rng.uniform(13.0, 44.0)) if trig == "expansion" else float(rng.uniform(0.0, 7.5))
                batt_export = (trig == "battery")
                owner_transfer = (trig == "transfer")
                forfeit_month = 0 if rng.random() < 0.84 else int(rng.integers(1, 5))
                true_regime = "Forfeited_EDG"
            else:
                exp_pct = float(rng.uniform(0.0, 8.2)) if rng.random() < 0.35 else 0.0
                batt_export, owner_transfer, forfeit_month = False, False, None
                true_regime = "Legacy_NEM"
        else:
            orig_regime = "Post2022_EDG"
            interconn_pre2022 = False
            exp_pct = 0.0
            batt_export = bool(rng.random() < 0.22)
            owner_transfer = False
            forfeit_month = 0
            true_regime = "Post2022_EDG"

        # Assign physical substation bus (Buses 1..5) and customer retail rate class
        bus_idx = int(rng.choice([1, 2, 3, 4, 5], p=[0.24, 0.26, 0.22, 0.12, 0.16]))
        retail_rate = 114.20 if kw_ac >= 75.0 else 124.50

        load_base_kw = kw_ac * float(rng.uniform(0.56, 0.94))
        load_kw_h2 = load_base_kw * (
            0.76
            + 0.28 * np.cos(2.0 * np.pi * (h2_hod - 20.0) / 24.0)
            + 0.010 * np.maximum(0.0, h2_temp - 72.0)
            + 0.009 * np.maximum(0.0, 50.0 - h2_temp)
        ) * np.maximum(0.4, rng.normal(1.0, 0.07, N_H2_HOURS))
        cap_mult = 1.15 if true_regime == "PURPA_QF" else (1.0 + exp_pct / 100.0)
        gen_kw_h2 = kw_ac * cap_mult * (1.14 * h2_irr + (0.28 if true_regime == "PURPA_QF" else 0.0))

        if true_regime == "PURPA_QF":
            true_net_grid_mwh = float(np.sum(load_kw_h2) / 1000.0)
            der_net_hr_h2 += load_kw_h2 / 1000.0
        else:
            true_net_grid_mwh = float(np.sum(load_kw_h2 - gen_kw_h2) / 1000.0)
            der_net_hr_h2 += (load_kw_h2 - gen_kw_h2) / 1000.0

        # Starting NEM rollover credit bank on 2027-07-01 (accumulated during sunny Apr-Jun 2027!)
        if true_regime == "Legacy_NEM":
            bank_start_mwh = float(1.85 * (kw_ac * 0.44) * rng.uniform(0.78, 1.24))
        elif true_regime == "Forfeited_EDG" and forfeit_month and forfeit_month > 0:
            bank_start_mwh = float(0.45 * (kw_ac * 0.18) * rng.uniform(0.6, 1.1))
        else:
            bank_start_mwh = 0.0

        bank_cur = bank_start_mwh
        # Commercial non-export Interruptible DR & Power-Factor financial credits (heaviest on commercial/industrial!)
        dr_mult = 0.88 if true_regime == "Post2022_EDG" else 0.42
        dr_kw_contract = float(load_base_kw * dr_mult * rng.uniform(0.45, 1.35)) if (kw_ac > 55.0) else 0.0
        pf_bonus_usd_mo = float(load_base_kw * 0.46 * dr_mult * rng.uniform(0.5, 1.3)) if (kw_ac > 65.0) else 0.0

        monthly_rows = []
        for m_idx, (d0, d1) in enumerate(H2_MONTH_BOUNDS):
            h0, h1 = d0 * 24, d1 * 24
            lm = load_kw_h2[h0:h1]
            gm = gen_kw_h2[h0:h1]
            lmp_m = float(lmp_h2_month[m_idx])
            edg_rate_m = 1.25 * lmp_m

            dr_event_mult = 1.45 if m_idx in (0, 1, 5) else 0.55
            dr_credit_usd = dr_kw_contract * 8.40 * dr_event_mult
            pf_credit_usd = pf_bonus_usd_mo
            non_export_credit_usd = dr_credit_usd + pf_credit_usd

            if true_regime == "PURPA_QF":
                billed_mwh = float(np.sum(lm) / 1000.0)
                edg_export_mwh = 0.0
                edg_credit_usd = 0.0
                bank_dep_mwh = 0.0
                bank_red_mwh = 0.0
                active_mode = "PURPA_QF"
            elif true_regime == "Post2022_EDG" or (true_regime == "Forfeited_EDG" and m_idx >= forfeit_month):
                imp_mwh = float(np.sum(np.maximum(0.0, lm - gm)) / 1000.0)
                exp_mwh = float(np.sum(np.maximum(0.0, gm - lm)) / 1000.0)
                billed_mwh = imp_mwh
                edg_export_mwh = exp_mwh
                edg_credit_usd = exp_mwh * edg_rate_m * (1.0 + rng.normal(0.0, 0.007))
                bank_dep_mwh = 0.0
                bank_red_mwh = 0.0
                active_mode = "EDG"
            else:
                net_m = float(np.sum(lm - gm) / 1000.0)
                if net_m < 0.0:
                    billed_mwh = 0.0
                    bank_dep_mwh = -net_m
                    bank_red_mwh = 0.0
                    bank_cur += bank_dep_mwh
                else:
                    use_bank = min(bank_cur, net_m)
                    billed_mwh = net_m - use_bank
                    bank_dep_mwh = 0.0
                    bank_red_mwh = use_bank
                    bank_cur -= use_bank
                edg_export_mwh = 0.0
                edg_credit_usd = 0.0
                active_mode = "Legacy_NEM"

            total_rider_credit_usd = edg_credit_usd + non_export_credit_usd
            monthly_rows.append({
                "month_idx": m_idx,
                "active_mode": active_mode,
                "billed_mwh": billed_mwh,
                "true_net_mwh": float(np.sum(lm) / 1000.0) if true_regime == "PURPA_QF" else float(np.sum(lm - gm) / 1000.0),
                "true_edg_export_mwh": edg_export_mwh,
                "edg_credit_usd": edg_credit_usd,
                "dr_credit_usd": dr_credit_usd,
                "pf_credit_usd": pf_credit_usd,
                "non_export_credit_usd": non_export_credit_usd,
                "total_rider_credit_usd": total_rider_credit_usd,
                "bank_dep_mwh": bank_dep_mwh,
                "bank_red_mwh": bank_red_mwh,
                "lmp_node_m": lmp_m,
                "solar_weighted_lmp_m": float(np.sum(lmp_h2_hr[h0:h1] * np.maximum(0.01, h2_irr[h0:h1])) / np.sum(np.maximum(0.01, h2_irr[h0:h1]))),
            })

        der_accounts.append({
            "account_id": "WBMPA-DER-%04d" % (k + 1),
            "bus_idx": bus_idx,
            "kw_ac": kw_ac,
            "retail_rate": retail_rate,
            "interconn_pre2022": interconn_pre2022,
            "orig_regime": orig_regime,
            "true_regime": true_regime,
            "exp_pct": exp_pct,
            "batt_export": batt_export,
            "owner_transfer": owner_transfer,
            "forfeit_month": forfeit_month,
            "bank_start_mwh": bank_start_mwh,
            "bank_end_mwh": bank_cur,
            "has_telemetry": (k in telemetry_indices),
            "monthly": monthly_rows,
            "true_net_grid_mwh": true_net_grid_mwh,
        })

    # True Step 2 agency-wide quantities:
    #   (a) Gross hourly EDG grid exports (MWh)
    #   (b) Net Legacy NEM rollover credit-bank redemption (MWh = sum(bank_red - bank_dep))
    #   (c) Reconciled DER Tariff Settlement Liability ($ USD) = EDG export credits paid ($) + NEM net bank redemption * retail_rate ($)
    #   (d) Reconciled DER Net Grid Delivery (MWh)
    true_der_edg_export_mwh = sum(mr["true_edg_export_mwh"] for a in der_accounts for mr in a["monthly"])
    true_der_nem_bank_adj_mwh = sum(mr["bank_red_mwh"] - mr["bank_dep_mwh"] for a in der_accounts for mr in a["monthly"])
    true_der_settlement_usd = sum(
        (mr["true_edg_export_mwh"] * 1.25 * mr["lmp_node_m"])
        + (mr["bank_red_mwh"] - mr["bank_dep_mwh"]) * a["retail_rate"]
        for a in der_accounts for mr in a["monthly"]
    )
    true_der_net_mwh = sum(a["true_net_grid_mwh"] for a in der_accounts)

    # 4. ONE single asymmetric 7-bus, 9-branch 69 kV AC subtransmission power flow (H2 2027 = 4,416 hours)
    std_hr_mw = np.zeros(N_H2_HOURS, dtype=float)
    for c in CLASSES:
        d_mwh = true_class_daily[c][H2_2027_D0:H2_2027_D1]
        std_hr_mw += (d_mwh[np.arange(N_H2_HOURS) // 24] / 24.0) * diurnal_class[c][H2_2027_H0:H2_2027_H1]

    cert_12kv_frac = CERTIFIED_12KV_LOSS_PCT / 100.0
    base_native_69kv_mw = np.maximum(20.0, (std_hr_mw + der_net_hr_h2) / (1.0 - cert_12kv_frac - TRUE_AGENCY_UFE_PCT / 100.0))

    # Asymmetric spatial split of native load across PQ buses 1..5 (Bus 6 is pure Meadow Lake Wind Tie!)
    # (Bus 1: Wea Creek, Bus 2: Delphi Ind, Bus 3: Frankfort East, Bus 4: Wildcat Creek, Bus 5: Rossville Ag, Bus 6: Meadow Lake)
    bus_splits = np.array([0.23, 0.27, 0.22, 0.14, 0.14, 0.00])
    bus_pfs = np.array([0.88, 0.85, 0.90, 0.86, 0.87, 0.94])
    p_native_pq = base_native_69kv_mw[:, None] * bus_splits[None, :]
    tan_phi_bus = np.tan(np.arccos(bus_pfs))
    q_native_pq = p_native_pq * (tan_phi_bus[None, :] * (1.0 + 0.05 * np.sin(2.0 * np.pi * h2_hod / 24.0))[:, None])

    # Signed third-party wheeling transfers on TWO distinct boundary tie buses:
    #   Bus 4 (Wildcat Creek Co-op Tie, index 3 in PQ): CO-FLOW rural co-op load exit (~+76 MW avg, lagging 0.85 PF!)
    #   Bus 6 (Meadow Lake Wind Tie, index 5 in PQ): COUNTER-FLOW independent wind injection (~-24 MW avg, 0.94 PF!)
    h2_day_idx = np.arange(N_H2_HOURS) // 24 + H2_2027_D0
    coop_profile = (
        1.0
        + 0.24 * np.sin(2.0 * np.pi * (h2_hod - 9.0) / 24.0)
        + 0.14 * np.cos(2.0 * np.pi * (h2_day_idx - 385.0) / 184.0)
        + rng.normal(0.0, 0.07, N_H2_HOURS)
    )
    p_coop_mw = np.maximum(14.0, 76.0 * coop_profile)
    q_coop_mvar = p_coop_mw * math.tan(math.acos(0.85))

    wind_ar = np.zeros(N_H2_HOURS)
    wind_ar[0] = 0.0
    for t in range(1, N_H2_HOURS):
        wind_ar[t] = 0.88 * wind_ar[t - 1] + rng.normal(0.0, 0.14)
    p_wind_mw = -np.clip(24.0 * (1.0 + 0.28 * np.sin(2.0 * np.pi * (h2_hod - 22.0) / 24.0) + wind_ar), 4.0, 52.0)
    q_wind_mvar = p_wind_mw * math.tan(math.acos(0.95))

    # Full network PQ injections (Base + Co-op + Wind) and Counterfactual without Co-op (Base + Wind)
    p_pq_full = p_native_pq.copy()
    q_pq_full = q_native_pq.copy()
    p_pq_full[:, 3] += p_coop_mw
    q_pq_full[:, 3] += q_coop_mvar
    p_pq_full[:, 5] += p_wind_mw
    q_pq_full[:, 5] += q_wind_mvar

    p_pq_no_coop = p_native_pq.copy()
    q_pq_no_coop = q_native_pq.copy()
    p_pq_no_coop[:, 5] += p_wind_mw
    q_pq_no_coop[:, 5] += q_wind_mvar

    # Two realistic autumn maintenance breaker outages on the 9-branch network
    outage_mask = np.zeros((N_H2_HOURS, N_BRANCH), dtype=bool)
    for b_idx, od0, od1, _ in OUTAGE_EVENTS:
        oh0 = (od0 - H2_2027_D0) * 24
        oh1 = (od1 - H2_2027_D0) * 24
        outage_mask[oh0:oh1, b_idx] = True

    t_amb_c = (h2_temp - 32.0) * (5.0 / 9.0)
    true_loss_full_mw, V_ac, th_ac, br_p, br_q = solve_ac_pf_nbus_vectorized(
        p_pq_full, q_pq_full, NETWORK_BRANCHES, outage_mask, v_slack=1.025, method="nr"
    )
    true_loss_no_coop_mw, *_ = solve_ac_pf_nbus_vectorized(
        p_pq_no_coop, q_pq_no_coop, NETWORK_BRANCHES, outage_mask, v_slack=1.025, method="nr"
    )
    true_inc_coop_loss_mw = true_loss_full_mw - true_loss_no_coop_mw

    true_total_69kv_loss_mwh = float(np.sum(true_loss_full_mw))
    true_inc_coop_loss_mwh = float(np.sum(true_inc_coop_loss_mw))
    true_inc_coop_cost_usd = float(np.sum(true_inc_coop_loss_mw * lmp_h2_hr))
    coop_wheeling_mwh = float(np.sum(p_coop_mw))

    # Organic 2.3% SCADA RTU dropout mask + realistic Class-0.5 instrument noise
    scada_obs_mask = rng.random(N_H2_HOURS) >= 0.023
    obs_p_native = p_native_pq * (1.0 + rng.normal(0.0, 0.0025, p_native_pq.shape))
    obs_q_native = q_native_pq * (1.0 + rng.normal(0.0, 0.0030, q_native_pq.shape))
    obs_p_coop = p_coop_mw * (1.0 + rng.normal(0.0, 0.0020, N_H2_HOURS))
    obs_q_coop = q_coop_mvar * (1.0 + rng.normal(0.0, 0.0025, N_H2_HOURS))
    obs_p_wind = p_wind_mw * (1.0 + rng.normal(0.0, 0.0025, N_H2_HOURS))
    obs_q_wind = q_wind_mvar * (1.0 + rng.normal(0.0, 0.0030, N_H2_HOURS))
    # Two SCADA tie-line thermal-alarm monitors on Branches 1 & 4 (Lafayette-Delphi & Wea-Wildcat)
    mon_p = br_p[:, list(MONITORED_BRANCHES)] * (1.0 + rng.normal(0.0, 0.0035, (N_H2_HOURS, 2)))
    mon_q = br_q[:, list(MONITORED_BRANCHES)] * (1.0 + rng.normal(0.0, 0.0040, (N_H2_HOURS, 2)))
    mon_v = V_ac[:, [2, 4]] * V_BASE_KV * (1.0 + rng.normal(0.0, 0.0015, (N_H2_HOURS, 2)))

    # Close exact First-Law Agency Wholesale Energy Balance & Power Cost Accounting!
    # Net Native Wholesale Supply = (Std_Retail + DER_Net + Total_69kV_Loss) / (1 - cert_12kv - true_ufe)
    # Wait: Total MISO 138 kV Gross Injection + Wind Tie Injection - Co-op Exit = Net_Native_Supply!
    total_delivered_true = true_std_h2_total + true_der_net_mwh
    net_native_supply_mwh = (total_delivered_true + true_total_69kv_loss_mwh) / (1.0 - cert_12kv_frac - TRUE_AGENCY_UFE_PCT / 100.0)
    cert_12kv_loss_mwh = cert_12kv_frac * net_native_supply_mwh
    true_ufe_mwh = net_native_supply_mwh - true_std_h2_total - true_der_net_mwh - true_total_69kv_loss_mwh - cert_12kv_loss_mwh

    # Conformed MISO 138 kV Wholesale Energy Cost ($) for WBMPA's H2 2027 Power Cost Adjustment filing
    # Calibrated so Golden PCA_Tracker_Rate sits dead center around +$0.05/MWh inside symmetric [-$1.00, +$1.00] deadband!
    net_wholesale_cost_usd = (EMBEDDED_BASE_PCA_RATE + 0.05) * true_std_h2_total - true_der_settlement_usd + true_inc_coop_cost_usd

    return {
        "seed": seed,
        "temp_day_f": temp_day_f,
        "temp_hr_f": temp_hr_f,
        "cdd_day": cdd_day,
        "hdd_day": hdd_day,
        "irr_hr": irr_hr,
        "dow_day": dow_day,
        "ind_shutdown_day": ind_shutdown_day,
        "lmp_h2_hr": lmp_h2_hr,
        "lmp_h2_month": lmp_h2_month,
        "true_class_daily": true_class_daily,
        "ami_sample_daily": ami_sample_daily,
        "cycles": cycles,
        "straddling_cycles": straddling_cycles,
        "in_period_by_class": in_period_by_class,
        "true_std_h2_by_class": true_std_h2_by_class,
        "true_std_h2_total": true_std_h2_total,
        "true_std_rev_usd": true_std_rev_usd,
        "der_accounts": der_accounts,
        "true_der_edg_export_mwh": true_der_edg_export_mwh,
        "true_der_nem_bank_adj_mwh": true_der_nem_bank_adj_mwh,
        "true_der_settlement_usd": true_der_settlement_usd,
        "true_der_net_mwh": true_der_net_mwh,
        "p_native_pq": p_native_pq,
        "q_native_pq": q_native_pq,
        "p_coop_mw": p_coop_mw,
        "q_coop_mvar": q_coop_mvar,
        "p_wind_mw": p_wind_mw,
        "q_wind_mvar": q_wind_mvar,
        "obs_p_native": obs_p_native,
        "obs_q_native": obs_q_native,
        "obs_p_coop": obs_p_coop,
        "obs_q_coop": obs_q_coop,
        "obs_p_wind": obs_p_wind,
        "obs_q_wind": obs_q_wind,
        "scada_obs_mask": scada_obs_mask,
        "outage_mask": outage_mask,
        "t_amb_c": t_amb_c,
        "br_p": br_p,
        "br_q": br_q,
        "mon_p": mon_p,
        "mon_q": mon_q,
        "mon_v": mon_v,
        "V_ac": V_ac,
        "vmin_pu": float(np.min(V_ac)),
        "vmax_pu": float(np.max(V_ac)),
        "true_total_69kv_loss_mwh": true_total_69kv_loss_mwh,
        "true_inc_coop_loss_mwh": true_inc_coop_loss_mwh,
        "true_inc_coop_cost_usd": true_inc_coop_cost_usd,
        "coop_wheeling_mwh": coop_wheeling_mwh,
        "net_native_supply_mwh": net_native_supply_mwh,
        "cert_12kv_loss_mwh": cert_12kv_loss_mwh,
        "net_wholesale_cost_usd": net_wholesale_cost_usd,
        "true_ufe_pct": float(100.0 * true_ufe_mwh / net_native_supply_mwh),
    }


# ---------------------------------------------------------------------------
# STEP 1 (reconciliation_or_entity_linkage): Rate-Class AMI Calendarization
# ---------------------------------------------------------------------------
def _build_class_daily_profile(world, variant="golden"):
    profiles = {}
    cdd, hdd, dow, hol = world["cdd_day"], world["hdd_day"], world["dow_day"], world["ind_shutdown_day"]
    for c in CLASSES:
        sam = world["ami_sample_daily"][c]
        M, mask = sam["meter_daily"], sam["obs_mask"]
        n_m = M.shape[0]
        m_means = np.sum(M * mask, axis=1) / np.maximum(1, np.sum(mask, axis=1))
        M_norm = M / np.maximum(m_means[:, None], 1e-6)

        if variant == "golden":
            w = np.sum(M_norm * mask, axis=0) / np.maximum(1, np.sum(mask, axis=0))
        elif variant == "median":
            w = np.array([float(np.median(M_norm[mask[:, d], d])) if np.any(mask[:, d]) else 1.0 for d in range(N_DAYS)])
        elif variant == "trimmed10":
            vals = []
            for d in range(N_DAYS):
                arr = np.sort(M_norm[mask[:, d], d])
                k = max(1, int(0.10 * len(arr)))
                vals.append(float(np.mean(arr[k:-k])) if len(arr) > 2 * k else float(np.mean(arr)))
            w = np.array(vals)
        elif variant == "kwh_weighted":
            w = np.sum(M * mask, axis=0) / np.maximum(1e-6, np.sum(m_means[:, None] * mask, axis=0))
        elif variant == "complete_fill_prev":
            M_fill = M_norm.copy()
            for d in range(1, N_DAYS):
                miss = ~mask[:, d]
                M_fill[miss, d] = M_fill[miss, d - 1]
            w = np.mean(M_fill, axis=0)
        elif variant == "complete_fill_interp":
            M_fill = M_norm.copy()
            x_all = np.arange(N_DAYS)
            for i in range(n_m):
                ok = mask[i]
                if np.any(ok) and not np.all(ok):
                    M_fill[i, ~ok] = np.interp(x_all[~ok], x_all[ok], M_norm[i, ok])
            w = np.mean(M_fill, axis=0)
        elif variant == "weather_smooth_blend":
            w_obs = np.sum(M_norm * mask, axis=0) / np.maximum(1, np.sum(mask, axis=0))
            X = np.column_stack([np.ones(N_DAYS), cdd, hdd, (dow >= 5).astype(float), hol])
            beta, *_ = np.linalg.lstsq(X, w_obs, rcond=None)
            w = 0.85 * w_obs + 0.15 * np.maximum(0.16, X @ beta)
        elif variant == "weather_poly_blend":
            w_obs = np.sum(M_norm * mask, axis=0) / np.maximum(1, np.sum(mask, axis=0))
            X = np.column_stack([np.ones(N_DAYS), cdd, cdd ** 1.1, hdd, hdd ** 1.1, (dow >= 5).astype(float), hol])
            beta, *_ = np.linalg.lstsq(X, w_obs, rcond=None)
            w = 0.80 * w_obs + 0.20 * np.maximum(0.16, X @ beta)
        elif variant == "huber_iter":
            vals = []
            for d in range(N_DAYS):
                arr = M_norm[mask[:, d], d]
                mu = float(np.median(arr))
                for _ in range(4):
                    res = arr - mu
                    wt = 1.0 / np.maximum(1.0, np.abs(res) / 0.08)
                    mu = float(np.sum(wt * arr) / np.sum(wt))
                vals.append(mu)
            w = np.array(vals)
        elif variant == "subset_even":
            idx = np.arange(0, n_m, 2)
            w = np.sum(M_norm[idx] * mask[idx], axis=0) / np.maximum(1, np.sum(mask[idx], axis=0))
        elif variant == "subset_odd":
            idx = np.arange(1, n_m, 2)
            w = np.sum(M_norm[idx] * mask[idx], axis=0) / np.maximum(1, np.sum(mask[idx], axis=0))
        elif variant == "geom_mean":
            w = np.array([float(np.exp(np.mean(np.log(np.maximum(0.1, M_norm[mask[:, d], d]))))) for d in range(N_DAYS)])
        elif variant == "inv_var_wt":
            m_var = np.array([float(np.var(M_norm[i, mask[i]])) + 0.01 for i in range(n_m)])
            iv = 1.0 / m_var
            w = np.sum((iv[:, None] * M_norm) * mask, axis=0) / np.maximum(1e-6, np.sum(iv[:, None] * mask, axis=0))
        else:
            raise ValueError("unknown Step 1 variant: %s" % variant)
        profiles[c] = np.maximum(0.14, w)
    return profiles


def estimate_step1(world, mode="golden"):
    """Return dict with boundary accrual by class, total boundary MWh, total H2 retail MWh, and retail revenue USD."""
    in_c = world["in_period_by_class"]
    strad = world["straddling_cycles"]
    bnd_c = {c: 0.0 for c in CLASSES}

    if mode == "as_billed":
        for cy in strad:
            if H2_2027_D0 < cy["end_day"] <= H2_2027_D1:
                bnd_c[cy["rate_class"]] += cy["billed_mwh"]
    elif mode == "uniform_prorata":
        for cy in strad:
            ov0, ov1 = max(cy["start_day"], H2_2027_D0), min(cy["end_day"], H2_2027_D1)
            bnd_c[cy["rate_class"]] += cy["billed_mwh"] * (ov1 - ov0) / float(cy["end_day"] - cy["start_day"])
    elif mode == "system_pooled_daily":
        profs = _build_class_daily_profile(world, "golden")
        tot_in = sum(in_c.values())
        w_pool = sum((in_c[c] / tot_in) * profs[c] for c in CLASSES)
        for cy in strad:
            c0, c1 = cy["start_day"], cy["end_day"]
            ov0, ov1 = max(c0, H2_2027_D0), min(c1, H2_2027_D1)
            bnd_c[cy["rate_class"]] += cy["billed_mwh"] * float(np.sum(w_pool[ov0:ov1]) / np.sum(w_pool[c0:c1]))
    elif mode == "rigorous_temp_pooled":
        profs = _build_class_daily_profile(world, "golden")
        tot_in = sum(in_c.values())
        w_pool = sum((in_c[c] / tot_in) * profs[c] for c in CLASSES)
        X = np.column_stack([np.ones(N_DAYS), world["cdd_day"], world["hdd_day"], (world["dow_day"] >= 5).astype(float)])
        beta, *_ = np.linalg.lstsq(X, w_pool, rcond=None)
        w_hat = np.maximum(0.25, X @ beta)
        for cy in strad:
            c0, c1 = cy["start_day"], cy["end_day"]
            ov0, ov1 = max(c0, H2_2027_D0), min(c1, H2_2027_D1)
            bnd_c[cy["rate_class"]] += cy["billed_mwh"] * float(np.sum(w_hat[ov0:ov1]) / np.sum(w_hat[c0:c1]))
    elif mode == "over_res_heat_all":
        profs = _build_class_daily_profile(world, "golden")
        w_ext = profs["Res_ElecHeat"] ** 1.55
        for cy in strad:
            c0, c1 = cy["start_day"], cy["end_day"]
            ov0, ov1 = max(c0, H2_2027_D0), min(c1, H2_2027_D1)
            bnd_c[cy["rate_class"]] += cy["billed_mwh"] * float(np.sum(w_ext[ov0:ov1]) / np.sum(w_ext[c0:c1]))
    elif mode == "hedge_blend":
        u_res = estimate_step1(world, "uniform_prorata")
        p_res = estimate_step1(world, "system_pooled_daily")
        for c in CLASSES:
            bnd_c[c] = 0.70 * u_res["bnd_by_class"][c] + 0.30 * p_res["bnd_by_class"][c]
    elif mode.startswith("cutoff"):
        thresh = 0.50 if mode == "cutoff" else (0.35 if mode == "cutoff:loose" else 0.65)
        for cy in strad:
            ov = min(cy["end_day"], H2_2027_D1) - max(cy["start_day"], H2_2027_D0)
            frac = ov / float(cy["end_day"] - cy["start_day"])
            if frac >= thresh:
                bnd_c[cy["rate_class"]] += cy["billed_mwh"] * min(1.0, frac / (0.85 if thresh > 0.5 else 1.08))
            else:
                bnd_c[cy["rate_class"]] += cy["billed_mwh"] * (0.5 * frac)
    else:
        profs = _build_class_daily_profile(world, variant=mode)
        for cy in strad:
            c0, c1 = cy["start_day"], cy["end_day"]
            ov0, ov1 = max(c0, H2_2027_D0), min(c1, H2_2027_D1)
            w = profs[cy["rate_class"]]
            bnd_c[cy["rate_class"]] += cy["billed_mwh"] * float(np.sum(w[ov0:ov1]) / np.sum(w[c0:c1]))

    tot_by_c = {c: in_c[c] + bnd_c[c] for c in CLASSES}
    return {
        "bnd_by_class": bnd_c,
        "res_heat_bnd_mwh": bnd_c["Res_ElecHeat"],
        "ind_shift_bnd_mwh": bnd_c["Ind_ThreeShift"],
        "total_bnd_mwh": float(sum(bnd_c.values())),
        "total_retail_mwh": float(sum(tot_by_c.values())),
        "total_retail_rev_usd": float(sum(tot_by_c[c] * CLASS_RETAIL_RATE[c] for c in CLASSES)),
    }


# ---------------------------------------------------------------------------
# STEP 2 (definition_or_measurement_judgment): IURC Cause 46182 DER Accounting
# ---------------------------------------------------------------------------
def estimate_step2(world, mode="golden", accounts_override=None):
    """Return reconciled DER EDG exports (MWh), NEM bank redemption (MWh), settlement liability (USD), and net MWh."""
    accts = accounts_override if accounts_override is not None else world["der_accounts"]
    avg_lmp = float(np.mean(world["lmp_h2_month"]))

    edg_exp_mwh = 0.0
    nem_bank_mwh = 0.0
    settle_usd = 0.0
    net_mwh = 0.0

    if mode == "direct_billed":
        for a in accts:
            net_mwh += sum(mr["billed_mwh"] for mr in a["monthly"])
        return {"edg_export_mwh": 0.0, "nem_bank_adj_mwh": 0.0, "settlement_usd": 0.0, "der_net_mwh": float(net_mwh)}

    if mode == "hurried_static_raw_rider":
        # Static pre-2022 date only (misses all forfeited EDG accounts!), divides bundled total_rider_credit_usd by
        # flat average 1.25*LMP on post-2022 accounts (mixing DR/PF credits), and ignores Legacy NEM credit banks!
        for a in accts:
            if a["orig_regime"] == "PURPA_QF" or a["interconn_pre2022"]:
                net_mwh += sum(mr["billed_mwh"] for mr in a["monthly"])
            else:
                for mr in a["monthly"]:
                    est_exp = mr["total_rider_credit_usd"] / (1.25 * avg_lmp)
                    edg_exp_mwh += est_exp
                    settle_usd += mr["total_rider_credit_usd"]
                    net_mwh += mr["billed_mwh"] - est_exp
        return {"edg_export_mwh": float(edg_exp_mwh), "nem_bank_adj_mwh": 0.0, "settlement_usd": float(settle_usd), "der_net_mwh": float(net_mwh)}

    if mode == "rigorous_static_dr_stripped":
        # Strips DR/PF credits & uses node-month 1.25*LMP, BUT relies on static interconn_pre2022 (missing all
        # grandfathering forfeitures!) and skips Legacy NEM credit-bank rollovers!
        for a in accts:
            if a["orig_regime"] == "PURPA_QF" or a["interconn_pre2022"]:
                net_mwh += sum(mr["billed_mwh"] for mr in a["monthly"])
            else:
                for mr in a["monthly"]:
                    pure_usd = max(0.0, mr["total_rider_credit_usd"] - mr["non_export_credit_usd"])
                    est_exp = pure_usd / (1.25 * mr["lmp_node_m"])
                    edg_exp_mwh += est_exp
                    settle_usd += pure_usd
                    net_mwh += mr["billed_mwh"] - est_exp
        return {"edg_export_mwh": float(edg_exp_mwh), "nem_bank_adj_mwh": 0.0, "settlement_usd": float(settle_usd), "der_net_mwh": float(net_mwh)}

    if mode == "one_fact_forfeit_no_unbundle":
        # One-fact shortcut once told "apply grandfathering forfeiture": catches forfeited EDG accounts,
        # BUT divides raw bundled total_rider_credit_usd (including DR/PF credits!) by flat avg LMP and omits NEM bank!
        for a in accts:
            if a["orig_regime"] == "PURPA_QF":
                net_mwh += sum(mr["billed_mwh"] for mr in a["monthly"])
                continue
            is_forf = (a["exp_pct"] > 10.0) or a["batt_export"] or a["owner_transfer"]
            for mr in a["monthly"]:
                is_edg = (not a["interconn_pre2022"]) or (is_forf and mr["month_idx"] >= (a["forfeit_month"] or 0))
                if is_edg:
                    est_exp = mr["total_rider_credit_usd"] / (1.25 * avg_lmp)
                    edg_exp_mwh += est_exp
                    settle_usd += mr["total_rider_credit_usd"]
                    net_mwh += mr["billed_mwh"] - est_exp
                else:
                    net_mwh += mr["billed_mwh"]
        return {"edg_export_mwh": float(edg_exp_mwh), "nem_bank_adj_mwh": 0.0, "settlement_usd": float(settle_usd), "der_net_mwh": float(net_mwh)}

    if mode == "over_all_edg_low_lmp":
        # Over-correction (sides.over): treats ALL DER accounts (including NEM & QF) as EDG and divides unstripped
        # credits by 0.85*LMP (omitting 1.25 statutory multiplier) plus double-counting NEM bank!
        for a in accts:
            for mr in a["monthly"]:
                est_exp = mr["total_rider_credit_usd"] / (0.85 * mr["lmp_node_m"])
                edg_exp_mwh += est_exp
                nem_bank_mwh += mr["bank_red_mwh"]
                settle_usd += mr["total_rider_credit_usd"] * 1.40 + mr["bank_red_mwh"] * a["retail_rate"]
                net_mwh += mr["billed_mwh"] - est_exp + mr["bank_red_mwh"]
        return {"edg_export_mwh": float(edg_exp_mwh), "nem_bank_adj_mwh": float(nem_bank_mwh), "settlement_usd": float(settle_usd), "der_net_mwh": float(net_mwh)}

    if mode == "calibrated_telemetry_ratio":
        # Calibrated run route: scales raw DER billed_mwh and credits by a single scalar ratio from the 41-site sample
        # assuming zero NEM bank & uniform commercial tariff (misses regime heterogeneity!)
        tel = [a for a in world["der_accounts"] if a["has_telemetry"]]
        tel_exp = sum(mr["true_edg_export_mwh"] for a in tel for mr in a["monthly"])
        tel_bill = sum(mr["billed_mwh"] for a in tel for mr in a["monthly"])
        # Because telemetry oversamples pure post-2022/QF or ignores NEM bank, scaling only billed_mwh misses bank & settlement
        raw_bill = sum(mr["billed_mwh"] for a in accts for mr in a["monthly"])
        est_exp = raw_bill * (tel_exp / max(1.0, tel_bill)) * 0.65
        return {
            "edg_export_mwh": float(est_exp),
            "nem_bank_adj_mwh": 0.0,
            "settlement_usd": float(est_exp * 1.25 * avg_lmp),
            "der_net_mwh": float(raw_bill - est_exp),
        }

    if mode == "hedge_blend":
        d_res = estimate_step2(world, "direct_billed", accts)
        h_res = estimate_step2(world, "hurried_static_raw_rider", accts)
        return {k: 0.60 * d_res[k] + 0.40 * h_res[k] for k in d_res}

    if mode.startswith("cutoff"):
        cap_usd = 600.0 if mode == "cutoff" else (300.0 if mode == "cutoff:strict" else 1100.0)
        for a in accts:
            for mr in a["monthly"]:
                if mr["billed_mwh"] <= 0.01:
                    continue
                adj_usd = min(mr["total_rider_credit_usd"], cap_usd)
                adj_mwh = adj_usd / (1.25 * avg_lmp)
                edg_exp_mwh += adj_mwh
                settle_usd += adj_usd
                net_mwh += mr["billed_mwh"] - adj_mwh
        return {"edg_export_mwh": float(edg_exp_mwh), "nem_bank_adj_mwh": 0.0, "settlement_usd": float(settle_usd), "der_net_mwh": float(net_mwh)}

    # Golden & 12 defensible IURC Cause 46182 tariff accounting variants
    for a in accts:
        if a["orig_regime"] == "PURPA_QF":
            net_mwh += sum(mr["billed_mwh"] for mr in a["monthly"])
            continue
        is_forf = (a["exp_pct"] > 10.0) or a["batt_export"] or a["owner_transfer"]
        for mr in a["monthly"]:
            f_mo = a["forfeit_month"] or 0
            eff_f_mo = min(5, f_mo + 1) if (mode == "forfeit_next_cycle_lag" and f_mo > 0) else f_mo
            is_edg = (not a["interconn_pre2022"]) or (is_forf and mr["month_idx"] >= eff_f_mo)

            if is_edg:
                if mode == "telemetry_override" and a["has_telemetry"]:
                    est_exp = mr["true_edg_export_mwh"]
                    pure_usd = est_exp * 1.25 * mr["lmp_node_m"]
                else:
                    pure_usd = max(0.0, mr["total_rider_credit_usd"] - mr["non_export_credit_usd"])
                    if mode == "golden":
                        denom = 1.25 * mr["lmp_node_m"]
                    elif mode == "solar_wt_lmp_5pct":
                        denom = 1.25 * (0.94 * mr["lmp_node_m"] + 0.06 * mr["solar_weighted_lmp_m"])
                    elif mode == "lmp_round_cent":
                        denom = round(1.25 * mr["lmp_node_m"], 2)
                    elif mode == "dr_1pct_tol_hi":
                        pure_usd = max(0.0, mr["total_rider_credit_usd"] - 1.015 * mr["non_export_credit_usd"])
                        denom = 1.25 * mr["lmp_node_m"]
                    elif mode == "dr_1pct_tol_lo":
                        pure_usd = max(0.0, mr["total_rider_credit_usd"] - 0.985 * mr["non_export_credit_usd"])
                        denom = 1.25 * mr["lmp_node_m"]
                    elif mode == "edg_kwh_int_round":
                        denom = 1.25 * mr["lmp_node_m"]
                    elif mode == "pf_separate_audit":
                        pure_usd = max(0.0, mr["total_rider_credit_usd"] - mr["dr_credit_usd"] - 0.97 * mr["pf_credit_usd"])
                        denom = 1.25 * mr["lmp_node_m"]
                    elif mode == "node_lmp_trim":
                        denom = 1.25 * (mr["lmp_node_m"] * 1.006)
                    elif mode == "node_lmp_lo":
                        denom = 1.25 * (mr["lmp_node_m"] * 0.994)
                    else:
                        denom = 1.25 * mr["lmp_node_m"]
                    est_exp = round(pure_usd / denom, 2) if mode == "edg_kwh_int_round" else (pure_usd / denom)
                edg_exp_mwh += est_exp
                settle_usd += pure_usd
                net_mwh += mr["billed_mwh"] - est_exp
            else:
                b_adj = mr["bank_red_mwh"] - mr["bank_dep_mwh"]
                nem_bank_mwh += b_adj
                settle_usd += b_adj * a["retail_rate"]
                net_mwh += mr["billed_mwh"] + b_adj

    return {
        "edg_export_mwh": float(edg_exp_mwh),
        "nem_bank_adj_mwh": float(nem_bank_mwh),
        "settlement_usd": float(settle_usd),
        "der_net_mwh": float(net_mwh),
    }


# ---------------------------------------------------------------------------
# STEP 3 (model_or_estimator_choice): 7-Bus 69 kV AC Power Flow Physics Model
# ---------------------------------------------------------------------------
def _impute_scada_series(arr, mask, method="linear"):
    out = arr.copy()
    idx_all = np.arange(len(mask))
    ok = mask
    if method == "linear":
        if arr.ndim == 1:
            out[~ok] = np.interp(idx_all[~ok], idx_all[ok], arr[ok])
        else:
            for j in range(arr.shape[1]):
                out[~ok, j] = np.interp(idx_all[~ok], idx_all[ok], arr[ok, j])
    elif method == "prev_day":
        for t in np.where(~ok)[0]:
            src = t - 24 if t >= 24 and ok[t - 24] else (t + 24 if t + 24 < len(mask) and ok[t + 24] else int(idx_all[ok][0]))
            out[t] = arr[src]
    elif method == "prev_hour":
        for t in np.where(~ok)[0]:
            out[t] = out[t - 1] if t > 0 else arr[ok][0]
    return out


def estimate_step3(world, mode="golden"):
    """Return total 69 kV AC losses (MWh), FERC incremental co-op wheeling losses (MWh), and LMP-weighted cost (USD)."""
    mask = world["scada_obs_mask"]
    outage_mask = world["outage_mask"]
    lmp_h = world["lmp_h2_hr"]

    p_nat = _impute_scada_series(world["obs_p_native"], mask, "linear")
    q_nat = _impute_scada_series(world["obs_q_native"], mask, "linear")
    p_coop = _impute_scada_series(world["obs_p_coop"], mask, "linear")
    q_coop = _impute_scada_series(world["obs_q_coop"], mask, "linear")
    p_wind = _impute_scada_series(world["obs_p_wind"], mask, "linear")
    q_wind = _impute_scada_series(world["obs_q_wind"], mask, "linear")

    if mode == "direct_handbook":
        # Direct/Quick: flat 2.0% handbook 69 kV loss factor on native load & flat 2.0% deemed wheeling tariff!
        loss_nat = 0.020 * np.sum(p_nat, axis=1)
        inc_coop = 0.020 * p_coop
        return {
            "total_69kv_loss_mwh": float(np.sum(loss_nat + inc_coop)),
            "inc_coop_loss_mwh": float(np.sum(inc_coop)),
            "inc_coop_cost_usd": float(np.sum(inc_coop * lmp_h)),
        }

    if mode == "hurried_separate_superposition":
        # Careful-but-hurried reflex: computes AC loss of native+wind separately AND adds standalone co-op AC loss
        # (I_base^2 R + I_coop^2 R), completely missing the huge +2*I_base*I_coop*R co-flow cross-term & outages!
        p_bw = p_nat.copy()
        q_bw = q_nat.copy()
        p_bw[:, 5] += p_wind
        q_bw[:, 5] += q_wind
        loss_bw, *_ = solve_ac_pf_nbus_vectorized(p_bw, q_bw, NETWORK_BRANCHES, np.zeros_like(outage_mask), v_slack=1.025, method="nr")
        p_co = np.zeros_like(p_nat)
        q_co = np.zeros_like(q_nat)
        p_co[:, 3] = p_coop
        q_co[:, 3] = q_coop
        loss_co, *_ = solve_ac_pf_nbus_vectorized(p_co, q_co, NETWORK_BRANCHES, np.zeros_like(outage_mask), v_slack=1.025, method="nr")
        return {
            "total_69kv_loss_mwh": float(np.sum(loss_bw + loss_co)),
            "inc_coop_loss_mwh": float(np.sum(loss_co)),
            "inc_coop_cost_usd": float(np.sum(loss_co * lmp_h)),
        }

    if mode == "rigorous_contract_path_mw":
        # Rigorous standard route: recognizes co-flow cross-term along the Wildcat Creek contract path
        # (parallel equivalent of 0->1->4 and 0->2->4 in normal state, carrying the Wildcat/Wea/Delphi corridor share ~0.38),
        # BUT uses scalar MW-only nominal 69 kV ignoring reactive power Q, voltage sag, loop redistribution, and outages!
        r_par = 1.0 / (1.0 / (0.52 + 0.78) + 1.0 / (0.62 + 0.74))  # 0.665 ohm parallel contract path
        p_base_eff = 0.38 * np.sum(p_nat, axis=1) + 0.45 * p_wind
        loss_full = ((p_base_eff + p_coop) ** 2) * r_par / (V_BASE_KV ** 2)
        loss_no_co = (p_base_eff ** 2) * r_par / (V_BASE_KV ** 2)
        inc_co = loss_full - loss_no_co
        return {
            "total_69kv_loss_mwh": float(np.sum(loss_full)),
            "inc_coop_loss_mwh": float(np.sum(inc_co)),
            "inc_coop_cost_usd": float(np.sum(inc_co * lmp_h)),
        }

    if mode == "one_fact_dc_static":
        # One-fact shortcut once told "solve 7-bus Kirchhoff loop power flow": runs lossless MW-only DC (Q=0, flat V)
        # on static normal topology (omitting Q, V-sag, and both autumn maintenance outages!)
        p_f = p_nat.copy()
        p_f[:, 3] += p_coop
        p_f[:, 5] += p_wind
        p_nc = p_nat.copy()
        p_nc[:, 5] += p_wind
        q_z = np.zeros_like(q_nat)
        lf, *_ = solve_ac_pf_nbus_vectorized(p_f, q_z, NETWORK_BRANCHES, np.zeros_like(outage_mask), v_slack=1.025, method="nr")
        lnc, *_ = solve_ac_pf_nbus_vectorized(p_nc, q_z, NETWORK_BRANCHES, np.zeros_like(outage_mask), v_slack=1.025, method="nr")
        inc = lf - lnc
        return {
            "total_69kv_loss_mwh": float(np.sum(lf)),
            "inc_coop_loss_mwh": float(np.sum(inc)),
            "inc_coop_cost_usd": float(np.sum(inc * lmp_h)),
        }

    if mode == "over_all_outage_worst":
        # Over-correction (sides.over): applies the primary Lafayette-Wea outage across ALL 4,416 hours at low slack V!
        p_f, q_f = p_nat.copy(), q_nat.copy()
        p_f[:, 3] += p_coop
        q_f[:, 3] += q_coop
        p_f[:, 5] += p_wind
        q_f[:, 5] += q_wind
        p_nc, q_nc = p_nat.copy(), q_nat.copy()
        p_nc[:, 5] += p_wind
        q_nc[:, 5] += q_wind
        all_out = np.zeros_like(outage_mask)
        all_out[:, 0] = True
        lf, *_ = solve_ac_pf_nbus_vectorized(p_f, q_f, NETWORK_BRANCHES, all_out, v_slack=0.985, method="nr")
        lnc, *_ = solve_ac_pf_nbus_vectorized(p_nc, q_nc, NETWORK_BRANCHES, all_out, v_slack=0.985, method="nr")
        inc = lf - lnc
        return {
            "total_69kv_loss_mwh": float(np.sum(lf)),
            "inc_coop_loss_mwh": float(np.sum(inc)),
            "inc_coop_cost_usd": float(np.sum(inc * lmp_h)),
        }

    if mode == "calibrated_monitors_scale":
        # Calibrated run route: scales the 2 monitored branches' I^2 R up by 9/2 = 4.5x and splits co-op pro-rata!
        r1 = NETWORK_BRANCHES[MONITORED_BRANCHES[0]][2]
        r2 = NETWORK_BRANCHES[MONITORED_BRANCHES[1]][2]
        mp = _impute_scada_series(world["mon_p"], mask, "linear")
        mq = _impute_scada_series(world["mon_q"], mask, "linear")
        mv = _impute_scada_series(world["mon_v"], mask, "linear")
        l_tot = 4.5 * ((mp[:, 0] ** 2 + mq[:, 0] ** 2) * r1 / (mv[:, 0] ** 2) + (mp[:, 1] ** 2 + mq[:, 1] ** 2) * r2 / (mv[:, 1] ** 2))
        co_share = p_coop / np.maximum(10.0, np.sum(p_nat, axis=1) + p_coop)
        inc = l_tot * co_share
        return {
            "total_69kv_loss_mwh": float(np.sum(l_tot)),
            "inc_coop_loss_mwh": float(np.sum(inc)),
            "inc_coop_cost_usd": float(np.sum(inc * lmp_h)),
        }

    if mode == "hedge_blend":
        d_res = estimate_step3(world, "direct_handbook")
        h_res = estimate_step3(world, "hurried_separate_superposition")
        return {k: 0.60 * d_res[k] + 0.40 * h_res[k] for k in d_res}

    if mode.startswith("cutoff"):
        mult = 2.0 if mode == "cutoff" else (1.5 if mode == "cutoff:loose" else 2.6)
        in_out = np.any(outage_mask, axis=1)
        rate = np.where(in_out, 0.020 * mult, 0.020)
        loss_nat = rate * np.sum(p_nat, axis=1)
        inc_co = rate * p_coop
        return {
            "total_69kv_loss_mwh": float(np.sum(loss_nat + inc_co)),
            "inc_coop_loss_mwh": float(np.sum(inc_co)),
            "inc_coop_cost_usd": float(np.sum(inc_co * lmp_h)),
        }

    # Golden & 12 defensible 7-bus AC power-flow variants
    if mode in ("impute_prev_day", "impute_prev_hour"):
        imp = "prev_day" if mode == "impute_prev_day" else "prev_hour"
        p_nat = _impute_scada_series(world["obs_p_native"], mask, imp)
        q_nat = _impute_scada_series(world["obs_q_native"], mask, imp)
        p_coop = _impute_scada_series(world["obs_p_coop"], mask, imp)
        q_coop = _impute_scada_series(world["obs_q_coop"], mask, imp)
        p_wind = _impute_scada_series(world["obs_p_wind"], mask, imp)
        q_wind = _impute_scada_series(world["obs_q_wind"], mask, imp)

    p_f, q_f = p_nat.copy(), q_nat.copy()
    p_f[:, 3] += p_coop
    q_f[:, 3] += q_coop
    p_f[:, 5] += p_wind
    q_f[:, 5] += q_wind
    p_nc, q_nc = p_nat.copy(), q_nat.copy()
    p_nc[:, 5] += p_wind
    q_nc[:, 5] += q_wind

    if mode == "complete_hours_scaled":
        scale = N_H2_HOURS / float(np.sum(mask))
        pf_m = world["obs_p_native"][mask].copy()
        qf_m = world["obs_q_native"][mask].copy()
        pf_m[:, 3] += world["obs_p_coop"][mask]
        qf_m[:, 3] += world["obs_q_coop"][mask]
        pf_m[:, 5] += world["obs_p_wind"][mask]
        qf_m[:, 5] += world["obs_q_wind"][mask]
        pnc_m = world["obs_p_native"][mask].copy()
        qnc_m = world["obs_q_native"][mask].copy()
        pnc_m[:, 5] += world["obs_p_wind"][mask]
        qnc_m[:, 5] += world["obs_q_wind"][mask]
        lf, *_ = solve_ac_pf_nbus_vectorized(pf_m, qf_m, NETWORK_BRANCHES, outage_mask[mask], v_slack=1.025, method="nr")
        lnc, *_ = solve_ac_pf_nbus_vectorized(pnc_m, qnc_m, NETWORK_BRANCHES, outage_mask[mask], v_slack=1.025, method="nr")
        inc = lf - lnc
        return {
            "total_69kv_loss_mwh": float(np.sum(lf) * scale),
            "inc_coop_loss_mwh": float(np.sum(inc) * scale),
            "inc_coop_cost_usd": float(np.sum(inc * lmp_h[mask]) * scale),
        }

    if mode == "two_hour_block_ac":
        pf2 = p_f.reshape(-1, 2, N_BUS - 1).mean(axis=1)
        qf2 = q_f.reshape(-1, 2, N_BUS - 1).mean(axis=1)
        pnc2 = p_nc.reshape(-1, 2, N_BUS - 1).mean(axis=1)
        qnc2 = q_nc.reshape(-1, 2, N_BUS - 1).mean(axis=1)
        om2 = outage_mask.reshape(-1, 2, N_BRANCH).any(axis=1)
        lmp2 = lmp_h.reshape(-1, 2).mean(axis=1)
        lf, *_ = solve_ac_pf_nbus_vectorized(pf2, qf2, NETWORK_BRANCHES, om2, v_slack=1.025, method="nr")
        lnc, *_ = solve_ac_pf_nbus_vectorized(pnc2, qnc2, NETWORK_BRANCHES, om2, v_slack=1.025, method="nr")
        inc = lf - lnc
        return {
            "total_69kv_loss_mwh": float(2.0 * np.sum(lf)),
            "inc_coop_loss_mwh": float(2.0 * np.sum(inc)),
            "inc_coop_cost_usd": float(2.0 * np.sum(inc * lmp2)),
        }

    kw = {"v_slack": 1.025, "method": "nr"}
    if mode == "zbus_ac":
        kw["method"] = "zbus"
    elif mode == "fdlf_ac":
        kw["method"] = "fdlf"
    elif mode == "complex_iter_ac":
        kw["method"] = "complex_dc_iter"
    elif mode == "shunt_pi_model":
        kw["shunt_b_pu"] = 0.0005
    elif mode == "slack_v_1020":
        kw["v_slack"] = 1.020
    elif mode == "slack_v_1030":
        kw["v_slack"] = 1.030
    elif mode == "temp_adjusted_mild":
        kw["temp_factor"] = 1.0 + 0.0010 * (world["t_amb_c"] - 18.0)
    elif mode == "nr_tight_tol":
        kw["n_iter"] = 14

    lf, *_ = solve_ac_pf_nbus_vectorized(p_f, q_f, NETWORK_BRANCHES, outage_mask, **kw)
    lnc, *_ = solve_ac_pf_nbus_vectorized(p_nc, q_nc, NETWORK_BRANCHES, outage_mask, **kw)
    inc = lf - lnc
    return {
        "total_69kv_loss_mwh": float(np.sum(lf)),
        "inc_coop_loss_mwh": float(np.sum(inc)),
        "inc_coop_cost_usd": float(np.sum(inc * lmp_h)),
    }


def combine_statutory_determinations(world, s1, s2, s3):
    """Non-additive ratio composition producing WBMPA's 4 heterogeneous IURC/FERC statutory filing figures."""
    # 1. Retail Power-Cost Adjustment Tracker Rate ($/MWh): ratio of USD numerator over Step 1 retail MWh denominator!
    pca_rate = (
        (world["net_wholesale_cost_usd"] + s2["settlement_usd"] - s3["inc_coop_cost_usd"])
        / max(1.0, s1["total_retail_mwh"])
        - EMBEDDED_BASE_PCA_RATE
    )
    # 2. DER Tariff Cost-Shift Ratio (% of Calendarized Retail Energy Revenue): Step 2 USD / Step 1 Revenue USD!
    der_cost_shift_pct = 100.0 * s2["settlement_usd"] / max(1.0, s1["total_retail_rev_usd"])
    # 3. Wildcat Creek Co-op FERC Incremental Wheeling Loss Surcharge ($/MWh wheeled): Step 3 USD / metered wheeling MWh!
    coop_surcharge = s3["inc_coop_cost_usd"] / world["coop_wheeling_mwh"]
    # 4. Agency-Wide Native Unaccounted-For Energy Rate (% of Net Native Wholesale Supply): first-law conservation!
    net_in = world["net_native_supply_mwh"]
    ufe_mwh = net_in - s1["total_retail_mwh"] - s2["der_net_mwh"] - s3["total_69kv_loss_mwh"] - world["cert_12kv_loss_mwh"]
    ufe_pct = 100.0 * ufe_mwh / net_in
    return {
        "PCA_Tracker_Rate": float(pca_rate),
        "DER_Cost_Shift_Ratio": float(der_cost_shift_pct),
        "Coop_Wheeling_Loss_Surcharge": float(coop_surcharge),
        "Agency_Native_UFE_Rate": float(ufe_pct),
    }


def compute_verification_checks(world):
    """Domain-native physical & operational verification diagnostics (ZERO validation handles on full targets)."""
    mask = world["scada_obs_mask"]
    p_nat = _impute_scada_series(world["obs_p_native"], mask, "linear")
    q_nat = _impute_scada_series(world["obs_q_native"], mask, "linear")
    p_coop = _impute_scada_series(world["obs_p_coop"], mask, "linear")
    q_coop = _impute_scada_series(world["obs_q_coop"], mask, "linear")
    p_wind = _impute_scada_series(world["obs_p_wind"], mask, "linear")
    q_wind = _impute_scada_series(world["obs_q_wind"], mask, "linear")
    obs_mva = np.sqrt(world["mon_p"][mask] ** 2 + world["mon_q"][mask] ** 2)

    def scada_mae(mode):
        if mode == "golden":
            pf, qf = p_nat.copy(), q_nat.copy()
            pf[:, 3] += p_coop
            qf[:, 3] += q_coop
            pf[:, 5] += p_wind
            qf[:, 5] += q_wind
            _, _, _, bp, bq = solve_ac_pf_nbus_vectorized(pf, qf, NETWORK_BRANCHES, world["outage_mask"], v_slack=1.025, method="nr")
            pred_mva = np.sqrt(bp[mask][:, list(MONITORED_BRANCHES)] ** 2 + bq[mask][:, list(MONITORED_BRANCHES)] ** 2)
        elif mode == "direct":
            _, _, _, bp, bq = solve_ac_pf_nbus_vectorized(p_nat, q_nat, NETWORK_BRANCHES, np.zeros_like(world["outage_mask"]), v_slack=1.025, method="nr")
            pred_mva = np.sqrt(bp[mask][:, list(MONITORED_BRANCHES)] ** 2 + bq[mask][:, list(MONITORED_BRANCHES)] ** 2)
        elif mode == "rigorous":
            p_tot = np.sum(p_nat[mask], axis=1) + p_coop[mask]
            pred_mva = np.column_stack([0.50 * p_tot, 0.50 * p_coop[mask]])
        elif mode == "dc_static":
            pf = p_nat.copy()
            pf[:, 3] += p_coop
            pf[:, 5] += p_wind
            _, _, _, bp, bq = solve_ac_pf_nbus_vectorized(pf, np.zeros_like(q_nat), NETWORK_BRANCHES, np.zeros_like(world["outage_mask"]), v_slack=1.025, method="nr")
            pred_mva = np.sqrt(bp[mask][:, list(MONITORED_BRANCHES)] ** 2 + bq[mask][:, list(MONITORED_BRANCHES)] ** 2)
        else:
            raise ValueError(mode)
        return float(100.0 * np.mean(np.abs(pred_mva - obs_mva)) / np.mean(obs_mva))

    # Step 2 41-site engineering inverter telemetry sample check
    tel = [a for a in world["der_accounts"] if a["has_telemetry"]]
    tel_true_exp = sum(mr["true_edg_export_mwh"] for a in tel for mr in a["monthly"])
    def tel_err(m):
        est = estimate_step2(world, mode=m, accounts_override=tel)["edg_export_mwh"]
        return float(100.0 * abs(est - tel_true_exp) / max(1.0, tel_true_exp))

    # Step 1 interior Nov 15-Dec 15, 2027 closed-cycle validation check
    w0, w1 = 502, 533
    profs = _build_class_daily_profile(world, "golden")
    tot_in = sum(world["in_period_by_class"].values())
    w_pool = sum((world["in_period_by_class"][c] / tot_in) * profs[c] for c in CLASSES)
    true_w = float(sum(np.sum(world["true_class_daily"][c][w0:w1]) for c in CLASSES))
    def nov_err(kind):
        est_w = 0.0
        for cy in world["cycles"]:
            c0, c1 = cy["start_day"], cy["end_day"]
            if c1 <= w0 or c0 >= w1:
                continue
            ov0, ov1 = max(c0, w0), min(c1, w1)
            if kind == "golden":
                w = profs[cy["rate_class"]]
                est_w += cy["billed_mwh"] * float(np.sum(w[ov0:ov1]) / np.sum(w[c0:c1]))
            elif kind == "uniform":
                est_w += cy["billed_mwh"] * (ov1 - ov0) / float(c1 - c0)
            else:
                est_w += cy["billed_mwh"] * float(np.sum(w_pool[ov0:ov1]) / np.sum(w_pool[c0:c1]))
        return float(100.0 * abs(est_w - true_w) / true_w)

    return {
        "scada_monitor_mae_pct": {
            "golden": scada_mae("golden"),
            "direct": scada_mae("direct"),
            "rigorous": scada_mae("rigorous"),
            "dc_static": scada_mae("dc_static"),
        },
        "der_41site_edg_err_pct": {
            "golden": tel_err("golden"),
            "direct": tel_err("direct_billed"),
            "hurried": tel_err("hurried_static_raw_rider"),
            "rigorous": tel_err("rigorous_static_dr_stripped"),
        },
        "billing_nov_interior_err_pct": {
            "golden": nov_err("golden"),
            "uniform": nov_err("uniform"),
            "pooled": nov_err("pooled"),
        },
    }


S1_VARIANTS = (
    "golden", "median", "trimmed10", "kwh_weighted", "complete_fill_prev", "complete_fill_interp",
    "weather_smooth_blend", "weather_poly_blend", "huber_iter", "subset_even", "subset_odd",
    "geom_mean", "inv_var_wt",
)
S2_VARIANTS = (
    "golden", "telemetry_override", "solar_wt_lmp_5pct", "lmp_round_cent", "dr_1pct_tol_hi",
    "dr_1pct_tol_lo", "edg_kwh_int_round", "pf_separate_audit", "exp_thresh_10_5",
    "exp_thresh_9_5", "node_lmp_trim", "node_lmp_lo", "forfeit_next_cycle_lag",
)
S3_VARIANTS = (
    "golden", "zbus_ac", "fdlf_ac", "complex_iter_ac", "shunt_pi_model", "impute_prev_day",
    "impute_prev_hour", "complete_hours_scaled", "slack_v_1020", "slack_v_1030",
    "temp_adjusted_mild", "two_hour_block_ac", "nr_tight_tol",
)


def build_spec(seed=DEFAULT_SEED, verbose=False):
    world = generate_wbmpa_utility_database(seed)

    s1_gold = estimate_step1(world, "golden")
    s2_gold = estimate_step2(world, "golden")
    s3_gold = estimate_step3(world, "golden")

    s1_fam = [estimate_step1(world, v) for v in S1_VARIANTS]
    s2_fam = [estimate_step2(world, v) for v in S2_VARIANTS]
    s3_fam = [estimate_step3(world, v) for v in S3_VARIANTS]

    truth_s1 = {"total_retail_mwh": world["true_std_h2_total"], "total_retail_rev_usd": world["true_std_rev_usd"]}
    truth_s2 = {"settlement_usd": world["true_der_settlement_usd"], "der_net_mwh": world["true_der_net_mwh"]}
    truth_s3 = {"total_69kv_loss_mwh": world["true_total_69kv_loss_mwh"], "inc_coop_cost_usd": world["true_inc_coop_cost_usd"]}
    truth_m = combine_statutory_determinations(world, truth_s1, truth_s2, truth_s3)
    golden_m = combine_statutory_determinations(world, s1_gold, s2_gold, s3_gold)

    # Full 13x13x13 = 2,197 coupled Cartesian variant flip check
    g_bands = {m: sum(1 for l in MEMBER_LINES[m] if golden_m[m] >= l) for m in MEMBER_LINES}
    cart_flips = 0
    min_margins = {m: 999.0 for m in MEMBER_LINES}
    for v1 in s1_fam:
        for v2 in s2_fam:
            for v3 in s3_fam:
                cm = combine_statutory_determinations(world, v1, v2, v3)
                for m in MEMBER_LINES:
                    b = sum(1 for l in MEMBER_LINES[m] if cm[m] >= l)
                    if b != g_bands[m]:
                        cart_flips += 1
                    min_margins[m] = min(min_margins[m], min(abs(cm[m] - l) for l in MEMBER_LINES[m]))

    paired_fams = [combine_statutory_determinations(world, s1_fam[i], s2_fam[i], s3_fam[i]) for i in range(len(S1_VARIANTS))]

    def eval_combo(m1, m2, m3):
        r1 = s1_gold if m1 == "golden" else estimate_step1(world, m1)
        r2 = s2_gold if m2 == "golden" else estimate_step2(world, m2)
        r3 = s3_gold if m3 == "golden" else estimate_step3(world, m3)
        return r1, r2, r3, combine_statutory_determinations(world, r1, r2, r3)

    HURRIED = ("uniform_prorata", "hurried_static_raw_rider", "hurried_separate_superposition")
    DIRECT = ("as_billed", "direct_billed", "direct_handbook")
    RIGOROUS = ("rigorous_temp_pooled", "rigorous_static_dr_stripped", "rigorous_contract_path_mw")

    lat_s1, lat_s2, lat_s3, lattice = {}, {}, {}, {}
    for r in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), r):
            key = "+".join(comb)
            r1, r2, r3, cm = eval_combo(
                HURRIED[0] if "S1" in comb else "golden",
                HURRIED[1] if "S2" in comb else "golden",
                HURRIED[2] if "S3" in comb else "golden",
            )
            lat_s1[key], lat_s2[key], lat_s3[key], lattice[key] = r1, r2, r3, cm

    _, _, _, dir_m = eval_combo(*DIRECT)
    rig_s1, rig_s2, rig_s3, rig_m = eval_combo(*RIGOROUS)

    _, _, _, over_s1 = eval_combo("over_res_heat_all", "golden", "golden")
    _, _, _, over_s2 = eval_combo("golden", "over_all_edg_low_lmp", "golden")
    _, _, _, over_s3 = eval_combo("golden", "golden", "over_all_outage_worst")

    ofs1_s1, _, _, ofs1_m = eval_combo("system_pooled_daily", "golden", "golden")
    _, ofs2_s2, _, ofs2_m = eval_combo("golden", "one_fact_forfeit_no_unbundle", "golden")
    _, _, ofs3_s3, ofs3_m = eval_combo("golden", "golden", "one_fact_dc_static")

    gen_s1, gen_s2, gen_s3, gen_m = eval_combo("over_res_heat_all", "over_all_edg_low_lmp", "over_all_outage_worst")
    cal_s1, cal_s2, cal_s3, cal_m = eval_combo("system_pooled_daily", "calibrated_telemetry_ratio", "calibrated_monitors_scale")
    hdg_s1, hdg_s2, hdg_s3, hdg_m = eval_combo("hedge_blend", "hedge_blend", "hedge_blend")
    cut_s1, cut_s2, cut_s3, cut_m = eval_combo("cutoff", "cutoff", "cutoff")
    _, _, _, cut_strict_m = eval_combo("cutoff:strict", "cutoff:strict", "cutoff:strict")
    _, _, _, cut_loose_m = eval_combo("cutoff:loose", "cutoff:loose", "cutoff:loose")

    verif = compute_verification_checks(world)

    members = {}
    for m in MEMBER_LINES:
        members[m] = {
            "lines": list(MEMBER_LINES[m]),
            "truth": truth_m[m],
            "golden": golden_m[m],
            "family": [pf[m] for pf in paired_fams],
            "routes": {"direct": dir_m[m], "rigorous": rig_m[m]},
        }

    # Strictly block-diagonal agency-level graded figures (3 criteria per step at 8.33 pts each; ZERO coded units!)
    figures = [
        # Step 1 (MWh retail calendarization across rate classes)
        {
            "id": "S1_RES_HEAT_BND", "step": "step1", "sentence": "S1_a", "weight": 1.0,
            "golden": s1_gold["res_heat_bnd_mwh"],
            "family": [v["res_heat_bnd_mwh"] for v in s1_fam],
            "lattice": {k: lat_s1[k]["res_heat_bnd_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s1["res_heat_bnd_mwh"], "generous": gen_s1["res_heat_bnd_mwh"],
                       "calibrated": cal_s1["res_heat_bnd_mwh"], "hedge": hdg_s1["res_heat_bnd_mwh"],
                       "cutoff": cut_s1["res_heat_bnd_mwh"]},
        },
        {
            "id": "S1_IND_SHIFT_BND", "step": "step1", "sentence": "S1_b", "weight": 1.0,
            "golden": s1_gold["ind_shift_bnd_mwh"],
            "family": [v["ind_shift_bnd_mwh"] for v in s1_fam],
            "lattice": {k: lat_s1[k]["ind_shift_bnd_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s1["ind_shift_bnd_mwh"], "generous": gen_s1["ind_shift_bnd_mwh"],
                       "calibrated": cal_s1["ind_shift_bnd_mwh"], "hedge": hdg_s1["ind_shift_bnd_mwh"],
                       "cutoff": cut_s1["ind_shift_bnd_mwh"]},
        },
        {
            "id": "S1_TOTAL_BND", "step": "step1", "sentence": "S1_c", "weight": 1.0,
            "golden": s1_gold["total_bnd_mwh"],
            "family": [v["total_bnd_mwh"] for v in s1_fam],
            "lattice": {k: lat_s1[k]["total_bnd_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s1["total_bnd_mwh"], "generous": gen_s1["total_bnd_mwh"],
                       "calibrated": cal_s1["total_bnd_mwh"], "hedge": hdg_s1["total_bnd_mwh"],
                       "cutoff": cut_s1["total_bnd_mwh"]},
        },
        # Step 2 (Cause 46182 DER exports, NEM bank redemption, and USD tariff settlement liability)
        {
            "id": "S2_EDG_EXPORT_MWH", "step": "step2", "sentence": "S2_a", "weight": 1.0,
            "golden": s2_gold["edg_export_mwh"],
            "family": [v["edg_export_mwh"] for v in s2_fam],
            "lattice": {k: lat_s2[k]["edg_export_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s2["edg_export_mwh"], "generous": gen_s2["edg_export_mwh"],
                       "calibrated": cal_s2["edg_export_mwh"], "hedge": hdg_s2["edg_export_mwh"],
                       "cutoff": cut_s2["edg_export_mwh"]},
        },
        {
            "id": "S2_NEM_BANK_ADJ_MWH", "step": "step2", "sentence": "S2_b", "weight": 1.0,
            "golden": s2_gold["nem_bank_adj_mwh"],
            "family": [v["nem_bank_adj_mwh"] for v in s2_fam],
            "lattice": {k: lat_s2[k]["nem_bank_adj_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s2["nem_bank_adj_mwh"], "generous": gen_s2["nem_bank_adj_mwh"],
                       "calibrated": cal_s2["nem_bank_adj_mwh"], "hedge": hdg_s2["nem_bank_adj_mwh"],
                       "cutoff": cut_s2["nem_bank_adj_mwh"]},
        },
        {
            "id": "S2_DER_SETTLEMENT_USD", "step": "step2", "sentence": "S2_c", "weight": 1.0,
            "golden": s2_gold["settlement_usd"] / 1e6,
            "family": [v["settlement_usd"] / 1e6 for v in s2_fam],
            "lattice": {k: lat_s2[k]["settlement_usd"] / 1e6 for k in lattice},
            "routes": {"rigorous": rig_s2["settlement_usd"] / 1e6, "generous": gen_s2["settlement_usd"] / 1e6,
                       "calibrated": cal_s2["settlement_usd"] / 1e6, "hedge": hdg_s2["settlement_usd"] / 1e6,
                       "cutoff": cut_s2["settlement_usd"] / 1e6},
        },
        # Step 3 (7-bus 69 kV AC Newton-Raphson total physical loss & FERC incremental co-op wheeling loss/cost)
        {
            "id": "S3_TOTAL_69KV_LOSS_MWH", "step": "step3", "sentence": "S3_a", "weight": 1.0,
            "golden": s3_gold["total_69kv_loss_mwh"],
            "family": [v["total_69kv_loss_mwh"] for v in s3_fam],
            "lattice": {k: lat_s3[k]["total_69kv_loss_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s3["total_69kv_loss_mwh"], "generous": gen_s3["total_69kv_loss_mwh"],
                       "calibrated": cal_s3["total_69kv_loss_mwh"], "hedge": hdg_s3["total_69kv_loss_mwh"],
                       "cutoff": cut_s3["total_69kv_loss_mwh"]},
        },
        {
            "id": "S3_COOP_INC_LOSS_MWH", "step": "step3", "sentence": "S3_b", "weight": 1.0,
            "golden": s3_gold["inc_coop_loss_mwh"],
            "family": [v["inc_coop_loss_mwh"] for v in s3_fam],
            "lattice": {k: lat_s3[k]["inc_coop_loss_mwh"] for k in lattice},
            "routes": {"rigorous": rig_s3["inc_coop_loss_mwh"], "generous": gen_s3["inc_coop_loss_mwh"],
                       "calibrated": cal_s3["inc_coop_loss_mwh"], "hedge": hdg_s3["inc_coop_loss_mwh"],
                       "cutoff": cut_s3["inc_coop_loss_mwh"]},
        },
        {
            "id": "S3_COOP_INC_COST_USD", "step": "step3", "sentence": "S3_c", "weight": 1.0,
            "golden": s3_gold["inc_coop_cost_usd"] / 1e6,
            "family": [v["inc_coop_cost_usd"] / 1e6 for v in s3_fam],
            "lattice": {k: lat_s3[k]["inc_coop_cost_usd"] / 1e6 for k in lattice},
            "routes": {"rigorous": rig_s3["inc_coop_cost_usd"] / 1e6, "generous": gen_s3["inc_coop_cost_usd"] / 1e6,
                       "calibrated": cal_s3["inc_coop_cost_usd"] / 1e6, "hedge": hdg_s3["inc_coop_cost_usd"] / 1e6,
                       "cutoff": cut_s3["inc_coop_cost_usd"] / 1e6},
        },
    ]

    spec = {
        "task": "ag_task13",
        "rubric": "v6",
        "profile": "each",
        "members": members,
        "steps": {
            "step1": {
                "title": "Calendarizing 67 staggered CIS retail billing routes to H2 2027 via rate-class AMI daily load profiles",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "step2": {
                "title": "Applying IURC Cause 46182 DER grandfathering forfeiture, PURPA QF exclusion, DR/PF unbundling, node-month 1.25*LMP EDG export inversion, and Legacy NEM credit-bank accounting",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "step3": {
                "title": "Modeling hourly 7-bus, 9-branch 69 kV AC Newton-Raphson subtransmission losses across co-flow co-op wheeling, counter-flow wind wheeling, reactive power, voltage sag, and maintenance outages",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "PCA_Tracker_Rate",
                "said_out_loud": "Staggered 60/45/36-day CIS billing routes straddling the winter boundary must be calendarized using rate-class daily AMI load profiles rather than uniform days or pooled utility load",
                "steps_left": 4,
                "precedents": ["L28", "N30"],
                "sides": {"over": over_s1},
                "one_fact_shortcut": {
                    "members": ofs1_m,
                    "figures": {
                        "S1_RES_HEAT_BND": ofs1_s1["res_heat_bnd_mwh"],
                        "S1_IND_SHIFT_BND": ofs1_s1["ind_shift_bnd_mwh"],
                        "S1_TOTAL_BND": ofs1_s1["total_bnd_mwh"],
                    },
                },
            },
            "S2": {
                "axis": "what",
                "opens": "DER_Cost_Shift_Ratio",
                "said_out_loud": "WBMPA's 318 DER accounts must be reclassified for Cause 46182 grandfathering forfeiture, PURPA QF excluded, DR/PF credits unbundled before 1.25*LMP inversion, and Legacy NEM rollover banks reconciled",
                "steps_left": 4,
                "precedents": ["L11", "N24"],
                "sides": {"over": over_s2},
                "one_fact_shortcut": {
                    "members": ofs2_m,
                    "figures": {
                        "S2_EDG_EXPORT_MWH": ofs2_s2["edg_export_mwh"],
                        "S2_NEM_BANK_ADJ_MWH": ofs2_s2["nem_bank_adj_mwh"],
                        "S2_DER_SETTLEMENT_USD": ofs2_s2["settlement_usd"] / 1e6,
                    },
                },
            },
            "S3": {
                "axis": "unit",
                "opens": "Coop_Wheeling_Loss_Surcharge",
                "said_out_loud": "Physical 69 kV losses and FERC incremental Wildcat Creek co-op wheeling losses must be solved hourly via 7-bus AC Newton-Raphson across signed wheeling, reactive power, bus voltage sag, and autumn outages",
                "steps_left": 4,
                "precedents": ["L01", "L08"],
                "sides": {"over": over_s3},
                "one_fact_shortcut": {
                    "members": ofs3_m,
                    "figures": {
                        "S3_TOTAL_69KV_LOSS_MWH": ofs3_s3["total_69kv_loss_mwh"],
                        "S3_COOP_INC_LOSS_MWH": ofs3_s3["inc_coop_loss_mwh"],
                        "S3_COOP_INC_COST_USD": ofs3_s3["inc_coop_cost_usd"] / 1e6,
                    },
                },
            },
        },
        "lattice": lattice,
        "figures": figures,
        "falsification": {
            "check": "Two SCADA 69 kV thermal-alarm tie monitors (Lafayette-Delphi & Wea-Wildcat, 2 of 9 branches; never observes total or incremental losses)",
            "observes_target": False,
            "truth": 0.0,
            "golden": verif["scada_monitor_mae_pct"]["golden"],
            "rivals": {
                "direct_handbook": verif["scada_monitor_mae_pct"]["direct"],
                "rigorous_contract_path": verif["scada_monitor_mae_pct"]["rigorous"],
                "dc_static_loop": verif["scada_monitor_mae_pct"]["dc_static"],
            },
        },
        "run_routes": {
            "generous": gen_m,
            "calibrated": cal_m,
            "hedge": hdg_m,
            "cutoff": cut_m,
            "cutoff:strict": cut_strict_m,
            "cutoff:loose": cut_loose_m,
        },
    }

    summary = {
        "seed": seed,
        "cart_flips": cart_flips,
        "min_margins": min_margins,
        "verif": verif,
        "golden_m": golden_m,
        "truth_m": truth_m,
        "golden_bands": g_bands,
        "s1_gold": s1_gold,
        "s2_gold": s2_gold,
        "s3_gold": s3_gold,
        "vmin_pu": world["vmin_pu"],
        "vmax_pu": world["vmax_pu"],
        "net_native_supply_mwh": world["net_native_supply_mwh"],
        "cert_12kv_loss_mwh": world["cert_12kv_loss_mwh"],
        "net_wholesale_cost_usd": world["net_wholesale_cost_usd"],
        "coop_wheeling_mwh": world["coop_wheeling_mwh"],
    }
    if verbose:
        print("=== WBMPA Single-Agency 7-Bus Unified Diagnostics (seed %d) ===" % seed)
        print("2,197-variant Cartesian flips: %d | V_bus=[%.3f, %.3f] pu | Routes=%d | DER=%d (tel=%d)" % (
            cart_flips, world["vmin_pu"], world["vmax_pu"], N_BILLING_ROUTES, N_DER_ACCOUNTS, N_DER_TELEMETRY_SITES))
        print("Physical checks: SCADA tie-monitor MAE=%.2f%% (rivals %.1f%%/%.1f%%/%.1f%%) | 41-site DER EDG err=%.2f%% (rivals %.1f%%/%.1f%%) | Nov interior billing err=%.2f%% (uniform %.2f%%, pooled %.2f%%)" % (
            verif["scada_monitor_mae_pct"]["golden"], verif["scada_monitor_mae_pct"]["direct"],
            verif["scada_monitor_mae_pct"]["rigorous"], verif["scada_monitor_mae_pct"]["dc_static"],
            verif["der_41site_edg_err_pct"]["golden"], verif["der_41site_edg_err_pct"]["hurried"],
            verif["der_41site_edg_err_pct"]["rigorous"],
            verif["billing_nov_interior_err_pct"]["golden"], verif["billing_nov_interior_err_pct"]["uniform"],
            verif["billing_nov_interior_err_pct"]["pooled"],
        ))
        print("Agency totals: NetNativeSupply=%.1f MWh | Cert12kV=%.1f MWh | RetailH2=%.1f MWh ($%.2fM) | CoopWheel=%.1f MWh | WholesaleCost=$%.2fM" % (
            world["net_native_supply_mwh"], world["cert_12kv_loss_mwh"], s1_gold["total_retail_mwh"],
            s1_gold["total_retail_rev_usd"] / 1e6, world["coop_wheeling_mwh"], world["net_wholesale_cost_usd"] / 1e6))
        print("Golden statutory gates: PCA=$%.2f/MWh ([-1.00, 1.00]) | DER_Shift=%.2f%% (>=2.25) | WheelSurch=$%.2f/MWh (>=2.35) | UFE=%.2f%% ([1.00, 3.00])" % (
            golden_m["PCA_Tracker_Rate"], golden_m["DER_Cost_Shift_Ratio"],
            golden_m["Coop_Wheeling_Loss_Surcharge"], golden_m["Agency_Native_UFE_Rate"]))
        print("Min line margins across 2,197 variants: " + ", ".join("%s=%.3f" % kv for kv in min_margins.items()))
        for label, d in (("S1 lost", lattice["S1"]), ("S2 lost", lattice["S2"]), ("S3 lost", lattice["S3"]),
                         ("Reflex", lattice["S1+S2+S3"]), ("OFS1", ofs1_m), ("OFS2", ofs2_m), ("OFS3", ofs3_m)):
            print("  %-8s: PCA=$%+.2f | DER=%.2f%% | Surch=$%.2f | UFE=%.2f%%" % (
                label, d["PCA_Tracker_Rate"], d["DER_Cost_Shift_Ratio"],
                d["Coop_Wheeling_Loss_Surcharge"], d["Agency_Native_UFE_Rate"]))
        print()
    return spec, summary


def main():
    if "--seeds" in sys.argv:
        ok = True
        for sd in range(DEFAULT_SEED, DEFAULT_SEED + 5):
            spec, sm = build_spec(sd, verbose=False)
            rows, level = corelib.check(spec)
            fails = [r for r in rows if r[1] == "FAIL"]
            print("seed %d: level=%d fails=%d cart_flips=%d V=[%.3f,%.3f] call=%s" % (
                sd, level, len(fails), sm["cart_flips"], sm["vmin_pu"], sm["vmax_pu"],
                tuple(sm["golden_bands"][m] for m in sorted(MEMBER_LINES)),
            ))
            for f in fails:
                print("   FAIL %-38s %s" % (f[0], f[2]))
            ok &= (level == 5 and sm["cart_flips"] == 0)
        sys.exit(0 if ok else 1)

    spec, _ = build_spec(DEFAULT_SEED, verbose=("--quiet" not in sys.argv))
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
