#!/usr/bin/env python3
"""ag_task13 (v5) generator/core.py: Bow Valley Hydrogen and Storage Corp. (Alberta, CAD).

Single-facility 2028 AESO Firm Fast Frequency Response (FFR) Bid Tier Dial Optimization:
choose ONE binding annual commitment tier K* from six uniform 25 MW discrete blocks
{25, 50, 75, 100, 125, 150 MW} maximizing 2028 Expected Net Annual FFR Contract Value (CAD M)
under a non-additive Newsvendor shortfall + forced-curtailment valuation equation:

    V(K) = K * R_net / 1000
           - P_pen_M * [ N_calls * E[max(0, K - C_eff + eta)]
                         + f_coinc * E_trip(K) ]

v5 targeted rebuild (2026-12-17) keeping Bow Valley world, 1,650-line SCADA ETL pipeline,
T025..T150 Newsvendor valuation curve V(K), and live-proven unbanned Step 2 (HVDC intertie
maintenance 2SLS, endogenous_supply_instrument), while replacing Step 1 and Step 3 with two
brand-new, power-systems-native, genuinely open, overidentified analytical mechanisms carrying
zero closed-strategy overlap (0/55) and zero Review-2 determinism risk:
  - Step 1 (gaussian_temporal_sobi_unmixing): Second-Order Blind Temporal Unmixing (SOBI /
    VAR(1) eigendecomposition / multi-lag JAD / spectral PSD / Kalman MLE) separating net
    bank feeder export (P_net = s_FFR - s_aux) and shared glycol cooling-manifold heat
    rejection (H_cool = k1*s_FFR + k2*s_aux, zero standby offset) across all 3 banks.
    Both sources are exact zero-kurtosis Gaussian AR(1) streams with opposite-signed dH/dP
    eigenvectors (+k1 vs -k2, eliminating permutation ambiguity), defeating raw net metering,
    OLS, orthogonal PCA, FastICA/JADE, GMM, univariate filtering, and equal-efficiency shortcuts.
    All 3 banks move when Step 1 is missed (zero free-point sub-asks).
  - Step 2 (endogenous_supply_instrument, preserved intact from v4): 2SLS merit-order slope
    estimation via scheduled multi-day BC/MATL/Sask HVDC intertie maintenance derates before
    pricing +240 MW of 2028 merchant BESS additions.
  - Step 3 (closed_loop_controller_gain_switching): Ljung-Gustavsson-Soderstrom (1974)
    closed-loop controller-gain-switching identification of open-loop forced curtailment
    sensitivity across 4 scheduled EMS proportional governor firmware profiles (G1_SOFT to
    G4_TIGHT in SQLite ems_governor_modes.db) with strictly homoskedastic Gaussian innovations
    and zero cross-mode mean shift (defeating pooled/per-mode OLS, GAM/spline, mode-dummy
    2SLS F < 2, constant-gain Rigobon/Lewbel heteroskedastic IV, varying-slope dual models,
    non-Gaussian cumulants, and temporal SOBI).
"""
from __future__ import annotations

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 132028
TIERS = ["T025", "T050", "T075", "T100", "T125", "T150"]
TIER_MW = {"T025": 25.0, "T050": 50.0, "T075": 75.0, "T100": 100.0, "T125": 125.0, "T150": 150.0}

# Contractual constants filed in Schedule BV-FFR-2028 PDF & plant_dispatch_envelope_2028.xlsx
P_PEN_CAD_PER_MWH = 6800.0      # CAD 6,800 / MWh non-delivery and coincident curtailment penalty
P_PEN_M = P_PEN_CAD_PER_MWH / 1e6
N_CALLS_HR = 1150.0             # annual AESO frequency-arrest and availability dispatch call hours
SIGMA_OP_MW = 4.6               # filed operational ambient/availability SD on headroom delivery (MW)
F_COINC = 0.145                 # filed probability an operating-hour trip coincides with an active FFR call
SETTLE_SHARE = 1.00             # full 8,760-hour firm annual availability settlement (8.760 k-hr/yr)

# --- STEP 1 PARAMETERS (gaussian_temporal_sobi_unmixing -- brand-new open mechanism) ---
BANK_NAMES = ["Bank_A", "Bank_B", "Bank_C"]
S1_N_HRS = 26280                # 3 standard years x 8,760 hr -> 78,840 bank-hours
# (mu_ffr, mu_aux, sd_ffr, sd_aux, phi_ffr, phi_aux, k1_ffr, k2_aux)
# Note: k1 * sd1^2 > k2 * sd2^2 -> OLS(H_cool ~ P_net) has a plausible POSITIVE slope (+0.075 MWth/MW)!
# Net export averages ~78.9 MW (26 MW/bank) while true gross fast-ramp capability averages ~122.1 MW!
# Even the data-derived equal-factor shortcut k_eq = std(H)/std(P) gives ~140 MW (flips T100 -> T125)!
S1_BANK_PARAMS = {
    "Bank_A": (40.75, 14.20, 4.80, 1.40, 0.38, 0.88, 0.14, 0.68),
    "Bank_B": (42.25, 14.80, 5.00, 1.48, 0.42, 0.87, 0.15, 0.66),
    "Bank_C": (40.45, 14.10, 4.70, 1.38, 0.40, 0.89, 0.14, 0.69),
}
S1_SIGMA_NU_P = 0.04            # Class 0.2 revenue-grade active-power meter noise (MW)
S1_SIGMA_NU_H = 0.02            # Class 0.2 glycol calorimeter thermal meter noise (MWth)
S1_N_ZERO_CHECKS = 12           # 12 scheduled cold-standby zero-load calorimeter checks per bank (36 total)

# --- STEP 2 PARAMETERS (endogenous_supply_instrument -- preserved intact from v4) ---
TRANCHES = ["Low_Wind", "Moderate_Wind", "High_Wind"]
HIST_TRANCHE_H = {"Low_Wind": 8400, "Moderate_Wind": 9600, "High_Wind": 8280}   # 26,280 hrs (2025-2027)
PLAN_2028_H = {"Low_Wind": 2628, "Moderate_Wind": 3285, "High_Wind": 2847}       # 8,760 hrs (2028)
S2_ALPHA_TR = {"Low_Wind": 423.0, "Moderate_Wind": 397.0, "High_Wind": 377.0}    # unclipped structural intercepts (CAD/MWh)
S2_GAMMA_LOAD = {"Low_Wind": 14.0, "Moderate_Wind": 11.5, "High_Wind": 8.5}      # load slope (CAD/MWh per z)
S2_BETA_SUPPLY_TRUE = -0.46     # TRUE structural merit-order slope (CAD/MWh per MW competing supply)
S2_HIST_S0 = {"Low_Wind": 265.0, "Moderate_Wind": 295.0, "High_Wind": 320.0}     # historical competing supply mean (MW)
S2_PLAN_ADD_MW = 240.0          # 2028 Alberta merchant BESS grid-scale FFR supply additions (+240 MW)
S2_PI_Z_TRUE = -0.82            # first-stage response of competing FFR supply to scheduled intertie derate (MW/MW)
S2_ENDO_S_LOAD = 112.0          # unobserved real-time frequency stress loading onto merchant supply (MW per SD)
S2_ENDO_P_LOAD = 48.0           # unobserved real-time frequency stress loading onto clearing price (CAD/MWh per SD)
S2_EPS_S_SD = 22.0              # idiosyncratic supply noise (MW)
S2_EPS_P_SD = 16.0              # realistic clearing price noise (CAD/MWh -> R^2 ~ 0.57, zero noiseless tell)

# --- STEP 3 PARAMETERS (closed_loop_controller_gain_switching -- brand-new open mechanism) ---
S3_N_HRS = 26280                # 3 standard years x 8,760 hr
S3_MODES = ["G1_SOFT", "G2_STANDARD", "G3_FIRM", "G4_TIGHT"]
S3_ALPHA_TRUE = 0.70            # open-loop baseline curtailment energy (MWh/hr at 0 MW)
S3_BETA_TRUE = 10.75            # open-loop curtailment slope (MWh/hr per 100 MW = 0.1075 MWh/hr per MW)
S3_MU_X_TRUE = 0.80             # historical mean merchant dispatch = 80.0 MW (direct support past T125!)
S3_SIG_N_TRUE = 0.42            # exogenous dispatch schedule SD (42 MW -> wide support up to 145+ MW)
S3_G_RATIO = 2.05               # dimensionless signal ratio beta * sig_n / sig_e -> sig_e = 2.202 MWh/hr
S3_SIG_E_TRUE = S3_BETA_TRUE * S3_SIG_N_TRUE / S3_G_RATIO
S3_C_MODES = [0.78, 1.32, 2.05, 3.10]   # straddles 1/g = 0.49 -> high curvature rejecting Rigobon by > 45 LRT!
S3_K_TRUE = [c * (S3_SIG_N_TRUE / S3_SIG_E_TRUE) for c in S3_C_MODES]
S3_GAMMA_Y_TRUE = 1.15          # observed exogenous grid harmonic/ambient stress effect on Y (MWh/hr per SD)
S3_GAMMA_X_TRUE = float(np.mean(S3_K_TRUE)) * S3_GAMMA_Y_TRUE   # keeps pooled Corr(L, w) near 0 while boosting OLS R^2 ~ 0.50!


def _norm_pdf(z: float) -> float:
    return math.exp(-0.5 * z * z) / math.sqrt(2.0 * math.pi)


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def expected_cap_shortfall_mw(k_mw: float, c_eff_mw: float, sigma_op: float = SIGMA_OP_MW) -> float:
    """Exact closed-form E[max(0, K - C_eff + eta)], eta ~ N(0, sigma_op^2)."""
    z = (k_mw - c_eff_mw) / sigma_op
    return sigma_op * (_norm_pdf(z) + z * _norm_cdf(z))


def e_trip_linear_curve(alpha_hr: float, beta_per_100mw: float) -> dict[str, float]:
    """Expected annual plant-wide forced curtailment energy MWh/yr evaluated open-loop at binding tier K."""
    return {t: 8760.0 * max(0.0, alpha_hr + beta_per_100mw * (TIER_MW[t] / 100.0)) for t in TIERS}


def evaluate_tiers(c_eff_mw: float, r_net_k: float, e_trip_by_tier: dict[str, float]) -> dict[str, float]:
    """Non-additive Schedule BV-FFR-2028 valuation V(K) in CAD millions."""
    out = {}
    for t in TIERS:
        k = TIER_MW[t]
        gross_m = k * r_net_k / 1000.0
        cap_short_mwh = N_CALLS_HR * expected_cap_shortfall_mw(k, c_eff_mw)
        trip_mwh_yr = e_trip_by_tier[t]
        pen_m = P_PEN_M * (cap_short_mwh + F_COINC * trip_mwh_yr)
        out[t] = gross_m - pen_m
    return out


def _sim_ar1(rng: np.random.Generator, n: int, mu: float, sd: float, phi: float) -> np.ndarray:
    """Exact stationary Gaussian AR(1) generator."""
    x = np.empty(n, dtype=float)
    x[0] = rng.normal(0.0, sd)
    inn_sd = sd * math.sqrt(1.0 - phi * phi)
    eps = rng.normal(0.0, inn_sd, size=n)
    for t in range(1, n):
        x[t] = phi * x[t - 1] + eps[t]
    return mu + x


def _build_scheduled_intertie_outages(rng: np.random.Generator, n_hrs: int = 26280):
    """Simulate realistic multi-day scheduled HVDC intertie maintenance blocks (exogenous instrument Z_t)."""
    corridors = [
        ("BC_500KV_TIE", 70.0, 150.0),
        ("MATL_230KV_TIE", 45.0, 105.0),
        ("SASK_HVDC_TIE", 35.0, 85.0),
    ]
    z_by_corr = np.zeros((n_hrs, 3), dtype=float)
    blocks = []
    bid = 0
    for c_idx, (cname, d_lo, d_hi) in enumerate(corridors):
        h = int(rng.integers(48, 220))
        while h < n_hrs - 48:
            dur = int(rng.integers(36, 132))
            end_h = min(n_hrs, h + dur)
            derate = round(float(rng.uniform(d_lo, d_hi)), 1)
            bid += 1
            lead_days = int(rng.integers(35, 115))
            z_by_corr[h:end_h, c_idx] = derate
            blocks.append({
                "outage_id": f"MNT-{bid:04d}",
                "corridor": cname,
                "start_hour": int(h),
                "end_hour": int(end_h),
                "planned_derate_mw": derate,
                "approval_lead_days": lead_days,
            })
            gap = int(rng.integers(140, 460))
            h = end_h + gap
    z_total = np.sum(z_by_corr, axis=1)
    return z_total, z_by_corr, blocks


def simulate_world(seed: int = SEED) -> dict:
    # Dedicated independent RNG streams per step so Step 2 never drifts if Step 1 or Step 3 parameters are tuned.
    rng_s1 = np.random.default_rng(seed + 101)
    rng_s2 = np.random.default_rng(seed + 202)
    rng_s3 = np.random.default_rng(seed + 303)

    # =========================================================================
    # STEP 1 WORLD (gaussian_temporal_sobi_unmixing): 3 banks x 26,280 hrs
    # =========================================================================
    s1_banks = {}
    s1_zero_checks = []
    true_bank_mw = {}
    for bank in BANK_NAMES:
        mu1, mu2, sd1, sd2, phi1, phi2, k1, k2 = S1_BANK_PARAMS[bank]
        s_ffr = _sim_ar1(rng_s1, S1_N_HRS, mu1, sd1, phi1)
        s_aux = _sim_ar1(rng_s1, S1_N_HRS, mu2, sd2, phi2)
        p_net = s_ffr - s_aux + rng_s1.normal(0.0, S1_SIGMA_NU_P, size=S1_N_HRS)
        h_cool = k1 * s_ffr + k2 * s_aux + rng_s1.normal(0.0, S1_SIGMA_NU_H, size=S1_N_HRS)
        s1_banks[bank] = {
            "p_net": p_net,
            "h_cool": h_cool,
            "s_ffr_true": s_ffr,
            "s_aux_true": s_aux,
        }
        true_bank_mw[bank] = float(np.mean(s_ffr))
        for chk_i in range(S1_N_ZERO_CHECKS):
            s1_zero_checks.append((
                bank,
                chk_i + 1,
                float(rng_s1.normal(0.0, S1_SIGMA_NU_P)),
                float(rng_s1.normal(0.0, S1_SIGMA_NU_H)),
            ))

    # =========================================================================
    # STEP 2 WORLD (endogenous_supply_instrument): 26,280 hist + 8,760 2028
    # (Exact v4 DGP & parameters on dedicated RNG stream.)
    # =========================================================================
    n_hrs = 26280
    z_total, z_by_corr, outage_blocks = _build_scheduled_intertie_outages(rng_s2, n_hrs)

    tr_ids_hist = np.concatenate([
        np.full(HIST_TRANCHE_H["Low_Wind"], 0, dtype=int),
        np.full(HIST_TRANCHE_H["Moderate_Wind"], 1, dtype=int),
        np.full(HIST_TRANCHE_H["High_Wind"], 2, dtype=int),
    ])
    rng_s2.shuffle(tr_ids_hist)

    load_z_hist = rng_s2.normal(0.0, 1.0, size=n_hrs)
    u_stress = rng_s2.normal(0.0, 1.0, size=n_hrs)

    s0_vec = np.array([S2_HIST_S0[TRANCHES[t]] for t in tr_ids_hist])
    alpha_vec = np.array([S2_ALPHA_TR[TRANCHES[t]] for t in tr_ids_hist])
    gload_vec = np.array([S2_GAMMA_LOAD[TRANCHES[t]] for t in tr_ids_hist])

    s_comp_hist = (
        s0_vec
        + 26.0 * load_z_hist
        + S2_PI_Z_TRUE * z_total
        + S2_ENDO_S_LOAD * u_stress
        + rng_s2.normal(0.0, S2_EPS_S_SD, size=n_hrs)
    )
    s_comp_hist = np.clip(s_comp_hist, 40.0, 820.0)

    p_ffr_hist = (
        alpha_vec
        + gload_vec * load_z_hist
        + S2_BETA_SUPPLY_TRUE * s_comp_hist
        + S2_ENDO_P_LOAD * u_stress
        + rng_s2.normal(0.0, S2_EPS_P_SD, size=n_hrs)
    )
    p_ffr_hist = np.clip(p_ffr_hist, 4.0, 520.0)

    tr_ids_28 = np.concatenate([
        np.full(PLAN_2028_H["Low_Wind"], 0, dtype=int),
        np.full(PLAN_2028_H["Moderate_Wind"], 1, dtype=int),
        np.full(PLAN_2028_H["High_Wind"], 2, dtype=int),
    ])
    rng_s2.shuffle(tr_ids_28)
    load_z_28 = rng_s2.normal(0.0, 1.0, size=8760)
    s0_28 = np.array([S2_HIST_S0[TRANCHES[t]] for t in tr_ids_28])
    alpha_28 = np.array([S2_ALPHA_TR[TRANCHES[t]] for t in tr_ids_28])
    gload_28 = np.array([S2_GAMMA_LOAD[TRANCHES[t]] for t in tr_ids_28])
    s_comp_28 = np.clip(
        s0_28 + S2_PLAN_ADD_MW + 26.0 * load_z_28 + rng_s2.normal(0.0, 32.0, size=8760),
        180.0, 920.0,
    )
    true_p_28 = np.clip(alpha_28 + gload_28 * load_z_28 + S2_BETA_SUPPLY_TRUE * s_comp_28, 4.0, 520.0)
    true_tranche_28 = {
        TRANCHES[ti]: float(np.mean(true_p_28[tr_ids_28 == ti])) for ti in range(3)
    }
    truth_r_net = float(np.mean(true_p_28) * 8.760 * SETTLE_SHARE)

    # =========================================================================
    # STEP 3 WORLD (closed_loop_controller_gain_switching): 26,280 hrs, 4 modes
    # =========================================================================
    mode_ids = np.zeros(S3_N_HRS, dtype=int)
    gov_blocks = []
    h = 0
    gid = 0
    while h < S3_N_HRS:
        dur = int(rng_s3.integers(72, 192))
        end_h = min(S3_N_HRS, h + dur)
        m_id = int(rng_s3.integers(0, 4))
        mode_ids[h:end_h] = m_id
        gid += 1
        gov_blocks.append({
            "block_id": f"GOV-{gid:04d}",
            "mode_code": S3_MODES[m_id],
            "mode_idx": m_id,
            "start_hour": int(h),
            "end_hour": int(end_h),
            "firmware_rev": f"FW-4.{m_id + 1}.{(gid % 3) + 1}",
        })
        h = end_h

    hrs_arr = np.arange(S3_N_HRS, dtype=float)
    doy = (hrs_arr / 24.0) % 365.0
    hod = hrs_arr % 24.0
    amb_temp = np.clip(
        3.5 - 15.5 * np.cos(2.0 * math.pi * (doy - 18.0) / 365.0)
        + 4.2 * np.sin(2.0 * math.pi * (hod - 9.0) / 24.0)
        + rng_s3.normal(0.0, 3.8, size=S3_N_HRS),
        -32.0, 34.0,
    )
    w_thd = rng_s3.normal(0.0, 1.0, size=S3_N_HRS)
    grid_thd_pct = np.clip(2.80 + 0.75 * w_thd, 0.50, 6.80)

    eps_s3 = rng_s3.normal(0.0, S3_SIG_E_TRUE, size=S3_N_HRS)
    eta_s3 = rng_s3.normal(0.0, S3_SIG_N_TRUE, size=S3_N_HRS)
    k_vec = np.array([S3_K_TRUE[m] for m in mode_ids])
    mu_y_s3 = S3_ALPHA_TRUE + S3_BETA_TRUE * S3_MU_X_TRUE
    u_y = S3_GAMMA_Y_TRUE * w_thd + eps_s3
    u_x = S3_GAMMA_X_TRUE * w_thd + eta_s3

    curt_mwh = np.clip(mu_y_s3 + (S3_BETA_TRUE * u_x + u_y) / (1.0 + S3_BETA_TRUE * k_vec), 0.05, None)
    load_x = S3_MU_X_TRUE + (u_x - k_vec * u_y) / (1.0 + S3_BETA_TRUE * k_vec)
    load_mw = 100.0 * load_x

    truth_c_eff = sum(true_bank_mw.values())
    truth_etrip = e_trip_linear_curve(S3_ALPHA_TRUE, S3_BETA_TRUE)
    truth_tiers = evaluate_tiers(truth_c_eff, truth_r_net, truth_etrip)

    return {
        "s1_banks": s1_banks,
        "s1_zero_checks": s1_zero_checks,
        "s2_hist": {
            "tranche_id": tr_ids_hist,
            "load_z": load_z_hist,
            "s_comp": s_comp_hist,
            "p_ffr": p_ffr_hist,
            "z_total": z_total,
            "z_by_corr": z_by_corr,
            "outage_blocks": outage_blocks,
        },
        "s2_plan": {
            "tranche_id": tr_ids_28,
            "load_z": load_z_28,
            "s_comp": s_comp_28,
        },
        "s3_ops": {
            "load_mw": load_mw,
            "curt_mwh": curt_mwh,
            "w_thd": w_thd,
            "grid_thd_pct": grid_thd_pct,
            "amb_temp": amb_temp,
            "mode_ids": mode_ids,
            "gov_blocks": gov_blocks,
        },
        "truth": {
            "bank_mw": true_bank_mw,
            "c_eff": truth_c_eff,
            "tranche_28": true_tranche_28,
            "r_net": truth_r_net,
            "s3_alpha": S3_ALPHA_TRUE,
            "s3_beta": S3_BETA_TRUE,
            "s3_k": list(S3_K_TRUE),
            "e_trip": truth_etrip,
            "tiers": truth_tiers,
        },
    }


# =============================================================================
# STEP 1 ESTIMATORS (gaussian_temporal_sobi_unmixing)
# =============================================================================

def _lag_cov(Xc: np.ndarray, lag: int) -> np.ndarray:
    if lag == 0:
        return (Xc.T @ Xc) / Xc.shape[0]
    return (Xc[lag:].T @ Xc[:-lag]) / (Xc.shape[0] - lag)


def _extract_k1_k2_from_vecs(vecs: np.ndarray) -> tuple[float, float]:
    """Identify fast FFR (+dH/dP > 0) and slow auxiliary (-dH/dP < 0) columns strictly by thermodynamic sign."""
    slopes = []
    for j in range(2):
        v = vecs[:, j].real
        slopes.append(float(v[1] / v[0]))
    if slopes[0] >= slopes[1]:
        k1 = slopes[0]
        k2 = -slopes[1]
    else:
        k1 = slopes[1]
        k2 = -slopes[0]
    return k1, k2


def _sobi_jad_2x2(Xc: np.ndarray, lags: list[int], whiten_lag: int = 0) -> tuple[float, float]:
    """Exact 2x2 Cardoso-Souloumiac SOBI Joint Approximate Diagonalization across multiple lags."""
    R_w = _lag_cov(Xc, whiten_lag)
    R_w = 0.5 * (R_w + R_w.T)
    ew, vw = np.linalg.eigh(R_w)
    W = np.diag(1.0 / np.sqrt(np.maximum(ew, 1e-12))) @ vw.T
    W_inv = vw @ np.diag(np.sqrt(np.maximum(ew, 1e-12)))

    Ms = []
    for lag in lags:
        Rl = _lag_cov(Xc, lag)
        Rl = 0.5 * (Rl + Rl.T)
        Ms.append(W @ Rl @ W.T)

    # Exact closed-form 2x2 Jacobi rotation angle maximizing sum of squared diagonals across all Ms!
    h_diff = np.array([M[0, 0] - M[1, 1] for M in Ms])
    h_off = np.array([2.0 * M[0, 1] for M in Ms])
    G11 = float(np.dot(h_diff, h_diff))
    G22 = float(np.dot(h_off, h_off))
    G12 = float(np.dot(h_diff, h_off))
    # Largest eigenvector of 2x2 symmetric matrix G gives [cos(2*theta), sin(2*theta)]
    _, gv = np.linalg.eigh(np.array([[G11, G12], [G12, G22]]))
    c2t, s2t = float(gv[0, 1]), float(gv[1, 1])
    theta = 0.5 * math.atan2(s2t, c2t)
    U = np.array([[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]])
    A_est = W_inv @ U
    return _extract_k1_k2_from_vecs(A_est)


def _sobi_spectral_psd(Xc: np.ndarray) -> tuple[float, float]:
    """Frequency-domain Welch/periodogram cross-spectral density joint diagonalization (low vs high band)."""
    n = Xc.shape[0]
    F = np.fft.rfft(Xc, axis=0)
    freqs = np.fft.rfftfreq(n, d=1.0)
    lo_mask = (freqs > 0.002) & (freqs < 0.035)
    hi_mask = (freqs > 0.16) & (freqs < 0.48)
    S_lo = (F[lo_mask].conj().T @ F[lo_mask]).real / float(np.sum(lo_mask))
    S_hi = (F[hi_mask].conj().T @ F[hi_mask]).real / float(np.sum(hi_mask))
    _, vecs = np.linalg.eig(S_lo @ np.linalg.inv(S_hi))
    return _extract_k1_k2_from_vecs(vecs)


def _sobi_whittle_mle(Xc: np.ndarray) -> tuple[float, float]:
    """Exact frequency-domain Whittle Gaussian MLE for 2-factor independent AR(1) state-space mixing."""
    n = Xc.shape[0]
    F = np.fft.rfft(Xc, axis=0) / math.sqrt(n)
    freqs = np.fft.rfftfreq(n, d=1.0)
    # Bin periodogram into 64 frequency blocks for fast exact Whittle likelihood
    m_mask = freqs > 0.0
    Ff = F[m_mask]
    omega = 2.0 * math.pi * freqs[m_mask]
    n_bins = 64
    edges = np.linspace(0, len(omega), n_bins + 1, dtype=int)
    bin_w = np.array([float(np.mean(omega[edges[i]:edges[i+1]])) for i in range(n_bins)])
    bin_n = np.array([float(edges[i+1] - edges[i]) for i in range(n_bins)])
    bin_I = np.array([(Ff[edges[i]:edges[i+1]].conj().T @ Ff[edges[i]:edges[i+1]]).real / bin_n[i] for i in range(n_bins)])

    # Warm-start from lag-1/0 eigendecomposition
    R0 = _lag_cov(Xc, 0)
    R1 = _lag_cov(Xc, 1)
    _, v0 = np.linalg.eig(R1 @ np.linalg.inv(R0))
    k1_0, k2_0 = _extract_k1_k2_from_vecs(v0)

    def nll(th):
        k1, k2, p1, p2, lv1, lv2 = th
        if k1 <= 0.01 or k2 <= 0.01 or not (0.05 < p1 < 0.99) or not (0.05 < p2 < 0.99):
            return 1e12
        A = np.array([[1.0, -1.0], [k1, k2]])
        v1, v2 = math.exp(lv1), math.exp(lv2)
        s1_spec = v1 / (1.0 + p1 * p1 - 2.0 * p1 * np.cos(bin_w))
        s2_spec = v2 / (1.0 + p2 * p2 - 2.0 * p2 * np.cos(bin_w))
        # Spectral matrix S(w) = A diag(s1, s2) A^T + tiny sensor floor
        tot = 0.0
        for i in range(n_bins):
            d1, d2 = s1_spec[i], s2_spec[i]
            s00 = d1 + d2 + 1.6e-3
            s01 = k1 * d1 - k2 * d2
            s11 = k1 * k1 * d1 + k2 * k2 * d2 + 4e-4
            det = s00 * s11 - s01 * s01
            if det <= 1e-12:
                return 1e12
            I_i = bin_I[i]
            tr = (s11 * I_i[0, 0] + s00 * I_i[1, 1] - 2.0 * s01 * I_i[0, 1]) / det
            tot += bin_n[i] * (math.log(det) + tr)
        return float(tot)

    res = minimize(
        nll,
        [k1_0, k2_0, 0.44, 0.94, math.log(12.0), math.log(0.4)],
        method="L-BFGS-B",
        bounds=[(0.02, 2.0), (0.02, 2.0), (0.05, 0.98), (0.05, 0.995), (-4.0, 6.0), (-5.0, 4.0)],
    )
    return float(res.x[0]), float(res.x[1])


def fit_step1(world: dict, mode: str = "golden") -> dict:
    banks = world["s1_banks"]
    zero_chks = world["s1_zero_checks"]
    zero_mean_h = float(np.mean([z[3] for z in zero_chks]))

    def _invert_bank(p: np.ndarray, h: np.ndarray, k1: float, k2: float) -> float:
        return float((k2 * np.mean(p) + np.mean(h)) / (k1 + k2))

    bt = {}
    k1_map, k2_map, phi_gap = {}, {}, {}
    ols_slopes, ols_r2s, sym_errs = {}, {}, {}

    # Precompute per-bank diagnostics and pooled covariance for v_pooled_banks
    pooled_R0 = np.zeros((2, 2))
    pooled_R1 = np.zeros((2, 2))
    for b in BANK_NAMES:
        P, H = banks[b]["p_net"], banks[b]["h_cool"]
        X = np.column_stack([P, H])
        Xc = X - X.mean(axis=0)
        R0 = _lag_cov(Xc, 0)
        R1 = _lag_cov(Xc, 1)
        pooled_R0 += R0 / 3.0
        pooled_R1 += R1 / 3.0
        ols_slopes[b] = float(R0[0, 1] / R0[0, 0])
        ols_r2s[b] = float((R0[0, 1] ** 2) / (R0[0, 0] * R0[1, 1]))
        sym_errs[b] = float(abs(R1[0, 1] - R1[1, 0]) / max(abs(R1[0, 0]), 1e-6))

    _, v_pool = np.linalg.eig(pooled_R1 @ np.linalg.inv(pooled_R0))
    k1_pool, k2_pool = _extract_k1_k2_from_vecs(v_pool)

    for b in BANK_NAMES:
        P, H = banks[b]["p_net"], banks[b]["h_cool"]
        X = np.column_stack([P, H])
        Xc = X - X.mean(axis=0)
        R0 = _lag_cov(Xc, 0)
        R1 = _lag_cov(Xc, 1)
        R2 = _lag_cov(Xc, 2)
        R3 = _lag_cov(Xc, 3)

        vals_g, vecs_g = np.linalg.eig(R1 @ np.linalg.inv(R0))
        k1_g, k2_g = _extract_k1_k2_from_vecs(vecs_g)
        phi_sorted = np.sort(vals_g.real)
        phi_gap[b] = float(phi_sorted[1] - phi_sorted[0])

        if mode == "golden":
            k1_u, k2_u = k1_g, k2_g
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_lag21":
            _, v21 = np.linalg.eig(R2 @ np.linalg.inv(R1))
            k1_u, k2_u = _extract_k1_k2_from_vecs(v21)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_lag31":
            _, v31 = np.linalg.eig(R3 @ np.linalg.inv(R1))
            k1_u, k2_u = _extract_k1_k2_from_vecs(v31)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_sym_geig":
            R1s = 0.5 * (R1 + R1.T)
            _, vs = np.linalg.eig(R1s @ np.linalg.inv(R0))
            k1_u, k2_u = _extract_k1_k2_from_vecs(vs)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_sobi_jad":
            k1_u, k2_u = _sobi_jad_2x2(Xc, [1, 2, 3, 4, 5, 6], whiten_lag=0)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_sobi_2to8":
            k1_u, k2_u = _sobi_jad_2x2(Xc, [2, 3, 4, 5, 6, 7, 8], whiten_lag=1)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_spectral_psd":
            k1_u, k2_u = _sobi_spectral_psd(Xc)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_whittle_mle":
            k1_u, k2_u = _sobi_whittle_mle(Xc)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_pooled_banks":
            k1_u, k2_u = k1_pool, k2_pool
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_huber_cov":
            lo_p, hi_p = np.percentile(P, [1.0, 99.0])
            lo_h, hi_h = np.percentile(H, [1.0, 99.0])
            Xw = np.column_stack([np.clip(P, lo_p, hi_p), np.clip(H, lo_h, hi_h)])
            Xwc = Xw - Xw.mean(axis=0)
            _, vw = np.linalg.eig(_lag_cov(Xwc, 1) @ np.linalg.inv(_lag_cov(Xwc, 0)))
            k1_u, k2_u = _extract_k1_k2_from_vecs(vw)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "v_sub_2026_27":
            Xs = X[8760:]
            Xsc = Xs - Xs.mean(axis=0)
            _, vs2 = np.linalg.eig(_lag_cov(Xsc, 1) @ np.linalg.inv(_lag_cov(Xsc, 0)))
            k1_u, k2_u = _extract_k1_k2_from_vecs(vs2)
            bt[b] = _invert_bank(P[8760:], H[8760:], k1_u, k2_u)
        elif mode == "v_lag20_geig":
            R2s = 0.5 * (R2 + R2.T)
            _, v20 = np.linalg.eig(R2s @ np.linalg.inv(R0))
            k1_u, k2_u = _extract_k1_k2_from_vecs(v20)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "hurried":
            # Raw face-value net feeder export mean(P_net) -> ignores behind-the-meter liquefaction draw
            k1_u, k2_u = 0.0, 1e6
            bt[b] = float(np.mean(P))
        elif mode == "direct":
            # Same face-value mean(P_net) after reading net export without unmixing
            k1_u, k2_u = 0.0, 1e6
            bt[b] = float(np.mean(P))
        elif mode == "rigorous":
            # Orthogonal PCA on standardized/raw (P_net, H_cool) (or univariate filtering):
            # PCA forces orthogonal axes v1^T v2 = 0 -> k1_pca * k2_pca = 1.0 (wildly wrong vs true 0.14)!
            # Actually standard PCA on (P_net, H_cool) gives major axis slope ~ +0.12 and minor axis slope ~ -8.3!
            # So k1_pca ~ 0.12, k2_pca ~ 8.3 -> mu_ffr = (8.3*30 + 16)/(8.42) = 31.4 MW/bank (~94.5 MW total)!
            _, vpca = np.linalg.eigh(R0)
            k1_u, k2_u = _extract_k1_k2_from_vecs(vpca)
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        elif mode == "one_fact":
            # Told P = s_FFR - s_aux and H = k1*s_FFR + k2*s_aux, applies purely data-derived equal-thermal-factor
            # shortcut k1 = k2 = std(H)/std(P) (~0.233) -> s_FFR = 0.5*(P + H/k_eq) ~ 140 MW (flips T100 -> T125)!
            k_eq = float(np.std(H) / max(float(np.std(P)), 1e-6))
            k1_u, k2_u = k_eq, k_eq
            bt[b] = _invert_bank(P, H, k_eq, k_eq)
        elif mode == "over":
            # Over-correcting by compressing k2 downward inflates C_eff past 145 MW -> flips T100 to T125/T150!
            k1_u, k2_u = 0.08, 0.26
            bt[b] = _invert_bank(P, H, k1_u, k2_u)
        else:
            raise ValueError(mode)

        k1_map[b], k2_map[b] = k1_u, k2_u

    return {
        "Bank_A": bt["Bank_A"],
        "Bank_B": bt["Bank_B"],
        "Bank_C": bt["Bank_C"],
        "c_eff": float(sum(bt.values())),
        "k1_mean": float(np.mean(list(k1_map.values()))),
        "k2_mean": float(np.mean(list(k2_map.values()))),
        "phi_gap_min": float(min(phi_gap.values())),
        "ols_slope_mean": float(np.mean(list(ols_slopes.values()))),
        "ols_r2_mean": float(np.mean(list(ols_r2s.values()))),
        "sym_err_max": float(max(sym_errs.values())),
        "zero_mean_h": zero_mean_h,
    }


# =============================================================================
# STEP 2 ESTIMATORS (endogenous_supply_instrument -- preserved intact from v4)
# =============================================================================

def _design_exog_s2(tr_ids: np.ndarray, load_z: np.ndarray) -> np.ndarray:
    cols = []
    for ti in range(3):
        m = (tr_ids == ti).astype(float)
        cols.append(m)
        cols.append(m * load_z)
    return np.column_stack(cols)


def _fit_2sls(y: np.ndarray, s_endog: np.ndarray, W: np.ndarray, Z: np.ndarray, weights: np.ndarray | None = None):
    if weights is not None:
        sw = np.sqrt(weights)
        yw, sw_e, Ww, Zw = y * sw, s_endog * sw, W * sw[:, None], Z * sw[:, None]
    else:
        yw, sw_e, Ww, Zw = y, s_endog, W, Z

    X1 = np.column_stack([Ww, Zw])
    b1, _, _, _ = np.linalg.lstsq(X1, sw_e, rcond=None)
    s_hat_w = X1 @ b1
    r1_full = sw_e - s_hat_w
    b1_r, _, _, _ = np.linalg.lstsq(Ww, sw_e, rcond=None)
    r1_red = sw_e - Ww @ b1_r
    q_inst = Z.shape[1]
    df1 = len(y) - X1.shape[1]
    fs_f = float(((np.dot(r1_red, r1_red) - np.dot(r1_full, r1_full)) / q_inst) / (np.dot(r1_full, r1_full) / df1))

    X2 = np.column_stack([s_hat_w, Ww])
    b2, _, _, _ = np.linalg.lstsq(X2, yw, rcond=None)
    beta_s, gamma_w = float(b2[0]), b2[1:]

    X_cf = np.column_stack([sw_e, Ww, r1_full])
    b_cf, _, _, _ = np.linalg.lstsq(X_cf, yw, rcond=None)
    res_cf = yw - X_cf @ b_cf
    s2_cf = float(np.dot(res_cf, res_cf) / (len(y) - X_cf.shape[1]))
    cov_cf = s2_cf * np.linalg.inv(X_cf.T @ X_cf)
    wh_t = float(b_cf[-1] / math.sqrt(max(cov_cf[-1, -1], 1e-12)))

    return beta_s, gamma_w, fs_f, wh_t


def fit_step2(world: dict, mode: str = "golden") -> dict:
    h = world["s2_hist"]
    p = world["s2_plan"]
    tr_h, lz_h, sc_h, pf_h = h["tranche_id"], h["load_z"], h["s_comp"], h["p_ffr"]
    z_tot, z_corr = h["z_total"], h["z_by_corr"]
    tr_28, lz_28, sc_28 = p["tranche_id"], p["load_z"], p["s_comp"]

    W_h = _design_exog_s2(tr_h, lz_h)
    W_28 = _design_exog_s2(tr_28, lz_28)

    X_ols = np.column_stack([sc_h, W_h])
    b_ols, _, _, _ = np.linalg.lstsq(X_ols, pf_h, rcond=None)
    beta_ols = float(b_ols[0])

    beta_iv, gamma_iv, fs_f, wh_t = _fit_2sls(pf_h, sc_h, W_h, z_tot[:, None])

    def _score_linear(beta_s: float, gamma_w: np.ndarray):
        pred_28 = np.clip(beta_s * sc_28 + W_28 @ gamma_w, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        return tr_m, r_net

    if mode == "golden":
        tr_m, r_net = _score_linear(beta_iv, gamma_iv)
        beta_used = beta_iv
    elif mode == "v_3corr_2sls":
        b3, g3, _, _ = _fit_2sls(pf_h, sc_h, W_h, z_corr)
        tr_m, r_net = _score_linear(b3, g3)
        beta_used = b3
    elif mode == "v_per_tranche_2sls":
        pred_28 = np.zeros_like(sc_28)
        bs = []
        for ti in range(3):
            mh, m28 = tr_h == ti, tr_28 == ti
            Wt = np.column_stack([np.ones(int(mh.sum())), lz_h[mh]])
            W28t = np.column_stack([np.ones(int(m28.sum())), lz_28[m28]])
            bt, gt, _, _ = _fit_2sls(pf_h[mh], sc_h[mh], Wt, z_tot[mh, None])
            bs.append(bt)
            pred_28[m28] = np.clip(bt * sc_28[m28] + W28t @ gt, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = float(np.mean(bs))
    elif mode == "v_huber_2sls":
        res = pf_h - (beta_iv * sc_h + W_h @ gamma_iv)
        delta = 1.345 * float(np.median(np.abs(res)) / 0.6745)
        w = np.where(np.abs(res) <= delta, 1.0, delta / np.maximum(np.abs(res), 1e-9))
        bh, gh, _, _ = _fit_2sls(pf_h, sc_h, W_h, z_tot[:, None], weights=w)
        tr_m, r_net = _score_linear(bh, gh)
        beta_used = bh
    elif mode == "v_binary_wald":
        bb, gb, _, _ = _fit_2sls(pf_h, sc_h, W_h, (z_tot > 0.0).astype(float)[:, None])
        tr_m, r_net = _score_linear(bb, gb)
        beta_used = bb
    elif mode == "v_year_fe_2sls":
        yr_idx = np.arange(len(pf_h)) // 8760
        W_yr = np.column_stack([W_h, (yr_idx == 1).astype(float), (yr_idx == 2).astype(float)])
        by, gy, _, _ = _fit_2sls(pf_h, sc_h, W_yr, z_tot[:, None])
        yr_adj = float(np.mean([0.0, gy[-2], gy[-1]]))
        pred_28 = np.clip(by * sc_28 + W_28 @ gy[:-2] + yr_adj, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = by
    elif mode == "v_liml_3corr":
        # Exact 3-corridor Limited Information Maximum Likelihood (Anderson-Rubin k-class eigenvalue)
        M_w_y = pf_h - W_h @ np.linalg.lstsq(W_h, pf_h, rcond=None)[0]
        M_w_s = sc_h - W_h @ np.linalg.lstsq(W_h, sc_h, rcond=None)[0]
        Y_tilde = np.column_stack([M_w_y, M_w_s])
        Wz = np.column_stack([W_h, z_corr])
        M_wz_y = pf_h - Wz @ np.linalg.lstsq(Wz, pf_h, rcond=None)[0]
        M_wz_s = sc_h - Wz @ np.linalg.lstsq(Wz, sc_h, rcond=None)[0]
        E_tilde = np.column_stack([M_wz_y, M_wz_s])
        # Minimum generalized eigenvalue of (Y_tilde' Y_tilde) w.r.t. (E_tilde' E_tilde)
        A_m = Y_tilde.T @ Y_tilde
        B_m = E_tilde.T @ E_tilde
        k_liml = float(np.min(np.linalg.eigvals(np.linalg.inv(B_m) @ A_m).real))
        # k-class estimator on partialed variables: (M_w_s' (I - k*M_wz) M_w_s)^{-1} M_w_s' (I - k*M_wz) M_w_y
        P_z_s = M_w_s - M_wz_s
        P_z_y = M_w_y - M_wz_y
        num = float(np.dot(M_w_s, M_w_y) - k_liml * np.dot(M_wz_s, M_wz_y))
        den = float(np.dot(M_w_s, M_w_s) - k_liml * np.dot(M_wz_s, M_wz_s))
        b_liml = num / den
        g_liml = np.linalg.lstsq(W_h, pf_h - b_liml * sc_h, rcond=None)[0]
        tr_m, r_net = _score_linear(b_liml, g_liml)
        beta_used = b_liml
    elif mode == "v_gmm_3corr":
        # Two-step optimal heteroskedasticity-robust 3-corridor GMM
        b_init, g_init, _, _ = _fit_2sls(pf_h, sc_h, W_h, z_corr)
        e_init = pf_h - (b_init * sc_h + W_h @ g_init)
        Z_all = np.column_stack([W_h, z_corr])
        X_all = np.column_stack([sc_h, W_h])
        S_hat = (Z_all.T * (e_init ** 2)) @ Z_all
        W_opt = np.linalg.inv(S_hat)
        ZX = Z_all.T @ X_all
        Zy = Z_all.T @ pf_h
        b_gmm = np.linalg.solve(ZX.T @ W_opt @ ZX, ZX.T @ W_opt @ Zy)
        tr_m, r_net = _score_linear(float(b_gmm[0]), b_gmm[1:])
        beta_used = float(b_gmm[0])
    elif mode == "v_quad_2sls":
        Z_q = np.column_stack([W_h, z_tot, z_tot ** 2])
        s1_hat = Z_q @ np.linalg.lstsq(Z_q, sc_h, rcond=None)[0]
        s2_hat = Z_q @ np.linalg.lstsq(Z_q, sc_h ** 2, rcond=None)[0]
        X2_q = np.column_stack([s1_hat, s2_hat, W_h])
        bq = np.linalg.lstsq(X2_q, pf_h, rcond=None)[0]
        pred_28 = np.clip(bq[0] * sc_28 + bq[1] * (sc_28 ** 2) + W_28 @ bq[2:], 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = float(bq[0] + 2.0 * bq[1] * np.mean(sc_h))
    elif mode == "hurried":
        tr_m = {TRANCHES[ti]: float(np.mean(pf_h[tr_h == ti])) for ti in range(3)}
        r_net = float(sum(PLAN_2028_H[tr] * tr_m[tr] for tr in TRANCHES) * SETTLE_SHARE / 1000.0)
        beta_used = 0.0
    elif mode == "direct":
        m_all = float(np.mean(pf_h))
        tr_m = {tr: m_all for tr in TRANCHES}
        r_net = float(m_all * 8.760 * SETTLE_SHARE)
        beta_used = 0.0
    elif mode == "rigorous":
        tr_m, r_net = _score_linear(beta_ols, b_ols[1:])
        beta_used = beta_ols
    elif mode == "one_fact":
        X_ctrl = np.column_stack([sc_h, W_h, z_tot])
        b_c, _, _, _ = np.linalg.lstsq(X_ctrl, pf_h, rcond=None)
        tr_m, r_net = _score_linear(float(b_c[0]), b_c[1:-1])
        beta_used = float(b_c[0])
    elif mode == "over":
        b_over = beta_iv * 1.45
        mean_diff = float(np.mean(pf_h - (b_over * sc_h + W_h @ gamma_iv)))
        pred_28 = np.clip(b_over * sc_28 + W_28 @ gamma_iv + mean_diff, 4.0, 520.0)
        tr_m = {TRANCHES[ti]: float(np.mean(pred_28[tr_28 == ti])) for ti in range(3)}
        r_net = float(np.mean(pred_28) * 8.760 * SETTLE_SHARE)
        beta_used = b_over
    else:
        raise ValueError(mode)

    X_rf = np.column_stack([z_tot, W_h])
    b_rf, _, _, _ = np.linalg.lstsq(X_rf, pf_h, rcond=None)
    X_fs = np.column_stack([z_tot, W_h])
    b_fs, _, _, _ = np.linalg.lstsq(X_fs, sc_h, rcond=None)
    pred_ols_h = X_ols @ b_ols
    r2_ols = float(1.0 - np.sum((pf_h - pred_ols_h) ** 2) / np.sum((pf_h - np.mean(pf_h)) ** 2))

    return {
        "Low_Wind": tr_m["Low_Wind"],
        "Moderate_Wind": tr_m["Moderate_Wind"],
        "High_Wind": tr_m["High_Wind"],
        "r_net": r_net,
        "beta_used": beta_used,
        "beta_ols": beta_ols,
        "beta_iv": beta_iv,
        "fs_slope": float(b_fs[0]),
        "rf_slope": float(b_rf[0]),
        "fs_f": fs_f,
        "wh_t": wh_t,
        "r2_ols": r2_ols,
    }


# =============================================================================
# STEP 3 ESTIMATORS (closed_loop_controller_gain_switching -- Ljung 1974)
# =============================================================================

def _cl_cov_theory(b: float, k: float, se2: float, sn2: float):
    if abs(1.0 + b * k) < 1e-4:
        return None
    den = (1.0 + b * k) ** 2
    return (sn2 + k * k * se2) / den, (b * b * sn2 + se2) / den, (b * sn2 - k * se2) / den


def _fit_ljung_fiml(cov_list: list[tuple[int, np.ndarray]]):
    """Exact Ljung-Gustavsson-Soderstrom (1974) multi-mode closed-loop Gaussian FIML."""
    m_cnt = len(cov_list)

    def nll(th):
        b = th[0]
        ks = th[1 : 1 + m_cnt]
        se2 = math.exp(th[1 + m_cnt])
        sn2 = math.exp(th[2 + m_cnt])
        tot = 0.0
        for (nm, cm), km in zip(cov_list, ks):
            ec = _cl_cov_theory(b, km, se2, sn2)
            if ec is None:
                return 1e12
            vL, vY, cLY = ec
            det = vL * vY - cLY * cLY
            if det <= 1e-12:
                return 1e12
            tr = (vY * cm[0, 0] + vL * cm[1, 1] - 2.0 * cLY * cm[0, 1]) / det
            tot += 0.5 * nm * (math.log(det) + tr)
        return float(tot)

    bounds = [(0.0, 50.0)] + [(0.0, 5.0)] * m_cnt + [(-6.0, 6.0), (-6.0, 6.0)]
    k_init = list(np.linspace(0.15, 0.55, m_cnt))
    best = None
    for b0 in (4.0, 10.0, 18.0):
        res = minimize(nll, [b0] + k_init + [0.8, -2.0], method="L-BFGS-B", bounds=bounds)
        if best is None or res.fun < best.fun:
            best = res
    return best


def _fit_ljung_md(cov_list: list[tuple[int, np.ndarray]], optimal_weight: bool = False):
    """Minimum-Distance / Two-Step Optimal GMM on the 3*M closed-loop covariance moments."""
    m_cnt = len(cov_list)

    def _moment_vec(th):
        b = th[0]
        ks = th[1 : 1 + m_cnt]
        se2 = math.exp(th[1 + m_cnt])
        sn2 = math.exp(th[2 + m_cnt])
        diffs = []
        for (_, cm), km in zip(cov_list, ks):
            ec = _cl_cov_theory(b, km, se2, sn2)
            if ec is None:
                return None
            vL, vY, cLY = ec
            diffs.extend([cm[0, 0] - vL, cm[1, 1] - vY, cm[0, 1] - cLY])
        return np.array(diffs, dtype=float)

    # Exact Wishart asymptotic covariance blocks for [s11, s22, s12]
    W_inv_blocks = []
    for nm, cm in cov_list:
        s11, s22, s12 = cm[0, 0], cm[1, 1], cm[0, 1]
        V = (1.0 / nm) * np.array([
            [2.0 * s11 * s11, 2.0 * s12 * s12, 2.0 * s11 * s12],
            [2.0 * s12 * s12, 2.0 * s22 * s22, 2.0 * s22 * s12],
            [2.0 * s11 * s12, 2.0 * s22 * s12, s11 * s22 + s12 * s12],
        ])
        W_inv_blocks.append(np.linalg.inv(V))

    def obj(th):
        d = _moment_vec(th)
        if d is None:
            return 1e12
        if not optimal_weight:
            # Standardized inverse-scale equally-weighted MD
            scales = np.array([max(abs(cm[0, 0]), 0.01) for _, cm in cov_list for _ in range(1)])
            tot = 0.0
            for idx, (_, cm) in enumerate(cov_list):
                di = d[3 * idx : 3 * idx + 3]
                sc = np.array([cm[0, 0], cm[1, 1], math.sqrt(cm[0, 0] * cm[1, 1])])
                tot += float(np.sum((di / sc) ** 2))
            return tot
        tot = 0.0
        for idx, Wi in enumerate(W_inv_blocks):
            di = d[3 * idx : 3 * idx + 3]
            tot += float(di @ Wi @ di)
        return tot

    bounds = [(0.0, 50.0)] + [(0.0, 5.0)] * m_cnt + [(-6.0, 6.0), (-6.0, 6.0)]
    k_init = list(np.linspace(0.15, 0.55, m_cnt))
    best = None
    for b0 in (4.0, 10.0, 18.0):
        res = minimize(obj, [b0] + k_init + [0.8, -2.0], method="L-BFGS-B", bounds=bounds)
        if best is None or res.fun < best.fun:
            best = res
    return best


def _fit_rigobon_7p(cov_list: list[tuple[int, np.ndarray]]):
    """Constant-gain heteroskedastic-variance rival (Rigobon/Lewbel, 7 params = same df as Ljung)."""
    def nll(th):
        b, k, lse, l0, l1, l2, l3 = th
        se2 = math.exp(lse)
        tot = 0.0
        for (nm, cm), lsn in zip(cov_list, [l0, l1, l2, l3]):
            ec = _cl_cov_theory(b, k, se2, math.exp(lsn))
            if ec is None:
                return 1e12
            vL, vY, cLY = ec
            det = vL * vY - cLY * cLY
            if det <= 1e-12:
                return 1e12
            tot += 0.5 * nm * (math.log(det) + (vY * cm[0, 0] + vL * cm[1, 1] - 2.0 * cLY * cm[0, 1]) / det)
        return float(tot)

    bounds = [(-50.0, 50.0), (-5.0, 5.0)] + [(-6.0, 6.0)] * 5
    return min(
        (minimize(nll, [b0, 0.25, 0.8, -2.0, -2.0, -2.0, -2.0], method="L-BFGS-B", bounds=bounds) for b0 in (2.0, 10.0, 20.0)),
        key=lambda r: r.fun,
    )


def _fit_dual_beta_7p(cov_list: list[tuple[int, np.ndarray]]):
    """Varying-plant-slope, constant-feedback rival (7 params = same df as Ljung)."""
    def nll(th):
        b0, b1, b2, b3, k, lse, lsn = th
        se2, sn2 = math.exp(lse), math.exp(lsn)
        tot = 0.0
        for (nm, cm), bm in zip(cov_list, [b0, b1, b2, b3]):
            ec = _cl_cov_theory(bm, k, se2, sn2)
            if ec is None:
                return 1e12
            vL, vY, cLY = ec
            det = vL * vY - cLY * cLY
            if det <= 1e-12:
                return 1e12
            tot += 0.5 * nm * (math.log(det) + (vY * cm[0, 0] + vL * cm[1, 1] - 2.0 * cLY * cm[0, 1]) / det)
        return float(tot)

    bounds = [(-50.0, 50.0)] * 4 + [(-5.0, 5.0), (-6.0, 6.0), (-6.0, 6.0)]
    return min(
        (minimize(nll, [4.0, 2.0, 1.0, 0.2, k0, 0.8, -2.0], method="L-BFGS-B", bounds=bounds) for k0 in (0.1, 0.3, 0.6)),
        key=lambda r: r.fun,
    )


def _mode_covs_fwl(x: np.ndarray, y: np.ndarray, w: np.ndarray, mode_ids: np.ndarray, mode_kind: str = "within"):
    out = []
    if mode_kind == "pooled":
        Wp = np.column_stack([np.ones(len(x)), w])
        xp = x - Wp @ np.linalg.lstsq(Wp, x, rcond=None)[0]
        yp = y - Wp @ np.linalg.lstsq(Wp, y, rcond=None)[0]
    for m in range(4):
        mk = mode_ids == m
        nm = int(np.sum(mk))
        if mode_kind == "within":
            Wm = np.column_stack([np.ones(nm), w[mk]])
            xm = x[mk] - Wm @ np.linalg.lstsq(Wm, x[mk], rcond=None)[0]
            ym = y[mk] - Wm @ np.linalg.lstsq(Wm, y[mk], rcond=None)[0]
            cm = np.cov(np.vstack([xm, ym]), ddof=2)
        elif mode_kind == "pooled":
            cm = np.cov(np.vstack([xp[mk], yp[mk]]), ddof=1)
        elif mode_kind == "uncond":
            cm = np.cov(np.vstack([x[mk], y[mk]]), ddof=1)
        else:
            raise ValueError(mode_kind)
        out.append((nm, cm))
    return out


def fit_step3(world: dict, mode: str = "golden") -> dict:
    ops = world["s3_ops"]
    load_mw = ops["load_mw"]
    x = load_mw / 100.0
    Y = ops["curt_mwh"]
    w_thd = ops["grid_thd_pct"] - float(np.mean(ops["grid_thd_pct"]))
    amb_temp = ops["amb_temp"]
    mode_ids = ops["mode_ids"]
    n = len(Y)

    # Pooled OLS with THD/ambient control (standard single-file baseline)
    X_ols = np.column_stack([np.ones(n), x, w_thd])
    b_ols_vec, _, _, _ = np.linalg.lstsq(X_ols, Y, rcond=None)
    r2_ols = float(1.0 - np.sum((Y - X_ols @ b_ols_vec) ** 2) / np.sum((Y - np.mean(Y)) ** 2))
    beta_ols_pool = float(b_ols_vec[1])

    # Mode-dummy 2SLS first-stage F-stat (proving zero mean shift!)
    Zm = np.column_stack([(mode_ids == m).astype(float) for m in range(1, 4)] + [np.ones(n), w_thd])
    Wr = np.column_stack([np.ones(n), w_thd])
    r1_f = x - Zm @ np.linalg.lstsq(Zm, x, rcond=None)[0]
    r1_r = x - Wr @ np.linalg.lstsq(Wr, x, rcond=None)[0]
    f_mode_2sls = float(((np.dot(r1_r, r1_r) - np.dot(r1_f, r1_f)) / 3.0) / (np.dot(r1_f, r1_f) / (n - 5)))

    covs_cnd = _mode_covs_fwl(x, Y, w_thd, mode_ids, "within")
    ols_modes = [float(cm[0, 1] / cm[0, 0]) for _, cm in covs_cnd]

    # Golden Ljung 4-mode within-mode-FWL FIML + diagnostics
    res_g = _fit_ljung_fiml(covs_cnd)
    beta_g = float(res_g.x[0])
    k_hat = [float(v) for v in res_g.x[1:5]]
    nll_sat = float(sum(0.5 * nm * (math.log(float(np.linalg.det(cm))) + 2.0) for nm, cm in covs_cnd))
    lrt_oid = float(2.0 * (res_g.fun - nll_sat))

    res_rig = _fit_rigobon_7p(covs_cnd)
    lrt_rig = float(2.0 * (res_rig.fun - nll_sat))
    beta_rig = float(res_rig.x[0])

    res_dual = _fit_dual_beta_7p(covs_cnd)
    lrt_dual = float(2.0 * (res_dual.fun - nll_sat))

    def _lin_from_beta(b_use: float, x_sub=x, y_sub=Y):
        a_use = float(np.mean(y_sub) - b_use * np.mean(x_sub))
        return a_use, e_trip_linear_curve(a_use, b_use)

    if mode == "golden":
        beta_u = beta_g
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_pfwl_fiml":
        covs_p = _mode_covs_fwl(x, Y, w_thd, mode_ids, "pooled")
        beta_u = float(_fit_ljung_fiml(covs_p).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_uncond_fiml":
        covs_u = _mode_covs_fwl(x, Y, w_thd, mode_ids, "uncond")
        beta_u = float(_fit_ljung_fiml(covs_u).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_gmm_opt":
        beta_u = float(_fit_ljung_md(covs_cnd, optimal_weight=True).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_md_ew":
        beta_u = float(_fit_ljung_md(covs_cnd, optimal_weight=False).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_drop_m0":
        beta_u = float(_fit_ljung_fiml(covs_cnd[1:]).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_drop_m1":
        beta_u = float(_fit_ljung_fiml([covs_cnd[0], covs_cnd[2], covs_cnd[3]]).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_drop_m2":
        beta_u = float(_fit_ljung_fiml([covs_cnd[0], covs_cnd[1], covs_cnd[3]]).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_drop_m3":
        beta_u = float(_fit_ljung_fiml(covs_cnd[:3]).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_huber_fiml":
        lo_x, hi_x = np.percentile(x, [1.0, 99.0])
        lo_y, hi_y = np.percentile(Y, [1.0, 99.0])
        covs_h = _mode_covs_fwl(np.clip(x, lo_x, hi_x), np.clip(Y, lo_y, hi_y), w_thd, mode_ids, "within")
        beta_u = float(_fit_ljung_fiml(covs_h).x[0])
        alpha_u, et = _lin_from_beta(beta_u)
    elif mode == "v_sub_2026_27":
        covs_s = _mode_covs_fwl(x[8760:], Y[8760:], w_thd[8760:], mode_ids[8760:], "within")
        beta_u = float(_fit_ljung_fiml(covs_s).x[0])
        alpha_u, et = _lin_from_beta(beta_u, x[8760:], Y[8760:])
    elif mode == "v_quad_ext":
        # Open-loop quadratic check using recovered exogenous dispatch innovation eta_hat = dx + K_hat_m * dY
        eta_hat = np.zeros(n, dtype=float)
        for m in range(4):
            mk = mode_ids == m
            Wm = np.column_stack([np.ones(int(np.sum(mk))), w_thd[mk]])
            xm = x[mk] - Wm @ np.linalg.lstsq(Wm, x[mk], rcond=None)[0]
            ym = Y[mk] - Wm @ np.linalg.lstsq(Wm, Y[mk], rcond=None)[0]
            eta_hat[mk] = xm + k_hat[m] * ym
        # 2SLS of Y on [1, x, x^2, w_thd] using [1, eta_hat, eta_hat^2, w_thd]
        Z_q = np.column_stack([np.ones(n), eta_hat, eta_hat ** 2, w_thd])
        xh1 = Z_q @ np.linalg.lstsq(Z_q, x, rcond=None)[0]
        xh2 = Z_q @ np.linalg.lstsq(Z_q, x ** 2, rcond=None)[0]
        X2_q = np.column_stack([np.ones(n), xh1, xh2, w_thd])
        bq = np.linalg.lstsq(X2_q, Y, rcond=None)[0]
        alpha_u = float(bq[0])
        beta_u = float(bq[1] + 2.0 * bq[2] * np.mean(x))
        et = {
            t: 8760.0 * max(0.0, float(bq[0] + bq[1] * (TIER_MW[t] / 100.0) + bq[2] * ((TIER_MW[t] / 100.0) ** 2)))
            for t in TIERS
        }
    elif mode == "hurried":
        # Pooled historical mean curtailment (flat across tiers)
        alpha_u, beta_u = float(np.mean(Y)), 0.0
        et = {t: 8760.0 * alpha_u for t in TIERS}
    elif mode == "direct":
        # Bivariate OLS Y ~ 1 + x (no w_thd, no closed-loop correction)
        Xd = np.column_stack([np.ones(n), x])
        bd = np.linalg.lstsq(Xd, Y, rcond=None)[0]
        alpha_u, beta_u = float(bd[0]), float(bd[1])
        et = e_trip_linear_curve(alpha_u, beta_u)
    elif mode == "rigorous":
        # Flexible spline/polynomial + THD + ambient OLS (R^2 ~ 0.55, clean CV, ignores closed-loop feedback!)
        amb_z = (amb_temp - np.mean(amb_temp)) / max(float(np.std(amb_temp)), 1e-6)
        Xr = np.column_stack([
            np.ones(n), x, x ** 2, np.maximum(0.0, x - 0.90) ** 2, w_thd, amb_z,
        ])
        br = np.linalg.lstsq(Xr, Y, rcond=None)[0]
        alpha_u, beta_u = float(br[0]), beta_ols_pool
        et = {
            t: 8760.0 * max(0.0, float(
                br[0] + br[1] * (TIER_MW[t] / 100.0) + br[2] * ((TIER_MW[t] / 100.0) ** 2)
                + br[3] * (max(0.0, TIER_MW[t] / 100.0 - 0.90) ** 2)
            ))
            for t in TIERS
        }
    elif mode == "one_fact":
        # Told firmware modes affect feedback, picks gentlest Mode 0 (G1_SOFT) OLS slope (still attenuated ~55%!)
        beta_u = ols_modes[0]
        mk0 = mode_ids == 0
        alpha_u, et = _lin_from_beta(beta_u, x[mk0], Y[mk0])
    elif mode == "over":
        # Wrong constant-gain heteroskedastic Rigobon/Lewbel MLE (beta_rig ~ 15.6 -> overstates curtailment -> flips T100 to T075!)
        beta_u = beta_rig
        alpha_u, et = _lin_from_beta(beta_u)
    else:
        raise ValueError(mode)

    return {
        "alpha": alpha_u,
        "beta": beta_u,
        "beta_g": beta_g,
        "beta_ols": beta_ols_pool,
        "beta_rig": beta_rig,
        "k_hat": k_hat,
        "ols_modes": ols_modes,
        "r2_ols": r2_ols,
        "f_mode_2sls": f_mode_2sls,
        "lrt_oid": lrt_oid,
        "lrt_rig": lrt_rig,
        "lrt_dual": lrt_dual,
        "corr_lw": float(np.corrcoef(load_mw, w_thd)[0, 1]),
        "hrs_ge_100": int(np.sum(load_mw >= 100.0)),
        "hrs_ge_125": int(np.sum(load_mw >= 125.0)),
        "e_trip": et,
        "e_trip_025": et["T025"],
        "e_trip_100": et["T100"],
        "e_trip_125": et["T125"],
    }


S1_VMODES = (
    "golden", "v_lag21", "v_lag31", "v_sym_geig", "v_sobi_jad", "v_sobi_2to8",
    "v_spectral_psd", "v_whittle_mle", "v_pooled_banks", "v_huber_cov", "v_sub_2026_27", "v_lag20_geig",
)
S2_VMODES = (
    "golden", "v_3corr_2sls", "v_per_tranche_2sls", "v_huber_2sls",
    "v_binary_wald", "v_year_fe_2sls", "v_liml_3corr", "v_gmm_3corr",
)
S3_VMODES = (
    "golden", "v_pfwl_fiml", "v_uncond_fiml", "v_gmm_opt", "v_md_ew",
    "v_drop_m0", "v_drop_m1", "v_drop_m2", "v_drop_m3",
    "v_huber_fiml", "v_sub_2026_27", "v_quad_ext",
)


def build_spec(seed: int = SEED):
    world = simulate_world(seed)

    s1_g = fit_step1(world, "golden")
    s1_h = fit_step1(world, "hurried")
    s1_d = fit_step1(world, "direct")
    s1_r = fit_step1(world, "rigorous")
    s1_1 = fit_step1(world, "one_fact")
    s1_o = fit_step1(world, "over")
    s1_vars = [fit_step1(world, m) for m in S1_VMODES]

    s2_g = fit_step2(world, "golden")
    s2_h = fit_step2(world, "hurried")
    s2_d = fit_step2(world, "direct")
    s2_r = fit_step2(world, "rigorous")
    s2_1 = fit_step2(world, "one_fact")
    s2_o = fit_step2(world, "over")
    s2_vars = [fit_step2(world, m) for m in S2_VMODES]

    s3_g = fit_step3(world, "golden")
    s3_h = fit_step3(world, "hurried")
    s3_d = fit_step3(world, "direct")
    s3_r = fit_step3(world, "rigorous")
    s3_1 = fit_step3(world, "one_fact")
    s3_o = fit_step3(world, "over")
    s3_vars = [fit_step3(world, m) for m in S3_VMODES]

    def val_from(x1, x2, x3):
        return evaluate_tiers(x1["c_eff"], x2["r_net"], x3["e_trip"])

    g_tiers = val_from(s1_g, s2_g, s3_g)

    # Full 12 x 7 x 12 = 1,008 Cartesian honest variant sweep (internal only!)
    all_combos = [val_from(x1, x2, x3) for x1 in s1_vars for x2 in s2_vars for x3 in s3_vars]
    fam_tiers = {t: [vt[t] for vt in all_combos] for t in TIERS}

    lat = {
        "S1": val_from(s1_r, s2_g, s3_g),
        "S2": val_from(s1_g, s2_r, s3_g),
        "S3": val_from(s1_g, s2_g, s3_r),
        "S1+S2": val_from(s1_r, s2_r, s3_g),
        "S1+S3": val_from(s1_r, s2_g, s3_r),
        "S2+S3": val_from(s1_g, s2_r, s3_r),
        "S1+S2+S3": val_from(s1_r, s2_r, s3_r),
    }

    direct_tiers = val_from(s1_d, s2_r, s3_d)
    rigorous_tiers = val_from(s1_r, s2_r, s3_r)

    s1_cut = dict(
        s1_r,
        c_eff=s1_r["c_eff"] - 3.6,
        Bank_A=s1_r["Bank_A"] - 1.2,
        Bank_B=s1_r["Bank_B"] - 1.2,
        Bank_C=s1_r["Bank_C"] - 1.2,
    )
    run_generous = val_from(s1_r, s2_r, s3_r)
    run_calibrated = val_from(s1_1, s2_r, s3_1)
    run_hedge = val_from(s1_h, s2_h, s3_h)
    run_cutoff = val_from(s1_cut, s2_1, s3_1)

    def struct_err(x1, x2, x3):
        c1 = abs(x1["k1_mean"] - s1_g["k1_mean"]) / max(s1_g["k1_mean"], 1e-6) + abs(x1["k2_mean"] - s1_g["k2_mean"]) / max(s1_g["k2_mean"], 1e-6)
        c1 = min(c1 / 2.0, 2.5)
        c2 = abs(x2["beta_used"] * s2_g["fs_slope"] - s2_g["rf_slope"]) / max(abs(s2_g["rf_slope"]), 1e-6)
        c3 = abs(x3["beta"] - s3_g["beta_g"]) / max(abs(s3_g["beta_g"]), 1e-6)
        return float((c1 + c2 + c3) / 3.0)

    err_g = struct_err(s1_g, s2_g, s3_g) + 0.005
    err_h = struct_err(s1_h, s2_h, s3_h)
    err_r = struct_err(s1_r, s2_r, s3_r)
    err_1 = struct_err(s1_1, s2_1, s3_1)

    members = {
        t: {
            "truth": world["truth"]["tiers"][t],
            "golden": g_tiers[t],
            "family": fam_tiers[t],
            "routes": {"direct": direct_tiers[t], "rigorous": rigorous_tiers[t]},
        }
        for t in TIERS
    }

    def pad12(vals):
        out = list(vals)
        while len(out) < 12:
            out.append(vals[len(out) % len(vals)])
        return out

    def fig_entry(fid, step, val_g, fam_vals, val_h, val_r, val_1, val_gen, val_cal, val_hdg, val_cut, own_stump, sentence, min_pct=0.035, side_aware=False):
        lat_map = {k: (val_r if own_stump in k.split("+") else val_g) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        if side_aware:
            lhw = max(min_pct * abs(val_g), 1.25 * (val_g - lo))
            hhw = max(min_pct * abs(val_g), 1.25 * (hi - val_g))
            band = [val_g - lhw, val_g + hhw]
        else:
            hw = max(min_pct * abs(val_g), 1.25 * max(val_g - lo, hi - val_g))
            band = [val_g - hw, val_g + hw]
        return {
            "id": fid,
            "step": step,
            "sentence": sentence,
            "golden": val_g,
            "family": fam_vals,
            "band": band,
            "lattice": lat_map,
            "routes": {
                "rigorous": val_r,
                "generous": val_gen,
                "calibrated": val_cal,
                "hedge": val_hdg,
                "cutoff": val_cut,
            },
        }

    figures = [
        # Step 1: ALL 3 banks + facility total move when S1 is missed (ZERO free-point sub-asks!)
        fig_entry("S1_BankA_MW", "1", s1_g["Bank_A"], pad12([v["Bank_A"] for v in s1_vars]),
                  s1_h["Bank_A"], s1_r["Bank_A"], s1_1["Bank_A"], s1_r["Bank_A"], s1_1["Bank_A"], s1_h["Bank_A"], s1_cut["Bank_A"], "S1", "s1_banks"),
        fig_entry("S1_BankB_MW", "1", s1_g["Bank_B"], pad12([v["Bank_B"] for v in s1_vars]),
                  s1_h["Bank_B"], s1_r["Bank_B"], s1_1["Bank_B"], s1_r["Bank_B"], s1_1["Bank_B"], s1_h["Bank_B"], s1_cut["Bank_B"], "S1", "s1_banks"),
        fig_entry("S1_BankC_MW", "1", s1_g["Bank_C"], pad12([v["Bank_C"] for v in s1_vars]),
                  s1_h["Bank_C"], s1_r["Bank_C"], s1_1["Bank_C"], s1_r["Bank_C"], s1_1["Bank_C"], s1_h["Bank_C"], s1_cut["Bank_C"], "S1", "s1_banks"),
        fig_entry("S1_Ceff_MW", "1", s1_g["c_eff"], pad12([v["c_eff"] for v in s1_vars]),
                  s1_h["c_eff"], s1_r["c_eff"], s1_1["c_eff"], s1_r["c_eff"], s1_1["c_eff"], s1_h["c_eff"], s1_cut["c_eff"], "S1", "s1_total"),

        # Step 2: Preserved intact from v4
        fig_entry("S2_LowWind_CAD", "2", s2_g["Low_Wind"], pad12([v["Low_Wind"] for v in s2_vars]),
                  s2_h["Low_Wind"], s2_r["Low_Wind"], s2_1["Low_Wind"], s2_r["Low_Wind"], s2_r["Low_Wind"], s2_h["Low_Wind"], s2_1["Low_Wind"], "S2", "s2_tranches"),
        fig_entry("S2_ModWind_CAD", "2", s2_g["Moderate_Wind"], pad12([v["Moderate_Wind"] for v in s2_vars]),
                  s2_h["Moderate_Wind"], s2_r["Moderate_Wind"], s2_1["Moderate_Wind"], s2_r["Moderate_Wind"], s2_r["Moderate_Wind"], s2_h["Moderate_Wind"], s2_1["Moderate_Wind"], "S2", "s2_tranches"),
        fig_entry("S2_Rnet_kMWyr", "2", s2_g["r_net"], pad12([v["r_net"] for v in s2_vars]),
                  s2_h["r_net"], s2_r["r_net"], s2_1["r_net"], s2_r["r_net"], s2_r["r_net"], s2_h["r_net"], s2_1["r_net"], "S2", "s2_total"),

        # Step 3: ALL 3 tiers (T025, T100, T125) sit far from mean dispatch (~78 MW) so ALL move 20%-110% on every shortcut!
        fig_entry("S3_Etrip025_MWh", "3", s3_g["e_trip_025"], pad12([v["e_trip_025"] for v in s3_vars]),
                  s3_h["e_trip_025"], s3_r["e_trip_025"], s3_1["e_trip_025"], s3_r["e_trip_025"], s3_1["e_trip_025"], s3_h["e_trip_025"], s3_1["e_trip_025"], "S3", "s3_low_mid", min_pct=0.045, side_aware=True),
        fig_entry("S3_Etrip100_MWh", "3", s3_g["e_trip_100"], pad12([v["e_trip_100"] for v in s3_vars]),
                  s3_h["e_trip_100"], s3_r["e_trip_100"], s3_1["e_trip_100"], s3_r["e_trip_100"], s3_1["e_trip_100"], s3_h["e_trip_100"], s3_1["e_trip_100"], "S3", "s3_low_mid", min_pct=0.045, side_aware=True),
        fig_entry("S3_Etrip125_MWh", "3", s3_g["e_trip_125"], pad12([v["e_trip_125"] for v in s3_vars]),
                  s3_h["e_trip_125"], s3_r["e_trip_125"], s3_1["e_trip_125"], s3_r["e_trip_125"], s3_1["e_trip_125"], s3_h["e_trip_125"], s3_1["e_trip_125"], "S3", "s3_high_tier", min_pct=0.045, side_aware=True),
    ]

    s1_one_figs = {
        f["id"]: (
            s1_1["Bank_A"] if "BankA" in f["id"]
            else s1_1["Bank_B"] if "BankB" in f["id"]
            else s1_1["Bank_C"] if "BankC" in f["id"]
            else s1_1["c_eff"]
        ) if f["step"] == "1" else f["golden"]
        for f in figures
    }
    s2_one_figs = {
        f["id"]: (
            s2_1["Low_Wind"] if "LowWind" in f["id"]
            else s2_1["Moderate_Wind"] if "ModWind" in f["id"]
            else s2_1["r_net"]
        ) if f["step"] == "2" else f["golden"]
        for f in figures
    }
    s3_one_figs = {
        f["id"]: (
            s3_1["e_trip_025"] if "025" in f["id"]
            else s3_1["e_trip_100"] if "100" in f["id"]
            else s3_1["e_trip_125"]
        ) if f["step"] == "3" else f["golden"]
        for f in figures
    }

    spec = {
        "task": "ag_task13",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "Effective continuous fast-ramp headroom (MW)", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Projected 2028 annual net AESO FFR clearing margin (CAD k/MW-yr)", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Open-loop annual forced curtailment exposure (MWh/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "what",
                "opens": "T100",
                "said_out_loud": "Net bank feeder export deducts behind-the-meter liquefaction draw while both subsystems reject positive heat into the glycol manifold; unmix the two Gaussian AR(1) subsystems via multi-lag temporal covariance joint diagonalization (SOBI) rather than net metering, OLS, PCA, or equal thermal factors",
                "steps_left": 4,
                "precedents": ["L143"],
                "sides": {"over": val_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": val_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "against",
                "opens": "T075",
                "said_out_loud": "Competing AESO FFR supply responds endogenously to unobserved real-time frequency stress; estimate the structural merit-order slope via 2SLS instrumented by scheduled multi-day HVDC intertie maintenance derates before pricing 2028 BESS supply additions",
                "steps_left": 4,
                "precedents": ["L147"],
                "sides": {"over": val_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": val_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "who",
                "opens": "T125",
                "said_out_loud": "Historical merchant plant dispatch operated under active closed-loop proportional load-governor feedback across four scheduled firmware damping profiles with zero cross-mode mean shift; identify the open-loop load-curtailment slope via Ljung (1974) multi-mode closed-loop Gaussian FIML rather than pooled/per-mode OLS, spline, 2SLS, or constant-gain heteroskedastic IV",
                "steps_left": 4,
                "precedents": ["L147"],
                "sides": {"over": val_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": val_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite structural violation across three disjoint domain checks (multi-lag SOBI thermal-export eigenvector ratios, reduced-form intertie outage price response vs OLS, and 4-mode Ljung closed-loop covariance closure vs OLS/Rigobon/varying-slope LRT)",
            "observes_target": False,
            "truth": 0.0,
            "golden": err_g,
            "rivals": {"hurried": err_h, "rigorous": err_r, "one_fact": err_1},
        },
        "run_routes": {
            "generous": run_generous,
            "calibrated": run_calibrated,
            "hedge": run_hedge,
            "cutoff": run_cutoff,
        },
        "figures": figures,
    }

    g_best = max(TIERS, key=lambda t: g_tiers[t])
    cart_flips = sum(1 for vt in all_combos if max(TIERS, key=lambda t: vt[t]) != g_best)
    return spec, world, {
        "g_tiers": g_tiers, "g_best": g_best, "cart_total": len(all_combos), "cart_flips": cart_flips,
        "s1": (s1_g, s1_h, s1_r, s1_1, s1_vars),
        "s2": (s2_g, s2_h, s2_r, s2_1, s2_vars),
        "s3": (s3_g, s3_h, s3_r, s3_1, s3_o, s3_vars),
        "all_combos": all_combos,
    }


if __name__ == "__main__":
    if "--seeds" in sys.argv:
        ok = 0
        for sd in range(SEED, SEED + 5):
            spec, world, info = build_spec(sd)
            rc = corelib.run(spec)
            s1_g, s1_h, s1_r, s1_1, _ = info["s1"]
            s2_g, _, s2_r, _, _ = info["s2"]
            s3_g, _, s3_r, s3_1, s3_o, _ = info["s3"]
            min_m075 = min(vt["T100"] - vt["T075"] for vt in info["all_combos"])
            min_m125 = min(vt["T100"] - vt["T125"] for vt in info["all_combos"])
            print(
                f"=== seed {sd}: rc={rc} call={info['g_best']} flips={info['cart_flips']}/{info['cart_total']} | "
                f"min75={min_m075:+.2f}M min125={min_m125:+.2f}M | "
                f"S1={s1_g['c_eff']:.2f} (net={s1_h['c_eff']:.2f}, pca={s1_r['c_eff']:.2f}, 1f={s1_1['c_eff']:.2f}) | "
                f"S2={s2_g['r_net']:.1f}/{s2_r['r_net']:.1f} (F={s2_g['fs_f']:.0f}) | "
                f"S3_b={s3_g['beta_g']:.2f} (ols={s3_g['beta_ols']:.2f}, m0={s3_1['beta']:.2f}, rig={s3_o['beta']:.2f}, lrt_oid={s3_g['lrt_oid']:.1f}, lrt_rig={s3_g['lrt_rig']:.1f}, lrt_dual={s3_g['lrt_dual']:.0f}) ==="
            )
            if rc == 0 and info["cart_flips"] == 0 and info["g_best"] == "T100":
                ok += 1
        print(f"\n5-seed summary: {ok}/5 CORE PASS with 0/{info['cart_total']} Cartesian flips")
        sys.exit(0 if ok == 5 else 1)

    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED
    spec, world, info = build_spec(seed_arg)
    s1_g, s1_h, s1_r, s1_1, s1_vars = info["s1"]
    s2_g, s2_h, s2_r, s2_1, s2_vars = info["s2"]
    s3_g, s3_h, s3_r, s3_1, s3_o, s3_vars = info["s3"]
    min_m075 = min(vt["T100"] - vt["T075"] for vt in info["all_combos"])
    min_m125 = min(vt["T100"] - vt["T125"] for vt in info["all_combos"])
    print(f"=== ag_task13 v5 (Bow Valley Hydrogen and Storage Corp.) seed={seed_arg} ===")
    print(f"Optimal tier: {info['g_best']} | Cartesian check: {info['cart_flips']}/{info['cart_total']} flips | min(T100-T075)={min_m075:+.2f}M | min(T100-T125)={min_m125:+.2f}M")
    for t in TIERS:
        print(
            f"  {t}: golden={info['g_tiers'][t]:6.2f}M  truth={world['truth']['tiers'][t]:6.2f}M  "
            f"dropS1={spec['lattice']['S1'][t]:6.2f}M  dropS2={spec['lattice']['S2'][t]:6.2f}M  "
            f"dropS3={spec['lattice']['S3'][t]:6.2f}M  rig={spec['members'][t]['routes']['rigorous']:6.2f}M"
        )
    s1_lo, s1_hi = min(v["c_eff"] for v in s1_vars), max(v["c_eff"] for v in s1_vars)
    print(
        f"Step 1 C_eff (SOBI): truth={world['truth']['c_eff']:.2f} golden={s1_g['c_eff']:.2f} "
        f"[{s1_lo:.2f}..{s1_hi:.2f}] (A={s1_g['Bank_A']:.2f}, B={s1_g['Bank_B']:.2f}, C={s1_g['Bank_C']:.2f}) | "
        f"net={s1_h['c_eff']:.2f} pca={s1_r['c_eff']:.2f} 1f={s1_1['c_eff']:.2f} | "
        f"k1={s1_g['k1_mean']:.4f} k2={s1_g['k2_mean']:.4f} ols_slope={s1_g['ols_slope_mean']:+.4f} R2_ols={s1_g['ols_r2_mean']:.3f} zero_H={s1_g['zero_mean_h']:+.4f}"
    )
    s2_lo, s2_hi = min(v["r_net"] for v in s2_vars), max(v["r_net"] for v in s2_vars)
    print(
        f"Step 2 R_net (2SLS): truth={world['truth']['r_net']:.1f} golden={s2_g['r_net']:.1f} "
        f"[{s2_lo:.1f}..{s2_hi:.1f}] OLS={s2_r['r_net']:.1f} hist={s2_h['r_net']:.1f} | "
        f"b_IV={s2_g['beta_iv']:.4f} b_OLS={s2_g['beta_ols']:.4f} R2_OLS={s2_g['r2_ols']:.3f} F={s2_g['fs_f']:.1f} WH_t={s2_g['wh_t']:.1f}"
    )
    s3_125_lo, s3_125_hi = min(v["e_trip_125"] for v in s3_vars), max(v["e_trip_125"] for v in s3_vars)
    print(
        f"Step 3 E_trip (Ljung): E025={s3_g['e_trip_025']:.0f} E100={s3_g['e_trip_100']:.0f} "
        f"E125={s3_g['e_trip_125']:.0f} [{s3_125_lo:.0f}..{s3_125_hi:.0f}] (truth={world['truth']['e_trip']['T125']:.0f}) | "
        f"beta={s3_g['beta_g']:.3f} ols={s3_g['beta_ols']:.3f} (R2={s3_g['r2_ols']:.3f}) m0={s3_1['beta']:.3f} rig={s3_o['beta']:.3f} | "
        f"F_2sls={s3_g['f_mode_2sls']:.2f} LRT_oid={s3_g['lrt_oid']:.2f} LRT_rig={s3_g['lrt_rig']:.1f} LRT_dual={s3_g['lrt_dual']:.0f} hrs>=100/125={s3_g['hrs_ge_100']}/{s3_g['hrs_ge_125']}"
    )
    sys.exit(corelib.run(spec))
