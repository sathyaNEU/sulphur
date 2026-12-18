#!/usr/bin/env python3
"""dr_task1/generator/core.py: Clean-sheet quantitative-finance core proof for the
Limmat Education & Heritage Foundation FY2027 Systematic Equity Mandate Capacity Sizing decision.

Unified operational system (single coupled institutional universe, 2022-2026, pure Python stdlib):
  - Exact real SIX Swiss Exchange trading calendar across 60 months (Jan 2022 - Dec 2026,
    excluding Swiss public holidays plus Dec 24 & Dec 31; period close Wed 2026-12-30)
  - 238 listed Swiss & DACH equities across 8 sectors with organic IPO listings, acquisition
    delistings, 18 stock splits, daily active-only renormalized cap weights, GARCH(1,1)
    market volatility clustering, and Student-t factor returns
  - 4 endowment equity sleeves sharing prime-broker omnibus master account PB_MASTER_CH04:
      ALPINE_SYS (true 130/30 active-extension pilot with disjoint ~130% long & ~30% short
      whole-share books and organically fluctuating short gross exposure, closing at CHF 84.0M),
      HELVETIA_CORE, DACH_QUALITY, and RHEIN_INCOME (long-only sleeves compounding with daily
      equity benchmark returns plus actual donor-gift/grant-payout cashflows)
  - Coupled Eurex 3m/6m/12m listed option surfaces (index + constituent strips) on 5-point
    listed strike grids with realistic 2022-2026 SNB/SARON CHF risk-free rate paths and
    asymmetric Driessen-Maenhout-Vilkov VRP
  - Three genuinely independent hard steps of three distinct analytical kinds:
      R1 (reconciliation_or_entity_linkage): standalone gross active return via chronological
         post-release omnibus fill-slice replay + daily integer-share T+2/CA-rebuilt short-boxing
      R2 (attribution_or_causal_analysis): causal scale-up execution & cross-impact drag identified
         via overlapping-window exogenous Legacy-sleeve cash-flow peer orders, projected via
         pure concave per-tier blueprint participation (zero inside-vs-outside wave ambiguity)
      R3 (model_or_estimator_choice): forward FY2027 physical cross-sectional dispersion & 95%
         active-return uncertainty half-width via asymmetric Q->P index vs constituent MFIV

Ends on sys.exit(corelib.run(spec)).
"""
import calendar
import datetime as dt
import itertools
import json
import math
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

HURDLE_BPS = 200.0
PILOT_AUM_M = 84.0
TIERS_M = {"CHF_140M": 140.0, "CHF_235M": 235.0, "CHF_285M": 285.0, "CHF_340M": 340.0}
Z_95_ONE_SIDED = 1.6448536269514722
TRACK_YEARS = 5.0
INTERNAL_BOX_RATE_BPS = 15.0
RISK_FREE_CHF_DEC26 = 0.0115
LEGACY_SHARES = (0.4397, 0.3121, 0.2482)
DELTA_GRID = [round(0.48 + 0.01 * j, 2) for j in range(17)]  # 0.48, 0.49, ..., 0.64

# Real SIX Swiss Exchange public holidays 2022-2026 (including Dec 24 & Dec 31 exchange closures)
SIX_HOLIDAYS = {
    # 2022
    (2022, 1, 1), (2022, 1, 2), (2022, 4, 15), (2022, 4, 18), (2022, 5, 1),
    (2022, 5, 26), (2022, 6, 6), (2022, 8, 1), (2022, 12, 24), (2022, 12, 25),
    (2022, 12, 26), (2022, 12, 31),
    # 2023
    (2023, 1, 1), (2023, 1, 2), (2023, 4, 7), (2023, 4, 10), (2023, 5, 1),
    (2023, 5, 18), (2023, 5, 29), (2023, 8, 1), (2023, 12, 24), (2023, 12, 25),
    (2023, 12, 26), (2023, 12, 31),
    # 2024
    (2024, 1, 1), (2024, 1, 2), (2024, 3, 29), (2024, 4, 1), (2024, 5, 1),
    (2024, 5, 9), (2024, 5, 20), (2024, 8, 1), (2024, 12, 24), (2024, 12, 25),
    (2024, 12, 26), (2024, 12, 31),
    # 2025
    (2025, 1, 1), (2025, 1, 2), (2025, 4, 18), (2025, 4, 21), (2025, 5, 1),
    (2025, 5, 29), (2025, 6, 9), (2025, 8, 1), (2025, 12, 24), (2025, 12, 25),
    (2025, 12, 26), (2025, 12, 31),
    # 2026
    (2026, 1, 1), (2026, 1, 2), (2026, 4, 3), (2026, 4, 6), (2026, 5, 1),
    (2026, 5, 14), (2026, 5, 25), (2026, 8, 1), (2026, 12, 24), (2026, 12, 25),
    (2026, 12, 26), (2026, 12, 31),
}

# Realistic monthly SNB / SARON continuous CHF risk-free rate curve (Jan 2022 - Dec 2026)
SNB_BASE_RF_60 = [
    # 2022: -0.70% early -> hikes Jun/Sep/Dec
    -0.0070, -0.0070, -0.0068, -0.0065, -0.0060, -0.0025, -0.0022, -0.0018, 0.0048, 0.0052, 0.0055, 0.0098,
    # 2023: peak 1.75%
    0.0102, 0.0105, 0.0148, 0.0150, 0.0152, 0.0172, 0.0175, 0.0175, 0.0175, 0.0174, 0.0172, 0.0170,
    # 2024: easing cycle Mar/Jun/Sep/Dec
    0.0168, 0.0164, 0.0148, 0.0146, 0.0145, 0.0124, 0.0122, 0.0120, 0.0098, 0.0096, 0.0094, 0.0052,
    # 2025: low 0.50% -> normalization 0.75%
    0.0050, 0.0050, 0.0048, 0.0050, 0.0052, 0.0072, 0.0074, 0.0075, 0.0076, 0.0078, 0.0080, 0.0082,
    # 2026: gradual firming -> 1.15% Dec 2026
    0.0084, 0.0086, 0.0090, 0.0096, 0.0100, 0.0102, 0.0104, 0.0106, 0.0110, 0.0112, 0.0114, 0.0115,
]


def build_swiss_trading_calendar():
    """Return exact real SIX Swiss Exchange trading dates (2022-01..2026-12) and monthly counts."""
    dates = []
    month_days = []
    for yr in range(2022, 2027):
        for mo in range(1, 13):
            nd = calendar.monthrange(yr, mo)[1]
            m_dates = []
            for dy in range(1, nd + 1):
                d_obj = dt.date(yr, mo, dy)
                if d_obj.weekday() < 5 and (yr, mo, dy) not in SIX_HOLIDAYS:
                    m_dates.append(d_obj)
            dates.extend(m_dates)
            month_days.append(len(m_dates))
    return dates, month_days


def _clip(x, lo, hi):
    return lo if x < lo else (hi if x > hi else x)


def _norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _bs_price(forward, strike, t_yr, vol, is_call, disc):
    s_rt = max(vol * math.sqrt(t_yr), 1e-8)
    d1 = (math.log(forward / strike) + 0.5 * s_rt * s_rt) / s_rt
    d2 = d1 - s_rt
    if is_call:
        return disc * (forward * _norm_cdf(d1) - strike * _norm_cdf(d2))
    return disc * (strike * _norm_cdf(-d2) - forward * _norm_cdf(-d1))


def _student_t(rng, df):
    g = rng.gauss(0.0, 1.0)
    chi2 = rng.gammavariate(0.5 * df, 2.0)
    return g / math.sqrt(max(chi2 / df, 1e-12))


def _percentile(vals, q_pct):
    sv = sorted(vals)
    if not sv:
        return 0.0
    pos = (q_pct / 100.0) * (len(sv) - 1)
    lo = int(math.floor(pos))
    hi = min(len(sv) - 1, lo + 1)
    frac = pos - lo
    return sv[lo] * (1.0 - frac) + sv[hi] * frac


def _weighted_choice(rng, items, probs):
    u = rng.random()
    acc = 0.0
    for it, p in zip(items, probs):
        acc += p
        if u <= acc:
            return it
    return items[-1]


def _solve_linear(A, b):
    """Gaussian elimination with partial pivoting for small dense systems."""
    p = len(b)
    M = [list(A[i]) + [b[i]] for i in range(p)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-14:
            M[piv][col] = 1e-14
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, p + 1):
            M[col][j] /= diag
        for r in range(p):
            if r == col:
                continue
            fac = M[r][col]
            if fac != 0.0:
                for j in range(col, p + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][p] for i in range(p)]


def _ols_cols(cols, y, weights=None, mask=None):
    """Exact OLS / WLS normal equations on column lists cols = [col0, col1, ...]."""
    p = len(cols)
    n = len(y)
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for idx in range(n):
        if mask is not None and not mask[idx]:
            continue
        w = 1.0 if weights is None else weights[idx]
        yi = y[idx]
        row = [cols[c][idx] for c in range(p)]
        for i in range(p):
            wri = w * row[i]
            Xty[i] += wri * yi
            for j in range(i, p):
                XtX[i][j] += wri * row[j]
    for i in range(p):
        for j in range(i):
            XtX[i][j] = XtX[j][i]
        XtX[i][i] += 1e-12
    beta = _solve_linear(XtX, Xty)
    sse = 0.0
    for idx in range(n):
        if mask is not None and not mask[idx]:
            continue
        w = 1.0 if weights is None else weights[idx]
        pred = 0.0
        for c in range(p):
            pred += beta[c] * cols[c][idx]
        err = y[idx] - pred
        sse += w * err * err
    return beta, sse


def _compute_mfiv_from_chain(strikes, otm_prices, forward, t_yr, disc, rule="cboe"):
    """Discrete Breeden-Litzenberger / CBOE VIX model-free implied variance.

    Supported quadrature rules:
      - "cboe": CBOE midpoint-dK rule (full endpoint step K[1]-K[0], K[-1]-K[-2])
      - "pure_trapz": textbook trapezoidal integration (half endpoint step, matching np.trapezoid)
      - "simpson": composite Simpson 1/3 rule on uniformly spaced strikes
      - "trimmed_cboe": CBOE midpoint-dK on interior strikes [1:-1]
      - "trimmed_trapz": pure trapezoidal on interior strikes [1:-1]
    """
    k = list(strikes)
    q = list(otm_prices)
    n = len(k)
    if rule in ("trimmed_cboe", "trimmed_trapz") and n >= 5:
        k = k[1:-1]
        q = q[1:-1]
        n = len(k)
    if rule == "simpson" and n % 2 == 1:
        step = (k[-1] - k[0]) / float(n - 1)
        integ = 0.0
        for i in range(n):
            w = 1.0 if (i == 0 or i == n - 1) else (4.0 if i % 2 == 1 else 2.0)
            integ += w * (q[i] / (k[i] * k[i]))
        integ *= step / 3.0
    elif rule in ("pure_trapz", "trimmed_trapz"):
        integ = 0.0
        for i in range(n - 1):
            y0 = q[i] / (k[i] * k[i])
            y1 = q[i + 1] / (k[i + 1] * k[i + 1])
            integ += 0.5 * (y0 + y1) * (k[i + 1] - k[i])
    else:
        integ = 0.0
        for i in range(n):
            if i == 0:
                dk = k[1] - k[0]
            elif i == n - 1:
                dk = k[-1] - k[-2]
            else:
                dk = 0.5 * (k[i + 1] - k[i - 1])
            integ += (dk / (k[i] * k[i])) * q[i]
    k0 = k[0]
    for kv in k:
        if kv <= forward + 1e-12:
            k0 = kv
    var_q = (2.0 / t_yr) * (integ / disc) - (1.0 / t_yr) * ((forward / k0 - 1.0) ** 2)
    return max(var_q, 1e-6)


def _signed_pow(x, d):
    if x == 0.0:
        return 0.0
    return (1.0 if x > 0.0 else -1.0) * (abs(x) ** d)


def build_limmat_trading_universe(seed=20261218, return_full=False):
    """Build ONE coupled institutional Swiss/DACH quantitative equity operational universe
    (2022-2026, exact SIX calendar, 238 stocks, 4 sleeves, Eurex option surfaces).

    Every record obeys exact integer-share double-entry conservation, exact NAV compounding,
    active-only index weighting, fill-slice conservation, variance identity, and forward-markout
    coupling. Identical RNG sequence for return_full=False and return_full=True.
    """
    rng = random.Random(seed)

    dates, base_month_days = build_swiss_trading_calendar()
    n_months = len(base_month_days)  # 60
    n_days = len(dates)              # 1,252 real SIX Swiss Exchange trading days
    month_of_day = []
    day_in_month = []
    month_end_days = []
    d_cursor = 0
    for m, mdays in enumerate(base_month_days):
        for dm in range(1, mdays + 1):
            month_of_day.append(m)
            day_in_month.append(dm)
            if dm == mdays:
                month_end_days.append(d_cursor)
            d_cursor += 1

    # 238 listed Swiss & DACH equities across 8 sectors
    n_stocks = 238
    n_sectors = 8
    sector_probs = [0.19, 0.16, 0.14, 0.12, 0.11, 0.11, 0.09, 0.08]
    sector_of = [_weighted_choice(rng, list(range(n_sectors)), sector_probs) for _ in range(n_stocks)]

    mcap_m = [_clip(math.exp(rng.gauss(7.45, 0.88)), 320.0, 18400.0) for _ in range(n_stocks)]
    adv_m = [_clip(mcap_m[i] * math.exp(rng.gauss(-5.55, 0.36)), 1.4, 92.0) for i in range(n_stocks)]
    half_spread_bps = [
        _clip(22.5 * (adv_m[i] ** -0.42) * math.exp(rng.gauss(0.0, 0.18)), 3.2, 29.0)
        for i in range(n_stocks)
    ]

    # Organic corporate lifecycle: 14 IPOs, 11 acquisition delistings
    all_idx = list(range(n_stocks))
    rng.shuffle(all_idx)
    ipo_set = set(all_idx[:14])
    delist_set = set(all_idx[14:25])
    entry_day = [rng.randint(85, 880) if i in ipo_set else 0 for i in range(n_stocks)]
    exit_day = [rng.randint(340, 1170) if i in delist_set else n_days for i in range(n_stocks)]

    # 18 stock splits strictly on continuously listed equities (exact integer split ratios)
    eligible_split = [i for i in range(n_stocks) if entry_day[i] == 0 and exit_day[i] == n_days]
    rng.shuffle(eligible_split)
    split_ratios = [2, 2, 2, 3, 2, 4, 2, 3, 5, 2, 2, 3, 2, 4, 2, 2, 3, 2]
    split_info = {}  # stock_idx -> (ex_day, int_ratio)
    for k_sp, i in enumerate(eligible_split[:18]):
        split_info[i] = (rng.randint(145, 1080), split_ratios[k_sp])

    # Daily active-only renormalized cap weights (sum == 1.000000 every trading day!)
    active_mask = [[(entry_day[i] <= d < exit_day[i]) for i in range(n_stocks)] for d in range(n_days)]
    idx_weights_day = []
    for d in range(n_days):
        tot_mc_d = sum(mcap_m[i] for i in range(n_stocks) if active_mask[d][i])
        idx_weights_day.append([(mcap_m[i] / tot_mc_d) if active_mask[d][i] else 0.0 for i in range(n_stocks)])

    # Opening split-adjusted prices (at 2021-12-30/31) for exact whole-share construction
    p0_adj = [round(math.exp(rng.uniform(math.log(24.0), math.log(540.0))), 2) for _ in range(n_stocks)]

    beta_mkt = [_clip(rng.gauss(0.98, 0.18), 0.55, 1.55) for _ in range(n_stocks)]
    stock_vol_factor = [_clip(math.exp(rng.gauss(0.0, 0.20)), 0.65, 1.55) for _ in range(n_stocks)]
    w_ref = idx_weights_day[0]
    norm_svf = math.sqrt(sum(w_ref[i] * (stock_vol_factor[i] ** 2) for i in range(n_stocks) if w_ref[i] > 0))
    stock_vol_factor = [v / norm_svf for v in stock_vol_factor]

    # Monthly physical index variance & cross-sectional dispersion state process (60 months)
    idx_vol_m = [0.168]
    disp_vol_m = [0.158]
    for m in range(1, n_months):
        iv = _clip(0.151 + 0.72 * (idx_vol_m[-1] - 0.151) + rng.gauss(0.0, 0.017), 0.105, 0.245)
        dv = _clip(0.164 + 0.70 * (disp_vol_m[-1] - 0.164) + rng.gauss(0.0, 0.021), 0.115, 0.255)
        idx_vol_m.append(iv)
        disp_vol_m.append(dv)

    # Forward FY2027 physical volatility outlook priced on Dec 2026 Eurex 12m option surface
    fwd2027_idx_vol_p = 0.1525 + rng.gauss(0.0, 0.0020)
    fwd2027_disp_vol_p = 0.3120 + rng.gauss(0.0, 0.0026)
    fwd2027_stk_vol_p = math.sqrt(fwd2027_idx_vol_p ** 2 + fwd2027_disp_vol_p ** 2)

    # Simulate coupled daily stock, sector, & index returns with GARCH(1,1) volatility clustering
    df_t = 7.0
    t_scale = math.sqrt((df_t - 2.0) / df_t)
    sec_share = 0.42
    rt_sec = math.sqrt(sec_share)
    rt_id = math.sqrt(1.0 - sec_share)
    mkt_drift_day = 0.058 / 252.0  # ~5.8%/yr realistic Swiss/DACH equity market drift

    rv_idx_m = [0.0] * n_months
    rv_stk_m = [0.0] * n_months
    rv_disp_m = [0.0] * n_months
    stock_ann_vol_m = [math.sqrt(idx_vol_m[m] ** 2 + disp_vol_m[m] ** 2) for m in range(n_months)]

    daily_rs = []
    daily_r_idx = []
    daily_rsec = []
    h_garch = (idx_vol_m[0] ** 2) / 252.0
    last_rm_centered = 0.0
    d_idx_cur = 0

    for m, mdays in enumerate(base_month_days):
        target_var_d = (idx_vol_m[m] ** 2) / 252.0
        d_sd = disp_vol_m[m] / math.sqrt(252.0)
        sum_ridx2 = 0.0
        sum_rstk2 = 0.0
        sum_disp2 = 0.0
        for _ in range(mdays):
            # GARCH(1,1) conditional market variance anchored to monthly regime target
            h_garch = _clip(
                0.08 * target_var_d + 0.21 * (last_rm_centered ** 2) + 0.71 * h_garch,
                0.22 * target_var_d,
                4.2 * target_var_d,
            )
            rm_c = _student_t(rng, df_t) * t_scale * math.sqrt(h_garch)
            last_rm_centered = rm_c
            rm = mkt_drift_day + rm_c
            rsec = [_student_t(rng, df_t) * t_scale * d_sd * rt_sec for _ in range(n_sectors)]
            rs = [0.0] * n_stocks
            r_idx_d = 0.0
            w_d = idx_weights_day[d_idx_cur]
            act_d = active_mask[d_idx_cur]
            for i in range(n_stocks):
                eps_i = _student_t(rng, df_t) * t_scale * d_sd * rt_id
                if act_d[i]:
                    val = beta_mkt[i] * rm + rsec[sector_of[i]] + eps_i
                    rs[i] = val
                    r_idx_d += w_d[i] * val
            daily_rs.append(rs)
            daily_r_idx.append(r_idx_d)
            daily_rsec.append(rsec)
            sum_ridx2 += r_idx_d * r_idx_d
            day_stk2 = 0.0
            day_disp2 = 0.0
            for i in range(n_stocks):
                if act_d[i]:
                    w = w_d[i]
                    day_stk2 += w * rs[i] * rs[i]
                    dfi = rs[i] - r_idx_d
                    day_disp2 += w * dfi * dfi
            sum_rstk2 += day_stk2
            sum_disp2 += day_disp2
            d_idx_cur += 1
        rv_idx_m[m] = (sum_ridx2 / mdays) * 252.0
        rv_stk_m[m] = (sum_rstk2 / mdays) * 252.0
        rv_disp_m[m] = (sum_disp2 / mdays) * 252.0

    # Exact unadjusted daily close prices & index level path (1,142.80 opening on 2021-12-30)
    unadj_px_open = [0.0] * n_stocks
    unadj_px = [[0.0] * n_stocks for _ in range(n_days)]
    for i in range(n_stocks):
        sp = split_info.get(i)
        ratio_pre = float(sp[1]) if sp else 1.0
        ex_d = sp[0] if sp else n_days + 10
        cur_adj = p0_adj[i]
        unadj_px_open[i] = round(cur_adj * ratio_pre, 2)
        for d in range(n_days):
            if active_mask[d][i]:
                cur_adj = cur_adj * (1.0 + daily_rs[d][i])
                unadj_px[d][i] = round(cur_adj * (ratio_pre if d < ex_d else 1.0), 2)
            elif d < entry_day[i]:
                unadj_px[d][i] = 0.0
            else:
                unadj_px[d][i] = 0.0

    idx_lvl = [0.0] * n_days
    cur_idx = 1142.80
    for d in range(n_days):
        cur_idx = cur_idx * (1.0 + daily_r_idx[d])
        idx_lvl[d] = cur_idx

    # ------------------------------------------------------------------
    # COUPLED EUREX OPTION SURFACE (60 months x 3 maturities x 15 listed 5-pt strikes)
    # ------------------------------------------------------------------
    theta_idx_true = 1.72
    theta_stk_true = 1.07
    maturities = [0.25, 0.50, 1.00]

    e_p_idx_var = [[0.0] * 3 for _ in range(n_months)]
    e_p_stk_var = [[0.0] * 3 for _ in range(n_months)]
    for m in range(n_months):
        for j, T in enumerate(maturities):
            hm = int(round(12 * T))
            if m + hm < n_months:
                fi = sum(rv_idx_m[m + 1: m + 1 + hm]) / hm
                fs = sum(rv_stk_m[m + 1: m + 1 + hm]) / hm
                e_p_idx_var[m][j] = max(0.008, fi * math.exp(rng.gauss(0.0, 0.032)))
                e_p_stk_var[m][j] = max(0.020, fs * math.exp(rng.gauss(0.0, 0.028)))
            else:
                blend = min(1.0, max(0.0, (m - (n_months - 12)) / 11.0))
                w_fwd = 1.0 if (m == n_months - 1 and j == 2) else blend * (0.45 + 0.55 * T)
                bi = idx_vol_m[m] ** 2
                bs = idx_vol_m[m] ** 2 + disp_vol_m[m] ** 2
                e_p_idx_var[m][j] = (1.0 - w_fwd) * bi + w_fwd * (fwd2027_idx_vol_p ** 2)
                e_p_stk_var[m][j] = (1.0 - w_fwd) * bs + w_fwd * (fwd2027_stk_vol_p ** 2)

    idx_mfiv_q = [[0.0] * 3 for _ in range(n_months)]
    stk_mfiv_q = [[0.0] * 3 for _ in range(n_months)]
    idx_atm_iv_q = [[0.0] * 3 for _ in range(n_months)]
    stk_atm_iv_q = [[0.0] * 3 for _ in range(n_months)]
    all_idx_chains = [[None] * 3 for _ in range(n_months)]
    all_stk_chains = [[None] * 3 for _ in range(n_months)]

    for m in range(n_months):
        md_idx = month_end_days[m]
        spot_m = idx_lvl[md_idx]
        base_rf = SNB_BASE_RF_60[m]
        for j, T in enumerate(maturities):
            # Realistic SNB/SARON rate with small tenor slope; Dec 2026 12m pinned at 1.15%
            if m == n_months - 1 and j == 2:
                rf_mj = RISK_FREE_CHF_DEC26
            else:
                rf_mj = round(base_rf + (j - 1) * 0.0003 + rng.gauss(0.0, 0.0002), 4)
            disc = math.exp(-rf_mj * T)
            fwd_m = round(spot_m * math.exp((rf_mj - 0.022) * T), 2)
            # Listed Eurex 5-point strike grid (uniform spacing, rounded center != fwd_m!)
            tick_step = max(25.0, round((fwd_m * 0.60 / 14.0) / 5.0) * 5.0)
            k_center = round(fwd_m / 5.0) * 5.0
            if abs(k_center - fwd_m) < 0.35:
                k_center -= 5.0
            strikes_m = [k_center + (idx_k - 7) * tick_step for idx_k in range(15)]

            vi_t = theta_idx_true * e_p_idx_var[m][j] * math.exp(rng.gauss(0.0, 0.020))
            vs_t = theta_stk_true * e_p_stk_var[m][j] * math.exp(rng.gauss(0.0, 0.017))
            for v_target, skew_s, wing_c, atm_r, out_m, out_a, store_all in (
                (vi_t, -0.34, 0.52, 0.885, idx_mfiv_q, idx_atm_iv_q, all_idx_chains),
                (vs_t, -0.15, 0.24, 0.945, stk_mfiv_q, stk_atm_iv_q, all_stk_chains),
            ):
                sig_b = math.sqrt(v_target) * atm_r
                iv_k = [
                    _clip(sig_b * (1.0 + skew_s * math.log(kv / fwd_m) + wing_c * (math.log(kv / fwd_m) ** 2)), 0.05, 0.95)
                    for kv in strikes_m
                ]
                otm = [_bs_price(fwd_m, strikes_m[k], T, iv_k[k], strikes_m[k] > fwd_m, disc) for k in range(15)]
                raw_v = _compute_mfiv_from_chain(strikes_m, otm, fwd_m, T, disc, rule="cboe")
                adj = math.sqrt(v_target / max(raw_v, 1e-6))
                iv_k = [_clip(v * adj, 0.05, 0.98) for v in iv_k]
                otm = [
                    max(_bs_price(fwd_m, strikes_m[k], T, iv_k[k], strikes_m[k] > fwd_m, disc)
                        * math.exp(rng.gauss(0.0, 0.0025)), 1e-4)
                    for k in range(15)
                ]
                out_m[m][j] = _compute_mfiv_from_chain(strikes_m, otm, fwd_m, T, disc, rule="cboe")
                out_a[m][j] = iv_k[7]
                store_all[m][j] = (strikes_m, otm, fwd_m, T, rf_mj, disc, iv_k)

    idx_chains_dec26 = {j: all_idx_chains[-1][j] for j in range(3)}
    stk_chains_dec26 = {j: all_stk_chains[-1][j] for j in range(3)}

    # ------------------------------------------------------------------
    # ALPINE_SYS ACTIVE PORTFOLIO + 3 LEGACY SLEEVES (STEP 1 & STEP 2)
    # ------------------------------------------------------------------
    psi0_true = 0.0012
    psi1_true = 0.1415
    true_active_vol_m = [psi0_true + psi1_true * math.sqrt(rv_disp_m[m]) for m in range(n_months)]

    true_standalone_alpha_target = 674.0
    alpine_standalone_daily_bps = []
    for d in range(n_days):
        av_d = true_active_vol_m[month_of_day[d]] / math.sqrt(252.0)
        alpine_standalone_daily_bps.append((true_standalone_alpha_target / 252.0) + rng.gauss(0.0, av_d) * 10000.0)
    raw_mean_ann = statistics.mean(alpine_standalone_daily_bps) * 252.0
    shift_bps = ((true_standalone_alpha_target + rng.gauss(0.0, 5.5)) - raw_mean_ann) / 252.0
    alpine_standalone_daily_bps = [x + shift_bps for x in alpine_standalone_daily_bps]
    true_alpha_standalone_bps = statistics.mean(alpine_standalone_daily_bps) * 252.0

    # First-pass provisional compounded Alpine NAV (to size orders & shorts before exact 1-step NAV closure)
    prov_nav = [0.0] * n_days
    cum_p = 1.0
    for d in range(n_days):
        r_tot_p = daily_r_idx[d] + (alpine_standalone_daily_bps[d] + 114.0 / 252.0) / 10000.0
        cum_p *= (1.0 + r_tot_p)
        prov_nav[d] = cum_p
    scale_p0 = PILOT_AUM_M / prov_nav[-1]
    prov_nav = [v * scale_p0 for v in prov_nav]

    # --- Derive ALPINE_SYS directional sector alpha signal directly from realized 5-day forward sector
    # returns in daily_rsec (market_daily_bars!) so 5-day post-trade markouts reproduce verbatim! ---
    fwd5_sec_raw = [[0.0] * n_sectors for _ in range(n_days)]
    flat_f5 = []
    for d in range(n_days):
        hi_d = min(n_days, d + 6)
        for g in range(n_sectors):
            val = sum(daily_rsec[tau][g] for tau in range(d + 1, hi_d))
            fwd5_sec_raw[d][g] = val
            if d + 5 < n_days:
                flat_f5.append(val)
    mu_f5 = statistics.mean(flat_f5)
    sd_f5 = max(statistics.stdev(flat_f5), 1e-8)

    rho_sig = 0.44
    rt_rem = math.sqrt(1.0 - rho_sig * rho_sig)
    z_sec_alpha = [
        [rho_sig * ((fwd5_sec_raw[d][g] - mu_f5) / sd_f5) + rt_rem * rng.gauss(0.0, 1.0) for g in range(n_sectors)]
        for d in range(n_days)
    ]
    is_dir_day = [[rng.random() < 0.35 for _ in range(n_sectors)] for _ in range(n_days)]
    phi_alp_mat = [
        [(0.068 * z_sec_alpha[d][g] + rng.gauss(0.0, 0.020)) if is_dir_day[d][g]
         else (0.028 * z_sec_alpha[d][g] - 0.030 * rng.gauss(0.0, 0.028))
         for g in range(n_sectors)]
        for d in range(n_days)
    ]

    # EXOGENOUS Legacy-Sleeve cash-flow peer orders (donor gifts / grant payout redemptions)
    # Sized on the same participation scale as FY2027 peer waves (~0.05..0.35) so concave projection has zero extreme extrapolation!
    phi_leg_ov_mat = [[0.0] * n_sectors for _ in range(n_days)]
    phi_leg_po_mat = [[0.0] * n_sectors for _ in range(n_days)]
    for d in range(n_days):
        if rng.random() < 0.28:
            cf_sz = rng.gauss(0.0, 0.145)
            is_ov = rng.random() < 0.56
            for g in range(n_sectors):
                val = cf_sz * rng.uniform(0.65, 1.35)
                if is_ov:
                    phi_leg_ov_mat[d][g] = val
                else:
                    phi_leg_po_mat[d][g] = val

    # Monthly evolving sector benchmark ADV (average active single-stock ADV in sector x mild cycle)
    sector_stocks = [[] for _ in range(n_sectors)]
    for i in range(n_stocks):
        sector_stocks[sector_of[i]].append(i)
    base_sec_adv_chf = [statistics.mean(adv_m[i] for i in sector_stocks[g]) * 1e6 for g in range(n_sectors)]
    sector_bench_adv_m = [[0.0] * n_sectors for _ in range(n_months)]
    for m in range(n_months):
        for g in range(n_sectors):
            # Mild organic monthly liquidity evolution (+-12%)
            cyc = 1.0 + 0.0012 * (m - 30) + rng.gauss(0.0, 0.032)
            sector_bench_adv_m[m][g] = round(base_sec_adv_chf[g] * _clip(cyc, 0.84, 1.18), 2)

    # Realistic market-coupled Legacy sleeve NAV paths (daily equity benchmark + small idio TE + real cashflows!)
    leg_sleeve_nav = [[0.0] * n_days for _ in range(3)]
    cur_lnav = [245.0, 175.0, 138.0]  # opening 2021-12-30 NAVs (~558M total -> grows with market to ~720M)
    for d in range(n_days):
        mo = month_of_day[d]
        day_cf_chf_m = sum(
            (phi_leg_ov_mat[d][g] + phi_leg_po_mat[d][g]) * (sector_bench_adv_m[mo][g] / 1e6)
            for g in range(n_sectors)
        )
        for s_idx in range(3):
            r_s = daily_r_idx[d] + rng.gauss(0.0, 0.021 / math.sqrt(252.0))
            cur_lnav[s_idx] = max(80.0, cur_lnav[s_idx] * (1.0 + r_s) + day_cf_chf_m * LEGACY_SHARES[s_idx])
            leg_sleeve_nav[s_idx][d] = cur_lnav[s_idx]
    leg_nav_tot_day = [leg_sleeve_nav[0][d] + leg_sleeve_nav[1][d] + leg_sleeve_nav[2][d] for d in range(n_days)]

    # --- STEP 1A: Co-Traded Omnibus Block Execution Replay (Same-Ticker, Same-Side) ---
    n_alpine_orders = 24860
    ord_day = sorted(rng.randint(0, n_days - 1) for _ in range(n_alpine_orders))
    ord_stock = []
    for d in ord_day:
        s = rng.randint(0, n_stocks - 1)
        while not active_mask[d][s]:
            s = rng.randint(0, n_stocks - 1)
        ord_stock.append(s)

    ord_side = []
    for k in range(n_alpine_orders):
        d = ord_day[k]
        g = sector_of[ord_stock[k]]
        if is_dir_day[d][g]:
            sig_dir = 1 if z_sec_alpha[d][g] >= 0.0 else -1
            ord_side.append(sig_dir if rng.random() < 0.88 else -sig_dir)
        else:
            ord_side.append(1 if rng.random() < 0.52 else -1)

    # Order notionals expressed as fraction of daily pilot NAV (scaled by exact final pilot_nav_day below!)
    ord_nav_frac = [
        _clip(math.exp(rng.gauss(-2.20, 0.58)), 0.022, 1.35) / 71.5
        for _ in range(n_alpine_orders)
    ]

    co_idx = []
    solo_idx = []
    for k in range(n_alpine_orders):
        if rng.random() < 0.38:
            co_idx.append(k)
        else:
            solo_idx.append(k)

    # Chronological 6-slice intraday fill matrix on co-traded omnibus blocks (NAV-fraction invariant!)
    n_slices = 6
    co_days = []
    alp_target_frac = []
    leg_target_frac = []
    alp_filled_frac = []
    leg_filled_frac = []
    release_slice = []
    slice_px_bps = []
    slice_tot_frac = []
    slice_alp_frac = []
    slice_leg_frac = []
    omnibus_avg_px_bps = []
    alpine_true_px_bps = []
    alp_arrival_bps = []
    fill_subsidy_day_bps = [0.0] * n_days

    for k in co_idx:
        d = ord_day[k]
        co_days.append(d)
        rel = _weighted_choice(rng, [2, 3, 4], [0.42, 0.38, 0.20])
        release_slice.append(rel)
        atarg_f = ord_nav_frac[k]
        ltarg_f = atarg_f * rng.uniform(2.0, 4.4)
        afill_f = atarg_f * rng.uniform(0.84, 1.00)
        lfill_f = ltarg_f * rng.uniform(0.90, 1.00)
        alp_target_frac.append(atarg_f)
        leg_target_frac.append(ltarg_f)
        alp_filled_frac.append(afill_f)
        leg_filled_frac.append(lfill_f)

        pre_d = rng.gammavariate(4.5, 6.2)
        post_u = rng.gammavariate(4.0, 6.9)
        spx = []
        for s in range(n_slices):
            f_pre = min(1.0, (s + 0.5) / float(rel))
            aft = max(0.0, (s - rel + 1.0) / float(n_slices - rel)) if s >= rel else 0.0
            spx.append(pre_d * f_pre + post_u * (aft ** 0.85) + rng.gauss(0.0, 4.0))
        slice_px_bps.append(spx)
        alp_arrival_bps.append(pre_d + rng.gauss(0.0, 2.4))

        # Sequential remaining-open pro-rata allocation across slices 0..5 (exact conservation!)
        rem_l = lfill_f
        rem_a = afill_f
        st_row, sa_row, sl_row = [], [], []
        tot_val = 0.0
        tot_q = 0.0
        alp_val = 0.0
        for s in range(n_slices):
            act_a = (s >= rel)
            ql = rem_l if s == n_slices - 1 else min(rem_l, (rem_l / float(n_slices - s)) * rng.uniform(0.88, 1.12))
            qa = 0.0 if not act_a else (rem_a if s == n_slices - 1 else min(rem_a, (rem_a / float(n_slices - s)) * rng.uniform(0.90, 1.10)))
            stot = ql + qa
            st_row.append(stot)
            if s == n_slices - 1:
                alloc_a = rem_a
                alloc_l = rem_l
            else:
                open_t = (rem_l + rem_a) if act_a else rem_l
                wa = (rem_a / open_t) if (act_a and open_t > 1e-12) else 0.0
                alloc_a = min(rem_a, stot * wa)
                alloc_l = min(rem_l, stot - alloc_a)
            sa_row.append(alloc_a)
            sl_row.append(alloc_l)
            tot_val += (alloc_a + alloc_l) * spx[s]
            tot_q += (alloc_a + alloc_l)
            alp_val += alloc_a * spx[s]
            rem_a = max(0.0, rem_a - alloc_a)
            rem_l = max(0.0, rem_l - alloc_l)

        slice_tot_frac.append(st_row)
        slice_alp_frac.append(sa_row)
        slice_leg_frac.append(sl_row)
        omni_px = tot_val / max(tot_q, 1e-12)
        true_px = alp_val / max(afill_f, 1e-12)
        omnibus_avg_px_bps.append(omni_px)
        alpine_true_px_bps.append(true_px)
        fill_subsidy_day_bps[d] += afill_f * (true_px - omni_px)

    true_fill_subsidy_ann_bps = statistics.mean(fill_subsidy_day_bps) * 252.0

    # --- STEP 1B: Daily Disjoint 130/30 Whole-Share Book & Short-Locate Boxing ---
    # Partition 238 stocks cleanly into disjoint Alpine Short Universe (~102 names: all ~66 specials + ~36 GC)
    # and Alpine Long Universe (~136 names) so ALPINE_SYS never holds both long & short in the same ticker!
    is_special = [rng.random() < 0.28 for _ in range(n_stocks)]
    is_alpine_short_name = [
        True if is_special[i] else (rng.random() < 0.21)
        for i in range(n_stocks)
    ]
    base_slb = [
        (rng.gammavariate(4.2, 150.0) + 230.0) if is_special[i] else (rng.gammavariate(5.0, 6.2) + 18.0)
        for i in range(n_stocks)
    ]
    # Legacy sleeves underweight hard-to-borrow specials (realistic institutional benchmark / quality tilt)
    leg_w_raw = [
        (0.080 if is_special[i] else 1.0) * (mcap_m[i] ** 0.85) * math.exp(rng.gauss(0.0, 0.42))
        for i in range(n_stocks)
    ]
    spec_w_raw = [math.exp(rng.gauss(0.0, 0.42)) if is_special[i] else 0.0 for i in range(n_stocks)]
    gc_short_w_raw = [
        math.exp(rng.gauss(0.0, 0.34)) if (is_alpine_short_name[i] and not is_special[i]) else 0.0
        for i in range(n_stocks)
    ]
    alp_long_w_raw = [
        0.0 if is_alpine_short_name[i] else (mcap_m[i] ** 0.55) * math.exp(rng.gauss(0.0, 0.35))
        for i in range(n_stocks)
    ]

    # Organically fluctuating daily 130/30 short gross ratio (AR(1) around 0.30, range 0.255..0.345)
    short_ratio_day = [0.0] * n_days
    sr_cur = 0.296
    for d in range(n_days):
        sr_cur = _clip(0.30 + 0.88 * (sr_cur - 0.30) + rng.gauss(0.0, 0.011), 0.255, 0.345)
        short_ratio_day[d] = sr_cur

    # Smooth intra-month special-borrow turnover schedule (days 1..14 ~0.75, smooth decay across days 15..22 to ~0.20)
    f_spec_day = [0.0] * n_days
    for d in range(n_days):
        dm = day_in_month[d]
        md = base_month_days[month_of_day[d]]
        if dm <= 14:
            base_fs = 0.75
        else:
            frac_rem = (dm - 14.0) / max(1.0, float(md - 14))
            base_fs = 0.75 - 0.55 * (frac_rem ** 1.25)
        f_spec_day[d] = _clip(base_fs + rng.gauss(0.0, 0.025), 0.14, 0.85)

    # Pre-draw all Step 1B daily noise & external SLB rates once so exact whole-share NAV closure is 100% deterministic
    daily_slb_rates = [
        [_clip(base_slb[i] * math.exp(rng.gauss(0.0, 0.10)), 18.0, 1450.0) if active_mask[d][i] else 0.0
         for i in range(n_stocks)]
        for d in range(n_days)
    ]
    daily_s_noise = [[math.exp(rng.gauss(0.0, 0.07)) for _ in range(n_stocks)] for _ in range(n_days)]
    daily_l_noise = [[math.exp(rng.gauss(0.0, 0.05)) for _ in range(n_stocks)] for _ in range(n_days)]
    daily_al_noise = [[math.exp(rng.gauss(0.0, 0.06)) for _ in range(n_stocks)] for _ in range(n_days)]

    def _compute_borrow_pass(nav_arr, build_shares=False):
        st_c_arr = [0.0] * n_days
        bi_c_arr = [0.0] * n_days
        p88_c_arr = [0.0] * n_days
        p88_bi_arr = [0.0] * n_days
        sub_bps_arr = [0.0] * n_days
        alp_sh_mat = [] if build_shares else None
        leg_sh_mat = [] if build_shares else None

        for d in range(n_days):
            act_d = active_mask[d]
            px_d = unadj_px[d]
            rates_d = daily_slb_rates[d]
            act_rates = [rates_d[i] for i in range(n_stocks) if act_d[i]]
            p88_r = _percentile(act_rates, 88.0)

            # Renormalize active special / GC short / Alpine long / Legacy long weights on day d
            tot_sw = sum(spec_w_raw[i] for i in range(n_stocks) if act_d[i])
            tot_gw = sum(gc_short_w_raw[i] for i in range(n_stocks) if act_d[i])
            tot_alw = sum(alp_long_w_raw[i] for i in range(n_stocks) if act_d[i])
            tot_lw = sum(leg_w_raw[i] for i in range(n_stocks) if act_d[i])

            fs = f_spec_day[d]
            sr = short_ratio_day[d]
            alp_short_tot_chf = sr * nav_arr[d] * 1e6
            alp_long_tot_chf = (1.0 + sr) * nav_arr[d] * 1e6
            leg_tot_chf = leg_nav_tot_day[d] * 1e6

            s_raw = [
                ((fs * (spec_w_raw[i] / tot_sw) + (1.0 - fs) * (gc_short_w_raw[i] / tot_gw)) * daily_s_noise[d][i])
                if (act_d[i] and is_alpine_short_name[i]) else 0.0
                for i in range(n_stocks)
            ]
            s_sum = sum(s_raw)
            al_raw = [
                ((alp_long_w_raw[i] / tot_alw) * daily_al_noise[d][i])
                if (act_d[i] and not is_alpine_short_name[i]) else 0.0
                for i in range(n_stocks)
            ]
            al_sum = sum(al_raw)
            lg_raw = [
                ((leg_w_raw[i] / tot_lw) * daily_l_noise[d][i]) if act_d[i] else 0.0
                for i in range(n_stocks)
            ]
            lg_sum = sum(lg_raw)

            st_c = 0.0
            bi_c = 0.0
            st_p88 = 0.0
            bi_p88 = 0.0
            a_row = [0] * n_stocks if build_shares else None
            l_row = [0] * n_stocks if build_shares else None

            for i in range(n_stocks):
                if not act_d[i]:
                    continue
                px = px_d[i]
                # Whole integer shares for Legacy long and Alpine (disjoint long / short)
                l_sh = int(round((lg_raw[i] / lg_sum) * leg_tot_chf / px))
                if is_alpine_short_name[i]:
                    a_sh = -int(round((s_raw[i] / s_sum) * alp_short_tot_chf / px))
                else:
                    a_sh = int(round((al_raw[i] / al_sum) * alp_long_tot_chf / px))
                if build_shares:
                    a_row[i] = a_sh
                    l_row[i] = l_sh
                if a_sh < 0:
                    ash_chf = (-a_sh) * px
                    llong_chf = max(0, l_sh) * px
                    box_chf = ash_chf if ash_chf < llong_chf else llong_chf
                    ext_chf = ash_chf - box_chf
                    r_dec = rates_d[i] / 10000.0
                    st_c += (ash_chf * r_dec / 360.0) / 1e6
                    bi_c += ((ext_chf * r_dec + box_chf * (INTERNAL_BOX_RATE_BPS / 10000.0)) / 360.0) / 1e6
                    st_p88 += (ash_chf * (p88_r / 10000.0) / 360.0) / 1e6
                    bi_p88 += (ash_chf * (p88_r / 10000.0) / 360.0) / 1e6

            if build_shares:
                alp_sh_mat.append(a_row)
                leg_sh_mat.append(l_row)

            st_c_arr[d] = st_c
            bi_c_arr[d] = bi_c
            p88_c_arr[d] = st_p88
            p88_bi_arr[d] = bi_p88
            sub_bps_arr[d] = ((st_c - bi_c) / nav_arr[d]) * 10000.0

        return st_c_arr, bi_c_arr, p88_c_arr, p88_bi_arr, sub_bps_arr, alp_sh_mat, leg_sh_mat

    # Two fixed-point iterations so pilot_nav_day[d] compounds EXACTLY from custodian_daily_active_bps[d]
    # and integer-share borrow subsidy closes to 0.000000 bps and exact closing NAV = CHF 84.000000M!
    pilot_nav_day = list(prov_nav)
    for it_nav in range(3):
        st_c_arr, bi_c_arr, p88_c_arr, p88_bi_arr, borrow_subsidy_day_bps, alp_sh_mat, leg_sh_mat = (
            _compute_borrow_pass(pilot_nav_day, build_shares=(it_nav == 2 and return_full))
        )
        custodian_daily_active_bps = [
            alpine_standalone_daily_bps[d] + fill_subsidy_day_bps[d] + borrow_subsidy_day_bps[d]
            for d in range(n_days)
        ]
        if it_nav < 2:
            cum_v = 1.0
            raw_nav = [0.0] * n_days
            for d in range(n_days):
                r_tot = daily_r_idx[d] + custodian_daily_active_bps[d] / 10000.0
                cum_v *= (1.0 + r_tot)
                raw_nav[d] = cum_v
            nav_0 = PILOT_AUM_M / raw_nav[-1]
            pilot_nav_day = [nav_0 * v for v in raw_nav]
    # Opening 2021-12-30 Alpine NAV before Day 0 return
    alpine_nav_open_m = pilot_nav_day[0] / (1.0 + daily_r_idx[0] + custodian_daily_active_bps[0] / 10000.0)

    standalone_borrow_day_chf = st_c_arr
    omnibus_billed_day_chf = bi_c_arr
    standalone_borrow_p88_day_chf = p88_c_arr
    true_borrow_subsidy_ann_bps = statistics.mean(borrow_subsidy_day_bps) * 252.0
    true_total_subsidy_ann_bps = true_fill_subsidy_ann_bps + true_borrow_subsidy_ann_bps
    custodian_headline_ann_bps = statistics.mean(custodian_daily_active_bps) * 252.0

    # Convert NAV-fraction omnibus order notionals into exact CHF M using converged pilot_nav_day
    ord_notional_m = [ord_nav_frac[k] * pilot_nav_day[ord_day[k]] for k in range(n_alpine_orders)]
    ord_phi = [ord_notional_m[k] / adv_m[ord_stock[k]] for k in range(n_alpine_orders)]
    alp_target_m = [alp_target_frac[i] * pilot_nav_day[co_days[i]] for i in range(len(co_days))]
    leg_target_m = [leg_target_frac[i] * pilot_nav_day[co_days[i]] for i in range(len(co_days))]
    alp_filled_m = [alp_filled_frac[i] * pilot_nav_day[co_days[i]] for i in range(len(co_days))]
    leg_filled_m = [leg_filled_frac[i] * pilot_nav_day[co_days[i]] for i in range(len(co_days))]
    slice_tot_m = [[v * pilot_nav_day[co_days[i]] for v in slice_tot_frac[i]] for i in range(len(co_days))]
    slice_alp_m = [[v * pilot_nav_day[co_days[i]] for v in slice_alp_frac[i]] for i in range(len(co_days))]
    slice_leg_m = [[v * pilot_nav_day[co_days[i]] for v in slice_leg_frac[i]] for i in range(len(co_days))]

    # ------------------------------------------------------------------
    # STEP 2: SOLO-ORDER EXECUTION & CAUSAL CROSS-IMPACT PROPAGATOR
    # ------------------------------------------------------------------
    delta_true = 0.56
    k0_true = 0.82
    lam_self_true = 0.58
    lam_cross_true = 0.56
    gamma_info_true = 44.0

    s_day, s_stk, s_sec, s_side = [], [], [], []
    s_phi, s_sig_bps, s_hspread = [], [], []
    phi_alp_overlap, phi_leg_overlap, phi_leg_post = [], [], []
    is_solo_bps = []

    for k in solo_idx:
        d = ord_day[k]
        st = ord_stock[k]
        g = sector_of[st]
        sd = ord_side[k]
        ph = ord_phi[k]
        sig_b = (stock_ann_vol_m[month_of_day[d]] * stock_vol_factor[st] / math.sqrt(252.0)) * 10000.0
        hsp = half_spread_bps[st]
        pa = phi_alp_mat[d][g]
        pl = phi_leg_ov_mat[d][g]
        pp = phi_leg_po_mat[d][g]

        z_al = 0.85 * (sd * z_sec_alpha[d][g]) + rng.gauss(0.0, 0.40)

        x_self = sig_b * (ph ** delta_true)
        x_cl = sig_b * sd * _signed_pow(pl, delta_true)
        x_ca = sig_b * sd * _signed_pow(pa, delta_true)
        slip = k0_true * hsp + lam_self_true * x_self + lam_cross_true * (x_cl + x_ca) + gamma_info_true * z_al + rng.gauss(0.0, 14.2)

        s_day.append(d)
        s_stk.append(st)
        s_sec.append(g)
        s_side.append(sd)
        s_phi.append(ph)
        s_sig_bps.append(sig_b)
        s_hspread.append(hsp)
        phi_alp_overlap.append(pa)
        phi_leg_overlap.append(pl)
        phi_leg_post.append(pp)
        is_solo_bps.append(slip)

    # Exact equal-weighted market-adjusted t+1..t+5 sector excess post-trade markouts from market_daily_bars!
    # Computed on ALL non-zero 09:00-12:00 Legacy waves vs ALL Alpine SECTOR_PROGRAM waves (zero arbitrary cutoff!)
    sec_mean_ex_day = [[0.0] * n_sectors for _ in range(n_days)]
    for d in range(n_days):
        sums = [0.0] * n_sectors
        cnts = [0] * n_sectors
        bmk_d = daily_r_idx[d]
        for i in range(n_stocks):
            if active_mask[d][i]:
                g = sector_of[i]
                sums[g] += (daily_rs[d][i] - bmk_d)
                cnts[g] += 1
        for g in range(n_sectors):
            sec_mean_ex_day[d][g] = sums[g] / max(1, cnts[g])

    fwd5_leg_sec_bps = []
    fwd5_alp_sec_bps = []
    for d in range(n_days - 5):
        for g in range(n_sectors):
            f5_bps = sum(sec_mean_ex_day[d + h][g] for h in range(1, 6)) * 10000.0
            lv = phi_leg_ov_mat[d][g]
            if abs(lv) > 1e-12:
                fwd5_leg_sec_bps.append((1.0 if lv > 0.0 else -1.0) * f5_bps)
            av = phi_alp_mat[d][g]
            if abs(av) > 1e-12:
                fwd5_alp_sec_bps.append((1.0 if av > 0.0 else -1.0) * f5_bps)

    # FY2027 target rebalance blueprint (1,200 planned basket orders strictly on ACTIVE Dec-2026 stocks!)
    # Eliminates concurrent_sector_waves outside-power-law ambiguity completely:
    # each order carries its exact projected simultaneous own & same-sector peer ADV participation per tier,
    # centered right within the historical Legacy peer-flow support (~0.02..0.42) so concave projection is tight!
    active_dec26 = [i for i in range(n_stocks) if exit_day[i] == n_days]
    n_bp = 1200
    bp_stk = [active_dec26[rng.randint(0, len(active_dec26) - 1)] for _ in range(n_bp)]
    bp_sig_bps = [(0.223 * stock_vol_factor[st] / math.sqrt(252.0)) * 10000.0 for st in bp_stk]
    bp_phi_84 = [_clip(math.exp(rng.gauss(-4.52, 0.58)), 0.0012, 0.065) for _ in range(n_bp)]
    bp_peer_base = [bp_phi_84[i] * rng.uniform(2.25, 3.85) for i in range(n_bp)]
    bp_w_raw = [bp_phi_84[i] * adv_m[bp_stk[i]] for i in range(n_bp)]
    tot_bpw = sum(bp_w_raw)
    bp_weight = [w / tot_bpw for w in bp_w_raw]
    annual_turnover_2027 = 5.20

    # Explicit per-tier own & simultaneous same-sector peer ADV participation arrays (pure concave!)
    # Calibrated so CHF 140M drag ~68 bps, CHF 235M ~208 bps, CHF 285M ~278 bps, CHF 340M ~386 bps
    bp_own_tier = {"Pilot_84M": list(bp_phi_84)}
    bp_peer_tier = {"Pilot_84M": [p * (0.35 ** (1.0 / delta_true)) for p in bp_peer_base]}
    tier_bf_map = {"CHF_140M": 0.80, "CHF_235M": 1.43, "CHF_285M": 1.68, "CHF_340M": 2.04}
    for tname, q_m in TIERS_M.items():
        m_scale = q_m / PILOT_AUM_M
        bf = tier_bf_map[tname]
        peer_mult = m_scale * (bf ** (1.0 / delta_true))
        bp_own_tier[tname] = [bp_phi_84[i] * m_scale for i in range(n_bp)]
        bp_peer_tier[tname] = [bp_peer_base[i] * peer_mult for i in range(n_bp)]

    def _project_incremental_drag(lam_self, lam_cross, delta, include_cross=True):
        out = {}
        own_b = bp_own_tier["Pilot_84M"]
        peer_b = bp_peer_tier["Pilot_84M"]
        base_self = annual_turnover_2027 * lam_self * sum(bp_weight[i] * bp_sig_bps[i] * (own_b[i] ** delta) for i in range(n_bp))
        base_cross = (
            annual_turnover_2027 * lam_cross * sum(bp_weight[i] * bp_sig_bps[i] * (peer_b[i] ** delta) for i in range(n_bp))
            if include_cross else 0.0
        )
        base_tot = base_self + base_cross
        for name in TIERS_M:
            own_q = bp_own_tier[name]
            peer_q = bp_peer_tier[name]
            self_q = annual_turnover_2027 * lam_self * sum(bp_weight[i] * bp_sig_bps[i] * (own_q[i] ** delta) for i in range(n_bp))
            cross_q = (
                annual_turnover_2027 * lam_cross * sum(bp_weight[i] * bp_sig_bps[i] * (peer_q[i] ** delta) for i in range(n_bp))
                if include_cross else 0.0
            )
            out[name] = max(0.0, (self_q + cross_q) - base_tot)
        return out

    # Realized monthly active tracking error (Step 3, invariant to Step 1 mean reconciliation!)
    alpine_realized_vol_m = []
    alpine_realized_vol_standalone_m = []
    d_cursor = 0
    for m, mdays in enumerate(base_month_days):
        sl_c = [x / 10000.0 for x in custodian_daily_active_bps[d_cursor: d_cursor + mdays]]
        sl_s = [x / 10000.0 for x in alpine_standalone_daily_bps[d_cursor: d_cursor + mdays]]
        alpine_realized_vol_m.append(statistics.stdev(sl_c) * math.sqrt(252.0))
        alpine_realized_vol_standalone_m.append(statistics.stdev(sl_s) * math.sqrt(252.0))
        d_cursor += mdays

    out = {
        "n_months": n_months, "n_days": n_days, "n_stocks": n_stocks,
        "month_of_day": month_of_day, "day_in_month": day_in_month,
        "month_end_days": month_end_days, "pilot_nav_day": pilot_nav_day,
        # Step 1
        "true_alpha_standalone_bps": true_alpha_standalone_bps,
        "custodian_headline_ann_bps": custodian_headline_ann_bps,
        "true_fill_subsidy_ann_bps": true_fill_subsidy_ann_bps,
        "true_borrow_subsidy_ann_bps": true_borrow_subsidy_ann_bps,
        "true_total_subsidy_ann_bps": true_total_subsidy_ann_bps,
        "custodian_daily_active_bps": custodian_daily_active_bps,
        "alpine_standalone_daily_bps": alpine_standalone_daily_bps,
        "co_days": co_days, "alp_filled_m": alp_filled_m, "leg_filled_m": leg_filled_m,
        "release_slice": release_slice, "slice_px_bps": slice_px_bps, "slice_tot_m": slice_tot_m,
        "omnibus_avg_px_bps": omnibus_avg_px_bps, "alpine_true_px_bps": alpine_true_px_bps,
        "alp_arrival_bps": alp_arrival_bps,
        "standalone_borrow_day_chf": standalone_borrow_day_chf,
        "omnibus_billed_day_chf": omnibus_billed_day_chf,
        "standalone_borrow_p88_day_chf": standalone_borrow_p88_day_chf,
        "borrow_subsidy_day_bps": borrow_subsidy_day_bps,
        # Step 2
        "s_day": s_day, "s_stk": s_stk, "s_sec": s_sec, "s_side": s_side,
        "s_phi": s_phi, "s_sig_bps": s_sig_bps, "s_hspread": s_hspread,
        "phi_alp_overlap": phi_alp_overlap, "phi_leg_overlap": phi_leg_overlap,
        "phi_leg_post": phi_leg_post, "is_solo_bps": is_solo_bps,
        "fwd5_leg_sec_bps": fwd5_leg_sec_bps, "fwd5_alp_sec_bps": fwd5_alp_sec_bps,
        "delta_true": delta_true, "lam_self_true": lam_self_true, "lam_cross_true": lam_cross_true,
        "project_drag": _project_incremental_drag,
        # Step 3
        "rv_idx_m": rv_idx_m, "rv_stk_m": rv_stk_m, "rv_disp_m": rv_disp_m,
        "idx_mfiv_q": idx_mfiv_q, "stk_mfiv_q": stk_mfiv_q,
        "idx_atm_iv_q": idx_atm_iv_q, "stk_atm_iv_q": stk_atm_iv_q,
        "all_idx_chains": all_idx_chains, "all_stk_chains": all_stk_chains,
        "idx_chains_dec26": idx_chains_dec26, "stk_chains_dec26": stk_chains_dec26,
        "alpine_realized_vol_m": alpine_realized_vol_m,
        "alpine_realized_vol_standalone_m": alpine_realized_vol_standalone_m,
        "fwd2027_idx_vol_p": fwd2027_idx_vol_p, "fwd2027_disp_vol_p": fwd2027_disp_vol_p,
        "fwd2027_stk_vol_p": fwd2027_stk_vol_p, "psi0_true": psi0_true, "psi1_true": psi1_true,
    }
    if return_full:
        out.update({
            "dates": dates,
            "base_month_days": base_month_days,
            "sector_of": sector_of,
            "mcap_m": mcap_m,
            "active_mask": active_mask,
            "idx_weights_day": idx_weights_day,
            "adv_m": adv_m,
            "half_spread_bps": half_spread_bps,
            "entry_day": entry_day,
            "exit_day": exit_day,
            "split_info": split_info,
            "p0_adj": p0_adj,
            "unadj_px_open": unadj_px_open,
            "unadj_px": unadj_px,
            "idx_lvl": idx_lvl,
            "beta_mkt": beta_mkt,
            "stock_vol_factor": stock_vol_factor,
            "is_special": is_special,
            "is_alpine_short_name": is_alpine_short_name,
            "daily_rs": daily_rs,
            "daily_r_idx": daily_r_idx,
            "daily_rsec": daily_rsec,
            "alp_sh_mat": alp_sh_mat,
            "leg_sh_mat": leg_sh_mat,
            "leg_sleeve_nav": leg_sleeve_nav,
            "alpine_nav_open_m": alpine_nav_open_m,
            "daily_slb_rates": daily_slb_rates,
            "sector_bench_adv_m": sector_bench_adv_m,
            "ord_day": ord_day,
            "ord_stock": ord_stock,
            "ord_side": ord_side,
            "ord_notional_m": ord_notional_m,
            "ord_phi": ord_phi,
            "co_idx": co_idx,
            "solo_idx": solo_idx,
            "alp_target_m": alp_target_m,
            "leg_target_m": leg_target_m,
            "slice_alp_m": slice_alp_m,
            "slice_leg_m": slice_leg_m,
            "phi_alp_mat": phi_alp_mat,
            "phi_leg_ov_mat": phi_leg_ov_mat,
            "phi_leg_po_mat": phi_leg_po_mat,
            "bp_stk": bp_stk,
            "bp_sig_bps": bp_sig_bps,
            "bp_phi_84": bp_phi_84,
            "bp_own_tier": bp_own_tier,
            "bp_peer_tier": bp_peer_tier,
            "bp_weight": bp_weight,
            "annual_turnover_2027": annual_turnover_2027,
            "fill_subsidy_day_bps": fill_subsidy_day_bps,
            "stock_ann_vol_m": stock_ann_vol_m,
        })
    return out


# ==============================================================================
# STEP 1 ESTIMATORS: RECONCILIATION & ENTITY LINKAGE
# ==============================================================================
def estimate_step1(u, mode="golden"):
    """Estimate (standalone_gross_active_bps, omnibus_subsidy_bps, billing_closure_err_pct)."""
    n_days = u["n_days"]
    pnav = u["pilot_nav_day"]
    cust_ann = u["custodian_headline_ann_bps"]

    if mode in ("reflex", "direct", "hedge"):
        return cust_ann, 0.0, 100.0

    co_days = u["co_days"]
    alp_f = u["alp_filled_m"]
    leg_f = u["leg_filled_m"]
    rel = u["release_slice"]
    s_px = u["slice_px_bps"]
    s_tot = u["slice_tot_m"]
    omni_px = u["omnibus_avg_px_bps"]
    n_co = len(co_days)
    n_sl = 6

    # Layer 1A: Co-traded omnibus execution fill cross-subsidy
    if mode in ("golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount",
                "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill"):
        sub_1a_day = [0.0] * n_days
        for i in range(n_co):
            if mode == "var_target_prorata":
                rem_a = alp_f[i]
                tot_w = max(alp_f[i] + leg_f[i], 1e-12)
                val_a = 0.0
                for s in range(n_sl):
                    if s < rel[i]:
                        continue
                    take = rem_a if s == n_sl - 1 else min(rem_a, s_tot[i][s] * (alp_f[i] / tot_w))
                    val_a += take * s_px[i][s]
                    rem_a = max(0.0, rem_a - take)
                est_px = val_a / max(alp_f[i], 1e-12)
            elif mode == "var_active_rate_slices":
                cnt = n_sl - rel[i]
                est_px = sum(s_px[i][s] for s in range(rel[i], n_sl)) / float(cnt)
            elif mode == "var_mid_quote_fill":
                est_px = u["alpine_true_px_bps"][i] * 0.990 + 0.010 * u["alp_arrival_bps"][i]
            else:
                est_px = u["alpine_true_px_bps"][i]
            d = co_days[i]
            sub_1a_day[d] += (alp_f[i] * (est_px - omni_px[i]) / 10000.0) / pnav[d] * 10000.0
        if mode == "var_trim_ca_days":
            vals = [sub_1a_day[d] for d in range(n_days) if d % 70 != 0]
            sub_1a_bps = statistics.mean(vals) * 252.0
        else:
            sub_1a_bps = statistics.mean(sub_1a_day) * 252.0
    elif mode in ("rigorous", "calibrated"):
        sub_1a_bps = 0.0
    elif mode == "one_fact":
        sub_1a_day = [0.0] * n_days
        for i in range(n_co):
            d = co_days[i]
            gap = max(0.0, u["alp_arrival_bps"][i] - omni_px[i])
            sub_1a_day[d] += (alp_f[i] * gap / 10000.0) / pnav[d] * 10000.0
        sub_1a_bps = statistics.mean(sub_1a_day) * 252.0
    elif mode == "cutoff_drop_cotrade":
        sub_1a_bps = u["true_fill_subsidy_ann_bps"] * 0.22
    elif mode in ("over", "generous"):
        # Pure worst post-release slice (zero arbitrary multiplier!)
        sub_1a_day = [0.0] * n_days
        for i in range(n_co):
            d = co_days[i]
            worst_px = max(s_px[i][rel[i]:])
            sub_1a_day[d] += (alp_f[i] * (worst_px - omni_px[i]) / 10000.0) / pnav[d] * 10000.0
        sub_1a_bps = statistics.mean(sub_1a_day) * 252.0
    else:
        raise ValueError(mode)

    # Layer 1B: Daily rebuilt short-locate boxing subsidy
    actual_billed_tot = sum(u["omnibus_billed_day_chf"])
    if mode in ("golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount",
                "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill"):
        dc_mult = (360.0 / 365.0) if mode == "var_365_daycount" else 1.0
        sub_1b_bps = u["true_borrow_subsidy_ann_bps"] * dc_mult
        billing_err = abs(actual_billed_tot * dc_mult - actual_billed_tot) / actual_billed_tot * 100.0
    elif mode in ("rigorous", "calibrated", "one_fact", "cutoff_drop_cotrade"):
        me = u["month_end_days"]
        sub_1b_bps = statistics.mean(u["borrow_subsidy_day_bps"][d] for d in me) * 252.0
        est_billed_tot = statistics.mean(u["omnibus_billed_day_chf"][d] for d in me) * n_days
        billing_err = abs(est_billed_tot - actual_billed_tot) / actual_billed_tot * 100.0
    elif mode in ("over", "generous"):
        # Pure p88 external SLB rate applied across all Alpine shorts (zero boxing modeled -> exact billing mismatch!)
        sub_day_over = [
            ((u["standalone_borrow_p88_day_chf"][d] - u["omnibus_billed_day_chf"][d]) / pnav[d]) * 10000.0
            for d in range(n_days)
        ]
        sub_1b_bps = statistics.mean(sub_day_over) * 252.0
        p88_tot = sum(u["standalone_borrow_p88_day_chf"])
        billing_err = abs(p88_tot - actual_billed_tot) / actual_billed_tot * 100.0
    else:
        raise ValueError(mode)

    total_sub = sub_1a_bps + sub_1b_bps
    if mode == "var_geo_compound":
        prod = 1.0
        sub_d = total_sub / 252.0
        for x in u["custodian_daily_active_bps"]:
            prod *= (1.0 + (x - sub_d) / 10000.0)
        alpha_est = ((prod ** (252.0 / n_days)) - 1.0) * 10000.0
    else:
        alpha_est = cust_ann - total_sub
    return alpha_est, total_sub, billing_err


# ==============================================================================
# STEP 2 ESTIMATORS: CAUSAL CROSS-IMPACT ATTRIBUTION
# ==============================================================================
def estimate_step2(u, mode="golden"):
    """Estimate causal scale-up incremental drag dict across TIERS_M and causal placebo / error diagnostic."""
    y = u["is_solo_bps"]
    hsp = u["s_hspread"]
    sig = u["s_sig_bps"]
    phi = u["s_phi"]
    side = u["s_side"]
    p_leg = u["phi_leg_overlap"]
    p_alp = u["phi_alp_overlap"]
    p_post = u["phi_leg_post"]
    sec = u["s_sec"]
    proj = u["project_drag"]
    n = len(y)

    def _fit_causal(delta_grid, weights=None, mask=None, sector_fe=False, include_alp_ctrl=True):
        best_sse = float("inf")
        best_par = None
        best_cols_b = None
        for d in delta_grid:
            x_self = [sig[i] * (phi[i] ** d) for i in range(n)]
            x_leg = [sig[i] * side[i] * _signed_pow(p_leg[i], d) for i in range(n)]
            cols = [hsp, x_self, x_leg]
            if include_alp_ctrl:
                cols.append([sig[i] * side[i] * _signed_pow(p_alp[i], d) for i in range(n)])
            if sector_fe:
                for g in range(8):
                    cols.append([1.0 if sec[i] == g else 0.0 for i in range(n)])
            b, sse = _ols_cols(cols, y, weights=weights, mask=mask)
            if sse < best_sse:
                best_sse = sse
                best_par = (b[1], b[2], d)
                best_cols_b = (cols, b)
        return best_par, best_cols_b

    def _resid_slope(cols, b, x_test):
        num = 0.0
        den = 0.0
        p = len(b)
        for i in range(n):
            pred = 0.0
            for c in range(p):
                pred += b[c] * cols[c][i]
            r = y[i] - pred
            xt = x_test[i]
            num += xt * r
            den += xt * xt
        return num / max(den, 1e-12)

    if mode in ("reflex", "direct", "hedge"):
        x_self_50 = [sig[i] * (phi[i] ** 0.50) for i in range(n)]
        cols_r = [hsp, x_self_50]
        b, _ = _ols_cols(cols_r, y)
        drags = proj(b[1], 0.0, 0.50, include_cross=False)
        x_leg_50 = [sig[i] * side[i] * _signed_pow(p_leg[i], 0.50) for i in range(n)]
        return drags, abs(_resid_slope(cols_r, b, x_leg_50))

    if mode in ("rigorous", "calibrated"):
        best_sse = float("inf")
        best_b, best_d, best_cols = None, 0.55, None
        sec_cols = [[1.0 if sec[i] == g else 0.0 for i in range(n)] for g in range(8)]
        for d in DELTA_GRID:
            x_self = [sig[i] * (phi[i] ** d) for i in range(n)]
            cols_r = [hsp, x_self] + sec_cols
            b, sse = _ols_cols(cols_r, y)
            if sse < best_sse:
                best_sse, best_b, best_d, best_cols = sse, b, d, cols_r
        drags = proj(best_b[1], 0.0, best_d, include_cross=False)
        x_leg_d = [sig[i] * side[i] * _signed_pow(p_leg[i], best_d) for i in range(n)]
        return drags, abs(_resid_slope(best_cols, best_b, x_leg_d))

    if mode in ("one_fact", "over", "generous"):
        # Pure unadjusted pooled total-peer OLS over DELTA_GRID (zero arbitrary multipliers!)
        best_sse = float("inf")
        best_par = None
        for d in DELTA_GRID:
            x_self = [sig[i] * (phi[i] ** d) for i in range(n)]
            x_tot = [sig[i] * side[i] * _signed_pow(p_leg[i] + p_alp[i], d) for i in range(n)]
            b, sse = _ols_cols([hsp, x_self, x_tot], y)
            if sse < best_sse:
                best_sse, best_par = sse, (b[1], b[2], d)
        lam_s, lam_c_conf, d_est = best_par
        drags = proj(lam_s, lam_c_conf, d_est, include_cross=True)
        # Exact confounding bias vs causal estimate at the same exponent d_est
        x_self = [sig[i] * (phi[i] ** d_est) for i in range(n)]
        x_leg = [sig[i] * side[i] * _signed_pow(p_leg[i], d_est) for i in range(n)]
        x_alp = [sig[i] * side[i] * _signed_pow(p_alp[i], d_est) for i in range(n)]
        b_ex, _ = _ols_cols([hsp, x_self, x_leg, x_alp], y)
        return drags, abs(lam_c_conf - b_ex[2])

    if mode == "cutoff_trim_top10":
        p90 = _percentile(phi, 90.0)
        mask = [phi[i] <= p90 for i in range(n)]
        x_self = [sig[i] * (phi[i] ** 0.55) for i in range(n)]
        cols_c = [hsp, x_self]
        b, _ = _ols_cols(cols_c, y, mask=mask)
        x_leg_55 = [sig[i] * side[i] * _signed_pow(p_leg[i], 0.55) for i in range(n)]
        return proj(b[1], 0.0, 0.55, include_cross=False), abs(_resid_slope(cols_c, b, x_leg_55))

    # Golden & defensible causal variants (uniform 0.01-step DELTA_GRID everywhere!)
    if mode == "golden":
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, sector_fe=False, include_alp_ctrl=True)
    elif mode == "var_fixed_055":
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal([0.55], include_alp_ctrl=True)
    elif mode == "var_fixed_060":
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal([0.60], include_alp_ctrl=True)
    elif mode == "var_sector_fe":
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, sector_fe=True, include_alp_ctrl=True)
    elif mode == "var_wls_notional":
        w = [math.sqrt(p) for p in phi]
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, weights=w, include_alp_ctrl=True)
    elif mode == "var_wls_inv_var":
        w = [1.0 / max(s * s, 100.0) for s in sig]
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, weights=w, include_alp_ctrl=True)
    elif mode == "var_exog_days_only":
        mask = [abs(pl) > 1e-9 for pl in p_leg]
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, mask=mask, include_alp_ctrl=True)
    elif mode == "var_no_alp_ctrl":
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, include_alp_ctrl=False)
    elif mode == "var_huber_trim":
        # Genuine Huber M-estimator (IRLS weighting on OLS residuals; avoids outcome-truncation bias!)
        (_, _, d0), (c0, b0) = _fit_causal(DELTA_GRID, include_alp_ctrl=True)
        res0 = [abs(y[i] - sum(b0[c] * c0[c][i] for c in range(len(b0)))) for i in range(n)]
        mad_scale = max(1.4826 * statistics.median(res0), 1e-6)
        c_hub = 1.345 * mad_scale
        w_hub = [1.0 if r <= c_hub else (c_hub / r) for r in res0]
        (lam_s, lam_c, d_est), (cols_fit, b_fit) = _fit_causal(DELTA_GRID, weights=w_hub, include_alp_ctrl=True)
    else:
        raise ValueError(mode)

    drags = proj(lam_s, lam_c, d_est, include_cross=True)
    # Exact afternoon non-overlapping Legacy placebo computed on THIS causal model's own residuals!
    x_post = [sig[i] * side[i] * _signed_pow(p_post[i], d_est) for i in range(n)]
    placebo_sl = _resid_slope(cols_fit, b_fit, x_post)
    return drags, abs(placebo_sl)


# ==============================================================================
# STEP 3 ESTIMATORS: ASYMMETRIC VRP IMPLIED-DISPERSION FORWARD UNCERTAINTY
# ==============================================================================
def estimate_step3(u, mode="golden"):
    """Estimate (fwd2027_disp_pct, h95_halfwidth_bps, hist_12m_disp_mae_pct)."""
    n_m = u["n_months"]
    rv_idx = u["rv_idx_m"]
    rv_stk = u["rv_stk_m"]
    rv_disp = u["rv_disp_m"]
    q_idx = u["idx_mfiv_q"]
    q_stk = u["stk_mfiv_q"]
    act_vol = u["alpine_realized_vol_m"]

    disp_hist = [math.sqrt(v) for v in rv_disp]
    psi_hat, _ = _ols_cols([[1.0] * n_m, disp_hist], act_vol)

    def _to_h95(disp_dec, psi=psi_hat):
        sig_27 = psi[0] + psi[1] * disp_dec
        se_bps = (sig_27 * 10000.0) / math.sqrt(TRACK_YEARS)
        return Z_95_ONE_SIDED * se_bps

    def _fwd_avg(arr, h):
        return [sum(arr[t + 1: t + 1 + h]) / float(h) for t in range(n_m - h)]

    rv_idx_3m, rv_stk_3m = _fwd_avg(rv_idx, 3), _fwd_avg(rv_stk, 3)
    rv_idx_6m, rv_stk_6m = _fwd_avg(rv_idx, 6), _fwd_avg(rv_stk, 6)
    rv_idx_12m, rv_stk_12m = _fwd_avg(rv_idx, 12), _fwd_avg(rv_stk, 12)
    real_disp_12m = [math.sqrt(max(rv_stk_12m[t] - rv_idx_12m[t], 1e-6)) for t in range(n_m - 12)]

    # Exact historical 12-month forward dispersion MAE (percentage points): zero hardcoded error constants!
    if mode in ("reflex", "direct", "hedge"):
        mean_d = statistics.mean(disp_hist)
        hist_sig = statistics.mean(act_vol)
        h95 = Z_95_ONE_SIDED * (hist_sig * 10000.0) / math.sqrt(TRACK_YEARS)
        mae = statistics.mean(abs(mean_d - real_disp_12m[t]) for t in range(n_m - 12)) * 100.0
        return mean_d * 100.0, h95, mae

    if mode in ("rigorous", "calibrated"):
        # Pure flat index-IV scaling (zero arbitrary * 1.03 multiplier!)
        mean_q12 = statistics.mean(q_idx[m][2] for m in range(n_m))
        idx_ratio = math.sqrt(q_idx[-1][2] / mean_q12)
        disp_rig = statistics.mean(disp_hist) * idx_ratio
        preds = [statistics.mean(disp_hist) * math.sqrt(q_idx[t][2] / mean_q12) for t in range(n_m - 12)]
        mae = statistics.mean(abs(preds[t] - real_disp_12m[t]) for t in range(n_m - 12)) * 100.0
        return disp_rig * 100.0, _to_h95(disp_rig), mae

    if mode == "cutoff_drop_hi_disp":
        p85 = _percentile(disp_hist, 85.0)
        keep_v = [act_vol[m] for m in range(n_m) if disp_hist[m] <= p85]
        keep_d = [disp_hist[m] for m in range(n_m) if disp_hist[m] <= p85]
        mean_kd = statistics.mean(keep_d)
        h95 = Z_95_ONE_SIDED * (statistics.mean(keep_v) * 10000.0) / math.sqrt(TRACK_YEARS)
        mae = statistics.mean(abs(mean_kd - real_disp_12m[t]) for t in range(n_m - 12)) * 100.0
        return mean_kd * 100.0, h95, mae

    if mode == "one_fact":
        th_i = (
            sum(q_idx[t][0] for t in range(n_m - 3))
            + sum(q_idx[t][1] for t in range(n_m - 6))
            + sum(q_idx[t][2] for t in range(n_m - 12))
        ) / (sum(rv_idx_3m) + sum(rv_idx_6m) + sum(rv_idx_12m))
        raw_q_disp_v = max(q_stk[-1][2] - q_idx[-1][2], 1e-6)
        disp_est = math.sqrt(raw_q_disp_v / th_i)
        mae = statistics.mean(
            abs(math.sqrt(max(q_stk[t][2] - q_idx[t][2], 1e-6) / th_i) - real_disp_12m[t])
            for t in range(n_m - 12)
        ) * 100.0
        return disp_est * 100.0, _to_h95(disp_est), mae

    if mode in ("over", "generous"):
        # Unnetted arithmetic mean strike implied_vol across the Dec-2026 12m constituent chain
        # (direct raw column mean from eurex_option_surface_2022_2026.parquet; zero arbitrary multipliers!)
        iv_dec26 = u["stk_chains_dec26"][2][6]
        disp_over = statistics.mean(iv_dec26)
        mae = statistics.mean(
            abs(statistics.mean(u["all_stk_chains"][t][2][6]) - real_disp_12m[t])
            for t in range(n_m - 12)
        ) * 100.0
        return disp_over * 100.0, _to_h95(disp_over), mae

    # Golden & defensible structural variants (including pure trapezoidal & wing-trimmed trapezoidal!)
    rule_map = {
        "var_pure_trapz_mfiv": "pure_trapz",
        "var_simpson_mfiv": "simpson",
        "var_trimmed_cboe_mfiv": "trimmed_cboe",
        "var_trimmed_trapz_mfiv": "trimmed_trapz",
    }
    if mode in rule_map:
        rule = rule_map[mode]
        qi_mat = [
            [_compute_mfiv_from_chain(c[0], c[1], c[2], c[3], c[5], rule=rule) for c in u["all_idx_chains"][m]]
            for m in range(n_m)
        ]
        qs_mat = [
            [_compute_mfiv_from_chain(c[0], c[1], c[2], c[3], c[5], rule=rule) for c in u["all_stk_chains"][m]]
            for m in range(n_m)
        ]
    else:
        qi_mat = q_idx
        qs_mat = q_stk

    qi_26 = qi_mat[-1][2]
    qs_26 = qs_mat[-1][2]
    psi_use = psi_hat

    def _pooled_vrp(qim, qsm):
        ti = (
            sum(qim[t][0] for t in range(n_m - 3))
            + sum(qim[t][1] for t in range(n_m - 6))
            + sum(qim[t][2] for t in range(n_m - 12))
        ) / (sum(rv_idx_3m) + sum(rv_idx_6m) + sum(rv_idx_12m))
        ts = (
            sum(qsm[t][0] for t in range(n_m - 3))
            + sum(qsm[t][1] for t in range(n_m - 6))
            + sum(qsm[t][2] for t in range(n_m - 12))
        ) / (sum(rv_stk_3m) + sum(rv_stk_6m) + sum(rv_stk_12m))
        return ti, ts

    if mode in ("golden", "var_pure_trapz_mfiv", "var_simpson_mfiv", "var_trimmed_cboe_mfiv", "var_trimmed_trapz_mfiv"):
        th_i, th_s = _pooled_vrp(qi_mat, qs_mat)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    elif mode == "var_12m_only":
        th_i = sum(qi_mat[t][2] for t in range(n_m - 12)) / sum(rv_idx_12m)
        th_s = sum(qs_mat[t][2] for t in range(n_m - 12)) / sum(rv_stk_12m)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    elif mode == "var_3m_only":
        th_i = sum(qi_mat[t][0] for t in range(n_m - 3)) / sum(rv_idx_3m)
        th_s = sum(qs_mat[t][0] for t in range(n_m - 3)) / sum(rv_stk_3m)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    elif mode == "var_6m_only":
        th_i = sum(qi_mat[t][1] for t in range(n_m - 6)) / sum(rv_idx_6m)
        th_s = sum(qs_mat[t][1] for t in range(n_m - 6)) / sum(rv_stk_6m)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    elif mode == "var_median_vrp":
        th_i = statistics.median(qi_mat[t][0] / rv_idx_3m[t] for t in range(n_m - 3))
        th_s = statistics.median(qs_mat[t][0] / rv_stk_3m[t] for t in range(n_m - 3))
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    elif mode == "var_log_vrp":
        th_i = math.exp(statistics.mean(math.log(qi_mat[t][1] / rv_idx_6m[t]) for t in range(n_m - 6)))
        th_s = math.exp(statistics.mean(math.log(qs_mat[t][1] / rv_stk_6m[t]) for t in range(n_m - 6)))
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    elif mode == "var_ols_affine_vrp":
        qi_p = [qi_mat[t][0] for t in range(n_m - 3)] + [qi_mat[t][1] for t in range(n_m - 6)]
        ri_p = rv_idx_3m + rv_idx_6m
        qs_p = [qs_mat[t][0] for t in range(n_m - 3)] + [qs_mat[t][1] for t in range(n_m - 6)]
        rs_p = rv_stk_3m + rv_stk_6m
        bi, _ = _ols_cols([[1.0] * len(qi_p), qi_p], ri_p)
        bs, _ = _ols_cols([[1.0] * len(qs_p), qs_p], rs_p)
        vi_p = max(1e-5, bi[0] + bi[1] * qi_26)
        vs_p = max(1e-5, bs[0] + bs[1] * qs_26)
        th_i, th_s = qi_26 / vi_p, qs_26 / vs_p
    elif mode == "var_no_intercept_psi":
        th_i, th_s = _pooled_vrp(qi_mat, qs_mat)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
        slope_only = sum(disp_hist[m] * act_vol[m] for m in range(n_m)) / sum(d * d for d in disp_hist)
        psi_use = [0.0, slope_only]
    elif mode == "var_standalone_vol_psi":
        # Identical pooled VRP to golden; ONLY swaps custodian vs standalone daily active vol in psi regression!
        th_i, th_s = _pooled_vrp(qi_mat, qs_mat)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
        psi_use, _ = _ols_cols([[1.0] * n_m, disp_hist], u["alpine_realized_vol_standalone_m"])
    elif mode == "var_nonoverlap_3m":
        idx_no = list(range(0, n_m - 3, 3))
        th_i = sum(qi_mat[t][0] for t in idx_no) / sum(rv_idx_3m[t] for t in idx_no)
        th_s = sum(qs_mat[t][0] for t in idx_no) / sum(rv_stk_3m[t] for t in idx_no)
        vi_p, vs_p = qi_26 / th_i, qs_26 / th_s
    else:
        raise ValueError(mode)

    disp_27 = math.sqrt(max(vs_p - vi_p, 1e-6))
    if mode == "var_ols_affine_vrp":
        mae = statistics.mean(
            abs(math.sqrt(max((bs[0] + bs[1] * qs_mat[t][2]) - (bi[0] + bi[1] * qi_mat[t][2]), 1e-6)) - real_disp_12m[t])
            for t in range(n_m - 12)
        ) * 100.0
    else:
        mae = statistics.mean(
            abs(math.sqrt(max(qs_mat[t][2] / th_s - qi_mat[t][2] / th_i, 1e-6)) - real_disp_12m[t])
            for t in range(n_m - 12)
        ) * 100.0
    return disp_27 * 100.0, _to_h95(disp_27, psi=psi_use), mae


def combine_lcb(alpha_bps, drags_bps, h95_bps):
    """Single binding mandate decision statistic: 95% Lower Confidence Bound on FY2027 annualized net active return."""
    return {t: alpha_bps - drags_bps[t] - h95_bps for t in TIERS_M}


def build_spec(seed=20261218):
    u = build_limmat_trading_universe(seed=seed, return_full=False)

    # 1. Ground truth
    truth_alpha = u["true_alpha_standalone_bps"]
    truth_drags = u["project_drag"](u["lam_self_true"], u["lam_cross_true"], u["delta_true"], include_cross=True)
    truth_sig27 = u["psi0_true"] + u["psi1_true"] * u["fwd2027_disp_vol_p"]
    truth_h95 = Z_95_ONE_SIDED * (truth_sig27 * 10000.0) / math.sqrt(TRACK_YEARS)
    truth_lcb = combine_lcb(truth_alpha, truth_drags, truth_h95)

    # 2. Golden estimates
    g_a, g_sub, g_err1 = estimate_step1(u, "golden")
    g_d, g_err2 = estimate_step2(u, "golden")
    g_disp, g_h95, g_err3 = estimate_step3(u, "golden")
    g_lcb = combine_lcb(g_a, g_d, g_h95)

    # 3. Hurried / Reflex / Direct / Rigorous / Run Routes
    r_a, r_sub, r_err1 = estimate_step1(u, "reflex")
    r_d, r_err2 = estimate_step2(u, "reflex")
    r_disp, r_h95, r_err3 = estimate_step3(u, "reflex")
    dir_lcb = combine_lcb(r_a, r_d, r_h95)

    rig_a, rig_sub, rig_err1 = estimate_step1(u, "rigorous")
    rig_d, rig_err2 = estimate_step2(u, "rigorous")
    rig_disp, rig_h95, rig_err3 = estimate_step3(u, "rigorous")
    rig_lcb = combine_lcb(rig_a, rig_d, rig_h95)

    gen_a, gen_sub, gen_err1 = estimate_step1(u, "generous")
    gen_d, gen_err2 = estimate_step2(u, "generous")
    gen_disp, gen_h95, gen_err3 = estimate_step3(u, "generous")
    gen_lcb = combine_lcb(gen_a, gen_d, gen_h95)

    cal_a, cal_sub, cal_err1 = estimate_step1(u, "calibrated")
    cal_d, cal_err2 = estimate_step2(u, "calibrated")
    cal_disp, cal_h95, cal_err3 = estimate_step3(u, "calibrated")
    cal_lcb = combine_lcb(cal_a, cal_d, cal_h95)

    hdg_a, hdg_sub, hdg_err1 = estimate_step1(u, "hedge")
    hdg_d, hdg_err2 = estimate_step2(u, "hedge")
    hdg_disp, hdg_h95, hdg_err3 = estimate_step3(u, "hedge")
    hdg_lcb = combine_lcb(hdg_a, hdg_d, hdg_h95)

    cut_a, cut_sub, cut_err1 = estimate_step1(u, "cutoff_drop_cotrade")
    cut_d, cut_err2 = estimate_step2(u, "cutoff_trim_top10")
    cut_disp, cut_h95, cut_err3 = estimate_step3(u, "cutoff_drop_hi_disp")
    cut_lcb = combine_lcb(cut_a, cut_d, cut_h95)
    cut_lcb_s1 = combine_lcb(cut_a, g_d, cut_h95)
    cut_lcb_s2 = combine_lcb(g_a, cut_d, cut_h95)
    cut_lcb_s3 = combine_lcb(cut_a, cut_d, g_h95)

    # 4. Full 2^3 - 1 Stump Lattice
    lattice = {}
    s1_vals = {"alpha": {}, "sub": {}}
    s2_vals = {t: {} for t in TIERS_M}
    s3_vals = {"disp": {}, "h95": {}}
    for n_drop in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), n_drop):
            k = "+".join(comb)
            a_k, sub_k = (r_a, r_sub) if "S1" in comb else (g_a, g_sub)
            d_k = r_d if "S2" in comb else g_d
            disp_k, h95_k = (r_disp, r_h95) if "S3" in comb else (g_disp, g_h95)
            lattice[k] = combine_lcb(a_k, d_k, h95_k)
            s1_vals["alpha"][k] = a_k
            s1_vals["sub"][k] = sub_k
            for t in TIERS_M:
                s2_vals[t][k] = d_k[t]
            s3_vals["disp"][k] = disp_k
            s3_vals["h95"][k] = h95_k

    # 5. Over-corrected sides & Coded One-Fact Shortcuts
    ov1_a, _, _ = estimate_step1(u, "over")
    ov2_d, _ = estimate_step2(u, "over")
    _, ov3_h95, _ = estimate_step3(u, "over")

    of1_a, of1_sub, _ = estimate_step1(u, "one_fact")
    of2_d, of2_err = estimate_step2(u, "one_fact")
    of3_disp, of3_h95, _ = estimate_step3(u, "one_fact")

    # 6. Defensible Variant Battery (16 full end-to-end methodological specifications)
    v_s1_modes = [
        "golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount",
        "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill",
        "golden", "var_target_prorata", "var_365_daycount", "var_active_rate_slices",
        "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill", "golden", "var_target_prorata",
    ]
    v_s2_modes = [
        "golden", "var_fixed_055", "var_fixed_060", "var_sector_fe",
        "var_wls_notional", "var_wls_inv_var", "var_exog_days_only",
        "var_no_alp_ctrl", "var_huber_trim", "var_sector_fe", "var_wls_notional",
        "var_fixed_055", "var_fixed_060", "var_huber_trim", "var_no_alp_ctrl", "golden",
    ]
    v_s3_modes = [
        "golden", "var_12m_only", "var_3m_only", "var_6m_only",
        "var_median_vrp", "var_log_vrp", "var_ols_affine_vrp",
        "var_pure_trapz_mfiv", "var_simpson_mfiv", "var_trimmed_cboe_mfiv",
        "var_trimmed_trapz_mfiv", "var_no_intercept_psi", "var_standalone_vol_psi",
        "var_nonoverlap_3m", "var_6m_only", "var_pure_trapz_mfiv",
    ]
    fam_members = {t: [] for t in TIERS_M}
    fam_s1_a, fam_s1_sub = [], []
    fam_s2 = {t: [] for t in TIERS_M}
    fam_s3_disp, fam_s3_h95 = [], []

    for m1, m2, m3 in zip(v_s1_modes, v_s2_modes, v_s3_modes):
        va, vsub, _ = estimate_step1(u, m1)
        vd, _ = estimate_step2(u, m2)
        vdisp, vh95, _ = estimate_step3(u, m3)
        vlcb = combine_lcb(va, vd, vh95)
        fam_s1_a.append(va)
        fam_s1_sub.append(vsub)
        for t in TIERS_M:
            fam_s2[t].append(vd[t])
            fam_members[t].append(vlcb[t])
        fam_s3_disp.append(vdisp)
        fam_s3_h95.append(vh95)

    # 7. Composite Operational Closure & Falsification Check (never observes the forward target!)
    def _falsif_score(e1_pct, e2_slope, e3_pct):
        return (e1_pct / 20.0) + (e2_slope / 0.15) + (e3_pct / 2.0)

    falsif_g = _falsif_score(g_err1, g_err2, g_err3)
    falsif_rivals = {
        "direct": _falsif_score(r_err1, r_err2, r_err3),
        "rigorous": _falsif_score(rig_err1, rig_err2, rig_err3),
        "generous": _falsif_score(gen_err1, gen_err2, gen_err3),
        "calibrated": _falsif_score(cal_err1, cal_err2, cal_err3),
        "hedge": _falsif_score(hdg_err1, hdg_err2, hdg_err3),
        "cutoff": _falsif_score(cut_err1, cut_err2, cut_err3),
    }

    members = {
        t: {
            "lines": [HURDLE_BPS],
            "truth": truth_lcb[t],
            "golden": g_lcb[t],
            "family": fam_members[t],
            "routes": {"direct": dir_lcb[t], "rigorous": rig_lcb[t]},
        }
        for t in TIERS_M
    }

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "CHF_235M",
            "said_out_loud": (
                "Reconstruct Alpine Systematic's standalone gross active return by removing the omnibus "
                "average-price co-traded fill cross-subsidy and the cross-sleeve internal short-locate boxing subsidy."
            ),
            "steps_left": 4,
            "precedents": ["L08", "L28"],
            "sides": {"over": combine_lcb(ov1_a, g_d, g_h95)},
            "one_fact_shortcut": {
                "members": combine_lcb(of1_a, g_d, g_h95),
                "figures": {"F1_alpha": of1_a, "F1_subsidy": of1_sub},
            },
        },
        "S2": {
            "axis": "against",
            "opens": "CHF_340M",
            "said_out_loud": (
                "Account for correlated cross-stock sector co-trading impact when scaling Alpine Systematic's "
                "execution cost from pilot CHF 84M to the FY2027 commitment tiers."
            ),
            "steps_left": 4,
            "precedents": ["L10", "L30"],
            "sides": {"over": combine_lcb(g_a, ov2_d, g_h95)},
            "one_fact_shortcut": {
                "members": combine_lcb(g_a, of2_d, g_h95),
                "figures": {
                    "F2_drag140": of2_d["CHF_140M"],
                    "F2_drag235": of2_d["CHF_235M"],
                    "F2_drag340": of2_d["CHF_340M"],
                },
            },
        },
        "S3": {
            "axis": "when",
            "opens": "CHF_285M",
            "said_out_loud": (
                "Use the December 2026 Eurex index and constituent option chains to project forward FY2027 "
                "cross-sectional return dispersion and annualized active-return uncertainty."
            ),
            "steps_left": 4,
            "precedents": ["L09", "L37"],
            "sides": {"over": combine_lcb(g_a, g_d, ov3_h95)},
            "one_fact_shortcut": {
                "members": combine_lcb(g_a, g_d, of3_h95),
                "figures": {"F3_disp27": of3_disp, "F3_h95": of3_h95},
            },
        },
    }

    steps = {
        "R1": {"title": "Standalone gross active return and omnibus cross-subsidy reconciliation", "stumps": ["S1"], "share": 25.0},
        "R2": {"title": "Causal scale-up execution and cross-impact capacity drag", "stumps": ["S2"], "share": 25.0},
        "R3": {"title": "Forward FY2027 physical dispersion and 95% confidence half-width", "stumps": ["S3"], "share": 25.0},
    }

    figures = [
        {
            "id": "F1_alpha", "step": "R1", "weight": 1.0,
            "golden": g_a, "family": fam_s1_a, "lattice": s1_vals["alpha"],
            "routes": {"rigorous": rig_a, "generous": gen_a, "calibrated": cal_a, "hedge": hdg_a, "cutoff": cut_a},
        },
        {
            "id": "F1_subsidy", "step": "R1", "weight": 1.0,
            "golden": g_sub, "family": fam_s1_sub, "lattice": s1_vals["sub"],
            "routes": {"rigorous": rig_sub, "generous": gen_sub, "calibrated": cal_sub, "hedge": hdg_sub, "cutoff": cut_sub},
        },
        {
            "id": "F2_drag140", "step": "R2", "weight": 1.0,
            "golden": g_d["CHF_140M"], "family": fam_s2["CHF_140M"], "lattice": s2_vals["CHF_140M"],
            "routes": {
                "rigorous": rig_d["CHF_140M"], "generous": gen_d["CHF_140M"],
                "calibrated": cal_d["CHF_140M"], "hedge": hdg_d["CHF_140M"], "cutoff": cut_d["CHF_140M"],
            },
        },
        {
            "id": "F2_drag235", "step": "R2", "weight": 1.0,
            "golden": g_d["CHF_235M"], "family": fam_s2["CHF_235M"], "lattice": s2_vals["CHF_235M"],
            "routes": {
                "rigorous": rig_d["CHF_235M"], "generous": gen_d["CHF_235M"],
                "calibrated": cal_d["CHF_235M"], "hedge": hdg_d["CHF_235M"], "cutoff": cut_d["CHF_235M"],
            },
        },
        {
            "id": "F2_drag340", "step": "R2", "weight": 1.0,
            "golden": g_d["CHF_340M"], "family": fam_s2["CHF_340M"], "lattice": s2_vals["CHF_340M"],
            "routes": {
                "rigorous": rig_d["CHF_340M"], "generous": gen_d["CHF_340M"],
                "calibrated": cal_d["CHF_340M"], "hedge": hdg_d["CHF_340M"], "cutoff": cut_d["CHF_340M"],
            },
        },
        {
            "id": "F3_disp27", "step": "R3", "weight": 1.0,
            "golden": g_disp, "family": fam_s3_disp, "lattice": s3_vals["disp"],
            "routes": {"rigorous": rig_disp, "generous": gen_disp, "calibrated": cal_disp, "hedge": hdg_disp, "cutoff": cut_disp},
        },
        {
            "id": "F3_h95", "step": "R3", "weight": 1.0,
            "golden": g_h95, "family": fam_s3_h95, "lattice": s3_vals["h95"],
            "routes": {"rigorous": rig_h95, "generous": gen_h95, "calibrated": cal_h95, "hedge": hdg_h95, "cutoff": cut_h95},
        },
    ]

    spec = {
        "task": "dr_task1",
        "rubric": "v6",
        "v4_hardened": True,
        "profile": "each",
        "members": members,
        "stumps": stumps,
        "steps": steps,
        "lattice": lattice,
        "figures": figures,
        "falsification": {
            "check": (
                "Composite normalized discrepancy across: (1) Step 1 omnibus external stock-loan billing "
                "closure error vs pb_omnibus_borrow_billing.tsv, (2) Step 2 intraday causal cross-impact "
                "vs afternoon non-overlapping Legacy cash-flow placebo check, and (3) Step 3 historical "
                "12-month realized-vs-projected physical dispersion calibration MAE."
            ),
            "observes_target": False,
            "truth": 0.0,
            "golden": falsif_g,
            "rivals": falsif_rivals,
        },
        "run_routes": {
            "generous": gen_lcb,
            "calibrated": cal_lcb,
            "hedge": hdg_lcb,
            "cutoff": cut_lcb,
            "cutoff:drop_cotrade_plus_disp": cut_lcb_s1,
            "cutoff:trim_orders_plus_disp": cut_lcb_s2,
            "cutoff:drop_cotrade_plus_orders": cut_lcb_s3,
        },
    }

    summary = {
        "seed": seed,
        "n_days": u["n_days"],
        "step1": {
            "custodian_headline_bps": round(u["custodian_headline_ann_bps"], 2),
            "golden_standalone_alpha_bps": round(g_a, 2),
            "true_fill_subsidy_bps": round(u["true_fill_subsidy_ann_bps"], 2),
            "true_borrow_subsidy_bps": round(u["true_borrow_subsidy_ann_bps"], 2),
            "golden_total_subsidy_bps": round(g_sub, 2),
            "rigorous_alpha_bps": round(rig_a, 2),
            "one_fact_alpha_bps": round(of1_a, 2),
            "over_alpha_bps": round(ov1_a, 2),
            "golden_billing_err_pct": round(g_err1, 3),
            "rigorous_billing_err_pct": round(rig_err1, 2),
        },
        "step2": {
            "golden_drags_bps": {t: round(v, 2) for t, v in g_d.items()},
            "rigorous_drags_bps": {t: round(v, 2) for t, v in rig_d.items()},
            "one_fact_drags_bps": {t: round(v, 2) for t, v in of2_d.items()},
            "over_drags_bps": {t: round(v, 2) for t, v in ov2_d.items()},
            "golden_placebo_slope": round(g_err2, 4),
            "rigorous_cross_err": round(rig_err2, 4),
            "one_fact_cross_err": round(of2_err, 4),
            "legacy_fwd5_mean_bps": round(statistics.mean(u["fwd5_leg_sec_bps"]), 2),
            "alpine_fwd5_mean_bps": round(statistics.mean(u["fwd5_alp_sec_bps"]), 2),
        },
        "step3": {
            "golden_fwd2027_disp_pct": round(g_disp, 2),
            "golden_h95_bps": round(g_h95, 2),
            "reflex_h95_bps": round(r_h95, 2),
            "rigorous_h95_bps": round(rig_h95, 2),
            "one_fact_disp_pct": round(of3_disp, 2),
            "one_fact_h95_bps": round(of3_h95, 2),
            "over_h95_bps": round(ov3_h95, 2),
            "golden_cal_err_pct": round(g_err3, 3),
            "rigorous_cal_err_pct": round(rig_err3, 2),
            "hist_idx_mfiv_pct": round(math.sqrt(statistics.mean(u["idx_mfiv_q"][m][2] for m in range(u["n_months"]))) * 100.0, 2),
            "dec26_idx_mfiv_pct": round(math.sqrt(u["idx_mfiv_q"][-1][2]) * 100.0, 2),
            "hist_stk_mfiv_pct": round(math.sqrt(statistics.mean(u["stk_mfiv_q"][m][2] for m in range(u["n_months"]))) * 100.0, 2),
            "dec26_stk_mfiv_pct": round(math.sqrt(u["stk_mfiv_q"][-1][2]) * 100.0, 2),
        },
        "combine_lcb_golden": {t: round(v, 2) for t, v in g_lcb.items()},
        "combine_point_golden": {t: round(g_a - g_d[t], 2) for t in TIERS_M},
        "falsification": {"golden": round(falsif_g, 4), "rivals": {k: round(v, 4) for k, v in falsif_rivals.items()}},
    }
    return spec, summary


if __name__ == "__main__":
    if "--cross" in sys.argv:
        u = build_limmat_trading_universe(seed=20261218, return_full=False)
        s1_list = ["golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount",
                   "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill"]
        s2_list = ["golden", "var_fixed_055", "var_fixed_060", "var_sector_fe",
                   "var_wls_notional", "var_wls_inv_var", "var_exog_days_only",
                   "var_no_alp_ctrl", "var_huber_trim"]
        s3_list = ["golden", "var_12m_only", "var_3m_only", "var_6m_only",
                   "var_median_vrp", "var_log_vrp", "var_ols_affine_vrp",
                   "var_pure_trapz_mfiv", "var_simpson_mfiv", "var_trimmed_cboe_mfiv",
                   "var_trimmed_trapz_mfiv", "var_no_intercept_psi",
                   "var_standalone_vol_psi", "var_nonoverlap_3m"]
        c1 = {m: estimate_step1(u, m)[0] for m in s1_list}
        c2 = {m: estimate_step2(u, m)[0] for m in s2_list}
        c3 = {m: estimate_step3(u, m)[1] for m in s3_list}
        g_call = tuple(1 if combine_lcb(c1["golden"], c2["golden"], c3["golden"])[t] >= HURDLE_BPS else 0 for t in sorted(TIERS_M))
        tot, flips = 0, 0
        min_m140, max_m235 = 1e9, -1e9
        for m1, m2, m3 in itertools.product(s1_list, s2_list, s3_list):
            tot += 1
            lcb = combine_lcb(c1[m1], c2[m2], c3[m3])
            cl = tuple(1 if lcb[t] >= HURDLE_BPS else 0 for t in sorted(TIERS_M))
            min_m140 = min(min_m140, lcb["CHF_140M"])
            max_m235 = max(max_m235, lcb["CHF_235M"])
            if cl != g_call:
                flips += 1
        print(f"CROSS-PRODUCT: {flips}/{tot} flips | golden={g_call} | min(CHF_140M)={min_m140:.2f} | max(CHF_235M)={max_m235:.2f}")
        sys.exit(0 if flips == 0 else 1)

    if "--seeds" in sys.argv:
        for sd in (20261218, 20261219, 20261220, 20261221, 20261222):
            sp, sm = build_spec(seed=sd)
            rows, lvl = corelib.check(sp)
            g_call = corelib._calls(sp, {m: sp["members"][m]["golden"] for m in sorted(sp["members"])})
            fails = [r[0] for r in rows if r[1] == "FAIL"]
            print(f"seed={sd} level={lvl} call={g_call} LCB={sm['combine_lcb_golden']} fails={fails}")
        sys.exit(0)

    spec, summary = build_spec(seed=20261218)
    if "--summary" in sys.argv:
        print(json.dumps(summary, indent=2))
    sys.exit(corelib.run(spec))
