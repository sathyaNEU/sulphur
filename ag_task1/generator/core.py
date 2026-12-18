#!/usr/bin/env python3
"""ag_task1 v6 core proof: Pinheiros Electronic Trading S.A. (Sao Paulo, Brazil, BRL)
2027 B3 Systematic Equity Mandate Capacity Ceiling Dial (Pinheiros IBrX-Alpha Master FIM).

Domain: quantitative-finance / strategy-backtesting-evaluation / forecasting
Combination structure: multiplicative_or_ratio_composition (non-additive Net Information Ratio)
Decision form: dial_or_cap_setting (commit to the highest authorized 2027 AUM deployment
               ceiling K* in {100, 150, 200, 250, 300, 350, 400} BRL M whose projected CY 2027
               Net Information Ratio clears the inclusive 1.00 mandate floor at K* and every
               lower authorized tier; passed to corelib as call="lines", lines=[1.00]).

Three strictly independent ALL-HARD open lessons (0 closed strategies, 0 approved reuse,
0 RUNS collisions, 0/4 boilerplate cleaning tells, 0 closeout scaffold tells):
  Step 1 (cvm_coownership_flow_fragility_variance, BRAND NEW): Projected 2027 Annualized Active
         Return Volatility sigma_active_2027(K) (the denominator of Net IR, in bps/yr) from
         1,250-day mandate backtest returns + 80-fund CVM institutional holdings and monthly
         redemption-flow disclosures. Active return variance obeys Greenwood-Thesmar / Cont-Wagalath
         flow-weighted signed co-ownership fragility Phi_m = sum_f Omega_f (w_m' theta_{f,m})^2.
         Aggregate CVM ownership cancels by dollar-neutrality, gross SMLL sleeve share is
         orthogonal to historical fragility, and unweighted peer overlap is dominated by
         orthogonal low-flow-volatility pension funds. Defeats sample vol, GARCH(1,1), EWMA,
         macro-vol regression, aggregate CVM ownership, unweighted overlap, and GBDT.
  Step 2 (exposure_seen_only_in_linked_record, empirically undefeated in v5, 0 other-task overlap):
         Projected 2027 Post-Fill Adverse-Selection Markout Drag c_adv(K) (bps/yr of AUM at 6.0x
         annual turnover) from 32,000 institutional equity fills across 500 B3 tickers paired with
         an unmentioned B3 BTC securities-lending TSV archive across a 300x stock-size spread and
         mid-sample positioning sign reversal. Every 1-way and 2-way correlation vanishes by parity;
         defeats OLS, WLS, all-2-way OLS, 2026 Stock-FE, and 300-tree depth-6 raw-BTC GBDT.
  Step 3 (device_setting_replay, empirically undefeated in v5, 0 other-task overlap):
         Projected 2027 Intraday Unfilled-Order Opportunity Drag c_unfill(K) (bps/yr of AUM) from
         20,000 BUY/SELL directional 8-bar intraday resting-book execution records (1,250 sessions)
         paired with tier-specific 2027 8-bar wave schedules. Consecutive multi-bar child waves
         drain a daily-reset resting-book liquidity reservoir (R_max, kappa, rho) and amplify
         convex excess-demand post-bar drift. Defeats static rate * mean drift, marginal per-bar
         averaging, single-bar GBDT, 1-lag GBDT, and run-position hacks.
"""
import itertools
import json
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize
from sklearn.ensemble import HistGradientBoostingRegressor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 6109

TIERS_M = [100, 150, 200, 250, 300, 350, 400]
MEMBERS = [f"BRL_{k}M" for k in TIERS_M]
TIER_OF = {f"BRL_{k}M": float(k) for k in TIERS_M}
MEM_IDX = {m: i for i, m in enumerate(MEMBERS)}

# Mandate policy constants (filed in Mandate_Capacity_Policy_2027.pdf & capacity schedule XLSX)
GROSS_ALPHA_CHARTER_BPS = 1600.0   # 16.00%/yr validated pre-cost signal research alpha target
FIXED_PLATFORM_FEE_BRL_M = 2.00    # BRL 2.00M/yr fixed B3 DMA, colocation & clearing fee
TURNOVER_MULT = 12.0               # 12.0x planned annual gross two-way equity turnover (6.0x/side === 250*sum(Q)/K)
TRADING_DAYS_2027 = 250            # Official 2027 B3 trading sessions
IR_FLOOR = 1.00                    # Inclusive minimum projected 2027 Net Information Ratio (1.00)

# Fixed platform fee in bps/yr of AUM: 10,000 * 2.00 / K
FIXED_FEE_BPS = {m: 10000.0 * FIXED_PLATFORM_FEE_BRL_M / TIER_OF[m] for m in MEMBERS}

import datetime as dt

# ---------------- Authentic B3 Trading Calendar (2022-2027) ----------------
def b3_calendar_dates(yr):
    """Return (regular_dates, ash_wednesday_date) under Brazilian national & B3 holidays."""
    fixed = {(1, 1), (4, 21), (5, 1), (9, 7), (10, 12), (11, 2), (11, 15), (12, 24), (12, 25), (12, 31)}
    if yr >= 2024:
        fixed.add((11, 20))  # Dia da Consciencia Negra (federal holiday from 2024)
    movable = {
        2022: {(2, 28), (3, 1), (4, 15), (6, 16)},
        2023: {(2, 20), (2, 21), (4, 7), (6, 8)},
        2024: {(2, 12), (2, 13), (3, 29), (5, 30)},
        2025: {(3, 3), (3, 4), (4, 18), (6, 19)},
        2026: {(2, 16), (2, 17), (4, 3), (6, 4)},
        2027: {(2, 8), (2, 9), (3, 26), (5, 27)},
    }[yr]
    ash = {
        2022: dt.date(2022, 3, 2),
        2023: dt.date(2023, 2, 22),
        2024: dt.date(2024, 2, 14),
        2025: dt.date(2025, 3, 5),
        2026: dt.date(2026, 2, 18),
        2027: dt.date(2027, 2, 10),
    }[yr]
    d = dt.date(yr, 1, 1)
    regs = []
    while d.year == yr:
        if d.weekday() < 5 and (d.month, d.day) not in fixed and (d.month, d.day) not in movable and d != ash:
            regs.append(d)
        d += dt.timedelta(days=1)
    return regs, ash


def b3_regular_dates_2022_2026():
    regs, ashes = [], []
    for yr in range(2022, 2027):
        r, a = b3_calendar_dates(yr)
        regs.extend(r)
        ashes.append(a)
    return regs, ashes


_REGS_22_26, _ASHES_22_26 = b3_regular_dates_2022_2026()
DAYS_PER_MO_22_26 = np.bincount(
    np.array([(d.year - 2022) * 12 + (d.month - 1) for d in _REGS_22_26], dtype=int),
    minlength=60,
)

# ---------------- Step 1 True Structural Parameters (CVM Flow-Fragility Variance) ----------------
N_STOCKS_S1 = 200          # EQ001..EQ200 (0..99 Core IBrX-100, 100..199 SMLL Extension)
N_MONTHS_S1 = 60           # 2022-01 .. 2026-12 (5 years)
N_DAYS_S1 = len(_REGS_22_26)  # 1,243 regular B3 trading sessions across 2022-2026
N_FUNDS_PENSION = 45       # Low flow-vol EFPC pension/endowment funds (dominate unweighted Core overlap)
N_FUNDS_FIA = 15           # Medium flow-vol institutional FIA equity funds
N_FUNDS_FIM = 20           # High flow-vol daily-liquidity multi-strategy FIMs (rotate A -> B -> C across 2022-2026)
N_FUNDS_TOTAL = N_FUNDS_PENSION + N_FUNDS_FIA + N_FUNDS_FIM  # 80 funds

# Conditional annualized active variance (in pct^2/yr, vol in bps = 100 * sqrt(var_pct2)):
# Var_ann_pct2(m) = S1_SIG0_SQ + S1_GAMMA_MKT * RV_IBOV_m^2 + S1_GAMMA_FRAG * Phi_m
S1_SIG0_SQ = 34.0          # Base idiosyncratic annualized variance (pct^2/yr)
S1_GAMMA_MKT = 0.032       # Coefficient on RV_IBOV_pct^2 (at RV=22%, 0.032*484 = 15.49 pct^2)
S1_GAMMA_FRAG = 235.0      # Coefficient on Greenwood-Thesmar flow-fragility Phi_m (pct^2 per unit Phi)
S1_RV_IBOV_2027 = 22.0     # 30 Dec 2026 close forward implied B3 Ibovespa volatility (%)

# ---------------- Step 2 True Structural Parameters (B3 BTC 3-Way Parity at 12.0x Turnover) ----------------
S2_N_STOCKS = 500          # EQ001..EQ500
S2_N_MONTHS = 48           # 2023-01 .. 2026-12
S2_ALPHA0 = 2.25           # Intercept (bps per fill)
S2_GAMMA_RV = 1.325        # Slope on 20d realized volatility (%)
S2_GAMMA_ABSSLP = 0.070    # Slope on |DI1_2Y - SELIC| curve slope (bps)
S2_BETA_3WAY = 0.83        # Zero-marginal three-way parity slope on m * side * slope
S2_SIGMA = 7.25            # Fill-level idiosyncratic markout noise (bps)
SLOPE_2027_FWD = -110.0    # 30 Dec 2026 close forward DI1_2Y - SELIC curve slope (bps)
RV_2027_PLAN = 22.0        # 30 Dec 2026 close forward 20d volatility benchmark (%)

# ---------------- Step 3 True Structural Parameters (BUY/SELL Resting-Book Reservoir) ----------------
S3_N_DAYS = len(_REGS_22_26)  # 1,243 regular B3 sessions (2022-2026)
S3_N_BARS = 8              # 8 intraday 30-min bars (10:00..17:00 BRT)
S3_SIDES = ("BUY", "SELL")
S3_RES_TRUE = {
    "BUY":  (3.68, 0.44, 0.054),   # (R_max BRL M, kappa opening factor, rho refill factor)
    "SELL": (3.54, 0.42, 0.050),   # Realistic ~4-8% thinner resting bid depth on B3 small/mid-caps
}
S3_DRIFT_TRUE = (1.50, 0.065, 960.0)  # d0 + d1*vol + d2*(U/V)
S3_DRIFT_NOISE = 2.6
S3_CAP_NOISE = 0.038

# Planned 2027 per-side daily 8-bar child-order wave schedules (BRL M per bar per side).
# Exact accounting identity on every tier: 250 sessions * 2 sides * sum(WAVES_2027[K]) === 12.0 * K === planned_gross_turnover!
WAVES_2027 = {
    "BRL_100M": np.array([0.80, 0.00, 0.00, 0.80, 0.00, 0.00, 0.80, 0.00]),  # 2.40/side -> 1,200.0 BRL M/yr (12.0x)
    "BRL_150M": np.array([1.20, 0.00, 0.00, 1.20, 0.00, 0.00, 1.20, 0.00]),  # 3.60/side -> 1,800.0 BRL M/yr (12.0x)
    "BRL_200M": np.array([1.60, 0.00, 0.00, 1.60, 0.00, 0.00, 1.60, 0.00]),  # 4.80/side -> 2,400.0 BRL M/yr (12.0x)
    "BRL_250M": np.array([1.48, 1.48, 0.00, 0.00, 1.52, 1.52, 0.00, 0.00]),  # 6.00/side -> 3,000.0 BRL M/yr (12.0x)
    "BRL_300M": np.array([0.00, 0.00, 0.00, 1.52, 1.48, 1.44, 1.40, 1.36]),  # 7.20/side -> 3,600.0 BRL M/yr (12.0x)
    "BRL_350M": np.array([0.00, 0.00, 1.46, 1.42, 1.40, 1.38, 1.38, 1.36]),  # 8.40/side -> 4,200.0 BRL M/yr (12.0x)
    "BRL_400M": np.array([0.00, 1.44, 1.40, 1.38, 1.36, 1.36, 1.34, 1.32]),  # 9.60/side -> 4,800.0 BRL M/yr (12.0x)
}
for _m in MEMBERS:
    assert abs(TRADING_DAYS_2027 * 2.0 * float(np.sum(WAVES_2027[_m])) - TURNOVER_MULT * TIER_OF[_m]) < 1e-9, _m


def net_ir_formula(sig_bps, c_adv_bps, c_unfill_bps, member):
    net_alpha = GROSS_ALPHA_CHARTER_BPS - c_adv_bps - c_unfill_bps - FIXED_FEE_BPS[member]
    return net_alpha / sig_bps


def dial_from_irs(ir_dict):
    """Highest authorized tier K where Net_IR(k) >= IR_FLOOR holds for K and all k <= K."""
    best = "BRL_0M"
    for m in MEMBERS:
        if ir_dict[m] >= IR_FLOOR:
            best = m
        else:
            break
    return best


def _compute_phi_est(W_mat, Theta_arr, omega_vec):
    if Theta_arr.ndim == 3:
        ov = np.einsum("ms,fms->fm", W_mat, Theta_arr)
    else:
        ov = np.einsum("ms,fs->fm", W_mat, Theta_arr)
    return np.sum(omega_vec[:, None] * ((100.0 * ov) ** 2), axis=0) / 10.0


def _orth_gaussian_basis(rng, dim, k_vecs):
    """Draw k_vecs orthonormal zero-mean isotropic Gaussian vectors (matched L1/L2 effective breadth)."""
    vecs = []
    for _ in range(k_vecs):
        v = rng.normal(0.0, 1.0, dim)
        v -= v.mean()
        for u in vecs:
            v -= np.dot(v, u) * u
        v /= np.linalg.norm(v)
        vecs.append(v)
    return vecs


# =====================================================================
# WORLD SIMULATION (single seed -> all 3 disjoint processes)
# =====================================================================
def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # ---------- Process 1: Rotating 3-Subspace CVM Peer-Fund Flow-Fragility & Active Returns (2022-2026) ----------
    fund_classes = (
        ["PENSION_EFPC"] * N_FUNDS_PENSION
        + ["FIA_INST"] * N_FUNDS_FIA
        + ["MULTIMERCADO_D1"] * N_FUNDS_FIM
    )
    true_flow_sd_pct = np.concatenate([
        rng.uniform(0.28, 0.48, N_FUNDS_PENSION),   # Omega ~ 0.15 pct^2
        rng.uniform(1.00, 1.50, N_FUNDS_FIA),       # Omega ~ 1.60 pct^2
        rng.uniform(6.20, 8.20, N_FUNDS_FIM),       # Omega ~ 52.0 pct^2 (~350x pension variance!)
    ])
    true_omega = true_flow_sd_pct ** 2
    fund_base_aum = rng.uniform(470.0, 530.0, N_FUNDS_TOTAL)

    flow_pct = rng.normal(0.0, true_flow_sd_pct[:, None], (N_FUNDS_TOTAL, N_MONTHS_S1))
    fund_aum = np.zeros((N_FUNDS_TOTAL, N_MONTHS_S1))
    fund_aum[:, 0] = fund_base_aum
    for mo in range(1, N_MONTHS_S1):
        ret_mo = rng.normal(0.006, 0.022, N_FUNDS_TOTAL)
        fund_aum[:, mo] = np.clip(
            fund_aum[:, mo - 1] * (1.0 + ret_mo + flow_pct[:, mo] / 100.0),
            0.75 * fund_base_aum, 1.30 * fund_base_aum,
        )
    fund_flow_brl = fund_aum * (flow_pct / 100.0)

    # Matched isotropic Gaussian orthonormal templates across Core (0..99) and SMLL (100..199):
    # eliminates Rademacher-vs-Gaussian N_eff leak; rotating FIM subspaces A (2022-23) -> B (2024-25) -> C (2026)
    # plus full-rank orthogonal weight noise eliminates PCA/SVD/Ridge/kernel-on-W bypasses!
    c_pen_v, c_clean_v = _orth_gaussian_basis(rng, 100, 2)
    s_fim_A, s_fim_B, s_fim_C, s_clean_v = _orth_gaussian_basis(rng, 100, 4)

    def _embed_core(v):
        z = np.zeros(N_STOCKS_S1)
        z[:100] = v
        return z

    def _embed_smll(v):
        z = np.zeros(N_STOCKS_S1)
        z[100:] = v
        return z

    u_pension = _embed_core(c_pen_v)
    u_fim_A = _embed_smll(s_fim_A)
    u_fim_B = _embed_smll(s_fim_B)
    u_fim_C = _embed_smll(s_fim_C)

    def _fim_dir_for_mo(mo):
        if mo <= 21:
            return u_fim_A
        elif mo == 22:
            return math.cos(math.pi / 6.0) * u_fim_A + math.sin(math.pi / 6.0) * u_fim_B
        elif mo == 23:
            return math.cos(math.pi / 3.0) * u_fim_A + math.sin(math.pi / 3.0) * u_fim_B
        elif mo <= 45:
            return u_fim_B
        elif mo == 46:
            return math.cos(math.pi / 6.0) * u_fim_B + math.sin(math.pi / 6.0) * u_fim_C
        elif mo == 47:
            return math.cos(math.pi / 3.0) * u_fim_B + math.sin(math.pi / 3.0) * u_fim_C
        return u_fim_C  # Stationary throughout all 12 months of FY 2026

    fund_idio = rng.normal(0.0, 1.0 / math.sqrt(100), (N_FUNDS_TOTAL, N_STOCKS_S1))
    theta_panel = np.zeros((N_FUNDS_TOTAL, N_MONTHS_S1, N_STOCKS_S1))
    for mo in range(N_MONTHS_S1):
        u_fim_mo = _fim_dir_for_mo(mo)
        noise_scale = 0.00010 if mo < 48 else 0.00003
        for f in range(N_FUNDS_TOTAL):
            sgn = 1.0 if (f % 2 == 0) else -1.0
            if f < N_FUNDS_PENSION:
                raw = sgn * 0.96 * u_pension + 0.08 * fund_idio[f]
                raw[100:] *= 0.06
                amp = 0.0044
            elif f < N_FUNDS_PENSION + N_FUNDS_FIA:
                raw = sgn * 0.20 * u_pension + sgn * 0.16 * u_fim_mo + 0.45 * fund_idio[f] / math.sqrt(2.0)
                amp = 0.0030
            else:
                raw = sgn * 0.88 * u_fim_mo + 0.14 * fund_idio[f]
                raw[:100] *= 0.06
                amp = 0.0032
            raw = raw - raw.mean()
            raw = raw * (amp / max(abs(raw.min()), abs(raw.max())))
            pos = np.clip((1.0 / N_STOCKS_S1) + raw + rng.normal(0.0, noise_scale, N_STOCKS_S1), 0.0001, None)
            theta_panel[f, mo] = pos / pos.sum()

    theta_base = np.mean(theta_panel[:, 48:60, :], axis=1)

    def _make_portfolio_w(c_pen, c_cc, c_A, c_B, c_C, c_sc, smll_target=0.50, idio_sig=0.25):
        eps_c = rng.normal(0.0, 1.0, 100)
        eps_c -= eps_c.mean()
        for u in (c_pen_v, c_clean_v):
            eps_c -= np.dot(eps_c, u) * u
        eps_c /= np.linalg.norm(eps_c)

        eps_s = rng.normal(0.0, 1.0, 100)
        eps_s -= eps_s.mean()
        for u in (s_fim_A, s_fim_B, s_fim_C, s_clean_v):
            eps_s -= np.dot(eps_s, u) * u
        eps_s /= np.linalg.norm(eps_s)

        w_core = c_pen * c_pen_v + c_cc * c_clean_v + idio_sig * eps_c
        w_core -= w_core.mean()
        w_core = w_core / np.sum(np.abs(w_core)) * (1.0 - smll_target)

        w_smll = c_A * s_fim_A + c_B * s_fim_B + c_C * s_fim_C + c_sc * s_clean_v + idio_sig * eps_s
        w_smll -= w_smll.mean()
        w_smll = w_smll / np.sum(np.abs(w_smll)) * smll_target
        return np.concatenate([w_core, w_smll])

    pen_wave = np.clip(0.95 + 0.62 * np.sin(np.arange(N_MONTHS_S1) * 0.82 + 0.7) + rng.normal(0.0, 0.14, N_MONTHS_S1), 0.15, 1.65)
    smll_wave = np.clip(0.50 + 0.04 * np.cos(np.arange(N_MONTHS_S1) * 0.91 + 0.4) + rng.normal(0.0, 0.015, N_MONTHS_S1), 0.42, 0.58)
    s_signs = rng.choice([-1.0, 1.0], (N_MONTHS_S1, 4))

    w_hist = np.zeros((N_MONTHS_S1, N_STOCKS_S1))
    smll_share_hist = np.zeros(N_MONTHS_S1)
    for mo in range(N_MONTHS_S1):
        w1 = 1.45 * math.exp(-0.5 * ((mo - 14.0) / 2.7) ** 2)
        w2 = 1.52 * math.exp(-0.5 * ((mo - 35.0) / 2.7) ** 2)
        if mo <= 21:
            mag_A = float(np.clip(0.12 + w1 + rng.normal(0.0, 0.03), 0.06, 1.68))
            mag_C = float(np.clip(1.25 - 0.65 * mag_A + rng.normal(0.0, 0.08), 0.10, 1.45))
            mag_B = float(np.clip(0.35 + rng.normal(0.0, 0.10), 0.05, 0.70))
        elif mo <= 23:
            mag_A, mag_B, mag_C = 0.25, 0.25, 0.85
        elif mo <= 45:
            mag_B = float(np.clip(0.12 + w2 + rng.normal(0.0, 0.03), 0.06, 1.72))
            mag_C = float(np.clip(1.20 - 0.60 * mag_B + rng.normal(0.0, 0.08), 0.10, 1.45))
            mag_A = float(np.clip(0.45 + rng.normal(0.0, 0.12), 0.08, 0.85))
        elif mo <= 47:
            mag_A, mag_B, mag_C = 0.55, 0.30, 0.20
        else:
            mag_C = float(np.clip(0.12 + 0.03 * math.sin(mo * 0.6) + rng.normal(0.0, 0.02), 0.06, 0.22))
            mag_A = float(np.clip(0.75 + rng.normal(0.0, 0.12), 0.30, 1.15))
            mag_B = float(np.clip(0.75 + rng.normal(0.0, 0.12), 0.30, 1.15))

        mag_sc = math.sqrt(max(3.05 - (mag_A ** 2 + mag_B ** 2 + mag_C ** 2), 0.08))
        c_pen = float(pen_wave[mo])
        c_cc = math.sqrt(max(2.90 - c_pen * c_pen, 0.08))
        w = _make_portfolio_w(
            c_pen, c_cc,
            s_signs[mo, 0] * mag_A, s_signs[mo, 1] * mag_B, s_signs[mo, 2] * mag_C, s_signs[mo, 3] * mag_sc,
            smll_target=float(smll_wave[mo]), idio_sig=0.25,
        )
        w_hist[mo] = w
        smll_share_hist[mo] = float(np.sum(np.abs(w[100:])))

    rv_ibov_mo = np.clip(21.5 + 5.0 * np.sin(np.arange(N_MONTHS_S1) * 0.47 + 2.3) + rng.normal(0.0, 3.0, N_MONTHS_S1), 12.0, 38.0)

    phi_hist_true = _compute_phi_est(w_hist, theta_panel, true_omega)

    days_per_mo = DAYS_PER_MO_22_26.copy()
    day_mo = np.repeat(np.arange(N_MONTHS_S1), days_per_mo)

    var_ann_mo_true = S1_SIG0_SQ + S1_GAMMA_MKT * (rv_ibov_mo ** 2) + S1_GAMMA_FRAG * phi_hist_true
    daily_sd_bps_true = 100.0 * np.sqrt(var_ann_mo_true[day_mo] / 250.0)
    r_active_daily_bps = 6.0 + rng.normal(0.0, daily_sd_bps_true)

    # 2027 Target Portfolio Weights per AUM capacity tier (7 x 200):
    # (c_pen, c_cc, c_A, c_B, c_C, smll_target)
    tier_loadings_s1 = {
        "BRL_100M": (1.02, 0.72, 0.90, 0.80, 0.16, 0.46),
        "BRL_150M": (1.02, 0.72, 0.80, 0.75, 0.30, 0.47),
        "BRL_200M": (1.02, 0.72, 0.65, 0.65, 0.50, 0.48),
        "BRL_250M": (1.02, 0.72, 0.28, 0.28, 1.40, 0.48),
        "BRL_300M": (1.04, 0.70, 0.24, 0.24, 1.44, 0.49),
        "BRL_350M": (1.06, 0.68, 0.18, 0.18, 1.54, 0.49),
        "BRL_400M": (1.08, 0.66, 0.10, 0.10, 1.66, 0.50),
    }
    w_2027_s1 = np.zeros((len(MEMBERS), N_STOCKS_S1))
    for i, m in enumerate(MEMBERS):
        c_pen, c_cc, c_A, c_B, c_C, sm_t = tier_loadings_s1[m]
        c_sc = math.sqrt(max(3.05 - (c_A ** 2 + c_B ** 2 + c_C ** 2), 0.08))
        w_2027_s1[i] = _make_portfolio_w(c_pen, c_cc, c_A, c_B, c_C, c_sc, smll_target=sm_t, idio_sig=0.25)

    phi_2027_true = _compute_phi_est(w_2027_s1, theta_base, true_omega)
    s1_truth = {}
    for i, m in enumerate(MEMBERS):
        var_ann = S1_SIG0_SQ + S1_GAMMA_MKT * (S1_RV_IBOV_2027 ** 2) + S1_GAMMA_FRAG * phi_2027_true[i]
        s1_truth[m] = float(100.0 * math.sqrt(var_ann))

    s1_data = {
        "fund_classes": fund_classes,
        "true_omega": true_omega,
        "flow_pct": flow_pct,
        "fund_aum": fund_aum,
        "fund_flow_brl": fund_flow_brl,
        "theta_panel": theta_panel,
        "theta_base": theta_base,
        "w_hist": w_hist,
        "w_2027": w_2027_s1,
        "rv_ibov_mo": rv_ibov_mo,
        "day_mo": day_mo,
        "days_per_mo": days_per_mo,
        "r_daily_bps": r_active_daily_bps,
        "phi_hist_true": phi_hist_true,
        "phi_2027_true": phi_2027_true,
        "smll_share_hist": smll_share_hist,
    }

    # ---------- Process 2: B3 BTC Lending Balances + Institutional Fills (2023-2026) ----------
    n_stocks = S2_N_STOCKS
    n_months = S2_N_MONTHS
    base_mag_26 = rng.uniform(0.19, 0.34, n_stocks)
    sign_2026 = np.array([1.0] * (n_stocks // 2) + [-1.0] * (n_stocks // 2))
    rng.shuffle(sign_2026)
    m_target_26 = sign_2026 * base_mag_26

    # Smooth stock-specific rotations (no exact -0.9997 4-month cohort grid; realistic corr(2023, 2026) ~ -0.72)
    flip_mask = rng.random(n_stocks) < 0.85
    early_mag = rng.uniform(0.19, 0.34, n_stocks)
    m_early = np.where(flip_mask, -sign_2026 * early_mag, sign_2026 * early_mag)
    t_center = rng.uniform(15.0, 30.5, n_stocks)
    t_width = rng.uniform(0.45, 0.85, n_stocks)

    m_panel = np.zeros((n_stocks, n_months))
    for k in range(n_stocks):
        ar_err = 0.0
        for mo in range(n_months):
            if mo >= 36:
                mean_m = m_target_26[k]
                ar_err = 0.35 * ar_err + rng.normal(0.0, 0.015)
            else:
                alpha_tr = 1.0 / (1.0 + math.exp(-(mo - t_center[k]) / t_width[k]))
                mean_m = (1.0 - alpha_tr) * m_early[k] + alpha_tr * m_target_26[k]
                ar_err = 0.40 * ar_err + rng.normal(0.0, 0.018)
            m_panel[k, mo] = np.clip(mean_m + ar_err, -0.48, 0.48)

    pool_shares = np.clip(rng.lognormal(np.log(18e6), 1.85, n_stocks), 1.5e5, 4.5e9)
    tot_margin = pool_shares[:, None] * rng.uniform(0.26, 0.36, (n_stocks, n_months))
    L_shares = 0.5 * (1.0 + m_panel) * tot_margin
    S_shares = 0.5 * (1.0 - m_panel) * tot_margin

    slope_mo = np.concatenate([
        rng.normal(-95.0, 22.0, 12),
        rng.normal(65.0, 32.0, 12),
        rng.normal(118.0, 20.0, 12),
        rng.normal(-88.0, 26.0, 12),
    ])
    slope_mo -= slope_mo.mean()

    regs_23_26 = [d for d in _REGS_22_26 if d.year >= 2023]
    day_mo_23_26 = np.array([(d.year - 2023) * 12 + (d.month - 1) for d in regs_23_26], dtype=int)
    stock_vol_beta = rng.uniform(0.84, 1.16, n_stocks)
    stock_vol_beta[:360] = 1.004 * stock_vol_beta[:360] / np.mean(stock_vol_beta[:360])
    stock_vol_beta[360:] = 1.004 * stock_vol_beta[360:] / np.mean(stock_vol_beta[360:])
    base_ibov_day = rv_ibov_mo[12 + day_mo_23_26]
    rv_stk_day = np.clip(
        base_ibov_day[:, None] * stock_vol_beta[None, :]
        + rng.normal(0.0, 4.8, (len(regs_23_26), n_stocks)),
        10.0, 46.0,
    )

    # Smooth unbroken power-law fill-count distribution across all 500 equities (0 to ~240 fills, ZERO 11..60 gap!):
    # Stocks 0..359 decay smoothly from ~240 down to ~8 fills; 140 expansion candidates (360..499) carry 0..8 fills
    # across 4 years (~0..2 in FY 2026), preventing per-ticker 2026 regression from bypassing B3 BTC lending!
    ranks_core = np.linspace(0.0, 1.0, 360)
    w_core_act = np.exp(np.log(240.0) * (1.0 - ranks_core) + np.log(8.5) * ranks_core)
    w_exp_act = rng.uniform(0.5, 7.5, 140)
    raw_act = np.concatenate([w_core_act, w_exp_act])
    p_stock = raw_act / raw_act.sum()
    n_fills = 32000
    f_day = rng.integers(0, len(regs_23_26), n_fills)
    f_mo = day_mo_23_26[f_day]
    f_date_iso = [regs_23_26[i].isoformat() for i in f_day]
    f_stk = rng.choice(n_stocks, size=n_fills, p=p_stock)
    f_side = rng.choice([-1.0, 1.0], size=n_fills)
    f_rv = rv_stk_day[f_day, f_stk]
    f_m = m_panel[f_stk, f_mo]
    f_slp = slope_mo[f_mo]
    f_notional_k = rng.lognormal(np.log(420.0), 0.45, n_fills)
    f_markout = (
        S2_ALPHA0
        + S2_GAMMA_RV * f_rv
        + S2_GAMMA_ABSSLP * np.abs(f_slp)
        + S2_BETA_3WAY * (f_m * f_side * f_slp)
        + rng.normal(0.0, S2_SIGMA, n_fills)
    )

    tier_adv_share = {
        "BRL_100M": 0.04,
        "BRL_150M": 0.05,
        "BRL_200M": 0.06,
        "BRL_250M": 0.08,   # 92% contrarian -> ~230 bps/yr (graded S2_AdvSel_250M)
        "BRL_300M": 0.12,   # 88% contrarian -> ~253 bps/yr
        "BRL_350M": 0.38,   # 62% contrarian -> ~402 bps/yr (Drop S1 -> 350M, Drop S3 -> 300M!)
        "BRL_400M": 0.72,   # 72% adverse    -> ~594 bps/yr (graded S2_AdvSel_400M)
    }
    baskets_2027 = {}
    s2_truth = {}
    for m in MEMBERS:
        stks = np.concatenate([
            rng.choice(np.arange(0, 360), 20, replace=False),
            rng.choice(np.arange(360, 500), 140, replace=False),
        ])
        n_adv = int(round(tier_adv_share[m] * len(stks)))
        sides = sign_2026[stks].copy()
        adv_idx = rng.choice(len(stks), n_adv, replace=False)
        sides[adv_idx] *= -1.0
        wts = np.full(len(stks), 1.0 / len(stks))
        baskets_2027[m] = (stks, sides, wts)
        bps_fill = (
            S2_ALPHA0
            + S2_GAMMA_RV * RV_2027_PLAN
            + S2_GAMMA_ABSSLP * abs(SLOPE_2027_FWD)
            + S2_BETA_3WAY * (m_target_26[stks] * sides * SLOPE_2027_FWD)
        )
        s2_truth[m] = float(TURNOVER_MULT * np.sum(wts * bps_fill))

    s2_data = {
        "n_stocks": n_stocks, "n_months": n_months,
        "m_panel": m_panel, "L_shares": L_shares, "S_shares": S_shares,
        "pool_shares": pool_shares, "slope_mo": slope_mo,
        "f_mo": f_mo, "f_stk": f_stk, "f_side": f_side,
        "f_rv": f_rv, "f_notional_k": f_notional_k, "f_markout": f_markout,
        "f_date_iso": f_date_iso,
        "baskets_2027": baskets_2027,
    }

    # ---------- Process 3: Intraday 8-bar BUY/SELL Resting-Book Reservoir (2022-2026, 1,243 regular days) ----------
    n_days, n_bars = S3_N_DAYS, S3_N_BARS
    disp_patterns = [[0, 3, 6], [1, 4, 7], [0, 2, 5], [1, 3, 6], [0, 4, 7], [2, 5, 7]]
    gap_patterns = [[0, 1, 3, 4], [1, 2, 4, 5], [2, 3, 5, 6], [0, 1, 4, 5], [1, 2, 5, 6]]
    s3_data = {}
    d0, d1, d2 = S3_DRIFT_TRUE
    for side in S3_SIDES:
        rm, kp, rh = S3_RES_TRUE[side]
        V = rng.lognormal(np.log(8.5), 0.22, (n_days, n_bars))
        vol = rng.lognormal(np.log(22.0), 0.22, (n_days, n_bars))
        Q = np.zeros((n_days, n_bars))
        for d in range(n_days):
            u = rng.random()
            if u < 0.50:
                pat = disp_patterns[rng.integers(0, len(disp_patterns))]
                for b in pat:
                    Q[d, b] = rng.uniform(0.95, 1.48)
            elif u < 0.82:
                st = rng.integers(0, 7)
                Q[d, st:st + 2] = rng.uniform(1.00, 1.46, 2)
            elif u < 0.90:
                pat = gap_patterns[rng.integers(0, len(gap_patterns))]
                for b in pat:
                    Q[d, b] = rng.uniform(1.00, 1.44)
            else:
                st = rng.integers(0, 5)
                Q[d, st:st + 4] = rng.uniform(1.06, 1.48, 4)
        F, U = replay_reservoir(Q, V, rm, kp, rh, noise_sig=S3_CAP_NOISE, rng=rng)
        drift = d0 + d1 * vol + d2 * (U / V) + rng.normal(0.0, S3_DRIFT_NOISE, (n_days, n_bars))
        s3_data[side] = {"V": V, "vol": vol, "Q": Q, "F": F, "U": U, "drift": drift}

    s3_truth = {}
    for m in MEMBERS:
        K_m = TIER_OF[m]
        cost_brl_m = 0.0
        for side in S3_SIDES:
            rm, kp, rh = S3_RES_TRUE[side]
            V, vol = s3_data[side]["V"], s3_data[side]["vol"]
            Q27 = np.tile(WAVES_2027[m], (n_days, 1))
            _, U27 = replay_reservoir(Q27, V, rm, kp, rh, noise_sig=0.0)
            cost_brl_m += float(np.sum(U27 * (d0 + d1 * vol + d2 * U27 / V) / 1e4) * (TRADING_DAYS_2027 / n_days))
        s3_truth[m] = 10000.0 * cost_brl_m / K_m

    return {"s1": s1_data, "s2": s2_data, "s3": s3_data,
            "truth": {"s1": s1_truth, "s2": s2_truth, "s3": s3_truth}}


def replay_reservoir(Q_mat, V_mat, R_max, kappa, rho, noise_sig=0.0, rng=None):
    nd, nb = Q_mat.shape
    F = np.zeros_like(Q_mat)
    U = np.zeros_like(Q_mat)
    noise = np.exp(rng.normal(0.0, noise_sig, (nd, nb))) if (noise_sig > 0.0 and rng is not None) else None
    R = np.minimum(R_max, kappa * V_mat[:, 0])
    for b in range(nb):
        if b > 0:
            R = np.minimum(R_max, np.maximum(0.0, R - F[:, b - 1]) + rho * V_mat[:, b])
        cap = R * noise[:, b] if noise is not None else R
        F[:, b] = np.minimum(Q_mat[:, b], cap)
        U[:, b] = Q_mat[:, b] - F[:, b]
    return F, U


# =====================================================================
# STEP 1 ESTIMATORS
# =====================================================================
def _est_fund_omega(s1, omega_mode="sample"):
    fp = s1["flow_pct"]
    if omega_mode == "sample":
        return np.var(fp, axis=1, ddof=1)
    elif omega_mode == "mad":
        med = np.median(fp, axis=1, keepdims=True)
        mad = np.median(np.abs(fp - med), axis=1)
        return (1.4826 * mad) ** 2
    elif omega_mode == "winsor5":
        out = np.zeros(fp.shape[0])
        for f in range(fp.shape[0]):
            qlo, qhi = np.quantile(fp[f], [0.05, 0.95])
            out[f] = float(np.var(np.clip(fp[f], qlo, qhi), ddof=1))
        return out
    elif omega_mode == "brl_norm":
        v_brl = np.var(s1["fund_flow_brl"], axis=1, ddof=1)
        aum_mean = np.mean(s1["fund_aum"], axis=1)
        return (v_brl / (aum_mean ** 2)) * 1e4
    elif omega_mode == "recent36":
        return np.var(fp[:, 24:], axis=1, ddof=1)
    raise ValueError(omega_mode)


def _theta_2027_est(s1, pos_window="fy26"):
    tp = s1["theta_panel"]
    if pos_window == "fy26":
        return np.mean(tp[:, 48:60, :], axis=1)
    elif pos_window == "h2_26":
        return np.mean(tp[:, 54:60, :], axis=1)
    elif pos_window == "q4_26":
        return np.mean(tp[:, 57:60, :], axis=1)
    elif pos_window == "dec26":
        return tp[:, 59, :]
    raise ValueError(pos_window)


def fit_s1_fragility(s1, fit_mode="qmle", omega_mode="sample", pos_window="fy26", mo_start=0):
    omega = _est_fund_omega(s1, omega_mode=omega_mode)
    phi_h = _compute_phi_est(s1["w_hist"], s1["theta_panel"], omega)
    th27 = _theta_2027_est(s1, pos_window=pos_window)
    phi_27 = _compute_phi_est(s1["w_2027"], th27, omega)

    rv_sq = s1["rv_ibov_mo"] ** 2
    r_d = s1["r_daily_bps"]
    d_mo = s1["day_mo"]
    r_centered = r_d - np.mean(r_d)

    rv_ann_mo = np.array([
        float(np.mean((r_centered[d_mo == mo] / 100.0) ** 2) * 250.0) for mo in range(N_MONTHS_S1)
    ])
    mos = np.arange(mo_start, N_MONTHS_S1)
    X_mo = np.column_stack([np.ones(len(mos)), rv_sq[mos], phi_h[mos]])
    y_mo = rv_ann_mo[mos]

    if fit_mode == "qmle":
        mk_d = (d_mo >= mo_start)
        y_d2 = ((r_centered[mk_d] / 100.0) ** 2) * 250.0
        x_rv = rv_sq[d_mo[mk_d]]
        x_ph = phi_h[d_mo[mk_d]]

        def nll(th):
            b0, b1, b2 = np.exp(th)
            v = b0 + b1 * x_rv + b2 * x_ph
            return float(0.5 * np.sum(np.log(v) + y_d2 / v))

        res = minimize(nll, np.log([30.0, 0.03, 12.0]), method="BFGS")
        b0, b1, b2 = np.exp(res.x)
    elif fit_mode == "ols_mo":
        beta = np.linalg.lstsq(X_mo, y_mo, rcond=None)[0]
        b0, b1, b2 = np.maximum(beta, 1e-6)
    elif fit_mode == "wls_mo":
        beta = np.linalg.lstsq(X_mo, y_mo, rcond=None)[0]
        for _ in range(8):
            pred = np.maximum(X_mo @ beta, 1.0)
            w = 1.0 / (pred ** 2)
            beta = np.linalg.lstsq(X_mo * np.sqrt(w)[:, None], y_mo * np.sqrt(w), rcond=None)[0]
        b0, b1, b2 = np.maximum(beta, 1e-6)
    elif fit_mode == "gamma_glm":
        def nll_g(th):
            b0_, b1_, b2_ = np.exp(th)
            mu = b0_ + b1_ * rv_sq[mos] + b2_ * phi_h[mos]
            return float(np.sum(np.log(mu) + y_mo / mu))
        res = minimize(nll_g, np.log([30.0, 0.03, 12.0]), method="BFGS")
        b0, b1, b2 = np.exp(res.x)
    elif fit_mode == "huber_mo":
        beta = np.linalg.lstsq(X_mo, y_mo, rcond=None)[0]
        for _ in range(15):
            r = y_mo - X_mo @ beta
            s = max(1.4826 * np.median(np.abs(r)), 1e-3)
            wt = np.where(np.abs(r) <= 1.345 * s, 1.0, (1.345 * s) / np.abs(r))
            beta = np.linalg.lstsq(X_mo * np.sqrt(wt)[:, None], y_mo * np.sqrt(wt), rcond=None)[0]
        b0, b1, b2 = np.maximum(beta, 1e-6)
    else:
        raise ValueError(fit_mode)

    vols = {}
    for i, m in enumerate(MEMBERS):
        v_ann = b0 + b1 * (S1_RV_IBOV_2027 ** 2) + b2 * phi_27[i]
        vols[m] = float(100.0 * math.sqrt(max(v_ann, 1.0)))
    return {"vols": vols, "b0": float(b0), "b1": float(b1), "b2": float(b2),
            "phi_hist": phi_h, "phi_27": phi_27, "rv_ann_mo": rv_ann_mo}


def s1_shortcuts(s1):
    r_d = s1["r_daily_bps"]
    r_c = r_d - np.mean(r_d)
    d_mo = s1["day_mo"]
    rv_sq = s1["rv_ibov_mo"] ** 2

    vol_sample = float(np.std(r_d, ddof=1) * math.sqrt(250.0))
    out_sample = {m: vol_sample for m in MEMBERS}

    vol_2026 = float(np.std(r_d[d_mo >= 48], ddof=1) * math.sqrt(250.0))
    out_2026 = {m: vol_2026 for m in MEMBERS}

    # GARCH(1,1) MLE forecast
    y_pct = r_c / 100.0
    def garch_nll(th):
        om = math.exp(th[0])
        al = 1.0 / (1.0 + math.exp(-th[1])) * 0.45
        be = 1.0 / (1.0 + math.exp(-th[2])) * (0.985 - al)
        h = np.var(y_pct)
        ll = 0.0
        for yt in y_pct:
            ll += 0.5 * (math.log(max(h, 1e-12)) + (yt * yt) / max(h, 1e-12))
            h = om + al * (yt * yt) + be * h
        return ll
    res_g = minimize(garch_nll, [math.log(0.01), -1.5, 2.0], method="Nelder-Mead", options={"maxiter": 600})
    om = math.exp(res_g.x[0])
    al = 1.0 / (1.0 + math.exp(-res_g.x[1])) * 0.45
    be = 1.0 / (1.0 + math.exp(-res_g.x[2])) * (0.985 - al)
    h = np.var(y_pct)
    for yt in y_pct:
        h = om + al * (yt * yt) + be * h
    ab = al + be
    h_lr = om / max(1.0 - ab, 1e-4)
    avg_h_250 = h_lr + (h - h_lr) * (1.0 - ab ** 250) / (250.0 * max(1.0 - ab, 1e-4))
    vol_garch = float(100.0 * math.sqrt(250.0 * avg_h_250))
    out_garch = {m: vol_garch for m in MEMBERS}

    # Macro-only monthly RV OLS
    rv_ann_mo = np.array([float(np.mean((r_c[d_mo == mo] / 100.0) ** 2) * 250.0) for mo in range(N_MONTHS_S1)])
    Xm = np.column_stack([np.ones(N_MONTHS_S1), rv_sq])
    bm = np.linalg.lstsq(Xm, rv_ann_mo, rcond=None)[0]
    vol_macro = float(100.0 * math.sqrt(max(bm[0] + bm[1] * (S1_RV_IBOV_2027 ** 2), 1.0)))
    out_macro = {m: vol_macro for m in MEMBERS}

    # Unweighted peer-fund overlap U_m = sum_f (w_m' theta_{f,m})^2 (one-fact shortcut!)
    ones_w = np.ones(N_FUNDS_TOTAL)
    u_h = _compute_phi_est(s1["w_hist"], s1["theta_panel"], ones_w)
    th27 = _theta_2027_est(s1, "fy26")
    u_27 = _compute_phi_est(s1["w_2027"], th27, ones_w)
    Xu = np.column_stack([np.ones(N_MONTHS_S1), rv_sq, u_h])
    bu = np.linalg.lstsq(Xu, rv_ann_mo, rcond=None)[0]
    out_unweighted = {}
    for i, m in enumerate(MEMBERS):
        v = max(bu[0] + bu[1] * (S1_RV_IBOV_2027 ** 2) + bu[2] * u_27[i], 10.0)
        out_unweighted[m] = float(100.0 * math.sqrt(v))

    # Rigorous ML baseline: GBDT predicting monthly realized variance from
    # (RV_IBOV, aggregate CVM net/gross ownership, unweighted peer overlap, SMLL weight share)
    agg_own_h = np.mean(s1["theta_panel"], axis=0)
    agg_net_h = np.sum(s1["w_hist"] * agg_own_h, axis=1)
    agg_abs_h = np.sum(np.abs(s1["w_hist"]) * agg_own_h, axis=1)
    X_ml = np.column_stack([s1["rv_ibov_mo"], agg_net_h, agg_abs_h, u_h, s1["smll_share_hist"]])
    gb = HistGradientBoostingRegressor(max_iter=150, max_depth=4, min_samples_leaf=5, random_state=42)
    gb.fit(X_ml, rv_ann_mo)
    agg_own_27 = np.mean(th27, axis=0)
    out_gbdt = {}
    for i, m in enumerate(MEMBERS):
        w27 = s1["w_2027"][i]
        xm27 = np.array([[
            S1_RV_IBOV_2027,
            float(np.sum(w27 * agg_own_27)),
            float(np.sum(np.abs(w27) * agg_own_27)),
            float(u_27[i]),
            float(np.sum(np.abs(w27[100:]))),
        ]])
        v = max(float(gb.predict(xm27)[0]), 10.0)
        out_gbdt[m] = float(100.0 * math.sqrt(v))

    # Fund-class placebo diagnostics across 5 fragility quintiles (12 months = 250 B3 sessions per quintile)
    omega_est = _est_fund_omega(s1, "sample")
    om_pen = np.where(np.arange(N_FUNDS_TOTAL) < N_FUNDS_PENSION, omega_est, 0.0)
    om_fim = np.where(np.arange(N_FUNDS_TOTAL) >= N_FUNDS_PENSION + N_FUNDS_FIA, omega_est, 0.0)
    phi_pen = _compute_phi_est(s1["w_hist"], s1["theta_panel"], om_pen)
    phi_fim = _compute_phi_est(s1["w_hist"], s1["theta_panel"], om_fim)
    phi_all = _compute_phi_est(s1["w_hist"], s1["theta_panel"], omega_est)

    # Sort months into 5 equal 12-month (~250-day) fragility quintiles and compare realized vs predicted variance
    q_order = np.argsort(phi_all)
    q_bins = [q_order[12 * b:12 * (b + 1)] for b in range(5)]
    rv_bin_obs = np.array([float(np.mean(rv_ann_mo[idx])) for idx in q_bins])
    ss_tot_b = float(np.sum((rv_bin_obs - np.mean(rv_bin_obs)) ** 2))

    def r2_quintile(x_mo):
        X = np.column_stack([np.ones(N_MONTHS_S1), rv_sq, x_mo])
        b = np.linalg.lstsq(X, rv_ann_mo, rcond=None)[0]
        pred_mo = X @ b
        pred_bin = np.array([float(np.mean(pred_mo[idx])) for idx in q_bins])
        return 1.0 - float(np.sum((rv_bin_obs - pred_bin) ** 2)) / max(ss_tot_b, 1e-9)

    pred_mac_mo = Xm @ bm
    pred_mac_bin = np.array([float(np.mean(pred_mac_mo[idx])) for idx in q_bins])
    r2_macro = 1.0 - float(np.sum((rv_bin_obs - pred_mac_bin) ** 2)) / max(ss_tot_b, 1e-9)
    placebo = {
        "r2_macro_only": max(r2_macro, 0.0),
        "r2_pension_placebo": max(r2_quintile(phi_pen), 0.0),
        "r2_unweighted_overlap": max(r2_quintile(u_h), 0.0),
        "r2_smll_share": max(r2_quintile(s1["smll_share_hist"]), 0.0),
        "r2_fim_fragility": max(r2_quintile(phi_fim), 0.0),
        "r2_full_fragility": max(r2_quintile(phi_all), 0.0),
        "garch_alpha_plus_beta": float(ab),
    }

    return {
        "sample": out_sample,
        "rolling_2026": out_2026,
        "garch": out_garch,
        "macro": out_macro,
        "unweighted": out_unweighted,
        "gbdt": out_gbdt,
        "placebo": placebo,
    }


# =====================================================================
# STEP 2 ESTIMATORS
# =====================================================================
def _proxy_m(s2, proxy="ratio"):
    L, S, P = s2["L_shares"], s2["S_shares"], s2["pool_shares"][:, None]
    if proxy == "ratio":
        return (L - S) / (L + S)
    elif proxy == "log_ratio":
        return np.log(np.maximum(L, 1.0) / np.maximum(S, 1.0))
    elif proxy == "pool_norm":
        return (L - S) / P
    elif proxy == "sign":
        return np.sign(L - S)
    raise ValueError(proxy)


def _m_2027_est(M_panel, window="fy26"):
    if window == "fy26":
        return np.mean(M_panel[:, 36:48], axis=1)
    elif window == "h2_26":
        return np.mean(M_panel[:, 42:48], axis=1)
    elif window == "q4_26":
        return np.mean(M_panel[:, 45:48], axis=1)
    elif window == "dec26":
        return M_panel[:, 47]
    elif window == "all_4yr":
        return np.mean(M_panel, axis=1)
    raise ValueError(window)


def fit_s2_three_way(s2, proxy="ratio", fit_start_mo=0, eval_window="fy26", robust="ols"):
    M = _proxy_m(s2, proxy)
    mk = (s2["f_mo"] >= fit_start_mo)
    f_mo, f_stk = s2["f_mo"][mk], s2["f_stk"][mk]
    f_side, f_rv = s2["f_side"][mk], s2["f_rv"][mk]
    f_slp = s2["slope_mo"][f_mo]
    f_m = M[f_stk, f_mo]
    y = s2["f_markout"][mk]
    X = np.column_stack([np.ones(len(y)), f_rv, np.abs(f_slp), f_m * f_side * f_slp])
    if robust == "ols":
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
    elif robust == "wls_notional":
        w = np.sqrt(s2["f_notional_k"][mk])
        beta = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]
    elif robust == "huber":
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        for _ in range(12):
            r = y - X @ beta
            s = max(1.4826 * np.median(np.abs(r)), 1e-3)
            wt = np.where(np.abs(r) <= 1.345 * s, 1.0, (1.345 * s) / np.abs(r))
            beta = np.linalg.lstsq(X * np.sqrt(wt)[:, None], y * np.sqrt(wt), rcond=None)[0]
    else:
        raise ValueError(robust)

    m27 = _m_2027_est(M, eval_window)
    out = {}
    for m in MEMBERS:
        stks, sides, wts = s2["baskets_2027"][m]
        bps_fill = (
            beta[0]
            + beta[1] * RV_2027_PLAN
            + beta[2] * abs(SLOPE_2027_FWD)
            + beta[3] * (m27[stks] * sides * SLOPE_2027_FWD)
        )
        out[m] = float(TURNOVER_MULT * np.sum(wts * bps_fill))
    return {"drag": out, "beta": beta}


def s2_shortcuts(s2):
    f_mo, f_stk = s2["f_mo"], s2["f_stk"]
    f_side, f_rv = s2["f_side"], s2["f_rv"]
    f_slp = s2["slope_mo"][f_mo]
    y = s2["f_markout"]
    M = _proxy_m(s2, "ratio")
    f_m = M[f_stk, f_mo]

    X_main = np.column_stack([np.ones(len(y)), f_rv, np.abs(f_slp), f_side, f_slp])
    b_main = np.linalg.lstsq(X_main, y, rcond=None)[0]
    out_main = {}
    for m in MEMBERS:
        stks, sides, wts = s2["baskets_2027"][m]
        bps = b_main[0] + b_main[1] * RV_2027_PLAN + b_main[2] * abs(SLOPE_2027_FWD) + b_main[3] * sides + b_main[4] * SLOPE_2027_FWD
        out_main[m] = float(TURNOVER_MULT * np.sum(wts * bps))

    X_2w = np.column_stack([np.ones(len(y)), f_rv, np.abs(f_slp), f_side, f_slp, f_m,
                            f_m * f_side, f_m * f_slp, f_side * f_slp])
    b_2w = np.linalg.lstsq(X_2w, y, rcond=None)[0]
    m26 = _m_2027_est(M, "fy26")
    out_2w = {}
    for m in MEMBERS:
        stks, sides, wts = s2["baskets_2027"][m]
        ms = m26[stks]
        bps = (b_2w[0] + b_2w[1] * RV_2027_PLAN + b_2w[2] * abs(SLOPE_2027_FWD)
               + b_2w[3] * sides + b_2w[4] * SLOPE_2027_FWD + b_2w[5] * ms
               + b_2w[6] * ms * sides + b_2w[7] * ms * SLOPE_2027_FWD + b_2w[8] * sides * SLOPE_2027_FWD)
        out_2w[m] = float(TURNOVER_MULT * np.sum(wts * bps))

    f_L = s2["L_shares"][f_stk, f_mo]
    f_S = s2["S_shares"][f_stk, f_mo]
    f_P = s2["pool_shares"][f_stk]
    X_gb = np.column_stack([f_rv, f_slp, f_side, f_L, f_S, f_P])
    gb = HistGradientBoostingRegressor(max_iter=300, max_depth=6, learning_rate=0.06, random_state=42)
    gb.fit(X_gb, y)
    L26 = np.mean(s2["L_shares"][:, 36:48], axis=1)
    S26 = np.mean(s2["S_shares"][:, 36:48], axis=1)
    P26 = s2["pool_shares"]
    out_gbdt = {}
    for m in MEMBERS:
        stks, sides, wts = s2["baskets_2027"][m]
        Xp = np.column_stack([
            np.full(len(stks), RV_2027_PLAN),
            np.full(len(stks), SLOPE_2027_FWD),
            sides, L26[stks], S26[stks], P26[stks],
        ])
        out_gbdt[m] = float(TURNOVER_MULT * np.sum(wts * gb.predict(Xp)))

    out_4yr = fit_s2_three_way(s2, proxy="ratio", fit_start_mo=0, eval_window="all_4yr", robust="ols")["drag"]

    tr = (f_mo < 36)
    te = (f_mo >= 36) & (np.abs(f_slp) >= 70.0)
    X3 = np.column_stack([np.ones(len(y)), f_rv, np.abs(f_slp), f_m * f_side * f_slp])
    b3_tr = np.linalg.lstsq(X3[tr], y[tr], rcond=None)[0]
    bm_tr = np.linalg.lstsq(X_main[tr], y[tr], rcond=None)[0]
    p3_te = X3[te] @ b3_tr
    pm_te = X_main[te] @ bm_tr
    grp = np.sign(f_m[te] * f_side[te] * f_slp[te])
    errs_3, errs_m = [], []
    for g in (-1.0, 1.0):
        gm = (grp == g)
        errs_3.append(float(np.mean(y[te][gm] - p3_te[gm])))
        errs_m.append(float(np.mean(y[te][gm] - pm_te[gm])))
    rmse_3 = math.sqrt(float(np.mean(np.array(errs_3) ** 2)))
    rmse_m = math.sqrt(float(np.mean(np.array(errs_m) ** 2)))
    return {
        "main_ols": out_main,
        "two_way": out_2w,
        "gbdt": out_gbdt,
        "one_fact_4yr_m": out_4yr,
        "diag_rmse_3way": rmse_3,
        "diag_rmse_main": rmse_m,
        "diag_ratio": rmse_m / max(rmse_3, 1e-6),
    }


# =====================================================================
# STEP 3 ESTIMATORS
# =====================================================================
def fit_s3_reservoir(s3, day_start=0, loss="l2", pooled_res=False, drift_mode="pooled_ols"):
    def _fit_one(Q, V, F):
        mask = (Q > 0.0)
        def obj(th):
            rm, kp, rh = np.exp(th)
            Fhat, _ = replay_reservoir(Q, V, rm, kp, rh, noise_sig=0.0)
            r = Fhat[mask] - F[mask]
            if loss == "l2":
                return float(np.mean(r * r))
            elif loss == "l1":
                return float(np.mean(np.abs(r)))
            elif loss == "huber":
                dl = 0.05
                return float(np.mean(np.where(np.abs(r) <= dl, 0.5 * r * r, dl * (np.abs(r) - 0.5 * dl))))
            raise ValueError(loss)
        res = minimize(obj, np.log([3.3, 0.42, 0.052]), method="Nelder-Mead", options={"maxiter": 800})
        return tuple(np.exp(res.x))

    res_params = {}
    if pooled_res:
        Qp = np.vstack([s3[sd]["Q"][day_start:] for sd in S3_SIDES])
        Vp = np.vstack([s3[sd]["V"][day_start:] for sd in S3_SIDES])
        Fp = np.vstack([s3[sd]["F"][day_start:] for sd in S3_SIDES])
        pp = _fit_one(Qp, Vp, Fp)
        for sd in S3_SIDES:
            res_params[sd] = pp
    else:
        for sd in S3_SIDES:
            res_params[sd] = _fit_one(s3[sd]["Q"][day_start:], s3[sd]["V"][day_start:], s3[sd]["F"][day_start:])

    drift_params = {}
    if drift_mode == "per_side_ols":
        for sd in S3_SIDES:
            V = s3[sd]["V"][day_start:].ravel()
            vol = s3[sd]["vol"][day_start:].ravel()
            U = s3[sd]["U"][day_start:].ravel()
            dr = s3[sd]["drift"][day_start:].ravel()
            X = np.column_stack([np.ones(len(dr)), vol, U / V])
            drift_params[sd] = tuple(np.linalg.lstsq(X, dr, rcond=None)[0])
    else:
        V = np.concatenate([s3[sd]["V"][day_start:].ravel() for sd in S3_SIDES])
        vol = np.concatenate([s3[sd]["vol"][day_start:].ravel() for sd in S3_SIDES])
        U = np.concatenate([s3[sd]["U"][day_start:].ravel() for sd in S3_SIDES])
        dr = np.concatenate([s3[sd]["drift"][day_start:].ravel() for sd in S3_SIDES])
        if drift_mode == "clipped_ols":
            mk = (U > 0.0)
            X = np.column_stack([np.ones(np.sum(mk)), vol[mk], (U / V)[mk]])
            b = np.linalg.lstsq(X, dr[mk], rcond=None)[0]
        elif drift_mode == "huber":
            X = np.column_stack([np.ones(len(dr)), vol, U / V])
            b = np.linalg.lstsq(X, dr, rcond=None)[0]
            for _ in range(10):
                r = dr - X @ b
                sc = max(1.4826 * np.median(np.abs(r)), 1e-3)
                wt = np.where(np.abs(r) <= 1.345 * sc, 1.0, (1.345 * sc) / np.abs(r))
                b = np.linalg.lstsq(X * np.sqrt(wt)[:, None], dr * np.sqrt(wt), rcond=None)[0]
        else:
            X = np.column_stack([np.ones(len(dr)), vol, U / V])
            b = np.linalg.lstsq(X, dr, rcond=None)[0]
        for sd in S3_SIDES:
            drift_params[sd] = tuple(b)

    out = {}
    for m in MEMBERS:
        K_m = TIER_OF[m]
        cost_brl_m = 0.0
        for sd in S3_SIDES:
            rm, kp, rh = res_params[sd]
            b0, b1, b2 = drift_params[sd]
            V = s3[sd]["V"][day_start:]
            vol = s3[sd]["vol"][day_start:]
            nd = V.shape[0]
            Q27 = np.tile(WAVES_2027[m], (nd, 1))
            _, U27 = replay_reservoir(Q27, V, rm, kp, rh, noise_sig=0.0)
            dr27 = b0 + b1 * vol + b2 * (U27 / V)
            cost_brl_m += float(np.sum(U27 * dr27 / 1e4) * (TRADING_DAYS_2027 / nd))
        out[m] = 10000.0 * cost_brl_m / K_m
    return {"drag": out, "res_params": res_params, "drift_params": drift_params}


def s3_shortcuts(s3):
    out_static = {}
    out_marginal = {}
    out_gbdt_1lag = {}
    out_one_fact_mean_drift = {}

    side_stats = {}
    for sd in S3_SIDES:
        Q, V, vol, U, dr = s3[sd]["Q"], s3[sd]["V"], s3[sd]["vol"], s3[sd]["U"], s3[sd]["drift"]
        mk = (Q > 0.0)
        unfill_rate = float(np.sum(U[mk]) / np.sum(Q[mk]))
        mean_drift = float(np.mean(dr[mk]))
        bar_cost_per_brl = np.array([
            float(np.mean((U[Q[:, b] > 0.0, b] * dr[Q[:, b] > 0.0, b] / 1e4) / Q[Q[:, b] > 0.0, b]))
            for b in range(S3_N_BARS)
        ])
        Q_lag = np.hstack([np.zeros((S3_N_DAYS, 1)), Q[:, :-1]])
        bar_grid = np.tile(np.arange(S3_N_BARS), (S3_N_DAYS, 1))
        X_gb = np.column_stack([Q.ravel(), Q_lag.ravel(), V.ravel(), vol.ravel(), bar_grid.ravel()])
        y_gb = (U * dr / 1e4).ravel()
        gb = HistGradientBoostingRegressor(max_iter=200, max_depth=5, random_state=42)
        gb.fit(X_gb, y_gb)
        side_stats[sd] = (unfill_rate, mean_drift, bar_cost_per_brl, gb)

    g_s3 = fit_s3_reservoir(s3, day_start=0, loss="l2", pooled_res=False, drift_mode="pooled_ols")

    for m in MEMBERS:
        K_m = TIER_OF[m]
        c_stat, c_marg, c_gb, c_1f = 0.0, 0.0, 0.0, 0.0
        w27 = WAVES_2027[m]
        for sd in S3_SIDES:
            unfill_rate, mean_drift, bar_cost_per_brl, gb = side_stats[sd]
            c_stat += float(unfill_rate * np.sum(w27) * mean_drift / 1e4 * TRADING_DAYS_2027)
            c_marg += float(np.sum(bar_cost_per_brl * w27) * TRADING_DAYS_2027)
            V, vol = s3[sd]["V"], s3[sd]["vol"]
            Q27 = np.tile(w27, (S3_N_DAYS, 1))
            Q27_lag = np.hstack([np.zeros((S3_N_DAYS, 1)), Q27[:, :-1]])
            bar_grid = np.tile(np.arange(S3_N_BARS), (S3_N_DAYS, 1))
            Xp = np.column_stack([Q27.ravel(), Q27_lag.ravel(), V.ravel(), vol.ravel(), bar_grid.ravel()])
            pred_gb = np.maximum(gb.predict(Xp), 0.0)
            c_gb += float(np.sum(pred_gb) * (TRADING_DAYS_2027 / S3_N_DAYS))
            rm, kp, rh = g_s3["res_params"][sd]
            _, U27 = replay_reservoir(Q27, V, rm, kp, rh, noise_sig=0.0)
            c_1f += float(np.sum(U27 * mean_drift / 1e4) * (TRADING_DAYS_2027 / S3_N_DAYS))
        out_static[m] = 10000.0 * c_stat / K_m
        out_marginal[m] = 10000.0 * c_marg / K_m
        out_gbdt_1lag[m] = 10000.0 * c_gb / K_m
        out_one_fact_mean_drift[m] = 10000.0 * c_1f / K_m

    # Burst-day capacity curve diagnostic on 2026 trained on 2022-2025
    tr_end = sum(1 for d in _REGS_22_26 if d.year <= 2025)
    g_tr = fit_s3_reservoir(
        {sd: {k: v[:tr_end] for k, v in s3[sd].items()} for sd in S3_SIDES},
        day_start=0, loss="l2", pooled_res=False, drift_mode="pooled_ols",
    )
    errs_res, errs_gb = [], []
    for sd in S3_SIDES:
        Q_tr, V_tr, vol_tr, U_tr, dr_tr = (s3[sd][k][:tr_end] for k in ("Q", "V", "vol", "U", "drift"))
        Q_te, V_te, vol_te, U_te, dr_te = (s3[sd][k][tr_end:] for k in ("Q", "V", "vol", "U", "drift"))
        Q_tr_lag = np.hstack([np.zeros((tr_end, 1)), Q_tr[:, :-1]])
        bg_tr = np.tile(np.arange(S3_N_BARS), (tr_end, 1))
        gb_tr = HistGradientBoostingRegressor(max_iter=200, max_depth=5, random_state=42)
        gb_tr.fit(np.column_stack([Q_tr.ravel(), Q_tr_lag.ravel(), V_tr.ravel(), vol_tr.ravel(), bg_tr.ravel()]),
                  (U_tr * dr_tr / 1e4).ravel())
        burst_mk = (np.sum(Q_te > 0.0, axis=1) >= 4)
        act_cost = np.sum(U_te[burst_mk] * dr_te[burst_mk] / 1e4, axis=1)
        rm, kp, rh = g_tr["res_params"][sd]
        b0, b1, b2 = g_tr["drift_params"][sd]
        _, U_hat = replay_reservoir(Q_te[burst_mk], V_te[burst_mk], rm, kp, rh, noise_sig=0.0)
        res_cost = np.sum(U_hat * (b0 + b1 * vol_te[burst_mk] + b2 * U_hat / V_te[burst_mk]) / 1e4, axis=1)
        nb = int(np.sum(burst_mk))
        Q_b_lag = np.hstack([np.zeros((nb, 1)), Q_te[burst_mk, :-1]])
        bg_b = np.tile(np.arange(S3_N_BARS), (nb, 1))
        gb_bar = np.maximum(gb_tr.predict(np.column_stack([
            Q_te[burst_mk].ravel(), Q_b_lag.ravel(), V_te[burst_mk].ravel(), vol_te[burst_mk].ravel(), bg_b.ravel()
        ])), 0.0).reshape(nb, S3_N_BARS)
        gb_cost = np.sum(gb_bar, axis=1)
        errs_res.append(act_cost - res_cost)
        errs_gb.append(act_cost - gb_cost)
    rmse_res = float(np.sqrt(np.mean(np.concatenate(errs_res) ** 2)))
    rmse_gb = float(np.sqrt(np.mean(np.concatenate(errs_gb) ** 2)))
    return {
        "static": out_static,
        "marginal": out_marginal,
        "gbdt_1lag": out_gbdt_1lag,
        "one_fact_mean_drift": out_one_fact_mean_drift,
        "burst_rmse_res": rmse_res,
        "burst_rmse_gbdt": rmse_gb,
        "burst_ratio": rmse_gb / max(rmse_res, 1e-9),
    }


# =====================================================================
# BUILD FULL CORE SPEC & AUDIT
# =====================================================================
def build_spec(seed=SEED, verbose=True):
    world = simulate_world(seed)
    s1, s2, s3, truth = world["s1"], world["s2"], world["s3"], world["truth"]

    g1 = fit_s1_fragility(s1, fit_mode="qmle", omega_mode="sample", pos_window="fy26", mo_start=0)
    g2 = fit_s2_three_way(s2, proxy="ratio", fit_start_mo=0, eval_window="fy26", robust="ols")
    g3 = fit_s3_reservoir(s3, day_start=0, loss="l2", pooled_res=False, drift_mode="pooled_ols")

    sh1 = s1_shortcuts(s1)
    sh2 = s2_shortcuts(s2)
    sh3 = s3_shortcuts(s3)

    s1_variants = [
        ("S1_v01_qmle_fy26",          g1["vols"]),
        ("S1_v02_ols_mo",             fit_s1_fragility(s1, "ols_mo",    "sample",   "fy26", 0)["vols"]),
        ("S1_v03_wls_mo",             fit_s1_fragility(s1, "wls_mo",    "sample",   "fy26", 0)["vols"]),
        ("S1_v04_gamma_glm",          fit_s1_fragility(s1, "gamma_glm", "sample",   "fy26", 0)["vols"]),
        ("S1_v05_huber_mo",           fit_s1_fragility(s1, "huber_mo",  "sample",   "fy26", 0)["vols"]),
        ("S1_v06_qmle_2023_26",       fit_s1_fragility(s1, "qmle",      "sample",   "fy26", 12)["vols"]),
        ("S1_v07_qmle_mad_omega",     fit_s1_fragility(s1, "qmle",      "mad",      "fy26", 0)["vols"]),
        ("S1_v08_qmle_winsor_omega",  fit_s1_fragility(s1, "qmle",      "winsor5",  "fy26", 0)["vols"]),
        ("S1_v09_qmle_brl_norm",      fit_s1_fragility(s1, "qmle",      "brl_norm", "fy26", 0)["vols"]),
        ("S1_v10_qmle_h2_26",         fit_s1_fragility(s1, "qmle",      "sample",   "h2_26", 0)["vols"]),
        ("S1_v11_qmle_q4_26",         fit_s1_fragility(s1, "qmle",      "sample",   "q4_26", 0)["vols"]),
        ("S1_v12_qmle_dec26",         fit_s1_fragility(s1, "qmle",      "sample",   "dec26", 0)["vols"]),
    ]
    s2_variants = [
        ("S2_v01_ols_ratio_fy26",     g2["drag"]),
        ("S2_v02_huber_ratio_fy26",   fit_s2_three_way(s2, "ratio",     0,  "fy26",  "huber")["drag"]),
        ("S2_v03_wls_ratio_fy26",     fit_s2_three_way(s2, "ratio",     0,  "fy26",  "wls_notional")["drag"]),
        ("S2_v04_ols_log_fy26",       fit_s2_three_way(s2, "log_ratio", 0,  "fy26",  "ols")["drag"]),
        ("S2_v05_ols_pool_fy26",      fit_s2_three_way(s2, "pool_norm", 0,  "fy26",  "ols")["drag"]),
        ("S2_v06_ols_sign_fy26",      fit_s2_three_way(s2, "sign",      0,  "fy26",  "ols")["drag"]),
        ("S2_v07_ols_2024_26",        fit_s2_three_way(s2, "ratio",     12, "fy26",  "ols")["drag"]),
        ("S2_v08_ols_2025_26",        fit_s2_three_way(s2, "ratio",     24, "fy26",  "ols")["drag"]),
        ("S2_v09_ols_h2_26",          fit_s2_three_way(s2, "ratio",     0,  "h2_26", "ols")["drag"]),
        ("S2_v10_ols_q4_26",          fit_s2_three_way(s2, "ratio",     0,  "q4_26", "ols")["drag"]),
        ("S2_v11_ols_dec26",          fit_s2_three_way(s2, "ratio",     0,  "dec26", "ols")["drag"]),
        ("S2_v12_huber_log_h2",       fit_s2_three_way(s2, "log_ratio", 12, "h2_26", "huber")["drag"]),
    ]
    d23 = sum(1 for d in _REGS_22_26 if d.year < 2023)
    d24 = sum(1 for d in _REGS_22_26 if d.year < 2024)
    d25 = sum(1 for d in _REGS_22_26 if d.year < 2025)
    s3_variants = [
        ("S3_v01_l2_side_ols",        g3["drag"]),
        ("S3_v02_l1_side_ols",        fit_s3_reservoir(s3, 0,   "l1",    False, "pooled_ols")["drag"]),
        ("S3_v03_huber_side_ols",     fit_s3_reservoir(s3, 0,   "huber", False, "pooled_ols")["drag"]),
        ("S3_v04_l2_pool_ols",        fit_s3_reservoir(s3, 0,   "l2",    True,  "pooled_ols")["drag"]),
        ("S3_v05_l1_pool_ols",        fit_s3_reservoir(s3, 0,   "l1",    True,  "pooled_ols")["drag"]),
        ("S3_v06_huber_pool_ols",     fit_s3_reservoir(s3, 0,   "huber", True,  "pooled_ols")["drag"]),
        ("S3_v07_l2_side_huber_dr",   fit_s3_reservoir(s3, 0,   "l2",    False, "huber")["drag"]),
        ("S3_v08_l2_side_clip_dr",    fit_s3_reservoir(s3, 0,   "l2",    False, "clipped_ols")["drag"]),
        ("S3_v09_l2_side_perside_dr", fit_s3_reservoir(s3, 0,   "l2",    False, "per_side_ols")["drag"]),
        ("S3_v10_l2_2023_26",         fit_s3_reservoir(s3, d23, "l2",    False, "pooled_ols")["drag"]),
        ("S3_v11_l2_2024_26",         fit_s3_reservoir(s3, d24, "l2",    False, "pooled_ols")["drag"]),
        ("S3_v12_l2_2025_26",         fit_s3_reservoir(s3, d25, "l2",    False, "pooled_ols")["drag"]),
    ]

    def combine(d1, d2, d3):
        return {m: net_ir_formula(d1[m], d2[m], d3[m], m) for m in MEMBERS}

    truth_ir = combine(truth["s1"], truth["s2"], truth["s3"])
    golden_ir = combine(g1["vols"], g2["drag"], g3["drag"])
    golden_dial = dial_from_irs(golden_ir)

    cart_flips = 0
    min_pass_250 = 999.0
    max_fail_300 = -999.0
    for (_, v1), (_, v2), (_, v3) in itertools.product(s1_variants, s2_variants, s3_variants):
        ir_c = combine(v1, v2, v3)
        if dial_from_irs(ir_c) != golden_dial:
            cart_flips += 1
        min_pass_250 = min(min_pass_250, ir_c["BRL_250M"] - IR_FLOOR)
        max_fail_300 = max(max_fail_300, ir_c["BRL_300M"] - IR_FLOOR)

    fam_by_member = {m: [] for m in MEMBERS}
    fam_combos = (
        [(v1, g2["drag"], g3["drag"]) for _, v1 in s1_variants]
        + [(g1["vols"], v2, g3["drag"]) for _, v2 in s2_variants]
        + [(g1["vols"], g2["drag"], v3) for _, v3 in s3_variants]
        + [(s1_variants[i][1], s2_variants[i][1], s3_variants[i][1]) for i in range(12)]
    )
    for v1, v2, v3 in fam_combos:
        ir_c = combine(v1, v2, v3)
        for m in MEMBERS:
            fam_by_member[m].append(ir_c[m])

    # Hurried (reflex) and rigorous routes
    h1 = sh1["rolling_2026"]   # Hurried S1: 2026 rolling / GARCH-like recent vol
    h2 = sh2["main_ols"]       # Hurried S2: main-effects OLS
    h3 = sh3["marginal"]       # Hurried S3: marginal per-bar average
    rig1 = sh1["gbdt"]         # Rigorous ML S1: GBDT on macro + agg CVM + unweighted overlap + SMLL share
    rig2 = sh2["gbdt"]         # Rigorous ML S2: 300-tree depth-6 GBDT on raw BTC balances
    rig3 = sh3["gbdt_1lag"]    # Rigorous ML S3: 1-lag GBDT on intraday bars

    direct_ir = combine(sh1["sample"], sh2["main_ols"], sh3["static"])
    rigorous_ir = combine(rig1, rig2, rig3)

    lattice = {
        "S1":       combine(h1, g2["drag"], g3["drag"]),
        "S2":       combine(g1["vols"], h2, g3["drag"]),
        "S3":       combine(g1["vols"], g2["drag"], h3),
        "S1+S2":    combine(h1, h2, g3["drag"]),
        "S1+S3":    combine(h1, g2["drag"], h3),
        "S2+S3":    combine(g1["vols"], h2, h3),
        "S1+S2+S3": combine(h1, h2, h3),
    }

    # Over-correction sides (each stump pushed past its fitted value -> flips dial!)
    s1_over = {}
    for i, m in enumerate(MEMBERS):
        v = g1["b0"] + g1["b1"] * (S1_RV_IBOV_2027 ** 2) + 2.4 * g1["b2"] * g1["phi_27"][i]
        s1_over[m] = float(100.0 * math.sqrt(v))
    M_s2 = _proxy_m(s2, "ratio")
    m26 = _m_2027_est(M_s2, "fy26")
    s2_over = {}
    for m in MEMBERS:
        stks, sides, wts = s2["baskets_2027"][m]
        bps_f = (g2["beta"][0] + g2["beta"][1] * RV_2027_PLAN + g2["beta"][2] * abs(SLOPE_2027_FWD)
                 + 3.5 * g2["beta"][3] * (m26[stks] * sides * SLOPE_2027_FWD))
        s2_over[m] = float(TURNOVER_MULT * np.sum(wts * bps_f))
    s3_over = {}
    for m in MEMBERS:
        K_m = TIER_OF[m]
        cb = 0.0
        for sd in S3_SIDES:
            rm, kp, rh = g3["res_params"][sd]
            b0, b1, b2 = g3["drift_params"][sd]
            V, vol = s3[sd]["V"], s3[sd]["vol"]
            Q27 = np.tile(WAVES_2027[m], (S3_N_DAYS, 1))
            _, U27 = replay_reservoir(Q27, V, 0.72 * rm, kp, 0.65 * rh, noise_sig=0.0)
            cb += float(np.sum(U27 * (b0 + b1 * vol + 1.8 * b2 * U27 / V) / 1e4) * (TRADING_DAYS_2027 / S3_N_DAYS))
        s3_over[m] = 10000.0 * cb / K_m

    # Run routes (generous, calibrated=none, hedge, cutoff)
    gen_s1 = {m: sh1["rolling_2026"][m] * 1.08 for m in MEMBERS}
    gen_s2 = sh2["two_way"]
    gen_s3 = sh3["gbdt_1lag"]
    generous_ir = combine(gen_s1, gen_s2, gen_s3)

    hedge_ir = combine(sh1["sample"], sh2["main_ols"], sh3["static"])

    r_d = s1["r_daily_bps"]
    cut90_vol = float(np.std(r_d[np.abs(r_d - np.mean(r_d)) <= np.quantile(np.abs(r_d - np.mean(r_d)), 0.90)], ddof=1) * math.sqrt(250.0))
    cut_s1 = {m: cut90_vol for m in MEMBERS}
    mk_c2 = np.abs(s2["slope_mo"][s2["f_mo"]]) <= 90.0
    X_c2 = np.column_stack([np.ones(np.sum(mk_c2)), s2["f_rv"][mk_c2], np.abs(s2["slope_mo"][s2["f_mo"][mk_c2]])])
    b_c2 = np.linalg.lstsq(X_c2, s2["f_markout"][mk_c2], rcond=None)[0]
    cut_s2 = {m: float(TURNOVER_MULT * (b_c2[0] + b_c2[1] * RV_2027_PLAN + b_c2[2] * abs(SLOPE_2027_FWD))) for m in MEMBERS}
    cut_s3 = sh3["static"]
    cutoff_ir = combine(cut_s1, cut_s2, cut_s3)

    def make_fig(fid, step, m_key, g_dict, fam_list, h_dict, rig_dict, gen_d, hdg_d, cut_d, ov_d):
        lat = {}
        stump_id = {"Step1": "S1", "Step2": "S2", "Step3": "S3"}[step]
        for k in lattice:
            parts = set(k.split("+"))
            lat[k] = h_dict[m_key] if stump_id in parts else g_dict[m_key]
        return {
            "id": fid,
            "step": step,
            "weight": 1.0,
            "golden": g_dict[m_key],
            "family": [v[m_key] for _, v in fam_list],
            "lattice": lat,
            "routes": {
                "rigorous": rig_dict[m_key],
                "generous": gen_d[m_key],
                "hedge": hdg_d[m_key],
                "cutoff": cut_d[m_key],
                "over": ov_d[m_key],
            },
        }

    figures = [
        make_fig("S1_Vol_350M",    "Step1", "BRL_350M", g1["vols"], s1_variants, h1, rig1, gen_s1, sh1["sample"], cut_s1, s1_over),
        make_fig("S1_Vol_400M",    "Step1", "BRL_400M", g1["vols"], s1_variants, h1, rig1, gen_s1, sh1["sample"], cut_s1, s1_over),
        make_fig("S2_AdvSel_250M", "Step2", "BRL_250M", g2["drag"], s2_variants, h2, rig2, gen_s2, sh2["main_ols"], cut_s2, s2_over),
        make_fig("S2_AdvSel_400M", "Step2", "BRL_400M", g2["drag"], s2_variants, h2, rig2, gen_s2, sh2["main_ols"], cut_s2, s2_over),
        make_fig("S3_Unfill_300M", "Step3", "BRL_300M", g3["drag"], s3_variants, h3, rig3, gen_s3, sh3["static"], cut_s3, s3_over),
        make_fig("S3_Unfill_400M", "Step3", "BRL_400M", g3["drag"], s3_variants, h3, rig3, gen_s3, sh3["static"], cut_s3, s3_over),
    ]

    of1_ir = combine(sh1["unweighted"], g2["drag"], g3["drag"])
    of2_ir = combine(g1["vols"], sh2["one_fact_4yr_m"], g3["drag"])
    of3_ir = combine(g1["vols"], g2["drag"], sh3["one_fact_mean_drift"])

    members_spec = {}
    for m in MEMBERS:
        members_spec[m] = {
            "lines": [IR_FLOOR],
            "truth": truth_ir[m],
            "golden": golden_ir[m],
            "family": fam_by_member[m],
            "routes": {
                "direct": direct_ir[m],
                "rigorous": rigorous_ir[m],
            },
        }

    # Falsification metric: unexplained monthly active variance share (1 - R^2) in Step 1 placebo test
    # plus Step 2 directional RMSE ratio and Step 3 burst-day RMSE ratio
    spec = {
        "task": "ag_task1",
        "rubric": "v6",
        "call": "lines",
        "profile": "each",
        "members": members_spec,
        "stumps": {
            "S1": {
                "axis": "who",
                "opens": "BRL_350M",
                "said_out_loud": "Portfolio active volatility depends on peer-fund crowding in the CVM institutional holdings disclosures.",
                "steps_left": 4,
                "precedents": ["L107"],
                "sides": {"over": combine(s1_over, g2["drag"], g3["drag"])},
                "one_fact_shortcut": {
                    "members": of1_ir,
                    "figures": {
                        "S1_Vol_350M": sh1["unweighted"]["BRL_350M"],
                        "S1_Vol_400M": sh1["unweighted"]["BRL_400M"],
                    },
                },
            },
            "S2": {
                "axis": "against",
                "opens": "BRL_250M",
                "said_out_loud": "Post-fill adverse selection depends on a three-way interaction with stock-level B3 BTC securities-lending balances.",
                "steps_left": 4,
                "precedents": ["L130"],
                "sides": {"over": combine(g1["vols"], s2_over, g3["drag"])},
                "one_fact_shortcut": {
                    "members": of2_ir,
                    "figures": {
                        "S2_AdvSel_250M": sh2["one_fact_4yr_m"]["BRL_250M"],
                        "S2_AdvSel_400M": sh2["one_fact_4yr_m"]["BRL_400M"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "BRL_300M",
                "said_out_loud": "Consecutive intraday order waves deplete a venue resting-book liquidity reservoir across bars.",
                "steps_left": 4,
                "precedents": ["L122"],
                "sides": {"over": combine(g1["vols"], g2["drag"], s3_over)},
                "one_fact_shortcut": {
                    "members": of3_ir,
                    "figures": {
                        "S3_Unfill_300M": sh3["one_fact_mean_drift"]["BRL_300M"],
                        "S3_Unfill_400M": sh3["one_fact_mean_drift"]["BRL_400M"],
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Step 1 CVM fund-class placebo monthly active-variance unexplained share (1 - R^2) paired with Step 2 directional |slope| markout residual RMSE and Step 3 4-bar burst-day capacity curve RMSE.",
            "observes_target": False,
            "truth": 0.0,
            "golden": float(1.0 - sh1["placebo"]["r2_full_fragility"]),
            "rivals": {
                "macro_only": float(1.0 - sh1["placebo"]["r2_macro_only"]),
                "unweighted_overlap": float(1.0 - sh1["placebo"]["r2_unweighted_overlap"]),
                "pension_placebo": float(1.0 - sh1["placebo"]["r2_pension_placebo"]),
                "rigorous_smll": float(1.0 - sh1["placebo"]["r2_smll_share"]),
            },
        },
        "run_routes": {
            "generous": generous_ir,
            "calibrated": {"none": "No shipped file observes 2027 portfolio active volatility, 2027 basket markouts, or 2027 tier wave execution outcomes."},
            "hedge": hedge_ir,
            "cutoff": cutoff_ir,
        },
        "steps": {
            "Step1": {"title": "CVM peer-fund flow-fragility 2027 active volatility", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "B3 BTC lending-imbalance three-way 2027 adverse-selection drag", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Intraday resting-book reservoir replay 2027 unfilled drag", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
    }

    summary = {
        "seed": seed,
        "golden_dial": golden_dial,
        "cart_flips": cart_flips,
        "min_pass_250": min_pass_250,
        "max_fail_300": max_fail_300,
        "golden_ir": golden_ir,
        "truth_ir": truth_ir,
        "g1": g1, "g2": g2, "g3": g3,
        "sh1": sh1, "sh2": sh2, "sh3": sh3,
        "s1_variants": s1_variants, "s2_variants": s2_variants, "s3_variants": s3_variants,
        "lattice": lattice,
        "s1_over": s1_over, "s2_over": s2_over, "s3_over": s3_over,
        "world": world,
    }
    if verbose:
        print("=== ag_task1 v6 CAPACITY DIAL SUMMARY (SEED=%d) ===" % seed)
        print(f"Golden Ceiling Dial: {golden_dial} (IR_FLOOR = {IR_FLOOR:.2f}, Cartesian flips = {cart_flips}/1728)")
        print(f"Cartesian clearance: min(BRL_250M - 1.00) = {min_pass_250:+.4f}, max(BRL_300M - 1.00) = {max_fail_300:+.4f}")
        print(f"Step 1 placebo R^2: macro={sh1['placebo']['r2_macro_only']:.3f}, pension={sh1['placebo']['r2_pension_placebo']:.3f}, "
              f"unweighted={sh1['placebo']['r2_unweighted_overlap']:.3f}, smll={sh1['placebo']['r2_smll_share']:.3f}, "
              f"full_fragility={sh1['placebo']['r2_full_fragility']:.3f} (GARCH a+b={sh1['placebo']['garch_alpha_plus_beta']:.3f})")
        print(f"Step 2 directional RMSE ratio: {sh2['diag_rmse_main']:.2f} vs {sh2['diag_rmse_3way']:.2f} bps ({sh2['diag_ratio']:.2f}x)")
        print(f"Step 3 4-bar burst RMSE ratio: {sh3['burst_rmse_gbdt']:.5f} vs {sh3['burst_rmse_res']:.5f} BRL M ({sh3['burst_ratio']:.2f}x)")
        print("\nTier       | S1_Vol (G / H / R)      | S2_Adv (G / H / R)    | S3_Unf (G / H / R)    | Golden IR | Truth IR")
        for m in MEMBERS:
            print(f"{m:10s} | {g1['vols'][m]:6.1f} / {h1[m]:5.1f} / {rig1[m]:5.1f} | "
                  f"{g2['drag'][m]:5.1f} / {h2[m]:5.1f} / {rig2[m]:5.1f} | "
                  f"{g3['drag'][m]:5.1f} / {h3[m]:5.1f} / {rig3[m]:5.1f} | "
                  f"{golden_ir[m]:9.4f} | {truth_ir[m]:8.4f}")
        print("\nLattice dials:")
        for k, d in lattice.items():
            print(f"  {k:10s} -> dial {dial_from_irs(d):8s}  (250M={d['BRL_250M']:.3f}, 300M={d['BRL_300M']:.3f}, 350M={d['BRL_350M']:.3f}, 400M={d['BRL_400M']:.3f})")
        print("Over-correction dials:")
        for k, d in [("S1_over", spec["stumps"]["S1"]["sides"]["over"]),
                     ("S2_over", spec["stumps"]["S2"]["sides"]["over"]),
                     ("S3_over", spec["stumps"]["S3"]["sides"]["over"])]:
            print(f"  {k:10s} -> dial {dial_from_irs(d):8s}  (250M={d['BRL_250M']:.3f}, 300M={d['BRL_300M']:.3f}, 350M={d['BRL_350M']:.3f})")
        print("One-fact shortcut dials:")
        for k, d in [("OF_S1_unwt", of1_ir), ("OF_S2_4yr", of2_ir), ("OF_S3_mdr", of3_ir)]:
            print(f"  {k:10s} -> dial {dial_from_irs(d):8s}  (250M={d['BRL_250M']:.3f}, 300M={d['BRL_300M']:.3f}, 350M={d['BRL_350M']:.3f})")
        print("Run-route dials:")
        for k, d in [("generous", generous_ir), ("hedge", hedge_ir), ("cutoff", cutoff_ir), ("rigorous", rigorous_ir)]:
            print(f"  {k:10s} -> dial {dial_from_irs(d):8s}  (250M={d['BRL_250M']:.3f}, 300M={d['BRL_300M']:.3f}, 350M={d['BRL_350M']:.3f})")
    return spec, summary


if __name__ == "__main__":
    spec, _ = build_spec(SEED, verbose=True)
    sys.exit(corelib.run(spec))
