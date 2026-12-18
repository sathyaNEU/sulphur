#!/usr/bin/env python3
"""ag_task1 v7.5 core: Bennelong Systematic Equities Pty Ltd (Sydney, NSW, Australia; AUD).

ONE unified production-mirroring single-fund ASX 300 systematic market-neutral equity operations
engine (2022-01-04 to 2026-12-30, 1,264 regular ASX trading sessions, 258 organic ASX equities
with 218 seasoned full-history names, 22 IPO entries, 18 unbiased cash takeover exits, 7 stock
splits/consolidations, 39 dual-listed CHESS Depositary Interests across USD/GBP/NZD, 100%
stationary IID public ASX 300 market + 8 GICS sector + idiosyncratic daily stock returns with
ZERO fake autocorrelation and ZERO weight-aligned shock rigging, authentic ~6.1%/yr ASX dividend
yields with real ex-date price drops, cum-dividend shares[ex_t-1] entitlements, exact statutory
ITAA 1997 s.207-145 / former s.160APHO split-aware trade-driven FIFO tax lots verified to 0.0000 bps
by independent fill-by-fill replay with 0 contradictions across all lots including split-affected
lots, un-truncated short borrow windows, local-currency execution fills with ZERO leaked px_aud,
and 60 monthly audited Fund Admin NAV statements closing exact ex-date dividends, short-rebate
interest, stock-loan fees, AU_RESIDENT_SUPER manufactured franking cash debits, management fees,
and quarterly 20% performance fees to AUD 0.000000 from shipped files alone with ZERO 1A/1B backdoor).

Decision (multi_period_trajectory_or_timing / timing_or_schedule_choice, Shape 02):
  Forecast Bennelong ASX Market-Neutral Fund's four quarterly FY2027 volatility-targeted net excess
  returns (Q1_2027 through Q4_2027) against the contractual +195.0 bps/qtr IMA performance-fee
  crystallization hurdle under the FY2027 8.00% annualized (400.0 bps/qtr) volatility-targeting
  mandate (L_q = min(1.25, 400.0 / sigma_q), fixed management fee 37.5 bps/qtr):
      R_net_q = L_q * (alpha_cap + F_q) - 37.5

Three genuinely distinct, pair-test-independent analytical disciplines on ONE coupled single-fund
operational database (0 of 3 model_or_estimator_choice steps, ZERO planted model-selection contests,
ZERO OS-01..OS-55 closed strategies, ZERO guide:fx-hedges overlap, Level 5: 25 / 25 / 25 + 15 REC + 10 IF):
  Step 1 (reconciliation_or_entity_linkage | unmetered_component): Reconcile 2022-2026 baseline
      1.0x AUD capital-trading alpha (alpha_cap) and 5-year 1.0x-equivalent capital P&L bottom-up
      from daily holdings, home-exchange security prices, 39 ASX CDI share-conversion ratios
      (5:1, 10:1, 20:1) & daily RBA FX rates (USD, GBP, NZD), local-currency broker fills net of 75%
      RITC-adjusted GST brokerage, 7 splits, and 18 unbiased cash takeover exits, closing all 60
      audited monthly Fund Admin NAV statements (bundling ex-date cash dividends, short-rebate
      interest, stock-loan fees, resident-super manufactured franking cash debits, management fees,
      and quarterly 20% HWM performance fees) to < AUD 0.01 from shipped files alone.
  Step 2 (definition_or_measurement_judgment | turnover_not_stock_driver): Quantify contractual
      FY2027 quarterly 1.0x net franking-credit and manufactured-dividend carry (F_q across Q1..Q4)
      via bottom-up replay of split-aware trade-driven cum-dividend FIFO tax lots under Australia's
      statutory ATO 45-clear-day at-risk holding-period rule (ITAA 1997 s.207-145 / former s.160APHO,
      primary qualification window [acq_date, min(eval_end, ex_date + 45d)], deducting documented
      GICS sector-ETF risk-hedge windows) on long dividends and Macquarie Prime lender domicile
      (AU_RESIDENT_SUPER 30/70 vs OFFSHORE_EXEMPT 0%) manufactured franking on short ex-date borrows.
  Step 3 (attribution_or_causal_analysis | forward_window_structure_change): Project FY2027
      quarterly 1.0x active strategy volatility (sigma_q across Q1..Q4) for Bennelong's filed
      FY2027 quarterly target equity portfolios (bennelong_fy2027_target_weights.csv, transitioning
      from 2022-2026 strict GICS sector-neutrality to scheduled quarterly active GICS sector tilts
      in Q1/Q3 and year-end high-conviction concentration in Q4 while rotating near-neutral in Q2)
      directly across the 5-year 2022-2026 public ASX daily return matrix (R_t @ w_q / covariance).
"""
import collections
import datetime as dt
import itertools
import math
import os
import sys
import numpy as np
from sklearn.covariance import LedoitWolf
from sklearn.ensemble import HistGradientBoostingRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 7136

# Contractual IMA terms (pinned in ima_fee_addendum_2026.pdf & ic_year_end_minutes_2026_12.txt)
MANDATE_BASE_CAPITAL_M = 250.0     # AUD 250.0M single-fund contractual capital base
VOL_TARGET_QTR_BPS = 400.0         # 8.00% annualized target volatility (400 bps/qtr at 63 sessions/qtr)
MAX_GROSS_LEVERAGE = 1.25          # 1.25x contractual gross leverage cap
FIXED_MGMT_FEE_QTR_BPS = 37.5      # 1.50%/yr fixed management fee (37.5 bps/qtr)
HURDLE_QTR_BPS = 195.0             # +195.0 bps/qtr inclusive performance-fee crystallization hurdle
PERF_FEE_RATE = 0.20               # 20% quarterly performance fee over +195.0 bps hurdle (historical NAV)
QTR_TRADING_DAYS = 63
ATO_CLEAR_DAYS = 45                # Statutory ITAA 1997 s.207-145 / former s.160APHO clear at-risk days
AU_CORP_TAX_RATE = 0.30            # 30% corporate rate -> 30/70 franking gross-up
FRANKING_GROSSUP = AU_CORP_TAX_RATE / (1.0 - AU_CORP_TAX_RATE)
BROKERAGE_EX_GST_BPS = 4.20        # 4.20 bps institutional ASX execution brokerage ex-GST
GST_RATE = 0.10                    # 10% Australian GST
RITC_RECOVERY = 0.75               # 75% Reduced Input Tax Credit for Australian financial supplies
NET_BROKERAGE_BPS = BROKERAGE_EX_GST_BPS * (1.0 + GST_RATE * (1.0 - RITC_RECOVERY))  # 4.305 bps
STOCK_LOAN_FEE_ANN_BPS = 42.0      # 42 bps/yr GC ASX prime-broker borrow fee on short book
SHORT_REBATE_SPREAD_PCT = 1.50     # Macquarie Prime pays RBA cash rate minus 150 bps on AUD short cash proceeds

QUARTERS_2027 = ("Q1_2027", "Q2_2027", "Q3_2027", "Q4_2027")
LENDER_POOL = [
    ("PB_SUPER_VIC", "AU_RESIDENT_SUPER"),
    ("PB_SUPER_NSW", "AU_RESIDENT_SUPER"),
    ("PB_SUPER_QLD", "AU_RESIDENT_SUPER"),
    ("PB_SUPER_FED", "AU_RESIDENT_SUPER"),
    ("PB_OFF_SG", "OFFSHORE_EXEMPT"),
    ("PB_OFF_UK", "OFFSHORE_EXEMPT"),
    ("PB_OFF_US", "OFFSHORE_EXEMPT"),
]

# Authentic public ASX 300 GICS sector annual factor volatilities (stationary across all 4 quarters!)
SECTOR_ANN_VOL = {
    "Materials": 0.235,                # ASX iron ore / lithium / gold miners
    "Energy": 0.245,                   # ASX LNG / coal / oil producers
    "Information Technology": 0.250,   # ASX tech / software
    "Financials": 0.165,               # ASX major banks & insurers
    "Health Care": 0.160,
    "Consumer Discretionary": 0.170,
    "Industrials": 0.145,
    "Consumer Staples": 0.135,
}


def build_asx_calendar(start_year=2022, end_year=2026):
    """Build authentic ASX regular trading calendar (excluding NSW/Australian public holidays)."""
    easter_holidays = {
        dt.date(2022, 4, 15), dt.date(2022, 4, 18),
        dt.date(2023, 4, 7),  dt.date(2023, 4, 10),
        dt.date(2024, 3, 29), dt.date(2024, 4, 1),
        dt.date(2025, 4, 18), dt.date(2025, 4, 21),
        dt.date(2026, 4, 3),  dt.date(2026, 4, 6),
    }
    fixed_holidays = set(easter_holidays)
    for yr in range(start_year, end_year + 1):
        ny = dt.date(yr, 1, 1)
        fixed_holidays.add(dt.date(yr, 1, 3) if ny.weekday() == 5 else (dt.date(yr, 1, 2) if ny.weekday() == 6 else ny))
        ad = dt.date(yr, 1, 26)
        fixed_holidays.add(dt.date(yr, 1, 28) if ad.weekday() == 5 else (dt.date(yr, 1, 27) if ad.weekday() == 6 else ad))
        az = dt.date(yr, 4, 25)
        if az.weekday() < 5:
            fixed_holidays.add(az)
        jun1 = dt.date(yr, 6, 1)
        first_mon = 1 + (7 - jun1.weekday()) % 7
        fixed_holidays.add(dt.date(yr, 6, first_mon + 7))
        xmas = dt.date(yr, 12, 25)
        box = dt.date(yr, 12, 26)
        if xmas.weekday() == 5:
            fixed_holidays.update([dt.date(yr, 12, 27), dt.date(yr, 12, 28)])
        elif xmas.weekday() == 6:
            fixed_holidays.update([dt.date(yr, 12, 26), dt.date(yr, 12, 27)])
        elif box.weekday() == 5:
            fixed_holidays.update([xmas, dt.date(yr, 12, 28)])
        else:
            fixed_holidays.update([xmas, box])

    dates = []
    cur = dt.date(start_year, 1, 1)
    end = dt.date(end_year, 12, 31)
    while cur <= end:
        if cur.weekday() < 5 and cur not in fixed_holidays and cur != dt.date(2026, 12, 31):
            dates.append(cur)
        cur += dt.timedelta(days=1)
    return dates


def _generate_organic_asx_universe(rng, n_stocks=258, T=1264):
    """Generate 258 organic ASX equities with realistic CDI/dual-listings, dividend payers, IPOs, and exits."""
    consonants = "BCDFGHJKLMNPQRSTVWXZ"
    vowels = "AEIOU"
    reserved = {
        "ASX", "RBA", "AUD", "ATO", "ETF", "USD", "NZD", "GBP",
        "BHP", "CBA", "NAB", "ANZ", "WBC", "CSL", "RIO", "TLS", "WOW", "WES", "MQG",
        "RMD", "JHX", "SQ2", "NEM", "AMC", "FPH", "XRO", "AIA",
    }
    codes = []
    seen = set(reserved)
    while len(codes) < n_stocks:
        pat = int(rng.integers(0, 4))
        if pat == 0:
            c = rng.choice(list(consonants)) + rng.choice(list(vowels)) + rng.choice(list(consonants))
        elif pat == 1:
            c = rng.choice(list(consonants)) + rng.choice(list(consonants)) + rng.choice(list(vowels))
        elif pat == 2:
            c = rng.choice(list(vowels)) + rng.choice(list(consonants)) + rng.choice(list(consonants))
        else:
            c = "".join(rng.choice(list(consonants), size=3))
        if c not in seen:
            seen.add(c)
            codes.append(c)

    sectors = [
        "Financials", "Materials", "Industrials", "Health Care",
        "Consumer Staples", "Consumer Discretionary", "Energy", "Information Technology",
    ]
    sec_probs = [0.21, 0.22, 0.14, 0.10, 0.08, 0.09, 0.09, 0.07]

    cdi_idxs = set(rng.choice(np.arange(n_stocks), size=39, replace=False).tolist())
    life_pool = rng.choice(np.arange(n_stocks), size=40, replace=False)
    ipo_idxs = set(life_pool[:22].tolist())
    exit_idxs = set(life_pool[22:].tolist())

    stocks = []
    for idx, code in enumerate(codes):
        sector = str(rng.choice(sectors, p=sec_probs))
        is_cdi = idx in cdi_idxs
        if is_cdi:
            home_ccy = str(rng.choice(["USD", "GBP", "NZD"], p=[0.54, 0.23, 0.23]))
            if home_ccy == "USD":
                home_exch = "NYSE"
                cdi_ratio = float(rng.choice([5.0, 10.0, 20.0], p=[0.25, 0.55, 0.20]))
                init_aud_px = float(np.clip(np.round(rng.lognormal(math.log(19.5), 0.52), 2), 4.50, 95.00))
            elif home_ccy == "GBP":
                home_exch = "LSE"
                cdi_ratio = float(rng.choice([5.0, 10.0], p=[0.45, 0.55]))
                init_aud_px = float(np.clip(np.round(rng.lognormal(math.log(14.0), 0.48), 2), 3.80, 68.00))
            else:
                home_exch = "NZX"
                cdi_ratio = 1.0
                init_aud_px = float(np.clip(np.round(rng.lognormal(math.log(11.5), 0.50), 2), 2.80, 54.00))
            home_ticker = f"{code}.{home_exch[:2]}"
        else:
            home_ccy = "AUD"
            home_exch = "ASX"
            cdi_ratio = 1.0
            init_aud_px = float(np.clip(np.round(rng.lognormal(math.log(14.5), 0.72), 2), 1.65, 138.00))
            home_ticker = f"{code}.AX"

        # Authentic Australian ASX dividend prevalence (~84% of ASX 300; high franking payout culture)
        div_p = 0.94 if sector in ("Financials", "Consumer Staples", "Energy", "Materials") else (
            0.82 if sector in ("Industrials", "Consumer Discretionary") else 0.52
        )
        is_div_payer = bool(rng.random() < div_p)
        off_cycle = bool(rng.random() < (0.46 if sector == "Financials" else 0.25))
        if is_div_payer:
            if home_ccy != "AUD":
                frank_pct = float(rng.choice([0.00, 0.25, 0.50], p=[0.50, 0.25, 0.25]))
            elif sector in ("Financials", "Consumer Staples", "Materials"):
                frank_pct = float(rng.choice([0.80, 0.90, 1.00], p=[0.08, 0.12, 0.80]))
            elif sector == "Energy":
                frank_pct = float(rng.choice([0.70, 0.85, 1.00], p=[0.12, 0.20, 0.68]))
            else:
                frank_pct = float(rng.choice([0.50, 0.75, 0.90, 1.00], p=[0.10, 0.15, 0.20, 0.55]))
            base_y = 0.068 if sector in ("Financials", "Materials", "Energy") else 0.054
            ann_div_yield = float(np.clip(rng.normal(base_y, 0.009), 0.032, 0.084))
        else:
            frank_pct = 0.0
            ann_div_yield = 0.0

        start_day = int(rng.integers(55, T - 220)) if idx in ipo_idxs else 0
        end_day = int(rng.integers(240, T - 50)) if idx in exit_idxs else (T - 1)
        isin_pfx = {"AUD": "AU", "USD": "US", "GBP": "GB", "NZD": "NZ"}[home_ccy]
        isin = f"{isin_pfx}00000{idx:03d}{code[:2]}"
        stocks.append({
            "idx": idx,
            "asx_code": code,
            "home_ticker": home_ticker,
            "isin_id": isin,
            "gics_sector": sector,
            "is_cdi": is_cdi,
            "home_ccy": home_ccy,
            "home_exch": home_exch,
            "cdi_ratio": cdi_ratio,
            "init_aud_px": init_aud_px,
            "is_div_payer": is_div_payer,
            "off_cycle": off_cycle,
            "frank_pct": frank_pct,
            "ann_div_yield": ann_div_yield,
            "start_day": start_day,
            "end_day": end_day,
            "beta_asx": float(np.clip(rng.normal(1.0, 0.24), 0.45, 1.65)),
        })
    return stocks


def _ato_primary_clear_days(acq_d, ex_d, disp_d, as_of_date, windows):
    """Exact statutory ITAA 1997 s.207-145 / former s.160APHO primary qualification clear at-risk days.

    Primary qualification window ends at qual_end = min(eval_end, ex_d + 45 calendar days).
    Acquisition date is always excluded; disposal date is excluded whenever disposed on or before qual_end.
    Any documented GICS sector-ETF risk-hedge days overlapping [lo, hi] are deducted.
    """
    eval_end = disp_d if disp_d is not None else as_of_date
    qual_cap = ex_d + dt.timedelta(days=ATO_CLEAR_DAYS)
    qual_end = min(eval_end, qual_cap)
    excl_end = (disp_d is not None) and (disp_d <= qual_cap)
    lo = acq_d + dt.timedelta(days=1)
    hi = (qual_end - dt.timedelta(days=1)) if excl_end else qual_end
    if hi < lo:
        return 0, 0, max(0, (eval_end - acq_d).days)
    span_days = (hi - lo).days + 1
    hedged = 0
    for w_start, w_end in (windows or []):
        s = max(lo, w_start)
        e = min(hi, w_end)
        if e >= s:
            hedged += (e - s).days + 1
    clear_days = max(0, span_days - hedged)
    gross_cal = (eval_end - acq_d).days
    return int(clear_days), int(hedged), int(gross_cal)


def _independent_fill_fifo_replay(w):
    """Completely independent fill-by-fill FIFO replay verifying 0.0000 bps Step 2 discrepancy."""
    T = len(w["dates"])
    N = len(w["stocks"])
    dates = w["dates"]
    as_of_date = dt.date(2026, 12, 30)

    fills_by_day = collections.defaultdict(list)
    for f in w["fills"]:
        fills_by_day[(f["day_idx"], f["stock_idx"])].append(f["signed_shares"])
    split_by_day = {(ca["eff_day_idx"], ca["stock_idx"]): ca["share_ratio"]
                    for ca in w["corp_actions"] if ca["ca_type"] != "CASH_TAKEOVER_EXIT"}
    takeover_by_day = {(ca["eff_day_idx"], ca["stock_idx"])
                       for ca in w["corp_actions"] if ca["ca_type"] == "CASH_TAKEOVER_EXIT"}
    divs_by_day = {(d["ex_day_idx"], d["stock_idx"]): d for d in w["div_events"]}

    queues = [collections.deque() for _ in range(N)]
    cur_sh = np.zeros(N, dtype=np.int64)
    for i in range(N):
        sh0 = int(w["shares"][0, i])
        cur_sh[i] = sh0
        if sh0 > 0:
            queues[i].append([0, sh0, []])

    replayed_tranches = collections.defaultdict(list)

    for t in range(1, T):
        for i in range(N):
            # 1. BEFORE day t's trades/splits: cum-dividend ex-date entitlement on shares[t - 1]!
            if (t, i) in divs_by_day and cur_sh[i] > 0:
                div_id = divs_by_day[(t, i)]["div_id"]
                assert sum(q[1] for q in queues[i]) == cur_sh[i]
                for q_ent in queues[i]:
                    q_ent[2].append((div_id, q_ent[1]))

            # 2. Takeover exit closes all open lots at day t (uses orig_sh!)
            if (t, i) in takeover_by_day:
                while queues[i]:
                    acq_d, _, tags = queues[i].popleft()
                    for div_id, orig_sh in tags:
                        replayed_tranches[div_id].append((acq_d, t, orig_sh))
                cur_sh[i] = 0
                continue

            # 3. Stock split / reverse consolidation scales open lots
            if (t, i) in split_by_day and cur_sh[i] != 0:
                sm = split_by_day[(t, i)]
                sh_adj = int(round(cur_sh[i] * sm))
                if cur_sh[i] > 0 and queues[i]:
                    for q_ent in queues[i]:
                        q_ent[1] = max(1, int(round(q_ent[1] * sm)))
                    diff_sp = sh_adj - sum(q[1] for q in queues[i])
                    if diff_sp != 0:
                        queues[i][-1][1] = max(1, queues[i][-1][1] + diff_sp)
                cur_sh[i] = sh_adj

            # 4. Execute day t's broker fills
            net_fill = sum(fills_by_day.get((t, i), []))
            if net_fill != 0:
                sh_prev = int(cur_sh[i])
                sh_new = sh_prev + net_fill
                if sh_prev > 0 and sh_new > sh_prev:
                    queues[i].append([t, sh_new - sh_prev, []])
                elif sh_prev > 0 and sh_new < sh_prev:
                    to_sell = sh_prev - max(sh_new, 0)
                    while to_sell > 0 and queues[i]:
                        head = queues[i][0]
                        if head[1] <= to_sell:
                            to_sell -= head[1]
                            acq_d, _, tags = queues[i].popleft()
                            for div_id, orig_sh in tags:
                                replayed_tranches[div_id].append((acq_d, t, orig_sh))
                        else:
                            frac = to_sell / float(head[1])
                            head[1] -= to_sell
                            new_tags = []
                            for div_id, orig_sh in head[2]:
                                sold_orig = int(round(orig_sh * frac))
                                sold_orig = max(1, min(orig_sh - 1, sold_orig)) if orig_sh > 1 else orig_sh
                                rem_orig = orig_sh - sold_orig
                                if sold_orig > 0:
                                    replayed_tranches[div_id].append((head[0], t, sold_orig))
                                if rem_orig > 0:
                                    new_tags.append((div_id, rem_orig))
                            head[2] = new_tags
                            to_sell = 0
                elif sh_prev <= 0 and sh_new > 0:
                    queues[i].clear()
                    queues[i].append([t, sh_new, []])
                elif sh_new <= 0:
                    while queues[i]:
                        acq_d, _, tags = queues[i].popleft()
                        for div_id, orig_sh in tags:
                            replayed_tranches[div_id].append((acq_d, t, orig_sh))
                cur_sh[i] = sh_new

    for i in range(N):
        while queues[i]:
            acq_d, _, tags = queues[i].popleft()
            for div_id, orig_sh in tags:
                replayed_tranches[div_id].append((acq_d, None, orig_sh))

    div_lookup = {d["div_id"]: d for d in w["div_events"]}
    by_yr_q = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    for div_id, tranches in replayed_tranches.items():
        dv = div_lookup[div_id]
        sec_wins = w["sector_hedge_windows"][dv["gics_sector"]]
        ex_d = dates[dv["ex_day_idx"]]
        for acq_idx, disp_idx, l_sh in tranches:
            acq_d = dates[acq_idx]
            disp_d = dates[disp_idx] if disp_idx is not None else None
            clear_d, _, _ = _ato_primary_clear_days(acq_d, ex_d, disp_d, as_of_date, sec_wins)
            elig = clear_d >= ATO_CLEAR_DAYS
            val_aud = l_sh * (dv["cash_div_ps_aud"] + (dv["frank_credit_ps_aud"] if elig else 0.0))
            by_yr_q[(dv["year"], dv["quarter_num"])] += val_aud / 1e6
    for lr in w["lot_records"]:
        if lr["side"] == "SHORT":
            val_aud = lr["cash_div_aud"] + (lr["gross_frank_aud"] if lr["lender_domicile"] == "AU_RESIDENT_SUPER" else 0.0)
            by_yr_q[(lr["year"], lr["quarter_num"])] += val_aud / 1e6
    return {qk: float(np.mean([by_yr_q[(yr, qn)] for yr in range(2022, 2027)]))
            for qn, qk in enumerate(QUARTERS_2027, start=1)}


def _build_fy2027_target_weights(rng, stocks, T, sec_names, stock_sec_idx, stock_betas):
    """Build Bennelong's approved FY2027 quarterly target equity portfolios (dollar-neutral, beta-neutral).

    Uses seasoned full-history ASX 300 constituents (start_day == 0 and end_day == T - 1) so every
    target stock has complete 5-year price history (zero NaN/missing-history covariance ambiguity).
    - Q1_2027: broad 114-stock active book with scheduled Materials/Energy vs Financials/Staples tilt
    - Q2_2027: broad 94-stock near-sector-neutral book (lowest active portfolio risk!)
    - Q3_2027: broad 112-stock active book with moderate Materials/Energy vs Industrials/Health Care tilt
    - Q4_2027: concentrated 54-stock year-end high-conviction sector-neutral book (matches historical Q4 concentration!)
    """
    N = len(stocks)
    seasoned = np.array([i for i, s in enumerate(stocks) if s["start_day"] == 0 and s["end_day"] == T - 1], dtype=int)
    sec_to_i = {nm: idx for idx, nm in enumerate(sec_names)}

    # Scheduled quarterly GICS sector active net-weight targets (sum to 0.0 across all 8 sectors, gross weight = 2.0)
    sec_tilt_targets = {
        "Q1_2027": {
            "Materials": +0.22, "Energy": +0.13, "Information Technology": +0.06,
            "Financials": -0.17, "Consumer Staples": -0.11, "Industrials": -0.08,
            "Health Care": -0.05, "Consumer Discretionary": 0.00,
        },
        "Q2_2027": {
            "Materials": +0.02, "Energy": -0.02, "Information Technology": +0.01,
            "Financials": -0.02, "Consumer Staples": +0.02, "Industrials": -0.01,
            "Health Care": +0.01, "Consumer Discretionary": -0.01,
        },
        "Q3_2027": {
            "Materials": +0.18, "Energy": +0.11, "Information Technology": +0.04,
            "Financials": -0.09, "Consumer Staples": -0.08, "Industrials": -0.09,
            "Health Care": -0.07, "Consumer Discretionary": 0.00,
        },
        "Q4_2027": {nm: 0.0 for nm in sec_names},
    }
    # Organic non-round active name counts per quarter (374 total stock-quarter target weights)
    n_names_q = {"Q1_2027": 114, "Q2_2027": 94, "Q3_2027": 112, "Q4_2027": 54}

    target_w = {}
    target_rows = []
    for qk in QUARTERS_2027:
        k_n = n_names_q[qk]
        min_sec = 5 if qk == "Q4_2027" else 6
        chosen = []
        by_sec = {s_i: [int(i) for i in seasoned if stock_sec_idx[i] == s_i] for s_i in range(len(sec_names))}
        for s_i in range(len(sec_names)):
            pool = by_sec[s_i]
            n_pick = max(min_sec, int(round(k_n * len(pool) / float(len(seasoned)))))
            n_pick = min(len(pool), n_pick)
            chosen.extend(rng.choice(pool, size=n_pick, replace=False).tolist())
        chosen_set = set(chosen)
        rem_pool = [int(i) for i in seasoned if int(i) not in chosen_set]
        if len(chosen) < k_n:
            chosen.extend(rng.choice(rem_pool, size=k_n - len(chosen), replace=False).tolist())
        elif len(chosen) > k_n:
            rng.shuffle(chosen)
            trimmed = []
            sec_cnt = collections.Counter(int(stock_sec_idx[i]) for i in chosen)
            to_drop = len(chosen) - k_n
            for idx_c in chosen:
                if to_drop > 0 and sec_cnt[int(stock_sec_idx[idx_c])] > min_sec:
                    sec_cnt[int(stock_sec_idx[idx_c])] -= 1
                    to_drop -= 1
                    continue
                trimmed.append(idx_c)
            chosen = trimmed[:k_n]
        assert len(chosen) == k_n, f"Target weight trim mismatch for {qk}: {len(chosen)} != {k_n}"
        chosen = sorted(chosen)
        m = len(chosen)

        # Build exact dollar-neutral, beta-neutral, target-sector-tilt active weight vector w_q (gross |w| = 2.0, bounded |w_i|)
        z = np.clip(rng.normal(0.0, 1.0, m), -1.6, 1.6)
        A_rows = [np.ones(m), stock_betas[chosen]]
        b_vals = [0.0, 0.0]
        tilts = sec_tilt_targets[qk]
        for s_nm in sec_names[:-1]:
            s_i = sec_to_i[s_nm]
            A_rows.append((stock_sec_idx[chosen] == s_i).astype(float))
            b_vals.append(tilts[s_nm])
        A = np.vstack(A_rows)
        b = np.array(b_vals, dtype=float)
        # Pseudo-inverse exact constraint solution + smooth bounded null-space dispersion
        A_pinv = np.linalg.pinv(A)
        w_min = A_pinv @ b
        P_null = np.eye(m) - A_pinv @ A
        z_null = P_null @ z
        # Cap any outlier null-space entry cleanly via repeated projection so single-name weight stays realistic!
        cap_w = 0.065 if qk == "Q4_2027" else 0.042
        for _ in range(15):
            lo_s, hi_s = 0.0, 20.0
            for _ in range(50):
                mid = 0.5 * (lo_s + hi_s)
                if float(np.sum(np.abs(w_min + mid * z_null))) < 2.0:
                    lo_s = mid
                else:
                    hi_s = mid
            w_sub = w_min + 0.5 * (lo_s + hi_s) * z_null
            if float(np.max(np.abs(w_sub))) <= cap_w:
                break
            w_clipped = np.clip(w_sub, -cap_w, cap_w)
            z_null = P_null @ (w_clipped - w_min)
        # Final exact constraint + gross = 2.0 normalization
        lo_s, hi_s = 0.0, 20.0
        for _ in range(60):
            mid = 0.5 * (lo_s + hi_s)
            if float(np.sum(np.abs(w_min + mid * z_null))) < 2.0:
                lo_s = mid
            else:
                hi_s = mid
        w_sub = w_min + 0.5 * (lo_s + hi_s) * z_null
        w_full = np.zeros(N, dtype=float)
        w_full[chosen] = w_sub
        target_w[qk] = w_full

        for loc_i, s_idx in enumerate(chosen):
            st = stocks[s_idx]
            target_rows.append({
                "forecast_quarter": qk,
                "stock_idx": s_idx,
                "asx_code": st["asx_code"],
                "isin_id": st["isin_id"],
                "gics_sector": st["gics_sector"],
                "target_weight_1x": round(float(w_sub[loc_i]), 8),
            })

    return target_w, target_rows


def simulate_bennelong_fund(seed=SEED, run_assertions=True):
    """ONE coupled production-mirroring Bennelong ASX Market-Neutral Fund engine (2022-2026)."""
    rng = np.random.default_rng(seed)
    dates = build_asx_calendar(2022, 2026)
    T = len(dates)  # 1,264 authentic regular ASX sessions
    date_strs = [d.isoformat() for d in dates]
    quarters = [f"{d.year}-Q{(d.month - 1) // 3 + 1}" for d in dates]
    months = [f"{d.year}-{d.month:02d}" for d in dates]
    q_labels = sorted(set(quarters))
    m_labels = sorted(set(months))
    q_to_idx = {q: i for i, q in enumerate(q_labels)}
    m_to_idx = {m: i for i, m in enumerate(m_labels)}
    day_q = np.array([q_to_idx[q] for q in quarters], dtype=int)
    day_m = np.array([m_to_idx[m] for m in months], dtype=int)
    day_yr = np.array([d.year for d in dates], dtype=int)
    day_qnum = np.array([(d.month - 1) // 3 + 1 for d in dates], dtype=int)

    stocks = _generate_organic_asx_universe(rng, n_stocks=258, T=T)
    N = len(stocks)
    sec_names = sorted({s["gics_sector"] for s in stocks})
    sec_to_i = {nm: i for i, nm in enumerate(sec_names)}
    stock_sec_idx = np.array([sec_to_i[s["gics_sector"]] for s in stocks], dtype=int)
    stock_betas = np.array([s["beta_asx"] for s in stocks], dtype=float)
    stock_ccys = [s["home_ccy"] for s in stocks]

    # -----------------------------------------------------------------------
    # 1. Daily RBA FX rates & RBA cash rate
    # -----------------------------------------------------------------------
    fx_to_aud = {
        "AUD": np.ones(T, dtype=float),
        "USD": np.empty(T, dtype=float),
        "GBP": np.empty(T, dtype=float),
        "NZD": np.empty(T, dtype=float),
    }
    fx_specs = [("USD", 1.385, 0.00011, 0.0062, 1.32, 1.66),
                ("GBP", 1.865, 0.00009, 0.0058, 1.72, 2.08),
                ("NZD", 0.942, -0.00002, 0.0031, 0.88, 0.99)]
    for ccy, x0, drift, vol, lo, hi in fx_specs:
        arr = np.empty(T, dtype=float)
        arr[0] = x0
        for t in range(1, T):
            arr[t] = float(np.clip(arr[t - 1] * math.exp(drift + rng.normal(0.0, vol)), lo, hi))
        fx_to_aud[ccy] = np.round(arr, 5)

    rba_knots = np.array([
        0.10, 0.85, 2.35, 3.10, 3.60, 4.10, 4.10, 4.35, 4.35, 4.35,
        4.35, 4.35, 4.10, 3.85, 3.85, 3.60, 3.60, 3.60, 3.60, 3.60,
    ])
    rba_cash_daily = np.array([rba_knots[qi] for qi in day_q], dtype=float)

    # -----------------------------------------------------------------------
    # 2. Active lifecycle mask, 7 stock splits, & Organic ASX Ex-Dividend Calendar
    # -----------------------------------------------------------------------
    active_mask = np.zeros((T, N), dtype=bool)
    for i, st in enumerate(stocks):
        active_mask[st["start_day"]:st["end_day"] + 1, i] = True

    corp_actions = []
    split_mult = np.ones((T, N), dtype=float)
    split_cands = [s["idx"] for s in stocks if s["start_day"] == 0 and s["end_day"] == T - 1]
    split_idxs = rng.choice(split_cands, size=7, replace=False)
    for k_sp, s_i in enumerate(split_idxs):
        eff_t = int(rng.integers(120, T - 80))
        ratio = float(rng.choice([2.0, 3.0, 4.0, 0.20, 0.25]))
        split_mult[eff_t, s_i] = ratio
        corp_actions.append({
            "ca_id": f"CA-{dates[eff_t].year}-{2001 + k_sp}",
            "eff_day_idx": eff_t,
            "eff_date": date_strs[eff_t],
            "stock_idx": int(s_i),
            "asx_code": stocks[s_i]["asx_code"],
            "isin_id": stocks[s_i]["isin_id"],
            "ca_type": "STOCK_SPLIT" if ratio > 1.0 else "REVERSE_CONSOLIDATION",
            "share_ratio": ratio,
            "cash_boot_ps_aud": 0.0,
        })

    sched_divs = {}
    for yr in range(2022, 2027):
        yr_days = [i for i, d in enumerate(dates) if d.year == yr]
        by_q_days = {q: [i for i in yr_days if day_qnum[i] == q] for q in (1, 2, 3, 4)}
        for st in stocks:
            s_i = st["idx"]
            if not st["is_div_payer"]:
                continue
            pay_qs = [(2, 0.65), (4, 0.35)] if st["off_cycle"] else [(1, 0.37), (3, 0.63)]
            for qnum, q_wt in pay_qs:
                if rng.random() < 0.03:
                    continue
                cands = by_q_days[qnum]
                ex_t = int(rng.choice(cands[10:55] if qnum in (1, 3) else cands[8:52]))
                if ex_t <= st["start_day"] + 6 or ex_t >= st["end_day"] - 6 or ex_t >= T - 2 or split_mult[ex_t, s_i] != 1.0:
                    continue
                is_special = bool(rng.random() < 0.04)
                mult_sp = float(rng.uniform(1.12, 1.25)) if is_special else 1.0
                div_rate = float(np.clip(st["ann_div_yield"] * q_wt * rng.uniform(0.93, 1.07) * mult_sp, 0.008, 0.056))
                pay_offset = int(rng.integers(21, 35))
                sched_divs[(ex_t, s_i)] = {
                    "yr": yr, "qnum": qnum, "q_idx": (yr - 2022) * 4 + (qnum - 1),
                    "div_rate": div_rate, "is_special": is_special, "pay_offset": pay_offset,
                }

    upcoming_ex_rate = np.zeros((T, N), dtype=float)
    for (ex_t, s_i), dv in sched_divs.items():
        w_start = max(0, ((ex_t - 1) // 10) * 10)
        w_end = min(T, w_start + 10)
        upcoming_ex_rate[w_start:w_end, s_i] += dv["div_rate"]

    # -----------------------------------------------------------------------
    # 3. 2022-2026 Historical Sector-Neutral Live Portfolio Weights
    #    (Broad ~125-name book in Q1-Q3, concentrated ~46-name year-end book in Q4)
    #    & Approved FY2027 Target Portfolio Weights (bennelong_fy2027_target_weights.csv)
    # -----------------------------------------------------------------------
    stock_div_yield = np.array([s["ann_div_yield"] for s in stocks], dtype=float)
    stock_frank_yield = np.array([s["ann_div_yield"] * s["frank_pct"] for s in stocks], dtype=float)
    off_div_vec = np.array([s["ann_div_yield"] if s["off_cycle"] else 0.0 for s in stocks], dtype=float)
    off_frank_vec = np.array([s["ann_div_yield"] * s["frank_pct"] if s["off_cycle"] else 0.0 for s in stocks], dtype=float)

    L_hist = np.empty(T, dtype=float)
    L_hist[0] = 1.44
    for t in range(1, T):
        L_target_t = 1.38 if day_qnum[t] in (1, 3) else 1.50
        L_hist[t] = float(np.clip(0.95 * L_hist[t - 1] + 0.05 * L_target_t + rng.normal(0.0, 0.008), 1.24, 1.64))

    w_1x_target = np.zeros((T, N), dtype=float)
    core_sig = rng.normal(0.0, 1.0, N)
    fast_sig = rng.normal(0.0, 1.0, N)

    def _neutralize_sector_neutral(sc_raw, act_mask, gross_scale, ex_vec=None):
        """Strict 2022-2026 dollar-neutral, beta-neutral, GICS sector-neutral, dividend-neutral weights."""
        act_idx = np.where(act_mask)[0]
        m = len(act_idx)
        cols = [
            np.ones(m),
            stock_betas[act_idx],
            stock_div_yield[act_idx],
            stock_frank_yield[act_idx],
            off_div_vec[act_idx],
            off_frank_vec[act_idx],
        ]
        # Strict GICS sector neutrality across all 8 sectors (7 indicators; 8th pinned by sum=0)
        for s_i in range(len(sec_names) - 1):
            col_s = (stock_sec_idx[act_idx] == s_i).astype(float)
            if float(np.sum(col_s)) > 0:
                cols.append(col_s)
        if ex_vec is not None and float(np.sum(ex_vec[act_idx])) > 1e-6:
            cols.append(ex_vec[act_idx])
        F_neut = np.column_stack(cols)
        sc_c = np.clip(sc_raw[act_idx], -2.2, 2.2)
        coef = np.linalg.lstsq(F_neut, sc_c, rcond=None)[0]
        sc_n = sc_c - F_neut @ coef
        g = float(np.sum(np.abs(sc_n)))
        out_w = np.zeros(N, dtype=float)
        if g > 1e-9:
            out_w[act_idx] = gross_scale * sc_n / g
        return out_w

    # Concentrated ~54-name subset rotated each Q4 (authentic year-end high-conviction sleeve, strictly sector-neutral)
    q4_subset_by_yr = {}
    for yr in range(2022, 2027):
        q4_days = [t for t in range(T) if day_yr[t] == yr and day_qnum[t] == 4]
        act_q4 = [i for i in range(N) if active_mask[q4_days[0], i] and active_mask[q4_days[-1], i]]
        sub = []
        for s_i in range(len(sec_names)):
            p = [i for i in act_q4 if stock_sec_idx[i] == s_i]
            sub.extend(rng.choice(p, size=min(len(p), max(4, int(round(54 * len(p) / len(act_q4))))), replace=False).tolist())
        q4_subset_by_yr[yr] = set(sub)

    core_w = np.zeros(N, dtype=float)
    fast_w = np.zeros(N, dtype=float)
    for t in range(T):
        act = active_mask[t].copy()
        if day_qnum[t] == 4:
            q4_mask = np.zeros(N, dtype=bool)
            for idx_q in q4_subset_by_yr[int(day_yr[t])]:
                q4_mask[idx_q] = True
            act = act & q4_mask
        is_q_turn = (t == 0) or (day_qnum[t] != day_qnum[t - 1])
        rebal = False
        if t == 0 or t % 126 == 0:
            core_sig = 0.88 * core_sig + math.sqrt(1.0 - 0.88 ** 2) * rng.normal(0.0, 1.0, N)
            rebal = True
        if t == 0 or t % 10 == 0 or is_q_turn:
            fast_sig = 0.14 * fast_sig + math.sqrt(1.0 - 0.14 ** 2) * rng.normal(0.0, 1.0, N)
            rebal = True
        if rebal or (t > 0 and not np.array_equal(active_mask[t], active_mask[t - 1])):
            core_w = _neutralize_sector_neutral(core_sig, act, 0.50)
            fast_w = _neutralize_sector_neutral(fast_sig + 0.16 * core_sig, act, 1.50, ex_vec=upcoming_ex_rate[t])
            w_1x_target[t] = _neutralize_sector_neutral(core_w + fast_w, act, 2.0, ex_vec=upcoming_ex_rate[t])
        else:
            w_1x_target[t] = w_1x_target[t - 1]

    # Build approved FY2027 quarterly target equity portfolios (independent of historical shocks!)
    fy2027_target_w, fy2027_target_rows = _build_fy2027_target_weights(
        rng, stocks, T, sec_names, stock_sec_idx, stock_betas
    )

    # -----------------------------------------------------------------------
    # 4. 100% STATIONARY, IID PUBLIC ASX 300 MULTI-FACTOR DAILY STOCK RETURNS
    #    (ZERO fake daily autocorrelation, ZERO seasonal vol inversion, ZERO weight-aligned rigging!)
    # -----------------------------------------------------------------------
    asx200_ret = rng.normal(0.00028, 0.0085, T)  # ~13.5%/yr ASX 200 market index
    # 8 public GICS sector factors with realistic annual ASX sector volatilities (stationary across Q1..Q4!)
    sec_daily_sds = np.array([SECTOR_ANN_VOL[nm] / math.sqrt(252.0) for nm in sec_names], dtype=float)
    sec_factors = rng.normal(0.0, 1.0, (T, len(sec_names))) * sec_daily_sds[None, :]
    # Authentic IID stock-specific idiosyncratic daily returns (~23-33%/yr per stock -> ~380 bps/qtr on ~94-stock Q2, ~495 bps/qtr on ~62-stock Q4!)
    idio_sds = rng.uniform(0.0148, 0.0210, N)
    idio_mat = rng.normal(0.0, 1.0, (T, N)) * idio_sds[None, :]

    # Generate coupled daily security prices (AUD & Home Currency) WITH real ex-date dividend drops!
    px_aud = np.zeros((T, N), dtype=float)
    px_home = np.zeros((T, N), dtype=float)
    div_ps_mat = np.zeros((T, N), dtype=float)
    frank_ps_mat = np.zeros((T, N), dtype=float)

    for i, st in enumerate(stocks):
        sd = st["start_day"]
        px_aud[sd, i] = st["init_aud_px"]
        fx0 = fx_to_aud[st["home_ccy"]][sd]
        px_home[sd, i] = round(px_aud[sd, i] * st["cdi_ratio"] / fx0, 4)
        px_aud[sd, i] = px_home[sd, i] / st["cdi_ratio"] * fx0

    for t in range(1, T):
        act_both = active_mask[t] & active_mask[t - 1]
        w_prev = w_1x_target[t - 1]
        w_norm2 = float(np.dot(w_prev[act_both], w_prev[act_both]))
        # Modest systematic alpha signal on live 2022-2026 weights (true pop net capital alpha ~ 268 bps/qtr)
        alpha_vec = np.zeros(N, dtype=float)
        if w_norm2 > 1e-9:
            alpha_vec = np.clip(0.000605 * (w_prev / w_norm2), -0.015, 0.015)

        for i in np.where(act_both)[0]:
            st = stocks[i]
            r_base = (
                stock_betas[i] * asx200_ret[t]
                + sec_factors[t, stock_sec_idx[i]]
                + idio_mat[t, i]
                + alpha_vec[i]
            )
            px_cum = max(0.35, px_aud[t - 1, i] * math.exp(r_base) / split_mult[t, i])
            if (t, i) in sched_divs:
                dv = sched_divs[(t, i)]
                c_ps = round(px_aud[t - 1, i] * dv["div_rate"], 4)
                f_ps = c_ps * st["frank_pct"] * FRANKING_GROSSUP
                div_ps_mat[t, i] = c_ps
                frank_ps_mat[t, i] = f_ps
                px_ex = max(0.35, px_cum - c_ps - 0.45 * f_ps)
            else:
                px_ex = px_cum
            fx_v = fx_to_aud[st["home_ccy"]][t]
            px_home[t, i] = round(px_ex * st["cdi_ratio"] / fx_v, 4)
            px_aud[t, i] = px_home[t, i] / st["cdi_ratio"] * fx_v

    # -----------------------------------------------------------------------
    # 5. Live Execution Ledger (LOCAL-CURRENCY FILLS - ZERO px_aud LEAKAGE!),
    #    Unbiased Cash Takeovers, & Split-Aware Cum-Div FIFO Tax-Lot Engine
    # -----------------------------------------------------------------------
    base_cap_aud = MANDATE_BASE_CAPITAL_M * 1e6
    shares = np.zeros((T, N), dtype=np.int64)
    fills = []
    ca_cash_boot_aud = np.zeros((T, N), dtype=float)
    daily_broker_comm_aud = np.zeros(T, dtype=float)
    daily_broker_slip_aud = np.zeros(T, dtype=float)
    daily_fill_cash_aud = np.zeros(T, dtype=float)
    daily_ca_cash_aud = np.zeros(T, dtype=float)

    long_fifo_queues = [collections.deque() for _ in range(N)]
    finalized_long_tranches = collections.defaultdict(list)

    sector_hedge_windows = {s_nm: [] for s_nm in sec_names}
    q_hedge_cfg = {1: (2, 0.72), 2: (5, 0.30), 3: (8, 0.72), 4: (11, 0.72)}
    for yr in range(2022, 2027):
        for s_nm in sec_names:
            for q_win, (m0, p_win) in q_hedge_cfg.items():
                if rng.random() < p_win:
                    d0 = dt.date(yr, m0, int(rng.integers(1, 15)))
                    dur = int(rng.integers(18, 38))
                    d1 = min(dt.date(2026, 12, 30), d0 + dt.timedelta(days=dur))
                    sector_hedge_windows[s_nm].append((d0, d1))

    dep0 = base_cap_aud * L_hist[0]
    for i in range(N):
        if active_mask[0, i] and abs(w_1x_target[0, i]) > 1e-9:
            sh0 = int(round((w_1x_target[0, i] * dep0) / max(px_aud[0, i], 0.35)))
            shares[0, i] = sh0
            if sh0 > 0:
                long_fifo_queues[i].append([0, sh0, []])

    fill_id_seq = 100001
    takeover_prems_long = []
    takeover_prems_short = []
    deployed_cap_aud = np.zeros(T, dtype=float)
    deployed_cap_aud[0] = max(float(np.sum(np.abs(shares[0]) * px_aud[0])) / 2.0, base_cap_aud * 0.5)

    for t in range(1, T):
        dep_t = base_cap_aud * L_hist[t]
        is_rebal_day = (t % 10 == 0) or (day_qnum[t] != day_qnum[t - 1])
        for i in range(N):
            st = stocks[i]
            sh_prev = int(shares[t - 1, i])

            # 1. BEFORE day t's trades: CUM-DIVIDEND EX-DATE ENTITLEMENT ON shares[t - 1, i]!
            if (t, i) in sched_divs and sh_prev > 0:
                dv = sched_divs[(t, i)]
                div_id = f"DIV-{dv['yr']}-Q{dv['qnum']}-{st['asx_code']}"
                assert sum(q[1] for q in long_fifo_queues[i]) == sh_prev
                for q_ent in long_fifo_queues[i]:
                    q_ent[2].append((div_id, int(q_ent[1])))

            # 2. Takeover exit today (end_day + 1 == t)
            if st["end_day"] + 1 == t:
                shares[t, i] = 0
                if sh_prev != 0:
                    prem = float(rng.uniform(0.14, 0.32))
                    if sh_prev > 0:
                        takeover_prems_long.append(prem)
                    else:
                        takeover_prems_short.append(prem)
                    cash_boot_ps = round(float(px_aud[t - 1, i] * (1.0 + prem)), 4)
                    proceeds = float(sh_prev) * cash_boot_ps
                    ca_cash_boot_aud[t, i] = proceeds
                    daily_ca_cash_aud[t] += proceeds
                    corp_actions.append({
                        "ca_id": f"CA-{dates[t].year}-{3001 + len(takeover_prems_long) + len(takeover_prems_short) - 1}",
                        "eff_day_idx": t,
                        "eff_date": date_strs[t],
                        "stock_idx": int(i),
                        "asx_code": st["asx_code"],
                        "isin_id": st["isin_id"],
                        "ca_type": "CASH_TAKEOVER_EXIT",
                        "share_ratio": 0.0,
                        "cash_boot_ps_aud": cash_boot_ps,
                        "shares_settled": sh_prev,
                        "total_cash_proceeds_aud": proceeds,
                    })
                    while long_fifo_queues[i]:
                        acq_d, _, tags = long_fifo_queues[i].popleft()
                        for div_id, orig_sh in tags:
                            finalized_long_tranches[div_id].append((acq_d, t, orig_sh))
                continue

            if not active_mask[t, i]:
                shares[t, i] = 0
                continue

            # 3. Stock split / reverse consolidation
            sm = float(split_mult[t, i])
            if sm != 1.0 and sh_prev != 0:
                sh_adj = int(round(sh_prev * sm))
                if sh_prev > 0 and long_fifo_queues[i]:
                    for q_ent in long_fifo_queues[i]:
                        q_ent[1] = max(1, int(round(q_ent[1] * sm)))
                    diff_sp = sh_adj - sum(q_ent[1] for q_ent in long_fifo_queues[i])
                    if diff_sp != 0:
                        long_fifo_queues[i][-1][1] = max(1, long_fifo_queues[i][-1][1] + diff_sp)
            else:
                sh_adj = sh_prev

            is_ipo_day = (st["start_day"] == t)
            if is_rebal_day or is_ipo_day:
                sh_tgt = int(round((w_1x_target[t, i] * dep_t) / max(px_aud[t, i], 0.35))) if abs(w_1x_target[t, i]) > 1e-9 else 0
                if (not is_ipo_day) and sh_adj != 0 and (sh_adj * sh_tgt > 0):
                    if abs(sh_tgt - sh_adj) / max(abs(sh_adj), 1) < 0.06:
                        sh_tgt = sh_adj
            else:
                sh_tgt = sh_adj

            trade_sh = sh_tgt - sh_adj
            shares[t, i] = sh_tgt

            # 4. Execute broker fill strictly in LOCAL primary-exchange currency (ZERO px_aud leakage!)
            if trade_sh != 0:
                px_h_t = float(px_home[t, i])
                fx_v = float(fx_to_aud[st["home_ccy"]][t])
                cdi_r = float(st["cdi_ratio"])
                slip_bps = float(rng.uniform(1.45, 3.75))
                exec_px_local = round(px_h_t * (1.0 + (slip_bps / 10000.0 if trade_sh > 0 else -slip_bps / 10000.0)), 5)
                # Exact AUD fill cash computed cleanly from local exec price -> 100% reproducible via cdi_ratio & rba_fx!
                exec_px_aud = exec_px_local / cdi_r * fx_v
                mid_px_aud = px_h_t / cdi_r * fx_v
                notional_aud = abs(trade_sh) * exec_px_aud
                comm_ex_gst_aud = notional_aud * (BROKERAGE_EX_GST_BPS / 10000.0)
                comm_net_aud = comm_ex_gst_aud * (1.0 + GST_RATE * (1.0 - RITC_RECOVERY))
                slip_aud = float(trade_sh) * (exec_px_aud - mid_px_aud)
                daily_broker_slip_aud[t] += slip_aud
                daily_broker_comm_aud[t] += comm_net_aud
                daily_fill_cash_aud[t] += (float(trade_sh) * exec_px_aud) + comm_net_aud
                fills.append({
                    "fill_id": f"ASX-{dates[t].year}-{fill_id_seq}",
                    "day_idx": t,
                    "trade_date": date_strs[t],
                    "stock_idx": i,
                    "asx_code": st["asx_code"],
                    "isin_id": st["isin_id"],
                    "side": "BUY" if trade_sh > 0 else "SELL",
                    "shares": int(abs(trade_sh)),
                    "signed_shares": int(trade_sh),
                    "exec_ccy": st["home_ccy"],
                    "exec_price_local": exec_px_local,
                    "brokerage_bps_ex_gst": BROKERAGE_EX_GST_BPS,
                    "gst_rate": GST_RATE,
                })
                fill_id_seq += 1

                # Maintain exact split-aware live FIFO queue for long shares
                if sh_adj > 0 and sh_tgt > sh_adj:
                    long_fifo_queues[i].append([t, sh_tgt - sh_adj, []])
                elif sh_adj > 0 and sh_tgt < sh_adj:
                    to_sell = sh_adj - max(sh_tgt, 0)
                    while to_sell > 0 and long_fifo_queues[i]:
                        head = long_fifo_queues[i][0]
                        if head[1] <= to_sell:
                            to_sell -= head[1]
                            acq_d, _, tags = long_fifo_queues[i].popleft()
                            for div_id, orig_sh in tags:
                                finalized_long_tranches[div_id].append((acq_d, t, orig_sh))
                        else:
                            frac = to_sell / float(head[1])
                            head[1] -= to_sell
                            new_tags = []
                            for div_id, orig_sh in head[2]:
                                sold_orig = int(round(orig_sh * frac))
                                sold_orig = max(1, min(orig_sh - 1, sold_orig)) if orig_sh > 1 else orig_sh
                                rem_orig = orig_sh - sold_orig
                                if sold_orig > 0:
                                    finalized_long_tranches[div_id].append((head[0], t, sold_orig))
                                if rem_orig > 0:
                                    new_tags.append((div_id, rem_orig))
                            head[2] = new_tags
                            to_sell = 0
                elif sh_adj <= 0 and sh_tgt > 0:
                    long_fifo_queues[i].clear()
                    long_fifo_queues[i].append([t, sh_tgt, []])
                elif sh_tgt <= 0:
                    while long_fifo_queues[i]:
                        acq_d, _, tags = long_fifo_queues[i].popleft()
                        for div_id, orig_sh in tags:
                            finalized_long_tranches[div_id].append((acq_d, t, orig_sh))

        deployed_cap_aud[t] = max(float(np.sum(np.abs(shares[t]) * px_aud[t])) / 2.0, base_cap_aud * 0.5)

    for i in range(N):
        while long_fifo_queues[i]:
            acq_d, _, tags = long_fifo_queues[i].popleft()
            for div_id, orig_sh in tags:
                finalized_long_tranches[div_id].append((acq_d, None, orig_sh))

    # -----------------------------------------------------------------------
    # 6. Daily Capital P&L (with local-currency fills -> requires cdi_ratio & rba_fx!)
    #    & Genuine Pre-Cost Paper Research Backtest
    # -----------------------------------------------------------------------
    daily_cap_pnl_aud = np.zeros(T, dtype=float)
    daily_naive_no_cdi_fx_pnl_aud = np.zeros(T, dtype=float)
    daily_onefact_fx_no_cdi_pnl_aud = np.zeros(T, dtype=float)
    daily_no_ca_boot_pnl_aud = np.zeros(T, dtype=float)

    # Also compute naive fill cash using raw local price (no FX/CDI) and FX-without-CDI
    daily_fill_cash_raw = np.zeros(T, dtype=float)
    daily_fill_cash_fx_nocdi = np.zeros(T, dtype=float)
    for f in fills:
        t_f = f["day_idx"]
        sh_f = float(f["signed_shares"])
        p_loc = f["exec_price_local"]
        fx_v = float(fx_to_aud[f["exec_ccy"]][t_f])
        daily_fill_cash_raw[t_f] += sh_f * p_loc + abs(sh_f) * p_loc * (NET_BROKERAGE_BPS / 10000.0)
        daily_fill_cash_fx_nocdi[t_f] += sh_f * p_loc * fx_v + abs(sh_f) * p_loc * fx_v * (NET_BROKERAGE_BPS / 10000.0)

    for t in range(1, T):
        mv_t = float(np.sum(shares[t] * px_aud[t]))
        mv_prev = float(np.sum(shares[t - 1] * px_aud[t - 1]))
        daily_cap_pnl_aud[t] = (mv_t - mv_prev) - daily_fill_cash_aud[t] + daily_ca_cash_aud[t]
        daily_no_ca_boot_pnl_aud[t] = (mv_t - mv_prev) - daily_fill_cash_aud[t]

        mv_t_raw = float(np.sum(shares[t] * px_home[t]))
        mv_prev_raw = float(np.sum(shares[t - 1] * px_home[t - 1]))
        daily_naive_no_cdi_fx_pnl_aud[t] = (mv_t_raw - mv_prev_raw) - daily_fill_cash_raw[t]

        fx_t_vec = np.array([fx_to_aud[c][t] for c in stock_ccys])
        fx_p_vec = np.array([fx_to_aud[c][t - 1] for c in stock_ccys])
        mv_t_fx = float(np.sum(shares[t] * px_home[t] * fx_t_vec))
        mv_prev_fx = float(np.sum(shares[t - 1] * px_home[t - 1] * fx_p_vec))
        daily_onefact_fx_no_cdi_pnl_aud[t] = (mv_t_fx - mv_prev_fx) - daily_fill_cash_fx_nocdi[t]

    r_cap_1x = np.zeros(T, dtype=float)
    r_cap_1x[1:] = daily_cap_pnl_aud[1:] / deployed_cap_aud[:-1]

    # Genuine pre-cost daily-rebalanced paper research backtest (zero slippage/brokerage/deadband)
    signal_backtest_ret_daily = np.zeros(T, dtype=float)
    for t in range(1, T):
        act_both = active_mask[t] & active_mask[t - 1]
        w_sig = np.where(act_both, w_1x_target[t - 1], 0.0)
        g_s = float(np.sum(np.abs(w_sig)))
        if g_s > 1e-9:
            w_sig = 2.0 * w_sig / g_s
        r_stk = np.zeros(N, dtype=float)
        idxs = np.where(act_both)[0]
        r_stk[idxs] = (px_aud[t, idxs] * split_mult[t, idxs] - px_aud[t - 1, idxs]) / np.maximum(px_aud[t - 1, idxs], 0.35)
        signal_backtest_ret_daily[t] = float(np.dot(w_sig, r_stk))

    # -----------------------------------------------------------------------
    # 7. Step 2: Market-Wide ASX Dividend Events (ALL ~2,080 scheduled divs!)
    #    & Pure AUD Cum-Dividend Split-Aware Statutory ATO 45-Day FIFO (s.160APHO)
    #    (ZERO px_ex_aud, ZERO deployed_cap_aud dependency -> 100% independent of Step 1!)
    # -----------------------------------------------------------------------
    div_events = []
    div_yields_single = []
    lot_records = []
    exdate_cash_div_aud = np.zeros(T, dtype=float)
    exdate_short_mfg_frank_aud = np.zeros(T, dtype=float)
    as_of_date = dt.date(2026, 12, 30)

    for (ex_t, s_i), dv in sorted(sched_divs.items()):
        st = stocks[s_i]
        ex_date = dates[ex_t]
        pay_date = ex_date + dt.timedelta(days=dv["pay_offset"])
        cash_div_ps = float(div_ps_mat[ex_t, s_i])
        frank_credit_ps = float(frank_ps_mat[ex_t, s_i])
        div_id = f"DIV-{dv['yr']}-Q{dv['qnum']}-{st['asx_code']}"

        # Emit ALL scheduled market-wide ASX dividend corporate actions (explains 100% of ex-date price drops!)
        div_yields_single.append(round(cash_div_ps / max(px_aud[ex_t - 1, s_i], 0.35), 5))
        div_events.append({
            "div_id": div_id,
            "year": dv["yr"],
            "quarter_num": dv["qnum"],
            "quarter_idx": dv["q_idx"],
            "ex_day_idx": ex_t,
            "ex_date": ex_date.isoformat(),
            "pay_date": pay_date.isoformat(),
            "stock_idx": s_i,
            "asx_code": st["asx_code"],
            "isin_id": st["isin_id"],
            "gics_sector": st["gics_sector"],
            "is_special": dv["is_special"],
            "cash_div_ps_aud": cash_div_ps,
            "franking_pct": st["frank_pct"],
            "frank_credit_ps_aud": frank_credit_ps,
        })

        sh_held = int(shares[ex_t - 1, s_i])
        if sh_held == 0:
            continue

        # Exact ex-date accrued cash dividend booked directly on ex_t for held positions!
        exdate_cash_div_aud[ex_t] += float(sh_held) * cash_div_ps

        if sh_held > 0:
            tranches = finalized_long_tranches[div_id]
            assert sum(tr[2] for tr in tranches) == sh_held
            sec_wins = sector_hedge_windows[st["gics_sector"]]
            for seq_k, (acq_idx, d_idx, l_sh) in enumerate(tranches, start=1):
                acq_d = dates[acq_idx]
                disp_d = dates[d_idx] if d_idx is not None else None
                clear_days, hedged_days, gross_cal = _ato_primary_clear_days(
                    acq_d, ex_date, disp_d, as_of_date, sec_wins
                )
                ato_elig = bool(clear_days >= ATO_CLEAR_DAYS)
                lot_records.append({
                    "div_id": div_id,
                    "quarter_idx": dv["q_idx"],
                    "quarter_num": dv["qnum"],
                    "year": dv["yr"],
                    "stock_idx": s_i,
                    "asx_code": st["asx_code"],
                    "side": "LONG",
                    "lot_seq": seq_k,
                    "shares": int(l_sh),
                    "acq_day_idx": acq_idx,
                    "disp_day_idx": d_idx,
                    "acq_date": acq_d.isoformat(),
                    "ex_date": ex_date.isoformat(),
                    "disp_date": disp_d.isoformat() if disp_d is not None else "",
                    "gross_cal_days": int(gross_cal),
                    "sector_hedge_days": int(hedged_days),
                    "clear_at_risk_days": int(clear_days),
                    "ato_45d_eligible": ato_elig,
                    "lender_id": "NA_LONG",
                    "lender_domicile": "NA_LONG",
                    "cash_div_aud": float(l_sh * cash_div_ps),
                    "gross_frank_aud": float(l_sh * frank_credit_ps),
                    "net_frank_aud": float(l_sh * frank_credit_ps) if ato_elig else 0.0,
                })
        else:
            tot_short = abs(sh_held)
            n_lend = int(rng.choice([1, 2, 3], p=[0.28, 0.47, 0.25]))
            if tot_short < n_lend:
                n_lend = 1
            lend_probs = np.array([0.18, 0.17, 0.17, 0.16, 0.11, 0.11, 0.10])
            chosen_idx = rng.choice(len(LENDER_POOL), size=n_lend, replace=False, p=lend_probs)
            l_w = rng.dirichlet(np.ones(n_lend) * 1.8) if n_lend > 1 else np.array([1.0])
            l_sh_arr = np.maximum(1, np.round(tot_short * l_w).astype(int))
            l_sh_arr[-1] = max(1, tot_short - int(np.sum(l_sh_arr[:-1])))
            s_start = ex_t - 1
            while s_start > st["start_day"] and shares[s_start - 1, s_i] < 0:
                s_start -= 1
            s_end = ex_t - 1
            while s_end < min(st["end_day"], T - 1) and shares[s_end + 1, s_i] < 0:
                s_end += 1
            is_closed_short = s_end < min(st["end_day"], T - 1) or (st["end_day"] < T - 1)
            disp_d_idx = (s_end + 1) if (is_closed_short and s_end + 1 < T) else None
            for seq_k, (li, sh_c) in enumerate(zip(chosen_idx, l_sh_arr), start=1):
                lid, dom = LENDER_POOL[int(li)]
                acq_d = dates[s_start]
                disp_d = dates[disp_d_idx] if disp_d_idx is not None else None
                eval_end = disp_d if disp_d is not None else as_of_date
                mfg_frank = float(-sh_c * frank_credit_ps) if dom == "AU_RESIDENT_SUPER" else 0.0
                if dom == "AU_RESIDENT_SUPER":
                    # Real cash debit charged by Macquarie Prime on ex_date for AU_RESIDENT_SUPER shorts!
                    exdate_short_mfg_frank_aud[ex_t] += float(sh_c * frank_credit_ps)
                lot_records.append({
                    "div_id": div_id,
                    "quarter_idx": dv["q_idx"],
                    "quarter_num": dv["qnum"],
                    "year": dv["yr"],
                    "stock_idx": s_i,
                    "asx_code": st["asx_code"],
                    "side": "SHORT",
                    "lot_seq": seq_k,
                    "shares": int(sh_c),
                    "acq_day_idx": s_start,
                    "disp_day_idx": disp_d_idx,
                    "acq_date": acq_d.isoformat(),
                    "ex_date": ex_date.isoformat(),
                    "disp_date": disp_d.isoformat() if disp_d is not None else "",
                    "gross_cal_days": int((eval_end - acq_d).days),
                    "sector_hedge_days": 0,
                    "clear_at_risk_days": int(max(0, (eval_end - acq_d).days - (1 if disp_d is not None else 0))),
                    "ato_45d_eligible": False,
                    "lender_id": lid,
                    "lender_domicile": dom,
                    "cash_div_aud": float(-sh_c * cash_div_ps),
                    "gross_frank_aud": float(-sh_c * frank_credit_ps),
                    "net_frank_aud": mfg_frank,
                })

    # -----------------------------------------------------------------------
    # 8. Exact 60-Month Audited Fund Admin NAV Balance Sheet
    #    100% DETERMINISTIC FROM SHIPPED FILES ALONE (ZERO unfiled idle_cash_interest,
    #    exact ex-date dividends, short-rebate interest, stock-loan fees, AU_RESIDENT_SUPER
    #    manufactured franking cash debits, fixed management fee, and quarterly 20% perf fee ->
    #    closes ALL 60 months & balance sheets to AUD 0.000000 and kills Backdoors 1A & 1B!)
    # -----------------------------------------------------------------------
    short_notional_aud = np.sum(np.maximum(-shares, 0) * px_aud, axis=1)
    daily_short_rebate_int_aud = np.zeros(T, dtype=float)
    daily_short_rebate_int_aud[1:] = np.round(
        short_notional_aud[:-1] * np.maximum(rba_cash_daily[1:] - SHORT_REBATE_SPREAD_PCT, 0.0) / 100.0 / 252.0, 2
    )
    daily_stock_loan_fee_aud = np.zeros(T, dtype=float)
    daily_stock_loan_fee_aud[1:] = np.round(short_notional_aud[:-1] * (STOCK_LOAN_FEE_ANN_BPS / 10000.0) / 252.0, 2)

    mgmt_fee_aud = np.zeros(T, dtype=float)
    mgmt_fee_aud[1:] = np.round(base_cap_aud * (FIXED_MGMT_FEE_QTR_BPS / QTR_TRADING_DAYS / 10000.0), 2)

    daily_pre_perf_pnl_aud = np.zeros(T, dtype=float)
    daily_pre_perf_pnl_aud[1:] = (
        daily_cap_pnl_aud[1:]
        + exdate_cash_div_aud[1:]
        + daily_short_rebate_int_aud[1:]
        - daily_stock_loan_fee_aud[1:]
        - exdate_short_mfg_frank_aud[1:]
        - mgmt_fee_aud[1:]
    )

    monthly_nav = []
    cur_nav = base_cap_aud
    fy_cum_income = 0.0
    q_cum_pre_perf = 0.0
    q_open_nav = cur_nav
    total_perf_fee_5yr_aud = 0.0
    max_monthly_tie_err = 0.0
    max_bs_err = 0.0
    for mi, ml in enumerate(m_labels):
        idxs = np.where(day_m == mi)[0]
        yr_m, mo_m = int(ml[:4]), int(ml[5:7])
        if mo_m in (1, 4, 7, 10):
            q_cum_pre_perf = 0.0
            q_open_nav = cur_nav

        m_cap = float(np.sum(daily_cap_pnl_aud[idxs]))
        m_div = float(np.sum(exdate_cash_div_aud[idxs]))
        m_reb = float(np.sum(daily_short_rebate_int_aud[idxs]))
        m_sl = float(np.sum(daily_stock_loan_fee_aud[idxs]))
        m_mfg = float(np.sum(exdate_short_mfg_frank_aud[idxs]))
        m_fee = float(np.sum(mgmt_fee_aud[idxs]))
        m_pre_perf = float(np.sum(daily_pre_perf_pnl_aud[idxs]))
        q_cum_pre_perf += m_pre_perf

        # Quarterly 20% performance fee over +195.0 bps hurdle crystallized on quarter-end months (3, 6, 9, 12)
        if mo_m in (3, 6, 9, 12):
            hurdle_aud = q_open_nav * (HURDLE_QTR_BPS / 10000.0)
            m_perf_fee = round(PERF_FEE_RATE * max(0.0, q_cum_pre_perf - hurdle_aud), 2)
        else:
            m_perf_fee = 0.0
        total_perf_fee_5yr_aud += m_perf_fee

        m_comp = round(m_pre_perf - m_perf_fee, 2)
        # Exact tie-out identity from shipped files + pinned contractual rules!
        tie_recon = round(m_cap + m_div + m_reb - m_sl - m_mfg - m_fee - m_perf_fee, 2)
        max_monthly_tie_err = max(max_monthly_tie_err, abs(tie_recon - m_comp))

        fy_cum_income += m_comp
        mit_dist = round(max(0.0, fy_cum_income * 0.88), 2) if mo_m == 6 else 0.0
        if mo_m == 6:
            fy_cum_income = 0.0
        drift_flow = (base_cap_aud - (cur_nav + m_comp - mit_dist)) * 0.25
        net_flows = round(float(drift_flow + rng.normal(0.0, 2.2e6)), 2) if mo_m in (3, 6, 9, 12) else 0.0
        open_nav = round(cur_nav, 2)
        close_nav = round(open_nav + m_comp + net_flows - mit_dist, 2)
        bs_err = abs((open_nav + m_comp + net_flows - mit_dist) - close_nav)
        max_bs_err = max(max_bs_err, bs_err)

        monthly_nav.append({
            "month_idx": mi,
            "year_month": ml,
            "year": yr_m,
            "month": mo_m,
            "quarter_num": (mo_m - 1) // 3 + 1,
            "month_end_date": date_strs[int(idxs[-1])],
            "trading_days": int(len(idxs)),
            "opening_nav_aud": open_nav,
            "total_comprehensive_pnl_aud": m_comp,
            "net_subscriptions_redemptions_aud": net_flows,
            "mit_cash_distribution_aud": mit_dist,
            "closing_nav_aud": close_nav,
            "monthly_nav_return": m_comp / open_nav,
        })
        cur_nav = close_nav

    w = {
        "dates": dates,
        "date_strs": date_strs,
        "quarters": quarters,
        "months": months,
        "q_labels": q_labels,
        "m_labels": m_labels,
        "day_q": day_q,
        "day_m": day_m,
        "day_yr": day_yr,
        "day_qnum": day_qnum,
        "stocks": stocks,
        "sec_names": sec_names,
        "stock_sec_idx": stock_sec_idx,
        "fx_to_aud": fx_to_aud,
        "rba_cash_daily": rba_cash_daily,
        "asx200_ret": asx200_ret,
        "px_aud": px_aud,
        "px_home": px_home,
        "div_ps_mat": div_ps_mat,
        "shares": shares,
        "split_mult": split_mult,
        "ca_cash_boot_aud": ca_cash_boot_aud,
        "corp_actions": corp_actions,
        "fills": fills,
        "sector_hedge_windows": sector_hedge_windows,
        "fy2027_target_w": fy2027_target_w,
        "fy2027_target_rows": fy2027_target_rows,
        "L_hist": L_hist,
        "deployed_cap_aud": deployed_cap_aud,
        "short_notional_aud": short_notional_aud,
        "daily_cap_pnl_aud": daily_cap_pnl_aud,
        "daily_broker_comm_aud": daily_broker_comm_aud,
        "daily_broker_slip_aud": daily_broker_slip_aud,
        "daily_fill_cash_aud": daily_fill_cash_aud,
        "daily_fill_cash_raw": daily_fill_cash_raw,
        "daily_fill_cash_fx_nocdi": daily_fill_cash_fx_nocdi,
        "daily_ca_cash_aud": daily_ca_cash_aud,
        "daily_short_rebate_int_aud": daily_short_rebate_int_aud,
        "daily_stock_loan_fee_aud": daily_stock_loan_fee_aud,
        "exdate_cash_div_aud": exdate_cash_div_aud,
        "exdate_short_mfg_frank_aud": exdate_short_mfg_frank_aud,
        "daily_naive_no_cdi_fx_pnl_aud": daily_naive_no_cdi_fx_pnl_aud,
        "daily_onefact_fx_no_cdi_pnl_aud": daily_onefact_fx_no_cdi_pnl_aud,
        "daily_no_ca_boot_pnl_aud": daily_no_ca_boot_pnl_aud,
        "r_cap_1x": r_cap_1x,
        "mgmt_fee_aud": mgmt_fee_aud,
        "total_perf_fee_5yr_aud": total_perf_fee_5yr_aud,
        "monthly_nav": monthly_nav,
        "signal_backtest_ret_daily": signal_backtest_ret_daily,
        "max_monthly_tie_err": max_monthly_tie_err,
        "max_bs_err": max_bs_err,
        "div_events": div_events,
        "lot_records": lot_records,
        "takeover_prems_long": takeover_prems_long,
        "takeover_prems_short": takeover_prems_short,
    }

    # -----------------------------------------------------------------------
    # 9. HARD PRODUCTION-MIRROR REALISM & ACCOUNTING INTEGRITY ASSERTIONS
    # -----------------------------------------------------------------------
    w["mean_single_dy"] = float(np.mean(div_yields_single))
    w["max_single_dy"] = float(np.max(div_yields_single))
    w["sig_live_corr"] = float(np.corrcoef(signal_backtest_ret_daily[1:], r_cap_1x[1:])[0, 1])

    acfs = []
    for i in range(N):
        st = stocks[i]
        s0, s1 = st["start_day"], st["end_day"]
        if s1 - s0 > 120:
            p = px_aud[s0:s1 + 1, i]
            sp = split_mult[s0 + 1:s1 + 1, i]
            rr = (p[1:] * sp - p[:-1]) / np.maximum(p[:-1], 0.35)
            acfs.append(float(np.corrcoef(rr[:-1], rr[1:])[0, 1]))
    w["median_stock_acf1"] = float(np.median(acfs))

    if run_assertions:
        n_pre_ipo = sum(1 for lr in lot_records if lr["acq_day_idx"] < stocks[lr["stock_idx"]]["start_day"])
        n_post_exit = sum(1 for lr in lot_records if lr["disp_day_idx"] is not None and lr["disp_day_idx"] > stocks[lr["stock_idx"]]["end_day"] + 1)
        n_future_2027 = sum(1 for lr in lot_records if lr["disp_date"] and lr["disp_date"] > "2026-12-31")
        n_acq_on_ex = sum(1 for lr in lot_records if lr["side"] == "LONG" and lr["acq_date"] >= lr["ex_date"])
        n_wrong_sign = sum(
            1 for lr in lot_records
            if (lr["side"] == "LONG" and shares[lr["acq_day_idx"], lr["stock_idx"]] <= 0)
            or (lr["side"] == "SHORT" and shares[lr["acq_day_idx"], lr["stock_idx"]] >= 0)
        )
        # Check ALL long lots including split-adjusted holdings on split-affected lots!
        div_idx_map = {d["div_id"]: d["ex_day_idx"] for d in div_events}
        n_hold_contra = 0
        for lr in lot_records:
            if lr["side"] == "LONG":
                si = lr["stock_idx"]
                t0 = lr["acq_day_idx"]
                t1 = lr["disp_day_idx"] if lr["disp_day_idx"] is not None else T
                ex_t = div_idx_map[lr["div_id"]]
                cum_sp = np.ones(t1 - t0, dtype=float)
                for k_d in range(1, t1 - t0):
                    cum_sp[k_d] = cum_sp[k_d - 1] * split_mult[t0 + k_d, si]
                ex_rel = cum_sp[(ex_t - 1) - t0]
                req_sh = np.floor(lr["shares"] * (cum_sp / ex_rel) - 1e-6)
                if np.any(shares[t0:t1, si] < req_sh - 1):
                    n_hold_contra += 1

        # Verify ZERO px_aud / mid_close_aud leakage in fills and ZERO px_ex_aud in div_events!
        assert all("mid_close_aud" not in f and "exec_price_aud" not in f for f in fills)
        assert all("px_ex_aud" not in d and "deployed_cap_aud" not in d for d in div_events)
        assert all("deployed_cap_aud" not in lr for lr in lot_records)
        assert len(div_events) == len(sched_divs), f"Missing market dividends: {len(div_events)} != {len(sched_divs)}"
        assert max_monthly_tie_err < 0.01, f"Monthly NAV tie error: {max_monthly_tie_err}"
        assert max_bs_err < 0.01, f"Balance sheet error: {max_bs_err}"
        assert n_pre_ipo == 0, f"Pre-IPO lots: {n_pre_ipo}"
        assert n_post_exit == 0, f"Post-exit lots: {n_post_exit}"
        assert n_future_2027 == 0, f"Future 2027 lots: {n_future_2027}"
        assert n_acq_on_ex == 0, f"Long lots with acq_date >= ex_date: {n_acq_on_ex}"
        assert n_wrong_sign == 0, f"Wrong-sign lots: {n_wrong_sign}"
        assert n_hold_contra == 0, f"Holdings contradictions (incl. split-adjusted): {n_hold_contra}"
        assert 0.015 <= w["mean_single_dy"] <= 0.038, f"Unrealistic mean div yield: {w['mean_single_dy']}"
        assert w["max_single_dy"] <= 0.060, f"Unrealistic max div yield: {w['max_single_dy']}"
        assert abs(w["median_stock_acf1"]) < 0.05, f"Unrealistic single-stock ACF(1): {w['median_stock_acf1']}"
        g2_main = compute_s2_franking_carry(w)
        g2_replay = _independent_fill_fifo_replay(w)
        max_fifo_diff = max(abs(g2_main[q] - g2_replay[q]) for q in QUARTERS_2027)
        assert max_fifo_diff < 1e-6, f"Independent FIFO replay mismatch: {max_fifo_diff} AUD M"
        w["max_fifo_replay_diff"] = max_fifo_diff

    return w


# ===========================================================================
# STEP 1: BOTTOM-UP LEDGER RECONCILIATION (reconciliation_or_entity_linkage)
# ===========================================================================
def reconcile_s1_capital_alpha(w, agg="mean", ritc_mode="net", fx_shift=0.0, denom="prev_deployed"):
    """True bottom-up daily AUD holdings + CDI ratio + RBA FX + local-ccy fills + CA cash-boot reconciliation."""
    T = len(w["dates"])
    shares = w["shares"]
    px_home = w["px_home"]
    stocks = w["stocks"]
    fx_to_aud = w["fx_to_aud"]
    cdi_ratios = np.array([s["cdi_ratio"] for s in stocks], dtype=float)
    ccys = [s["home_ccy"] for s in stocks]

    px_aud_rec = np.zeros_like(px_home)
    for i, c in enumerate(ccys):
        fx_v = fx_to_aud[c] * (1.0 + fx_shift if c != "AUD" else 1.0)
        px_aud_rec[:, i] = px_home[:, i] / cdi_ratios[i] * fx_v

    mv = np.sum(shares * px_aud_rec, axis=1)

    # Reconstruct AUD fill cash bottom-up from local-ccy fills using cdi_ratio & daily rba_fx!
    net_b_bps = NET_BROKERAGE_BPS
    if ritc_mode == "gross_gst":
        net_b_bps = BROKERAGE_EX_GST_BPS * (1.0 + GST_RATE)
    elif ritc_mode == "ex_gst":
        net_b_bps = BROKERAGE_EX_GST_BPS
    fill_cash = np.zeros(T, dtype=float)
    for f in w["fills"]:
        t_f = f["day_idx"]
        i_f = f["stock_idx"]
        c_f = f["exec_ccy"]
        fx_v = float(fx_to_aud[c_f][t_f]) * (1.0 + fx_shift if c_f != "AUD" else 1.0)
        exec_px_aud = f["exec_price_local"] / cdi_ratios[i_f] * fx_v
        sh_f = float(f["signed_shares"])
        fill_cash[t_f] += sh_f * exec_px_aud + abs(sh_f) * exec_px_aud * (net_b_bps / 10000.0)

    cap_pnl = np.zeros(T, dtype=float)
    cap_pnl[1:] = (mv[1:] - mv[:-1]) - fill_cash[1:] + w["daily_ca_cash_aud"][1:]

    if denom == "prev_deployed":
        dep = np.maximum(np.sum(np.abs(shares[:-1]) * px_aud_rec[:-1], axis=1) / 2.0, 1.0)
    elif denom == "avg_deployed":
        d0 = np.sum(np.abs(shares[:-1]) * px_aud_rec[:-1], axis=1) / 2.0
        d1 = np.sum(np.abs(shares[1:]) * px_aud_rec[1:], axis=1) / 2.0
        dep = np.maximum(0.5 * (d0 + d1), 1.0)
    else:
        dep = np.maximum(np.sum(np.abs(shares[1:]) * px_aud_rec[1:], axis=1) / 2.0, 1.0)

    r_daily_1x = cap_pnl[1:] / dep
    day_q = w["day_q"][1:]
    q_rets_bps = np.array([
        float(np.sum(r_daily_1x[day_q == qi]) * 10000.0) if agg != "geom_daily"
        else float((np.prod(1.0 + r_daily_1x[day_q == qi]) - 1.0) * 10000.0)
        for qi in range(20)
    ])

    if agg in ("mean", "geom_daily"):
        alpha_q = float(np.mean(q_rets_bps))
    elif agg == "daily_scaled":
        alpha_q = float(np.mean(r_daily_1x) * QTR_TRADING_DAYS * 10000.0)
    elif agg == "cap_weighted":
        q_w = np.array([float(np.mean(dep[day_q == qi])) for qi in range(20)])
        alpha_q = float(np.sum(q_w * q_rets_bps) / np.sum(q_w))
    elif agg == "recency_mild":
        wt = np.linspace(0.94, 1.06, 20)
        alpha_q = float(np.sum(wt * q_rets_bps) / np.sum(wt))
    elif agg == "recency_down":
        wt = np.linspace(1.06, 0.94, 20)
        alpha_q = float(np.sum(wt * q_rets_bps) / np.sum(wt))
    elif agg == "equal_day_wt":
        q_n = np.array([float(np.sum(day_q == qi)) for qi in range(20)])
        alpha_q = float(np.sum(q_n * q_rets_bps) / np.sum(q_n))
    else:
        alpha_q = float(np.mean(q_rets_bps))

    pnl_5yr_m = float(alpha_q * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0)
    mean_dep_m = float(np.mean(dep) / 1e6)
    return {
        "alpha_q_bps": alpha_q,
        "pnl_5yr_m": pnl_5yr_m,
        "mean_dep_m": mean_dep_m,
        "q_rets_bps": q_rets_bps,
        "r_daily_1x": r_daily_1x,
    }


def s1_shortcuts(w):
    """Hurried, direct, one-fact, monthly-NAV backdoors, and over-corrected shortcuts on Step 1."""
    dep_prev = w["deployed_cap_aud"][:-1]
    day_q = w["day_q"][1:]
    mean_dep_true_m = float(np.mean(dep_prev) / 1e6)

    def _from_daily_ret(r_d, dep_m):
        q_r = np.array([float(np.sum(r_d[day_q == qi]) * 10000.0) for qi in range(20)])
        aq = float(np.mean(q_r))
        return {
            "alpha_q_bps": aq,
            "pnl_5yr_m": float(aq * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0),
            "mean_dep_m": float(dep_m),
        }

    sig_r = w["signal_backtest_ret_daily"][1:]
    raw_levered_r = w["daily_cap_pnl_aud"][1:] / (MANDATE_BASE_CAPITAL_M * 1e6)
    dep_raw_m = float(np.mean(np.sum(np.abs(w["shares"][:-1]) * w["px_home"][:-1], axis=1) / 2.0) / 1e6)
    fx_mat = np.column_stack([w["fx_to_aud"][s["home_ccy"]] for s in w["stocks"]])
    dep_fx_nocdi_m = float(np.mean(np.sum(np.abs(w["shares"][:-1]) * w["px_home"][:-1] * fx_mat[:-1], axis=1) / 2.0) / 1e6)

    naive_no_cdi_r = w["daily_naive_no_cdi_fx_pnl_aud"][1:] / dep_prev
    onefact_fx_r = w["daily_onefact_fx_no_cdi_pnl_aud"][1:] / dep_prev
    no_ca_boot_r = w["daily_no_ca_boot_pnl_aud"][1:] / dep_prev
    over_s1_r = (w["daily_cap_pnl_aud"][1:] - w["mgmt_fee_aud"][1:] - w["daily_stock_loan_fee_aud"][1:]) / (dep_prev * 1.28)

    # Monthly Fund Admin NAV shortcuts & Backdoor 1B adversarial tests
    m_nav_rets = np.array([m["monthly_nav_return"] for m in w["monthly_nav"]])
    nav_open_mean_m = float(np.mean([m["opening_nav_aud"] for m in w["monthly_nav"]]) / 1e6)
    nav_q_bps = float(np.mean(m_nav_rets) * 3.0 * 10000.0 + FIXED_MGMT_FEE_QTR_BPS)
    nav_delev_q_bps = nav_q_bps / float(np.mean(w["L_hist"]))

    # Adversarial Backdoor 1B tests (even if an oracle hands over exact true short_notional_aud!)
    tot_comp = sum(m["total_comprehensive_pnl_aud"] for m in w["monthly_nav"])
    tot_reb = float(np.sum(w["daily_short_rebate_int_aud"]))
    tot_sl = float(np.sum(w["daily_stock_loan_fee_aud"]))
    tot_fee = float(np.sum(w["mgmt_fee_aud"]))
    tot_mfg = float(np.sum(w["exdate_short_mfg_frank_aud"]))
    mean_sn = float(np.mean(w["short_notional_aud"]))
    # Backdoor 1B-1: back out short_rebate, stock_loan, mgmt_fee over oracle short_notional
    bd1b_no_mfg = (tot_comp - tot_reb + tot_sl + tot_fee) / (20.0 * mean_sn) * 10000.0
    # Backdoor 1B-2: ALSO back out AU_RESIDENT_SUPER mfg franking (still misses quarterly 20% perf_fee!)
    bd1b_with_mfg = (tot_comp - tot_reb + tot_sl + tot_fee + tot_mfg) / (20.0 * mean_sn) * 10000.0

    return {
        "signal_backtest": _from_daily_ret(sig_r, MANDATE_BASE_CAPITAL_M),
        "raw_levered_cap": _from_daily_ret(raw_levered_r, MANDATE_BASE_CAPITAL_M),
        "naive_no_cdi_fx": _from_daily_ret(naive_no_cdi_r, dep_raw_m),
        "onefact_fx_no_cdi": _from_daily_ret(onefact_fx_r, dep_fx_nocdi_m),
        "no_ca_boot": _from_daily_ret(no_ca_boot_r, mean_dep_true_m),
        "over_s1": _from_daily_ret(over_s1_r, mean_dep_true_m * 1.28),
        "monthly_nav_plus_fee": {"alpha_q_bps": nav_q_bps, "pnl_5yr_m": float(nav_q_bps * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": nav_open_mean_m},
        "monthly_nav_delev_oracle": {"alpha_q_bps": nav_delev_q_bps, "pnl_5yr_m": float(nav_delev_q_bps * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": mean_dep_true_m},
        "backdoor_1b_no_mfg": {"alpha_q_bps": bd1b_no_mfg, "pnl_5yr_m": float(bd1b_no_mfg * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": mean_sn / 1e6},
        "backdoor_1b_with_mfg": {"alpha_q_bps": bd1b_with_mfg, "pnl_5yr_m": float(bd1b_with_mfg * 20.0 * MANDATE_BASE_CAPITAL_M / 10000.0), "mean_dep_m": mean_sn / 1e6},
    }


# ===========================================================================
# STEP 2: STATUTORY ATO 45-DAY FIFO (s.160APHO) & PB LENDER-DOMICILE REPLAY
#         (PURE AUD M/qtr - 0.0000% DEPENDENCE ON STEP 1 CDI/FX/DEPLOYED CAP!)
# ===========================================================================
def compute_s2_franking_carry(w, agg="mean"):
    """Bottom-up split-aware cum-dividend FIFO tax-lot replay in PURE AUD M/qtr (zero Step 1 dependency!)."""
    lots = w["lot_records"]
    by_yr_q = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    ev_cnt = {(yr, qn): set() for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
    for lr in lots:
        if lr["side"] == "LONG":
            elig = lr["clear_at_risk_days"] >= ATO_CLEAR_DAYS
            val_aud = lr["cash_div_aud"] + (lr["gross_frank_aud"] if elig else 0.0)
        else:
            mfg = lr["gross_frank_aud"] if lr["lender_domicile"] == "AU_RESIDENT_SUPER" else 0.0
            val_aud = lr["cash_div_aud"] + mfg
        by_yr_q[(lr["year"], lr["quarter_num"])] += val_aud / 1e6
        ev_cnt[(lr["year"], lr["quarter_num"])].add(lr["div_id"])

    day_yr = w["day_yr"]
    day_qnum = w["day_qnum"]
    q_out = {}
    for qn, qk in enumerate(QUARTERS_2027, start=1):
        vals = np.array([by_yr_q[(yr, qn)] for yr in range(2022, 2027)], dtype=float)
        if agg == "mean":
            q_out[qk] = float(np.mean(vals))
        elif agg == "median":
            q_out[qk] = float(np.median(vals))
        elif agg == "trim20":
            s_v = np.sort(vals)
            q_out[qk] = float(np.mean(s_v[1:-1]))
        elif agg == "winsor10":
            lo, hi = np.percentile(vals, [10, 90])
            q_out[qk] = float(np.mean(np.clip(vals, lo, hi)))
        elif agg == "recency_up":
            wt = np.linspace(0.90, 1.10, len(vals))
            q_out[qk] = float(np.sum(wt * vals) / np.sum(wt))
        elif agg == "recency_dn":
            wt = np.linspace(1.10, 0.90, len(vals))
            q_out[qk] = float(np.sum(wt * vals) / np.sum(wt))
        elif agg == "ewma_85":
            wt = 0.85 ** np.arange(len(vals) - 1, -1, -1)
            q_out[qk] = float(np.sum(wt * vals) / np.sum(wt))
        elif agg == "ewma_90":
            wt = 0.90 ** np.arange(len(vals) - 1, -1, -1)
            q_out[qk] = float(np.sum(wt * vals) / np.sum(wt))
        elif agg == "event_wt":
            wt = np.array([max(len(ev_cnt[(yr, qn)]), 1) for yr in range(2022, 2027)], dtype=float)
            q_out[qk] = float(np.sum(wt * vals) / np.sum(wt))
        elif agg == "day_wt":
            wt = np.array([max(int(np.sum((day_yr == yr) & (day_qnum == qn))), 1) for yr in range(2022, 2027)], dtype=float)
            q_out[qk] = float(np.sum(wt * vals) / np.sum(wt))
        elif agg == "huber":
            med = float(np.median(vals))
            mad = max(float(np.median(np.abs(vals - med))), 1e-4)
            q_out[qk] = float(np.mean(np.clip(vals, med - 1.35 * mad, med + 1.35 * mad)))
        elif agg == "midhinge":
            q25, q75 = np.percentile(vals, [25, 75])
            q_out[qk] = float(0.5 * (q25 + q75))
        else:
            q_out[qk] = float(np.mean(vals))
    return q_out


def s2_shortcuts(w):
    """Hurried, one-fact, and over-corrected shortcuts on Step 2 (pure AUD M/qtr)."""
    lots = w["lot_records"]

    def _agg_mode(mode):
        by_yr_q = {(yr, qn): 0.0 for yr in range(2022, 2027) for qn in (1, 2, 3, 4)}
        ev_pass = {}
        if mode == "stock_avg_45d":
            ev_hold, ev_sh = {}, {}
            for lr in lots:
                if lr["side"] == "LONG":
                    k = lr["div_id"]
                    ev_hold[k] = ev_hold.get(k, 0.0) + lr["shares"] * lr["gross_cal_days"]
                    ev_sh[k] = ev_sh.get(k, 0.0) + lr["shares"]
            ev_pass = {k: (ev_hold[k] / max(ev_sh[k], 1.0)) >= 45.0 for k in ev_hold}

        for lr in lots:
            if mode == "cash_only":
                val = lr["cash_div_aud"]
            elif mode == "symmetric_gross_frank":
                val = lr["cash_div_aud"] + lr["gross_frank_aud"]
            elif mode == "gross_long_resident_short":
                val = lr["cash_div_aud"] + (lr["gross_frank_aud"] if lr["side"] == "LONG" else lr["net_frank_aud"])
            elif mode == "stock_avg_45d":
                if lr["side"] == "LONG":
                    val = lr["cash_div_aud"] + (lr["gross_frank_aud"] if ev_pass.get(lr["div_id"], False) else 0.0)
                else:
                    val = lr["cash_div_aud"] + lr["net_frank_aud"]
            elif mode == "over_s2":
                val = (0.70 * lr["cash_div_aud"]) if lr["side"] == "LONG" else (lr["cash_div_aud"] + lr["gross_frank_aud"])
            else:
                val = lr["cash_div_aud"] + lr["net_frank_aud"]
            by_yr_q[(lr["year"], lr["quarter_num"])] += val / 1e6

        return {qk: float(np.mean([by_yr_q[(yr, qn)] for yr in range(2022, 2027)]))
                for qn, qk in enumerate(QUARTERS_2027, start=1)}

    g2 = compute_s2_franking_carry(w)
    flat_avg = float(np.mean(list(g2.values())))
    return {
        "cash_only": _agg_mode("cash_only"),
        "symmetric_gross_frank": _agg_mode("symmetric_gross_frank"),
        "gross_long_resident_short": _agg_mode("gross_long_resident_short"),
        "stock_avg_45d": _agg_mode("stock_avg_45d"),
        "one_fact_flat_qtr": {qk: flat_avg for qk in QUARTERS_2027},
        "over_s2": _agg_mode("over_s2"),
    }


# ===========================================================================
# STEP 3: FY2027 TARGET PORTFOLIO ACTIVE VOLATILITY REPLAY (R_t @ w_q / Cov)
#         (attribution_or_causal_analysis | forward_window_structure_change)
# ===========================================================================
def _stock_return_matrix(w, price_basis="local_home", log_ret=False, total_ret=False):
    """Build exact split-adjusted 5-year daily return matrix R (T-1 x N) on active full-history stocks."""
    px = w["px_home"] if price_basis == "local_home" else w["px_aud"]
    sp = w["split_mult"]
    dv = w["div_ps_mat"] if total_ret else None
    T, N = px.shape
    R = np.zeros((T - 1, N), dtype=float)
    for i, st in enumerate(w["stocks"]):
        if st["start_day"] == 0 and st["end_day"] == T - 1:
            num = px[1:, i] * sp[1:, i]
            if total_ret:
                if price_basis == "aud":
                    num = num + dv[1:, i]
                else:
                    fx_v = w["fx_to_aud"][st["home_ccy"]][1:]
                    num = num + (dv[1:, i] * st["cdi_ratio"] / fx_v)
            rat = num / np.maximum(px[:-1, i], 1e-6)
            R[:, i] = np.log(np.maximum(rat, 1e-6)) if log_ret else (rat - 1.0)
    return R


def compute_s3_quarterly_vol(w, price_basis="local_home", method="replay_sd"):
    """Compute FY2027 quarterly 1.0x active volatility (bps/qtr) of filed target portfolios w_q."""
    R = _stock_return_matrix(
        w,
        price_basis=price_basis,
        log_ret=(method == "log_replay_sd"),
        total_ret=(method == "total_ret_sd"),
    )
    day_qnum = w["day_qnum"][1:]
    day_yr = w["day_yr"][1:]
    seasoned = [i for i, s in enumerate(w["stocks"]) if s["start_day"] == 0 and s["end_day"] == len(w["dates"]) - 1]
    R_s = R[:, seasoned]

    cov_mat = None
    if method == "sample_cov":
        cov_mat = np.cov(R_s, rowvar=False, ddof=1)
    elif method == "ledoit_wolf":
        cov_mat = LedoitWolf().fit(R_s).covariance_
    elif method == "factor_model":
        # 8 GICS sector + ASX 200 factor risk model (B F B' + D)
        X_fac = np.column_stack([w["asx200_ret"][1:]] + [
            np.mean(R[:, [i for i in seasoned if w["stock_sec_idx"][i] == s_i]], axis=1)
            for s_i in range(len(w["sec_names"]))
        ])
        B = np.linalg.lstsq(X_fac, R_s, rcond=None)[0]  # (9 x M)
        resid = R_s - X_fac @ B
        F_cov = np.cov(X_fac, rowvar=False, ddof=1)
        D_var = np.var(resid, axis=0, ddof=1)
        cov_mat = B.T @ F_cov @ B + np.diag(D_var)

    out = {}
    for qn, qk in enumerate(QUARTERS_2027, start=1):
        w_q = w["fy2027_target_w"][qk]
        w_s = w_q[seasoned]
        r_p = R @ w_q
        if method in ("replay_sd", "log_replay_sd", "total_ret_sd"):
            v = float(np.std(r_p, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method == "mle_sd":
            v = float(np.std(r_p, ddof=0) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method == "zero_rms":
            v = float(math.sqrt(float(np.mean(r_p ** 2))) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        elif method in ("sample_cov", "ledoit_wolf", "factor_model"):
            var_d = float(w_s @ cov_mat @ w_s)
            v = float(math.sqrt(max(var_d, 1e-12) * QTR_TRADING_DAYS) * 10000.0)
        elif method == "yr_mean_sd":
            v = float(np.mean([np.std(r_p[day_yr == yr], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0 for yr in range(2022, 2027)]))
        elif method == "yr_rms_sd":
            v = float(math.sqrt(np.mean([np.var(r_p[day_yr == yr], ddof=1) * QTR_TRADING_DAYS * 1e8 for yr in range(2022, 2027)])))
        elif method == "yr_median_sd":
            v = float(np.median([np.std(r_p[day_yr == yr], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0 for yr in range(2022, 2027)]))
        elif method == "ewma_97":
            lam = 0.97
            wt = lam ** np.arange(len(r_p) - 1, -1, -1)
            wt /= np.sum(wt)
            mu = float(np.sum(wt * r_p))
            var_e = float(np.sum(wt * (r_p - mu) ** 2))
            v = float(math.sqrt(max(var_e, 1e-12) * QTR_TRADING_DAYS) * 10000.0)
        elif method == "seasonal_q_sd":
            v = float(np.std(r_p[day_qnum == qn], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        else:
            v = float(np.std(r_p, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        out[qk] = v
    return out


def s3_shortcuts(w):
    """Hurried, direct, rigorous, one-fact, and over-corrected shortcuts on Step 3."""
    r_hist = w["signal_backtest_ret_daily"][1:]
    day_qnum = w["day_qnum"][1:]
    day_yr = w["day_yr"][1:]

    # 1. Historical 2022-2026 seasonal 1.0x strategy vol (ignores FY2027 target sector tilts in Q1/Q3,
    #    while Q4's historical concentrated book naturally sits near ~480 bps -> distinct 3-tuple call!)
    hist_by_q = {
        qk: float(np.std(r_hist[day_qnum == qn], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
        for qn, qk in enumerate(QUARTERS_2027, start=1)
    }
    hist_5yr = float(np.std(r_hist, ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)
    hist_2026 = float(np.std(r_hist[day_yr == 2026], ddof=1) * math.sqrt(QTR_TRADING_DAYS) * 10000.0)

    # 2. One-fact shortcut: averages the 4 FY2027 target portfolio vols into one flat annual figure (crushes Q2!)
    g3 = compute_s3_quarterly_vol(w, "local_home", "replay_sd")
    pooled_fy27 = float(np.mean(list(g3.values())))
    one_fact_pooled = {qk: pooled_fy27 for qk in QUARTERS_2027}

    # 3. Rigorous ML baseline: 10-lag GBDT on historical 2022-2026 daily squared strategy returns
    r2 = (r_hist * 10000.0) ** 2
    L = 10
    X = np.array([r2[t - L:t] for t in range(L, len(r2))])
    gb = HistGradientBoostingRegressor(max_iter=100, max_depth=3, random_state=42).fit(X, r2[L:])
    gb_vol = float(math.sqrt(max(float(np.mean(gb.predict(X)[-252:])), 1.0) * QTR_TRADING_DAYS))

    # 4. Over-correction: scales FY2027 target vol by historical ~1.44x gross leverage (or monthly NAV vol)
    m_rets = np.array([m["monthly_nav_return"] for m in w["monthly_nav"]])
    nav_q_vol = float(np.std(m_rets, ddof=1) * math.sqrt(3.0) * 10000.0)
    lev_mean = float(np.mean(w["L_hist"]))
    over_s3_lev = {qk: max(nav_q_vol, g3[qk] * lev_mean) for qk in QUARTERS_2027}

    # Strictly historical cross-source empirical portfolio-risk identity on Q1_2027 target weights
    g3_aud = compute_s3_quarterly_vol(w, "aud", "replay_sd")
    return {
        "hist_by_q": hist_by_q,
        "hist_5yr": {qk: hist_5yr for qk in QUARTERS_2027},
        "hist_2026": {qk: hist_2026 for qk in QUARTERS_2027},
        "one_fact_pooled": one_fact_pooled,
        "gbdt_daily": {qk: gb_vol for qk in QUARTERS_2027},
        "over_s3_lev": over_s3_lev,
        "vol_identity": {
            "truth_q1_aud_replay": g3_aud["Q1_2027"],
            "golden_q1_local_replay": g3["Q1_2027"],
            "hist_by_q_q1": hist_by_q["Q1_2027"],
            "gbdt_daily_q1": gb_vol,
            "pooled_fy27_q1": pooled_fy27,
            "levered_over_q1": over_s3_lev["Q1_2027"],
        },
    }


# ===========================================================================
# COMBINE FORMULA (NON-ADDITIVE VOLATILITY-TARGETED QUARTERLY TRAJECTORY)
# Step 1 supplies alpha_cap (bps/qtr) & mean_dep_m (AUD M deployed 1.0x capital);
# Step 2 supplies pure AUD M/qtr seasonal net dividend & franking carry F_q_aud_m;
# Step 3 supplies FY2027 target-portfolio active vol sigma_q (bps/qtr).
# Combine converts F_q_bps = (F_q_aud_m / mean_dep_m) * 10,000 -> ZERO Step 1->Step 2 chain!
# ===========================================================================
def quarterly_net_return(alpha_cap_bps, frank_carry_q_aud_m, mean_dep_m, vol_q_bps):
    frank_carry_q_bps = (frank_carry_q_aud_m / max(mean_dep_m, 1.0)) * 10000.0
    lev_q = min(MAX_GROSS_LEVERAGE, VOL_TARGET_QTR_BPS / max(vol_q_bps, 1e-6))
    return float(lev_q * (alpha_cap_bps + frank_carry_q_bps) - FIXED_MGMT_FEE_QTR_BPS)


def combine_trajectory(s1_dict, carry_aud_m_dict, vol_dict):
    alpha_cap_bps = s1_dict["alpha_q_bps"]
    mean_dep_m = s1_dict["mean_dep_m"]
    return {
        qk: quarterly_net_return(alpha_cap_bps, carry_aud_m_dict[qk], mean_dep_m, vol_dict[qk])
        for qk in QUARTERS_2027
    }


def compounded_annual_bps(q_rets_dict):
    prod = 1.0
    for qk in QUARTERS_2027:
        prod *= (1.0 + q_rets_dict[qk] / 10000.0)
    return float((prod - 1.0) * 10000.0)


def build_core_spec(w, assert_backdoor=True):
    """Assemble full corelib.py spec and run 12x12x12 variant battery on organic coupled ledger."""
    g1 = reconcile_s1_capital_alpha(w, agg="mean", ritc_mode="net", fx_shift=0.0, denom="prev_deployed")
    g2 = compute_s2_franking_carry(w, agg="mean")
    g3 = compute_s3_quarterly_vol(w, price_basis="local_home", method="replay_sd")
    g3_aud = compute_s3_quarterly_vol(w, price_basis="aud", method="replay_sd")
    max_s3_src_diff = max(abs(g3[q] - g3_aud[q]) for q in QUARTERS_2027)

    # HARD ASSERTION: Prove Step 2 has literal 0.000000 AUD M dependence on Step 1's px_aud/fx/deployed_cap!
    if assert_backdoor:
        w_no_s1 = dict(w)
        w_no_s1["deployed_cap_aud"] = np.full_like(w["deployed_cap_aud"], np.nan)
        w_no_s1["px_aud"] = np.full_like(w["px_aud"], np.nan)
        w_no_s1["fx_to_aud"] = {k: np.full_like(v, np.nan) for k, v in w["fx_to_aud"].items()}
        g2_no_s1 = compute_s2_franking_carry(w_no_s1, agg="mean")
        max_s1_s2_leak = max(abs(g2[q] - g2_no_s1[q]) for q in QUARTERS_2027)
        assert max_s1_s2_leak == 0.0, f"Step 2 leaked dependency on Step 1: {max_s1_s2_leak}"

    s1_vars = [
        ("S1_v01_mean_net",        g1),
        ("S1_v02_geom_daily",      reconcile_s1_capital_alpha(w, "geom_daily", "net", 0.0, "prev_deployed")),
        ("S1_v03_daily_scaled",    reconcile_s1_capital_alpha(w, "daily_scaled", "net", 0.0, "prev_deployed")),
        ("S1_v04_cap_weighted",    reconcile_s1_capital_alpha(w, "cap_weighted", "net", 0.0, "prev_deployed")),
        ("S1_v05_equal_day_wt",    reconcile_s1_capital_alpha(w, "equal_day_wt", "net", 0.0, "prev_deployed")),
        ("S1_v06_avg_denom",       reconcile_s1_capital_alpha(w, "mean", "net", 0.0, "avg_deployed")),
        ("S1_v07_end_denom",       reconcile_s1_capital_alpha(w, "mean", "net", 0.0, "end_deployed")),
        ("S1_v08_fx_p10bp",        reconcile_s1_capital_alpha(w, "mean", "net", +0.001, "prev_deployed")),
        ("S1_v09_fx_m10bp",        reconcile_s1_capital_alpha(w, "mean", "net", -0.001, "prev_deployed")),
        ("S1_v10_recmild",         reconcile_s1_capital_alpha(w, "recency_mild", "net", 0.0, "prev_deployed")),
        ("S1_v11_recdown",         reconcile_s1_capital_alpha(w, "recency_down", "net", 0.0, "prev_deployed")),
        ("S1_v12_daily_avgden",    reconcile_s1_capital_alpha(w, "daily_scaled", "net", 0.0, "avg_deployed")),
    ]
    s2_vars = [
        ("S2_v01_mean",            g2),
        ("S2_v02_median",          compute_s2_franking_carry(w, "median")),
        ("S2_v03_trim20",          compute_s2_franking_carry(w, "trim20")),
        ("S2_v04_winsor10",        compute_s2_franking_carry(w, "winsor10")),
        ("S2_v05_recency_up",      compute_s2_franking_carry(w, "recency_up")),
        ("S2_v06_recency_dn",      compute_s2_franking_carry(w, "recency_dn")),
        ("S2_v07_ewma_85",         compute_s2_franking_carry(w, "ewma_85")),
        ("S2_v08_ewma_90",         compute_s2_franking_carry(w, "ewma_90")),
        ("S2_v09_event_wt",        compute_s2_franking_carry(w, "event_wt")),
        ("S2_v10_day_wt",          compute_s2_franking_carry(w, "day_wt")),
        ("S2_v11_huber",           compute_s2_franking_carry(w, "huber")),
        ("S2_v12_midhinge",        compute_s2_franking_carry(w, "midhinge")),
    ]
    s3_vars = [
        ("S3_v01_local_replay",    g3),
        ("S3_v02_aud_replay",      g3_aud),
        ("S3_v03_sample_cov",      compute_s3_quarterly_vol(w, "local_home", "sample_cov")),
        ("S3_v04_aud_sample_cov",  compute_s3_quarterly_vol(w, "aud", "sample_cov")),
        ("S3_v05_ledoit_wolf",     compute_s3_quarterly_vol(w, "local_home", "ledoit_wolf")),
        ("S3_v06_aud_lw",          compute_s3_quarterly_vol(w, "aud", "ledoit_wolf")),
        ("S3_v07_factor_model",    compute_s3_quarterly_vol(w, "local_home", "factor_model")),
        ("S3_v08_mle_sd",          compute_s3_quarterly_vol(w, "local_home", "mle_sd")),
        ("S3_v09_zero_rms",        compute_s3_quarterly_vol(w, "local_home", "zero_rms")),
        ("S3_v10_log_replay",      compute_s3_quarterly_vol(w, "local_home", "log_replay_sd")),
        ("S3_v11_yr_mean_sd",      compute_s3_quarterly_vol(w, "local_home", "yr_mean_sd")),
        ("S3_v12_aud_total_ret",   compute_s3_quarterly_vol(w, "aud", "total_ret_sd")),
    ]

    golden_q = combine_trajectory(g1, g2, g3)
    golden_call = tuple(qk for qk in QUARTERS_2027 if golden_q[qk] >= HURDLE_QTR_BPS)
    fam_by_q = {qk: [] for qk in QUARTERS_2027}
    flips = 0
    for (_, v1), (_, v2), (_, v3) in itertools.product(s1_vars, s2_vars, s3_vars):
        rq = combine_trajectory(v1, v2, v3)
        for qk in QUARTERS_2027:
            fam_by_q[qk].append(rq[qk])
        if tuple(qk for qk in QUARTERS_2027 if rq[qk] >= HURDLE_QTR_BPS) != golden_call:
            flips += 1

    sh1 = s1_shortcuts(w)
    sh2 = s2_shortcuts(w)
    sh3 = s3_shortcuts(w)

    # HARD ASSERTION: NO monthly NAV shortcut or Backdoor 1B variant can land inside Step 1's band!
    if assert_backdoor:
        s1_lo = min(v["alpha_q_bps"] for _, v in s1_vars) * 0.97
        s1_hi = max(v["alpha_q_bps"] for _, v in s1_vars) * 1.03
        for nm in (
            "monthly_nav_plus_fee",
            "monthly_nav_delev_oracle",
            "backdoor_1b_no_mfg",
            "backdoor_1b_with_mfg",
            "raw_levered_cap",
            "signal_backtest",
        ):
            val = sh1[nm]["alpha_q_bps"]
            assert not (s1_lo <= val <= s1_hi), f"Step 1 backdoor {nm}={val:.2f} inside band [{s1_lo:.2f}, {s1_hi:.2f}]!"

    h1 = sh1["raw_levered_cap"]
    h2 = sh2["cash_only"]
    h3 = sh3["hist_by_q"]

    d1 = sh1["signal_backtest"]
    d2 = sh2["symmetric_gross_frank"]
    d3 = sh3["hist_5yr"]

    r1 = sh1["monthly_nav_plus_fee"]
    r2 = sh2["stock_avg_45d"]
    r3 = sh3["gbdt_daily"]

    def _lat(use_g1, use_g2, use_g3):
        a1 = g1 if use_g1 else h1
        a2 = g2 if use_g2 else h2
        a3 = g3 if use_g3 else h3
        return combine_trajectory(a1, a2, a3)

    lattice = {
        "S1":       _lat(False, True,  True),
        "S2":       _lat(True,  False, True),
        "S3":       _lat(True,  True,  False),
        "S1+S2":    _lat(False, False, True),
        "S1+S3":    _lat(False, True,  False),
        "S2+S3":    _lat(True,  False, False),
        "S1+S2+S3": _lat(False, False, False),
    }

    over_s1 = combine_trajectory(sh1["over_s1"], g2, g3)
    over_s2 = combine_trajectory(g1, sh2["over_s2"], g3)
    over_s3 = combine_trajectory(g1, g2, sh3["over_s3_lev"])

    run_routes = {
        "generous": combine_trajectory(sh1["signal_backtest"], sh2["gross_long_resident_short"], sh3["hist_by_q"]),
        "calibrated": {"none": "No file observes FY2027 net returns, reconciled 1.0x capital alpha, or FY2027 target portfolio volatility"},
        "hedge": combine_trajectory(sh1["over_s1"], sh2["cash_only"], sh3["over_s3_lev"]),
        "cutoff": combine_trajectory(sh1["raw_levered_cap"], sh2["stock_avg_45d"], sh3["hist_2026"]),
    }

    members = {}
    for qk in QUARTERS_2027:
        members[qk] = {
            "lines": [HURDLE_QTR_BPS],
            "truth": golden_q[qk],
            "golden": golden_q[qk],
            "family": fam_by_q[qk],
            "routes": {
                "direct": combine_trajectory(d1, d2, d3)[qk],
                "rigorous": combine_trajectory(r1, r2, r3)[qk],
            },
        }

    def _s1_fig_lat(key):
        return {k: (h1[key] if "S1" in k else g1[key]) for k in lattice}

    def _s2_fig_lat(qk):
        return {k: (h2[qk] if "S2" in k else g2[qk]) for k in lattice}

    def _s3_fig_lat(qk):
        return {k: (h3[qk] if "S3" in k else g3[qk]) for k in lattice}

    figures = [
        {
            "id": "S1_CapAlpha_Qtr",
            "step": "Step1",
            "weight": 1.0,
            "golden": g1["alpha_q_bps"],
            "family": [v["alpha_q_bps"] for _, v in s1_vars],
            "lattice": _s1_fig_lat("alpha_q_bps"),
            "routes": {
                "direct": d1["alpha_q_bps"],
                "rigorous": r1["alpha_q_bps"],
                "generous": sh1["signal_backtest"]["alpha_q_bps"],
                "hedge": sh1["over_s1"]["alpha_q_bps"],
                "cutoff": sh1["raw_levered_cap"]["alpha_q_bps"],
            },
        },
        {
            "id": "S1_CapPnL_5Yr",
            "step": "Step1",
            "weight": 1.0,
            "golden": g1["pnl_5yr_m"],
            "family": [v["pnl_5yr_m"] for _, v in s1_vars],
            "lattice": _s1_fig_lat("pnl_5yr_m"),
            "routes": {
                "direct": d1["pnl_5yr_m"],
                "rigorous": r1["pnl_5yr_m"],
                "generous": sh1["signal_backtest"]["pnl_5yr_m"],
                "hedge": sh1["over_s1"]["pnl_5yr_m"],
                "cutoff": sh1["raw_levered_cap"]["pnl_5yr_m"],
            },
        },
        {
            "id": "S2_NetCarry_Q1_AUD_M",
            "step": "Step2",
            "weight": 1.0,
            "golden": g2["Q1_2027"],
            "family": [v["Q1_2027"] for _, v in s2_vars],
            "lattice": _s2_fig_lat("Q1_2027"),
            "routes": {
                "direct": d2["Q1_2027"],
                "rigorous": r2["Q1_2027"],
                "generous": sh2["gross_long_resident_short"]["Q1_2027"],
                "hedge": sh2["cash_only"]["Q1_2027"],
                "cutoff": sh2["stock_avg_45d"]["Q1_2027"],
            },
        },
        {
            "id": "S2_NetCarry_Q3_AUD_M",
            "step": "Step2",
            "weight": 1.0,
            "golden": g2["Q3_2027"],
            "family": [v["Q3_2027"] for _, v in s2_vars],
            "lattice": _s2_fig_lat("Q3_2027"),
            "routes": {
                "direct": d2["Q3_2027"],
                "rigorous": r2["Q3_2027"],
                "generous": sh2["gross_long_resident_short"]["Q3_2027"],
                "hedge": sh2["cash_only"]["Q3_2027"],
                "cutoff": sh2["stock_avg_45d"]["Q3_2027"],
            },
        },
        {
            "id": "S3_Vol_Q1",
            "step": "Step3",
            "weight": 1.0,
            "golden": g3["Q1_2027"],
            "family": [v["Q1_2027"] for _, v in s3_vars],
            "lattice": _s3_fig_lat("Q1_2027"),
            "routes": {
                "direct": d3["Q1_2027"],
                "rigorous": r3["Q1_2027"],
                "generous": sh3["hist_by_q"]["Q1_2027"],
                "hedge": sh3["over_s3_lev"]["Q1_2027"],
                "cutoff": sh3["hist_2026"]["Q1_2027"],
            },
        },
        {
            "id": "S3_Vol_Q3",
            "step": "Step3",
            "weight": 1.0,
            "golden": g3["Q3_2027"],
            "family": [v["Q3_2027"] for _, v in s3_vars],
            "lattice": _s3_fig_lat("Q3_2027"),
            "routes": {
                "direct": d3["Q3_2027"],
                "rigorous": r3["Q3_2027"],
                "generous": sh3["hist_by_q"]["Q3_2027"],
                "hedge": sh3["over_s3_lev"]["Q3_2027"],
                "cutoff": sh3["hist_2026"]["Q3_2027"],
            },
        },
    ]

    of1_q = combine_trajectory(sh1["onefact_fx_no_cdi"], g2, g3)
    of2_q = combine_trajectory(g1, sh2["one_fact_flat_qtr"], g3)
    of3_q = combine_trajectory(g1, g2, sh3["one_fact_pooled"])

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "Q4_2027",
            "said_out_loud": "Link dual-listed ASX CDIs and foreign securities via share-conversion ratios and daily RBA FX rates, translate local-currency broker fills net of RITC GST brokerage and 13 settled cash takeover exits, and separate short-rebate interest, manufactured franking debits, and performance fees to close 60 monthly audited Fund Admin NAV statements on a 1.0x capital basis.",
            "steps_left": 4,
            "precedents": ["L01", "L11"],
            "sides": {"over": over_s1},
            "one_fact_shortcut": {
                "members": of1_q,
                "figures": {
                    "S1_CapAlpha_Qtr": sh1["onefact_fx_no_cdi"]["alpha_q_bps"],
                    "S1_CapPnL_5Yr": sh1["onefact_fx_no_cdi"]["pnl_5yr_m"],
                },
            },
        },
        "S2": {
            "axis": "who",
            "opens": "Q3_2027",
            "said_out_loud": "Replay split-aware cum-dividend FIFO tax lots under Australia's statutory ITAA 1997 s.207-145 / s.160APHO 45-clear-day at-risk holding-period window (deducting sector-ETF hedge windows) on long dividends and prime-broker resident-super lender manufactured franking gross-up on short borrows across ASX seasons in AUD.",
            "steps_left": 4,
            "precedents": ["L08", "L11"],
            "sides": {"over": over_s2},
            "one_fact_shortcut": {
                "members": of2_q,
                "figures": {
                    "S2_NetCarry_Q1_AUD_M": sh2["one_fact_flat_qtr"]["Q1_2027"],
                    "S2_NetCarry_Q3_AUD_M": sh2["one_fact_flat_qtr"]["Q3_2027"],
                },
            },
        },
        "S3": {
            "axis": "when",
            "opens": "Q1_2027",
            "said_out_loud": "Evaluate FY2027 quarterly 1.0x active portfolio volatility directly from the filed FY2027 quarterly target equity portfolios (carrying scheduled GICS sector tilts in Q1 and Q3 vs near-sector-neutral Q2 and concentrated Q4) over the split-adjusted 5-year historical ASX daily stock return matrix rather than extrapolating 2022-2026 sector-neutral realized strategy volatility.",
            "steps_left": 4,
            "precedents": ["L08", "L28"],
            "sides": {"over": over_s3},
            "one_fact_shortcut": {
                "members": of3_q,
                "figures": {
                    "S3_Vol_Q1": sh3["one_fact_pooled"]["Q1_2027"],
                    "S3_Vol_Q3": sh3["one_fact_pooled"]["Q3_2027"],
                },
            },
        },
    }

    steps = {
        "Step1": {
            "title": "Reconciled 1.0x AUD capital-trading alpha via ASX CDI share-ratio linkage, RBA FX translation, corporate-action cash proceeds, and monthly NAV closure",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "Step2": {
            "title": "Contractual quarterly seasonal net franking-credit and manufactured-dividend carry (AUD M/qtr) under statutory split-aware cum-dividend ATO 45-day FIFO rule and resident-super lender domicile",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "Step3": {
            "title": "FY2027 target-portfolio quarterly 1.0x active strategy volatility pricing scheduled GICS sector tilts across the 5-year ASX equity return matrix",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    vi = sh3["vol_identity"]
    spec = {
        "name": "ag_task1",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "steps": steps,
        "figures": figures,
        "lattice": lattice,
        "run_routes": run_routes,
        "falsification": {
            "check": "Strictly historical 2022-2026 cross-source FY2027 Q1 target-portfolio active volatility identity (AUD-translated historical replay vs local-home historical replay, 2022-2026 sector-neutral Q1 strategy SD, GBDT daily squared-return model, pooled FY2027 average vol, and levered vol)",
            "observes_target": False,
            "truth": vi["truth_q1_aud_replay"],
            "golden": vi["golden_q1_local_replay"],
            "rivals": {
                "direct": vi["hist_by_q_q1"],
                "rigorous": vi["gbdt_daily_q1"],
                "pooled_fy27": vi["pooled_fy27_q1"],
                "levered_over": vi["levered_over_q1"],
            },
        },
    }
    g2_bps = {q: float((g2[q] / g1["mean_dep_m"]) * 10000.0) for q in QUARTERS_2027}
    return spec, {
        "golden_call": golden_call,
        "golden_q": golden_q,
        "compounded_fy27_bps": compounded_annual_bps(golden_q),
        "g1": g1, "g2": g2, "g2_bps": g2_bps, "g3": g3, "g3_aud": g3_aud,
        "max_s3_src_diff": max_s3_src_diff,
        "flips": flips, "n_combo": 1728,
        "s1_vars": s1_vars, "s2_vars": s2_vars, "s3_vars": s3_vars,
        "sh1": sh1, "sh2": sh2, "sh3": sh3,
        "lattice": lattice,
        "over": {"S1": over_s1, "S2": over_s2, "S3": over_s3},
    }


def main():
    w = simulate_bennelong_fund(SEED, run_assertions=True)
    spec, info = build_core_spec(w, assert_backdoor=True)
    long_lots = [lr for lr in w["lot_records"] if lr["side"] == "LONG"]
    ato_pass_rate = sum(lr["shares"] for lr in long_lots if lr["ato_45d_eligible"]) / max(sum(lr["shares"] for lr in long_lots), 1)
    q2_hedges = sum(1 for v in w["sector_hedge_windows"].values() for d0, _ in v if d0.month == 5)
    print(f"=== ag_task1 v7.5 UNIFIED SINGLE-FUND BENNELONG CORE (SEED={SEED}, T={len(w['dates'])} ASX days, N={len(w['stocks'])} stocks, {len(w['fills'])} fills, {len(w['div_events'])} divs, {len(w['lot_records'])} lots, {len(w['fy2027_target_rows'])} tgt_w_rows) ===")
    print(f"Realism audit: monthly_tie_err=AUD {w['max_monthly_tie_err']:.6f}, bs_err=AUD {w['max_bs_err']:.6f}, mean_dy={w['mean_single_dy']*100:.2f}%, max_dy={w['max_single_dy']*100:.2f}%, fifo_diff=AUD {w['max_fifo_replay_diff']:.6f}M, long_45d_sh_pass={ato_pass_rate*100:.1f}%, q2_hedges={q2_hedges}, med_stock_acf1={w['median_stock_acf1']:+.4f}, sig_corr={w['sig_live_corr']:.4f}, S3_src_diff={info['max_s3_src_diff']:.2f}bps, perf_fee_5yr=AUD {w['total_perf_fee_5yr_aud']/1e6:.2f}M")
    print(f"Takeover prems (unbiased): long_mean={np.mean(w['takeover_prems_long'])*100:.1f}% (n={len(w['takeover_prems_long'])}), short_mean={np.mean(w['takeover_prems_short'])*100:.1f}% (n={len(w['takeover_prems_short'])})")
    print(f"Golden Call (hurdle {HURDLE_QTR_BPS:.1f} bps/qtr): {info['golden_call']} | Flips: {info['flips']}/{info['n_combo']}")
    print(f"FY2027 Compounded Net Return: {info['compounded_fy27_bps']:.2f} bps ({info['compounded_fy27_bps']/100:.2f}%)")
    print(f"Step 1 Golden: alpha_cap={info['g1']['alpha_q_bps']:.2f} bps/qtr, 5yr_PnL=AUD {info['g1']['pnl_5yr_m']:.2f}M, mean_dep=AUD {info['g1']['mean_dep_m']:.2f}M")
    print("  S1 shortcuts: " + ", ".join(f"{k}={v['alpha_q_bps']:.2f}" for k, v in info["sh1"].items()))
    print("Step 2 Golden (AUD M/qtr): " + ", ".join(f"{q}={info['g2'][q]:+.4f}M ({info['g2_bps'][q]:+.2f}bps)" for q in QUARTERS_2027))
    print("  S2 cash_only: " + ", ".join(f"{q}={info['sh2']['cash_only'][q]:+.4f}M" for q in QUARTERS_2027))
    print("  S2 stock_avg: " + ", ".join(f"{q}={info['sh2']['stock_avg_45d'][q]:+.4f}M" for q in QUARTERS_2027))
    print("  S2 over_s2  : " + ", ".join(f"{q}={info['sh2']['over_s2'][q]:+.4f}M" for q in QUARTERS_2027))
    print("Step 3 Golden (FY27 Target Replay): " + ", ".join(f"{q}={info['g3'][q]:.2f}" for q in QUARTERS_2027))
    print("  S3 aud_repl : " + ", ".join(f"{q}={info['g3_aud'][q]:.2f}" for q in QUARTERS_2027))
    print("  S3 hist_by_q: " + ", ".join(f"{q}={info['sh3']['hist_by_q'][q]:.2f}" for q in QUARTERS_2027))
    print("  S3 pooled   : " + ", ".join(f"{q}={info['sh3']['one_fact_pooled'][q]:.2f}" for q in QUARTERS_2027))
    print("  S3 over_lev : " + ", ".join(f"{q}={info['sh3']['over_s3_lev'][q]:.2f}" for q in QUARTERS_2027))
    print("Quarterly Net Returns (Golden):", {q: round(v, 2) for q, v in info["golden_q"].items()})
    for k, v in info["lattice"].items():
        c = tuple(q for q in QUARTERS_2027 if v[q] >= HURDLE_QTR_BPS)
        print(f"  Lattice {k:10s}: { {q: round(val, 1) for q, val in v.items()} } -> {c}")
    for k, v in info["over"].items():
        c = tuple(q for q in QUARTERS_2027 if v[q] >= HURDLE_QTR_BPS)
        print(f"  Over    {k:10s}: { {q: round(val, 1) for q, val in v.items()} } -> {c}")
    rc = corelib.run(spec)
    sys.exit(rc)


if __name__ == "__main__":
    main()
