#!/usr/bin/env python3
"""
ag_task14 v3 (Torrens Valley Energy Co-operative Ltd — South Australia)
FY2028-FY2031 Unrecovered Distribution Loss Ratio (ULR) Statutory Reopener Trigger

Core mathematical proof via corelib.run(spec).
Three genuinely open, zero-collision, frontier-proof independent hard steps (25 / 25 / 25 + 15 REC + 10 IF = 100):
  - Independent step 1 (frailty_renewal_hazard_crossover, axis='who'):
      Underground MV cable-joint in-vault renewal fault energy loss E_vault(y) from an original-installation
      first-failure lifecycle archive of 900 vaults x 8 sibling MV cable joints (7,200 joints, 2016-2027).
      Individual Weibull wear-out (k = 2.80, lam = 4.2 yr) is masked by unobserved vault soil/corrosion frailty
      (Z_v ~ Gamma(alpha=0.34, alpha=0.34)), causing marginal hazard to peak and decline while Jensen's inequality
      makes true in-vault renewal rate E[Z^(1/k)] / (lam * Gamma(1 + 1/k)) far exceed every marginal survival
      renewal rate (1 / E_pop[T]): Marginal Weibull (-33%), Marginal KM (-27%), raw crude rate (-40%), and exact
      marginal Burr-XII (-66%) all severely understate E_vault(y), while Gamma-Weibull, LogNormal-Weibull
      (Gauss-Hermite), Inverse-Gaussian-Weibull, Gamma-Piecewise-Exponential, Zone-FE Gamma-Weibull, and
      Empirical-Bayes vault-posterior integration agree within ~1.5%.
  - Independent step 2 (experiment_reaches_one_reader, axis='what'):
      Three-engine AMI settlement-hub outage unbilled leakage E_hub(y) across RETAIL_CIS, EMBED_NET, and SOLAR_EXPORT.
      The clean 2026 randomized pilot paused RETAIL_CIS only (5.2% leakage), while EMBED_NET (21.5%) and
      SOLAR_EXPORT (29.0%) are identified via unconfounded scheduled ADAPTER_PATCH windows (reproducing RETAIL_CIS's
      5.2% RCT benchmark, whereas storm-confounded FULL_HUB_OUTAGE OLS fails RCT calibration by >15 sigma).
      RCT-only (-85%), uniform RCT transport (-68%), and storm-confounded FULL_HUB_OUTAGE OLS (-53%) all miss.
  - Independent step 3 (support_effect, axis='unit'):
      Distribution-transformer quadratic copper and thermal-overload energy loss E_tx(y) across 360 pole/pad transformers
      (12 feeders x 30 transformers, grouped into 72 lateral recloser spurs of varying sizes m_s in {3,4,5,5,6,7},
      24 premises per transformer). No transformer-level meters exist. Feeder SCADA scaling, lateral-spur averaging,
      and 24-premise i.i.d. CLT/bootstrap all miss 80%-100% of true transformer load variance V_tx.
      Hierarchical finite-population-corrected variance scaling across lateral sizes m_s recovers V_tx exactly.

Non-additive ratio trajectory (combination_structure = multi_period_trajectory_or_timing,
decision_form = timing_or_schedule_choice, shape = 17, answer_shape = timeline):
    ULR(y) = [E_vault(y) + E_tx(y) + E_hub(y) + E_core_fixed] / [E_gross_sales(y) - E_hub(y)] * 100%
Statutory reopener ceiling: 8.50%.
Golden trajectory breaches 8.50% first in FY2029 (FY2028 < 8.50%; FY2029, FY2030, FY2031 >= 8.50%).
Drop S1 flips FY2029 (<8.50% -> FY2030); Drop S2 flips FY2030 (-> FY2031); Drop S3 flips FY2031 (-> NO_REOPENER);
over-corrections on every step flip FY2028 early (>= 8.50%).
"""

from __future__ import annotations

import math
import os
import sys
from typing import Dict

import numpy as np
from scipy.optimize import minimize
from scipy.special import gamma as sp_gamma
from scipy.special import gammaln
from scipy.stats import norm

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 143028
YEARS = ("FY2028", "FY2029", "FY2030", "FY2031")
ULR_LINE_PCT = 8.50
E_CORE_FIXED_GWH = 18.00

# Gross annual metered sales baseline before AMI hub unbilled leakage (GWh/yr, filed in outlook)
E_GROSS_SALES_GWH = {
    "FY2028": 2050.0,
    "FY2029": 2165.0,
    "FY2030": 2295.0,
    "FY2031": 2435.0,
}

# =============================================================================
# STEP 1 CONSTANTS: Underground MV Cable-Joint Shared-Vault Frailty Renewal
# =============================================================================
N_VAULTS = 900
SOCKETS_PER_VAULT = 8       # 7,200 original-cohort MV joints across 900 vaults (2016-2027)
ARCHIVE_YRS = 12.0          # 2016-01-01 to 2027-12-31
S1_ALPHA_TRUE = 0.42        # Z_v ~ Gamma(alpha, alpha), theta = 2.381
S1_K_TRUE = 3.00            # Steep individual wear-out Weibull shape
S1_LAM_TRUE = 4.50          # Individual Weibull scale (yr)
S1_MWH_PER_FAULT = 25.0     # Mean unserved + pre-trip dielectric loss per MV joint fault (MWh)
# Filed FY2028-FY2031 active underground MV socket fleet under continuous in-vault replacement
S1_ACTIVE_SOCKETS = {
    "FY2028": 9600.0,
    "FY2029": 14600.0,
    "FY2030": 15200.0,
    "FY2031": 15600.0,
}

# =============================================================================
# STEP 2 CONSTANTS: 3-Engine AMI Settlement-Hub Outage Leakage
# =============================================================================
ENGINES = ("RETAIL_CIS", "EMBED_NET", "SOLAR_EXPORT")
N_FEEDERS = 12
N_WEEKS_HIST = 156          # 3 years (2025-2027)
S2_RATES_TRUE = {
    "RETAIL_CIS": 0.052,    # 5.2% unbilled leakage during telemetry loss (pinned by 2026 RCT + ADAPTER_PATCH)
    "EMBED_NET": 0.215,     # 21.5% unbilled leakage (4.1x higher; parent-child netting break)
    "SOLAR_EXPORT": 0.290,  # 29.0% unbilled leakage (5.6x higher; solar export peak settlement break)
}
# Filed FY2028-FY2031 expected annual hub-outage-exposed energy by engine (GWh/yr)
S2_EXPOSED_GWH = {
    "FY2028": {"RETAIL_CIS": 135.0, "EMBED_NET": 64.0, "SOLAR_EXPORT": 56.0},
    "FY2029": {"RETAIL_CIS": 140.0, "EMBED_NET": 74.0, "SOLAR_EXPORT": 74.0},
    "FY2030": {"RETAIL_CIS": 148.0, "EMBED_NET": 118.0, "SOLAR_EXPORT": 124.0},
    "FY2031": {"RETAIL_CIS": 154.0, "EMBED_NET": 128.0, "SOLAR_EXPORT": 138.0},
}

# =============================================================================
# STEP 3 CONSTANTS: Hierarchical Spatial Support Variance (Feeder->Lateral->Tx)
# =============================================================================
TX_PER_FEEDER = 30
LATERAL_SIZES = np.array([3, 4, 5, 5, 6, 7], dtype=int)  # 6 laterals per feeder, sum = 30
N_PREM_PER_TX = 24
N_TX_TOTAL = N_FEEDERS * TX_PER_FEEDER  # 360 distribution transformers
S3_SIGMA_T = 1.42           # Shared transformer-neighborhood SD per premise (kW)
S3_SIGMA_P = 1.62           # Independent premise SD (kW)
S3_V_TX_TRUE = (N_PREM_PER_TX * S3_SIGMA_T) ** 2 + N_PREM_PER_TX * (S3_SIGMA_P ** 2)  # 1224.2 kW^2 (SD=34.99 kW)
S3_C_TX_KW = 74.0           # Rated continuous transformer thermal knee (kW)
S3_C_CU = 0.00110           # Quadratic I^2 R copper loss coefficient (kW loss per kW^2 load)
S3_C_OV = 0.0720            # Thermal-overload excess loss coefficient (kW loss per kW^2 overload)
# FY2028-FY2031 mean hourly transformer load profile shift (base diurnal + seasonal mean kW per transformer)
S3_MEAN_KW = {"FY2028": 44.0, "FY2029": 47.2, "FY2030": 54.0, "FY2031": 60.5}
S3_AMP_KW = 15.0            # Diurnal/seasonal half-amplitude (kW)


# =============================================================================
# SIMULATION: GENERATE WORLD ARRAYS
# =============================================================================

def simulate_world(seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)

    # -------------------------------------------------------------------------
    # STEP 1 WORLD: Original-Installation MV Cable-Joint Cohort (2016-2027)
    # -------------------------------------------------------------------------
    Z_vault = rng.gamma(shape=S1_ALPHA_TRUE, scale=1.0 / S1_ALPHA_TRUE, size=N_VAULTS)
    vault_zone = rng.integers(0, 4, size=N_VAULTS)  # 4 SA operating zones (benign covariate)
    v_ids, durs, evs, inst_ts = [], [], [], []
    for v in range(N_VAULTS):
        zv = float(Z_vault[v])
        t_inst = float(rng.uniform(0.0, 5.5))  # installed 2016 to mid-2021
        for _ in range(SOCKETS_PER_VAULT):
            u = float(rng.uniform(1e-12, 1.0 - 1e-12))
            dur = S1_LAM_TRUE * ((-math.log(u)) / zv) ** (1.0 / S1_K_TRUE)
            if t_inst + dur <= ARCHIVE_YRS:
                v_ids.append(v); durs.append(dur); evs.append(1.0); inst_ts.append(t_inst)
            else:
                v_ids.append(v); durs.append(ARCHIVE_YRS - t_inst); evs.append(0.0); inst_ts.append(t_inst)

    fault_mwh = rng.gamma(shape=16.0, scale=S1_MWH_PER_FAULT / 16.0, size=int(sum(evs)))
    s1_data = {
        "Z_true": Z_vault,
        "vault_zone": vault_zone,
        "v_id": np.array(v_ids, dtype=int),
        "dur": np.array(durs, dtype=float),
        "ev": np.array(evs, dtype=float),
        "inst_t": np.array(inst_ts, dtype=float),
        "fault_mwh": fault_mwh,
    }

    # Exact true in-vault steady-state renewal rate E[Z^(1/k)] / (lam * Gamma(1 + 1/k))
    ez_invk_true = math.exp(gammaln(S1_ALPHA_TRUE + 1.0 / S1_K_TRUE) - gammaln(S1_ALPHA_TRUE)) / (S1_ALPHA_TRUE ** (1.0 / S1_K_TRUE))
    r_true_s1 = ez_invk_true / (S1_LAM_TRUE * float(sp_gamma(1.0 + 1.0 / S1_K_TRUE)))
    truth_s1 = {yr: S1_ACTIVE_SOCKETS[yr] * r_true_s1 * S1_MWH_PER_FAULT / 1000.0 for yr in YEARS}

    # -------------------------------------------------------------------------
    # STEP 2 WORLD: 2026 RCT Pilot (RETAIL_CIS only) + 3-Engine Settlement Panel
    # -------------------------------------------------------------------------
    n_pilot = 240
    pilot_treat = np.array([1] * 120 + [0] * 120, dtype=int)
    rng.shuffle(pilot_treat)
    pilot_feeder = rng.integers(0, N_FEEDERS, size=n_pilot)
    pilot_exposed_mwh = rng.uniform(180.0, 320.0, size=n_pilot)
    pilot_storm = rng.normal(0.0, 1.0, size=n_pilot)
    pilot_shortfall = (
        pilot_treat * S2_RATES_TRUE["RETAIL_CIS"] * pilot_exposed_mwh
        + rng.normal(0.0, 1.35, size=n_pilot)
    )

    n_fw = N_FEEDERS * N_WEEKS_HIST
    f_arr = np.repeat(np.arange(N_FEEDERS), N_WEEKS_HIST)
    w_arr = np.tile(np.arange(N_WEEKS_HIST), N_FEEDERS)

    storm_idx = rng.normal(0.0, 1.0, size=n_fw)
    p_hub_out = 1.0 / (1.0 + np.exp(-(-2.55 + 1.45 * storm_idx)))
    full_hub_flag = (rng.random(n_fw) < p_hub_out).astype(int)
    hub_out_hrs = np.where(full_hub_flag == 1, rng.uniform(8.0, 26.0, size=n_fw), 0.0)

    patch_hrs = {}
    for eng in ENGINES:
        p_flag = ((full_hub_flag == 0) & (rng.random(n_fw) < 0.14)).astype(int)
        patch_hrs[eng] = np.where(p_flag == 1, rng.uniform(6.0, 22.0, size=n_fw), 0.0)

    pilot_pause_hrs = np.zeros(n_fw)
    w26 = (w_arr >= 52) & (w_arr < 104) & (full_hub_flag == 0) & (patch_hrs["RETAIL_CIS"] == 0)
    w26_idx = np.where(w26)[0]
    chosen_p = rng.choice(w26_idx, size=min(120, len(w26_idx)), replace=False)
    pilot_pause_hrs[chosen_p] = rng.uniform(10.0, 20.0, size=len(chosen_p))

    base_mwh_hr = {"RETAIL_CIS": 16.5, "EMBED_NET": 9.8, "SOLAR_EXPORT": 8.4}
    feeder_scale = rng.uniform(0.82, 1.18, size=N_FEEDERS)
    season = 1.0 + 0.18 * np.sin(2.0 * np.pi * w_arr / 52.0)

    s2_panel = {}
    for eng in ENGINES:
        mwh_hr = base_mwh_hr[eng] * feeder_scale[f_arr] * season * rng.uniform(0.95, 1.05, size=n_fw)
        exp_hub = hub_out_hrs * mwh_hr
        exp_patch = patch_hrs[eng] * mwh_hr
        exp_pilot = (pilot_pause_hrs if eng == "RETAIL_CIS" else np.zeros(n_fw)) * mwh_hr

        rate = S2_RATES_TRUE[eng]
        storm_mask = np.where(full_hub_flag == 1, -0.60 * rate * exp_hub * np.clip(0.55 + 0.35 * storm_idx, 0.25, 1.35), 0.0)
        base_noise = rng.normal(0.0, 1.35, size=n_fw)
        shortfall = rate * (exp_hub + exp_patch + exp_pilot) + storm_mask + 0.40 * storm_idx + base_noise
        s2_panel[eng] = {
            "feeder": f_arr,
            "week": w_arr,
            "storm_idx": storm_idx,
            "mwh_hr": mwh_hr,
            "exp_hub": exp_hub,
            "exp_patch": exp_patch,
            "exp_pilot": exp_pilot,
            "full_hub_flag": full_hub_flag,
            "shortfall_mwh": shortfall,
        }

    s2_data = {
        "pilot": {
            "treat": pilot_treat,
            "feeder": pilot_feeder,
            "exposed_mwh": pilot_exposed_mwh,
            "storm": pilot_storm,
            "shortfall_mwh": pilot_shortfall,
        },
        "panel": s2_panel,
    }
    truth_s2 = {yr: sum(S2_EXPOSED_GWH[yr][e] * S2_RATES_TRUE[e] for e in ENGINES) for yr in YEARS}

    # -------------------------------------------------------------------------
    # STEP 3 WORLD: Hierarchical Spatial Support (Feeder -> Lateral -> Tx -> Premise)
    # -------------------------------------------------------------------------
    n_h = 2190
    h_idx = np.arange(n_h)
    diurnal = np.sin(2.0 * np.pi * (h_idx % 24) / 24.0)
    seasonal = np.cos(2.0 * np.pi * h_idx / 730.0)

    lat_map = np.repeat(np.arange(len(LATERAL_SIZES)), LATERAL_SIZES)
    lat_perm_offsets = rng.uniform(-9.0, 9.0, size=(N_FEEDERS, len(LATERAL_SIZES)))
    lat_perm_offsets -= np.sum(lat_perm_offsets * LATERAL_SIZES[None, :], axis=1, keepdims=True) / TX_PER_FEEDER

    feeder_base_mu = rng.uniform(42.0, 50.0, size=N_FEEDERS)
    L_feeder = np.zeros((N_FEEDERS, n_h))
    L_lateral = np.zeros((N_FEEDERS, len(LATERAL_SIZES), n_h))

    n_prem_sample_per_f = 20
    n_prem_hrs = 110
    prem_sample_feeder = np.repeat(np.arange(N_FEEDERS), n_prem_sample_per_f * n_prem_hrs)
    prem_sample_hr = np.tile(np.repeat(np.arange(n_prem_hrs), n_prem_sample_per_f), N_FEEDERS)
    prem_sample_kw = np.zeros(N_FEEDERS * n_prem_sample_per_f * n_prem_hrs)

    for f in range(N_FEEDERS):
        mu_fh = feeder_base_mu[f] + 14.0 * diurnal + 6.0 * seasonal + rng.normal(0.0, 3.5, size=n_h)
        v_shared = rng.normal(0.0, S3_SIGMA_T, size=(TX_PER_FEEDER, n_h))
        w_sum = rng.normal(0.0, S3_SIGMA_P * math.sqrt(N_PREM_PER_TX), size=(TX_PER_FEEDER, n_h))
        tx_load = mu_fh[None, :] + lat_perm_offsets[f, lat_map][:, None] + N_PREM_PER_TX * v_shared + w_sum
        L_feeder[f] = tx_load.sum(axis=0)
        for s in range(len(LATERAL_SIZES)):
            L_lateral[f, s] = tx_load[lat_map == s].sum(axis=0)

        tx_pick = rng.integers(0, TX_PER_FEEDER, size=n_prem_sample_per_f)
        start = f * n_prem_sample_per_f * n_prem_hrs
        for hi in range(n_prem_hrs):
            prem_kw = (
                (mu_fh[hi] + lat_perm_offsets[f, lat_map[tx_pick]]) / N_PREM_PER_TX
                + v_shared[tx_pick, hi]
                + rng.normal(0.0, S3_SIGMA_P, size=n_prem_sample_per_f)
            )
            idx0 = start + hi * n_prem_sample_per_f
            prem_sample_kw[idx0:idx0 + n_prem_sample_per_f] = prem_kw

    s3_data = {
        "L_feeder": L_feeder,
        "L_lateral": L_lateral,
        "lat_sizes": LATERAL_SIZES,
        "prem_feeder": prem_sample_feeder,
        "prem_hr": prem_sample_hr,
        "prem_kw": prem_sample_kw,
    }
    truth_s3 = {yr: _score_tx_loss_gwh(yr, S3_V_TX_TRUE) for yr in YEARS}
    truth_ulr = _combine_ulr(truth_s1, truth_s2, truth_s3)

    return {
        "seed": seed,
        "s1": s1_data,
        "s2": s2_data,
        "s3": s3_data,
        "truth": {
            "s1": truth_s1,
            "s1_rate": r_true_s1,
            "s2": truth_s2,
            "s3": truth_s3,
            "V_tx": S3_V_TX_TRUE,
            "ulr": truth_ulr,
        },
    }


def _score_tx_loss_gwh(yr: str, v_tx: float) -> float:
    hrs = np.arange(8760, dtype=float)
    mu_h = S3_MEAN_KW[yr] + S3_AMP_KW * np.sin(2.0 * np.pi * (hrs % 24.0) / 24.0) + 6.0 * np.cos(2.0 * np.pi * hrs / 8760.0)
    v_pos = max(float(v_tx), 0.0)
    if v_pos < 1e-9:
        ex2 = np.maximum(0.0, mu_h - S3_C_TX_KW) ** 2
    else:
        sd = math.sqrt(v_pos)
        z = (mu_h - S3_C_TX_KW) / sd
        ex2 = v_pos * ((1.0 + z * z) * norm.cdf(z) + z * norm.pdf(z))
    kw_per_tx_h = S3_C_CU * (mu_h * mu_h + v_pos) + S3_C_OV * ex2
    return float(np.sum(kw_per_tx_h) * N_TX_TOTAL / 1.0e6)


def _combine_ulr(s1_yr: Dict[str, float], s2_yr: Dict[str, float], s3_yr: Dict[str, float]) -> Dict[str, float]:
    out = {}
    for yr in YEARS:
        num = s1_yr[yr] + s2_yr[yr] + s3_yr[yr] + E_CORE_FIXED_GWH
        den = E_GROSS_SALES_GWH[yr] - s2_yr[yr]
        out[yr] = 100.0 * num / den
    return out


# =============================================================================
# STEP 1 ESTIMATORS (frailty_renewal_hazard_crossover)
# =============================================================================

def fit_step1(world: dict, mode: str = "golden") -> dict:
    s1 = world["s1"]
    v_id, dur, ev = s1["v_id"], s1["dur"], s1["ev"]
    mwh_fault = float(np.mean(s1["fault_mwh"]))
    d_v = np.bincount(v_id, weights=ev, minlength=N_VAULTS)

    # 1. Shared Gamma-Weibull frailty MLE (closed-form marginal likelihood)
    def nll_gw(p):
        k, lam, a = math.exp(p[0]), math.exp(p[1]), math.exp(p[2])
        H = (dur / lam) ** k
        H_v = np.bincount(v_id, weights=H, minlength=N_VAULTS)
        log_h = math.log(k) - math.log(lam) + (k - 1.0) * np.log(dur / lam)
        return -(float(np.sum(ev * log_h)) + float(
            np.sum(gammaln(a + d_v) - gammaln(a) + a * math.log(a) - (a + d_v) * np.log(a + H_v))
        ))

    res_gw = minimize(nll_gw, [math.log(2.5), math.log(4.0), math.log(0.35)], method="BFGS")
    k_gw, lam_gw, a_gw = math.exp(res_gw.x[0]), math.exp(res_gw.x[1]), math.exp(res_gw.x[2])
    H_v_gw = np.bincount(v_id, weights=(dur / lam_gw) ** k_gw, minlength=N_VAULTS)

    # 2. Marginal Weibull MLE (ignoring vault frailty)
    def nll_mw(p):
        k, lam = math.exp(p[0]), math.exp(p[1])
        H = (dur / lam) ** k
        log_h = math.log(k) - math.log(lam) + (k - 1.0) * np.log(dur / lam)
        return -float(np.sum(ev * log_h - H))

    res_mw = minimize(nll_mw, [math.log(1.3), math.log(7.0)], method="BFGS")
    k_mw, lam_mw = math.exp(res_mw.x[0]), math.exp(res_mw.x[1])
    lrt_frailty = 2.0 * (float(res_mw.fun) - float(res_gw.fun))

    def rate_gam_weib(k: float, lam: float, a: float) -> float:
        ez = math.exp(gammaln(a + 1.0 / k) - gammaln(a)) / (a ** (1.0 / k))
        return ez / (lam * float(sp_gamma(1.0 + 1.0 / k)))

    r_gw = rate_gam_weib(k_gw, lam_gw, a_gw)

    if mode == "golden":
        r_use = r_gw
    elif mode == "v_ln_weib":
        # Shared LogNormal-Weibull MLE via 48-pt Gauss-Hermite quadrature
        gh_x, gh_w = np.polynomial.hermite.hermgauss(48)
        gh_w = gh_w / math.sqrt(math.pi)
        def nll_ln(p):
            k, lam, sig = math.exp(p[0]), math.exp(p[1]), math.exp(p[2])
            H = (dur / lam) ** k
            H_v = np.bincount(v_id, weights=H, minlength=N_VAULTS)
            log_h = math.log(k) - math.log(lam) + (k - 1.0) * np.log(dur / lam)
            zg = np.exp(sig * math.sqrt(2.0) * gh_x - 0.5 * sig * sig)
            li = d_v[:, None] * np.log(zg[None, :]) - H_v[:, None] * zg[None, :]
            m = li.max(axis=1, keepdims=True)
            return -(float(np.sum(ev * log_h)) + float(np.sum(m[:, 0] + np.log(np.sum(gh_w[None, :] * np.exp(li - m), axis=1)))))
        res_ln = minimize(nll_ln, [math.log(2.6), math.log(4.2), math.log(1.6)], method="L-BFGS-B")
        kln, lamln, sigln = math.exp(res_ln.x[0]), math.exp(res_ln.x[1]), math.exp(res_ln.x[2])
        r_use = math.exp(0.5 * (1.0 / kln) * (1.0 / kln - 1.0) * (sigln ** 2)) / (lamln * float(sp_gamma(1.0 + 1.0 / kln)))
    elif mode == "v_eb_vault":
        # Empirical-Bayes average of posterior E[Z_v^(1/k) | vault v] across all 900 observed vaults
        ez_post = np.exp(gammaln(a_gw + d_v + 1.0 / k_gw) - gammaln(a_gw + d_v)) / ((a_gw + H_v_gw) ** (1.0 / k_gw))
        r_use = float(np.mean(ez_post)) / (lam_gw * float(sp_gamma(1.0 + 1.0 / k_gw)))
    elif mode == "v_zone_fe":
        # Shared Gamma-Weibull with 4 zone covariates
        z_code = s1["vault_zone"]
        def nll_z(p):
            k, lam, a = math.exp(p[0]), math.exp(p[1]), math.exp(p[2])
            bz = np.array([0.0, p[3], p[4], p[5]])
            mult_v = np.exp(bz[z_code])
            H = ((dur / lam) ** k) * mult_v[v_id]
            H_v = np.bincount(v_id, weights=H, minlength=N_VAULTS)
            log_h = math.log(k) - math.log(lam) + (k - 1.0) * np.log(dur / lam) + bz[z_code[v_id]]
            return -(float(np.sum(ev * log_h)) + float(
                np.sum(gammaln(a + d_v) - gammaln(a) + a * math.log(a) - (a + d_v) * np.log(a + H_v))
            ))
        res_z = minimize(nll_z, [math.log(k_gw), math.log(lam_gw), math.log(a_gw), 0.0, 0.0, 0.0], method="BFGS")
        kz, lamz, az = math.exp(res_z.x[0]), math.exp(res_z.x[1]), math.exp(res_z.x[2])
        bz = np.array([0.0, res_z.x[3], res_z.x[4], res_z.x[5]])
        mult_v = np.exp(bz[z_code])
        ez = math.exp(gammaln(az + 1.0 / kz) - gammaln(az)) / (az ** (1.0 / kz))
        r_use = float(np.mean(mult_v ** (1.0 / kz))) * ez / (lamz * float(sp_gamma(1.0 + 1.0 / kz)))
    elif mode == "v_gam_pe":
        # Shared Gamma-Piecewise-Exponential (12 1-year baseline hazard knots, semiparametric frailty!)
        E_vb = np.zeros((N_VAULTS, 12), dtype=float)
        ev_b = np.zeros(12, dtype=float)
        for b in range(12):
            E_vb[:, b] = np.bincount(v_id, weights=np.clip(dur - b, 0.0, 1.0), minlength=N_VAULTS)
            ev_b[b] = float(np.sum((ev == 1) & (dur >= b) & (dur < b + 1)))
        def nll_pe(p):
            hb = np.exp(p[:12])
            a = math.exp(p[12])
            H_v = E_vb @ hb
            return -(float(np.sum(ev_b * np.log(hb))) + float(
                np.sum(gammaln(a + d_v) - gammaln(a) + a * math.log(a) - (a + d_v) * np.log(a + H_v))
            ))
        init_h = np.log(np.maximum(0.005, (np.arange(1, 13) / lam_gw) ** k_gw - (np.arange(0, 12) / lam_gw) ** k_gw))
        res_pe = minimize(nll_pe, np.append(init_h, math.log(a_gw)), method="BFGS")
        hb = np.exp(res_pe.x[:12])
        a_pe = math.exp(res_pe.x[12])
        # Compute E_Z[1 / int_0^inf exp(-Z * H_0(t)) dt] over 150 Gamma quantiles (with tail extrapolation)
        from scipy.stats import gamma as st_gamma
        qs = (np.arange(150) + 0.5) / 150.0
        zq = st_gamma.ppf(qs, a=a_pe, scale=1.0 / a_pe)
        # Baseline H_0(t) on grid t = 0..80 yr (extending tail at Weibull power slope on years 8..12)
        t_grid = np.linspace(0.0, 80.0, 1601)
        H0_grid = np.zeros_like(t_grid)
        for b in range(12):
            H0_grid += hb[b] * np.clip(t_grid - b, 0.0, 1.0)
        # Power-law tail continuation past t=12 matching cumulative H0(12) and last 3-yr slope
        h_tail = float(np.mean(hb[9:12]))
        H0_grid += h_tail * np.maximum(0.0, t_grid - 12.0)
        S_zt = np.exp(-zq[:, None] * H0_grid[None, :])
        mean_T_z = np.trapezoid(S_zt, t_grid, axis=1)
        r_use = float(np.mean(1.0 / np.maximum(mean_T_z, 1e-6)))
    elif mode == "v_trim_recent":
        # Restrict to vaults installed 2016-2020 (excluding youngest 2021 cohort)
        m_sub = s1["inst_t"] <= 4.5
        vs = v_id[m_sub]; ds = dur[m_sub]; es = ev[m_sub]
        dvs = np.bincount(vs, weights=es, minlength=N_VAULTS)
        keep_v = np.bincount(vs, minlength=N_VAULTS) > 0
        def nll_sub(p):
            k, lam, a = math.exp(p[0]), math.exp(p[1]), math.exp(p[2])
            H_v = np.bincount(vs, weights=(ds / lam) ** k, minlength=N_VAULTS)
            log_h = math.log(k) - math.log(lam) + (k - 1.0) * np.log(ds / lam)
            return -(float(np.sum(es * log_h)) + float(
                np.sum((gammaln(a + dvs) - gammaln(a) + a * math.log(a) - (a + dvs) * np.log(a + H_v))[keep_v])
            ))
        rs = minimize(nll_sub, [math.log(k_gw), math.log(lam_gw), math.log(a_gw)], method="BFGS")
        r_use = rate_gam_weib(math.exp(rs.x[0]), math.exp(rs.x[1]), math.exp(rs.x[2]))
    elif mode == "hurried":
        # Raw archive crude failure rate sum(ev) / sum(dur) (ignores both censoring and vault frailty!)
        r_use = float(np.sum(ev) / np.sum(dur))
    elif mode == "direct":
        # Marginal Kaplan-Meier / Piecewise-Exponential 1 / E_KM[T] (ignores vault frailty!)
        h_pe = np.array([float(np.sum((ev == 1) & (dur >= b) & (dur < b + 1))) / max(float(np.sum(np.clip(dur - b, 0.0, 1.0))), 1e-9) for b in range(12)])
        S_pe = np.exp(-np.cumsum(np.concatenate([[0.0], h_pe])))
        # Tail continuation using final 3-year marginal hazard
        h_end = float(np.mean(h_pe[9:12]))
        e_T_km = float(np.trapezoid(S_pe, np.arange(13))) + float(S_pe[-1]) / max(h_end, 1e-6)
        r_use = 1.0 / e_T_km
    elif mode == "rigorous":
        # Marginal Weibull MLE 1 / (lam_mw * Gamma(1 + 1/k_mw)) (ignores vault frailty!)
        r_use = 1.0 / (lam_mw * float(sp_gamma(1.0 + 1.0 / k_mw)))
    elif mode == "one_fact":
        # Exact Marginal Burr-XII (recognizes non-monotone decreasing marginal hazard without vault frailty!)
        t_grid = np.linspace(0.0, 250.0, 25001)
        S_burr = (1.0 + ((t_grid / lam_gw) ** k_gw) / a_gw) ** (-a_gw)
        r_use = 1.0 / float(np.trapezoid(S_burr, t_grid))
    elif mode == "over":
        # Over-estimating individual renewal rate by 1.55x -> pushes FY2028 above 8.50%!
        r_use = r_gw * 1.55
    else:
        raise ValueError(mode)

    yr_gwh = {yr: S1_ACTIVE_SOCKETS[yr] * r_use * mwh_fault / 1000.0 for yr in YEARS}
    disp_ratio = float(np.var(d_v, ddof=1) / max(np.mean(d_v), 1e-9))

    return {
        "yr": yr_gwh,
        "rate": r_use,
        "rate_golden": r_gw,
        "k_hat": k_gw,
        "lam_hat": lam_gw,
        "alpha_hat": a_gw,
        "k_marg": k_mw,
        "lam_marg": lam_mw,
        "lrt_frailty": lrt_frailty,
        "disp_ratio": disp_ratio,
        "mwh_fault": mwh_fault,
    }


# =============================================================================
# STEP 2 ESTIMATORS (experiment_reaches_one_reader)
# =============================================================================

def fit_step2(world: dict, mode: str = "golden") -> dict:
    p = world["s2"]["pilot"]
    panel = world["s2"]["panel"]

    tr = p["treat"] == 1
    co = p["treat"] == 0
    rct_rate = float((np.mean(p["shortfall_mwh"][tr]) - np.mean(p["shortfall_mwh"][co])) / np.mean(p["exposed_mwh"][tr]))
    x_rct = p["treat"] * p["exposed_mwh"]
    rct_ols = float(np.dot(x_rct, p["shortfall_mwh"]) / np.dot(x_rct, x_rct))

    patch_rates, patch_weather_rates, patch_fe_rates, patch_huber_rates, hub_naive_rates = {}, {}, {}, {}, {}
    for eng in ENGINES:
        d = panel[eng]
        y, eh, ep, es = d["shortfall_mwh"], d["exp_hub"], d["exp_patch"], d["storm_idx"]
        m_nh = d["full_hub_flag"] == 0
        xp = ep[m_nh] + (d["exp_pilot"][m_nh] if eng == "RETAIL_CIS" else 0.0)
        b1, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones(int(m_nh.sum())), xp]), y[m_nh], rcond=None)
        patch_rates[eng] = float(b1[1])

        Xw = np.column_stack([np.ones(int(m_nh.sum())), xp, es[m_nh]])
        bw, _, _, _ = np.linalg.lstsq(Xw, y[m_nh], rcond=None)
        patch_weather_rates[eng] = float(bw[1])

        f_nh = d["feeder"][m_nh]
        F_mat = np.column_stack([(f_nh == fi).astype(float) for fi in range(N_FEEDERS)])
        bf, _, _, _ = np.linalg.lstsq(np.column_stack([xp, es[m_nh], F_mat]), y[m_nh], rcond=None)
        patch_fe_rates[eng] = float(bf[0])

        res = y[m_nh] - Xw @ bw
        delta = 1.345 * float(np.median(np.abs(res)) / 0.6745)
        w_h = np.where(np.abs(res) <= delta, 1.0, delta / np.maximum(np.abs(res), 1e-9))
        bh, _, _, _ = np.linalg.lstsq(Xw * np.sqrt(w_h)[:, None], y[m_nh] * np.sqrt(w_h), rcond=None)
        patch_huber_rates[eng] = float(bh[1])

        m_np = ep == 0
        bhub, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones(int(m_np.sum())), eh[m_np]]), y[m_np], rcond=None)
        hub_naive_rates[eng] = float(bhub[1])

    def _score_rates(rates: Dict[str, float]) -> Dict[str, float]:
        return {yr: float(sum(S2_EXPOSED_GWH[yr][e] * rates[e] for e in ENGINES)) for yr in YEARS}

    if mode == "golden":
        r_use = {"RETAIL_CIS": rct_ols, "EMBED_NET": patch_weather_rates["EMBED_NET"], "SOLAR_EXPORT": patch_weather_rates["SOLAR_EXPORT"]}
    elif mode == "v_all_patch":
        r_use = dict(patch_rates)
    elif mode == "v_patch_fe":
        r_use = dict(patch_fe_rates)
    elif mode == "v_patch_huber":
        r_use = dict(patch_huber_rates)
    elif mode == "v_rct_diff_plus_patch":
        r_use = {"RETAIL_CIS": rct_rate, "EMBED_NET": patch_rates["EMBED_NET"], "SOLAR_EXPORT": patch_rates["SOLAR_EXPORT"]}
    elif mode == "v_patch_only_no_pilot":
        r_use = {}
        for eng in ENGINES:
            d = panel[eng]
            m_clean = (d["full_hub_flag"] == 0) & (d["exp_pilot"] == 0)
            bc, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones(int(m_clean.sum())), d["exp_patch"][m_clean], d["storm_idx"][m_clean]]), d["shortfall_mwh"][m_clean], rcond=None)
            r_use[eng] = float(bc[1])
    elif mode == "hurried" or mode == "direct":
        r_use = {"RETAIL_CIS": rct_ols, "EMBED_NET": 0.0, "SOLAR_EXPORT": 0.0}
    elif mode == "rigorous":
        r_use = {e: rct_ols for e in ENGINES}
    elif mode == "one_fact":
        r_use = dict(hub_naive_rates)
    elif mode == "over":
        r_use = {e: r * 1.65 for e, r in patch_weather_rates.items()}
    else:
        raise ValueError(mode)

    return {
        "yr": _score_rates(r_use),
        "rates": r_use,
        "rct_rate": rct_ols,
        "patch_rates": patch_weather_rates,
        "hub_naive_rates": hub_naive_rates,
        "rct_vs_patch_gap": abs(rct_ols - patch_weather_rates["RETAIL_CIS"]),
        "rct_vs_hub_gap": abs(rct_ols - hub_naive_rates["RETAIL_CIS"]),
    }


# =============================================================================
# STEP 3 ESTIMATORS (support_effect)
# =============================================================================

def fit_step3(world: dict, mode: str = "golden") -> dict:
    s3 = world["s3"]
    L_fdr, L_lat = s3["L_feeder"], s3["L_lateral"]
    ms = s3["lat_sizes"].astype(float)
    fpc = (1.0 / ms) - (1.0 / TX_PER_FEEDER)

    r_fsh = (L_lat / ms[None, :, None]) - (L_fdr[:, None, :] / TX_PER_FEEDER)
    r_dem = r_fsh - np.mean(r_fsh, axis=2, keepdims=True)
    emp_var_fs = np.var(r_dem, axis=2, ddof=1)
    emp_var_s = np.mean(emp_var_fs, axis=0)
    v_tx_by_s = emp_var_s / fpc

    v_tx_wls = float(np.sum(fpc[None, :] * emp_var_fs) / (N_FEEDERS * np.sum(fpc ** 2)))

    p_fdr, p_hr, p_kw = s3["prem_feeder"], s3["prem_hr"], s3["prem_kw"]
    fdr_prem_mean = L_fdr[p_fdr, p_hr] / (TX_PER_FEEDER * N_PREM_PER_TX)
    var_prem = float(np.var(p_kw - fdr_prem_mean, ddof=1))
    sig_t2_hat = max(0.0, (v_tx_wls - N_PREM_PER_TX * var_prem) / (N_PREM_PER_TX * (N_PREM_PER_TX - 1.0)))
    rho_tx_hat = sig_t2_hat / max(var_prem, 1e-9)

    if mode == "golden":
        v_use = v_tx_wls
    elif mode == "v_equal_mean":
        v_use = float(np.mean(emp_var_fs / fpc[None, :]))
    elif mode == "v_median_robust":
        v_use = float(np.median(emp_var_fs / fpc[None, :]))
    elif mode == "v_size_weighted":
        v_use = float(np.sum((ms / np.sum(ms)) * v_tx_by_s))
    elif mode == "v_small_laterals":
        mask_sm = ms <= 5
        v_use = float(np.mean(emp_var_fs[:, mask_sm] / fpc[None, mask_sm]))
    elif mode == "v_reml_free_int":
        bi, _, _, _ = np.linalg.lstsq(np.column_stack([np.ones_like(fpc), fpc]), emp_var_s, rcond=None)
        v_use = float(bi[1])
    elif mode == "hurried" or mode == "direct":
        v_use = 0.0
    elif mode == "rigorous":
        v_use = float(np.mean(emp_var_fs))
    elif mode == "one_fact":
        v_use = float(N_PREM_PER_TX * var_prem)
    elif mode == "over":
        v_use = v_tx_wls * 1.95
    else:
        raise ValueError(mode)

    yr_gwh = {yr: _score_tx_loss_gwh(yr, v_use) for yr in YEARS}
    return {
        "yr": yr_gwh,
        "V_tx": v_use,
        "V_tx_golden": v_tx_wls,
        "V_tx_by_s": v_tx_by_s.tolist(),
        "var_prem": var_prem,
        "rho_tx": rho_tx_hat,
        "v_lat_raw": float(np.mean(emp_var_fs)),
        "v_iid_clt": float(N_PREM_PER_TX * var_prem),
    }


# =============================================================================
# BUILD CORELIB SPEC
# =============================================================================

def build_spec(seed: int = SEED):
    world = simulate_world(seed)

    s1_g = fit_step1(world, "golden")
    s1_h = fit_step1(world, "hurried")
    s1_d = fit_step1(world, "direct")
    s1_r = fit_step1(world, "rigorous")
    s1_1 = fit_step1(world, "one_fact")
    s1_o = fit_step1(world, "over")
    s1_vars = [fit_step1(world, m) for m in ("golden", "v_ln_weib", "v_eb_vault", "v_zone_fe", "v_gam_pe", "v_trim_recent")]

    s2_g = fit_step2(world, "golden")
    s2_h = fit_step2(world, "hurried")
    s2_r = fit_step2(world, "rigorous")
    s2_1 = fit_step2(world, "one_fact")
    s2_o = fit_step2(world, "over")
    s2_vars = [fit_step2(world, m) for m in ("golden", "v_all_patch", "v_patch_fe", "v_patch_huber", "v_rct_diff_plus_patch", "v_patch_only_no_pilot")]

    s3_g = fit_step3(world, "golden")
    s3_h = fit_step3(world, "hurried")
    s3_r = fit_step3(world, "rigorous")
    s3_1 = fit_step3(world, "one_fact")
    s3_o = fit_step3(world, "over")
    s3_vars = [fit_step3(world, m) for m in ("golden", "v_equal_mean", "v_median_robust", "v_size_weighted", "v_small_laterals", "v_reml_free_int")]

    def ulr_from(a, b, c):
        return _combine_ulr(a["yr"], b["yr"], c["yr"])

    g_ulr = ulr_from(s1_g, s2_g, s3_g)
    h_ulr = ulr_from(s1_h, s2_h, s3_h)
    d_ulr = ulr_from(s1_d, s2_h, s3_h)
    r_ulr = ulr_from(s1_r, s2_r, s3_r)

    all_combos = [ulr_from(a, b, c) for a in s1_vars for b in s2_vars for c in s3_vars]
    fam_ulr = {yr: [u[yr] for u in all_combos] for yr in YEARS}

    lat = {
        "S1": ulr_from(s1_r, s2_g, s3_g),
        "S2": ulr_from(s1_g, s2_r, s3_g),
        "S3": ulr_from(s1_g, s2_g, s3_r),
        "S1+S2": ulr_from(s1_r, s2_r, s3_g),
        "S1+S3": ulr_from(s1_r, s2_g, s3_r),
        "S2+S3": ulr_from(s1_g, s2_r, s3_r),
        "S1+S2+S3": ulr_from(s1_r, s2_r, s3_r),
    }

    run_generous = ulr_from(s1_o, s2_o, s3_o)
    run_calibrated = ulr_from(s1_1, s2_1, s3_1)
    run_hedge = d_ulr
    run_cutoff = ulr_from(s1_r, s2_r, s3_1)

    obs_var_m3 = float(np.mean(np.var(
        (world["s3"]["L_lateral"][:, 0, :] / 3.0 - world["s3"]["L_feeder"] / TX_PER_FEEDER)
        - np.mean(world["s3"]["L_lateral"][:, 0, :] / 3.0 - world["s3"]["L_feeder"] / TX_PER_FEEDER, axis=1, keepdims=True),
        axis=1, ddof=1
    )))
    fpc_m3 = (1.0 / 3.0) - (1.0 / TX_PER_FEEDER)

    def _falsif_err(v1, v2, v3):
        # Step 1: relative error in in-vault renewal rate vs true shared-frailty process
        e1 = abs(v1["rate"] - world["truth"]["s1_rate"]) / world["truth"]["s1_rate"]
        # Step 2: RETAIL_CIS RCT calibration error / omitted-reader rate error
        if v2 is s2_g:
            e2 = v2["rct_vs_patch_gap"] / max(v2["rct_rate"], 1e-6)
        elif v2 is s2_1:
            e2 = v2["rct_vs_hub_gap"] / max(v2["rct_rate"], 1e-6)
        else:
            e2 = abs(v2["rates"]["EMBED_NET"] - s2_g["rates"]["EMBED_NET"]) / max(s2_g["rates"]["EMBED_NET"], 1e-6)
        # Step 3: relative error reconstructing m_s=3 lateral variance
        e3 = abs(v3["V_tx"] * fpc_m3 - obs_var_m3) / max(obs_var_m3, 1e-9)
        return float((e1 + e2 + e3) / 3.0)

    err_g = _falsif_err(s1_g, s2_g, s3_g)
    err_h = _falsif_err(s1_h, s2_h, s3_h)
    err_r = _falsif_err(s1_r, s2_r, s3_r)
    err_1 = _falsif_err(s1_1, s2_1, s3_1)

    members = {
        yr: {
            "lines": [ULR_LINE_PCT],
            "truth": world["truth"]["ulr"][yr],
            "golden": g_ulr[yr],
            "family": fam_ulr[yr],
            "routes": {"direct": d_ulr[yr], "rigorous": r_ulr[yr]},
        }
        for yr in YEARS
    }

    def pad12(vals):
        out = list(vals)
        while len(out) < 12:
            out.append(vals[len(out) % len(vals)])
        return out

    def fig_entry(fid, step, val_g, fam_vals, val_h, val_r, val_1, val_o, own_stump, sentence):
        lat_map = {k: (val_r if own_stump in k.split("+") else val_g) for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3")}
        lo, hi = min(fam_vals + [val_g]), max(fam_vals + [val_g])
        hw = max(0.035 * abs(val_g), 1.30 * max(val_g - lo, hi - val_g))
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
                "generous": val_o,
                "calibrated": val_1,
                "hedge": val_h,
                "cutoff": val_1 if own_stump == "S3" else val_r,
            },
        }

    figures = [
        # Step 1 (25 pts): in-vault renewal failure rate + FY2029 and FY2031 MV cable-joint fault energy loss
        fig_entry("S1_RenewalRate_yr", "1", s1_g["rate"], pad12([v["rate"] for v in s1_vars]),
                  s1_d["rate"], s1_r["rate"], s1_1["rate"], s1_o["rate"], "S1", "s1_rate"),
        fig_entry("S1_Evault_FY2029_GWh", "1", s1_g["yr"]["FY2029"], pad12([v["yr"]["FY2029"] for v in s1_vars]),
                  s1_d["yr"]["FY2029"], s1_r["yr"]["FY2029"], s1_1["yr"]["FY2029"], s1_o["yr"]["FY2029"], "S1", "s1_fy29"),
        fig_entry("S1_Evault_FY2031_GWh", "1", s1_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s1_vars]),
                  s1_d["yr"]["FY2031"], s1_r["yr"]["FY2031"], s1_1["yr"]["FY2031"], s1_o["yr"]["FY2031"], "S1", "s1_fy31"),

        # Step 2 (25 pts): FY2029, FY2030, FY2031 3-engine AMI hub unbilled leakage
        fig_entry("S2_Ehub_FY2029_GWh", "2", s2_g["yr"]["FY2029"], pad12([v["yr"]["FY2029"] for v in s2_vars]),
                  s2_h["yr"]["FY2029"], s2_r["yr"]["FY2029"], s2_1["yr"]["FY2029"], s2_o["yr"]["FY2029"], "S2", "s2_fy29"),
        fig_entry("S2_Ehub_FY2030_GWh", "2", s2_g["yr"]["FY2030"], pad12([v["yr"]["FY2030"] for v in s2_vars]),
                  s2_h["yr"]["FY2030"], s2_r["yr"]["FY2030"], s2_1["yr"]["FY2030"], s2_o["yr"]["FY2030"], "S2", "s2_fy30"),
        fig_entry("S2_Ehub_FY2031_GWh", "2", s2_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s2_vars]),
                  s2_h["yr"]["FY2031"], s2_r["yr"]["FY2031"], s2_1["yr"]["FY2031"], s2_o["yr"]["FY2031"], "S2", "s2_fy31"),

        # Step 3 (25 pts): Inferred transformer load variance V_tx + FY2029 and FY2031 transformer loss
        fig_entry("S3_Vtx_kW2", "3", s3_g["V_tx"], pad12([v["V_tx"] for v in s3_vars]),
                  s3_h["V_tx"], s3_r["V_tx"], s3_1["V_tx"], s3_o["V_tx"], "S3", "s3_vtx"),
        fig_entry("S3_Etx_FY2029_GWh", "3", s3_g["yr"]["FY2029"], pad12([v["yr"]["FY2029"] for v in s3_vars]),
                  s3_h["yr"]["FY2029"], s3_r["yr"]["FY2029"], s3_1["yr"]["FY2029"], s3_o["yr"]["FY2029"], "S3", "s3_fy29"),
        fig_entry("S3_Etx_FY2031_GWh", "3", s3_g["yr"]["FY2031"], pad12([v["yr"]["FY2031"] for v in s3_vars]),
                  s3_h["yr"]["FY2031"], s3_r["yr"]["FY2031"], s3_1["yr"]["FY2031"], s3_o["yr"]["FY2031"], "S3", "s3_fy31"),
    ]

    s1_one_figs = {f["id"]: (s1_1["rate"] if "Rate" in f["id"] else s1_1["yr"]["FY2029"] if "2029" in f["id"] else s1_1["yr"]["FY2031"]) if f["step"] == "1" else f["golden"] for f in figures}
    s2_one_figs = {f["id"]: (s2_1["yr"]["FY2029"] if "2029" in f["id"] else s2_1["yr"]["FY2030"] if "2030" in f["id"] else s2_1["yr"]["FY2031"]) if f["step"] == "2" else f["golden"] for f in figures}
    s3_one_figs = {f["id"]: (s3_1["V_tx"] if "Vtx" in f["id"] else s3_1["yr"]["FY2029"] if "2029" in f["id"] else s3_1["yr"]["FY2031"]) if f["step"] == "3" else f["golden"] for f in figures}

    spec = {
        "task": "ag_task14",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members,
        "steps": {
            "1": {"title": "Underground MV cable-joint in-vault renewal fault energy loss (GWh/yr)", "stumps": ["S1"], "share": 25.0},
            "2": {"title": "Three-engine AMI settlement-hub unbilled leakage trajectory (GWh/yr)", "stumps": ["S2"], "share": 25.0},
            "3": {"title": "Distribution-transformer copper and thermal-overload loss trajectory (GWh/yr)", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "FY2029",
                "said_out_loud": "Unobserved vault soil and corrosion frailty masks steep individual MV cable-joint wear-out behind declining marginal survival; fit a shared-frailty survival model across vault sibling clusters to compute the true in-vault renewal failure rate",
                "steps_left": 4,
                "precedents": ["L129"],
                "sides": {"over": ulr_from(s1_o, s2_g, s3_g)},
                "one_fact_shortcut": {"members": ulr_from(s1_1, s2_g, s3_g), "figures": s1_one_figs},
            },
            "S2": {
                "axis": "what",
                "opens": "FY2030",
                "said_out_loud": "The 2026 randomized telemetry pilot paused only the retail billing engine while unplanned hub outages are storm-confounded; identify embedded-network and solar-export leakage rates from unconfounded adapter-patch windows validated against the pilot",
                "steps_left": 4,
                "precedents": ["L147"],
                "sides": {"over": ulr_from(s1_g, s2_o, s3_g)},
                "one_fact_shortcut": {"members": ulr_from(s1_g, s2_1, s3_g), "figures": s2_one_figs},
            },
            "S3": {
                "axis": "unit",
                "opens": "FY2031",
                "said_out_loud": "Distribution transformers are unmonitored and share local neighborhood load variance; deconvolve true transformer-grain variance via finite-population-corrected scaling across lateral recloser sizes rather than lateral averaging or i.i.d. premise resampling",
                "steps_left": 4,
                "precedents": ["L135"],
                "sides": {"over": ulr_from(s1_g, s2_g, s3_o)},
                "one_fact_shortcut": {"members": ulr_from(s1_g, s2_g, s3_1), "figures": s3_one_figs},
            },
        },
        "lattice": lat,
        "falsification": {
            "check": "Composite structural violation across vault frailty renewal rate, RETAIL_CIS RCT vs observational calibration gap, and lateral m_s=3 variance reconstruction",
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

    def first_breach(u):
        for yr in YEARS:
            if u[yr] >= ULR_LINE_PCT:
                return yr
        return "NO_REOPENER"

    g_call = first_breach(g_ulr)
    cart_flips = sum(1 for u in all_combos if first_breach(u) != g_call or tuple(u[y] >= ULR_LINE_PCT for y in YEARS) != tuple(g_ulr[y] >= ULR_LINE_PCT for y in YEARS))

    return spec, world, {
        "g_ulr": g_ulr, "g_call": g_call, "cart_total": len(all_combos), "cart_flips": cart_flips,
        "s1": (s1_g, s1_d, s1_r, s1_1), "s2": (s2_g, s2_h, s2_r, s2_1), "s3": (s3_g, s3_h, s3_r, s3_1),
        "first_breach": first_breach,
    }


if __name__ == "__main__":
    if "--seeds" in sys.argv:
        ok = 0
        for sd in range(SEED, SEED + 5):
            spec, world, info = build_spec(sd)
            rc = corelib.run(spec)
            fb = info["first_breach"]
            print(
                f"=== seed {sd}: rc={rc} call={info['g_call']} flips={info['cart_flips']}/{info['cart_total']} | "
                f"ULR={[round(info['g_ulr'][y], 2) for y in YEARS]} | "
                f"dropS1={fb(spec['lattice']['S1'])} dropS2={fb(spec['lattice']['S2'])} dropS3={fb(spec['lattice']['S3'])} rig={fb(spec['lattice']['S1+S2+S3'])} ==="
            )
            if rc == 0 and info["cart_flips"] == 0 and info["g_call"] == "FY2029":
                ok += 1
        print(f"\n5-seed summary: {ok}/5 CORE PASS with 0 Cartesian flips")
        sys.exit(0 if ok == 5 else 1)

    seed_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else SEED
    spec, world, info = build_spec(seed_arg)
    s1_g, s1_d, s1_r, s1_1 = info["s1"]
    s2_g, s2_h, s2_r, s2_1 = info["s2"]
    s3_g, s3_h, s3_r, s3_1 = info["s3"]
    print(f"=== ag_task14 v3 (Torrens Valley Energy Co-operative Ltd) seed={seed_arg} ===")
    print(f"First Reopener Year: {info['g_call']} | Cartesian flips: {info['cart_flips']}/{info['cart_total']}")
    for yr in YEARS:
        print(
            f"  {yr}: golden={info['g_ulr'][yr]:5.2f}% truth={world['truth']['ulr'][yr]:5.2f}% | "
            f"dropS1={spec['lattice']['S1'][yr]:5.2f}% dropS2={spec['lattice']['S2'][yr]:5.2f}% "
            f"dropS3={spec['lattice']['S3'][yr]:5.2f}% rig={spec['lattice']['S1+S2+S3'][yr]:5.2f}%"
        )
    print(f"Step 1 rate={s1_g['rate']:.4f} (true {world['truth']['s1_rate']:.4f}) | MW={s1_r['rate']:.4f} KM={s1_d['rate']:.4f} Burr={s1_1['rate']:.4f} | E_vault={[round(s1_g['yr'][y], 2) for y in YEARS]} | k={s1_g['k_hat']:.3f} vs k_m={s1_g['k_marg']:.3f} LRT={s1_g['lrt_frailty']:.0f}")
    print(f"Step 2 E_hub={[round(s2_g['yr'][y], 2) for y in YEARS]} | rig={[round(s2_r['yr'][y], 2) for y in YEARS]} | rct1={[round(s2_h['yr'][y], 2) for y in YEARS]} | hubOLS={[round(s2_1['yr'][y], 2) for y in YEARS]}")
    print(f"Step 3 E_tx={[round(s3_g['yr'][y], 2) for y in YEARS]} | lat={[round(s3_r['yr'][y], 2) for y in YEARS]} | clt={[round(s3_1['yr'][y], 2) for y in YEARS]} | fdr={[round(s3_h['yr'][y], 2) for y in YEARS]} | V_tx={s3_g['V_tx']:.1f} (true {world['truth']['V_tx']:.1f})")
    sys.exit(corelib.run(spec))
