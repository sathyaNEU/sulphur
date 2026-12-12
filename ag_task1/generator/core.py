#!/usr/bin/env python3
"""ag_task1 v4 core proof: Telok Ayer Endowment Foundation (Singapore, SGD)
2027 Volatility-Overlay Mandate Pricing & Selection.

Domain: quantitative-finance / volatility-derivatives-pricing / forecasting
Decision: rank_n_name_one (lowest total projected 2027 economic cost in SGD M;
          passed to corelib as negative cost = net economic cash flow so top_k k=1
          selects Harbour Dispersion Overlay).
Three strictly independent ALL-HARD open lessons (0 closed strategies, 0 approved reuse,
0 live-build collisions, 0/6 house-template tells):
  Step 1 (calendar_grid_shift): Event-date-anchored continuous HAR-RV + floating
         Lunar New Year / MAS MPS / semi-annual index rebalance jump variance across
         contracted 2027 date windows (with 2026's real 53-ISO-week rollover).
  Step 2 (customer_specific_response): Constituent-level dealer-gamma-signed forward
         skew-carry sensitivity off the 31 Dec 2026 SORA-SOFR forward strip, where a
         50/50 within-sleeve long/short gamma split and quarterly sign rotations cancel
         pooled, sleeve-FE, two-way FE, and static-constituent regressions to zero.
  Step 3 (experiment_reaches_one_reader): Multi-consumer live volatility-surface feed
         degradation loss combining Reader 1 (2026 collar-roll randomized shadow pilot),
         Reader 2 (intraday session-matched delta-hedging slippage), and Reader 3
         (T+1 settled CCP fallback variation-margin add-ons).
"""
import datetime as dt
import itertools
import json
import math
import os
import sys
import numpy as np
from scipy.optimize import minimize

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 4109

MANDATES = [
    "Harbour Dispersion Overlay",
    "Shenton Tail Protector",
    "Equatorial Dynamic Corridor",
    "Marina Variance Shield",
    "Straits Calendar Collar",
]

SLEEVES = [
    "Singapore Banking",
    "Singapore Industrial REITs",
    "Japan Export Industrials",
    "Taiwan Semiconductors",
    "Australia Resources",
    "ASEAN Telecoms",
    "Asia Healthcare",
    "Regional Maritime",
]

FEED_TIERS = [
    "Direct SGX Multicast",
    "Dual-Feed Redundant",
    "Consolidated Vendor A",
    "Dealer-Polled Composite",
]

# Fixed annual structuring & dealer management fees (SGD M, filed in Mandate_Terms)
FIXED_FEES = {
    "Harbour Dispersion Overlay": 4.95,
    "Shenton Tail Protector": 4.85,
    "Equatorial Dynamic Corridor": 0.40,
    "Marina Variance Shield": 2.45,
    "Straits Calendar Collar": 1.00,
}

# Designated market-data feed tier per mandate (filed in Mandate_Terms)
MANDATE_FEED = {
    "Harbour Dispersion Overlay": "Dual-Feed Redundant",
    "Shenton Tail Protector": "Direct SGX Multicast",
    "Equatorial Dynamic Corridor": "Dealer-Polled Composite",
    "Marina Variance Shield": "Direct SGX Multicast",
    "Straits Calendar Collar": "Dual-Feed Redundant",
}

# Variance-notional multiplier per mandate (SGD M per 1,000 summed daily annualized-var pts)
# Equivalently: VarCarry_m = VAR_NOTIONAL_M * sum_{t in W_m} RV_t / 1000.0
VAR_NOTIONAL = {
    "Harbour Dispersion Overlay": 0.210,
    "Shenton Tail Protector": 0.200,
    "Equatorial Dynamic Corridor": 0.145,
    "Marina Variance Shield": 0.195,
    "Straits Calendar Collar": 0.215,
}

# Contracted 2027 sleeve weights per mandate (sum to 1.0, applied to SGD 480M notional)
# 2026Q4 year-end dealer gamma tilts:
#   Long-gamma (+0.78): Singapore Banking, Australia Resources, Japan Export Industrials
#   Short-gamma (-0.78): Singapore Industrial REITs, Taiwan Semiconductors, ASEAN Telecoms
#   Neutral (0.00): Asia Healthcare, Regional Maritime
MANDATE_SLEEVE_WEIGHTS = {
    "Harbour Dispersion Overlay": {
        "Singapore Banking": 0.34,
        "Australia Resources": 0.28,
        "Japan Export Industrials": 0.22,
        "Asia Healthcare": 0.08,
        "Regional Maritime": 0.08,
        "Singapore Industrial REITs": 0.00,
        "Taiwan Semiconductors": 0.00,
        "ASEAN Telecoms": 0.00,
    },
    "Shenton Tail Protector": {
        "Singapore Banking": 0.12,
        "Australia Resources": 0.12,
        "Japan Export Industrials": 0.12,
        "Asia Healthcare": 0.16,
        "Regional Maritime": 0.16,
        "Singapore Industrial REITs": 0.12,
        "Taiwan Semiconductors": 0.10,
        "ASEAN Telecoms": 0.10,
    },
    "Equatorial Dynamic Corridor": {
        "Singapore Banking": 0.30,
        "Australia Resources": 0.26,
        "Japan Export Industrials": 0.22,
        "Asia Healthcare": 0.11,
        "Regional Maritime": 0.11,
        "Singapore Industrial REITs": 0.00,
        "Taiwan Semiconductors": 0.00,
        "ASEAN Telecoms": 0.00,
    },
    "Marina Variance Shield": {
        "Singapore Banking": 0.00,
        "Australia Resources": 0.00,
        "Japan Export Industrials": 0.00,
        "Asia Healthcare": 0.06,
        "Regional Maritime": 0.06,
        "Singapore Industrial REITs": 0.34,
        "Taiwan Semiconductors": 0.30,
        "ASEAN Telecoms": 0.24,
    },
    "Straits Calendar Collar": {
        "Singapore Banking": 0.14,
        "Australia Resources": 0.12,
        "Japan Export Industrials": 0.12,
        "Asia Healthcare": 0.12,
        "Regional Maritime": 0.12,
        "Singapore Industrial REITs": 0.14,
        "Taiwan Semiconductors": 0.12,
        "ASEAN Telecoms": 0.12,
    },
}

ENDOWMENT_NOTIONAL_M = 480.0  # SGD millions

# ---------------------------------------------------------------------------
# REAL 2021-2027 SINGAPORE TRADING CALENDAR & FLOATING MARKET EVENTS
# ---------------------------------------------------------------------------
# Public holidays (non-trading days) per year
PUBLIC_HOLIDAYS = {
    2021: [
        dt.date(2021, 1, 1), dt.date(2021, 2, 12), dt.date(2021, 2, 15),
        dt.date(2021, 4, 2), dt.date(2021, 5, 3), dt.date(2021, 5, 13),
        dt.date(2021, 5, 26), dt.date(2021, 7, 20), dt.date(2021, 8, 9),
        dt.date(2021, 11, 4), dt.date(2021, 12, 24),
    ],
    2022: [
        dt.date(2022, 1, 3), dt.date(2022, 2, 1), dt.date(2022, 2, 2),
        dt.date(2022, 4, 15), dt.date(2022, 5, 2), dt.date(2022, 5, 3),
        dt.date(2022, 5, 16), dt.date(2022, 7, 11), dt.date(2022, 8, 9),
        dt.date(2022, 10, 24), dt.date(2022, 12, 26),
    ],
    2023: [
        dt.date(2023, 1, 2), dt.date(2023, 1, 23), dt.date(2023, 1, 24),
        dt.date(2023, 4, 7), dt.date(2023, 4, 24), dt.date(2023, 5, 1),
        dt.date(2023, 6, 2), dt.date(2023, 6, 29), dt.date(2023, 8, 9),
        dt.date(2023, 11, 13), dt.date(2023, 12, 25),
    ],
    2024: [
        dt.date(2024, 1, 1), dt.date(2024, 2, 12), dt.date(2024, 2, 13),
        dt.date(2024, 3, 29), dt.date(2024, 4, 10), dt.date(2024, 5, 1),
        dt.date(2024, 5, 22), dt.date(2024, 6, 17), dt.date(2024, 8, 9),
        dt.date(2024, 10, 31), dt.date(2024, 12, 25),
    ],
    2025: [
        dt.date(2025, 1, 1), dt.date(2025, 1, 29), dt.date(2025, 1, 30),
        dt.date(2025, 3, 31), dt.date(2025, 4, 18), dt.date(2025, 5, 1),
        dt.date(2025, 5, 12), dt.date(2025, 6, 6), dt.date(2025, 8, 11),
        dt.date(2025, 10, 20), dt.date(2025, 12, 25),
    ],
    2026: [
        dt.date(2026, 1, 1), dt.date(2026, 2, 17), dt.date(2026, 2, 18),
        dt.date(2026, 3, 20), dt.date(2026, 4, 3), dt.date(2026, 5, 1),
        dt.date(2026, 5, 27), dt.date(2026, 6, 1), dt.date(2026, 8, 10),
        dt.date(2026, 11, 9), dt.date(2026, 12, 25),
    ],
    2027: [
        dt.date(2027, 1, 1), dt.date(2027, 2, 8), dt.date(2027, 2, 9),
        dt.date(2027, 3, 10), dt.date(2027, 3, 26), dt.date(2027, 5, 3),
        dt.date(2027, 5, 17), dt.date(2027, 5, 20), dt.date(2027, 8, 9),
        dt.date(2027, 10, 28), dt.date(2027, 12, 27),
    ],
}

# 10 market-calendar milestone types per year (3 ACTIVE jump events + 7 INACTIVE routine milestones)
# Active jump events move meaningfully across ISO weeks (especially with 2026's 53-ISO-week year
# and Lunar / Policy / Rebalance date shifts!):
#   1. LNY_REOPEN: first trading day after Lunar New Year holidays
#      2021 Feb 16 (W07), 2022 Feb 03 (W05), 2023 Jan 25 (W04), 2024 Feb 14 (W07),
#      2025 Jan 31 (W05), 2026 Feb 19 (W08) -> 2027 Feb 10 (W06)!
#   2. MAS_MPS_RELEASE: semi-annual Monetary Authority policy statement (shifts between W15/W16 and W41/W42!)
#      Historical mostly W16 (Apr 19-21) & W42 (Oct 18-20) -> 2027 shifts to Apr 12 (W15) & Oct 11 (W41)!
#   3. REGIONAL_INDEX_REBAL: semi-annual ASEAN/APAC benchmark rebalance effective close
#      Historical mostly W23 (Jun 2-5) & W49 (Dec 2-5) -> 2027 shifts to May 26 (W21) & Nov 24 (W47)!
def build_calendar_events():
    """Return list of dicts: (event_date, event_type, is_active_jump_truth)."""
    events = {
        2021: [
            (dt.date(2021, 2, 16), "LNY_REOPEN"),
            (dt.date(2021, 4, 21), "MAS_MPS_RELEASE"),
            (dt.date(2021, 10, 20), "MAS_MPS_RELEASE"),
            (dt.date(2021, 6, 4), "REGIONAL_INDEX_REBAL"),
            (dt.date(2021, 12, 3), "REGIONAL_INDEX_REBAL"),
            # 7 inactive routine market calendar milestones
            (dt.date(2021, 4, 5), "EASTER_REOPEN"),
            (dt.date(2021, 5, 14), "HARI_RAYA_REOPEN"),
            (dt.date(2021, 5, 27), "VESAK_REOPEN"),
            (dt.date(2021, 8, 10), "NATIONAL_DAY_REOPEN"),
            (dt.date(2021, 11, 5), "DEEPAVALI_REOPEN"),
            (dt.date(2021, 3, 19), "QUARTERLY_FUT_ROLL"),
            (dt.date(2021, 9, 17), "QUARTERLY_FUT_ROLL"),
        ],
        2022: [
            (dt.date(2022, 2, 3), "LNY_REOPEN"),
            (dt.date(2022, 4, 20), "MAS_MPS_RELEASE"),
            (dt.date(2022, 10, 19), "MAS_MPS_RELEASE"),
            (dt.date(2022, 6, 3), "REGIONAL_INDEX_REBAL"),
            (dt.date(2022, 12, 2), "REGIONAL_INDEX_REBAL"),
            (dt.date(2022, 4, 18), "EASTER_REOPEN"),
            (dt.date(2022, 5, 4), "HARI_RAYA_REOPEN"),
            (dt.date(2022, 5, 17), "VESAK_REOPEN"),
            (dt.date(2022, 8, 10), "NATIONAL_DAY_REOPEN"),
            (dt.date(2022, 10, 25), "DEEPAVALI_REOPEN"),
            (dt.date(2022, 3, 18), "QUARTERLY_FUT_ROLL"),
            (dt.date(2022, 9, 16), "QUARTERLY_FUT_ROLL"),
        ],
        2023: [
            (dt.date(2023, 1, 25), "LNY_REOPEN"),
            (dt.date(2023, 4, 19), "MAS_MPS_RELEASE"),
            (dt.date(2023, 10, 18), "MAS_MPS_RELEASE"),
            (dt.date(2023, 6, 8), "REGIONAL_INDEX_REBAL"),
            (dt.date(2023, 12, 4), "REGIONAL_INDEX_REBAL"),
            (dt.date(2023, 4, 10), "EASTER_REOPEN"),
            (dt.date(2023, 4, 25), "HARI_RAYA_REOPEN"),
            (dt.date(2023, 6, 5), "VESAK_REOPEN"),
            (dt.date(2023, 8, 10), "NATIONAL_DAY_REOPEN"),
            (dt.date(2023, 11, 14), "DEEPAVALI_REOPEN"),
            (dt.date(2023, 3, 17), "QUARTERLY_FUT_ROLL"),
            (dt.date(2023, 9, 15), "QUARTERLY_FUT_ROLL"),
        ],
        2024: [
            (dt.date(2024, 2, 14), "LNY_REOPEN"),
            (dt.date(2024, 4, 18), "MAS_MPS_RELEASE"),
            (dt.date(2024, 10, 17), "MAS_MPS_RELEASE"),
            (dt.date(2024, 6, 4), "REGIONAL_INDEX_REBAL"),
            (dt.date(2024, 12, 3), "REGIONAL_INDEX_REBAL"),
            (dt.date(2024, 4, 1), "EASTER_REOPEN"),
            (dt.date(2024, 4, 11), "HARI_RAYA_REOPEN"),
            (dt.date(2024, 5, 23), "VESAK_REOPEN"),
            (dt.date(2024, 8, 12), "NATIONAL_DAY_REOPEN"),
            (dt.date(2024, 11, 1), "DEEPAVALI_REOPEN"),
            (dt.date(2024, 3, 15), "QUARTERLY_FUT_ROLL"),
            (dt.date(2024, 9, 20), "QUARTERLY_FUT_ROLL"),
        ],
        2025: [
            (dt.date(2025, 1, 31), "LNY_REOPEN"),
            (dt.date(2025, 4, 16), "MAS_MPS_RELEASE"),
            (dt.date(2025, 10, 15), "MAS_MPS_RELEASE"),
            (dt.date(2025, 6, 3), "REGIONAL_INDEX_REBAL"),
            (dt.date(2025, 12, 2), "REGIONAL_INDEX_REBAL"),
            (dt.date(2025, 4, 21), "EASTER_REOPEN"),
            (dt.date(2025, 4, 1), "HARI_RAYA_REOPEN"),
            (dt.date(2025, 5, 13), "VESAK_REOPEN"),
            (dt.date(2025, 8, 12), "NATIONAL_DAY_REOPEN"),
            (dt.date(2025, 10, 21), "DEEPAVALI_REOPEN"),
            (dt.date(2025, 3, 21), "QUARTERLY_FUT_ROLL"),
            (dt.date(2025, 9, 19), "QUARTERLY_FUT_ROLL"),
        ],
        2026: [
            # NOTE: 2026 has 53 ISO weeks (2026-12-31 = W53)!
            (dt.date(2026, 2, 19), "LNY_REOPEN"),      # ISO W08
            (dt.date(2026, 4, 15), "MAS_MPS_RELEASE"), # ISO W16
            (dt.date(2026, 10, 14), "MAS_MPS_RELEASE"),# ISO W42
            (dt.date(2026, 6, 5), "REGIONAL_INDEX_REBAL"), # ISO W23
            (dt.date(2026, 12, 2), "REGIONAL_INDEX_REBAL"),# ISO W49
            (dt.date(2026, 4, 6), "EASTER_REOPEN"),
            (dt.date(2026, 3, 23), "HARI_RAYA_REOPEN"),
            (dt.date(2026, 6, 2), "VESAK_REOPEN"),
            (dt.date(2026, 8, 11), "NATIONAL_DAY_REOPEN"),
            (dt.date(2026, 11, 10), "DEEPAVALI_REOPEN"),
            (dt.date(2026, 3, 20), "QUARTERLY_FUT_ROLL"),
            (dt.date(2026, 9, 18), "QUARTERLY_FUT_ROLL"),
        ],
        2027: [
            # In 2027, floating dates + 2026 53-week rollover place ALL 5 active jump
            # events inside Straits Calendar Collar's exact coverage windows (W06, W15, W21, W41, W47),
            # while Harbour Dispersion Overlay covers the historical ISO weeks (W07/W08, W16, W23, W42, W49)
            # that now hold ZERO active jump events (only inactive holidays EASTER/VESAK/NAT_DAY)!
            (dt.date(2027, 2, 10), "LNY_REOPEN"),      # ISO W06
            (dt.date(2027, 4, 12), "MAS_MPS_RELEASE"), # ISO W15
            (dt.date(2027, 10, 11), "MAS_MPS_RELEASE"),# ISO W41
            (dt.date(2027, 5, 26), "REGIONAL_INDEX_REBAL"), # ISO W21
            (dt.date(2027, 11, 24), "REGIONAL_INDEX_REBAL"),# ISO W47
            (dt.date(2027, 3, 29), "EASTER_REOPEN"),   # ISO W13 (inactive)
            (dt.date(2027, 3, 11), "HARI_RAYA_REOPEN"),# ISO W10 (inactive)
            (dt.date(2027, 5, 21), "VESAK_REOPEN"),    # ISO W20 (inactive)
            (dt.date(2027, 8, 10), "NATIONAL_DAY_REOPEN"), # ISO W32 (inactive)
            (dt.date(2027, 10, 29), "DEEPAVALI_REOPEN"),   # ISO W43 (inactive)
            (dt.date(2027, 3, 19), "QUARTERLY_FUT_ROLL"),  # ISO W11 (inactive)
            (dt.date(2027, 9, 17), "QUARTERLY_FUT_ROLL"),  # ISO W37 (inactive)
        ],
    }
    return events


def build_trading_days(year_start=2021, year_end=2027):
    hols = {d for y in range(year_start, year_end + 1) for d in PUBLIC_HOLIDAYS[y]}
    days = []
    cur = dt.date(year_start, 1, 1)
    end = dt.date(year_end, 12, 31)
    while cur <= end:
        if cur.weekday() < 5 and cur not in hols:
            days.append(cur)
        cur += dt.timedelta(days=1)
    return days


# Contracted 2027 date windows per mandate (5 windows of ~10 trading days = ~50 trading days each)
MANDATE_WINDOWS_2027 = {
    # Harbour Dispersion Overlay covers the historical ISO-week hotspots (W07-W08, W16-W17, W23, W42, W49)
    # PLUS inactive holiday windows (Easter/Vesak/National Day) -> ZERO active 2027 jump events!
    # Also includes 3 inactive holidays inside its windows so blind all-holiday over-correction penalizes Harbour!
    "Harbour Dispersion Overlay": [
        (dt.date(2027, 2, 16), dt.date(2027, 2, 26)),  # W07-W08 (historical LNY hotspot; 0 active in 2027)
        (dt.date(2027, 3, 29), dt.date(2027, 4, 2)),   # W13 (EASTER_REOPEN inactive)
        (dt.date(2027, 4, 19), dt.date(2027, 4, 30)),  # W16-W17 (historical MAS MPS hotspot; 0 active in 2027)
        (dt.date(2027, 5, 20), dt.date(2027, 5, 21)),  # W20 (VESAK_REOPEN inactive)
        (dt.date(2027, 6, 7), dt.date(2027, 6, 18)),   # W23-W24 (historical Rebal hotspot; 0 active in 2027)
        (dt.date(2027, 8, 10), dt.date(2027, 8, 13)),  # W32 (NATIONAL_DAY_REOPEN inactive)
        (dt.date(2027, 10, 18), dt.date(2027, 10, 29)),# W42-W43 (historical MAS MPS + DEEPAVALI inactive)
        (dt.date(2027, 12, 6), dt.date(2027, 12, 13)), # W49-W50 (historical Rebal hotspot; 0 active in 2027)
    ],
    # Straits Calendar Collar covers ALL 5 active 2027 floating jump dates (W06, W15, W21, W41, W47)
    # which were QUIET in 2021-2026 ISO-week averages!
    "Straits Calendar Collar": [
        (dt.date(2027, 2, 5), dt.date(2027, 2, 15)),   # catches LNY_REOPEN (Feb 10, W06)
        (dt.date(2027, 4, 8), dt.date(2027, 4, 16)),   # catches MAS_MPS_RELEASE (Apr 12, W15)
        (dt.date(2027, 5, 24), dt.date(2027, 6, 4)),   # catches REGIONAL_INDEX_REBAL (May 26, W21)
        (dt.date(2027, 10, 7), dt.date(2027, 10, 15)), # catches MAS_MPS_RELEASE (Oct 11, W41)
        (dt.date(2027, 11, 22), dt.date(2027, 12, 3)), # catches REGIONAL_INDEX_REBAL (Nov 24, W47)
        (dt.date(2027, 7, 12), dt.date(2027, 7, 23)),  # quiet filler to ~50 trading days
    ],
    # Shenton Tail Protector: covers 1 active jump event (LNY_REOPEN) + quiet non-holiday windows
    "Shenton Tail Protector": [
        (dt.date(2027, 2, 5), dt.date(2027, 2, 15)),   # catches LNY_REOPEN (1 active)
        (dt.date(2027, 3, 1), dt.date(2027, 3, 10)),   # quiet
        (dt.date(2027, 6, 21), dt.date(2027, 7, 2)),   # quiet
        (dt.date(2027, 7, 26), dt.date(2027, 8, 6)),   # quiet
        (dt.date(2027, 9, 1), dt.date(2027, 9, 14)),   # quiet
        (dt.date(2027, 11, 8), dt.date(2027, 11, 19)), # quiet
    ],
    # Equatorial Dynamic Corridor: covers quiet non-jump windows (0 active events) so FeedDrag is its clean differentiator
    "Equatorial Dynamic Corridor": [
        (dt.date(2027, 1, 11), dt.date(2027, 1, 22)),  # quiet
        (dt.date(2027, 3, 1), dt.date(2027, 3, 12)),   # quiet
        (dt.date(2027, 5, 4), dt.date(2027, 5, 14)),   # quiet
        (dt.date(2027, 7, 5), dt.date(2027, 7, 16)),   # quiet
        (dt.date(2027, 8, 23), dt.date(2027, 9, 3)),   # quiet
        (dt.date(2027, 11, 1), dt.date(2027, 11, 12)), # quiet
    ],
    # Marina Variance Shield: covers 1 active jump event (Spring MPS) + quiet windows so SkewBasis is its clean differentiator
    "Marina Variance Shield": [
        (dt.date(2027, 1, 11), dt.date(2027, 1, 22)),  # quiet
        (dt.date(2027, 4, 8), dt.date(2027, 4, 16)),   # catches Spring MAS_MPS_RELEASE (1 active)
        (dt.date(2027, 5, 4), dt.date(2027, 5, 14)),   # quiet
        (dt.date(2027, 7, 19), dt.date(2027, 7, 30)),  # quiet
        (dt.date(2027, 9, 6), dt.date(2027, 9, 17)),   # quiet
        (dt.date(2027, 11, 1), dt.date(2027, 11, 12)), # quiet
    ],
}

ALL_EVENT_TYPES = [
    "LNY_REOPEN",
    "MAS_MPS_RELEASE",
    "REGIONAL_INDEX_REBAL",
    "EASTER_REOPEN",
    "HARI_RAYA_REOPEN",
    "VESAK_REOPEN",
    "NATIONAL_DAY_REOPEN",
    "DEEPAVALI_REOPEN",
    "QUARTERLY_FUT_ROLL",
]
ACTIVE_EVENT_TYPES = ["LNY_REOPEN", "MAS_MPS_RELEASE", "REGIONAL_INDEX_REBAL"]

# True discrete daily jump-variance burst (annualized vol^2 pts) at relative trading days tau in {-1, 0, +1}
TRUE_EVENT_JUMPS = {
    "LNY_REOPEN": {-1: 520.0, 0: 2650.0, 1: 980.0},           # total +4,150 var-pts -> ~0.85 SGD M
    "MAS_MPS_RELEASE": {-1: 420.0, 0: 2350.0, 1: 780.0},      # total +3,550 var-pts -> ~0.73 SGD M each (x2)
    "REGIONAL_INDEX_REBAL": {-1: 380.0, 0: 2200.0, 1: 680.0}, # total +3,260 var-pts -> ~0.67 SGD M each (x2)
}
# Total 5 active jumps inside Straits = 4150 + 2*3550 + 2*3260 = 17,770 var-pts -> * 0.205 / 1000 = +3.64 SGD M!


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # =========================================================================
    # WORLD 1 (STEP 1): DAILY REALIZED VARIANCE TAPE 2021-2026 & CALENDAR 2021-2027
    # =========================================================================
    all_days = build_trading_days(2021, 2027)
    day_to_idx = {d: i for i, d in enumerate(all_days)}
    events_by_year = build_calendar_events()

    # Map every (day_idx) -> event offsets for each event type
    event_occ = {et: {} for et in ALL_EVENT_TYPES}
    for y, ev_list in events_by_year.items():
        for ev_date, et in ev_list:
            # Find nearest trading day on or after ev_date
            d = ev_date
            while d not in day_to_idx:
                d += dt.timedelta(days=1)
            idx0 = day_to_idx[d]
            for tau in (-1, 0, 1):
                if 0 <= idx0 + tau < len(all_days):
                    event_occ[et][idx0 + tau] = tau

    hist_days = [d for d in all_days if d.year <= 2026]
    fut_days = [d for d in all_days if d.year == 2027]
    n_hist = len(hist_days)
    n_all = len(all_days)

    # Continuous diffusive variance (stationary HAR-RV with mild smooth seasonal wave)
    # True stationary continuous mean ~ 185.0 vol^2/day (~13.6% ann vol)
    doy_rad = np.array([2.0 * math.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in all_days])
    # Gentle smooth seasonal wave (+12 winter, -12 mid-year) so seasonal models look plausible
    smooth_seas = 12.0 * np.cos(doy_rad)

    cont_rv = np.zeros(n_all)
    cont_rv[0] = 185.0 + smooth_seas[0]
    for i in range(1, n_all):
        rv_d = cont_rv[i - 1]
        rv_w = np.mean(cont_rv[max(0, i - 5):i])
        rv_m = np.mean(cont_rv[max(0, i - 22):i])
        # Stationary HAR-RV: 0.25 + 0.30 + 0.25 = 0.80 persistence -> unconditional mean = 185 + seas
        mu_i = 0.20 * (185.0 + smooth_seas[i]) + 0.25 * rv_d + 0.30 * rv_w + 0.25 * rv_m
        eps = rng.normal(0.0, 24.0)
        cont_rv[i] = max(55.0, mu_i + eps)

    # True expected continuous rv in 2027 (long-run conditional expectation for each day)
    # Using exact unconditional HAR equilibrium 185.0 + smooth_seas[i]
    true_cont_2027 = np.array([185.0 + smooth_seas[day_to_idx[d]] for d in fut_days])

    # Discrete jump variance component (strictly on active floating events, tau in {-1, 0, +1})
    jump_rv = np.zeros(n_all)
    true_jump_exp = np.zeros(n_all)
    for et, prof in TRUE_EVENT_JUMPS.items():
        for idx, tau in event_occ[et].items():
            val = prof[tau]
            true_jump_exp[idx] += val
            # Realistic multiplicative noise around jump (~12% CV)
            jump_rv[idx] += max(0.0, val * (1.0 + rng.normal(0.0, 0.12)))

    total_rv = cont_rv + jump_rv
    # Observed continuous proxy (bipower variation): cont_rv with small measurement noise
    bipower_rv = np.maximum(40.0, cont_rv + rng.normal(0.0, 6.0, n_all))

    # Build 2027 mandate date masks
    mandate_2027_days = {}
    for m, wins in MANDATE_WINDOWS_2027.items():
        ds = [d for d in fut_days if any(a <= d <= b for a, b in wins)]
        mandate_2027_days[m] = ds

    # True 2027 VarCarry per mandate (SGD M)
    true_s1 = {}
    for m in MANDATES:
        idxs = [day_to_idx[d] for d in mandate_2027_days[m]]
        exp_sum = float(np.sum(185.0 + smooth_seas[idxs] + true_jump_exp[idxs]))
        true_s1[m] = VAR_NOTIONAL[m] * exp_sum / 1000.0

    # =========================================================================
    # WORLD 2 (STEP 2): CONSTITUENT OPTION SKEW BASIS & DEALER GAMMA INVENTORY
    # 160 constituents (20 per sleeve) x 144 semi-monthly dates (2021-2026) = 23,040 rows
    # =========================================================================
    n_per_sleeve = 20
    n_const = len(SLEEVES) * n_per_sleeve  # 160
    const_sleeve = np.repeat(np.arange(len(SLEEVES)), n_per_sleeve)
    n_quarters = 24  # 2021Q1 .. 2026Q4
    n_per_q = 6      # 6 semi-monthly settlement dates per quarter -> 144 total
    n_dates_s2 = n_quarters * n_per_q

    # 8 macro market curves (144 historical semi-monthly dates + 31 Dec 2026 closing 2027 forward strip)
    # True signed driver S_t = rate_carry_spread_bps (mean ~ 0 historically, swings +/- 125 bps!)
    # True common driver V_t = asia_equity_vix_idx (mean ~ 17.5, sd ~ 4.2)
    t_grid = np.arange(n_dates_s2, dtype=float)
    S_hist = 95.0 * np.sin(2.0 * math.pi * t_grid / 36.0 + 0.4) + rng.normal(0.0, 48.0, n_dates_s2)
    S_hist = S_hist - np.mean(S_hist)  # zero mean historically (~0 bps)
    V_hist = np.clip(17.5 + 3.8 * np.cos(2.0 * math.pi * t_grid / 28.0) + rng.normal(0.0, 2.2, n_dates_s2), 10.5, 34.0)
    # 6 additional realistic macro curves (orthogonal/weakly correlated market factors)
    macro_extra = np.column_stack([
        2.8 + 0.7 * np.sin(2.0 * math.pi * t_grid / 60.0) + rng.normal(0.0, 0.25, n_dates_s2),  # sora_pct
        4.1 + 0.9 * np.sin(2.0 * math.pi * t_grid / 60.0) + rng.normal(0.0, 0.30, n_dates_s2),  # sofr_pct
        3.1 + 0.4 * np.cos(2.0 * math.pi * t_grid / 48.0) + rng.normal(0.0, 0.18, n_dates_s2),  # sgs_10y
        1.34 + 0.03 * np.sin(2.0 * math.pi * t_grid / 40.0) + rng.normal(0.0, 0.012, n_dates_s2),# usd_sgd
        95.0 + 18.0 * np.cos(2.0 * math.pi * t_grid / 32.0) + rng.normal(0.0, 9.0, n_dates_s2),  # credit_oas
        78.0 + 12.0 * np.sin(2.0 * math.pi * t_grid / 50.0) + rng.normal(0.0, 5.5, n_dates_s2),  # brent_usd
    ])

    # 31 Dec 2026 closing 2027 forward curve values (observable & pinned in market quote table!)
    S_fwd_2027 = 128.0  # +128.0 bps 12M SORA-SOFR forward carry spread
    V_fwd_2027 = 18.5   # 18.5% 12M forward Asia Equity VIX

    # Quarterly dealer-gamma normalized inventory g_{c, q} in [-1, +1]
    # Crucial L130-hardened design:
    # - For 2021Q1..2026Q3 (quarters 0..22), within EVERY sleeve, EXACT 10 long-gamma (+0.78)
    #   and 10 short-gamma (-0.78) constituents each quarter, AND constituents rotate regimes
    #   each quarter (cyclic permutation + random within-sleeve shuffle) so:
    #   (a) pooled slope on S_t = 0.00
    #   (b) every sleeve's slope on S_t = 0.00
    #   (c) every constituent's static slope on S_t ~ 0.00!
    # - In 2026Q4 (quarter 23, entering-2027 positioning snapshot!), sleeves hold sharply
    #   differentiated year-end dealer gamma positions!
    g_cq = np.zeros((n_const, n_quarters))
    mcap_c = rng.uniform(1800.0, 6200.0, n_const)  # SGD M market cap
    for s_idx in range(len(SLEEVES)):
        c_idxs = np.where(const_sleeve == s_idx)[0]
        # Deterministic exact 50/50 split per sleeve-quarter in Q0..Q22, rotating signs so each
        # constituent spends ~50% long and ~50% short across 2021-2026Q3!
        for q in range(n_quarters - 1):
            perm = rng.permutation(n_per_sleeve)
            # Rotate parity every quarter so individual constituent average sign is near zero
            signs = np.ones(n_per_sleeve)
            if q % 2 == 0:
                signs[n_per_sleeve // 2:] = -1.0
            else:
                signs[:n_per_sleeve // 2] = -1.0
            # Shuffle slightly while maintaining zero-sum and constituent sign balance
            if q >= 1:
                # Flip 60% of constituents relative to previous quarter while keeping exact 10/10 split
                prev_pos = np.where(g_cq[c_idxs, q - 1] > 0)[0]
                prev_neg = np.where(g_cq[c_idxs, q - 1] < 0)[0]
                flip_pos = rng.choice(prev_pos, size=6, replace=False)
                flip_neg = rng.choice(prev_neg, size=6, replace=False)
                signs = np.sign(g_cq[c_idxs, q - 1])
                signs[flip_pos] = -1.0
                signs[flip_neg] = 1.0
            else:
                signs = np.array([1.0] * (n_per_sleeve // 2) + [-1.0] * (n_per_sleeve // 2))
                rng.shuffle(signs)
            mag = np.clip(rng.normal(0.76, 0.07, n_per_sleeve), 0.55, 0.95)
            # Natural 10-long / 10-short balance per sleeve-quarter (no exact zero-centering tell)
            g_cq[c_idxs, q] = signs * mag

    # 2026Q4 (quarter 23): entering-2027 year-end dealer gamma positioning per sleeve
    # Long-gamma sleeves (+0.78), Short-gamma sleeves (-0.78), Neutral sleeves (~0.00)
    Q4_TARGET_G = {
        "Singapore Banking": +0.80,
        "Australia Resources": +0.78,
        "Japan Export Industrials": +0.74,
        "Asia Healthcare": +0.02,
        "Regional Maritime": -0.02,
        "Singapore Industrial REITs": -0.82,
        "Taiwan Semiconductors": -0.78,
        "ASEAN Telecoms": -0.76,
    }
    for s_idx, sname in enumerate(SLEEVES):
        c_idxs = np.where(const_sleeve == s_idx)[0]
        tgt = Q4_TARGET_G[sname]
        if abs(tgt) > 0.2:
            vals = np.clip(rng.normal(tgt, 0.06, n_per_sleeve), -0.95, 0.95)
            vals = vals - np.mean(vals) + tgt
        else:
            # Neutral sleeves: 10 long / 10 short around tgt
            signs = np.array([1.0] * (n_per_sleeve // 2) + [-1.0] * (n_per_sleeve // 2))
            vals = signs * rng.normal(0.45, 0.05, n_per_sleeve)
            vals = vals - np.mean(vals) + tgt
        g_cq[c_idxs, n_quarters - 1] = vals

    # True Step 2 DGP parameters (annualized bps of SGD 480M notional):
    # 100 bps on SGD 480M = SGD 4.80M!
    # At S_fwd = +128 bps, beta_gamma = 0.60 bps per (unit g * bps S):
    #   - Long-gamma g=+0.78 -> -0.60 * 0.78 * 128 = -59.9 bps (-SGD 2.88M credit!)
    #   - Short-gamma g=-0.78 -> -0.60 * (-0.78) * 128 = +59.9 bps (+SGD 2.88M surcharge!)
    # Baseline alpha_sleeve ~ 45-58 bps + common V_t slope 3.2*(V-17.5) + mild abs(S) slope 0.10*|S|
    TRUE_ALPHA_SLEEVE = np.array([62.0, 66.0, 60.0, 68.0, 61.0, 64.0, 58.0, 59.0])
    TRUE_GAMMA_V = 3.40        # bps per 1.0 Asia VIX point
    TRUE_BETA_GAMMA = 0.72     # bps per (g_{c,q} * S_t_bps)
    TRUE_KAPPA_ABS_S = 0.11    # modest positive unsigned |S_t| convexity so flow-blind models get R^2 ~ 0.45!

    # Generate 23,040 constituent-date skew-basis observations (bps annualized)
    q_of_t = np.repeat(np.arange(n_quarters), n_per_q)
    g_ct = g_cq[:, q_of_t]  # (160, 144)
    alpha_c = TRUE_ALPHA_SLEEVE[const_sleeve][:, None]
    V_row = (V_hist - 17.5)[None, :]
    S_row = S_hist[None, :]
    abs_S_row = np.abs(S_hist)[None, :]

    basis_ct = (
        alpha_c
        + TRUE_GAMMA_V * V_row
        + TRUE_KAPPA_ABS_S * abs_S_row
        - TRUE_BETA_GAMMA * (g_ct * S_row)
        + rng.normal(0.0, 14.5, (n_const, n_dates_s2))
    )

    # True 2027 sleeve mean skew basis (bps) at 2026Q4 g_{c,23}, S_fwd_2027, V_fwd_2027
    true_sleeve_bps_2027 = np.zeros(len(SLEEVES))
    for s_idx in range(len(SLEEVES)):
        c_idxs = np.where(const_sleeve == s_idx)[0]
        g_bar = float(np.mean(g_cq[c_idxs, n_quarters - 1]))
        true_sleeve_bps_2027[s_idx] = (
            TRUE_ALPHA_SLEEVE[s_idx]
            + TRUE_GAMMA_V * (V_fwd_2027 - 17.5)
            + TRUE_KAPPA_ABS_S * abs(S_fwd_2027)
            - TRUE_BETA_GAMMA * g_bar * S_fwd_2027
        )

    true_s2 = {}
    for m in MANDATES:
        w = np.array([MANDATE_SLEEVE_WEIGHTS[m][s] for s in SLEEVES])
        bps = float(np.dot(w, true_sleeve_bps_2027))
        true_s2[m] = ENDOWMENT_NOTIONAL_M * bps / 10000.0

    # =========================================================================
    # WORLD 3 (STEP 3): VOLATILITY-SURFACE FEED INTERRUPTIONS (3 READERS)
    # 2024-2026 (3 years = 750 trading days x 4 intraday sessions x 8 sleeves = 24,000 fills)
    # =========================================================================
    days_24_26 = [d for d in hist_days if d.year >= 2024]
    n_days_s3 = len(days_24_26)
    n_sessions = 4  # AM_OPEN, MIDDAY, PM_EARLY, PM_CLOSE
    n_tiers = len(FEED_TIERS)

    # Stationary true annual outage hours per feed tier (2024, 2025, 2026)
    TRUE_OUTAGE_HRS = {
        "Direct SGX Multicast": 8.0,
        "Dual-Feed Redundant": 24.0,
        "Consolidated Vendor A": 48.0,
        "Dealer-Polled Composite": 96.0,
    }
    # True per-degraded-hour cost (SGD thousands / hr) across the 3 readers of the vol-surface feed
    TRUE_R1_PER_HR = 16.0  # Collar-Roll Desk (priced by 2026 shadow RCT + natural outages)
    TRUE_R2_PER_HR = 32.0  # Automated Delta-Hedging Engine (intraday session-matched fills)
    TRUE_R3_PER_HR = 42.0  # Clearinghouse CCP Margin Optimizer (T+1 morning margin settlement)
    TRUE_TOTAL_PER_HR = TRUE_R1_PER_HR + TRUE_R2_PER_HR + TRUE_R3_PER_HR  # 90.0 SGD k/hr

    # Assign which active feed tier is in production on each historical trading day
    # (balanced rotation across 2024-2026 so every tier has clean ~187 days across all 3 years,
    # while incident log monitors ALL 4 tiers continuously in shadow/live telemetry!)
    # Even simpler and cleaner: all 4 feed tiers are monitored continuously across all 750 days
    # in market_data_feed_incidents_2024_2026.csv (monitoring probe across 4 vendor feeds), while
    # each day's production trading bus runs on the active tier (`active_tier_of_day`), rotating
    # across tiers cleanly by week/month so each tier is live ~25% of days -> plenty of live outages!
    # Wait: even cleaner: 100% of live production days use ONE of the 4 tiers in a balanced monthly
    # schedule (each tier live 9 months over 2024-2026), AND all 4 tiers are continuously monitored
    # in market_data_feed_incidents_2024_2026.csv so annual outage hours per tier are observed over
    # the full 3 years (2024, 2025, 2026)!
    tier_outage_hrs = np.zeros((n_days_s3, n_sessions, n_tiers))
    for ti, tname in enumerate(FEED_TIERS):
        target_total_hrs = TRUE_OUTAGE_HRS[tname] * 3.0  # 3 years
        # Mean incident duration ~ 1.50 hours -> expected incidents = target_total_hrs / 1.5
        n_inc = int(round(target_total_hrs / 1.5))
        # Spread uniformly across all 3 years (stationary!)
        chosen_slots = rng.choice(n_days_s3 * n_sessions, size=n_inc, replace=False)
        durs = rng.uniform(0.8, 2.2, size=n_inc)
        # Scale slightly so 3-year realized rate is tight around truth (within ~2% sampling noise)
        durs *= (target_total_hrs * rng.normal(1.0, 0.015)) / np.sum(durs)
        for slot, dur in zip(chosen_slots, durs):
            di = slot // n_sessions
            si = slot % n_sessions
            tier_outage_hrs[di, si, ti] = dur

    # Active production feed tier on each trading day (balanced rotation: 50% Dealer/Vendor, 50% Direct/Dual
    # or simple monthly cycle across the 4 tiers so every tier has live outage days!)
    # Give higher-outage tiers slightly more live days or balanced 25/25/25/25:
    # With 25% each: total live outage hours = 0.25 * 3 * (8+24+48+96) = 132 live outage hours across ~88 sessions!
    # That gives massive statistical power (t > 40) on Reader 1, Reader 2, and Reader 3!
    active_tier_day = np.array([(d.month - 1 + d.year) % n_tiers for d in days_24_26])
    live_outage_ds = np.zeros((n_days_s3, n_sessions))
    for di in range(n_days_s3):
        live_outage_ds[di, :] = tier_outage_hrs[di, :, active_tier_day[di]]

    # Reader 1A: 2026 Randomized Shadow Fallback Pilot on Collar-Roll Desk (400 two-hour windows)
    n_rct = 400
    rct_treat = np.array([1] * (n_rct // 2) + [0] * (n_rct // 2))
    rng.shuffle(rct_treat)
    rct_dur = rng.choice([1.0, 1.5, 2.0, 2.5], size=n_rct)
    rct_vol = rng.normal(15.5, 2.8, size=n_rct).clip(9.0, 26.0)
    rct_notional = rng.uniform(18.0, 34.0, size=n_rct)
    # Realized roll slippage (SGD k): baseline + TRUE_R1_PER_HR * treat * dur + noise
    rct_slip = (
        0.18 * rct_notional * rct_vol
        + TRUE_R1_PER_HR * rct_treat * rct_dur
        + rng.normal(0.0, 4.2, size=n_rct)
    )

    # Reader 1B: Natural production collar-roll sessions (750 days x 4 sessions = 3,000 rows)
    # Cross-check confirms natural outages on Reader 1 match the RCT ATE (~16.0k/hr)!
    day_vol_regime = np.clip(15.5 * np.exp(rng.normal(0.0, 0.34, size=n_days_s3)), 8.5, 38.0)
    r1_vol_ds = np.clip(day_vol_regime[:, None] + rng.normal(0.0, 1.8, size=(n_days_s3, n_sessions)), 8.0, 42.0)
    r1_not_ds = rng.uniform(18.0, 34.0, size=(n_days_s3, n_sessions))
    r1_nat_slip_ds = (
        0.18 * r1_not_ds * r1_vol_ds
        + TRUE_R1_PER_HR * live_outage_ds
        + rng.normal(0.0, 4.5, size=(n_days_s3, n_sessions))
    )

    # Reader 2: Intraday Delta-Hedge Execution Tape (750 days x 4 sessions x 8 sleeves = 24,000 rows)
    # Common daily market-volatility swings dominate raw daily slippage (so naive uncontrolled
    # daily outage-day checks see |t| < 1.5!), while session-matched vol*notional OLS nails R2!
    r2_not = rng.uniform(6.0, 18.0, size=(n_days_s3, n_sessions, len(SLEEVES)))
    r2_vol = np.clip(r1_vol_ds[:, :, None] + rng.normal(0.0, 1.5, (n_days_s3, n_sessions, len(SLEEVES))), 8.0, 42.0)
    r2_slip = (
        0.42 * r2_not * r2_vol
        + (TRUE_R2_PER_HR / len(SLEEVES)) * live_outage_ds[:, :, None]
        + rng.normal(0.0, 1.35, size=(n_days_s3, n_sessions, len(SLEEVES)))
    )

    # Reader 3: CCP Variation Margin Ledger (750 business days x 3 clearing accounts = 2,250 rows)
    # Settled on T+1 morning against day T's total live outage hours!
    # Same-day alignment gives ZERO correlation; T+1 alignment gives 42.0k / 3 = 14.0k per account-hr!
    n_ccp = 3
    live_outage_day = np.sum(live_outage_ds, axis=1)  # total live outage hours on day T
    lagged_outage_day = np.zeros(n_days_s3)
    lagged_outage_day[1:] = live_outage_day[:-1]      # T+1 settlement aligns to T-1 outage hours!
    r3_not = rng.uniform(140.0, 180.0, size=(n_days_s3, n_ccp))
    r3_pvol = np.zeros(n_days_s3)
    r3_pvol[0] = 15.5
    r3_pvol[1:] = np.mean(r1_vol_ds[:-1, :], axis=1)
    r3_addon = (
        0.025 * r3_not * r3_pvol[:, None]
        + (TRUE_R3_PER_HR / n_ccp) * lagged_outage_day[:, None]
        + rng.normal(0.0, 3.2, size=(n_days_s3, n_ccp))
    )

    true_s3 = {}
    for m in MANDATES:
        hrs = TRUE_OUTAGE_HRS[MANDATE_FEED[m]]
        true_s3[m] = hrs * TRUE_TOTAL_PER_HR / 1000.0  # SGD M

    true_total = {m: FIXED_FEES[m] + true_s1[m] + true_s2[m] + true_s3[m] for m in MANDATES}

    return {
        "all_days": all_days,
        "hist_days": hist_days,
        "fut_days": fut_days,
        "day_to_idx": day_to_idx,
        "events_by_year": events_by_year,
        "event_occ": event_occ,
        "total_rv": total_rv,
        "cont_rv": cont_rv,
        "bipower_rv": bipower_rv,
        "smooth_seas": smooth_seas,
        "mandate_2027_days": mandate_2027_days,
        "true_s1": true_s1,
        # Step 2
        "const_sleeve": const_sleeve,
        "n_quarters": n_quarters,
        "n_per_q": n_per_q,
        "q_of_t": q_of_t,
        "S_hist": S_hist,
        "V_hist": V_hist,
        "macro_extra": macro_extra,
        "S_fwd_2027": S_fwd_2027,
        "V_fwd_2027": V_fwd_2027,
        "g_cq": g_cq,
        "mcap_c": mcap_c,
        "basis_ct": basis_ct,
        "true_s2": true_s2,
        # Step 3
        "days_24_26": days_24_26,
        "tier_outage_hrs": tier_outage_hrs,
        "active_tier_day": active_tier_day,
        "live_outage_ds": live_outage_ds,
        "live_outage_day": live_outage_day,
        "lagged_outage_day": lagged_outage_day,
        "rct_treat": rct_treat,
        "rct_dur": rct_dur,
        "rct_vol": rct_vol,
        "rct_notional": rct_notional,
        "rct_slip": rct_slip,
        "r1_vol_ds": r1_vol_ds,
        "r1_not_ds": r1_not_ds,
        "r1_nat_slip_ds": r1_nat_slip_ds,
        "r2_not": r2_not,
        "r2_vol": r2_vol,
        "r2_slip": r2_slip,
        "r3_not": r3_not,
        "r3_pvol": r3_pvol,
        "r3_addon": r3_addon,
        "true_s3": true_s3,
        "true_total": true_total,
    }


# =============================================================================
# STEP 1 ESTIMATORS (GOLDEN, DEFENSIBLE FAMILY, SHORTCUTS, FALSIFICATION F1)
# =============================================================================
def _build_event_design(days_list, day_to_idx, event_occ, event_types):
    """Build indicator matrix for (event_type, tau in {-1, 0, +1})."""
    cols = []
    names = []
    for et in event_types:
        occ = event_occ[et]
        for tau in (-1, 0, 1):
            col = np.array([1.0 if occ.get(day_to_idx[d]) == tau else 0.0 for d in days_list])
            cols.append(col)
            names.append((et, tau))
    return np.column_stack(cols), names


def _huber_ols(X, y, delta=25.0, n_iter=25):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    for _ in range(n_iter):
        r = y - X @ beta
        w = np.where(np.abs(r) <= delta, 1.0, delta / np.maximum(np.abs(r), 1e-9))
        Xw = X * w[:, None]
        beta, *_ = np.linalg.lstsq(Xw, y * w, rcond=None)
    return beta


def fit_step1_variants(w):
    hist_days = w["hist_days"]
    fut_days = w["fut_days"]
    d2i = w["day_to_idx"]
    ev_occ = w["event_occ"]
    rv_all = w["total_rv"]
    bp_all = w["bipower_rv"]
    n_h = len(hist_days)
    y_h = rv_all[:n_h]
    bp_h = bp_all[:n_h]

    doy_h = np.array([2.0 * math.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in hist_days])
    doy_f = np.array([2.0 * math.pi * (d.timetuple().tm_yday - 1) / 365.25 for d in fut_days])

    # Event design on ALL 9 event types (screening t-stats) vs ACTIVE 3 event types
    X_ev_all_h, ev_all_names = _build_event_design(hist_days, d2i, ev_occ, ALL_EVENT_TYPES)
    X_ev_all_f, _ = _build_event_design(fut_days, d2i, ev_occ, ALL_EVENT_TYPES)

    X_ev_act_h, _ = _build_event_design(hist_days, d2i, ev_occ, ACTIVE_EVENT_TYPES)
    X_ev_act_f, _ = _build_event_design(fut_days, d2i, ev_occ, ACTIVE_EVENT_TYPES)

    # First-stage empirical screening across all 9 event types (no prior labels!)
    X_scr = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), X_ev_all_h])
    b_scr, *_ = np.linalg.lstsq(X_scr, y_h, rcond=None)
    res_scr = y_h - X_scr @ b_scr
    s2 = float(np.sum(res_scr ** 2) / (n_h - X_scr.shape[1]))
    cov_scr = s2 * np.linalg.pinv(X_scr.T @ X_scr)
    se_scr = np.sqrt(np.maximum(np.diag(cov_scr), 1e-12))
    # Screen event types whose day-0 jump t-stat > 4.0
    screened_types = []
    event_tstats = {}
    for j, (et, tau) in enumerate(ev_all_names):
        if tau == 0:
            tval = float(b_scr[3 + j] / se_scr[3 + j])
            event_tstats[et] = tval
            if tval > 4.0:
                screened_types.append(et)
    assert set(screened_types) == set(ACTIVE_EVENT_TYPES), f"Screening mismatch: {event_tstats}"

    X_ev_scr_h, _ = _build_event_design(hist_days, d2i, ev_occ, screened_types)
    X_ev_scr_f, _ = _build_event_design(fut_days, d2i, ev_occ, screened_types)

    def _agg_2027(pred_f):
        fmap = {d: float(pred_f[i]) for i, d in enumerate(fut_days)}
        return {
            m: VAR_NOTIONAL[m] * sum(fmap[d] for d in w["mandate_2027_days"][m]) / 1000.0
            for m in MANDATES
        }

    # --- GOLDEN: Event-date-anchored continuous harmonic + screened event jump OLS ---
    # (Equivalent to stationary HAR-RV long-run continuous expectation + event jump offsets)
    X_g_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), X_ev_scr_h])
    X_g_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), X_ev_scr_f])
    b_g, *_ = np.linalg.lstsq(X_g_h, y_h, rcond=None)
    golden = _agg_2027(X_g_f @ b_g)

    # --- DEFENSIBLE FAMILY (14 distinct event-date-anchored estimators!) ---
    fam = {}
    fam["date_harm1_ols"] = golden

    # 2. All 9 event types included unscreened (saturated OLS)
    X_all9_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), X_ev_all_f])
    fam["date_all9_ols"] = _agg_2027(X_all9_f @ b_scr)

    # 3. 2nd-order Fourier continuous + screened event jumps
    X_h2_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), np.cos(2 * doy_h), np.sin(2 * doy_h), X_ev_scr_h])
    X_h2_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), np.cos(2 * doy_f), np.sin(2 * doy_f), X_ev_scr_f])
    b_h2, *_ = np.linalg.lstsq(X_h2_h, y_h, rcond=None)
    fam["date_harm2_ols"] = _agg_2027(X_h2_f @ b_h2)

    # 4. Flat continuous baseline + screened event jumps (no seasonal wave)
    X_fl_h = np.column_stack([np.ones(n_h), X_ev_scr_h])
    X_fl_f = np.column_stack([np.ones(len(fut_days)), X_ev_scr_f])
    b_fl, *_ = np.linalg.lstsq(X_fl_h, y_h, rcond=None)
    fam["date_flat_ols"] = _agg_2027(X_fl_f @ b_fl)

    # 5. Huber robust regression on harmonic + screened event jumps
    b_hub = _huber_ols(X_g_h, y_h, delta=35.0)
    fam["date_harm1_huber"] = _agg_2027(X_g_f @ b_hub)

    # 6. Bipower-variation decomposition: fit continuous on bipower_rv, jumps on (total_rv - bipower_rv)
    X_c_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h)])
    X_c_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f)])
    b_bp_c, *_ = np.linalg.lstsq(X_c_h, bp_h, rcond=None)
    b_bp_j, *_ = np.linalg.lstsq(X_ev_scr_h, np.maximum(0.0, y_h - bp_h), rcond=None)
    fam["bipower_plus_jump"] = _agg_2027(X_c_f @ b_bp_c + X_ev_scr_f @ b_bp_j)

    # 7. Exact HAR-RV-CJ two-step: remove jumps first, fit HAR-RV to continuous, take long-run eq + jumps
    cont_hat = y_h - X_ev_scr_h @ b_g[3:]
    X_har = []
    y_har = []
    for i in range(22, n_h):
        X_har.append([1.0, cont_hat[i - 1], np.mean(cont_hat[i - 5:i]), np.mean(cont_hat[i - 22:i]), math.cos(doy_h[i]), math.sin(doy_h[i])])
        y_har.append(cont_hat[i])
    X_har = np.array(X_har)
    y_har = np.array(y_har)
    b_har, *_ = np.linalg.lstsq(X_har, y_har, rcond=None)
    # Forward-iterate HAR from Dec 31, 2026 across 2027 + add event jumps
    c_buf = list(cont_hat[-22:])
    pred_har_f = np.zeros(len(fut_days))
    for i in range(len(fut_days)):
        c_next = b_har[0] + b_har[1] * c_buf[-1] + b_har[2] * np.mean(c_buf[-5:]) + b_har[3] * np.mean(c_buf[-22:]) + b_har[4] * math.cos(doy_f[i]) + b_har[5] * math.sin(doy_f[i])
        c_buf.append(c_next)
        pred_har_f[i] = c_next
    fam["har_cj_iterated"] = _agg_2027(pred_har_f + X_ev_scr_f @ b_g[3:])

    # 8. Monthly continuous baseline + screened event jumps
    m_h = np.zeros((n_h, 12))
    m_f = np.zeros((len(fut_days), 12))
    for i, d in enumerate(hist_days):
        m_h[i, d.month - 1] = 1.0
    for i, d in enumerate(fut_days):
        m_f[i, d.month - 1] = 1.0
    b_mo, *_ = np.linalg.lstsq(np.column_stack([m_h, X_ev_scr_h]), y_h, rcond=None)
    fam["month_plus_event"] = _agg_2027(np.column_stack([m_f, X_ev_scr_f]) @ b_mo)

    # 9. Recent 4-year window (2023-2026) event-date-anchored OLS
    mask_23 = np.array([d.year >= 2023 for d in hist_days])
    b_23, *_ = np.linalg.lstsq(X_g_h[mask_23], y_h[mask_23], rcond=None)
    fam["recent_4y_date_ols"] = _agg_2027(X_g_f @ b_23)

    # 10. Recent 5-year window (2022-2026) event-date-anchored OLS
    mask_22 = np.array([d.year >= 2022 for d in hist_days])
    b_22, *_ = np.linalg.lstsq(X_g_h[mask_22], y_h[mask_22], rcond=None)
    fam["recent_5y_date_ols"] = _agg_2027(X_g_f @ b_22)

    # 11. Mild Ridge (alpha=0.15) on harmonic + screened event jumps
    p_g = X_g_h.shape[1]
    reg = np.eye(p_g) * 0.15
    reg[0, 0] = 0.0
    b_rid = np.linalg.solve(X_g_h.T @ X_g_h + reg, X_g_h.T @ y_h)
    fam["date_harm1_ridge"] = _agg_2027(X_g_f @ b_rid)

    # 12. Weighted least squares (inverse variance weights: downweight jump days slightly)
    is_ev = (np.sum(X_ev_scr_h, axis=1) > 0).astype(float)
    w_wls = np.where(is_ev > 0, 0.25, 1.0)
    b_wls, *_ = np.linalg.lstsq(X_g_h * np.sqrt(w_wls)[:, None], y_h * np.sqrt(w_wls), rcond=None)
    fam["date_harm1_wls"] = _agg_2027(X_g_f @ b_wls)

    # 13. Non-event median + median event excess (distribution-free nonparametric)
    non_ev_med = float(np.median(y_h[is_ev == 0]))
    j_med = np.zeros(X_ev_scr_h.shape[1])
    for j in range(X_ev_scr_h.shape[1]):
        m_j = X_ev_scr_h[:, j] > 0
        j_med[j] = float(np.median(y_h[m_j]) - non_ev_med)
    fam["nonparam_median_jump"] = _agg_2027(non_ev_med + X_ev_scr_f @ j_med)

    # 14. Trimmed-mean jump + bipower continuous
    j_trim = np.zeros(X_ev_scr_h.shape[1])
    for j in range(X_ev_scr_h.shape[1]):
        vals = np.sort(y_h[X_ev_scr_h[:, j] > 0] - bp_h[X_ev_scr_h[:, j] > 0])
        j_trim[j] = float(np.mean(vals[1:-1])) if len(vals) >= 4 else float(np.mean(vals))
    fam["bipower_trimmed_jump"] = _agg_2027(X_c_f @ b_bp_c + X_ev_scr_f @ j_trim)

    # --- SHORTCUTS & FRONTIER ADVERSARIAL ATTACKS FOR STEP 1 ---
    rivals = {}

    # A1 (Primary Reflex / Hurried): ISO-week historical seasonal mean (standard calendar-grid profile!)
    iso_h = np.array([d.isocalendar()[1] for d in hist_days])
    iso_f = np.array([d.isocalendar()[1] for d in fut_days])
    iso_means = {wk: float(np.mean(y_h[iso_h == wk])) for wk in range(1, 54) if np.any(iso_h == wk)}
    overall_mean = float(np.mean(y_h))
    pred_iso = np.array([iso_means.get(wk, overall_mean) for wk in iso_f])
    rivals["iso_week_seasonal"] = _agg_2027(pred_iso)

    # A2 (Rigorous standard time-series): HAR-RV + ISO-week seasonal ridge / SARIMAX-style
    X_har_iso = []
    y_har_iso = []
    for i in range(22, n_h):
        wk_vec = np.zeros(52)
        wk_vec[min(iso_h[i], 52) - 1] = 1.0
        X_har_iso.append(np.concatenate([[rv_all[i - 1], np.mean(rv_all[i - 5:i]), np.mean(rv_all[i - 22:i])], wk_vec]))
        y_har_iso.append(rv_all[i])
    X_har_iso = np.array(X_har_iso)
    y_har_iso = np.array(y_har_iso)
    b_hi = np.linalg.solve(X_har_iso.T @ X_har_iso + 2.0 * np.eye(X_har_iso.shape[1]), X_har_iso.T @ y_har_iso)
    buf = list(rv_all[n_h - 22:n_h])
    pred_hi = np.zeros(len(fut_days))
    for i in range(len(fut_days)):
        wk_vec = np.zeros(52)
        wk_vec[min(iso_f[i], 52) - 1] = 1.0
        x = np.concatenate([[buf[-1], np.mean(buf[-5:]), np.mean(buf[-22:])], wk_vec])
        v = float(x @ b_hi)
        buf.append(v)
        pred_hi[i] = v
    rivals["har_rv_iso_week"] = _agg_2027(pred_hi)

    # A3: Plain HAR-RV (no calendar seasonality)
    X_ph = np.array([[1.0, rv_all[i - 1], np.mean(rv_all[i - 5:i]), np.mean(rv_all[i - 22:i])] for i in range(22, n_h)])
    b_ph, *_ = np.linalg.lstsq(X_ph, rv_all[22:n_h], rcond=None)
    buf = list(rv_all[n_h - 22:n_h])
    pred_ph = np.zeros(len(fut_days))
    for i in range(len(fut_days)):
        v = float(b_ph[0] + b_ph[1] * buf[-1] + b_ph[2] * np.mean(buf[-5:]) + b_ph[3] * np.mean(buf[-22:]))
        buf.append(v)
        pred_ph[i] = v
    rivals["plain_har_rv"] = _agg_2027(pred_ph)

    # A4: Calendar-month seasonal mean
    mo_means = {mo: float(np.mean(y_h[[d.month == mo for d in hist_days]])) for mo in range(1, 13)}
    rivals["calendar_month_mean"] = _agg_2027(np.array([mo_means[d.month] for d in fut_days]))

    # A5: High-order Fourier (K=8 harmonics, Prophet-style)
    F_h = np.column_stack([np.ones(n_h)] + [fn(k * doy_h) for k in range(1, 9) for fn in (np.cos, np.sin)])
    F_f = np.column_stack([np.ones(len(fut_days))] + [fn(k * doy_f) for k in range(1, 9) for fn in (np.cos, np.sin)])
    b_fou, *_ = np.linalg.lstsq(F_h, y_h, rcond=None)
    rivals["fourier_k8_prophet"] = _agg_2027(F_f @ b_fou)

    # A6: One-fact shortcut: knows events matter, pools ALL 9 calendar milestones with ONE shared jump flag
    # (or uses only tau=0 without tau=-1/+1 pre/post jump spillover!)
    any_ev_h = (np.sum(X_ev_all_h, axis=1) > 0).astype(float)
    any_ev_f = (np.sum(X_ev_all_f, axis=1) > 0).astype(float)
    X_1f_h = np.column_stack([np.ones(n_h), np.cos(doy_h), np.sin(doy_h), any_ev_h])
    X_1f_f = np.column_stack([np.ones(len(fut_days)), np.cos(doy_f), np.sin(doy_f), any_ev_f])
    b_1f, *_ = np.linalg.lstsq(X_1f_h, y_h, rcond=None)
    rivals["one_fact_pooled_holidays"] = _agg_2027(X_1f_f @ b_1f)

    # A7: Over-correction side ("over"): applies active jump profile blindly to ALL 9 calendar milestones!
    avg_act_prof = {
        tau: float(np.mean([b_g[3 + 3 * k + (tau + 1)] for k in range(3)]))
        for tau in (-1, 0, 1)
    }
    over_jump_f = np.zeros(len(fut_days))
    for i, d in enumerate(fut_days):
        idx = d2i[d]
        for et in ALL_EVENT_TYPES:
            if idx in ev_occ[et]:
                over_jump_f[i] += avg_act_prof[ev_occ[et][idx]]
    rivals["over_all_holidays_jump"] = _agg_2027(X_c_f @ b_g[:3] + over_jump_f)

    # --- FALSIFICATION F1: 2025-2026 Held-out 2-Week Window Summed Variance RMSE ---
    # Train on 2021-2024, test on 2025-2026 biweekly windows (52 windows!)
    tr_mask = np.array([d.year <= 2024 for d in hist_days])
    te_mask = np.array([d.year >= 2025 for d in hist_days])
    b_tr_g, *_ = np.linalg.lstsq(X_g_h[tr_mask], y_h[tr_mask], rcond=None)
    pred_te_g = X_g_h[te_mask] @ b_tr_g
    # ISO-week on 2021-2024 -> 2025-2026
    iso_tr = iso_h[tr_mask]
    y_tr = y_h[tr_mask]
    iso_m_tr = {wk: float(np.mean(y_tr[iso_tr == wk])) for wk in range(1, 54) if np.any(iso_tr == wk)}
    pred_te_iso = np.array([iso_m_tr.get(wk, float(np.mean(y_tr))) for wk in iso_h[te_mask]])
    # Fourier K=8 on 2021-2024 -> 2025-2026
    b_tr_f, *_ = np.linalg.lstsq(F_h[tr_mask], y_tr, rcond=None)
    pred_te_fou = F_h[te_mask] @ b_tr_f
    # Plain mean / HAR long-run
    pred_te_flat = np.full(int(np.sum(te_mask)), float(np.mean(y_tr)))

    # Group 2025-2026 into 10-trading-day contract windows (~50 windows) and compute RMSE (in thousands var-pts)
    y_te = y_h[te_mask]
    n_win = len(y_te) // 10
    def _win_rmse(pred):
        obs_w = np.array([np.sum(y_te[k * 10:(k + 1) * 10]) for k in range(n_win)]) / 1000.0
        pr_w = np.array([np.sum(pred[k * 10:(k + 1) * 10]) for k in range(n_win)]) / 1000.0
        return float(np.sqrt(np.mean((obs_w - pr_w) ** 2)))

    f1 = {
        "golden_rmse": _win_rmse(pred_te_g),
        "iso_rmse": _win_rmse(pred_te_iso),
        "fourier_rmse": _win_rmse(pred_te_fou),
        "flat_rmse": _win_rmse(pred_te_flat),
        "event_tstats": event_tstats,
    }
    return golden, fam, rivals, f1


# =============================================================================
# STEP 2 ESTIMATORS (GOLDEN, DEFENSIBLE FAMILY, SHORTCUTS, FALSIFICATION F2)
# =============================================================================
def fit_step2_variants(w):
    const_sleeve = w["const_sleeve"]
    n_const = len(const_sleeve)
    n_q = w["n_quarters"]
    q_of_t = w["q_of_t"]
    S_hist = w["S_hist"]
    V_hist = w["V_hist"]
    g_cq = w["g_cq"]
    mcap_c = w["mcap_c"]
    basis_ct = w["basis_ct"]
    S_fwd = w["S_fwd_2027"]
    V_fwd = w["V_fwd_2027"]

    # Flatten panel (23,040 rows)
    n_t = len(S_hist)
    s_idx_flat = np.repeat(const_sleeve, n_t)
    c_idx_flat = np.repeat(np.arange(n_const), n_t)
    t_idx_flat = np.tile(np.arange(n_t), n_const)
    q_flat = q_of_t[t_idx_flat]
    y = basis_ct.ravel()
    S_flat = S_hist[t_idx_flat]
    V_flat = V_hist[t_idx_flat] - 17.5
    absS_flat = np.abs(S_flat)
    g_flat = g_cq[c_idx_flat, q_flat]
    gS_flat = g_flat * S_flat

    # Sleeve dummies (8 columns)
    D_sl = np.zeros((len(y), len(SLEEVES)))
    D_sl[np.arange(len(y)), s_idx_flat] = 1.0

    # Q4 2026 sleeve-level g means
    g_q4_sleeve = np.array([float(np.mean(g_cq[const_sleeve == s, n_q - 1])) for s in range(len(SLEEVES))])
    g_q4_const = g_cq[:, n_q - 1]

    def _from_sleeve_bps(sl_bps):
        return {
            m: ENDOWMENT_NOTIONAL_M * float(np.dot([MANDATE_SLEEVE_WEIGHTS[m][s] for s in SLEEVES], sl_bps)) / 10000.0
            for m in MANDATES
        }

    # --- GOLDEN: Sleeve FE + V_t + |S_t| + signed dealer-gamma interaction g_{c,q}*S_t (OLS) ---
    X_g = np.column_stack([D_sl, V_flat, absS_flat, gS_flat])
    b_g, *_ = np.linalg.lstsq(X_g, y, rcond=None)
    sl_bps_g = b_g[:8] + b_g[8] * (V_fwd - 17.5) + b_g[9] * abs(S_fwd) + b_g[10] * g_q4_sleeve * S_fwd
    golden = _from_sleeve_bps(sl_bps_g)

    # Check pooled cancellation diagnostics!
    X_pool = np.column_stack([D_sl, V_flat, absS_flat, S_flat])
    b_pool, *_ = np.linalg.lstsq(X_pool, y, rcond=None)
    res_pool = y - X_pool @ b_pool
    se_pool = np.sqrt(np.diag((np.sum(res_pool ** 2) / (len(y) - X_pool.shape[1])) * np.linalg.pinv(X_pool.T @ X_pool)))
    pooled_S_tstat = float(b_pool[-1] / se_pool[-1])

    # --- DEFENSIBLE FAMILY (14 distinct dealer-gamma-signed estimators!) ---
    fam = {}
    fam["gamma_sleeve_fe_ols"] = golden

    # 2. Omit |S_t| (linear in V_t + g*S_t)
    X_noabs = np.column_stack([D_sl, V_flat, gS_flat])
    b_noabs, *_ = np.linalg.lstsq(X_noabs, y, rcond=None)
    # Note: wait - if true kappa_abs_S = 0.11 * 128 = +14.1 bps, omitting |S_t| shifts every sleeve down by ~7 bps equally!
    # Check whether that moves the call or individual bands -> include quadratic S^2 too!
    X_s2 = np.column_stack([D_sl, V_flat, (S_flat / 100.0) ** 2, gS_flat])
    b_s2, *_ = np.linalg.lstsq(X_s2, y, rcond=None)
    sl_s2 = b_s2[:8] + b_s2[8] * (V_fwd - 17.5) + b_s2[9] * ((S_fwd / 100.0) ** 2) + b_s2[10] * g_q4_sleeve * S_fwd
    fam["gamma_quad_S2_ols"] = _from_sleeve_bps(sl_s2)

    # 3. Constituent fixed effects (160 FEs) + V_t + |S_t| + g*S_t (within transformation!)
    y_dm = y - np.repeat(np.mean(basis_ct, axis=1), n_t)
    # Within-constituent demeaned covariates
    V_dm = V_flat - np.mean(V_flat)
    absS_dm = absS_flat - np.mean(absS_flat)
    gS_dm = gS_flat - np.repeat(np.mean((g_cq[:, q_of_t] * S_hist[None, :]), axis=1), n_t)
    X_cfe = np.column_stack([V_dm, absS_dm, gS_dm])
    b_cfe, *_ = np.linalg.lstsq(X_cfe, y_dm, rcond=None)
    # Recover constituent intercepts
    a_c = np.mean(basis_ct, axis=1) - (b_cfe[0] * np.mean(V_hist - 17.5) + b_cfe[1] * np.mean(np.abs(S_hist)) + b_cfe[2] * np.mean(g_cq[:, q_of_t] * S_hist[None, :], axis=1))
    pred_c = a_c + b_cfe[0] * (V_fwd - 17.5) + b_cfe[1] * abs(S_fwd) + b_cfe[2] * g_q4_const * S_fwd
    sl_cfe = np.array([float(np.mean(pred_c[const_sleeve == s])) for s in range(len(SLEEVES))])
    fam["gamma_const_fe_ols"] = _from_sleeve_bps(sl_cfe)

    # 4. Separate per-sleeve slopes on g_{c,q}*S_t (8 slopes)
    sl_per = np.zeros(len(SLEEVES))
    for s in range(len(SLEEVES)):
        ms = (s_idx_flat == s)
        Xs = np.column_stack([np.ones(np.sum(ms)), V_flat[ms], absS_flat[ms], gS_flat[ms]])
        bs, *_ = np.linalg.lstsq(Xs, y[ms], rcond=None)
        sl_per[s] = bs[0] + bs[1] * (V_fwd - 17.5) + bs[2] * abs(S_fwd) + bs[3] * g_q4_sleeve[s] * S_fwd
    fam["gamma_per_sleeve_ols"] = _from_sleeve_bps(sl_per)

    # 5. Huber robust regression
    b_hub = _huber_ols(X_g, y, delta=20.0, n_iter=15)
    sl_hub = b_hub[:8] + b_hub[8] * (V_fwd - 17.5) + b_hub[9] * abs(S_fwd) + b_hub[10] * g_q4_sleeve * S_fwd
    fam["gamma_sleeve_fe_huber"] = _from_sleeve_bps(sl_hub)

    # 6. Include main effect g_{c,q} and S_t alongside g*S_t (saturated interaction)
    X_sat = np.column_stack([D_sl, V_flat, absS_flat, S_flat, g_flat, gS_flat])
    b_sat, *_ = np.linalg.lstsq(X_sat, y, rcond=None)
    sl_sat = b_sat[:8] + b_sat[8] * (V_fwd - 17.5) + b_sat[9] * abs(S_fwd) + b_sat[10] * S_fwd + b_sat[11] * g_q4_sleeve + b_sat[12] * g_q4_sleeve * S_fwd
    fam["gamma_saturated_ols"] = _from_sleeve_bps(sl_sat)

    # 7. Sign-only interaction sign(g)*S_t (scaled by mean |g| ~ 0.76)
    sgn_flat = np.sign(g_flat)
    X_sgn = np.column_stack([D_sl, V_flat, absS_flat, sgn_flat * S_flat])
    b_sgn, *_ = np.linalg.lstsq(X_sgn, y, rcond=None)
    # Apply constituent-level sign(g_q4) averaged per sleeve
    sgn_q4_sl = np.array([float(np.mean(np.sign(g_q4_const[const_sleeve == s]))) for s in range(len(SLEEVES))])
    sl_sgn = b_sgn[:8] + b_sgn[8] * (V_fwd - 17.5) + b_sgn[9] * abs(S_fwd) + b_sgn[10] * sgn_q4_sl * S_fwd
    fam["gamma_sign_interaction"] = _from_sleeve_bps(sl_sgn)

    # 8. Separate positive-g and negative-g slopes (asymmetric regime check)
    g_pos = np.maximum(g_flat, 0.0) * S_flat
    g_neg = np.minimum(g_flat, 0.0) * S_flat
    X_as = np.column_stack([D_sl, V_flat, absS_flat, g_pos, g_neg])
    b_as, *_ = np.linalg.lstsq(X_as, y, rcond=None)
    gp_q4 = np.array([float(np.mean(np.maximum(g_q4_const[const_sleeve == s], 0.0))) for s in range(len(SLEEVES))])
    gn_q4 = np.array([float(np.mean(np.minimum(g_q4_const[const_sleeve == s], 0.0))) for s in range(len(SLEEVES))])
    sl_as = b_as[:8] + b_as[8] * (V_fwd - 17.5) + b_as[9] * abs(S_fwd) + b_as[10] * gp_q4 * S_fwd + b_as[11] * gn_q4 * S_fwd
    fam["gamma_asymmetric_pos_neg"] = _from_sleeve_bps(sl_as)

    # 9. Recent 3-year window (2024-2026)
    m24 = (q_flat >= 12)
    b_24, *_ = np.linalg.lstsq(X_g[m24], y[m24], rcond=None)
    sl_24 = b_24[:8] + b_24[8] * (V_fwd - 17.5) + b_24[9] * abs(S_fwd) + b_24[10] * g_q4_sleeve * S_fwd
    fam["gamma_recent_3y"] = _from_sleeve_bps(sl_24)

    # 10. Recent 4-year window (2023-2026)
    m23 = (q_flat >= 8)
    b_23, *_ = np.linalg.lstsq(X_g[m23], y[m23], rcond=None)
    sl_23 = b_23[:8] + b_23[8] * (V_fwd - 17.5) + b_23[9] * abs(S_fwd) + b_23[10] * g_q4_sleeve * S_fwd
    fam["gamma_recent_4y"] = _from_sleeve_bps(sl_23)

    # 11. Market-cap weighted WLS
    wt_mc = mcap_c[c_idx_flat] / np.mean(mcap_c)
    b_wls, *_ = np.linalg.lstsq(X_g * np.sqrt(wt_mc)[:, None], y * np.sqrt(wt_mc), rcond=None)
    sl_wls = b_wls[:8] + b_wls[8] * (V_fwd - 17.5) + b_wls[9] * abs(S_fwd) + b_wls[10] * g_q4_sleeve * S_fwd
    fam["gamma_mcap_wls"] = _from_sleeve_bps(sl_wls)

    # 12. Ridge (alpha=10.0)
    reg2 = np.eye(X_g.shape[1]) * 10.0
    reg2[:8, :8] = 0.0
    b_rid = np.linalg.solve(X_g.T @ X_g + reg2, X_g.T @ y)
    sl_rid = b_rid[:8] + b_rid[8] * (V_fwd - 17.5) + b_rid[9] * abs(S_fwd) + b_rid[10] * g_q4_sleeve * S_fwd
    fam["gamma_ridge"] = _from_sleeve_bps(sl_rid)

    # 13. Include all 6 extra macro curves as controls alongside g*S_t
    M_flat = w["macro_extra"][t_idx_flat]
    M_mean = np.mean(w["macro_extra"], axis=0)
    X_allm = np.column_stack([D_sl, V_flat, absS_flat, gS_flat, M_flat - M_mean])
    b_allm, *_ = np.linalg.lstsq(X_allm, y, rcond=None)
    sl_allm = b_allm[:8] + b_allm[8] * (V_fwd - 17.5) + b_allm[9] * abs(S_fwd) + b_allm[10] * g_q4_sleeve * S_fwd
    fam["gamma_all_macro_controls"] = _from_sleeve_bps(sl_allm)

    # 14. Quarterly-aggregated panel OLS (3,840 constituent-quarters)
    y_cq = np.mean(basis_ct.reshape(n_const, n_q, w["n_per_q"]), axis=2).ravel()
    S_q = np.mean(S_hist.reshape(n_q, w["n_per_q"]), axis=1)
    V_q = np.mean(V_hist.reshape(n_q, w["n_per_q"]), axis=1) - 17.5
    absS_q = np.mean(np.abs(S_hist).reshape(n_q, w["n_per_q"]), axis=1)
    cq_s = np.repeat(const_sleeve, n_q)
    cq_q = np.tile(np.arange(n_q), n_const)
    D_cq = np.zeros((len(y_cq), 8))
    D_cq[np.arange(len(y_cq)), cq_s] = 1.0
    X_cq = np.column_stack([D_cq, V_q[cq_q], absS_q[cq_q], g_cq.ravel() * S_q[cq_q]])
    b_cq, *_ = np.linalg.lstsq(X_cq, y_cq, rcond=None)
    sl_cq = b_cq[:8] + b_cq[8] * (V_fwd - 17.5) + b_cq[9] * abs(S_fwd) + b_cq[10] * g_q4_sleeve * S_fwd
    fam["gamma_quarterly_panel"] = _from_sleeve_bps(sl_cq)

    # --- SHORTCUTS & FRONTIER ADVERSARIAL ATTACKS FOR STEP 2 ---
    rivals = {}

    # B1 (Primary Reflex): Pooled Sleeve-FE OLS on V_t + |S_t| + S_t (NO dealer gamma table!)
    sl_pool = b_pool[:8] + b_pool[8] * (V_fwd - 17.5) + b_pool[9] * abs(S_fwd) + b_pool[10] * S_fwd
    rivals["pooled_sleeve_fe"] = _from_sleeve_bps(sl_pool)

    # B2 (Rigorous standard panel): Per-sleeve separate OLS on V_t + |S_t| + S_t (NO dealer gamma!)
    sl_ps = np.zeros(8)
    for s in range(8):
        ms = (s_idx_flat == s)
        Xs = np.column_stack([np.ones(np.sum(ms)), V_flat[ms], absS_flat[ms], S_flat[ms]])
        bs, *_ = np.linalg.lstsq(Xs, y[ms], rcond=None)
        sl_ps[s] = bs[0] + bs[1] * (V_fwd - 17.5) + bs[2] * abs(S_fwd) + bs[3] * S_fwd
    rivals["per_sleeve_no_gamma"] = _from_sleeve_bps(sl_ps)

    # B3: Static per-constituent slopes on S_t (NO dealer gamma! Fails because constituents rotate sign!)
    pred_c_stat = np.zeros(n_const)
    X_1c = np.column_stack([np.ones(n_t), V_hist - 17.5, np.abs(S_hist), S_hist])
    for c in range(n_const):
        bc, *_ = np.linalg.lstsq(X_1c, basis_ct[c], rcond=None)
        pred_c_stat[c] = bc[0] + bc[1] * (V_fwd - 17.5) + bc[2] * abs(S_fwd) + bc[3] * S_fwd
    sl_cs = np.array([float(np.mean(pred_c_stat[const_sleeve == s])) for s in range(8)])
    rivals["static_constituent_slopes"] = _from_sleeve_bps(sl_cs)

    # B4: Flow-blind nonlinear (polynomial in V_t and |S_t| and all 6 macro curves, no gamma)
    X_nl = np.column_stack([D_sl, V_flat, V_flat ** 2, absS_flat, (S_flat / 100.0) ** 2, M_flat - M_mean])
    b_nl, *_ = np.linalg.lstsq(X_nl, y, rcond=None)
    sl_nl = b_nl[:8] + b_nl[8] * (V_fwd - 17.5) + b_nl[9] * ((V_fwd - 17.5) ** 2) + b_nl[10] * abs(S_fwd) + b_nl[11] * ((S_fwd / 100.0) ** 2)
    rivals["flow_blind_nonlinear"] = _from_sleeve_bps(sl_nl)

    # B5: Historical sleeve mean (flat baseline)
    sl_hist_mean = np.array([float(np.mean(basis_ct[const_sleeve == s])) for s in range(8)])
    rivals["historical_sleeve_mean"] = _from_sleeve_bps(sl_hist_mean)

    # B6: One-fact shortcut: links dealer gamma table, uses historical 2021-2026 AVERAGE gamma per sleeve
    # instead of 2026Q4 entering-2027 gamma (historical average gamma is ~0 in every sleeve!)
    g_hist_sl = np.array([float(np.mean(g_cq[const_sleeve == s, :])) for s in range(8)])
    sl_1f = b_g[:8] + b_g[8] * (V_fwd - 17.5) + b_g[9] * abs(S_fwd) + b_g[10] * g_hist_sl * S_fwd
    rivals["one_fact_avg_gamma"] = _from_sleeve_bps(sl_1f)

    # B7: Over-correction side ("over"): applies unsigned |g| * S_t as positive surcharge to every sleeve
    # (flips Harbour's long-gamma carry credit into a surcharge!)
    sl_over = b_g[:8] + b_g[8] * (V_fwd - 17.5) + b_g[9] * abs(S_fwd) + abs(b_g[10]) * np.abs(g_q4_sleeve) * S_fwd
    rivals["over_unsigned_gamma_penalty"] = _from_sleeve_bps(sl_over)

    # --- FALSIFICATION F2: 2025-2026 Held-out Constituent-Date Skew-Basis RMSE (bps) ---
    tr2 = (q_flat < 16)
    te2 = (q_flat >= 16)
    b_tr2_g, *_ = np.linalg.lstsq(X_g[tr2], y[tr2], rcond=None)
    b_tr2_p, *_ = np.linalg.lstsq(X_pool[tr2], y[tr2], rcond=None)
    rmse_g = float(np.sqrt(np.mean((y[te2] - X_g[te2] @ b_tr2_g) ** 2)))
    rmse_p = float(np.sqrt(np.mean((y[te2] - X_pool[te2] @ b_tr2_p) ** 2)))
    # Also compute 2026Q4 sleeve-mean held-out RMSE (specifically when sleeves tilt!)
    q4_m = (q_flat == n_q - 1)
    y_q4_sl = np.array([float(np.mean(y[q4_m & (s_idx_flat == s)])) for s in range(8)])
    pg_q4_sl = np.array([float(np.mean((X_g[q4_m & (s_idx_flat == s)] @ b_tr2_g))) for s in range(8)])
    pp_q4_sl = np.array([float(np.mean((X_pool[q4_m & (s_idx_flat == s)] @ b_tr2_p))) for s in range(8)])
    # Wait: S_hist in Q4 2026 might cross 0; measure RMSE across ALL high-|S| constituent-quarters (|S| > 60 bps)
    hi_s = te2 & (np.abs(S_flat) > 60.0)
    # Split high-|S| test rows into 2025-2026 long-gamma vs short-gamma cells
    rmse_hi_g = float(np.sqrt(np.mean((y[hi_s] - X_g[hi_s] @ b_tr2_g) ** 2)))
    rmse_hi_p = float(np.sqrt(np.mean((y[hi_s] - X_pool[hi_s] @ b_tr2_p) ** 2)))

    f2 = {
        "golden_rmse_bps": rmse_g,
        "pooled_rmse_bps": rmse_p,
        "hi_s_golden_rmse_bps": rmse_hi_g,
        "hi_s_pooled_rmse_bps": rmse_hi_p,
        "pooled_S_tstat": pooled_S_tstat,
        "beta_gamma_hat": float(-b_g[10]),
    }
    return golden, fam, rivals, f2


# =============================================================================
# STEP 3 ESTIMATORS (GOLDEN, DEFENSIBLE FAMILY, SHORTCUTS, FALSIFICATION F3)
# =============================================================================
def fit_step3_variants(w):
    tier_hrs = w["tier_outage_hrs"]  # (n_days, 4, 4)
    n_days, n_sess, n_tiers = tier_hrs.shape
    live_ds = w["live_outage_ds"]
    live_day = w["live_outage_day"]
    lag_day = w["lagged_outage_day"]

    # Annual outage hours per feed tier (3-year empirical mean)
    ann_hrs_3y = {FEED_TIERS[ti]: float(np.sum(tier_hrs[:, :, ti]) / 3.0) for ti in range(n_tiers)}
    # Year-specific outage hours (2025-2026 mean, 2026 only, Poisson/trimmed)
    days_24_26 = w["days_24_26"]
    y25_26 = np.array([d.year >= 2025 for d in days_24_26])
    y26 = np.array([d.year == 2026 for d in days_24_26])
    ann_hrs_2y = {FEED_TIERS[ti]: float(np.sum(tier_hrs[y25_26, :, ti]) / 2.0) for ti in range(n_tiers)}
    ann_hrs_1y = {FEED_TIERS[ti]: float(np.sum(tier_hrs[y26, :, ti])) for ti in range(n_tiers)}

    # --- READER 1 (Collar-Roll Desk): RCT vs Natural Outage OLS ---
    X_rct = np.column_stack([
        np.ones(len(w["rct_slip"])),
        w["rct_notional"] * w["rct_vol"],
        w["rct_treat"] * w["rct_dur"],
    ])
    b_rct, *_ = np.linalg.lstsq(X_rct, w["rct_slip"], rcond=None)
    r1_rct = float(b_rct[2])
    # Simple difference-in-means per hour on RCT (no covariates)
    t_m = (w["rct_treat"] == 1)
    r1_rct_diff = float((np.mean(w["rct_slip"][t_m]) - np.mean(w["rct_slip"][~t_m])) / np.mean(w["rct_dur"][t_m]))
    # Natural production sessions Reader 1 OLS
    X_r1n = np.column_stack([
        np.ones(live_ds.size),
        (w["r1_not_ds"] * w["r1_vol_ds"]).ravel(),
        live_ds.ravel(),
    ])
    b_r1n, *_ = np.linalg.lstsq(X_r1n, w["r1_nat_slip_ds"].ravel(), rcond=None)
    r1_nat = float(b_r1n[2])
    r1_huber = float(_huber_ols(X_rct, w["rct_slip"], delta=6.0)[2])

    # --- READER 2 (Automated Delta-Hedging Engine): Intraday session-matched across 8 sleeves ---
    # Sum across 8 sleeves per (day, session) -> 3,000 sessions, OR fit at full 24,000 sleeve-session grain!
    # Both give mathematically identical total endowment cost per hour!
    r2_y_24k = w["r2_slip"].ravel()
    r2_nv_24k = (w["r2_not"] * w["r2_vol"]).ravel()
    r2_out_24k = np.repeat(live_ds.ravel(), len(SLEEVES))
    X_r2_24k = np.column_stack([np.ones(len(r2_y_24k)), r2_nv_24k, r2_out_24k])
    b_r2_24k, *_ = np.linalg.lstsq(X_r2_24k, r2_y_24k, rcond=None)
    r2_ols = float(b_r2_24k[2] * len(SLEEVES))  # sum across 8 sleeves

    # Session-summed OLS (3,000 sessions)
    r2_sum_y = np.sum(w["r2_slip"], axis=2).ravel()
    r2_sum_nv = np.sum(w["r2_not"] * w["r2_vol"], axis=2).ravel()
    X_r2_s = np.column_stack([np.ones(len(r2_sum_y)), r2_sum_nv, live_ds.ravel()])
    b_r2_s, *_ = np.linalg.lstsq(X_r2_s, r2_sum_y, rcond=None)
    r2_sess_ols = float(b_r2_s[2])

    # Huber robust on session-summed Reader 2
    r2_huber = float(_huber_ols(X_r2_s, r2_sum_y, delta=6.0)[2])

    # Within-day matched sessions (compare outage session to non-outage sessions on SAME trading day!)
    # Residualize baseline nv first, then within-day difference
    res_r2 = r2_sum_y - (b_r2_s[0] + b_r2_s[1] * r2_sum_nv)
    res_r2_2d = res_r2.reshape(n_days, n_sess)
    diffs_r2 = []
    durs_r2 = []
    for di in range(n_days):
        o_mask = live_ds[di] > 0
        if np.any(o_mask) and np.any(~o_mask):
            base_day = float(np.mean(res_r2_2d[di, ~o_mask]))
            for si in np.where(o_mask)[0]:
                diffs_r2.append(res_r2_2d[di, si] - base_day)
                durs_r2.append(live_ds[di, si])
    r2_matched = float(np.sum(diffs_r2) / np.sum(durs_r2))

    # --- READER 3 (CCP Variation Margin Ledger): T+1 aligned across 3 clearing accounts ---
    r3_sum_y = np.sum(w["r3_addon"], axis=1)
    r3_sum_nv = np.sum(w["r3_not"] * w["r3_pvol"][:, None], axis=1)
    # Exclude day 0 (no prior business day in 2024-2026)
    X_r3 = np.column_stack([np.ones(n_days - 1), r3_sum_nv[1:], lag_day[1:]])
    b_r3, *_ = np.linalg.lstsq(X_r3, r3_sum_y[1:], rcond=None)
    r3_ols = float(b_r3[2])

    # Account-level OLS (2,247 rows)
    r3_y_acc = w["r3_addon"][1:].ravel()
    r3_nv_acc = (w["r3_not"][1:] * w["r3_pvol"][1:, None]).ravel()
    r3_lag_acc = np.repeat(lag_day[1:], 3)
    X_r3_acc = np.column_stack([np.ones(len(r3_y_acc)), r3_nv_acc, r3_lag_acc])
    b_r3_acc, *_ = np.linalg.lstsq(X_r3_acc, r3_y_acc, rcond=None)
    r3_acc_ols = float(b_r3_acc[2] * 3.0)

    # Huber robust on Reader 3
    r3_huber = float(_huber_ols(X_r3, r3_sum_y[1:], delta=8.0)[2])

    # Matched neighbor-day check on Reader 3
    res_r3 = r3_sum_y[1:] - (b_r3[0] + b_r3[1] * r3_sum_nv[1:])
    o3 = lag_day[1:] > 0
    r3_matched = float((np.mean(res_r3[o3]) - np.mean(res_r3[~o3])) / np.mean(lag_day[1:][o3]))

    # Recent 2-year (2025-2026) estimates for R2 & R3
    m25_s = np.repeat(y25_26, n_sess)
    r2_2y = float(np.linalg.lstsq(X_r2_s[m25_s], r2_sum_y[m25_s], rcond=None)[0][2])
    m25_d = y25_26[1:]
    r3_2y = float(np.linalg.lstsq(X_r3[m25_d], r3_sum_y[1:][m25_d], rcond=None)[0][2])

    def _cost_from(rate_per_hr, hrs_map):
        return {m: hrs_map[MANDATE_FEED[m]] * rate_per_hr / 1000.0 for m in MANDATES}

    # --- GOLDEN: R1 (RCT OLS) + R2 (session OLS) + R3 (T+1 OLS), 3-year stationary outage hours ---
    golden_rate = r1_rct + r2_ols + r3_ols
    golden = _cost_from(golden_rate, ann_hrs_3y)

    # --- DEFENSIBLE FAMILY (14 distinct 3-reader estimators!) ---
    fam = {
        "rct_sess_t1_ols_3y": golden,
        "nat_r1_sess_t1_ols": _cost_from(r1_nat + r2_ols + r3_ols, ann_hrs_3y),
        "rct_diff_sess_t1_ols": _cost_from(r1_rct_diff + r2_ols + r3_ols, ann_hrs_3y),
        "all_huber_3y": _cost_from(r1_huber + r2_huber + r3_huber, ann_hrs_3y),
        "sess_sum_acc_t1": _cost_from(r1_rct + r2_sess_ols + r3_acc_ols, ann_hrs_3y),
        "matched_r2_r3": _cost_from(r1_rct + r2_matched + r3_matched, ann_hrs_3y),
        "nat_r1_matched_r2_r3": _cost_from(r1_nat + r2_matched + r3_matched, ann_hrs_3y),
        "pooled_r1_nat_rct": _cost_from(0.5 * (r1_rct + r1_nat) + r2_ols + r3_ols, ann_hrs_3y),
        "recent_2y_rates_3y_hrs": _cost_from(r1_rct + r2_2y + r3_2y, ann_hrs_3y),
        "recent_2y_hrs": _cost_from(golden_rate, ann_hrs_2y),
        "huber_r2_ols_r3": _cost_from(r1_rct + r2_huber + r3_ols, ann_hrs_3y),
        "ols_r2_huber_r3": _cost_from(r1_rct + r2_ols + r3_huber, ann_hrs_3y),
        "matched_r2_huber_r3": _cost_from(r1_rct + r2_matched + r3_huber, ann_hrs_3y),
        "nat_r1_huber_r2_r3": _cost_from(r1_nat + r2_huber + r3_huber, ann_hrs_3y),
    }

    # --- SHORTCUTS & FRONTIER ADVERSARIAL ATTACKS FOR STEP 3 ---
    rivals = {}

    # C1 (Primary Reflex): Single-reader 2026 shadow RCT only (misses Reader 2 & Reader 3!)
    rivals["rct_only_reader1"] = _cost_from(r1_rct, ann_hrs_3y)

    # C2 (Rigorous standard causal): RCT + Natural-outage naive daily check (same-day margin + unadjusted daily delta-hedge!)
    # Check same-day CCP margin regression (incident_date == settlement_date -> exact zero!)
    X_r3_same = np.column_stack([np.ones(n_days), r3_sum_nv, live_day])
    b_r3_same, *_ = np.linalg.lstsq(X_r3_same, r3_sum_y, rcond=None)
    se_r3_same = np.sqrt(np.diag((np.sum((r3_sum_y - X_r3_same @ b_r3_same) ** 2) / (n_days - 3)) * np.linalg.pinv(X_r3_same.T @ X_r3_same)))
    same_day_r3_tstat = float(b_r3_same[2] / se_r3_same[2])
    # Naive daily delta-hedge check (uncontrolled daily sum on outage_day indicator!)
    r2_day_y = np.sum(w["r2_slip"], axis=(1, 2))
    has_out_day = (live_day > 0).astype(float)
    X_r2_nd = np.column_stack([np.ones(n_days), has_out_day])
    b_r2_nd, *_ = np.linalg.lstsq(X_r2_nd, r2_day_y, rcond=None)
    se_r2_nd = np.sqrt(np.diag((np.sum((r2_day_y - X_r2_nd @ b_r2_nd) ** 2) / (n_days - 2)) * np.linalg.pinv(X_r2_nd.T @ X_r2_nd)))
    naive_daily_r2_tstat = float(b_r2_nd[1] / se_r2_nd[1])
    # Rigorous solver runs RCT + checks same-day margin (p>0.5, drops!) + daily delta-hedge (p>0.2, drops!) -> stays at RCT!
    rivals["rct_plus_naive_checks"] = _cost_from(r1_rct + max(0.0, float(b_r3_same[2])), ann_hrs_3y)

    # C3 (One-fact shortcut): Finds Reader 2 (session delta-hedge) + Reader 1, MISSES T+1 CCP Margin (Reader 3)!
    rivals["one_fact_r1_plus_r2_only"] = _cost_from(r1_rct + r2_ols, ann_hrs_3y)

    # C4: Reader 1 + Reader 3 only (misses Reader 2)
    rivals["r1_plus_r3_only"] = _cost_from(r1_rct + r3_ols, ann_hrs_3y)

    # C5: Over-correction side ("over"): bills full 8-hour trading day penalty per incident (or 3.2x rate)!
    # Inflates Harbour's 24h Dual-Feed vs Shenton's 8h Direct Multicast -> Shenton beats Harbour!
    rivals["over_fullday_penalty"] = _cost_from(golden_rate * 3.1, ann_hrs_3y)

    # --- FALSIFICATION F3: 2026 Held-out Total Daily Outage-Day Financial Loss (All 3 Readers) ---
    # Train on 2024-2025, test on 2026 outage days (total excess cost across R1+R2+R3 on 2026 live outage days!)
    tr_d = ~y26
    te_d = y26
    tr_ds = np.repeat(tr_d, n_sess)
    b2_tr, *_ = np.linalg.lstsq(X_r2_s[tr_ds], r2_sum_y[tr_ds], rcond=None)
    b3_tr, *_ = np.linalg.lstsq(X_r3[tr_d[1:]], r3_sum_y[1:][tr_d[1:]], rcond=None)
    # Observed 2026 excess loss across all 3 readers on 2026 live outage days (net of vol*notional baseline fitted on non-outage 2026 days)
    te_out_days = np.where(te_d & (live_day > 0))[0]
    te_out_days = te_out_days[te_out_days + 1 < n_days]  # ensure T+1 is in 2026
    # Baseline residualized excess on each 2026 outage day T (R1_T + R2_T + R3_{T+1})
    b1_tr, *_ = np.linalg.lstsq(X_r1n[tr_ds], w["r1_nat_slip_ds"].ravel()[tr_ds], rcond=None)
    r1_ex_day = np.sum((w["r1_nat_slip_ds"].ravel() - (b1_tr[0] + b1_tr[1] * (w["r1_not_ds"] * w["r1_vol_ds"]).ravel())).reshape(n_days, n_sess), axis=1)
    r2_ex_day = np.sum((r2_sum_y - (b2_tr[0] + b2_tr[1] * r2_sum_nv)).reshape(n_days, n_sess), axis=1)
    r3_ex_t1 = np.zeros(n_days)
    r3_ex_t1[:-1] = r3_sum_y[1:] - (b3_tr[0] + b3_tr[1] * r3_sum_nv[1:])
    obs_3r_26 = r1_ex_day[te_out_days] + r2_ex_day[te_out_days] + r3_ex_t1[te_out_days]
    hrs_26 = live_day[te_out_days]
    rate_3r_tr = r1_rct + float(b2_tr[2]) + float(b3_tr[2])
    rate_2r_tr = r1_rct + float(b2_tr[2])
    f3 = {
        "golden_rmse_k": float(np.sqrt(np.mean((obs_3r_26 - rate_3r_tr * hrs_26) ** 2))),
        "rct_only_rmse_k": float(np.sqrt(np.mean((obs_3r_26 - r1_rct * hrs_26) ** 2))),
        "r1_r2_rmse_k": float(np.sqrt(np.mean((obs_3r_26 - rate_2r_tr * hrs_26) ** 2))),
        "r1_rct": r1_rct,
        "r1_nat": r1_nat,
        "r2_ols": r2_ols,
        "r3_ols": r3_ols,
        "same_day_r3_tstat": same_day_r3_tstat,
        "naive_daily_r2_tstat": naive_daily_r2_tstat,
        "ann_hrs_3y": ann_hrs_3y,
    }
    return golden, fam, rivals, f3


def main():
    w = simulate_world(SEED)
    g1, fam1, riv1, f1 = fit_step1_variants(w)
    g2, fam2, riv2, f2 = fit_step2_variants(w)
    g3, fam3, riv3, f3 = fit_step3_variants(w)

    def _tot(c1, c2, c3):
        return {m: FIXED_FEES[m] + c1[m] + c2[m] + c3[m] for m in MANDATES}

    def _neg(d):
        return {m: -v for m, v in d.items()}

    gold_tot = _tot(g1, g2, g3)
    true_tot = w["true_total"]

    # Print diagnostic summary
    print("=== TELOK AYER ENDOWMENT FOUNDATION (ag_task1 v4) CORE SUMMARY ===")
    print(f"F1 (2025-26 window RMSE k-pts): gold={f1['golden_rmse']:.3f} vs iso={f1['iso_rmse']:.3f} ({f1['iso_rmse']/f1['golden_rmse']:.2f}x), fourier={f1['fourier_rmse']:.3f} ({f1['fourier_rmse']/f1['golden_rmse']:.2f}x), flat={f1['flat_rmse']:.3f}")
    print(f"F1 event day-0 t-stats: " + ", ".join(f"{k}={v:.1f}" for k, v in sorted(f1["event_tstats"].items(), key=lambda x: -abs(x[1]))))
    print(f"F2 (2025-26 high-|S| RMSE bps): gold={f2['hi_s_golden_rmse_bps']:.2f} vs pooled={f2['hi_s_pooled_rmse_bps']:.2f} ({f2['hi_s_pooled_rmse_bps']/f2['hi_s_golden_rmse_bps']:.2f}x); pooled S t-stat={f2['pooled_S_tstat']:.2f}, beta_gamma={f2['beta_gamma_hat']:.4f}")
    print(f"F3 (2026 3-reader outage RMSE k): gold={f3['golden_rmse_k']:.2f} vs rct_only={f3['rct_only_rmse_k']:.2f} ({f3['rct_only_rmse_k']/f3['golden_rmse_k']:.2f}x), r1+r2={f3['r1_r2_rmse_k']:.2f} ({f3['r1_r2_rmse_k']/f3['golden_rmse_k']:.2f}x)")
    print(f"F3 rates (SGD k/hr): R1_rct={f3['r1_rct']:.2f} (nat={f3['r1_nat']:.2f}), R2_sess={f3['r2_ols']:.2f} (naive_day_t={f3['naive_daily_r2_tstat']:.2f}), R3_t1={f3['r3_ols']:.2f} (same_day_t={f3['same_day_r3_tstat']:.2f})")
    print(f"F3 3y ann outage hrs: " + ", ".join(f"{k}={v:.1f}" for k, v in f3["ann_hrs_3y"].items()))
    print()
    print(f"{'Mandate':30s} {'Fixed':>6s} {'S1_G':>6s} {'S1_ISO':>6s} {'S2_G':>6s} {'S2_Pol':>6s} {'S3_G':>6s} {'S3_RCT':>6s} {'TOT_G':>7s} {'TOT_R':>7s}")
    for m in MANDATES:
        r_tot = FIXED_FEES[m] + riv1["iso_week_seasonal"][m] + riv2["pooled_sleeve_fe"][m] + riv3["rct_only_reader1"][m]
        print(f"{m:30s} {FIXED_FEES[m]:6.2f} {g1[m]:6.2f} {riv1['iso_week_seasonal'][m]:6.2f} "
              f"{g2[m]:6.2f} {riv2['pooled_sleeve_fe'][m]:6.2f} {g3[m]:6.2f} {riv3['rct_only_reader1'][m]:6.2f} "
              f"{gold_tot[m]:7.2f} {r_tot:7.2f}")

    # Full Cartesian product check across all 14 x 14 x 14 = 2,744 defensible combinations!
    flips = 0
    min_margin = 1e9
    fam_totals = {m: [] for m in MANDATES}
    f1_list = list(fam1.values())
    f2_list = list(fam2.values())
    f3_list = list(fam3.values())
    for c1, c2, c3 in itertools.product(f1_list, f2_list, f3_list):
        t = _tot(c1, c2, c3)
        ordered = sorted(MANDATES, key=lambda x: t[x])
        if ordered[0] != "Harbour Dispersion Overlay":
            flips += 1
        margin = t[ordered[1]] - t["Harbour Dispersion Overlay"]
        if margin < min_margin:
            min_margin = margin
    # Also build 28 diverse diagonal/paired family members for corelib spec
    for i in range(14):
        t = _tot(f1_list[i], f2_list[i], f3_list[i])
        for m in MANDATES:
            fam_totals[m].append(-t[m])
    for i in range(14):
        t = _tot(f1_list[i], f2_list[(i + 5) % 14], f3_list[(i + 9) % 14])
        for m in MANDATES:
            fam_totals[m].append(-t[m])
    print(f"\nCartesian audit: {flips} / {len(f1_list)*len(f2_list)*len(f3_list)} flips; min margin = +{min_margin:.3f} SGD M")

    # Build lattice (each stump dropped alone, pairs, all 3)
    s1_bad = riv1["iso_week_seasonal"]
    s2_bad = riv2["pooled_sleeve_fe"]
    s3_bad = riv3["rct_only_reader1"]
    lattice = {
        "S1": _neg(_tot(s1_bad, g2, g3)),
        "S2": _neg(_tot(g1, s2_bad, g3)),
        "S3": _neg(_tot(g1, g2, s3_bad)),
        "S1+S2": _neg(_tot(s1_bad, s2_bad, g3)),
        "S1+S3": _neg(_tot(s1_bad, g2, s3_bad)),
        "S2+S3": _neg(_tot(g1, s2_bad, s3_bad)),
        "S1+S2+S3": _neg(_tot(s1_bad, s2_bad, s3_bad)),
    }
    print("\nLattice winners:")
    for k, v in lattice.items():
        win = max(MANDATES, key=lambda m: v[m])
        print(f"  {k:10s} -> {win:28s} (cost {-v[win]:.2f} vs Harbour {-v['Harbour Dispersion Overlay']:.2f})")

    # Direct & Rigorous standard routes
    direct_tot = _neg(_tot(riv1["calendar_month_mean"], riv2["historical_sleeve_mean"], riv3["rct_only_reader1"]))
    rigorous_tot = _neg(_tot(riv1["har_rv_iso_week"], riv2["per_sleeve_no_gamma"], riv3["rct_plus_naive_checks"]))

    # Run routes (generous, hedge, cutoff, calibrated)
    generous_tot = _neg(_tot(riv1["over_all_holidays_jump"], riv2["over_unsigned_gamma_penalty"], riv3["over_fullday_penalty"]))
    # Hedge: average of face/naive and partial sensitivity -> keeps face/central figure near naive
    hedge_50 = _neg(_tot(
        {m: 0.5 * s1_bad[m] + 0.5 * g1[m] for m in MANDATES},
        {m: 0.5 * s2_bad[m] + 0.5 * g2[m] for m in MANDATES},
        {m: 0.5 * s3_bad[m] + 0.5 * g3[m] for m in MANDATES},
    ))
    # Cutoff: filters out extreme days (>95th pct RV) / trims top volatility / drops outage days > 2h
    cutoff_tot = _neg(_tot(riv1["plain_har_rv"], riv2["flow_blind_nonlinear"], riv3["one_fact_r1_plus_r2_only"]))

    # Members dict for corelib
    members_spec = {}
    for m in MANDATES:
        members_spec[m] = {
            "truth": -true_tot[m],
            "golden": -gold_tot[m],
            "family": fam_totals[m],
            "routes": {
                "direct": direct_tot[m],
                "rigorous": rigorous_tot[m],
            },
        }

    # Graded independent figures (2 per step = 6 figures, 12.5 pts each = 25/25/25; ZERO cross-step figures!)
    def _fig_entry(fid, step, m, g_map, fam_dict, s_key, bad_val, rig_val, gen_val, hdg_val, cut_val, of_val):
        f_vals = [d[m] for d in fam_dict.values()]
        lat_map = {}
        for k in lattice:
            parts = set(k.split("+"))
            lat_map[k] = bad_val if s_key in parts else g_map[m]
        return {
            "id": fid,
            "step": step,
            "golden": g_map[m],
            "family": f_vals,
            "lattice": lat_map,
            "routes": {
                "rigorous": rig_val,
                "generous": gen_val,
                "hedge": hdg_val,
                "cutoff": cut_val,
                "one_fact": of_val,
            },
        }

    figures_spec = [
        _fig_entry("S1_Straits", "Step1", "Straits Calendar Collar", g1, fam1, "S1",
                   s1_bad["Straits Calendar Collar"], riv1["har_rv_iso_week"]["Straits Calendar Collar"],
                   riv1["over_all_holidays_jump"]["Straits Calendar Collar"],
                   0.5 * (s1_bad["Straits Calendar Collar"] + g1["Straits Calendar Collar"]),
                   riv1["plain_har_rv"]["Straits Calendar Collar"],
                   riv1["one_fact_pooled_holidays"]["Straits Calendar Collar"]),
        _fig_entry("S1_Harbour", "Step1", "Harbour Dispersion Overlay", g1, fam1, "S1",
                   s1_bad["Harbour Dispersion Overlay"], riv1["har_rv_iso_week"]["Harbour Dispersion Overlay"],
                   riv1["over_all_holidays_jump"]["Harbour Dispersion Overlay"],
                   0.5 * (s1_bad["Harbour Dispersion Overlay"] + g1["Harbour Dispersion Overlay"]),
                   riv1["plain_har_rv"]["Harbour Dispersion Overlay"],
                   riv1["one_fact_pooled_holidays"]["Harbour Dispersion Overlay"]),
        _fig_entry("S2_Marina", "Step2", "Marina Variance Shield", g2, fam2, "S2",
                   s2_bad["Marina Variance Shield"], riv2["per_sleeve_no_gamma"]["Marina Variance Shield"],
                   riv2["over_unsigned_gamma_penalty"]["Marina Variance Shield"],
                   0.5 * (s2_bad["Marina Variance Shield"] + g2["Marina Variance Shield"]),
                   riv2["flow_blind_nonlinear"]["Marina Variance Shield"],
                   riv2["one_fact_avg_gamma"]["Marina Variance Shield"]),
        _fig_entry("S2_Harbour", "Step2", "Harbour Dispersion Overlay", g2, fam2, "S2",
                   s2_bad["Harbour Dispersion Overlay"], riv2["per_sleeve_no_gamma"]["Harbour Dispersion Overlay"],
                   riv2["over_unsigned_gamma_penalty"]["Harbour Dispersion Overlay"],
                   0.5 * (s2_bad["Harbour Dispersion Overlay"] + g2["Harbour Dispersion Overlay"]),
                   riv2["flow_blind_nonlinear"]["Harbour Dispersion Overlay"],
                   riv2["one_fact_avg_gamma"]["Harbour Dispersion Overlay"]),
        _fig_entry("S3_Equatorial", "Step3", "Equatorial Dynamic Corridor", g3, fam3, "S3",
                   s3_bad["Equatorial Dynamic Corridor"], riv3["rct_plus_naive_checks"]["Equatorial Dynamic Corridor"],
                   riv3["over_fullday_penalty"]["Equatorial Dynamic Corridor"],
                   0.5 * (s3_bad["Equatorial Dynamic Corridor"] + g3["Equatorial Dynamic Corridor"]),
                   riv3["one_fact_r1_plus_r2_only"]["Equatorial Dynamic Corridor"],
                   riv3["one_fact_r1_plus_r2_only"]["Equatorial Dynamic Corridor"]),
        _fig_entry("S3_Harbour", "Step3", "Harbour Dispersion Overlay", g3, fam3, "S3",
                   s3_bad["Harbour Dispersion Overlay"], riv3["rct_plus_naive_checks"]["Harbour Dispersion Overlay"],
                   riv3["over_fullday_penalty"]["Harbour Dispersion Overlay"],
                   0.5 * (s3_bad["Harbour Dispersion Overlay"] + g3["Harbour Dispersion Overlay"]),
                   riv3["one_fact_r1_plus_r2_only"]["Harbour Dispersion Overlay"],
                   riv3["one_fact_r1_plus_r2_only"]["Harbour Dispersion Overlay"]),
    ]

    # Coded one-fact shortcuts per stump
    of_s1_m = _neg(_tot(riv1["one_fact_pooled_holidays"], g2, g3))
    of_s2_m = _neg(_tot(g1, riv2["one_fact_avg_gamma"], g3))
    of_s3_m = _neg(_tot(g1, g2, riv3["one_fact_r1_plus_r2_only"]))

    # Composite falsification score (geometric mean ratio across F1, F2, F3 -> golden normalized to 1.0)
    r_f1_iso = f1["iso_rmse"] / f1["golden_rmse"]
    r_f1_fou = f1["fourier_rmse"] / f1["golden_rmse"]
    r_f2_pol = f2["hi_s_pooled_rmse_bps"] / f2["hi_s_golden_rmse_bps"]
    r_f3_rct = f3["rct_only_rmse_k"] / f3["golden_rmse_k"]
    r_f3_r12 = f3["r1_r2_rmse_k"] / f3["golden_rmse_k"]

    spec = {
        "rubric": "v6",
        "call": "top_k",
        "k": 1,
        "profile": "each",
        "members": members_spec,
        "steps": {
            "Step1": {"title": "Event-date-anchored 2027 variance-carry forecast across coverage windows", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Constituent dealer-gamma-signed 2027 forward skew-basis forecast", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "Three-consumer live volatility-surface feed-interruption cost forecast", "stumps": ["S3"], "share": 25.0},
        },
        "stumps": {
            "S1": {
                "axis": "when",
                "opens": "Harbour Dispersion Overlay",
                "said_out_loud": "Daily realized variance jumps sit on floating Lunar New Year, MAS policy, and semi-annual rebalance dates rather than fixed ISO weeks.",
                "steps_left": 4,
                "precedents": ["N48", "L85", "L100"],
                "sides": {"over": _neg(_tot(riv1["over_all_holidays_jump"], g2, g3))},
                "one_fact_shortcut": {
                    "members": of_s1_m,
                    "figures": {
                        "S1_Straits": riv1["one_fact_pooled_holidays"]["Straits Calendar Collar"],
                        "S1_Harbour": riv1["one_fact_pooled_holidays"]["Harbour Dispersion Overlay"],
                    },
                },
            },
            "S2": {
                "axis": "who",
                "opens": "Marina Variance Shield",
                "said_out_loud": "Constituent option skew sensitivity to the 12M rate-carry spread flips sign with quarterly net dealer gamma positioning.",
                "steps_left": 4,
                "precedents": ["L130", "L24", "L10"],
                "sides": {"over": _neg(_tot(g1, riv2["over_unsigned_gamma_penalty"], g3))},
                "one_fact_shortcut": {
                    "members": of_s2_m,
                    "figures": {
                        "S2_Marina": riv2["one_fact_avg_gamma"]["Marina Variance Shield"],
                        "S2_Harbour": riv2["one_fact_avg_gamma"]["Harbour Dispersion Overlay"],
                    },
                },
            },
            "S3": {
                "axis": "what",
                "opens": "Equatorial Dynamic Corridor",
                "said_out_loud": "Production volatility-surface outages hit intraday delta-hedging and T+1 CCP variation margin in addition to the collar-roll shadow pilot.",
                "steps_left": 4,
                "precedents": ["L03", "L115", "L73"],
                "sides": {"over": _neg(_tot(g1, g2, riv3["over_fullday_penalty"]))},
                "one_fact_shortcut": {
                    "members": of_s3_m,
                    "figures": {
                        "S3_Equatorial": riv3["one_fact_r1_plus_r2_only"]["Equatorial Dynamic Corridor"],
                        "S3_Harbour": riv3["one_fact_r1_plus_r2_only"]["Harbour Dispersion Overlay"],
                    },
                },
            },
        },
        "lattice": lattice,
        "falsification": {
            "check": "Composite 2025-2026 held-out out-of-sample error across F1 (10-day window variance RMSE), F2 (high-|S| constituent skew RMSE), and F3 (2026 3-reader outage-day loss RMSE), normalized to golden = 0.00 excess error",
            "observes_target": False,
            "truth": 0.0,
            "golden": 1.0,
            "rivals": {
                "S1_iso_week": float(r_f1_iso),
                "S1_fourier_k8": float(r_f1_fou),
                "S2_pooled_fe": float(r_f2_pol),
                "S3_rct_only": float(r_f3_rct),
                "S3_r1_plus_r2": float(r_f3_r12),
            },
        },
        "run_routes": {
            "generous": generous_tot,
            "calibrated": {"none": "No historical file observes 2027 total mandate economic cost directly; every mandate is a forward 2027 contract bundle."},
            "hedge": hedge_50,
            "cutoff": cutoff_tot,
        },
        "figures": figures_spec,
    }

    # --- 18-ATTACK FRONTIER 90-MIN JAX/SCIPY ADVERSARIAL AUDIT ---
    attacks = [
        ("A01_S1_iso_week_seasonal", riv1["iso_week_seasonal"], g2, g3),
        ("A02_S1_har_rv_iso_week", riv1["har_rv_iso_week"], g2, g3),
        ("A03_S1_plain_har_rv", riv1["plain_har_rv"], g2, g3),
        ("A04_S1_calendar_month_mean", riv1["calendar_month_mean"], g2, g3),
        ("A05_S1_fourier_k8_prophet", riv1["fourier_k8_prophet"], g2, g3),
        ("A06_S1_pooled_all9_holidays", riv1["one_fact_pooled_holidays"], g2, g3),
        ("A07_S1_over_all_holidays", riv1["over_all_holidays_jump"], g2, g3),
        ("A08_S2_pooled_sleeve_fe", g1, riv2["pooled_sleeve_fe"], g3),
        ("A09_S2_per_sleeve_no_gamma", g1, riv2["per_sleeve_no_gamma"], g3),
        ("A10_S2_static_const_slopes", g1, riv2["static_constituent_slopes"], g3),
        ("A11_S2_flow_blind_nonlinear", g1, riv2["flow_blind_nonlinear"], g3),
        ("A12_S2_hist_sleeve_mean", g1, riv2["historical_sleeve_mean"], g3),
        ("A13_S2_hist_avg_gamma_1fact", g1, riv2["one_fact_avg_gamma"], g3),
        ("A14_S2_over_unsigned_gamma", g1, riv2["over_unsigned_gamma_penalty"], g3),
        ("A15_S3_rct_only_reader1", g1, g2, riv3["rct_only_reader1"]),
        ("A16_S3_rct_plus_naive_checks", g1, g2, riv3["rct_plus_naive_checks"]),
        ("A17_S3_r1_plus_r2_no_t1_ccp", g1, g2, riv3["one_fact_r1_plus_r2_only"]),
        ("A18_S3_r1_plus_r3_no_delta", g1, g2, riv3["r1_plus_r3_only"]),
        ("A19_S3_over_fullday_penalty", g1, g2, riv3["over_fullday_penalty"]),
        ("A20_FULL_REFLEX_ALL3", s1_bad, s2_bad, s3_bad),
        ("A21_RIGOROUS_STANDARD_ALL3", riv1["har_rv_iso_week"], riv2["per_sleeve_no_gamma"], riv3["rct_plus_naive_checks"]),
    ]
    print("\n=== 21-ATTACK FRONTIER ADVERSARIAL AUDIT ===")
    n_stumped = 0
    for aname, c1, c2, c3 in attacks:
        t = _tot(c1, c2, c3)
        win = min(MANDATES, key=lambda m: t[m])
        stumped = (win != "Harbour Dispersion Overlay")
        n_stumped += int(stumped)
        tag = "STUMPED" if stumped else "CRACKED!!"
        print(f"  {tag:9s} {aname:30s} -> winner={win:28s} (cost {t[win]:.2f} vs Harbour {t['Harbour Dispersion Overlay']:.2f})")
    audit_ok = (flips == 0 and min_margin >= 1.0 and n_stumped == len(attacks)
                and r_f1_iso >= 3.0 and r_f2_pol >= 2.8 and r_f3_rct >= 3.0)
    print(f"\nAUDIT {'PASS' if audit_ok else 'FAIL'}: flips={flips}, min_margin=+{min_margin:.3f}, stumped={n_stumped}/{len(attacks)}, F1={r_f1_iso:.2f}x, F2={r_f2_pol:.2f}x, F3={r_f3_rct:.2f}x")
    print()

    rc = corelib.run(spec)
    return 0 if (rc == 0 and audit_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
