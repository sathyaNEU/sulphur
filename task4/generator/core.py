#!/usr/bin/env python3
"""Architecture 21 core proof for task4: Alouette Geospatial AI Inc. (Montreal, Canada, CAD).

Unified real-world-mirroring operational universe for forecasting FY2027 GeoFormer-v5
(12.0B parameters, 96.0B satellite tokens) production segmentation error rates and 90%
predictive upper bounds across four contracted Canadian Earth-observation verticals:
  - Prairie-Wheat     (SLA ceiling 5.40% -> HOLD;   opened by S1)
  - Laurentian-Flood  (SLA ceiling 6.20% -> DEPLOY; opened by S2)
  - Boreal-Timber     (SLA ceiling 7.50% -> HOLD;   opened by S3)
  - Coastal-Delta     (SLA ceiling 6.85% -> DEPLOY; opened by S2, flipped by S1 over)

Three independent all-hard steps across three distinct analytical step kinds (max 1
model_or_estimator_choice step), zero overlap with OS-01..OS-55 or Fellow-ID lessons:
  Step 1 (reconciliation_or_entity_linkage):
      Occupancy-deconvolved coincidental-collision entity linkage reconciling satellite
      swath ingests against provincial cadastral parcel density M_z (after 2025 municipal
      amalgamations) to recover unseen-parcel GeoFormer-v4 baseline error e_base,m.
  Step 2 (attribution_or_causal_analysis):
      Pre-fusion L1B downlink radiometry confounder vs post-fusion collider-mediator
      attribution for the SpecFuse-v2 preprocessing pipeline to recover causal error
      multiplier rho_pipe,m (verified identically by exogenous FPGA-slot 2SLS IV).
  Step 3 (model_or_estimator_choice -- ONLY model-choice step):
      Nonparametrically identified 3-block Kruskal latent-class deconvolution on the
      4-rater cross-modality QA panel {(heuristic_tagger, model_pred), sar_reviewer,
      lidar_thermal_reviewer} inverting correlated optical-cirrus tagger bias and
      independent tagger noise to recover true Chinchilla 12B/1.8B scaling ratio phi_scale,m.
"""

import math
import os
import sys
import numpy as np
from scipy.optimize import minimize, least_squares
from scipy.special import expit, ndtr

SEED_MASTER = 20270517
AS_OF_DATE = "2026-12-08"
Z_90 = 1.2815515655446004

VERTICALS = ("Prairie-Wheat", "Laurentian-Flood", "Boreal-Timber", "Coastal-Delta")
SLA_CEILINGS = {
    "Prairie-Wheat": 5.40,
    "Laurentian-Flood": 6.20,
    "Boreal-Timber": 7.50,
    "Coastal-Delta": 6.85,
}

# GeoFormer-v4 incumbent vs proposed FY2027 GeoFormer-v5 scale (billions)
N_V4, D_V4 = 1.8, 16.0
N_V5, D_V5 = 12.0, 96.0

MONTHS_32 = [
    f"{y:04d}-{m:02d}"
    for y, m in (
        [(2024, m) for m in range(4, 13)]
        + [(2025, m) for m in range(1, 13)]
        + [(2026, m) for m in range(1, 12)]
    )
]
assert len(MONTHS_32) == 32

STATIONS = ("Gatineau-QC", "PrinceAlbert-SK", "Inuvik-NT")
SENSORS = (
    "Sentinel-2A",
    "Sentinel-2B",
    "Landsat-8",
    "Landsat-9",
    "Radarsat-C",
    "ALOS-PALSAR",
)
LANDCOVERS = ("Core-Uniform", "Mixed-Mosaic", "Edge-Complex")
AREA_BRACKETS = ("Small-<20ha", "Medium-20-80ha", "Large->80ha")
QUARTERS = ("Q1-Spring", "Q2-Summer", "Q3-Autumn", "Q4-Winter")


def _seasonal_profile():
    cal = {
        1: 0.62, 2: 0.66, 3: 0.84, 4: 1.18, 5: 1.32, 6: 1.44,
        7: 1.52, 8: 1.46, 9: 1.24, 10: 1.04, 11: 0.78, 12: 0.65,
    }
    arr = np.array([cal[int(ym.split("-")[1])] for ym in MONTHS_32], dtype=float)
    arr *= np.linspace(0.86, 1.16, len(MONTHS_32))
    return arr


# =============================================================================
# 1. UNIFIED COUPLED ALOUETTE OPERATIONAL UNIVERSE
# =============================================================================

def build_alouette_universe(seed=SEED_MASTER):
    """Build one coupled, conserved operational universe across all Alouette feeds."""
    rng = np.random.default_rng(seed)
    season_32 = _seasonal_profile()

    # -------------------------------------------------------------------------
    # A. Cadastral strata & Step 1 (swath ingests vs evaluated client parcels)
    # -------------------------------------------------------------------------
    # Prairie-Wheat has the heaviest multi-pass agricultural swath revisit overlap
    # (raw drops ~38% below clean); Coastal-Delta & Laurentian-Flood have moderate
    # overlap (~18-22%) with heavy coincidental collisions in dense uniform cells!
    s1_cfg = {
        "Prairie-Wheat": {
            "base_logit": -1.78, "mz_slope": -0.38, "kappa": 0.14,
            "k_scale": 2.45, "k_dense_boost": 1.15, "m_range": (5, 95),
        },
        "Laurentian-Flood": {
            "base_logit": -1.70, "mz_slope": -0.40, "kappa": 0.22,
            "k_scale": 0.58, "k_dense_boost": 0.95, "m_range": (5, 85),
        },
        "Boreal-Timber": {
            "base_logit": -1.74, "mz_slope": -0.40, "kappa": 0.20,
            "k_scale": 0.82, "k_dense_boost": 1.00, "m_range": (5, 90),
        },
        "Coastal-Delta": {
            "base_logit": -1.68, "mz_slope": -0.44, "kappa": 0.22,
            "k_scale": 0.48, "k_dense_boost": 1.25, "m_range": (5, 105),
        },
    }
    lc_eff = np.array([-0.24, 0.04, 0.28])
    area_eff = np.array([0.16, -0.02, -0.18])
    qtr_eff = np.array([0.08, -0.14, -0.04, 0.16])

    step1_data = {}
    monthly_swath_totals = np.zeros(len(MONTHS_32), dtype=float)
    qtr_month_indices = {
        0: [i for i, ym in enumerate(MONTHS_32) if int(ym.split("-")[1]) in (3, 4, 5)],
        1: [i for i, ym in enumerate(MONTHS_32) if int(ym.split("-")[1]) in (6, 7, 8)],
        2: [i for i, ym in enumerate(MONTHS_32) if int(ym.split("-")[1]) in (9, 10, 11)],
        3: [i for i, ym in enumerate(MONTHS_32) if int(ym.split("-")[1]) in (12, 1, 2)],
    }

    for v in VERTICALS:
        cfg = s1_cfg[v]
        cell_density_mult = np.concatenate([
            rng.uniform(0.10, 0.30, 6),
            rng.uniform(0.35, 0.72, 5),
            rng.uniform(0.75, 1.15, 5),
        ])
        rng.shuffle(cell_density_mult)
        # Wide orbital revisit spread across cells (independently of density) ensures sharp (M_z, p_ov) identification
        cell_orbit_intensity = np.concatenate([
            rng.uniform(0.10, 0.35, 4),
            rng.uniform(0.55, 1.35, 6),
            rng.uniform(1.65, 3.60, 6),
        ])
        rng.shuffle(cell_orbit_intensity)
        cell_re = rng.normal(0.0, 0.035, size=16)

        rows_M, rows_K, rows_cell, rows_lc, rows_area, rows_qtr = [], [], [], [], [], []
        rows_n_eval, rows_e_clean_true, rows_p_ov_true, rows_y_err = [], [], [], []

        for c in range(16):
            for l_i in range(3):
                for a_i in range(3):
                    for q_i in range(4):
                        lc_m = [1.55, 0.85, 0.38][l_i]
                        ar_m = [0.60, 1.05, 1.40][a_i]
                        raw_m = cfg["m_range"][0] + (cfg["m_range"][1] - cfg["m_range"][0]) * cell_density_mult[c] * lc_m * ar_m * rng.uniform(0.80, 1.22)
                        M_z = int(np.clip(round(raw_m), 4, 140))

                        q_mult = [1.15, 1.30, 1.05, 0.65][q_i]
                        if M_z >= 35:
                            lam_k = cfg["k_scale"] * cfg["k_dense_boost"] * cell_orbit_intensity[c] * (0.35 * M_z) * q_mult
                            K_z = int(rng.poisson(max(0.8, lam_k)))
                            if K_z == 0 and rng.random() < 0.90:
                                K_z = int(rng.integers(1, 5))
                        elif M_z >= 16:
                            lam_k = cfg["k_scale"] * cell_orbit_intensity[c] * (0.28 * M_z) * q_mult
                            K_z = int(rng.poisson(max(0.4, lam_k)))
                        else:
                            if rng.random() < (0.46 if v != "Prairie-Wheat" else 0.32):
                                K_z = 0
                            else:
                                lam_k = cfg["k_scale"] * cell_orbit_intensity[c] * (0.32 * M_z) * q_mult
                                K_z = int(rng.poisson(max(0.3, lam_k)))

                        p_ov = 1.0 - (1.0 - 1.0 / M_z) ** K_z
                        log_m_centered = math.log(M_z) - math.log(28.0)
                        eta_clean = (
                            cfg["base_logit"]
                            + cfg["mz_slope"] * log_m_centered
                            + lc_eff[l_i]
                            + area_eff[a_i]
                            + qtr_eff[q_i]
                            + cell_re[c]
                        )
                        e_clean = float(expit(eta_clean))
                        e_obs = e_clean * (1.0 - (1.0 - cfg["kappa"]) * p_ov)
                        n_eval = max(10, int(round(M_z * rng.uniform(1.65, 2.35))))
                        y_err = int(rng.binomial(n_eval, e_obs))

                        rows_M.append(M_z)
                        rows_K.append(K_z)
                        rows_cell.append(c)
                        rows_lc.append(l_i)
                        rows_area.append(a_i)
                        rows_qtr.append(q_i)
                        rows_n_eval.append(n_eval)
                        rows_e_clean_true.append(e_clean)
                        rows_p_ov_true.append(p_ov)
                        rows_y_err.append(y_err)

                        m_idxs = qtr_month_indices[q_i]
                        w_m = season_32[m_idxs] / season_32[m_idxs].sum()
                        monthly_swath_totals[m_idxs] += K_z * w_m

        n_arr = np.array(rows_n_eval, dtype=float)
        ec_arr = np.array(rows_e_clean_true, dtype=float)
        pov_arr = np.array(rows_p_ov_true, dtype=float)
        step1_data[v] = {
            "M": np.array(rows_M, dtype=float),
            "K": np.array(rows_K, dtype=float),
            "cell": np.array(rows_cell, dtype=int),
            "lc": np.array(rows_lc, dtype=int),
            "area": np.array(rows_area, dtype=int),
            "qtr": np.array(rows_qtr, dtype=int),
            "n_eval": n_arr,
            "y_err": np.array(rows_y_err, dtype=float),
            "e_clean_true": ec_arr,
            "p_ov_true": pov_arr,
            "kappa_true": cfg["kappa"],
            "truth_e_base": float(np.sum(n_arr * ec_arr) / np.sum(n_arr)),
            "true_mean_pov": float(np.sum(n_arr * pov_arr) / np.sum(n_arr)),
        }

    # -------------------------------------------------------------------------
    # B. Step 2: SpecFuse-v2 Shadow Telemetry & Pre-Fusion L1B Radiometry
    #    Strong independent pre-treatment L1B cloud confounding (so unadjusted AND
    #    drop-post-without-L1B BOTH fail cleanly!) + strong post-fusion collider-mediator bias!
    #    Prairie-Wheat & Boreal-Timber have drier/clearer skies (moderate collider bias ~1.18-1.22x);
    #    Laurentian-Flood & Coastal-Delta have heavy coastal/river cloud cover (massive collider bias ~1.55-1.70x!).
    # -------------------------------------------------------------------------
    s2_cfg = {
        "Prairie-Wheat": {
            "n_scenes": 11840, "base_log_err": -2.14, "rho_true": 0.855,
            "direct_share": 0.35, "u_sd": 0.44, "u_y_slope": 0.28, "snr_shift": 2.9, "cloud_shift": -0.12,
            "cloud_t_conf": 2.05, "cloud_y_conf": 0.95,
        },
        "Laurentian-Flood": {
            "n_scenes": 12460, "base_log_err": -1.96, "rho_true": 0.680,
            "direct_share": 0.28, "u_sd": 0.70, "u_y_slope": 0.42, "snr_shift": 4.8, "cloud_shift": -0.22,
            "cloud_t_conf": 2.75, "cloud_y_conf": 1.35,
        },
        "Boreal-Timber": {
            "n_scenes": 11290, "base_log_err": -2.02, "rho_true": 0.835,
            "direct_share": 0.34, "u_sd": 0.45, "u_y_slope": 0.28, "snr_shift": 3.0, "cloud_shift": -0.13,
            "cloud_t_conf": 2.15, "cloud_y_conf": 1.00,
        },
        "Coastal-Delta": {
            "n_scenes": 11520, "base_log_err": -2.02, "rho_true": 0.715,
            "direct_share": 0.29, "u_sd": 0.66, "u_y_slope": 0.40, "snr_shift": 4.5, "cloud_shift": -0.20,
            "cloud_t_conf": 2.65, "cloud_y_conf": 1.30,
        },
    }
    shadow_months = np.arange(12, 32)
    shadow_m_probs = season_32[shadow_months] / season_32[shadow_months].sum()
    monthly_shadow_totals = np.zeros(len(MONTHS_32), dtype=float)

    step2_data = {}
    for v in VERTICALS:
        cfg = s2_cfg[v]
        n = cfg["n_scenes"]
        m_idx = rng.choice(shadow_months, size=n, p=shadow_m_probs)
        for mi in shadow_months:
            monthly_shadow_totals[mi] += np.sum(m_idx == mi)
        station = rng.choice(3, size=n, p=[0.42, 0.36, 0.22])
        fpga_slot = rng.binomial(1, np.array([0.46, 0.54, 0.38])[station])

        solar_zenith = np.clip(rng.normal(44.0 + 7.5 * (station == 2), 11.5, size=n), 18.0, 76.0)
        off_nadir = np.clip(rng.gamma(3.2, 4.2, size=n), 0.5, 32.0)
        haze = np.clip(rng.lognormal(-0.85, 0.48, size=n), 0.08, 2.40)

        # Independent pre-fusion synoptic cloud front recorded ONLY in l1b_raw_downlink_radiometry.tsv!
        # Strongly confounds T (cloudy passes routed to SpecFuse-v2) AND strongly increases error Y ->
        # so unadjusted AND dropping post-fusion columns without joining L1B BOTH suffer major upward bias!
        cloud_front = rng.normal(0.0, 1.05, size=n)
        l1b_raw_cloud = np.clip(expit(-0.55 + 0.45 * haze + 1.15 * cloud_front), 0.01, 0.97)
        l1b_raw_snr = np.clip(28.5 - 2.8 * haze - 9.5 * l1b_raw_cloud - 0.05 * (solar_zenith - 45.0) + rng.normal(0.0, 1.1, size=n), 7.0, 38.0)
        u_unobs = rng.normal(0.0, cfg["u_sd"], size=n)

        ps_logit = (
            -1.35
            + 1.55 * fpga_slot
            + 0.45 * (haze - 0.48)
            + cfg["cloud_t_conf"] * (l1b_raw_cloud - 0.42)
            + 0.015 * (solar_zenith - 45.0)
            + np.array([0.10, -0.06, 0.18])[station]
        )
        T = rng.binomial(1, expit(ps_logit)).astype(float)

        post_snr = np.clip(
            l1b_raw_snr + cfg["snr_shift"] * T - 3.9 * u_unobs + rng.normal(0.0, 0.60, size=n),
            5.0, 46.0,
        )
        post_cloud = np.clip(
            l1b_raw_cloud + cfg["cloud_shift"] * T + 0.15 * u_unobs + rng.normal(0.0, 0.030, size=n),
            0.005, 0.985,
        )

        total_log_tau = math.log(cfg["rho_true"])
        direct_tau = cfg["direct_share"] * total_log_tau
        indirect_tau = (1.0 - cfg["direct_share"]) * total_log_tau
        gamma_snr = (0.58 * indirect_tau) / cfg["snr_shift"]
        gamma_cloud = (0.42 * indirect_tau) / cfg["cloud_shift"]

        log_err_mean = (
            cfg["base_log_err"]
            + 0.18 * (haze - 0.48)
            + cfg["cloud_y_conf"] * (l1b_raw_cloud - 0.42)
            - 0.022 * (l1b_raw_snr - 22.0)
            + 0.005 * (solar_zenith - 45.0)
            + 0.006 * (off_nadir - 13.0)
            + np.array([-0.03, 0.02, 0.04])[station]
            + direct_tau * T
            + gamma_snr * (post_snr - l1b_raw_snr)
            + gamma_cloud * (post_cloud - l1b_raw_cloud)
            + cfg["u_y_slope"] * u_unobs
        )
        eps_y = rng.normal(0.0, 0.13, size=n)
        scene_err = np.clip(np.exp(log_err_mean + eps_y), 0.004, 0.78)

        step2_data[v] = {
            "m_idx": m_idx,
            "station": station,
            "fpga_slot": fpga_slot.astype(float),
            "solar_zenith": solar_zenith,
            "off_nadir": off_nadir,
            "haze": haze,
            "l1b_raw_cloud": l1b_raw_cloud,
            "l1b_raw_snr": l1b_raw_snr,
            "T": T,
            "post_snr": post_snr,
            "post_cloud": post_cloud,
            "scene_err": scene_err,
            "rho_true": cfg["rho_true"],
        }

    # -------------------------------------------------------------------------
    # C. Step 3: GeoFormer Scaling Ladder (318 runs, 0.006B..2.4B) +
    #    4-Rater Cross-Modality QA Panel (5 anchor checkpoints, realistic 78-82% SAR/LiDAR)
    # -------------------------------------------------------------------------
    n_runs = 318
    run_months = np.sort(rng.choice(np.arange(len(MONTHS_32)), size=n_runs, p=season_32 / season_32.sum()))
    anchor_specs = [(0.025, 0.32), (0.085, 1.05), (0.260, 2.90), (0.760, 7.80), (N_V4, D_V4)]
    n_anc = len(anchor_specs)

    logN_grid = np.concatenate([
        rng.uniform(math.log(0.020), math.log(2.4), n_runs - n_anc),
        np.array([math.log(nk) for nk, _ in anchor_specs]),
    ])
    N_runs = np.exp(logN_grid)
    D_runs = np.clip(N_runs * np.exp(rng.uniform(math.log(4.0), math.log(55.0), n_runs)), 0.12, 36.0)
    for k, (nk, dk) in enumerate(anchor_specs):
        N_runs[n_runs - n_anc + k] = nk
        D_runs[n_runs - n_anc + k] = dk
    anchor_indices = list(range(n_runs - n_anc, n_runs))

    # Realistic single-sensor SAR (R2) and LiDAR/Thermal (R3) accuracies (~79-82%) so:
    #   - 3-rater majority vote (R1, R2, R3) has heavy residual error + R1 optical-cirrus bias
    #   - 4-rater conditional-independence Dawid-Skene fails G^2 >> 200 on Boreal-Timber & Prairie-Wheat
    #   - 3-block Kruskal MLE {(R1, R4), R2, R3} recovers exact e_true(R4) nonparametrically
    s3_cfg = {
        "Prairie-Wheat": {
            "pi": 0.42, "E0": 0.026, "A": 0.056, "alpha": 0.35, "B": 0.072, "beta": 0.32,
            "q_cirrus": 0.115, "p_opt_tag": 0.88, "p_opt_mod": 0.85, "eta_clear": 0.024,
            "sar_se": 0.81, "sar_sp": 0.82, "lid_se": 0.82, "lid_sp": 0.81,
        },
        "Laurentian-Flood": {
            "pi": 0.38, "E0": 0.015, "A": 0.066, "alpha": 0.38, "B": 0.086, "beta": 0.35,
            "q_cirrus": 0.012, "p_opt_tag": 0.80, "p_opt_mod": 0.76, "eta_clear": 0.155,
            "sar_se": 0.82, "sar_sp": 0.83, "lid_se": 0.81, "lid_sp": 0.82,
        },
        "Boreal-Timber": {
            "pi": 0.44, "E0": 0.005, "A": 0.052, "alpha": 0.40, "B": 0.065, "beta": 0.37,
            "q_cirrus": 0.210, "p_opt_tag": 0.95, "p_opt_mod": 0.91, "eta_clear": 0.008,
            "sar_se": 0.79, "sar_sp": 0.80, "lid_se": 0.81, "lid_sp": 0.80,
        },
        "Coastal-Delta": {
            "pi": 0.40, "E0": 0.020, "A": 0.068, "alpha": 0.37, "B": 0.088, "beta": 0.34,
            "q_cirrus": 0.018, "p_opt_tag": 0.82, "p_opt_mod": 0.78, "eta_clear": 0.068,
            "sar_se": 0.81, "sar_sp": 0.82, "lid_se": 0.80, "lid_sp": 0.81,
        },
    }

    step3_data = {}
    n_panel_tiles = 3200  # 4 verticals x 5 anchors x 3,200 = 64,000 panel tile-evaluations
    for v in VERTICALS:
        cfg = s3_cfg[v]
        q = cfg["q_cirrus"]
        etac = cfg["eta_clear"]
        ptag = cfg["p_opt_tag"]
        pmod = cfg["p_opt_mod"]

        def _e_clear(N_val, D_val, c=cfg):
            return c["E0"] + c["A"] * (N_val ** (-c["alpha"])) + c["B"] * (D_val ** (-c["beta"]))

        e_clear_runs = _e_clear(N_runs, D_runs)
        e_true_runs = (1.0 - q) * e_clear_runs + q * pmod
        e_obs_mean = (1.0 - q) * (etac + (1.0 - 2.0 * etac) * e_clear_runs) + q * (ptag + pmod - 2.0 * ptag * pmod)
        e_obs_runs = np.clip(e_obs_mean + rng.normal(0.0, 0.0024, size=n_runs), 0.015, 0.495)

        e_true_v4 = float((1.0 - q) * _e_clear(N_V4, D_V4) + q * pmod)
        e_true_v5 = float((1.0 - q) * _e_clear(N_V5, D_V5) + q * pmod)
        phi_true = e_true_v5 / e_true_v4

        b_true = 1.0 - 2.0 * etac
        a_true = (1.0 - q) * etac + q * (ptag * (1.0 - 2.0 * pmod) + 2.0 * etac * pmod)

        anchor_panels = []
        for idx in anchor_indices:
            ec_k = float(e_clear_runs[idx])
            Y = rng.binomial(1, cfg["pi"], size=n_panel_tiles)
            C = rng.binomial(1, q, size=n_panel_tiles)
            err1 = np.where(C == 1, rng.binomial(1, ptag, size=n_panel_tiles), rng.binomial(1, etac, size=n_panel_tiles))
            R1 = np.bitwise_xor(Y, err1)
            err4 = np.where(C == 1, rng.binomial(1, pmod, size=n_panel_tiles), rng.binomial(1, ec_k, size=n_panel_tiles))
            R4 = np.bitwise_xor(Y, err4)
            R2 = np.where(Y == 1, rng.binomial(1, cfg["sar_se"], size=n_panel_tiles), rng.binomial(1, 1.0 - cfg["sar_sp"], size=n_panel_tiles))
            R3 = np.where(Y == 1, rng.binomial(1, cfg["lid_se"], size=n_panel_tiles), rng.binomial(1, 1.0 - cfg["lid_sp"], size=n_panel_tiles))
            code = (R1 << 3) | (R2 << 2) | (R3 << 1) | R4
            counts16 = np.bincount(code, minlength=16).astype(float)
            anchor_panels.append({
                "run_idx": idx,
                "N": float(N_runs[idx]),
                "D": float(D_runs[idx]),
                "R1": R1, "R2": R2, "R3": R3, "R4": R4,
                "counts16": counts16,
                "e_true_anchor": float((1.0 - q) * ec_k + q * pmod),
                "e_obs_anchor": float(np.mean(R1 != R4)),
            })

        step3_data[v] = {
            "N_runs": N_runs.copy(),
            "D_runs": D_runs.copy(),
            "run_months": run_months.copy(),
            "e_obs_runs": e_obs_runs,
            "e_true_runs": e_true_runs,
            "anchor_panels": anchor_panels,
            "a_true": a_true,
            "b_true": b_true,
            "e_true_v4": e_true_v4,
            "e_true_v5": e_true_v5,
            "phi_true": phi_true,
            "q_cirrus": q,
            "eta_clear": etac,
        }

    r_swath_shadow = float(np.corrcoef(monthly_swath_totals[12:], monthly_shadow_totals[12:])[0, 1])

    return {
        "seed": seed,
        "season_32": season_32,
        "monthly_swath_totals": monthly_swath_totals,
        "monthly_shadow_totals": monthly_shadow_totals,
        "r_swath_shadow": r_swath_shadow,
        "step1": step1_data,
        "step2": step2_data,
        "step3": step3_data,
    }


# =============================================================================
# 2. STEP 1 ESTIMATORS (OCCUPANCY-DECONVOLVED ENTITY LINKAGE)
# =============================================================================

def _step1_design(d, spline_m=False):
    logm = np.log(d["M"]) - math.log(28.0)
    cols = [np.ones_like(logm), logm]
    if spline_m:
        cols.append(logm ** 2)
        cols.append(np.maximum(0.0, logm))
    for l_i in (1, 2):
        cols.append((d["lc"] == l_i).astype(float))
    for a_i in (1, 2):
        cols.append((d["area"] == a_i).astype(float))
    for q_i in (1, 2, 3):
        cols.append((d["qtr"] == q_i).astype(float))
    return np.column_stack(cols)


def fit_step1_occupancy_mle(d, poisson_occ=False, log_link=False, spline_m=False, subset_mask=None, huber=False, wls=False):
    mask = np.ones(len(d["M"]), dtype=bool) if subset_mask is None else subset_mask
    M = d["M"][mask]
    K = d["K"][mask]
    n = d["n_eval"][mask]
    y = d["y_err"][mask]
    p_hat_raw = y / n
    X = _step1_design(d, spline_m=spline_m)[mask]
    X_full = _step1_design(d, spline_m=spline_m)
    n_full = d["n_eval"]

    p_ov = (1.0 - np.exp(-K / M)) if poisson_occ else (1.0 - np.power(1.0 - 1.0 / M, K))
    k_dim = X.shape[1]
    init = np.zeros(k_dim + 1)
    init[0] = -1.85
    init[-1] = 1.2

    if wls or huber:
        def resid(theta):
            beta = theta[:k_dim]
            delta = float(expit(theta[-1]))
            ec = np.exp(np.clip(X @ beta, -6.0, -0.05)) if log_link else expit(np.clip(X @ beta, -8.0, 4.0))
            pred = np.clip(ec * (1.0 - delta * p_ov), 1e-6, 1.0 - 1e-6)
            return np.sqrt(n) * (pred - p_hat_raw)
        res = least_squares(resid, init, loss=("huber" if huber else "linear"), f_scale=0.05)
        theta_hat = res.x
    else:
        def nll(theta):
            beta = theta[:k_dim]
            delta = float(expit(theta[-1]))
            eta = np.clip(X @ beta, -8.0, 4.0)
            ec = np.exp(np.clip(eta, -6.0, -0.05)) if log_link else expit(eta)
            mu = np.clip(ec * (1.0 - delta * p_ov), 1e-7, 1.0 - 1e-7)
            return -float(np.sum(y * np.log(mu) + (n - y) * np.log(1.0 - mu)))
        res = minimize(nll, init, method="BFGS")
        theta_hat = res.x

    beta_hat = theta_hat[:k_dim]
    delta_hat = float(expit(theta_hat[-1]))
    eta_full = np.clip(X_full @ beta_hat, -8.0, 4.0)
    ec_full = np.exp(np.clip(eta_full, -6.0, -0.05)) if log_link else expit(eta_full)
    e_base = float(np.sum(n_full * ec_full) / np.sum(n_full))
    return e_base, 1.0 - delta_hat, ec_full


def step1_cell_jackknife_se(d):
    vals = []
    for c in range(16):
        m = d["cell"] != c
        eb, _, _ = fit_step1_occupancy_mle(d, subset_mask=m)
        vals.append(math.log(eb))
    vals = np.array(vals)
    n_c = len(vals)
    var_j = ((n_c - 1.0) / n_c) * np.sum((vals - vals.mean()) ** 2)
    return float(math.sqrt(max(var_j, 1e-10)))


def fit_step1_binned_nonparam(d, n_bins=8):
    M, K, n, y = d["M"], d["K"], d["n_eval"], d["y_err"]
    p_ov = 1.0 - np.power(1.0 - 1.0 / M, K)
    rate = y / n
    edges = np.quantile(M, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] -= 1e-6
    edges[-1] += 1e-6
    total_w, total_ec = 0.0, 0.0
    for b in range(n_bins):
        idx = (M > edges[b]) & (M <= edges[b + 1])
        if np.sum(idx) < 5:
            continue
        w, x, r = n[idx], p_ov[idx], rate[idx]
        if np.std(x) < 1e-4:
            a = float(np.sum(w * r) / np.sum(w))
        else:
            X = np.column_stack([np.ones_like(x), x])
            coef = np.linalg.lstsq(X * np.sqrt(w)[:, None], r * np.sqrt(w), rcond=None)[0]
            a = float(np.clip(coef[0], 0.01, 0.50))
        total_w += float(np.sum(w))
        total_ec += float(np.sum(w)) * a
    return total_ec / total_w


def step1_routes(d):
    eb_gold, kappa_gold, _ = fit_step1_occupancy_mle(d)
    se_log = step1_cell_jackknife_se(d)

    variants = {
        "exact_occ_logit_mle": eb_gold,
        "poisson_occ_logit_mle": fit_step1_occupancy_mle(d, poisson_occ=True)[0],
        "exact_occ_log_link": fit_step1_occupancy_mle(d, log_link=True)[0],
        "poisson_occ_log_link": fit_step1_occupancy_mle(d, poisson_occ=True, log_link=True)[0],
        "spline_m_logit_mle": fit_step1_occupancy_mle(d, spline_m=True)[0],
        "wls_nls": fit_step1_occupancy_mle(d, wls=True)[0],
        "huber_nls": fit_step1_occupancy_mle(d, huber=True)[0],
        "binned_nonparam_8": fit_step1_binned_nonparam(d, n_bins=8),
        "binned_nonparam_10": fit_step1_binned_nonparam(d, n_bins=10),
        "even_cells": fit_step1_occupancy_mle(d, subset_mask=(d["cell"] % 2 == 0))[0],
        "odd_cells": fit_step1_occupancy_mle(d, subset_mask=(d["cell"] % 2 == 1))[0],
        "drop_q4": fit_step1_occupancy_mle(d, subset_mask=(d["qtr"] != 3))[0],
    }

    n, y, K, M = d["n_eval"], d["y_err"], d["K"], d["M"]
    raw_all = float(np.sum(y) / np.sum(n))
    unmatched = K == 0
    drop_matched = float(np.sum(y[unmatched]) / np.sum(n[unmatched]))

    # One-fact shortcut: reweight K_z == 0 unmatched rows by marginal (lc, qtr) population weights
    reweighted_num, reweighted_den = 0.0, 0.0
    for l_i in range(3):
        for q_i in range(4):
            pop_m = (d["lc"] == l_i) & (d["qtr"] == q_i)
            unm_m = pop_m & unmatched
            w_pop = float(np.sum(n[pop_m]))
            rate_u = float(np.sum(y[unm_m]) / np.sum(n[unm_m])) if np.sum(unm_m) > 0 else drop_matched
            reweighted_num += w_pop * rate_u
            reweighted_den += w_pop
    marginal_reweight = reweighted_num / reweighted_den

    cutoff_k3 = float(np.sum(y[K < 3]) / np.sum(n[K < 3]))
    cutoff_k5 = float(np.sum(y[K < 5]) / np.sum(n[K < 5]))

    p_ov = 1.0 - np.power(1.0 - 1.0 / M, K)
    low_m = (K >= 1) & (p_ov < 0.15)
    hi_m = (K >= 1) & (p_ov >= 0.55)
    ref_low_obs = float(np.sum(y[low_m]) / np.sum(n[low_m])) if np.sum(low_m) > 0 else raw_all
    ref_hi_obs = float(np.sum(y[hi_m]) / np.sum(n[hi_m])) if np.sum(hi_m) > 0 else raw_all

    return {
        "golden": eb_gold,
        "kappa": kappa_gold,
        "se_log": se_log,
        "variants": variants,
        "raw_all": raw_all,
        "drop_matched": drop_matched,
        "marginal_reweight": marginal_reweight,
        "cutoff_k3": cutoff_k3,
        "cutoff_k5": cutoff_k5,
        "ref_low_obs": ref_low_obs,
        "ref_hi_obs": ref_hi_obs,
    }


# =============================================================================
# 3. STEP 2 ESTIMATORS (PRE-FUSION L1B CONFOUNDER VS POST-FUSION COLLIDER-MEDIATOR)
# =============================================================================

def _step2_pre_X(d, poly=False):
    h = d["haze"] - 0.48
    cl = d["l1b_raw_cloud"] - 0.42
    sn = d["l1b_raw_snr"] - 22.0
    ze = d["solar_zenith"] - 45.0
    na = d["off_nadir"] - 13.0
    cols = [
        np.ones_like(h), h, cl, sn, ze, na,
        (d["station"] == 1).astype(float),
        (d["station"] == 2).astype(float),
    ]
    if poly:
        cols.extend([h ** 2, cl ** 2, sn ** 2, h * cl])
    return np.column_stack(cols)


def fit_step2_log_ols(d, X, subset_mask=None):
    mask = np.ones(len(d["T"]), dtype=bool) if subset_mask is None else subset_mask
    T = d["T"][mask]
    y = np.log(d["scene_err"][mask])
    Z = np.column_stack([T, X[mask]])
    coef, _, _, _ = np.linalg.lstsq(Z, y, rcond=None)
    resid = y - Z @ coef
    XtX_inv = np.linalg.inv(Z.T @ Z)
    n, k = Z.shape
    meat = (Z.T * (resid ** 2)) @ Z
    vcov = (n / (n - k)) * (XtX_inv @ meat @ XtX_inv)
    return float(math.exp(coef[0])), float(math.sqrt(vcov[0, 0]))


def fit_step2_aipw_ratio(d, X, subset_mask=None):
    mask = np.ones(len(d["T"]), dtype=bool) if subset_mask is None else subset_mask
    T = d["T"][mask]
    Y = d["scene_err"][mask]
    Xm = X[mask]

    def ps_nll(w):
        p = np.clip(expit(Xm @ w), 1e-6, 1.0 - 1e-6)
        return -float(np.sum(T * np.log(p) + (1.0 - T) * np.log(1.0 - p))) + 1e-4 * float(np.sum(w[1:] ** 2))
    w_ps = minimize(ps_nll, np.zeros(Xm.shape[1]), method="BFGS").x
    e_hat = np.clip(expit(Xm @ w_ps), 0.03, 0.97)

    def _fit_arm(arm):
        idx = T == arm
        b = np.linalg.lstsq(Xm[idx], np.log(Y[idx]), rcond=None)[0]
        r = np.log(Y[idx]) - Xm[idx] @ b
        return np.exp(Xm @ b) * float(np.mean(np.exp(r)))

    mu1 = _fit_arm(1.0)
    mu0 = _fit_arm(0.0)
    psi1 = mu1 + (T / e_hat) * (Y - mu1)
    psi0 = mu0 + ((1.0 - T) / (1.0 - e_hat)) * (Y - mu0)
    m1, m0 = float(np.mean(psi1)), float(np.mean(psi0))
    inf = (psi1 - m1) / m1 - (psi0 - m0) / m0
    se_log = float(np.std(inf, ddof=1) / math.sqrt(len(Y)))
    return m1 / m0, se_log


def fit_step2_ipw_ratio(d, X, trim=0.04):
    T, Y = d["T"], d["scene_err"]
    def ps_nll(w):
        p = np.clip(expit(X @ w), 1e-6, 1.0 - 1e-6)
        return -float(np.sum(T * np.log(p) + (1.0 - T) * np.log(1.0 - p))) + 1e-4 * float(np.sum(w[1:] ** 2))
    w_ps = minimize(ps_nll, np.zeros(X.shape[1]), method="BFGS").x
    e_hat = expit(X @ w_ps)
    keep = (e_hat >= trim) & (e_hat <= 1.0 - trim)
    Tk, Yk, ek = T[keep], Y[keep], e_hat[keep]
    m1 = float(np.sum(Tk * Yk / ek) / np.sum(Tk / ek))
    m0 = float(np.sum((1.0 - Tk) * Yk / (1.0 - ek)) / np.sum((1.0 - Tk) / (1.0 - ek)))
    return m1 / m0


def fit_step2_2sls_iv(d):
    T = d["T"]
    y = np.log(d["scene_err"])
    X_exog = _step2_pre_X(d, poly=False)
    Z_iv = np.column_stack([d["fpga_slot"], X_exog])
    b1 = np.linalg.lstsq(Z_iv, T, rcond=None)[0]
    W2 = np.column_stack([Z_iv @ b1, X_exog])
    b2 = np.linalg.lstsq(W2, y, rcond=None)[0]
    return float(math.exp(b2[0]))


def fit_step2_poisson_glm(d, X):
    T, Y = d["T"], d["scene_err"]
    Z = np.column_stack([T, X])
    init = np.zeros(Z.shape[1])
    init[1] = -2.0
    def dev(b):
        mu = np.exp(np.clip(Z @ b, -7.0, 0.5))
        return float(np.sum(mu - Y * np.log(np.maximum(mu, 1e-9))))
    b_hat = minimize(dev, init, method="BFGS").x
    return float(math.exp(b_hat[0]))


def step2_routes(d):
    X_pre = _step2_pre_X(d, poly=False)
    X_pre_poly = _step2_pre_X(d, poly=True)
    rho_gold, se_log = fit_step2_aipw_ratio(d, X_pre)

    rho_ols, _ = fit_step2_log_ols(d, X_pre)
    rho_ols_poly, _ = fit_step2_log_ols(d, X_pre_poly)
    rho_aipw_poly, _ = fit_step2_aipw_ratio(d, X_pre_poly)
    rho_ipw = fit_step2_ipw_ratio(d, X_pre, trim=0.04)
    rho_ipw_trim = fit_step2_ipw_ratio(d, X_pre, trim=0.08)
    rho_iv = fit_step2_2sls_iv(d)
    rho_pois = fit_step2_poisson_glm(d, X_pre)
    rho_even, _ = fit_step2_aipw_ratio(d, X_pre, subset_mask=(d["m_idx"] % 2 == 0))
    rho_odd, _ = fit_step2_aipw_ratio(d, X_pre, subset_mask=(d["m_idx"] % 2 == 1))
    rho_no_inuvik, _ = fit_step2_aipw_ratio(d, X_pre, subset_mask=(d["station"] != 2))
    rho_trailing12, _ = fit_step2_aipw_ratio(d, X_pre, subset_mask=(d["m_idx"] >= 20))
    rho_gcomp_poly = fit_step2_log_ols(d, X_pre_poly, subset_mask=(d["m_idx"] >= 14))[0]

    variants = {
        "aipw_pre_l1b": rho_gold,
        "aipw_pre_l1b_poly": rho_aipw_poly,
        "log_ols_pre_l1b": rho_ols,
        "log_ols_pre_l1b_poly": rho_ols_poly,
        "ipw_pre_l1b": rho_ipw,
        "ipw_trimmed_08": rho_ipw_trim,
        "fpga_2sls_iv": rho_iv,
        "poisson_glm_pre_l1b": rho_pois,
        "even_months": rho_even,
        "odd_months": rho_odd,
        "drop_inuvik": rho_no_inuvik,
        "trailing_12m": rho_trailing12,
        "recent_18m_poly": rho_gcomp_poly,
    }

    T, Y = d["T"], d["scene_err"]
    unadjusted = float(np.mean(Y[T == 1]) / np.mean(Y[T == 0]))

    X_main_all = np.column_stack([
        np.ones_like(T),
        d["haze"] - 0.48,
        d["solar_zenith"] - 45.0,
        d["off_nadir"] - 13.0,
        (d["station"] == 1).astype(float),
        (d["station"] == 2).astype(float),
        d["post_snr"] - 25.0,
        (d["post_snr"] - 25.0) ** 2,
        d["post_cloud"] - 0.30,
        (d["post_cloud"] - 0.30) ** 2,
    ])
    kitchen_sink_ols, _ = fit_step2_log_ols(d, X_main_all)
    kitchen_sink_aipw, _ = fit_step2_aipw_ratio(d, X_main_all)

    X_drop_snr_only = np.column_stack([
        np.ones_like(T),
        d["haze"] - 0.48,
        d["solar_zenith"] - 45.0,
        d["off_nadir"] - 13.0,
        (d["station"] == 1).astype(float),
        (d["station"] == 2).astype(float),
        d["post_cloud"] - 0.30,
    ])
    drop_snr_only, _ = fit_step2_log_ols(d, X_drop_snr_only)

    X_no_l1b = np.column_stack([
        np.ones_like(T),
        d["haze"] - 0.48,
        d["solar_zenith"] - 45.0,
        d["off_nadir"] - 13.0,
        (d["station"] == 1).astype(float),
        (d["station"] == 2).astype(float),
    ])
    drop_both_no_l1b, _ = fit_step2_log_ols(d, X_no_l1b)
    cutoff_clear, _ = fit_step2_log_ols(d, X_no_l1b, subset_mask=(d["post_cloud"] < 0.25))

    Z_ctrl_post = np.column_stack([X_no_l1b, d["post_snr"], d["post_cloud"]])
    r_t_post = T - Z_ctrl_post @ np.linalg.lstsq(Z_ctrl_post, T, rcond=None)[0]
    r_s_post = d["l1b_raw_snr"] - Z_ctrl_post @ np.linalg.lstsq(Z_ctrl_post, d["l1b_raw_snr"], rcond=None)[0]
    berkson_corr = float(np.corrcoef(r_t_post, r_s_post)[0, 1])

    y_log = np.log(Y)
    Z_ks = np.column_stack([T, X_main_all])
    yhat_ks = Z_ks @ np.linalg.lstsq(Z_ks, y_log, rcond=None)[0]
    r2_ks = float(1.0 - np.var(y_log - yhat_ks) / np.var(y_log))
    Z_pre_t = np.column_stack([T, X_pre])
    yhat_pre = Z_pre_t @ np.linalg.lstsq(Z_pre_t, y_log, rcond=None)[0]
    r2_pre = float(1.0 - np.var(y_log - yhat_pre) / np.var(y_log))

    return {
        "golden": rho_gold,
        "se_log": se_log,
        "variants": variants,
        "unadjusted": unadjusted,
        "kitchen_sink_ols": kitchen_sink_ols,
        "kitchen_sink_aipw": kitchen_sink_aipw,
        "drop_snr_only": drop_snr_only,
        "drop_both_no_l1b": drop_both_no_l1b,
        "cutoff_clear": cutoff_clear,
        "berkson_corr": berkson_corr,
        "r2_ks": r2_ks,
        "r2_pre": r2_pre,
    }


# =============================================================================
# 4. STEP 3 ESTIMATORS (3-BLOCK KRUSKAL LATENT-CLASS DECONVOLUTION + CHINCHILLA)
# =============================================================================

_BITS16 = np.array([[(c >> 3) & 1, (c >> 2) & 1, (c >> 1) & 1, c & 1] for c in range(16)], dtype=int)


def fit_3block_kruskal_mle(counts16):
    n_tot = float(np.sum(counts16))
    r1, r2, r3, r4 = _BITS16[:, 0], _BITS16[:, 1], _BITS16[:, 2], _BITS16[:, 3]
    pair14 = r1 * 2 + r4

    def _unpack(theta):
        pi = float(expit(theta[0]))
        p2_1, p2_0 = float(expit(theta[1])), float(expit(theta[2]))
        p3_1, p3_0 = float(expit(theta[3])), float(expit(theta[4]))
        z1 = np.array([theta[5], theta[6], theta[7], 0.0])
        z1 -= np.max(z1)
        q1 = np.exp(z1) / np.sum(np.exp(z1))
        z0 = np.array([0.0, theta[8], theta[9], theta[10]])
        z0 -= np.max(z0)
        q0 = np.exp(z0) / np.sum(np.exp(z0))
        return pi, p2_1, p2_0, p3_1, p3_0, q1, q0

    def nll(theta):
        pi, p2_1, p2_0, p3_1, p3_0, q1, q0 = _unpack(theta)
        pr1 = pi * q1[pair14] * np.where(r2 == 1, p2_1, 1.0 - p2_1) * np.where(r3 == 1, p3_1, 1.0 - p3_1)
        pr0 = (1.0 - pi) * q0[pair14] * np.where(r2 == 1, p2_0, 1.0 - p2_0) * np.where(r3 == 1, p3_0, 1.0 - p3_0)
        return -float(np.sum(counts16 * np.log(np.clip(pr1 + pr0, 1e-12, 1.0))))

    init = np.array([-0.3, 1.4, -1.4, 1.4, -1.4, -1.5, -2.0, -2.0, -2.0, -2.0, -1.5])
    res = minimize(nll, init, method="BFGS")
    pi, p2_1, p2_0, p3_1, p3_0, q1, q0 = _unpack(res.x)
    if (p2_1 - p2_0) + (p3_1 - p3_0) < 0:
        pi = 1.0 - pi
        p2_1, p2_0 = p2_0, p2_1
        p3_1, p3_0 = p3_0, p3_1
        q1, q0 = q0, q1

    e_true_r4 = float(pi * (q1[0] + q1[2]) + (1.0 - pi) * (q0[1] + q0[3]))
    e_true_r1 = float(pi * (q1[0] + q1[1]) + (1.0 - pi) * (q0[2] + q0[3]))
    e_obs_14 = float(pi * (q1[1] + q1[2]) + (1.0 - pi) * (q0[1] + q0[2]))

    pr1 = pi * q1[pair14] * np.where(r2 == 1, p2_1, 1.0 - p2_1) * np.where(r3 == 1, p3_1, 1.0 - p3_1)
    pr0 = (1.0 - pi) * q0[pair14] * np.where(r2 == 1, p2_0, 1.0 - p2_0) * np.where(r3 == 1, p3_0, 1.0 - p3_0)
    exp_c = np.clip((pr1 + pr0) * n_tot, 1e-9, None)
    nz = counts16 > 0
    g2 = float(2.0 * np.sum(counts16[nz] * np.log(counts16[nz] / exp_c[nz])))
    return e_true_r4, e_true_r1, e_obs_14, pi, g2


def fit_3block_qtk_gaussian_re(counts16):
    r1, r2, r3, r4 = _BITS16[:, 0], _BITS16[:, 1], _BITS16[:, 2], _BITS16[:, 3]
    gh_x, gh_w = np.polynomial.hermite.hermgauss(15)
    gh_b = math.sqrt(2.0) * gh_x
    gh_p = gh_w / math.sqrt(math.pi)

    def _unpack(th):
        pi = float(expit(th[0]))
        p2_1, p2_0 = float(expit(th[1])), float(expit(th[2]))
        p3_1, p3_0 = float(expit(th[3])), float(expit(th[4]))
        a1_1, a1_0, a4_1, a4_0 = th[5], th[6], th[7], th[8]
        lam1, lam0 = math.exp(np.clip(th[9], -4.0, 2.5)), math.exp(np.clip(th[10], -4.0, 2.5))
        return pi, p2_1, p2_0, p3_1, p3_0, a1_1, a1_0, a4_1, a4_0, lam1, lam0

    def nll(th):
        pi, p2_1, p2_0, p3_1, p3_0, a1_1, a1_0, a4_1, a4_0, lam1, lam0 = _unpack(th)
        p1_y1, p4_y1 = ndtr(a1_1 + lam1 * gh_b), ndtr(a4_1 + lam1 * gh_b)
        p1_y0, p4_y0 = ndtr(a1_0 + lam0 * gh_b), ndtr(a4_0 + lam0 * gh_b)
        q1 = np.array([
            np.sum(gh_p * (1 - p1_y1) * (1 - p4_y1)),
            np.sum(gh_p * (1 - p1_y1) * p4_y1),
            np.sum(gh_p * p1_y1 * (1 - p4_y1)),
            np.sum(gh_p * p1_y1 * p4_y1),
        ])
        q0 = np.array([
            np.sum(gh_p * (1 - p1_y0) * (1 - p4_y0)),
            np.sum(gh_p * (1 - p1_y0) * p4_y0),
            np.sum(gh_p * p1_y0 * (1 - p4_y0)),
            np.sum(gh_p * p1_y0 * p4_y0),
        ])
        pair14 = r1 * 2 + r4
        pr1 = pi * q1[pair14] * np.where(r2 == 1, p2_1, 1.0 - p2_1) * np.where(r3 == 1, p3_1, 1.0 - p3_1)
        pr0 = (1.0 - pi) * q0[pair14] * np.where(r2 == 1, p2_0, 1.0 - p2_0) * np.where(r3 == 1, p3_0, 1.0 - p3_0)
        return -float(np.sum(counts16 * np.log(np.clip(pr1 + pr0, 1e-12, 1.0))))

    init = np.array([-0.3, 1.4, -1.4, 1.4, -1.4, 1.2, -1.2, 1.2, -1.2, 0.2, 0.2])
    res = minimize(nll, init, method="BFGS")
    pi, p2_1, p2_0, p3_1, p3_0, a1_1, a1_0, a4_1, a4_0, lam1, lam0 = _unpack(res.x)
    p4_y1 = float(np.sum(gh_p * ndtr(a4_1 + lam1 * gh_b)))
    p4_y0 = float(np.sum(gh_p * ndtr(a4_0 + lam0 * gh_b)))
    return float(pi * (1.0 - p4_y1) + (1.0 - pi) * p4_y0)


def fit_3block_spectral_mom(counts16):
    r1, r2, r3, r4 = _BITS16[:, 0], _BITS16[:, 1], _BITS16[:, 2], _BITS16[:, 3]
    c8 = np.zeros(8, dtype=float)
    for i in range(16):
        c8[(r4[i] << 2) | (r2[i] << 1) | r3[i]] += counts16[i]
    bits8 = np.array([[(c >> 2) & 1, (c >> 1) & 1, c & 1] for c in range(8)], dtype=int)
    a, b, c = bits8[:, 0], bits8[:, 1], bits8[:, 2]

    def nll(th):
        pi = float(expit(th[0]))
        s1, f1 = float(expit(th[1])), float(expit(th[2]))
        s2, f2 = float(expit(th[3])), float(expit(th[4]))
        s3, f3 = float(expit(th[5])), float(expit(th[6]))
        p1 = pi * np.where(a == 1, s1, 1 - s1) * np.where(b == 1, s2, 1 - s2) * np.where(c == 1, s3, 1 - s3)
        p0 = (1 - pi) * np.where(a == 1, f1, 1 - f1) * np.where(b == 1, f2, 1 - f2) * np.where(c == 1, f3, 1 - f3)
        return -float(np.sum(c8 * np.log(np.clip(p1 + p0, 1e-12, 1.0))))

    res = minimize(nll, np.array([-0.3, 1.3, -1.3, 1.4, -1.4, 1.4, -1.4]), method="BFGS")
    pi = float(expit(res.x[0]))
    s1, f1 = float(expit(res.x[1])), float(expit(res.x[2]))
    s2, f2 = float(expit(res.x[3])), float(expit(res.x[4]))
    if (s2 - f2) < 0:
        pi, s1, f1 = 1.0 - pi, f1, s1
    return float(pi * (1.0 - s1) + (1.0 - pi) * f1)


def fit_dawid_skene_4rater(counts16):
    n_tot = float(np.sum(counts16))
    r1, r2, r3, r4 = _BITS16[:, 0], _BITS16[:, 1], _BITS16[:, 2], _BITS16[:, 3]

    def _unpack(th):
        return float(expit(th[0])), expit(th[1:5]), expit(th[5:9])

    def nll(th):
        pi, se, fp = _unpack(th)
        p1 = pi * np.where(r1 == 1, se[0], 1 - se[0]) * np.where(r2 == 1, se[1], 1 - se[1]) * np.where(r3 == 1, se[2], 1 - se[2]) * np.where(r4 == 1, se[3], 1 - se[3])
        p0 = (1 - pi) * np.where(r1 == 1, fp[0], 1 - fp[0]) * np.where(r2 == 1, fp[1], 1 - fp[1]) * np.where(r3 == 1, fp[2], 1 - fp[2]) * np.where(r4 == 1, fp[3], 1 - fp[3])
        return -float(np.sum(counts16 * np.log(np.clip(p1 + p0, 1e-12, 1.0))))

    res = minimize(nll, np.array([-0.3, 1.5, 1.4, 1.4, 1.5, -1.5, -1.4, -1.4, -1.5]), method="BFGS")
    pi, se, fp = _unpack(res.x)
    if np.mean(se - fp) < 0:
        pi, se, fp = 1.0 - pi, fp, se
    p1 = pi * np.where(r1 == 1, se[0], 1 - se[0]) * np.where(r2 == 1, se[1], 1 - se[1]) * np.where(r3 == 1, se[2], 1 - se[2]) * np.where(r4 == 1, se[3], 1 - se[3])
    p0 = (1 - pi) * np.where(r1 == 1, fp[0], 1 - fp[0]) * np.where(r2 == 1, fp[1], 1 - fp[1]) * np.where(r3 == 1, fp[2], 1 - fp[2]) * np.where(r4 == 1, fp[3], 1 - fp[3])
    exp_c = np.clip((p1 + p0) * n_tot, 1e-9, None)
    nz = counts16 > 0
    g2 = float(2.0 * np.sum(counts16[nz] * np.log(counts16[nz] / exp_c[nz])))
    e_r4 = float(pi * (1.0 - se[3]) + (1.0 - pi) * fp[3])
    return e_r4, g2


def fit_chinchilla_ratio(N_arr, D_arr, y_arr, loss="linear", log_space=False, coupled=False, weights=None, warm_x0=None, return_x=False):
    w = np.ones_like(y_arr) if weights is None else np.sqrt(weights)
    if coupled:
        C = N_arr * D_arr
        def resid(th):
            E = float(expit(th[0]) * 0.50)
            A = math.exp(np.clip(th[1], -8.0, 2.0))
            g = float(expit(th[2]) * 0.85 + 0.05)
            pred = E + A * np.power(C, -g)
            if log_space:
                return w * (np.log(np.maximum(pred, 1e-6)) - np.log(np.maximum(y_arr, 1e-6)))
            return w * (pred - y_arr)
        best_r = None
        for ei in (-2.5, -1.0, -0.3):
            r = least_squares(resid, np.array([ei, -2.0, -0.8]), loss=loss, f_scale=0.008)
            if best_r is None or r.cost < best_r.cost:
                best_r = r
        E = float(expit(best_r.x[0]) * 0.50)
        A = math.exp(np.clip(best_r.x[1], -8.0, 2.0))
        g = float(expit(best_r.x[2]) * 0.85 + 0.05)
        l4 = E + A * ((N_V4 * D_V4) ** (-g))
        l5 = E + A * ((N_V5 * D_V5) ** (-g))
        if return_x:
            return float(l5 / l4), float(l4), float(l5), best_r.x
        return float(l5 / l4), float(l4), float(l5)

    def resid(th):
        E = float(expit(th[0]) * 0.50)
        A = math.exp(np.clip(th[1], -8.0, 2.0))
        al = float(expit(th[2]) * 0.85 + 0.05)
        B = math.exp(np.clip(th[3], -8.0, 2.0))
        be = float(expit(th[4]) * 0.85 + 0.05)
        pred = E + A * np.power(N_arr, -al) + B * np.power(D_arr, -be)
        if log_space:
            return w * (np.log(np.maximum(pred, 1e-6)) - np.log(np.maximum(y_arr, 1e-6)))
        return w * (pred - y_arr)

    if warm_x0 is not None:
        best_res = least_squares(resid, warm_x0, loss=loss, f_scale=0.008)
    else:
        best_res = None
        for e_init in (-3.0, -1.6, -0.7, -0.1):
            r = least_squares(resid, np.array([e_init, -2.4, -0.5, -2.2, -0.5]), loss=loss, f_scale=0.008)
            if best_res is None or r.cost < best_res.cost:
                best_res = r
    th = best_res.x
    E = float(expit(th[0]) * 0.50)
    A = math.exp(np.clip(th[1], -8.0, 2.0))
    al = float(expit(th[2]) * 0.85 + 0.05)
    B = math.exp(np.clip(th[3], -8.0, 2.0))
    be = float(expit(th[4]) * 0.85 + 0.05)
    l4 = E + A * (N_V4 ** (-al)) + B * (D_V4 ** (-be))
    l5 = E + A * (N_V5 ** (-al)) + B * (D_V5 ** (-be))
    if return_x:
        return float(l5 / l4), float(l4), float(l5), th
    return float(l5 / l4), float(l4), float(l5)


def _invert_ladder_affine(e_obs_runs, obs_anchors, true_anchors):
    X = np.column_stack([np.ones(len(obs_anchors)), obs_anchors])
    c = np.linalg.lstsq(X, true_anchors, rcond=None)[0]
    return np.clip(c[0] + c[1] * e_obs_runs, 1e-4, 0.999), c


def step3_routes(d, seed=SEED_MASTER):
    N_runs, D_runs, e_obs = d["N_runs"], d["D_runs"], d["e_obs_runs"]
    panels = d["anchor_panels"]

    obs_anc = np.array([p["e_obs_anchor"] for p in panels], dtype=float)
    kruskal_res = [fit_3block_kruskal_mle(p["counts16"]) for p in panels]
    true_anc_kruskal = np.array([r[0] for r in kruskal_res], dtype=float)
    g2_kruskal = float(np.sum([r[4] for r in kruskal_res]))  # 20 df total (4 df x 5 anchors)

    e_true_inv, aff_coef = _invert_ladder_affine(e_obs, obs_anc, true_anc_kruskal)
    phi_gold, l4_gold, l5_gold, th_gold = fit_chinchilla_ratio(N_runs, D_runs, e_true_inv, return_x=True)

    rng_b = np.random.default_rng(seed + 777)
    boot_log_phi = []
    for _ in range(36):
        b_true, b_obs = [], []
        for p in panels:
            nt = int(np.sum(p["counts16"]))
            bc = rng_b.multinomial(nt, p["counts16"] / float(nt)).astype(float)
            b_true.append(fit_3block_spectral_mom(bc))
            r1b, r4b = _BITS16[:, 0], _BITS16[:, 3]
            b_obs.append(float(np.sum(bc[r1b != r4b]) / nt))
        b_inv, _ = _invert_ladder_affine(e_obs, np.array(b_obs), np.array(b_true))
        idx_r = rng_b.integers(0, len(N_runs), size=len(N_runs))
        bp, _, _ = fit_chinchilla_ratio(N_runs[idx_r], D_runs[idx_r], b_inv[idx_r], warm_x0=th_gold)
        boot_log_phi.append(math.log(bp))
    se_log = float(np.std(boot_log_phi, ddof=1))

    true_anc_qtk = np.array([fit_3block_qtk_gaussian_re(p["counts16"]) for p in panels], dtype=float)
    true_anc_3view = np.array([fit_3block_spectral_mom(p["counts16"]) for p in panels], dtype=float)
    e_inv_qtk, _ = _invert_ladder_affine(e_obs, obs_anc, true_anc_qtk)
    e_inv_3view, _ = _invert_ladder_affine(e_obs, obs_anc, true_anc_3view)

    half_true_a, half_true_b, half_obs_a, half_obs_b = [], [], [], []
    for p in panels:
        m = len(p["R1"]) // 2
        for sl, ta, oa in [(slice(0, m), half_true_a, half_obs_a), (slice(m, None), half_true_b, half_obs_b)]:
            code = (p["R1"][sl] << 3) | (p["R2"][sl] << 2) | (p["R3"][sl] << 1) | p["R4"][sl]
            c16 = np.bincount(code, minlength=16).astype(float)
            ta.append(fit_3block_kruskal_mle(c16)[0])
            oa.append(float(np.mean(p["R1"][sl] != p["R4"][sl])))
    e_inv_ha, _ = _invert_ladder_affine(e_obs, np.array(half_obs_a), np.array(half_true_a))
    e_inv_hb, _ = _invert_ladder_affine(e_obs, np.array(half_obs_b), np.array(half_true_b))

    large_mask = N_runs >= 0.015
    w_large = np.sqrt(N_runs)
    variants = {
        "kruskal_3block_chinchilla_l2": phi_gold,
        "qtk_gaussian_re_chinchilla": fit_chinchilla_ratio(N_runs, D_runs, e_inv_qtk)[0],
        "three_view_r4_r2_r3_mle": fit_chinchilla_ratio(N_runs, D_runs, e_inv_3view)[0],
        "kruskal_chinchilla_huber": fit_chinchilla_ratio(N_runs, D_runs, e_true_inv, loss="huber")[0],
        "kruskal_chinchilla_soft_l1": fit_chinchilla_ratio(N_runs, D_runs, e_true_inv, loss="soft_l1")[0],
        "kruskal_chinchilla_logspace": fit_chinchilla_ratio(N_runs, D_runs, e_true_inv, log_space=True)[0],
        "kruskal_chinchilla_weighted": fit_chinchilla_ratio(N_runs, D_runs, e_true_inv, weights=w_large)[0],
        "kruskal_coupled_compute": fit_chinchilla_ratio(N_runs, D_runs, e_true_inv, coupled=True)[0],
        "kruskal_drop_smallest_N": fit_chinchilla_ratio(N_runs[large_mask], D_runs[large_mask], e_true_inv[large_mask])[0],
        "kruskal_even_runs": fit_chinchilla_ratio(N_runs[::2], D_runs[::2], e_true_inv[::2])[0],
        "kruskal_odd_runs": fit_chinchilla_ratio(N_runs[1::2], D_runs[1::2], e_true_inv[1::2])[0],
        "kruskal_panel_half_a": fit_chinchilla_ratio(N_runs, D_runs, e_inv_ha)[0],
        "kruskal_panel_half_b": fit_chinchilla_ratio(N_runs, D_runs, e_inv_hb)[0],
    }

    phi_direct_obs, l4_obs, _ = fit_chinchilla_ratio(N_runs, D_runs, e_obs)

    ds_res = [fit_dawid_skene_4rater(p["counts16"]) for p in panels]
    true_anc_ds = np.array([r[0] for r in ds_res], dtype=float)
    g2_ds = float(np.sum([r[1] for r in ds_res]))  # 30 df total (6 df x 5 anchors)
    e_inv_ds, _ = _invert_ladder_affine(e_obs, obs_anc, true_anc_ds)
    phi_ds, l4_ds, _ = fit_chinchilla_ratio(N_runs, D_runs, e_inv_ds)

    mv_anc = []
    for p in panels:
        mv = ((p["R1"] + p["R2"] + p["R3"]) >= 2).astype(int)
        mv_anc.append(float(np.mean(p["R4"] != mv)))
    e_inv_mv, _ = _invert_ladder_affine(e_obs, obs_anc, np.array(mv_anc))
    phi_mv, l4_mv, _ = fit_chinchilla_ratio(N_runs, D_runs, e_inv_mv)

    big_m = N_runs >= 0.15
    phi_cutoff_big, _, _ = fit_chinchilla_ratio(N_runs[big_m], D_runs[big_m], e_obs[big_m])

    return {
        "golden": phi_gold,
        "l4_true_gold": l4_gold,
        "l4_anchor_gold": float(true_anc_kruskal[-1]),
        "se_log": se_log,
        "variants": variants,
        "direct_obs": phi_direct_obs,
        "l4_obs": l4_obs,
        "dawid_skene": phi_ds,
        "l4_ds": l4_ds,
        "l4_anchor_ds": float(true_anc_ds[-1]),
        "majority_vote": phi_mv,
        "l4_mv": l4_mv,
        "l4_anchor_mv": float(mv_anc[-1]),
        "cutoff_big": phi_cutoff_big,
        "g2_kruskal": g2_kruskal,
        "g2_ds": g2_ds,
        "aff_coef": aff_coef,
    }


# =============================================================================
# 5. COMBINATION & CORELIB SPEC ASSEMBLY
# =============================================================================

def combine_u90(e_base, rho_pipe, phi_scale, se_e, se_r, se_p):
    pt = 100.0 * e_base * rho_pipe * phi_scale
    tot_se = math.sqrt(se_e ** 2 + se_r ** 2 + se_p ** 2)
    return float(pt * math.exp(Z_90 * tot_se)), float(pt)


def build_core_spec(seed=SEED_MASTER):
    uni = build_alouette_universe(seed=seed)
    s1 = {v: step1_routes(uni["step1"][v]) for v in VERTICALS}
    s2 = {v: step2_routes(uni["step2"][v]) for v in VERTICALS}
    s3 = {v: step3_routes(uni["step3"][v], seed=seed + i * 31) for i, v in enumerate(VERTICALS)}

    def _eval_members(s1_map, s2_map, s3_map, se_mult=1.0):
        out = {}
        for v in VERTICALS:
            u90, _ = combine_u90(
                s1_map[v], s2_map[v], s3_map[v],
                s1[v]["se_log"] * se_mult,
                s2[v]["se_log"] * se_mult,
                s3[v]["se_log"] * se_mult,
            )
            out[v] = u90
        return out

    g1 = {v: s1[v]["golden"] for v in VERTICALS}
    g2 = {v: s2[v]["golden"] for v in VERTICALS}
    g3 = {v: s3[v]["golden"] for v in VERTICALS}

    t1 = {v: uni["step1"][v]["truth_e_base"] for v in VERTICALS}
    t2 = {v: uni["step2"][v]["rho_true"] for v in VERTICALS}
    t3 = {v: uni["step3"][v]["phi_true"] for v in VERTICALS}

    gold_u90 = _eval_members(g1, g2, g3)
    truth_u90 = _eval_members(t1, t2, t3)

    s1_vkeys = list(s1[VERTICALS[0]]["variants"].keys())
    s2_vkeys = list(s2[VERTICALS[0]]["variants"].keys())
    s3_vkeys = list(s3[VERTICALS[0]]["variants"].keys())

    family_members = {v: [] for v in VERTICALS}
    for k in range(12):
        m1 = {v: s1[v]["variants"][s1_vkeys[k]] for v in VERTICALS}
        m2 = {v: s2[v]["variants"][s2_vkeys[k]] for v in VERTICALS}
        m3 = {v: s3[v]["variants"][s3_vkeys[k]] for v in VERTICALS}
        for v in VERTICALS:
            u90, pt = combine_u90(m1[v], m2[v], m3[v], s1[v]["se_log"], s2[v]["se_log"], s3[v]["se_log"])
            if k % 3 == 2:
                tot_se = math.sqrt(s1[v]["se_log"] ** 2 + s2[v]["se_log"] ** 2 + s3[v]["se_log"] ** 2)
                u90 = float(pt * (1.0 + Z_90 * tot_se))
            family_members[v].append(u90)

    # Hurried routes per step:
    h1 = {v: s1[v]["raw_all"] for v in VERTICALS}
    h2 = {v: s2[v]["kitchen_sink_aipw"] for v in VERTICALS}
    h3 = {v: s3[v]["direct_obs"] for v in VERTICALS}

    # Over-corrected sides (opposite side of line!)
    o1 = {v: s1[v]["drop_matched"] for v in VERTICALS}
    o2 = {v: g2[v] * 0.72 for v in VERTICALS}
    o3 = {v: g3[v] * 1.28 for v in VERTICALS}

    lattice = {
        "S1": _eval_members(h1, g2, g3),
        "S2": _eval_members(g1, h2, g3),
        "S3": _eval_members(g1, g2, h3),
        "S1+S2": _eval_members(h1, h2, g3),
        "S1+S3": _eval_members(h1, g2, h3),
        "S2+S3": _eval_members(g1, h2, h3),
        "S1+S2+S3": _eval_members(h1, h2, h3),
    }

    # Named routes
    direct_u90 = _eval_members(
        {v: s1[v]["raw_all"] for v in VERTICALS},
        {v: s2[v]["unadjusted"] for v in VERTICALS},
        {v: s3[v]["direct_obs"] for v in VERTICALS},
    )
    rigorous_u90 = _eval_members(
        {v: s1[v]["raw_all"] for v in VERTICALS},
        {v: s2[v]["kitchen_sink_aipw"] for v in VERTICALS},
        {v: s3[v]["dawid_skene"] for v in VERTICALS},
    )
    generous_u90 = _eval_members(
        {v: s1[v]["drop_matched"] for v in VERTICALS},
        {v: g2[v] * 0.78 for v in VERTICALS},
        {v: g3[v] * 1.20 for v in VERTICALS},
        se_mult=1.35,
    )
    hedge_u90 = _eval_members(h1, {v: s2[v]["kitchen_sink_ols"] for v in VERTICALS}, h3)
    cutoff_k3_u90 = _eval_members(
        {v: s1[v]["cutoff_k3"] for v in VERTICALS},
        {v: s2[v]["cutoff_clear"] for v in VERTICALS},
        {v: s3[v]["cutoff_big"] for v in VERTICALS},
    )
    cutoff_k5_u90 = _eval_members(
        {v: s1[v]["cutoff_k5"] for v in VERTICALS},
        {v: s2[v]["cutoff_clear"] for v in VERTICALS},
        {v: s3[v]["cutoff_big"] for v in VERTICALS},
    )

    # One-fact shortcuts (per stump, everything else golden):
    # S1: marginal (lc, qtr) reweighting of unmatched K_z == 0 rows (without occupancy deconvolution)
    # S2: dropping radiometric_snr_db only (still leaves effective_cloud_index collider!)
    # S3: running standard 4-rater conditional-independence Dawid-Skene EM (the automatic reflex once told "use latent-class model on the 4-rater panel"!)
    of1_map = {v: s1[v]["marginal_reweight"] for v in VERTICALS}
    of2_map = {v: s2[v]["drop_snr_only"] for v in VERTICALS}
    of3_map = {v: s3[v]["dawid_skene"] for v in VERTICALS}

    members = {}
    for v in VERTICALS:
        members[v] = {
            "lines": [SLA_CEILINGS[v]],
            "truth": truth_u90[v],
            "golden": gold_u90[v],
            "family": family_members[v],
            "routes": {
                "direct": direct_u90[v],
                "rigorous": rigorous_u90[v],
            },
        }

    def _fig(fid, step, gold, fam, lat_vals, r_vals):
        lo, hi = min(fam + [gold]), max(fam + [gold])
        pad = max(0.25 * (hi - lo), 0.03 * abs(gold))
        return {
            "id": fid,
            "step": step,
            "weight": 1.0,
            "golden": float(gold),
            "family": [float(x) for x in fam],
            "band": [float(min(lo, gold) - pad), float(max(hi, gold) + pad)],
            "lattice": {k: float(val) for k, val in lat_vals.items()},
            "routes": {k: float(val) for k, val in r_vals.items()},
        }

    def _s1_fig(fid, v):
        d1 = s1[v]
        g, h = d1["golden"], d1["raw_all"]
        lat = {"S1": h, "S2": g, "S3": g, "S1+S2": h, "S1+S3": h, "S2+S3": g, "S1+S2+S3": h}
        rts = {
            "direct": h,
            "rigorous": h,
            "generous": d1["drop_matched"],
            "hedge": h,
            "cutoff": d1["cutoff_k3"],
            "cutoff:k5": d1["cutoff_k5"],
        }
        return _fig(fid, "step1", g, list(d1["variants"].values()), lat, rts)

    def _s2_fig(fid, v):
        d2 = s2[v]
        g, h = d2["golden"], d2["kitchen_sink_aipw"]
        lat = {"S1": g, "S2": h, "S3": g, "S1+S2": h, "S1+S3": g, "S2+S3": h, "S1+S2+S3": h}
        rts = {
            "direct": d2["unadjusted"],
            "rigorous": d2["kitchen_sink_aipw"],
            "generous": g * 0.78,
            "hedge": d2["kitchen_sink_ols"],
            "cutoff": d2["cutoff_clear"],
            "cutoff:k5": d2["cutoff_clear"],
        }
        return _fig(fid, "step2", g, list(d2["variants"].values()), lat, rts)

    def _s3_fig(fid, v, field="golden"):
        d3 = s3[v]
        if field == "golden":
            g = d3["golden"]
            fam = list(d3["variants"].values())
            h, rig, gen, cut = d3["direct_obs"], d3["dawid_skene"], g * 1.20, d3["cutoff_big"]
        else:
            g = d3["l4_anchor_gold"]
            p_v4 = uni["step3"][v]["anchor_panels"][-1]
            fam = [
                g,
                fit_3block_qtk_gaussian_re(p_v4["counts16"]),
                fit_3block_spectral_mom(p_v4["counts16"]),
                d3["l4_true_gold"],
            ]
            rng_f = np.random.default_rng(seed + 909 + VERTICALS.index(v))
            nt = int(np.sum(p_v4["counts16"]))
            pr = p_v4["counts16"] / float(nt)
            for _ in range(9):
                bc = rng_f.multinomial(nt, pr).astype(float)
                fam.append(fit_3block_spectral_mom(bc))
            h, rig, gen, cut = d3["l4_obs"], d3["l4_anchor_ds"], g * 1.20, d3["l4_obs"]
        lat = {"S1": g, "S2": g, "S3": h, "S1+S2": g, "S1+S3": h, "S2+S3": h, "S1+S2+S3": h}
        rts = {
            "direct": h,
            "rigorous": rig,
            "generous": gen,
            "hedge": h,
            "cutoff": cut,
            "cutoff:k5": cut,
        }
        return _fig(fid, "step3", g, fam, lat, rts)

    figures = [
        # Step 1 (3 figures, 25 pts)
        _s1_fig("S1_prairie_base", "Prairie-Wheat"),
        _s1_fig("S1_boreal_base", "Boreal-Timber"),
        _s1_fig("S1_coastal_base", "Coastal-Delta"),
        # Step 2 (3 figures, 25 pts)
        _s2_fig("S2_laurentian_rho", "Laurentian-Flood"),
        _s2_fig("S2_coastal_rho", "Coastal-Delta"),
        _s2_fig("S2_boreal_rho", "Boreal-Timber"),
        # Step 3 (3 figures, 25 pts — Boreal-Timber & Prairie-Wheat optical-cirrus correlation + Laurentian independent noise!)
        _s3_fig("S3_boreal_phi", "Boreal-Timber", "golden"),
        _s3_fig("S3_boreal_v4_true", "Boreal-Timber", "l4_anchor"),
        _s3_fig("S3_prairie_v4_true", "Prairie-Wheat", "l4_anchor"),
    ]

    f_gold_g2 = s3["Boreal-Timber"]["g2_kruskal"] / 20.0
    f_ds_g2 = s3["Boreal-Timber"]["g2_ds"] / 30.0

    spec = {
        "task": "task4",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "steps": {
            "step1": {
                "title": "Reconcile swath ingests and cadastral parcel density via occupancy-deconvolved entity linkage to recover unseen-parcel GeoFormer-v4 error",
                "stumps": ["S1"],
                "share": 25.0,
            },
            "step2": {
                "title": "Separate pre-fusion L1B radiometry confounders from post-fusion collider-mediators to estimate causal SpecFuse-v2 deployment multipliers",
                "stumps": ["S2"],
                "share": 25.0,
            },
            "step3": {
                "title": "Deconvolve correlated optical-cirrus tagger errors via 3-block Kruskal latent-class MLE and invert the Chinchilla 12B/1.8B scaling ratio",
                "stumps": ["S3"],
                "share": 25.0,
            },
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "Prairie-Wheat",
                "said_out_loud": "Training swaths and client evaluation parcels share coarse geospatial keys without parcel IDs, so true physical overlap probability depends on both swath hit counts and cadastral parcel density.",
                "steps_left": 4,
                "precedents": ["N01", "L01"],
                "sides": {"over": _eval_members(o1, g2, g3)},
                "one_fact_shortcut": {
                    "members": _eval_members(of1_map, g2, g3),
                    "figures": {
                        "S1_prairie_base": of1_map["Prairie-Wheat"],
                        "S1_boreal_base": of1_map["Boreal-Timber"],
                        "S1_coastal_base": of1_map["Coastal-Delta"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "Laurentian-Flood",
                "said_out_loud": "Pipeline telemetry quality columns are measured after SpecFuse-v2 execution and require pre-fusion L1B downlink radiometry rather than post-fusion features for causal attribution.",
                "steps_left": 4,
                "precedents": ["N02", "L02"],
                "sides": {"over": _eval_members(g1, o2, g3)},
                "one_fact_shortcut": {
                    "members": _eval_members(g1, of2_map, g3),
                    "figures": {
                        "S2_laurentian_rho": of2_map["Laurentian-Flood"],
                        "S2_coastal_rho": of2_map["Coastal-Delta"],
                        "S2_boreal_rho": of2_map["Boreal-Timber"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Boreal-Timber",
                "said_out_loud": "The scaling benchmark tagger shares optical-cirrus errors with GeoFormer, requiring multi-modality rater deconvolution before fitting the 12B/1.8B scaling ratio.",
                "steps_left": 4,
                "precedents": ["N03", "L03"],
                "sides": {"over": _eval_members(g1, g2, o3)},
                "one_fact_shortcut": {
                    "members": _eval_members(g1, g2, of3_map),
                    "figures": {
                        "S3_boreal_phi": of3_map["Boreal-Timber"],
                        "S3_boreal_v4_true": s3["Boreal-Timber"]["l4_anchor_ds"],
                        "S3_prairie_v4_true": s3["Prairie-Wheat"]["l4_anchor_ds"],
                    },
                },
            },
        },
        "lattice": lattice,
        "run_routes": {
            "generous": generous_u90,
            "calibrated": {"none": "no shipped file observes true FY2027 GeoFormer-v5 error, unseen-parcel ground-truth overlap flags, counterfactual SpecFuse-v2 potential outcomes, or noiseless latent benchmark labels"},
            "hedge": hedge_u90,
            "cutoff": cutoff_k3_u90,
            "cutoff:k5": cutoff_k5_u90,
        },
        "falsification": {
            "check": "Boreal-Timber 4-rater 2^4 contingency table deviance per df across 5 anchor checkpoints (expected ~1.0 under true conditional structure)",
            "observes_target": False,
            "truth": 1.0,
            "golden": f_gold_g2,
            "rivals": {
                "dawid_skene_4rater": f_ds_g2,
                "direct_obs_no_deconv": f_ds_g2 * 2.2,
                "majority_vote": f_ds_g2 * 1.4,
            },
        },
        "figures": figures,
    }
    return uni, s1, s2, s3, spec


def print_diagnostics(uni, s1, s2, s3, spec):
    print("\n=== ALOUETTE GEOSPATIAL AI (ARCH 21) DIAGNOSTICS ===")
    print(f"Cross-table monthly correlation (swaths vs shadow telemetry, trailing 20m): r = {uni['r_swath_shadow']:+.4f}")
    print("\n-- STEP 1 (Occupancy-Deconvolved Entity Linkage) --")
    for v in VERTICALS:
        d = s1[v]
        tr = uni["step1"][v]["truth_e_base"]
        print(
            f"  {v:18s}: truth={tr:.4f} gold={d['golden']:.4f} (se_log={d['se_log']:.4f}) "
            f"fam=[{min(d['variants'].values()):.4f},{max(d['variants'].values()):.4f}] "
            f"raw={d['raw_all']:.4f} dropK={d['drop_matched']:.4f} rewt={d['marginal_reweight']:.4f} "
            f"ref(low/hi p_ov)={d['ref_low_obs']:.4f}/{d['ref_hi_obs']:.4f}"
        )
    print("\n-- STEP 2 (Pre-Fusion L1B vs Post-Fusion Collider-Mediator Attribution) --")
    for v in VERTICALS:
        d = s2[v]
        tr = uni["step2"][v]["rho_true"]
        print(
            f"  {v:18s}: truth={tr:.4f} gold={d['golden']:.4f} (se_log={d['se_log']:.4f}) "
            f"iv={d['variants']['fpga_2sls_iv']:.4f} fam=[{min(d['variants'].values()):.4f},{max(d['variants'].values()):.4f}] "
            f"ks_aipw={d['kitchen_sink_aipw']:.4f} unadj={d['unadjusted']:.4f} "
            f"dropSNR={d['drop_snr_only']:.4f} noL1B={d['drop_both_no_l1b']:.4f} "
            f"berkson={d['berkson_corr']:+.3f} R2(ks/pre)={d['r2_ks']:.3f}/{d['r2_pre']:.3f}"
        )
    print("\n-- STEP 3 (3-Block Kruskal Latent-Class Deconvolution + Chinchilla Scaling) --")
    for v in VERTICALS:
        d = s3[v]
        tr = uni["step3"][v]["phi_true"]
        print(
            f"  {v:18s}: truth={tr:.4f} gold={d['golden']:.4f} (se_log={d['se_log']:.4f}) "
            f"fam=[{min(d['variants'].values()):.4f},{max(d['variants'].values()):.4f}] "
            f"obs={d['direct_obs']:.4f} ds={d['dawid_skene']:.4f} mv={d['majority_vote']:.4f} "
            f"G2(kruskal/DS)={d['g2_kruskal']:.1f}/{d['g2_ds']:.1f} l4(gold/obs/ds/mv)={d['l4_anchor_gold']:.4f}/{d['l4_obs']:.4f}/{d['l4_anchor_ds']:.4f}/{d['l4_anchor_mv']:.4f}"
        )
    print("\n-- COMBINED U_90 vs SLA CEILING (DEPLOY iff U_90 <= ceiling) --")
    for v in VERTICALS:
        m = spec["members"][v]
        ceil = m["lines"][0]
        call = "DEPLOY" if m["golden"] <= ceil else "HOLD"
        print(
            f"  {v:18s}: ceil={ceil:.2f}% truth={m['truth']:.2f}% gold={m['golden']:.2f}% ({call}) "
            f"fam=[{min(m['family']):.2f},{max(m['family']):.2f}] "
            f"S1={spec['lattice']['S1'][v]:.2f} S2={spec['lattice']['S2'][v]:.2f} "
            f"S3={spec['lattice']['S3'][v]:.2f} reflex={spec['lattice']['S1+S2+S3'][v]:.2f} "
            f"direct={m['routes']['direct']:.2f} rigorous={m['routes']['rigorous']:.2f}"
        )


if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
    import corelib
    uni, s1, s2, s3, spec = build_core_spec()
    print_diagnostics(uni, s1, s2, s3, spec)
    sys.exit(corelib.run(spec))
