#!/usr/bin/env python3
"""ag_task12 (v4) core: Waitemata Mutual Bank Ltd (New Zealand, NZD)
2027 Flagship Regional SME Revolving Credit-Line Expansion Opportunity Sizing
under NZ IFRS 9 Expected Credit Loss (ECL = PD x EAD_Multiple x LGD).

Three strictly independent ALL-HARD analytical steps on distinct axes and
disjoint operational records (Level 5: 25/25/25 + 15 REC + 10 IF = 100):
  Step 1 (who,  adverse_selection_into_option):
      2027 Marginal 12-Month Taker PD (%) at filed 2027 excess spread over
      contemporaneous RBNZ/sector benchmark (Bivariate Probit selection vs
      borrower scorecards / raw-rate regressions / book taker averages).
  Step 2 (what, second_channel_past_plateau):
      2027 Total Obligor EAD Multiple (% of primary committed revolving limit)
      combining capped primary overdraft draw and post-plateau spillover into
      linked trade-finance / commercial-card sub-facilities.
  Step 3 (when, route_pre_emption):
      2027 Economic LGD (% of EAD) after discontinuing the 2020-2026 Crown SME
      Co-Guarantee Buyout route, which pre-empted slow receiverships in
      TARA-ENERGY and mid-workout seasonal dairy cures in WAIK-DAIRY.

Ends on sys.exit(corelib.run(spec)).
"""
import itertools
import math
import os
import sys
import warnings

import numpy as np
from scipy import optimize, special, stats

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 4127
BUDGET_NZD_M = 120.0  # Single flagship 2027 primary revolving-limit allocation

BOOKS = [
    "WAIK-DAIRY",
    "BOPL-HORT",
    "HAWK-FOOD",
    "CANT-LOGI",
    "AUCK-TECH",
    "TARA-ENERGY",
]

# Proposal terms (filed in expansion_proposals_2027.xlsx)
# Pre-ECL net margin (% of committed primary revolving limit) = Gross_Margin - Opex
PROPOSAL_META = {
    "WAIK-DAIRY": {
        "name": "Waikato Dairy & Pastoral",
        "pre_ecl_margin_pct": 3.74,
        "offer_spread_2027_bps": 15.0,
        "s1_hist_spread_mean": 128.0,
        "s1_hist_spread_sd": 20.0,
        "s1_pd_intercept": -1.68,
        "s2_hist_u0_mean": 0.56,
        "s2_hist_rsub_mean": 0.24,
        "s2_2027_u0_mean": 0.28,
        "s2_2027_u0_sd": 0.05,
        "s2_2027_rsub_mean": 0.56,
        "s2_2027_rsub_sd": 0.03,
        # S3: early unviable-farm liquidations (months 1-5), seasonal milk-payout cures (months 9-18),
        # Crown buyout claim window (months 3-9) pre-empts late dairy cures while leaving ~22% late risk set
        "s3_k1": 3.15, "s3_lam1": 13.5,
        "s3_k2": 0.72, "s3_lam2": 32.0,
        "s3_q3": 0.78, "s3_mu3": math.log(5.4), "s3_sig3": 0.35,
    },
    "BOPL-HORT": {
        "name": "Bay of Plenty Horticulture",
        "pre_ecl_margin_pct": 2.54,
        "offer_spread_2027_bps": 38.0,
        "s1_hist_spread_mean": 58.0,
        "s1_hist_spread_sd": 26.0,
        "s1_pd_intercept": -2.04,
        "s2_hist_u0_mean": 0.45,
        "s2_hist_rsub_mean": 0.14,
        "s2_2027_u0_mean": 0.42,
        "s2_2027_u0_sd": 0.07,
        "s2_2027_rsub_mean": 0.06,
        "s2_2027_rsub_sd": 0.02,
        # S3: very low Crown buyout share -> clean #2 & over_S3 catch-basin
        "s3_k1": 1.15, "s3_lam1": 7.0,
        "s3_k2": 1.95, "s3_lam2": 18.0,
        "s3_q3": 0.08, "s3_mu3": math.log(7.5), "s3_sig3": 0.40,
    },
    "HAWK-FOOD": {
        "name": "Hawke Bay Food Processing",
        "pre_ecl_margin_pct": 2.36,
        "offer_spread_2027_bps": 30.0,
        "s1_hist_spread_mean": 52.0,
        "s1_hist_spread_sd": 26.0,
        "s1_pd_intercept": -2.14,
        "s2_hist_u0_mean": 0.44,
        "s2_hist_rsub_mean": 0.12,
        "s2_2027_u0_mean": 0.45,
        "s2_2027_u0_sd": 0.07,
        "s2_2027_rsub_mean": 0.02,
        "s2_2027_rsub_sd": 0.01,
        # S3: low buyout share & tiny r_sub -> clean #3 & over_S1 / over_S2 / generous catch-basin
        "s3_k1": 1.12, "s3_lam1": 6.8,
        "s3_k2": 2.00, "s3_lam2": 18.0,
        "s3_q3": 0.08, "s3_mu3": math.log(7.2), "s3_sig3": 0.40,
    },
    "CANT-LOGI": {
        "name": "Canterbury Freight & Logistics",
        "pre_ecl_margin_pct": 5.30,
        "offer_spread_2027_bps": 118.0,
        "s1_hist_spread_mean": 24.0,
        "s1_hist_spread_sd": 18.0,
        "s1_pd_intercept": -1.66,
        "s2_hist_u0_mean": 0.48,
        "s2_hist_rsub_mean": 0.16,
        "s2_2027_u0_mean": 0.52,
        "s2_2027_u0_sd": 0.07,
        "s2_2027_rsub_mean": 0.14,
        "s2_2027_rsub_sd": 0.035,
        "s3_k1": 1.05, "s3_lam1": 9.8,
        "s3_k2": 2.05, "s3_lam2": 13.8,
        "s3_q3": 0.20, "s3_mu3": math.log(6.5), "s3_sig3": 0.38,
    },
    "AUCK-TECH": {
        "name": "Auckland Commercial Services",
        "pre_ecl_margin_pct": 7.70,
        "offer_spread_2027_bps": 70.0,
        "s1_hist_spread_mean": 68.0,
        "s1_hist_spread_sd": 28.0,
        "s1_pd_intercept": -1.66,
        "s2_hist_u0_mean": 0.42,
        "s2_hist_rsub_mean": 0.12,
        "s2_2027_u0_mean": 0.87,
        "s2_2027_u0_sd": 0.035,
        "s2_2027_rsub_mean": 0.55,
        "s2_2027_rsub_sd": 0.025,
        "s3_k1": 1.02, "s3_lam1": 12.2,
        "s3_k2": 2.05, "s3_lam2": 11.8,
        "s3_q3": 0.16, "s3_mu3": math.log(6.8), "s3_sig3": 0.38,
    },
    "TARA-ENERGY": {
        "name": "Taranaki Energy & Engineering",
        "pre_ecl_margin_pct": 5.45,
        "offer_spread_2027_bps": 62.0,
        "s1_hist_spread_mean": 62.0,
        "s1_hist_spread_sd": 26.0,
        "s1_pd_intercept": -1.72,
        "s2_hist_u0_mean": 0.50,
        "s2_hist_rsub_mean": 0.18,
        "s2_2027_u0_mean": 0.52,
        "s2_2027_u0_sd": 0.06,
        "s2_2027_rsub_mean": 0.18,
        "s2_2027_rsub_sd": 0.035,
        # S3: fast self-cures (months 0-3), slow receiverships (months 8-18),
        # Crown buyout window (months 3-9) pre-empts slow receiverships while leaving ~20% late risk set
        "s3_k1": 0.52, "s3_lam1": 34.0,
        "s3_k2": 3.55, "s3_lam2": 10.2,
        "s3_q3": 0.80, "s3_mu3": math.log(5.2), "s3_sig3": 0.34,
    },
}

# Universal DGP constants
S1_TRUE = {
    "alpha0": 1.06,
    "alpha_s": 1.24,    # per 100 bps excess spread -> acceptance ~81% at 15bps down to ~22% at 148bps
    "alpha_x": 0.24,    # per 100 bureau pts
    "alpha_d": 0.12,    # per unit debt/EBITDA
    "gamma_x": 0.52,    # per 100 bureau pts
    "gamma_d": 0.20,    # per unit debt/EBITDA
    "rho": 0.78,        # unobserved liquidity-stress selection correlation
}

S2_TRUE = {
    "cap1": 0.96,       # primary overdraft operational block cap
    "tau": 0.90,        # Channel 1 distress plateau threshold triggering Channel 2 spillover
    "mu_z": 0.27,       # mean pre-default liquidity shock (multiples of L_od)
    "sd_z": 0.065,      # SD of liquidity shock -> flat C2 below u0~0.63, sharp ramp above u0~0.70
    "base_c2": 0.04,    # routine baseline Channel 2 utilization share of r_sub
    "kappa": 2.25,      # spillover pass-through into Channel 2 once past plateau
    "cap2": 0.96,       # Channel 2 cap share of r_sub
    "noise_c1": 0.026,  # idiosyncratic Channel 1 noise
    "noise_c2": 0.018,  # idiosyncratic Channel 2 noise
}

S3_TRUE = {
    "lgd_cure": 8.5,    # % economic loss given cure (admin + accrued interest haircut)
    "lgd_cure_sd": 3.0,
    "lgd_liq": 70.0,    # % economic loss given forced receivership liquidation
    "lgd_liq_sd": 8.5,
    "lgd_buyout": 13.0, # % net loss under 2020-2026 Crown Co-Guarantee Buyout
    "lgd_buyout_sd": 2.8,
    "horizon_m": 36.0,
}

# 8-point Gauss-Legendre nodes/weights on [0, 1] for fast exact Phi_2 (<1e-7 error)
_GL_X, _GL_W = np.polynomial.legendre.leggauss(8)
_GL_U = 0.5 * (_GL_X + 1.0)
_GL_WT = 0.5 * _GL_W
_INV_SQRT2PI = 1.0 / math.sqrt(2.0 * math.pi)
_INV_2PI = 1.0 / (2.0 * math.pi)


def phi2_vec(a, b, rho):
    """Vectorized exact bivariate standard normal CDF P(Z1 <= a, Z2 <= b; rho)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    pa = np.clip(special.ndtr(a), 1e-12, 1.0 - 1e-12)
    u_grid = pa[:, None] * _GL_U[None, :]
    z = special.ndtri(np.clip(u_grid, 1e-15, 1.0 - 1e-15))
    denom = math.sqrt(max(1e-12, 1.0 - rho * rho))
    inner = special.ndtr((b[:, None] - rho * z) / denom)
    return np.clip(pa * (inner @ _GL_WT), 1e-15, np.minimum(pa, special.ndtr(b)))


def _rbnz_benchmark(month_idx, book_idx):
    """Realistic 2022-2026 NZ OCR + sector wholesale SME benchmark rate (%)."""
    t = np.asarray(month_idx, dtype=float)
    ocr = 4.60 + 3.65 * np.exp(-0.5 * ((t - 24.0) / 14.0) ** 2) + 0.55 * (t / 59.0)
    sector_add = np.array([0.25, 0.35, 0.30, 0.55, 0.45, 0.65])[book_idx]
    return ocr + sector_add


def simulate_world(seed=SEED):
    """Generate three completely disjoint operational archives plus 2027 target cohorts."""
    rng = np.random.default_rng(seed)

    # =========================================================================
    # STEP 1 WORLD: 36,000 SME credit-line expansion offers (2022-2026)
    # =========================================================================
    n_per_book_s1 = 6000
    b_idx_list, m_idx_list, x_list, d_list, s_list = [], [], [], [], []
    mkt_list, offrate_list, acc_list, def_list = [], [], [], []

    for bi, bk in enumerate(BOOKS):
        meta = PROPOSAL_META[bk]
        n = n_per_book_s1
        m_idx = rng.integers(0, 60, size=n)
        x = np.clip(rng.normal(680.0, 60.0, size=n), 510.0, 830.0)
        d = np.clip(rng.normal(3.1, 0.90, size=n), 0.8, 6.2)

        n_core = int(0.74 * n)
        n_pilot = n - n_core
        s_core = np.clip(rng.normal(meta["s1_hist_spread_mean"], meta["s1_hist_spread_sd"], size=n_core), 10.0, 165.0)
        s_pilot = rng.uniform(10.0, 165.0, size=n_pilot)
        s = np.concatenate([s_core, s_pilot])
        rng.shuffle(s)

        mkt = _rbnz_benchmark(m_idx, bi)
        risk_tier_add = 0.85 * np.maximum(0.0, (700.0 - x) / 100.0)
        off_rate = mkt + risk_tier_add + s / 100.0

        e1 = rng.normal(0.0, 1.0, size=n)
        e2 = S1_TRUE["rho"] * e1 + math.sqrt(1.0 - S1_TRUE["rho"] ** 2) * rng.normal(0.0, 1.0, size=n)

        mu_a = (
            S1_TRUE["alpha0"]
            - S1_TRUE["alpha_s"] * (s / 100.0)
            - S1_TRUE["alpha_x"] * ((x - 680.0) / 100.0)
            + S1_TRUE["alpha_d"] * (d - 3.0)
        )
        mu_d = (
            meta["s1_pd_intercept"]
            - S1_TRUE["gamma_x"] * ((x - 680.0) / 100.0)
            + S1_TRUE["gamma_d"] * (d - 3.0)
        )
        acc = (mu_a + e1 > 0.0).astype(int)
        dft = (mu_d + e2 > 0.0).astype(int)

        b_idx_list.append(np.full(n, bi, dtype=int))
        m_idx_list.append(m_idx)
        x_list.append(x)
        d_list.append(d)
        s_list.append(s)
        mkt_list.append(mkt)
        offrate_list.append(off_rate)
        acc_list.append(acc)
        def_list.append(dft)

    s1_data = {
        "book": np.concatenate(b_idx_list),
        "month": np.concatenate(m_idx_list),
        "year": 2022 + np.concatenate(m_idx_list) // 12,
        "score": np.concatenate(x_list),
        "dscr_lev": np.concatenate(d_list),
        "spread_bps": np.concatenate(s_list),
        "mkt_rate": np.concatenate(mkt_list),
        "offered_rate": np.concatenate(offrate_list),
        "accepted": np.concatenate(acc_list),
        "default": np.concatenate(def_list),
    }

    s1_2027 = {}
    for bi, bk in enumerate(BOOKS):
        n27 = 1600
        x27 = np.clip(rng.normal(680.0, 60.0, size=n27), 510.0, 830.0)
        d27 = np.clip(rng.normal(3.1, 0.90, size=n27), 0.8, 6.2)
        s27 = np.full(n27, PROPOSAL_META[bk]["offer_spread_2027_bps"])
        s1_2027[bk] = {"score": x27, "dscr_lev": d27, "spread_bps": s27, "book_idx": bi}

    # =========================================================================
    # STEP 2 WORLD: 7,200 defaulted revolving obligors (2022-2026) from two monthly ledgers
    # =========================================================================
    n_per_book_s2 = 1200
    s2_b, s2_y, s2_u0, s2_rsub, s2_lod, s2_od, s2_anc = [], [], [], [], [], [], []
    for bi, bk in enumerate(BOOKS):
        meta = PROPOSAL_META[bk]
        n = n_per_book_s2
        yr = rng.integers(2022, 2027, size=n)
        # 76% around moderate book history, 24% wide support including high-u0 spillover corner
        n_core = int(0.76 * n)
        n_wide = n - n_core
        u0_c = np.clip(rng.normal(meta["s2_hist_u0_mean"], 0.11, size=n_core), 0.15, 0.92)
        rs_c = np.clip(rng.normal(meta["s2_hist_rsub_mean"], 0.08, size=n_core), 0.00, 0.60)
        u0_w = rng.uniform(0.15, 0.93, size=n_wide)
        rs_w = rng.uniform(0.00, 0.60, size=n_wide)
        u0 = np.concatenate([u0_c, u0_w])
        rsub = np.concatenate([rs_c, rs_w])
        perm = rng.permutation(n)
        u0, rsub = u0[perm], rsub[perm]

        lod = np.clip(rng.lognormal(math.log(280.0), 0.45, size=n), 60.0, 1200.0)
        z = np.clip(rng.normal(S2_TRUE["mu_z"], S2_TRUE["sd_z"], size=n), 0.05, 0.65)
        od_det = np.minimum(S2_TRUE["cap1"], u0 + z)
        od_obs = np.clip(od_det + rng.normal(0.0, S2_TRUE["noise_c1"], size=n), 0.10, 1.02)

        overflow = np.maximum(0.0, u0 + z - S2_TRUE["tau"])
        anc_det = np.minimum(
            S2_TRUE["cap2"] * rsub,
            S2_TRUE["base_c2"] * rsub + S2_TRUE["kappa"] * overflow,
        )
        anc_det = np.where(rsub <= 1e-6, 0.0, anc_det)
        anc_obs = np.where(
            rsub <= 1e-6,
            0.0,
            np.clip(anc_det + rng.normal(0.0, S2_TRUE["noise_c2"] * (0.35 + rsub), size=n), 0.0, 1.02 * rsub),
        )

        s2_b.append(np.full(n, bi, dtype=int))
        s2_y.append(yr)
        s2_u0.append(u0)
        s2_rsub.append(rsub)
        s2_lod.append(lod)
        s2_od.append(od_obs)
        s2_anc.append(anc_obs)

    s2_data = {
        "book": np.concatenate(s2_b),
        "year": np.concatenate(s2_y),
        "u0": np.concatenate(s2_u0),
        "rsub": np.concatenate(s2_rsub),
        "lod_k": np.concatenate(s2_lod),
        "od_ratio": np.concatenate(s2_od),
        "anc_ratio": np.concatenate(s2_anc),
        "ead_mult_pct": 100.0 * (np.concatenate(s2_od) + np.concatenate(s2_anc)),
    }

    s2_2027 = {}
    for bi, bk in enumerate(BOOKS):
        meta = PROPOSAL_META[bk]
        n27 = 500
        u0_27 = np.clip(rng.normal(meta["s2_2027_u0_mean"], meta["s2_2027_u0_sd"], size=n27), 0.15, 0.93)
        rs_27 = np.clip(rng.normal(meta["s2_2027_rsub_mean"], meta["s2_2027_rsub_sd"], size=n27), 0.00, 0.60)
        lod_27 = np.clip(rng.lognormal(math.log(280.0), 0.45, size=n27), 60.0, 1200.0)
        s2_2027[bk] = {"u0": u0_27, "rsub": rs_27, "lod_k": lod_27, "book_idx": bi}

    # =========================================================================
    # STEP 3 WORLD: 13,200 defaulted SME workouts (2020-2026) with finite-window Crown buyout
    # =========================================================================
    n_per_book_s3 = 2200
    s3_b, s3_def_m, s3_time, s3_ev, s3_lgd, s3_ead = [], [], [], [], [], []
    for bi, bk in enumerate(BOOKS):
        meta = PROPOSAL_META[bk]
        n = n_per_book_s3
        def_m = rng.uniform(0.0, 82.0, size=n)
        max_fu = np.minimum(S3_TRUE["horizon_m"], 84.0 - def_m)

        t1 = meta["s3_lam1"] * rng.weibull(meta["s3_k1"], size=n)
        t2 = meta["s3_lam2"] * rng.weibull(meta["s3_k2"], size=n)
        # Defective independent Crown buyout hazard peaking during statutory claim window (months 3-9)
        buy_draw = rng.random(n) < meta["s3_q3"]
        t3 = np.where(buy_draw, rng.lognormal(meta["s3_mu3"], meta["s3_sig3"], size=n), 1e9)

        t_min = np.minimum(np.minimum(t1, t2), t3)
        ev = np.zeros(n, dtype=int)
        obs_t = np.minimum(t_min, max_fu)
        resolved = t_min <= max_fu
        ev[resolved & (t1 <= t2) & (t1 <= t3)] = 1
        ev[resolved & (t2 < t1) & (t2 <= t3)] = 2
        ev[resolved & (t3 < t1) & (t3 < t2)] = 3

        ead_k = np.clip(rng.lognormal(math.log(240.0), 0.50, size=n), 45.0, 1400.0)
        lgd = np.full(n, np.nan)
        lgd[ev == 1] = np.clip(rng.normal(S3_TRUE["lgd_cure"], S3_TRUE["lgd_cure_sd"], size=(ev == 1).sum()), 1.0, 24.0)
        lgd[ev == 2] = np.clip(rng.normal(S3_TRUE["lgd_liq"], S3_TRUE["lgd_liq_sd"], size=(ev == 2).sum()), 36.0, 96.0)
        lgd[ev == 3] = np.clip(rng.normal(S3_TRUE["lgd_buyout"], S3_TRUE["lgd_buyout_sd"], size=(ev == 3).sum()), 3.0, 26.0)

        s3_b.append(np.full(n, bi, dtype=int))
        s3_def_m.append(def_m)
        s3_time.append(np.maximum(0.05, obs_t))
        s3_ev.append(ev)
        s3_lgd.append(lgd)
        s3_ead.append(ead_k)

    s3_data = {
        "book": np.concatenate(s3_b),
        "def_month": np.concatenate(s3_def_m),
        "def_year": 2020 + (np.concatenate(s3_def_m) // 12).astype(int),
        "time_m": np.concatenate(s3_time),
        "event": np.concatenate(s3_ev),
        "lgd_pct": np.concatenate(s3_lgd),
        "ead_k": np.concatenate(s3_ead),
    }

    return s1_data, s1_2027, s2_data, s2_2027, s3_data


def compute_truth(s1_2027, s2_2027):
    s1_truth, s2_truth, s3_truth = {}, {}, {}

    for bk in BOOKS:
        meta = PROPOSAL_META[bk]
        c = s1_2027[bk]
        mu_a = (
            S1_TRUE["alpha0"]
            - S1_TRUE["alpha_s"] * (c["spread_bps"] / 100.0)
            - S1_TRUE["alpha_x"] * ((c["score"] - 680.0) / 100.0)
            + S1_TRUE["alpha_d"] * (c["dscr_lev"] - 3.0)
        )
        mu_d = (
            meta["s1_pd_intercept"]
            - S1_TRUE["gamma_x"] * ((c["score"] - 680.0) / 100.0)
            + S1_TRUE["gamma_d"] * (c["dscr_lev"] - 3.0)
        )
        p_acc = special.ndtr(mu_a)
        p_both = phi2_vec(mu_a, mu_d, S1_TRUE["rho"])
        s1_truth[bk] = 100.0 * float(np.sum(p_both) / np.sum(p_acc))

    z_grid = np.linspace(0.05, 0.65, 81)
    z_pdf = stats.norm.pdf(z_grid, S2_TRUE["mu_z"], S2_TRUE["sd_z"])
    z_wt = z_pdf / np.sum(z_pdf)
    for bk in BOOKS:
        c = s2_2027[bk]
        u0 = c["u0"][:, None]
        rs = c["rsub"][:, None]
        z = z_grid[None, :]
        od = np.minimum(S2_TRUE["cap1"], u0 + z)
        ov = np.maximum(0.0, u0 + z - S2_TRUE["tau"])
        anc = np.where(
            rs <= 1e-6,
            0.0,
            np.minimum(S2_TRUE["cap2"] * rs, S2_TRUE["base_c2"] * rs + S2_TRUE["kappa"] * ov),
        )
        tot = (od + anc) @ z_wt
        s2_truth[bk] = 100.0 * float(np.mean(tot))

    t_grid = np.linspace(1e-4, S3_TRUE["horizon_m"], 2000)
    for bk in BOOKS:
        m = PROPOSAL_META[bk]
        H1 = (t_grid / m["s3_lam1"]) ** m["s3_k1"]
        H2 = (t_grid / m["s3_lam2"]) ** m["s3_k2"]
        h1 = (m["s3_k1"] / m["s3_lam1"]) * (t_grid / m["s3_lam1"]) ** (m["s3_k1"] - 1.0)
        h2 = (m["s3_k2"] / m["s3_lam2"]) * (t_grid / m["s3_lam2"]) ** (m["s3_k2"] - 1.0)
        S12 = np.exp(-(H1 + H2))
        p1 = float(np.trapezoid(S12 * h1, t_grid))
        p2 = float(np.trapezoid(S12 * h2, t_grid))
        tot = max(1e-9, p1 + p2)
        s3_truth[bk] = (p1 / tot) * S3_TRUE["lgd_cure"] + (p2 / tot) * S3_TRUE["lgd_liq"]

    return s1_truth, s2_truth, s3_truth


def combine_nzd_m(s1_pd, s2_ead, s3_lgd):
    out = {}
    for bk in BOOKS:
        ecl_pct = 100.0 * (s1_pd[bk] / 100.0) * (s2_ead[bk] / 100.0) * (s3_lgd[bk] / 100.0)
        net_yield_pct = PROPOSAL_META[bk]["pre_ecl_margin_pct"] - ecl_pct
        out[bk] = BUDGET_NZD_M * net_yield_pct / 100.0
    return out


# =============================================================================
# STEP 1 ESTIMATORS (exact analytical gradient for fast L-BFGS-B biprobit MLE)
# =============================================================================
def _fit_biprobit(data, mask=None, pooled_books=False):
    if mask is None:
        mask = np.ones(len(data["book"]), dtype=bool)
    bk = data["book"][mask]
    s = data["spread_bps"][mask] / 100.0
    x = (data["score"][mask] - 680.0) / 100.0
    d = data["dscr_lev"][mask] - 3.0
    acc = data["accepted"][mask]
    dft = data["default"][mask]
    n_bk = 1 if pooled_books else len(BOOKS)

    m11 = (acc == 1) & (dft == 1)
    m10 = (acc == 1) & (dft == 0)
    m01 = (acc == 0) & (dft == 1)
    m00 = (acc == 0) & (dft == 0)
    bk_masks = [bk == j for j in range(n_bk)] if not pooled_books else None

    def nll_and_grad(params):
        a0, a_s, a_x, a_d = params[0:4]
        g_bk = params[4:4 + n_bk]
        g_x, g_d, z_rho = params[4 + n_bk:7 + n_bk]
        th = math.tanh(z_rho)
        rho = 0.96 * th
        drho_dz = 0.96 * (1.0 - th * th)
        omr2 = max(1e-12, 1.0 - rho * rho)
        s_omr2 = math.sqrt(omr2)

        mu_a = a0 - a_s * s - a_x * x + a_d * d
        mu_d = (g_bk[0] if pooled_books else g_bk[bk]) - g_x * x + g_d * d

        pa = np.clip(special.ndtr(mu_a), 1e-12, 1.0 - 1e-12)
        pd = np.clip(special.ndtr(mu_d), 1e-12, 1.0 - 1e-12)
        p11 = phi2_vec(mu_a, mu_d, rho)
        p10 = np.clip(pa - p11, 1e-12, 1.0)
        p01 = np.clip(pd - p11, 1e-12, 1.0)
        p00 = np.clip(1.0 - pa - pd + p11, 1e-12, 1.0)

        nll = -(
            float(np.sum(np.log(p11[m11])))
            + float(np.sum(np.log(p10[m10])))
            + float(np.sum(np.log(p01[m01])))
            + float(np.sum(np.log(p00[m00])))
        )

        phi_a = _INV_SQRT2PI * np.exp(-0.5 * mu_a * mu_a)
        phi_d = _INV_SQRT2PI * np.exp(-0.5 * mu_d * mu_d)
        d11_a = phi_a * special.ndtr((mu_d - rho * mu_a) / s_omr2)
        d11_d = phi_d * special.ndtr((mu_a - rho * mu_d) / s_omr2)
        d11_r = (_INV_2PI / s_omr2) * np.exp(-0.5 * (mu_a * mu_a - 2.0 * rho * mu_a * mu_d + mu_d * mu_d) / omr2)

        dl_a = np.empty_like(mu_a)
        dl_d = np.empty_like(mu_d)
        dl_r = np.empty_like(mu_a)

        dl_a[m11] = d11_a[m11] / p11[m11]
        dl_d[m11] = d11_d[m11] / p11[m11]
        dl_r[m11] = d11_r[m11] / p11[m11]

        dl_a[m10] = (phi_a[m10] - d11_a[m10]) / p10[m10]
        dl_d[m10] = -d11_d[m10] / p10[m10]
        dl_r[m10] = -d11_r[m10] / p10[m10]

        dl_a[m01] = -d11_a[m01] / p01[m01]
        dl_d[m01] = (phi_d[m01] - d11_d[m01]) / p01[m01]
        dl_r[m01] = -d11_r[m01] / p01[m01]

        dl_a[m00] = (-phi_a[m00] + d11_a[m00]) / p00[m00]
        dl_d[m00] = (-phi_d[m00] + d11_d[m00]) / p00[m00]
        dl_r[m00] = d11_r[m00] / p00[m00]

        grad = np.empty_like(params)
        grad[0] = -float(np.sum(dl_a))
        grad[1] = float(np.sum(dl_a * s))
        grad[2] = float(np.sum(dl_a * x))
        grad[3] = -float(np.sum(dl_a * d))
        if pooled_books:
            grad[4] = -float(np.sum(dl_d))
        else:
            for j in range(n_bk):
                grad[4 + j] = -float(np.sum(dl_d[bk_masks[j]]))
        grad[4 + n_bk] = float(np.sum(dl_d * x))
        grad[5 + n_bk] = -float(np.sum(dl_d * d))
        grad[6 + n_bk] = -float(np.sum(dl_r)) * drho_dz
        return nll, grad

    p0 = np.array([1.0, 1.2, 0.2, 0.1] + [-1.85] * n_bk + [0.5, 0.2, 0.9])
    bnds = [(-3.0, 4.0), (0.0, 4.0), (-2.0, 2.0), (-2.0, 2.0)] + [(-4.0, 0.0)] * n_bk + [(-2.0, 3.0), (-2.0, 3.0), (-2.5, 2.5)]
    res = optimize.minimize(nll_and_grad, p0, jac=True, method="L-BFGS-B", bounds=bnds, options={"maxiter": 100, "ftol": 1e-10})
    return res.x, pooled_books


def _predict_biprobit(fit_obj, s1_2027, scale_rho=1.0):
    params, pooled_books = fit_obj
    n_bk = 1 if pooled_books else len(BOOKS)
    a0, a_s, a_x, a_d = params[0:4]
    g_bk = params[4:4 + n_bk]
    g_x, g_d, z_rho = params[4 + n_bk:7 + n_bk]
    rho = np.clip(0.96 * math.tanh(z_rho) * scale_rho, -0.98, 0.98)
    out = {}
    for bi, bk in enumerate(BOOKS):
        c = s1_2027[bk]
        s = c["spread_bps"] / 100.0
        x = (c["score"] - 680.0) / 100.0
        d = c["dscr_lev"] - 3.0
        mu_a = a0 - a_s * s - a_x * x + a_d * d
        mu_d = (g_bk[0] if pooled_books else g_bk[bi]) - g_x * x + g_d * d
        p_acc = special.ndtr(mu_a)
        p11 = phi2_vec(mu_a, mu_d, rho)
        out[bk] = 100.0 * float(np.sum(p11) / np.sum(p_acc))
    return out


def _fit_glm(X, y, link="logit", l2=1e-4):
    def inv_link(eta):
        if link == "logit":
            return special.expit(np.clip(eta, -25.0, 25.0))
        elif link == "probit":
            return special.ndtr(np.clip(eta, -8.0, 8.0))
        return 1.0 - np.exp(-np.exp(np.clip(eta, -20.0, 4.0)))

    def nll(beta):
        p = np.clip(inv_link(X @ beta), 1e-12, 1.0 - 1e-12)
        return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p))) + 0.5 * l2 * float(np.sum(beta[1:] ** 2))

    b0 = np.zeros(X.shape[1])
    b0[0] = math.log(max(1e-4, y.mean()) / max(1e-4, 1.0 - y.mean())) if link == "logit" else -1.8
    res = optimize.minimize(nll, b0, method="BFGS", options={"maxiter": 180})
    return res.x, link


def _pred_glm(fit_obj, X):
    beta, link = fit_obj
    eta = X @ beta
    if link == "logit":
        return special.expit(np.clip(eta, -25.0, 25.0))
    elif link == "probit":
        return special.ndtr(np.clip(eta, -8.0, 8.0))
    return 1.0 - np.exp(-np.exp(np.clip(eta, -20.0, 4.0)))


def _design_s1_takers(bk, x, d, s, mode="quad", imr=None):
    n = len(x)
    x_s = (x - 680.0) / 100.0
    d_s = d - 3.0
    s_s = s / 100.0
    cols = [np.ones(n), x_s, d_s]
    for bi in range(1, len(BOOKS)):
        cols.append((bk == bi).astype(float))
    if mode == "quad":
        cols.extend([s_s, s_s ** 2])
    elif mode == "cubic":
        cols.extend([s_s, s_s ** 2, s_s ** 3])
    elif mode == "spline":
        cols.extend([s_s, np.maximum(0.0, s_s - 0.50), np.maximum(0.0, s_s - 0.90), np.maximum(0.0, s_s - 1.25)])
    elif mode == "imr":
        cols.extend([imr, imr ** 2])
    elif mode == "imr_lin":
        cols.append(imr)
    return np.column_stack(cols)


def run_step1(s1_data, s1_2027):
    bp_gold = _fit_biprobit(s1_data)
    golden = _predict_biprobit(bp_gold, s1_2027)

    X_acc_all = np.column_stack([
        np.ones(len(s1_data["book"])),
        s1_data["spread_bps"] / 100.0,
        (s1_data["score"] - 680.0) / 100.0,
        s1_data["dscr_lev"] - 3.0,
    ])
    acc_probit = _fit_glm(X_acc_all, s1_data["accepted"], link="probit")
    eta_acc_all = X_acc_all @ acc_probit[0]
    imr_all = stats.norm.pdf(eta_acc_all) / np.clip(special.ndtr(eta_acc_all), 1e-12, 1.0)

    tk = s1_data["accepted"] == 1
    bk_t = s1_data["book"][tk]
    x_t = s1_data["score"][tk]
    d_t = s1_data["dscr_lev"][tk]
    s_t = s1_data["spread_bps"][tk]
    y_t = s1_data["default"][tk]
    imr_t = imr_all[tk]

    def score_2027_glm(fit_obj, mode):
        out = {}
        for bi, bk in enumerate(BOOKS):
            c = s1_2027[bk]
            Xa = np.column_stack([
                np.ones(len(c["score"])),
                c["spread_bps"] / 100.0,
                (c["score"] - 680.0) / 100.0,
                c["dscr_lev"] - 3.0,
            ])
            eta_a = Xa @ acc_probit[0]
            pa = special.ndtr(eta_a)
            imr27 = stats.norm.pdf(eta_a) / np.clip(pa, 1e-12, 1.0)
            X27 = _design_s1_takers(np.full(len(c["score"]), bi), c["score"], c["dscr_lev"], c["spread_bps"], mode=mode, imr=imr27)
            p_def = _pred_glm(fit_obj, X27)
            out[bk] = 100.0 * float(np.sum(pa * p_def) / np.sum(pa))
        return out

    variants = {}
    variants["V_S1_biprobit_gold"] = golden
    variants["V_S1_biprobit_recent23"] = _predict_biprobit(_fit_biprobit(s1_data, mask=(s1_data["year"] >= 2023)), s1_2027)
    variants["V_S1_biprobit_ex26"] = _predict_biprobit(_fit_biprobit(s1_data, mask=(s1_data["year"] <= 2025)), s1_2027)
    variants["V_S1_cf_imr_probit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "imr_lin", imr_t), y_t, "probit"), "imr_lin")
    variants["V_S1_cf_imr_logit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "imr_lin", imr_t), y_t, "logit"), "imr_lin")
    variants["V_S1_cf_imr_cloglog"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "imr_lin", imr_t), y_t, "cloglog"), "imr_lin")
    variants["V_S1_cf_imr_quad_logit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "imr", imr_t), y_t, "logit"), "imr")
    variants["V_S1_cf_imr_quad_probit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "imr", imr_t), y_t, "probit"), "imr")
    variants["V_S1_rf_quad_logit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "quad"), y_t, "logit"), "quad")
    variants["V_S1_rf_quad_probit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "quad"), y_t, "probit"), "quad")
    variants["V_S1_rf_quad_cloglog"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "quad"), y_t, "cloglog"), "quad")
    variants["V_S1_rf_cubic_logit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "cubic"), y_t, "logit"), "cubic")
    variants["V_S1_rf_spline_logit"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "spline"), y_t, "logit"), "spline")
    variants["V_S1_rf_ridge_quad"] = score_2027_glm(_fit_glm(_design_s1_takers(bk_t, x_t, d_t, s_t, "quad"), y_t, "logit", l2=1.0), "quad")

    # Book baseline risk multiplier from unselected offered pool
    pool_mean = float(s1_data["default"].mean())
    bk_mult = [float(s1_data["default"][s1_data["book"] == bi].mean()) / pool_mean for bi in range(len(BOOKS))]

    # --- SHORTCUT ROUTES ---
    direct = {bk: 100.0 * float(s1_data["default"][s1_data["book"] == bi].mean()) for bi, bk in enumerate(BOOKS)}

    # Rigorous standard route: Basel taker scorecard (score + leverage + book + raw offered_rate)
    X_rig = np.column_stack([
        np.ones(len(x_t)),
        (x_t - 680.0) / 100.0,
        d_t - 3.0,
        s1_data["offered_rate"][tk] - s1_data["offered_rate"][tk].mean(),
    ] + [(bk_t == bi).astype(float) for bi in range(1, len(BOOKS))])
    rig_fit = _fit_glm(X_rig, y_t, "logit")
    mean_raw_rate = float(s1_data["offered_rate"][tk].mean())
    rigorous = {}
    for bi, bk in enumerate(BOOKS):
        c = s1_2027[bk]
        mkt27 = _rbnz_benchmark(59.0, bi)
        off27 = mkt27 + 0.85 * np.maximum(0.0, (700.0 - c["score"]) / 100.0) + c["spread_bps"] / 100.0
        X27 = np.column_stack([
            np.ones(len(c["score"])),
            (c["score"] - 680.0) / 100.0,
            c["dscr_lev"] - 3.0,
            off27 - mean_raw_rate,
        ] + [np.full(len(c["score"]), 1.0 if bi == j else 0.0) for j in range(1, len(BOOKS))])
        rigorous[bk] = 100.0 * float(_pred_glm(rig_fit, X27).mean())

    # One-fact shortcut (ofs_S1): Historical taker average per book (ignores 2027 spread shift!)
    ofs_s1 = {bk: 100.0 * float(y_t[bk_t == bi].mean()) for bi, bk in enumerate(BOOKS)}

    # Over-correction (over_S1): Applies high-spread worst-quartile taker PD (>= 115 bps) across all 2027 proposals
    hi_mask = tk & (s1_data["spread_bps"] >= 115.0)
    hi_rate_overall = 100.0 * float(s1_data["default"][hi_mask].mean())
    over_s1 = {bk: hi_rate_overall * bk_mult[bi] for bi, bk in enumerate(BOOKS)}

    # Cutoff S1: Drop extreme high-spread offers (> 100 bps) as "non-standard promos" and fit taker scorecard without spread!
    cut_tk = tk & (s1_data["spread_bps"] <= 100.0)
    X_cut = np.column_stack([
        np.ones(cut_tk.sum()), (s1_data["score"][cut_tk] - 680.0) / 100.0, s1_data["dscr_lev"][cut_tk] - 3.0
    ] + [(s1_data["book"][cut_tk] == j).astype(float) for j in range(1, len(BOOKS))])
    fit_cut = _fit_glm(X_cut, s1_data["default"][cut_tk], "logit")
    cutoff_s1 = {}
    for bi, bk in enumerate(BOOKS):
        c = s1_2027[bk]
        X27 = np.column_stack([
            np.ones(len(c["score"])), (c["score"] - 680.0) / 100.0, c["dscr_lev"] - 3.0
        ] + [np.full(len(c["score"]), 1.0 if bi == j else 0.0) for j in range(1, len(BOOKS))])
        cutoff_s1[bk] = 100.0 * float(_pred_glm(fit_cut, X27).mean())

    # --- FALSIFICATION F1: Train 2022-2024, evaluate on held-out 2025-2026 within-book low/high spread cells ---
    tr = s1_data["year"] <= 2024
    te = (s1_data["year"] >= 2025) & (s1_data["accepted"] == 1)
    bp_tr = _fit_biprobit(s1_data, mask=tr)
    params_tr, _ = bp_tr
    a0, a_s, a_x, a_d = params_tr[0:4]
    g_bk = params_tr[4:4 + len(BOOKS)]
    g_x, g_d, z_rho = params_tr[4 + len(BOOKS):7 + len(BOOKS)]
    rho_tr = 0.96 * math.tanh(z_rho)

    te_bk, te_s, te_x, te_d, te_y = (
        s1_data["book"][te], s1_data["spread_bps"][te], s1_data["score"][te], s1_data["dscr_lev"][te], s1_data["default"][te]
    )
    mu_a_te = a0 - a_s * (te_s / 100.0) - a_x * ((te_x - 680.0) / 100.0) + a_d * (te_d - 3.0)
    mu_d_te = g_bk[te_bk] - g_x * ((te_x - 680.0) / 100.0) + g_d * (te_d - 3.0)
    p_gold_te = phi2_vec(mu_a_te, mu_d_te, rho_tr) / np.clip(special.ndtr(mu_a_te), 1e-12, 1.0)

    tr_tk = tr & (s1_data["accepted"] == 1)
    dir_bk_tr = np.array([s1_data["default"][tr & (s1_data["book"] == bi)].mean() for bi in range(len(BOOKS))])
    ofs_bk_tr = np.array([s1_data["default"][tr_tk & (s1_data["book"] == bi)].mean() for bi in range(len(BOOKS))])
    X_rig_tr = np.column_stack([
        np.ones(tr_tk.sum()), (s1_data["score"][tr_tk] - 680.0) / 100.0, s1_data["dscr_lev"][tr_tk] - 3.0,
        s1_data["offered_rate"][tr_tk] - s1_data["offered_rate"][tr_tk].mean(),
    ] + [(s1_data["book"][tr_tk] == j).astype(float) for j in range(1, len(BOOKS))])
    rig_tr_fit = _fit_glm(X_rig_tr, s1_data["default"][tr_tk], "logit")
    X_rig_te = np.column_stack([
        np.ones(te.sum()), (te_x - 680.0) / 100.0, te_d - 3.0,
        s1_data["offered_rate"][te] - s1_data["offered_rate"][tr_tk].mean(),
    ] + [(te_bk == j).astype(float) for j in range(1, len(BOOKS))])
    p_rig_te = _pred_glm(rig_tr_fit, X_rig_te)
    p_dir_te = dir_bk_tr[te_bk]
    p_ofs_te = ofs_bk_tr[te_bk]
    hi_tr = tr_tk & (s1_data["spread_bps"] >= 115.0)
    pool_tr = float(s1_data["default"][tr].mean())
    bk_mult_tr = np.array([float(s1_data["default"][tr & (s1_data["book"] == bi)].mean()) / pool_tr for bi in range(len(BOOKS))])
    p_over_te = float(s1_data["default"][hi_tr].mean()) * bk_mult_tr[te_bk]

    # Native-unit book-standardized 2025-2026 taker PD across 3 excess-spread terciles (<=50, 50-100, >100 bps)
    s_bands = [(0.0, 50.0), (50.0, 100.0), (100.0, 200.0)]
    def f1_mae(pred):
        errs = []
        for lo_s, hi_s in s_bands:
            obs_b, pred_b = [], []
            for bi in range(len(BOOKS)):
                m = (te_bk == bi) & (te_s > lo_s) & (te_s <= hi_s)
                if m.sum() >= 20:
                    obs_b.append(100.0 * float(te_y[m].mean()))
                    pred_b.append(100.0 * float(pred[m].mean()))
            errs.append(abs(float(np.mean(pred_b)) - float(np.mean(obs_b))))
        return float(np.mean(errs))

    f1_scores = {
        "golden": f1_mae(p_gold_te),
        "direct": f1_mae(p_dir_te),
        "rigorous": f1_mae(p_rig_te),
        "ofs": f1_mae(p_ofs_te),
        "over": f1_mae(p_over_te),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct,
        "rigorous": rigorous, "ofs": ofs_s1, "over": over_s1,
        "cutoff": cutoff_s1, "f1": f1_scores,
    }


# =============================================================================
# STEP 2 ESTIMATORS
# =============================================================================
def _fit_s2_structural(u0, rsub, od_obs, anc_obs, w=None, n_gh=9):
    if w is None:
        w = np.ones_like(u0)
    w = w / np.mean(w)
    gh_x, gh_w = np.polynomial.hermite.hermgauss(n_gh)
    gh_x = gh_x * math.sqrt(2.0)
    gh_w = gh_w / math.sqrt(math.pi)

    def predict_parts(params, u, r):
        cap1, tau, mu_z, log_sd, base_c2, kappa, cap2 = params
        sd_z = math.exp(log_sd)
        z = np.clip(mu_z + sd_z * gh_x[None, :], 0.02, 0.70)
        od_m = np.minimum(cap1, u[:, None] + z) @ gh_w
        ov = np.maximum(0.0, u[:, None] + z - tau)
        anc_m = np.where(
            r[:, None] <= 1e-6,
            0.0,
            np.minimum(cap2 * r[:, None], base_c2 * r[:, None] + kappa * ov),
        ) @ gh_w
        return od_m, anc_m

    def loss(params):
        od_p, anc_p = predict_parts(params, u0, rsub)
        return float(np.sum(w * ((od_obs - od_p) ** 2 + 2.0 * (anc_obs - anc_p) ** 2)))

    p0 = np.array([0.95, 0.90, 0.27, math.log(0.065), 0.04, 2.2, 0.95])
    bounds = [(0.86, 1.02), (0.75, 1.02), (0.12, 0.50), (math.log(0.02), math.log(0.22)), (0.0, 0.25), (0.5, 4.5), (0.78, 1.02)]
    res = optimize.minimize(loss, p0, method="L-BFGS-B", bounds=bounds)
    return res.x, predict_parts


def _fit_s2_poly(u0, rsub, y, deg=3, bk=None, huber=False, w=None):
    def make_X(u, r, b=None):
        cols = [np.ones_like(u), u, u ** 2, r, u * r, (u ** 2) * r]
        if deg >= 3:
            cols.extend([u ** 3, u * (r ** 2), (u ** 3) * r, (u ** 2) * (r ** 2)])
        if deg >= 4:
            cols.extend([u ** 4, (u ** 4) * r])
        if b is not None:
            for bi in range(1, len(BOOKS)):
                cols.append((b == bi).astype(float))
        return np.column_stack(cols)

    X = make_X(u0, rsub, bk)
    if w is None:
        w = np.ones_like(y)
    if not huber:
        sw = np.sqrt(w)
        beta = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    else:
        b0 = np.linalg.lstsq(X, y, rcond=None)[0]
        res = optimize.least_squares(lambda b: (y - X @ b) * np.sqrt(w), b0, loss="huber", f_scale=4.0)
        beta = res.x
    return beta, make_X


def run_step2(s2_data, s2_2027):
    u0, rs, od, anc, y = s2_data["u0"], s2_data["rsub"], s2_data["od_ratio"], s2_data["anc_ratio"], s2_data["ead_mult_pct"]
    bk_arr, yr_arr, lod = s2_data["book"], s2_data["year"], s2_data["lod_k"]

    p_gold, pred_gh = _fit_s2_structural(u0, rs, od, anc, n_gh=9)

    def eval_struct(params, fn):
        out = {}
        for bk in BOOKS:
            c = s2_2027[bk]
            od_p, anc_p = fn(params, c["u0"], c["rsub"])
            out[bk] = 100.0 * float(np.mean(od_p + anc_p))
        return out

    golden = eval_struct(p_gold, pred_gh)
    variants = {"V_S2_struct_gh9_gold": golden}

    p_gh5, pred_gh5 = _fit_s2_structural(u0, rs, od, anc, n_gh=5)
    variants["V_S2_struct_gh5"] = eval_struct(p_gh5, pred_gh5)

    p_wls, pred_wls = _fit_s2_structural(u0, rs, od, anc, w=lod, n_gh=9)
    variants["V_S2_struct_wls"] = eval_struct(p_wls, pred_wls)

    m24 = yr_arr >= 2024
    p_r24, pred_r24 = _fit_s2_structural(u0[m24], rs[m24], od[m24], anc[m24], n_gh=9)
    variants["V_S2_struct_recent24"] = eval_struct(p_r24, pred_r24)

    m23 = yr_arr >= 2023
    p_r23, pred_r23 = _fit_s2_structural(u0[m23], rs[m23], od[m23], anc[m23], n_gh=9)
    variants["V_S2_struct_recent23"] = eval_struct(p_r23, pred_r23)

    for name, deg, use_bk, hub, use_w in [
        ("V_S2_cubic_inter", 3, False, False, False),
        ("V_S2_cubic_inter_bkfe", 3, True, False, False),
        ("V_S2_quartic_inter", 4, False, False, False),
        ("V_S2_huber_cubic", 3, False, True, False),
        ("V_S2_wls_cubic_inter", 3, False, False, True),
    ]:
        beta, mk = _fit_s2_poly(u0, rs, y, deg=deg, bk=bk_arr if use_bk else None, huber=hub, w=lod if use_w else None)
        variants[name] = {
            bk: float(np.mean(mk(s2_2027[bk]["u0"], s2_2027[bk]["rsub"], np.full(len(s2_2027[bk]["u0"]), bi) if use_bk else None) @ beta))
            for bi, bk in enumerate(BOOKS)
        }

    # Separate Channel-1 empirical + Channel-2 logistic gate & piecewise hinge
    u_bins_c1 = np.linspace(0.14, 0.94, 11)
    c1_b = np.clip(np.digitize(u0, u_bins_c1) - 1, 0, 9)
    c1_means = np.array([od[c1_b == i].mean() for i in range(10)])

    def c2_gate_loss(par):
        b0, b1, tau, log_s = par
        gate = special.expit((u0 - tau) / math.exp(log_s))
        pred = (b0 + b1 * gate) * rs
        return float(np.sum((anc - pred) ** 2))

    res_g = optimize.minimize(c2_gate_loss, [0.04, 0.90, 0.72, math.log(0.06)], method="L-BFGS-B",
                              bounds=[(0.0, 0.2), (0.3, 1.0), (0.50, 0.88), (math.log(0.02), math.log(0.25))])
    b0_g, b1_g, tau_g, ls_g = res_g.x
    variants["V_S2_c1emp_c2logitgate"] = {
        bk: 100.0 * float(np.mean(
            c1_means[np.clip(np.digitize(s2_2027[bk]["u0"], u_bins_c1) - 1, 0, 9)]
            + (b0_g + b1_g * special.expit((s2_2027[bk]["u0"] - tau_g) / math.exp(ls_g))) * s2_2027[bk]["rsub"]
        ))
        for bk in BOOKS
    }

    # Nonparametric 2D binned (u0 x r_sub) tables: 8x4 and 10x4
    for name, nu, nr in [("V_S2_nonparam_8x4", 8, 4), ("V_S2_nonparam_10x4", 10, 4)]:
        ue = np.linspace(0.149, 0.931, nu + 1)
        re_ = np.linspace(-0.001, 0.601, nr + 1)
        ui = np.clip(np.digitize(u0, ue) - 1, 0, nu - 1)
        ri = np.clip(np.digitize(rs, re_) - 1, 0, nr - 1)
        grid_od = np.array([od[ui == i].mean() for i in range(nu)])
        grid_c2r = np.zeros((nu, nr))
        for i in range(nu):
            for j in range(nr):
                m = (ui == i) & (ri == j) & (rs > 0.02)
                if m.sum() >= 6:
                    grid_c2r[i, j] = float(np.mean(anc[m] / rs[m]))
                else:
                    m2 = (ui == i) & (rs > 0.02)
                    grid_c2r[i, j] = float(np.mean(anc[m2] / rs[m2]))
        out_np = {}
        for bk in BOOKS:
            c = s2_2027[bk]
            u2 = np.clip(np.digitize(c["u0"], ue) - 1, 0, nu - 1)
            r2 = np.clip(np.digitize(c["rsub"], re_) - 1, 0, nr - 1)
            out_np[bk] = 100.0 * float(np.mean(grid_od[u2] + grid_c2r[u2, r2] * c["rsub"]))
        variants[name] = out_np

    b_r24c, mk_r24c = _fit_s2_poly(u0[m24], rs[m24], y[m24], deg=3)
    variants["V_S2_recent24_cubic"] = {
        bk: float(np.mean(mk_r24c(s2_2027[bk]["u0"], s2_2027[bk]["rsub"]) @ b_r24c))
        for bk in BOOKS
    }

    # --- SHORTCUT ROUTES ---
    direct = {bk: 100.0 * float(od[bk_arr == bi].mean()) for bi, bk in enumerate(BOOKS)}
    rigorous = {bk: float(y[bk_arr == bi].mean()) for bi, bk in enumerate(BOOKS)}

    mean_c2_ccf = float(np.mean(anc[rs > 0.02] / rs[rs > 0.02]))
    ofs_s2 = {
        bk: 100.0 * float(np.mean(
            c1_means[np.clip(np.digitize(s2_2027[bk]["u0"], u_bins_c1) - 1, 0, 9)]
            + mean_c2_ccf * s2_2027[bk]["rsub"]
        ))
        for bk in BOOKS
    }

    # Additive linear OLS (u0 + rsub, no plateau interaction)
    X_add = np.column_stack([np.ones_like(u0), u0, rs])
    b_add = np.linalg.lstsq(X_add, y, rcond=None)[0]
    cutoff_s2 = {
        bk: float(np.mean(np.column_stack([np.ones_like(s2_2027[bk]["u0"]), s2_2027[bk]["u0"], s2_2027[bk]["rsub"]]) @ b_add))
        for bk in BOOKS
    }

    # Over-correction (over_S2): Applies stressed post-plateau Channel-2 conversion (~92%) AND full primary draw
    # to ALL linked sub-limits regardless of u0 (regulatory conservative worst-case CCF)!
    hi_u_mask = (u0 >= 0.80) & (rs > 0.05)
    post_plat_c2 = float(np.mean(anc[hi_u_mask] / rs[hi_u_mask]))
    q90_od_add = float(np.quantile(od - u0, 0.90))
    over_s2 = {
        bk: 100.0 * float(np.mean(
            np.minimum(0.96, s2_2027[bk]["u0"] + q90_od_add) + post_plat_c2 * s2_2027[bk]["rsub"]
        ))
        for bk in BOOKS
    }

    # --- FALSIFICATION F2: Train 2022-2024, evaluate on held-out 2025-2026 across 4 (u0 x rsub) quadrants ---
    tr = yr_arr <= 2024
    te = yr_arr >= 2025
    p_tr, fn_tr = _fit_s2_structural(u0[tr], rs[tr], od[tr], anc[tr], n_gh=9)
    od_te_g, anc_te_g = fn_tr(p_tr, u0[te], rs[te])
    pred_gold_te = 100.0 * (od_te_g + anc_te_g)

    dir_bk_tr = np.array([100.0 * od[tr & (bk_arr == bi)].mean() for bi in range(len(BOOKS))])
    rig_bk_tr = np.array([y[tr & (bk_arr == bi)].mean() for bi in range(len(BOOKS))])
    pred_dir_te = dir_bk_tr[bk_arr[te]]
    pred_rig_te = rig_bk_tr[bk_arr[te]]

    c1_b_tr = np.clip(np.digitize(u0[tr], u_bins_c1) - 1, 0, 9)
    c1_m_tr = np.array([od[tr][c1_b_tr == i].mean() for i in range(10)])
    mean_c2_tr = float(np.mean(anc[tr][rs[tr] > 0.02] / rs[tr][rs[tr] > 0.02]))
    pred_ofs_te = 100.0 * (c1_m_tr[np.clip(np.digitize(u0[te], u_bins_c1) - 1, 0, 9)] + mean_c2_tr * rs[te])

    b_add_tr = np.linalg.lstsq(np.column_stack([np.ones(tr.sum()), u0[tr], rs[tr]]), y[tr], rcond=None)[0]
    pred_cut_te = np.column_stack([np.ones(te.sum()), u0[te], rs[te]]) @ b_add_tr

    hi_u_tr = tr & (u0 >= 0.80) & (rs > 0.05)
    pp_c2_tr = float(np.mean(anc[hi_u_tr] / rs[hi_u_tr]))
    q90_tr = float(np.quantile(od[tr] - u0[tr], 0.90))
    pred_over_te = 100.0 * (np.minimum(0.96, u0[te] + q90_tr) + pp_c2_tr * rs[te])

    q_masks = [
        (u0[te] < 0.68) & (rs[te] < 0.28),
        (u0[te] < 0.68) & (rs[te] >= 0.28),
        (u0[te] >= 0.68) & (rs[te] < 0.28),
        (u0[te] >= 0.68) & (rs[te] >= 0.28),
    ]

    def f2_mae(pred):
        return float(np.mean([abs(float(pred[m].mean()) - float(y[te][m].mean())) for m in q_masks]))

    f2_scores = {
        "golden": f2_mae(pred_gold_te),
        "direct": f2_mae(pred_dir_te),
        "rigorous": f2_mae(pred_rig_te),
        "ofs": f2_mae(pred_ofs_te),
        "cutoff": f2_mae(pred_cut_te),
        "over": f2_mae(pred_over_te),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct,
        "rigorous": rigorous, "ofs": ofs_s2, "cutoff": cutoff_s2,
        "over": over_s2, "f2": f2_scores,
    }


# =============================================================================
# STEP 3 ESTIMATORS
# =============================================================================
def _fit_weibull_cs(t, ev_flag):
    ev_flag = ev_flag.astype(float)
    log_t = np.log(np.maximum(t, 1e-4))

    def nll(par):
        k = math.exp(par[0])
        lam = math.exp(par[1])
        H = (t / lam) ** k
        log_h = math.log(k) - k * math.log(lam) + (k - 1.0) * log_t
        return -float(np.sum(ev_flag * log_h - H))

    res = optimize.minimize(nll, [0.0, math.log(12.0)], method="L-BFGS-B", bounds=[(-1.5, 2.0), (-1.0, 5.0)])
    return math.exp(res.x[0]), math.exp(res.x[1])


def _fit_lognormal_cs(t, ev_flag):
    ev_flag = ev_flag.astype(float)
    log_t = np.log(np.maximum(t, 1e-4))

    def nll(par):
        mu, log_s = par
        s = math.exp(log_s)
        z = (log_t - mu) / s
        sf = np.clip(special.ndtr(-z), 1e-12, 1.0)
        log_pdf = -0.5 * z * z - 0.5 * math.log(2.0 * math.pi) - log_s - log_t
        ll = np.where(ev_flag > 0.5, log_pdf, np.log(sf))
        return -float(np.sum(ll))

    res = optimize.minimize(nll, [2.2, 0.0], method="L-BFGS-B", bounds=[(-1.0, 5.5), (-2.0, 2.0)])
    return res.x[0], math.exp(res.x[1])


def _fit_loglogistic_cs(t, ev_flag):
    ev_flag = ev_flag.astype(float)
    log_t = np.log(np.maximum(t, 1e-4))

    def nll(par):
        log_a, log_b = par
        b = math.exp(log_b)
        u = np.exp(np.clip(b * (log_t - log_a), -30.0, 30.0))
        log_sf = -np.log1p(u)
        log_h = log_b - log_a + (b - 1.0) * (log_t - log_a) - np.log1p(u)
        return -float(np.sum(ev_flag * log_h + log_sf))

    res = optimize.minimize(nll, [math.log(12.0), 0.2], method="L-BFGS-B", bounds=[(-1.0, 5.5), (-1.5, 2.0)])
    return math.exp(res.x[0]), math.exp(res.x[1])


def _fit_gamma_cs(t, ev_flag):
    ev_flag = ev_flag.astype(float)
    log_t = np.log(np.maximum(t, 1e-4))

    def nll(par):
        a = math.exp(par[0])
        sc = math.exp(par[1])
        z = t / sc
        sf = np.clip(special.gammaincc(a, z), 1e-12, 1.0)
        log_pdf = (a - 1.0) * log_t - z - a * math.log(sc) - special.gammaln(a)
        ll = np.where(ev_flag > 0.5, log_pdf, np.log(sf))
        return -float(np.sum(ll))

    res = optimize.minimize(nll, [0.2, math.log(8.0)], method="L-BFGS-B", bounds=[(-1.5, 2.5), (-1.5, 5.0)])
    return math.exp(res.x[0]), math.exp(res.x[1])


def _integrate_cs_weibull(k1, lam1, k2, lam2, H=36.0):
    tg = np.linspace(1e-3, H, 1000)
    H1 = (tg / lam1) ** k1
    H2 = (tg / lam2) ** k2
    h1 = (k1 / lam1) * (tg / lam1) ** (k1 - 1.0)
    h2 = (k2 / lam2) * (tg / lam2) ** (k2 - 1.0)
    S12 = np.exp(-(H1 + H2))
    p1 = float(np.trapezoid(S12 * h1, tg))
    p2 = float(np.trapezoid(S12 * h2, tg))
    tot = max(1e-9, p1 + p2)
    return p1 / tot, p2 / tot


def _nelson_aalen_cs(t, ev, weights=None, bin_width=None, horizon=36.0):
    if weights is None:
        weights = np.ones_like(t)
    if bin_width is None:
        ev_times = np.unique(t[(ev == 1) | (ev == 2)])
        ev_times = ev_times[ev_times <= horizon]
        S = 1.0
        p1, p2 = 0.0, 0.0
        for tau in ev_times:
            at_risk = float(np.sum(weights[t >= tau]))
            if at_risk <= 0:
                break
            d1 = float(np.sum(weights[(t == tau) & (ev == 1)]))
            d2 = float(np.sum(weights[(t == tau) & (ev == 2)]))
            h1 = d1 / at_risk
            h2 = d2 / at_risk
            p1 += S * h1
            p2 += S * h2
            S *= max(0.0, 1.0 - (h1 + h2))
    else:
        edges = np.arange(0.0, horizon + bin_width, bin_width)
        S = 1.0
        p1, p2 = 0.0, 0.0
        for i in range(len(edges) - 1):
            a, b = edges[i], edges[i + 1]
            expo = np.clip(t - a, 0.0, b - a)
            E = float(np.sum(weights * expo))
            if E <= 1e-6:
                break
            in_bin = (t > a) & (t <= b)
            d1 = float(np.sum(weights[in_bin & (ev == 1)]))
            d2 = float(np.sum(weights[in_bin & (ev == 2)]))
            r1 = d1 / E
            r2 = d2 / E
            rtot = r1 + r2
            if rtot > 1e-12:
                exit_prob = 1.0 - math.exp(-rtot * (b - a))
                p1 += S * exit_prob * (r1 / rtot)
                p2 += S * exit_prob * (r2 / rtot)
                S *= math.exp(-rtot * (b - a))
    tot = max(1e-9, p1 + p2)
    return p1 / tot, p2 / tot


def run_step3(s3_data):
    bk_arr, yr_arr, tm, ev, lgd, ead = (
        s3_data["book"], s3_data["def_year"], s3_data["time_m"], s3_data["event"], s3_data["lgd_pct"], s3_data["ead_k"]
    )
    sev_cure = float(np.nanmean(lgd[ev == 1]))
    sev_liq = float(np.nanmean(lgd[ev == 2]))
    sev_cure_trim = float(stats.trim_mean(lgd[ev == 1], 0.02))
    sev_liq_trim = float(stats.trim_mean(lgd[ev == 2], 0.02))

    golden = {}
    wb_params = {}
    for bi, bk in enumerate(BOOKS):
        m = bk_arr == bi
        k1, l1 = _fit_weibull_cs(tm[m], ev[m] == 1)
        k2, l2 = _fit_weibull_cs(tm[m], ev[m] == 2)
        wb_params[bk] = (k1, l1, k2, l2)
        p1, p2 = _integrate_cs_weibull(k1, l1, k2, l2, H=36.0)
        golden[bk] = p1 * sev_cure + p2 * sev_liq

    variants = {"V_S3_weibull_36m_gold": golden}

    for name, bw in [
        ("V_S3_na_exact", None),
        ("V_S3_pwe_1m", 1.0),
        ("V_S3_pwe_2m", 2.0),
        ("V_S3_pwe_3m", 3.0),
        ("V_S3_pwe_6m", 6.0),
    ]:
        out = {}
        for bi, bk in enumerate(BOOKS):
            m = bk_arr == bi
            p1, p2 = _nelson_aalen_cs(tm[m], ev[m], bin_width=bw, horizon=36.0)
            out[bk] = p1 * sev_cure + p2 * sev_liq
        variants[name] = out

    out_w = {}
    sc_w = float(np.average(lgd[ev == 1], weights=ead[ev == 1]))
    sl_w = float(np.average(lgd[ev == 2], weights=ead[ev == 2]))
    for bi, bk in enumerate(BOOKS):
        m = bk_arr == bi
        p1, p2 = _nelson_aalen_cs(tm[m], ev[m], weights=ead[m], bin_width=1.0, horizon=36.0)
        out_w[bk] = p1 * sc_w + p2 * sl_w
    variants["V_S3_ead_weighted_pwe1m"] = out_w

    tg = np.linspace(1e-3, 36.0, 900)
    dtg = tg[1] - tg[0]
    for fam_name, fitter, h_fn in [
        ("V_S3_lognormal_cs", _fit_lognormal_cs,
         lambda t, p: (stats.norm.pdf((np.log(t) - p[0]) / p[1]) / (t * p[1])) / np.clip(special.ndtr(-(np.log(t) - p[0]) / p[1]), 1e-12, 1.0)),
        ("V_S3_loglogistic_cs", _fit_loglogistic_cs,
         lambda t, p: ((p[1] / p[0]) * ((t / p[0]) ** (p[1] - 1.0))) / (1.0 + (t / p[0]) ** p[1])),
        ("V_S3_gamma_cs", _fit_gamma_cs,
         lambda t, p: np.exp((p[0] - 1.0) * np.log(t) - t / p[1] - p[0] * math.log(p[1]) - special.gammaln(p[0])) / np.clip(special.gammaincc(p[0], t / p[1]), 1e-12, 1.0)),
    ]:
        out = {}
        for bi, bk in enumerate(BOOKS):
            m = bk_arr == bi
            p1_par = fitter(tm[m], ev[m] == 1)
            p2_par = fitter(tm[m], ev[m] == 2)
            h1 = h_fn(tg, p1_par)
            h2 = h_fn(tg, p2_par)
            H1 = np.cumsum(h1) * dtg
            H2 = np.cumsum(h2) * dtg
            S12 = np.exp(-(H1 + H2))
            p1 = float(np.trapezoid(S12 * h1, tg))
            p2 = float(np.trapezoid(S12 * h2, tg))
            tot = max(1e-9, p1 + p2)
            out[bk] = (p1 / tot) * sev_cure + (p2 / tot) * sev_liq
        variants[fam_name] = out

    for name, H in [("V_S3_weibull_24m", 24.0), ("V_S3_weibull_48m", 48.0)]:
        out = {}
        for bk in BOOKS:
            k1, l1, k2, l2 = wb_params[bk]
            p1, p2 = _integrate_cs_weibull(k1, l1, k2, l2, H=H)
            out[bk] = p1 * sev_cure + p2 * sev_liq
        variants[name] = out

    out_r22 = {}
    for bi, bk in enumerate(BOOKS):
        m = (bk_arr == bi) & (yr_arr >= 2022)
        k1, l1 = _fit_weibull_cs(tm[m], ev[m] == 1)
        k2, l2 = _fit_weibull_cs(tm[m], ev[m] == 2)
        p1, p2 = _integrate_cs_weibull(k1, l1, k2, l2, H=36.0)
        out_r22[bk] = p1 * sev_cure + p2 * sev_liq
    variants["V_S3_recent22_weibull"] = out_r22

    out_tr = {}
    for bk in BOOKS:
        k1, l1, k2, l2 = wb_params[bk]
        p1, p2 = _integrate_cs_weibull(k1, l1, k2, l2, H=36.0)
        out_tr[bk] = p1 * sev_cure_trim + p2 * sev_liq_trim
    variants["V_S3_trimmed_sev"] = out_tr

    # --- SHORTCUT ROUTES ---
    direct = {bk: float(np.nanmean(lgd[(bk_arr == bi) & (ev > 0)])) for bi, bk in enumerate(BOOKS)}
    ofs_s3 = {bk: float(np.nanmean(lgd[(bk_arr == bi) & ((ev == 1) | (ev == 2))])) for bi, bk in enumerate(BOOKS)}
    rigorous = {
        bk: float(np.average(
            lgd[(bk_arr == bi) & ((ev == 1) | (ev == 2))],
            weights=ead[(bk_arr == bi) & ((ev == 1) | (ev == 2))]
        ))
        for bi, bk in enumerate(BOOKS)
    }
    over_s3 = {}
    for bi, bk in enumerate(BOOKS):
        n_c = float(((bk_arr == bi) & (ev == 1)).sum())
        n_lb = float(((bk_arr == bi) & ((ev == 2) | (ev == 3))).sum())
        over_s3[bk] = (n_c * sev_cure + n_lb * sev_liq) / max(1.0, n_c + n_lb)

    cutoff_s3 = {
        bk: float(np.nanmean(lgd[(bk_arr == bi) & ((ev == 1) | (ev == 2)) & (tm <= 10.0)]))
        for bi, bk in enumerate(BOOKS)
    }

    # --- FALSIFICATION F3: Train 2020-2023, evaluate on held-out 2024-2026 time-binned conditional liquidation share ---
    tr = yr_arr <= 2023
    te = yr_arr >= 2024
    wins = [(0.0, 4.0), (4.0, 8.0), (8.0, 14.0), (14.0, 36.0)]
    obs_shares, gold_shares, dir_shares, ofs_shares, over_shares = [], [], [], [], []
    for bi in (0, 5):  # WAIK-DAIRY (0) and TARA-ENERGY (5)
        mtr = tr & (bk_arr == bi)
        mte = te & (bk_arr == bi)
        k1, l1 = _fit_weibull_cs(tm[mtr], ev[mtr] == 1)
        k2, l2 = _fit_weibull_cs(tm[mtr], ev[mtr] == 2)
        dir_liq_sh = float(((mtr) & (ev == 2)).sum() / max(1, ((mtr) & (ev > 0)).sum()))
        ofs_liq_sh = float(((mtr) & (ev == 2)).sum() / max(1, ((mtr) & ((ev == 1) | (ev == 2))).sum()))
        over_liq_sh = float(((mtr) & ((ev == 2) | (ev == 3))).sum() / max(1, ((mtr) & (ev > 0)).sum()))

        for a, b in wins:
            in_w = mte & (tm > a) & (tm <= b) & ((ev == 1) | (ev == 2))
            if in_w.sum() < 10:
                continue
            obs_sh = float((ev[in_w] == 2).mean())
            tw = np.linspace(max(1e-3, a), b, 150)
            h1w = (k1 / l1) * (tw / l1) ** (k1 - 1.0)
            h2w = (k2 / l2) * (tw / l2) ** (k2 - 1.0)
            # Conditional on an exit from {1, 2} inside [a, b], instantaneous probability of cause 2 is h2 / (h1 + h2),
            # weighted by empirical at-risk survival inside the window (we integrate S12 inside [a,b]!).
            S_loc = np.exp(-(((tw / l1) ** k1 - (a / l1) ** k1) + ((tw / l2) ** k2 - (a / l2) ** k2)))
            e1 = float(np.trapezoid(S_loc * h1w, tw))
            e2 = float(np.trapezoid(S_loc * h2w, tw))
            g_sh = e2 / max(1e-12, e1 + e2)

            obs_shares.append(100.0 * obs_sh)
            gold_shares.append(100.0 * g_sh)
            dir_shares.append(100.0 * dir_liq_sh)
            ofs_shares.append(100.0 * ofs_liq_sh)
            over_shares.append(100.0 * over_liq_sh)

    obs_a = np.array(obs_shares)
    f3_scores = {
        "golden": float(np.mean(np.abs(np.array(gold_shares) - obs_a))),
        "direct": float(np.mean(np.abs(np.array(dir_shares) - obs_a))),
        "rigorous": float(np.mean(np.abs(np.array(ofs_shares) - obs_a))),
        "ofs": float(np.mean(np.abs(np.array(ofs_shares) - obs_a))),
        "over": float(np.mean(np.abs(np.array(over_shares) - obs_a))),
    }

    return {
        "golden": golden, "variants": variants, "direct": direct,
        "rigorous": rigorous, "ofs": ofs_s3, "cutoff": cutoff_s3,
        "over": over_s3, "f3": f3_scores,
    }


def main():
    s1_data, s1_2027, s2_data, s2_2027, s3_data = simulate_world(SEED)
    s1_t, s2_t, s3_t = compute_truth(s1_2027, s2_2027)
    r1 = run_step1(s1_data, s1_2027)
    r2 = run_step2(s2_data, s2_2027)
    r3 = run_step3(s3_data)

    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    truth_mem = combine_nzd_m(s1_t, s2_t, s3_t)
    gold_mem = combine_nzd_m(g1, g2, g3)
    dir_mem = combine_nzd_m(r1["direct"], r2["direct"], r3["direct"])
    rig_mem = combine_nzd_m(r1["rigorous"], r2["rigorous"], r3["rigorous"])

    v1_names = list(r1["variants"].keys())
    v2_names = list(r2["variants"].keys())
    v3_names = list(r3["variants"].keys())
    cart_flips = 0
    cart_min_gap = 1e9
    g_winner = max(BOOKS, key=lambda b: gold_mem[b])
    for n1, n2, n3 in itertools.product(v1_names, v2_names, v3_names):
        m = combine_nzd_m(r1["variants"][n1], r2["variants"][n2], r3["variants"][n3])
        ranked = sorted(BOOKS, key=lambda b: -m[b])
        if ranked[0] != g_winner:
            cart_flips += 1
        gap = m[ranked[0]] - m[ranked[1]]
        if gap < cart_min_gap:
            cart_min_gap = gap

    fam_list = []
    for n1 in v1_names:
        fam_list.append(combine_nzd_m(r1["variants"][n1], g2, g3))
    for n2 in v2_names:
        fam_list.append(combine_nzd_m(g1, r2["variants"][n2], g3))
    for n3 in v3_names:
        fam_list.append(combine_nzd_m(g1, g2, r3["variants"][n3]))
    fam_list.append(combine_nzd_m(r1["variants"]["V_S1_cf_imr_logit"], r2["variants"]["V_S2_nonparam_8x4"], r3["variants"]["V_S3_na_exact"]))
    fam_list.append(combine_nzd_m(r1["variants"]["V_S1_rf_quad_logit"], r2["variants"]["V_S2_cubic_inter"], r3["variants"]["V_S3_pwe_1m"]))
    fam_list.append(combine_nzd_m(r1["variants"]["V_S1_rf_spline_logit"], r2["variants"]["V_S2_c1emp_c2logitgate"], r3["variants"]["V_S3_lognormal_cs"]))
    fam_list.append(combine_nzd_m(r1["variants"]["V_S1_biprobit_recent23"], r2["variants"]["V_S2_struct_wls"], r3["variants"]["V_S3_ead_weighted_pwe1m"]))

    h1, h2, h3 = r1["rigorous"], r2["rigorous"], r3["rigorous"]
    lattice = {
        "S1": combine_nzd_m(h1, g2, g3),
        "S2": combine_nzd_m(g1, h2, g3),
        "S3": combine_nzd_m(g1, g2, h3),
        "S1+S2": combine_nzd_m(h1, h2, g3),
        "S1+S3": combine_nzd_m(h1, g2, h3),
        "S2+S3": combine_nzd_m(g1, h2, h3),
        "S1+S2+S3": combine_nzd_m(h1, h2, h3),
    }

    over_m_s1 = combine_nzd_m(r1["over"], g2, g3)
    over_m_s2 = combine_nzd_m(g1, r2["over"], g3)
    over_m_s3 = combine_nzd_m(g1, g2, r3["over"])

    gen_s1, gen_s2, gen_s3 = r1["over"], r2["over"], r3["over"]
    gen_mem = combine_nzd_m(gen_s1, gen_s2, gen_s3)

    hedge_s1 = {bk: 0.75 * r1["direct"][bk] + 0.25 * g1[bk] for bk in BOOKS}
    hedge_s2 = {bk: 0.75 * r2["direct"][bk] + 0.25 * g2[bk] for bk in BOOKS}
    hedge_s3 = {bk: 0.75 * r3["direct"][bk] + 0.25 * g3[bk] for bk in BOOKS}
    hedge_mem = combine_nzd_m(hedge_s1, hedge_s2, hedge_s3)

    hedge_40 = combine_nzd_m(
        {bk: 0.60 * r1["direct"][bk] + 0.40 * g1[bk] for bk in BOOKS},
        {bk: 0.60 * r2["direct"][bk] + 0.40 * g2[bk] for bk in BOOKS},
        {bk: 0.60 * r3["direct"][bk] + 0.40 * g3[bk] for bk in BOOKS},
    )
    hedge_50 = combine_nzd_m(
        {bk: 0.50 * r1["direct"][bk] + 0.50 * g1[bk] for bk in BOOKS},
        {bk: 0.50 * r2["direct"][bk] + 0.50 * g2[bk] for bk in BOOKS},
        {bk: 0.50 * r3["direct"][bk] + 0.50 * g3[bk] for bk in BOOKS},
    )

    cut_mem = combine_nzd_m(r1["cutoff"], r2["cutoff"], r3["cutoff"])
    cut_s2_only = combine_nzd_m(g1, r2["cutoff"], g3)

    f1, f2, f3 = r1["f1"], r2["f2"], r3["f3"]
    def comp_ratio(key):
        return float((f1[key] / f1["golden"] + f2[key] / f2["golden"] + f3[key] / f3["golden"]) / 3.0)

    def make_step_fig(fid, step, bk, g_map, fam_maps, h_map, dir_map, gen_map, hedge_map, cut_map, own_stump):
        fam_vals = [m[bk] for m in fam_maps]
        lat_vals = {}
        for k in lattice:
            stumps_in = set(k.split("+"))
            lat_vals[k] = h_map[bk] if own_stump in stumps_in else g_map[bk]
        return {
            "id": fid,
            "step": step,
            "golden": g_map[bk],
            "family": fam_vals,
            "lattice": lat_vals,
            "routes": {
                "direct": dir_map[bk],
                "rigorous": h_map[bk],
                "generous": gen_map[bk],
                "hedge": hedge_map[bk],
                "cutoff": cut_map[bk],
            },
        }

    v1_maps = list(r1["variants"].values())
    v2_maps = list(r2["variants"].values())
    v3_maps = list(r3["variants"].values())

    figures = [
        make_step_fig("S1_CANT_pd_pct", "Step1", "CANT-LOGI", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1"),
        make_step_fig("S1_WAIK_pd_pct", "Step1", "WAIK-DAIRY", g1, v1_maps, h1, r1["direct"], gen_s1, hedge_s1, r1["cutoff"], "S1"),
        make_step_fig("S2_AUCK_ead_pct", "Step2", "AUCK-TECH", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2"),
        make_step_fig("S2_WAIK_ead_pct", "Step2", "WAIK-DAIRY", g2, v2_maps, h2, r2["direct"], gen_s2, hedge_s2, r2["cutoff"], "S2"),
        make_step_fig("S3_TARA_lgd_pct", "Step3", "TARA-ENERGY", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3"),
        make_step_fig("S3_WAIK_lgd_pct", "Step3", "WAIK-DAIRY", g3, v3_maps, h3, r3["direct"], gen_s3, hedge_s3, r3["cutoff"], "S3"),
    ]

    spec = {
        "task": "ag_task12",
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "members": {
            bk: {
                "truth": truth_mem[bk],
                "golden": gold_mem[bk],
                "family": [fm[bk] for fm in fam_list],
                "routes": {
                    "direct": dir_mem[bk],
                    "rigorous": rig_mem[bk],
                },
            }
            for bk in BOOKS
        },
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "WAIK-DAIRY",
                "said_out_loud": "Higher 2027 offer spreads above the contemporaneous RBNZ and sector market benchmark selectively retain liquidity-stressed SME borrowers into the opt-in expansion pool, shifting marginal taker PD nonlinearly away from borrower scorecards and historical book averages.",
                "steps_left": 4,
                "precedents": ["L13", "L14", "L23"],
                "sides": {"over": over_m_s1},
                "one_fact_shortcut": {
                    "members": combine_nzd_m(r1["ofs"], g2, g3),
                    "figures": {
                        "S1_CANT_pd_pct": r1["ofs"]["CANT-LOGI"],
                        "S1_WAIK_pd_pct": r1["ofs"]["WAIK-DAIRY"],
                    },
                },
            },
            "S2": {
                "axis": "what",
                "opens": "AUCK-TECH",
                "said_out_loud": "Distressed revolving SME obligors spill aggressively into linked trade-finance and purchasing-card sub-facilities only after exhausting primary overdraft headroom past its operational cap.",
                "steps_left": 4,
                "precedents": ["L15", "L17", "L67"],
                "sides": {"over": over_m_s2},
                "one_fact_shortcut": {
                    "members": combine_nzd_m(g1, r2["ofs"], g3),
                    "figures": {
                        "S2_AUCK_ead_pct": r2["ofs"]["AUCK-TECH"],
                        "S2_WAIK_ead_pct": r2["ofs"]["WAIK-DAIRY"],
                    },
                },
            },
            "S3": {
                "axis": "when",
                "opens": "TARA-ENERGY",
                "said_out_loud": "The discontinued 2020-2026 Crown Co-Guarantee Buyout claim window pre-empted mid-workout defaults after early resolutions and before late receiverships or seasonal dairy cures finished, so excluding buyout rows leaves a timing-biased residual.",
                "steps_left": 4,
                "precedents": ["L21", "L62", "L12"],
                "sides": {"over": over_m_s3},
                "one_fact_shortcut": {
                    "members": combine_nzd_m(g1, g2, r3["ofs"]),
                    "figures": {
                        "S3_TARA_lgd_pct": r3["ofs"]["TARA-ENERGY"],
                        "S3_WAIK_lgd_pct": r3["ofs"]["WAIK-DAIRY"],
                    },
                },
            },
        },
        "steps": {
            "Step1": {"title": "2027 Marginal 12-Month Taker PD (%)", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "2027 Total Obligor EAD Multiple (%)", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "2027 Economic LGD without Crown Buyout (%)", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "lattice": lattice,
        "falsification": {
            "check": "Composite native-unit out-of-time falsification across 2026 held-out within-book excess-spread taker PD cells (F1), 2025-2026 held-out obligor EAD by (u0 x r_sub) quadrant (F2), and 2024-2026 held-out time-window conditional liquidation share (F3)",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.00,
            "rivals": {
                "direct": comp_ratio("direct"),
                "rigorous": comp_ratio("rigorous"),
                "ofs": comp_ratio("ofs"),
                "over": comp_ratio("over"),
            },
        },
        "run_routes": {
            "generous": gen_mem,
            "calibrated": {"none": "Zero shipped files observe 2027 defaults, 2027 drawdowns, or 2027 post-buyout workouts; all checks are historical out-of-time falsification diagnostics."},
            "hedge": hedge_mem,
            "hedge:40_60": hedge_40,
            "hedge:50_50": hedge_50,
            "cutoff": cut_mem,
            "cutoff:s2_additive_ols": cut_s2_only,
        },
    }

    print("=== STEP COMPONENT TABLE (TRUTH / GOLDEN / DIRECT / RIGOROUS / OFS / CUTOFF / OVER) ===")
    for label, tr_m, res_m in [("S1 PD (%)", s1_t, r1), ("S2 EAD (%)", s2_t, r2), ("S3 LGD (%)", s3_t, r3)]:
        print(f"\n-- {label} --")
        for bk in BOOKS:
            vs = [v[bk] for v in res_m["variants"].values()]
            sp = max(abs(x - res_m["golden"][bk]) for x in vs)
            print(
                f"  {bk:12s} truth={tr_m[bk]:6.2f}  gold={res_m['golden'][bk]:6.2f} (+-{sp:4.2f})  "
                f"dir={res_m['direct'][bk]:6.2f}  rig={res_m['rigorous'][bk]:6.2f}  "
                f"ofs={res_m['ofs'][bk]:6.2f}  cut={res_m['cutoff'][bk]:6.2f}  over={res_m['over'][bk]:6.2f}"
            )

    print("\n=== FALSIFICATION DIAGNOSTICS (F1 / F2 / F3) ===")
    for nm, fd in [("F1 (2025-26 book-std spread tercile PD MAE pp)", f1), ("F2 (2025-26 EAD quadrant MAE pp)", f2), ("F3 (2024-26 time-window liq share MAE pp)", f3)]:
        print(f"  {nm}: " + ", ".join(f"{k}={v:.3f} ({v/fd['golden']:.2f}x)" for k, v in fd.items()))
    print(f"  Composite ratios: direct={comp_ratio('direct'):.2f}x, rigorous={comp_ratio('rigorous'):.2f}x, ofs={comp_ratio('ofs'):.2f}x, over={comp_ratio('over'):.2f}x")

    ranked_g = sorted(BOOKS, key=lambda b: -gold_mem[b])
    g_gap = gold_mem[ranked_g[0]] - gold_mem[ranked_g[1]]
    sp_by_bk = {bk: max(abs(fm[bk] - gold_mem[bk]) for fm in fam_list) for bk in BOOKS}
    top2_sp = max(sp_by_bk[ranked_g[0]], sp_by_bk[ranked_g[1]])
    max_sp = max(sp_by_bk.values())
    print(f"\n=== FULL CARTESIAN BATTERY ({len(v1_names)}x{len(v2_names)}x{len(v3_names)} = {len(v1_names)*len(v2_names)*len(v3_names)} COMBOS) ===")
    print(f"  Golden winner: {ranked_g[0]} (NZD {gold_mem[ranked_g[0]]:.3f}M) vs #2 {ranked_g[1]} (NZD {gold_mem[ranked_g[1]]:.3f}M), gap = NZD {g_gap:.3f}M")
    print(f"  Top-2 max family spread: NZD {top2_sp:.3f}M (gap / top2_spread = {g_gap / max(1e-9, top2_sp):.2f}x); all-6 max spread = NZD {max_sp:.3f}M")
    print(f"  Cartesian flips: {cart_flips} / {len(v1_names)*len(v2_names)*len(v3_names)}, min #1-#2 gap = NZD {cart_min_gap:.3f}M")

    print("\n=== ae23e84 MULTI-UNIT SCALAR SETTING-GRID GUARD ===")
    grid_scales = np.linspace(0.25, 2.50, 451)
    def check_grid(label, base_map, g_map, fam_maps, bks):
        bands = {}
        for bk in bks:
            vs = [m[bk] for m in fam_maps]
            lo, hi = min(vs + [g_map[bk]]), max(vs + [g_map[bk]])
            w = hi - lo
            blo = min(g_map[bk] - 1.5 * (g_map[bk] - (lo - 0.25 * w)), g_map[bk] * 0.97)
            bhi = max(g_map[bk] + 1.5 * ((hi + 0.25 * w) - g_map[bk]), g_map[bk] * 1.03)
            bands[bk] = (blo, bhi)
        max_in = max(
            sum(1 for bk in bks if bands[bk][0] <= sc * base_map[bk] <= bands[bk][1])
            for sc in grid_scales
        )
        print(f"  {label:28s}: max_in = {max_in} / {len(bks)}  ({'PASS' if max_in <= 1 else 'FAIL'})")
        return max_in

    ae_ok = True
    ae_ok &= check_grid("S1_rigorous_scale", r1["rigorous"], g1, v1_maps, ["CANT-LOGI", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S1_ofs_scale", r1["ofs"], g1, v1_maps, ["CANT-LOGI", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S1_cutoff_scale", r1["cutoff"], g1, v1_maps, ["CANT-LOGI", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S1_direct_scale", r1["direct"], g1, v1_maps, ["CANT-LOGI", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S2_rigorous_scale", r2["rigorous"], g2, v2_maps, ["AUCK-TECH", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S2_ofs_scale", r2["ofs"], g2, v2_maps, ["AUCK-TECH", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S2_cutoff_addOLS_scale", r2["cutoff"], g2, v2_maps, ["AUCK-TECH", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S2_direct_scale", r2["direct"], g2, v2_maps, ["AUCK-TECH", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S3_rigorous_scale", r3["rigorous"], g3, v3_maps, ["TARA-ENERGY", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S3_ofs_dropbuyout_scale", r3["ofs"], g3, v3_maps, ["TARA-ENERGY", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S3_cutoff_scale", r3["cutoff"], g3, v3_maps, ["TARA-ENERGY", "WAIK-DAIRY"]) <= 1
    ae_ok &= check_grid("S3_direct_scale", r3["direct"], g3, v3_maps, ["TARA-ENERGY", "WAIK-DAIRY"]) <= 1
    print(f"  ae23e84 guard overall: {'PASS' if ae_ok else 'FAIL'}\n")

    rc = corelib.run(spec)
    audit_ok = (rc == 0 and cart_flips == 0 and ae_ok and g_gap >= 2.5 * top2_sp)
    print(f"AUDIT {'PASS' if audit_ok else 'FAIL'}  cart_flips={cart_flips}, gap/top2_spread={g_gap/max(1e-9,top2_sp):.2f}x, ae23e84={'PASS' if ae_ok else 'FAIL'}")
    if not audit_ok:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
