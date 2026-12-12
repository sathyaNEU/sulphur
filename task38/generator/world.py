#!/usr/bin/env python3
"""world.py: Limmat Merchant Clearing AG (Zurich & Basel, Switzerland; CHF) world constants,
exact calendar-aligned core.py simulation bridge, entity naming, timestamps, and metadata definitions.
"""
import calendar
import datetime as dt
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core as C  # noqa: E402

ORG = "Limmat Merchant Clearing AG"
ORG_SHORT = "Limmat Merchant Clearing"
MANDATE_ID = "LMC-BRM-2028-03"
AS_OF = "2027-12-31"
UTC = dt.timezone.utc
ZURICH_TZ = "Europe/Zurich"

# Approved Swiss personas from fingerprint card cards/task38.json (world.people)
PEOPLE = {
    "chair": "Milka Ott",
    "cro": "Leano Stadelmann",
    "planning": "Theres Wegmann",
    "fraud_ops": "Lian Vogt",
    "analyst": "Caroline Koch",
}

FILES = {
    "mandate": "limmat_board_risk_mandate_2028.pdf",
    "suites": "candidate_fraud_suites_2028.json",
    "cnp": "cnp_merchant_monthly_2025_2027.csv",
    "scheme": "swiss_scheme_quarterly_telemetry.csv",
    "wire_alerts": "instant_wire_alerts_2025_2027.csv",
    "recall_log": "recall_settlement_log_2025_2027.csv",
    "roster": "desk_shift_roster_2028.csv",
    "bustout": "portfolio_bustout_monthly_2025_2027.csv",
    "lifecycle": "merchant_lifecycle_events_2025_2027.csv",
    "outlook": "limmat_commercial_outlook_2028.xlsx",
    "leases": "zurich_hq_office_leases_2027.csv",
    "rebates": "scheme_interchange_rebates_2027.csv",
}

DISTRACTORS = [FILES["leases"], FILES["rebates"]]

GOLDEN_CSV = "limmat_suite_ranking_2028.csv"
GOLDEN_XLSX = "limmat_suite_backup_2028.xlsx"

# Distinct per-file timestamps inside the closed pack calendar (all <= 2027-12-31, no shared stamps)
# Note: max operational event timestamp is 2027-12-31 17:36:44 CET (= 16:36:44 UTC), so evening
# 2027-12-31 UTC pull times sit strictly after every operational record and on as_of = 2027-12-31.
PDF_STAMPS = {
    FILES["mandate"]: (
        dt.datetime(2027, 12, 17, 9, 14, 22, tzinfo=UTC),
        dt.datetime(2027, 12, 20, 16, 42, 11, tzinfo=UTC),
    ),
}

OFFICE_STAMPS = [
    (
        FILES["outlook"],
        PEOPLE["planning"],
        PEOPLE["cro"],
        "2027-12-08T10:21:00Z",
        "2027-12-29T15:18:44Z",
    ),
]

EXPORT_STAMPS = {
    FILES["suites"]: dt.datetime(2027, 12, 22, 14, 11, 37, tzinfo=UTC),
    FILES["roster"]: dt.datetime(2027, 12, 14, 11, 28, 54, tzinfo=UTC),
    FILES["scheme"]: dt.datetime(2027, 12, 30, 13, 47, 19, tzinfo=UTC),
    FILES["leases"]: dt.datetime(2027, 12, 27, 10, 5, 42, tzinfo=UTC),
    FILES["rebates"]: dt.datetime(2027, 12, 28, 16, 33, 8, tzinfo=UTC),
    FILES["cnp"]: dt.datetime(2027, 12, 31, 18, 12, 29, tzinfo=UTC),
    FILES["wire_alerts"]: dt.datetime(2027, 12, 31, 18, 24, 51, tzinfo=UTC),
    FILES["recall_log"]: dt.datetime(2027, 12, 31, 18, 39, 14, tzinfo=UTC),
    FILES["bustout"]: dt.datetime(2027, 12, 31, 19, 3, 46, tzinfo=UTC),
    FILES["lifecycle"]: dt.datetime(2027, 12, 31, 19, 17, 22, tzinfo=UTC),
}

# Golden file timestamps: strictly after as_of = 2027-12-31, distinct from each other
GOLDEN_XLSX_STAMPS = ("2028-01-04T09:30:00Z", "2028-01-07T16:42:18Z")
GOLDEN_CSV_STAMP = dt.datetime(2028, 1, 7, 16, 58, 9, tzinfo=UTC)

# Stream 1 vertical metadata
VERTICAL_DISPLAY = {
    "digital_goods_prime": "Digital Goods (Prime Tier)",
    "digital_goods_growth": "Digital Goods (Growth Tier)",
    "travel_ticketing_prime": "Travel & Ticketing (Prime Tier)",
    "travel_ticketing_growth": "Travel & Ticketing (Growth Tier)",
    "xborder_electronics_prime": "Cross-Border Electronics (Prime Tier)",
    "xborder_electronics_growth": "Cross-Border Electronics (Growth Tier)",
    "luxury_retail_prime": "Luxury Retail (Prime Tier)",
    "luxury_retail_growth": "Luxury Retail (Growth Tier)",
    "subscriptions_saas_prime": "Subscriptions & SaaS (Prime Tier)",
    "subscriptions_saas_growth": "Subscriptions & SaaS (Growth Tier)",
    "marketplace_sellers_prime": "Marketplace Sellers (Prime Tier)",
    "marketplace_sellers_growth": "Marketplace Sellers (Growth Tier)",
}

# Stream 2 corridor metadata
CORRIDOR_META = {
    "api_crypto_bridge": {
        "display": "API Digital-Asset Bridge",
        "rail": "SEPA Instant / SIC API",
        "typical_ticket_chf": 32000,
        "notes": "Automated treasury and digital-asset liquidity payouts operating 24/7.",
    },
    "crossborder_trade": {
        "display": "Cross-Border Commercial Trade",
        "rail": "SEPA Instant",
        "typical_ticket_chf": 34500,
        "notes": "Cross-border EUR/CHF supplier settlements across DACH and EU counterparts.",
    },
    "domestic_treasury": {
        "display": "Domestic Corporate Treasury",
        "rail": "SIC Instant",
        "typical_ticket_chf": 24000,
        "notes": "Swiss interbank corporate working-capital transfers concentrated in business hours.",
    },
    "sme_supplier_fast": {
        "display": "SME Fast Supplier Disbursements",
        "rail": "SIC Instant",
        "typical_ticket_chf": 23000,
        "notes": "Same-day Swiss SME vendor invoice settlements cleared via domestic instant rails.",
    },
}

MODULE_DISPLAY = {
    "M0": "Off-Hours API Velocity Rule",
    "M1": "Cross-Border Corridor Anomaly Rule",
    "M2": "Business-Hours Behavioral Graph Rule",
    "M3": "Domestic Treasury Counterparty Rule",
    "M4": "SME Invoice Beneficiary Rule",
    "M5": "Overnight Counterparty Fan-Out Rule",
}

# Stream 3 segment metadata and 40 Swiss cantonal commercial sub-portfolios (no hyphenated regional codes!)
SEGMENT_DISPLAY = {
    "digital_marketplace": "Digital Marketplaces",
    "crossborder_ecom": "Cross-Border E-Commerce",
    "hospitality_booking": "Hospitality & Booking",
    "domestic_retail": "Domestic Swiss Retail",
}

CANTONS = [
    "Zurich",
    "Basel",
    "Bern",
    "Geneva",
    "Vaud",
    "Lucerne",
    "StGallen",
    "Zug",
    "Ticino",
    "Aargau",
]

SUB_PORTFOLIOS = []
for _s_idx, _seg in enumerate(C.PORT_SEGMENTS):
    _prefix = ["dm", "xb", "hb", "dr"][_s_idx]
    for _c_idx, _canton in enumerate(CANTONS):
        SUB_PORTFOLIOS.append({
            "p_idx": _s_idx * 10 + _c_idx,
            "sub_portfolio_id": f"pf_{_prefix}_{_canton.lower()}",
            "segment": _seg,
            "canton": _canton,
        })

SUITE_NOTES = {
    "Suite A": "Broad flat 3DS2 friction lift on high-volume tiers paired with full off-hours wire triggers and mature-retail bust-out screening.",
    "Suite B": "Wide 3DS2 challenge increment on legacy verticals, maximum off-hours instant-wire capture, and intensive domestic retail onboarding checks.",
    "Suite C": "Selective digital-goods 3DS2 lift paired with daytime wire behavioral rules and balanced emerging-segment bust-out coverage.",
    "Suite D": "Broad surgical 3DS2 adjustment across five acquiring tiers, full off-hours wire alerting, and emerging-segment bust-out controls.",
    "Suite E": "Surgical 3DS2 tier tuning and daytime instant-wire rules paired with mature hospitality and retail bust-out controls.",
    "Suite F": "Targeted 3DS2 adjustments across six acquiring tiers, daytime instant-wire rules, and emerging-segment bust-out controls.",
    "Suite G": "Aggressive 3DS2 lifts across eight acquiring tiers, domestic-only instant-wire triggers, and emerging-only bust-out screening.",
    "Suite H": "Mid-band 3DS2 threshold lift paired with high off-hours wire triggers and mature-segment bust-out screening.",
    "Suite I": "Blended 3DS2 adjustments across legacy and growth tiers paired with heavy off-hours wire alerting and mature-segment bust-out controls.",
    "Suite J": "Targeted 3DS2 tuning across five tiers, daytime-weighted instant-wire rules, and full digital-marketplace and cross-border bust-out controls.",
}

DOW_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def month_end_date(t_idx):
    """Map month index t_idx in 0..35 -> dt.date for last day of calendar month in 2025-01..2027-12."""
    year = 2025 + (t_idx // 12)
    month = 1 + (t_idx % 12)
    last_day = calendar.monthrange(year, month)[1]
    return dt.date(year, month, last_day)


def month_start_end_ts(t_idx):
    """Return (start_dt, end_dt) inclusive for calendar month t_idx in 0..35."""
    year = 2025 + (t_idx // 12)
    month = 1 + (t_idx % 12)
    last_day = calendar.monthrange(year, month)[1]
    return dt.datetime(year, month, 1, 0, 0, 0), dt.datetime(year, month, last_day, 23, 59, 59)


def map_core_wire_minutes_to_calendar(t_min_arr):
    """Exact weekday-preserving bijection from core.py day index 0..1094 (dow = d % 7) to calendar
    2025-01-01..2027-12-31 (2025-01-01 is Wednesday, weekday=2):
      - d in 2..1094 -> new_d = d - 2 (exact same day-of-week Mon=Mon..Sun=Sun)
      - d = 0 (Mon, weekday) -> new_d = 1093 (2027-12-30, Thu, weekday)
      - d = 1 (Tue, weekday) -> new_d = 1094 (2027-12-31, Fri, weekday)
    Preserves every weekday/weekend shift boundary and matches core.py FIFO delays to < 1e-9 min.
    """
    d = (t_min_arr // 1440.0).astype(int)
    rem = t_min_arr - d * 1440.0
    new_d = np.where(d >= 2, d - 2, 1093 + d)
    return new_d * 1440.0 + rem


def slot_next_on_duty_cal(t_min, slot):
    """Earliest minute >= t_min (from 2025-01-01 00:00:00 CET) when analyst slot k is on duty.
    Slots 0..3 work 24/7; slots 4..7 work Monday-Friday 08:00-18:00 CET.
    2025-01-01 is Wednesday (dow = 2).
    """
    if slot <= 3:
        return t_min
    day = int(t_min // 1440.0)
    dow = (day + 2) % 7
    hod = (t_min - day * 1440.0) / 60.0
    if dow < 5:
        if 8.0 <= hod < 18.0:
            return t_min
        if hod < 8.0:
            return day * 1440.0 + 480.0
        nday = day + 1
        while ((nday + 2) % 7) >= 5:
            nday += 1
        return nday * 1440.0 + 480.0
    nday = day + (7 - dow)
    return nday * 1440.0 + 480.0


def replay_fifo_cal(ts_arr, svc_arr):
    """8-slot shift-rostered strict FIFO discrete-event replay on real 2025-2027 CET minutes."""
    n = ts_arr.size
    delays = np.empty(n, dtype=float)
    waits = np.empty(n, dtype=float)
    free_at = [0.0] * 8
    for i in range(n):
        t_arr = float(ts_arr[i])
        best_start = 1e18
        best_k = 0
        for k in range(8):
            cand_t = t_arr if t_arr >= free_at[k] else free_at[k]
            st = slot_next_on_duty_cal(cand_t, k)
            if st < best_start:
                best_start = st
                best_k = k
        fin = best_start + float(svc_arr[i])
        free_at[best_k] = fin
        waits[i] = best_start - t_arr
        delays[i] = fin - t_arr
    return delays, waits


def minutes_to_dt(t_min):
    """Convert minutes since 2025-01-01 00:00:00 CET to exact integer-second datetime."""
    sec = int(round(float(t_min) * 60.0))
    return dt.datetime(2025, 1, 1, 0, 0, 0) + dt.timedelta(seconds=sec)


def dt_to_minutes(ts_dt):
    """Convert naive CET datetime back to minutes since 2025-01-01 00:00:00."""
    return (ts_dt - dt.datetime(2025, 1, 1, 0, 0, 0)).total_seconds() / 60.0


def build_world(seed=C.PRIMARY_SEED):
    """Invoke core.py's exact three stream simulators in exact order and construct the
    exact calendar-aligned, integer-second and integer-lifecycle representations ready for pack.py.
    """
    rng = np.random.default_rng(seed)
    d1 = C.simulate_stream1(rng)
    d2 = C.simulate_stream2(rng)
    d3 = C.simulate_stream3(rng)

    # Stream 2 calendar alignment + integer-second service times for exact timestamp serialization
    ts_cal_raw = map_core_wire_minutes_to_calendar(d2["ts"])
    ts_cal = np.round(ts_cal_raw * 60.0) / 60.0
    ord_all = np.argsort(ts_cal, kind="mergesort")

    svc_sec = np.maximum(1.0, np.round(d2["svc_true"] * 60.0)) / 60.0
    rec_ratio_orig = np.zeros(len(d2["ts"]), dtype=float)
    rec_ratio_orig[d2["base_mask"]] = np.where(
        d2["base_frd"] == 1,
        d2["base_rec_chf"] / d2["base_amt"],
        0.0,
    )

    s2_cal = {
        "ts": ts_cal[ord_all],
        "cor": d2["cor"][ord_all],
        "mod": d2["mod"][ord_all],
        "amt": d2["amt"][ord_all],
        "frd": d2["frd"][ord_all],
        "sc": np.round(d2["sc"][ord_all], 6),
        "svc_sec": svc_sec[ord_all],
        "base_mask": d2["base_mask"][ord_all],
        "rec_ratio": rec_ratio_orig[ord_all],
    }
    bm = s2_cal["base_mask"]
    b_del, b_wait = replay_fifo_cal(s2_cal["ts"][bm], s2_cal["svc_sec"][bm])
    b_amt = s2_cal["amt"][bm]
    b_frd = s2_cal["frd"][bm]
    b_rec_chf = np.round(np.where(b_frd == 1, b_amt * s2_cal["rec_ratio"][bm], 0.0), 2)
    s2_cal["base_ts"] = s2_cal["ts"][bm]
    s2_cal["base_cor"] = s2_cal["cor"][bm]
    s2_cal["base_frd"] = b_frd
    s2_cal["base_amt"] = b_amt
    s2_cal["base_svc"] = s2_cal["svc_sec"][bm]
    s2_cal["base_waits"] = b_wait
    s2_cal["base_delays"] = b_del
    s2_cal["base_rec_chf"] = b_rec_chf

    # Stream 3 exact integer initial stock S0 so lifecycle CSV reconciles 100.0% onto monthly panel
    cur_s_orig = d3["stock"][:, 0] - 0.5 * (d3["opens"][:, 0] - d3["closes"][:, 0])
    s0_int = np.round(cur_s_orig).astype(int)
    n_p, n_t = d3["opens"].shape
    stock_int = np.zeros((n_p, n_t), dtype=float)
    cur = s0_int.astype(float).copy()
    for t in range(n_t):
        o_t = d3["opens"][:, t]
        c_t = d3["closes"][:, t]
        assert np.all(cur >= c_t), f"sub-portfolio active stock underflow at month {t}"
        stock_int[:, t] = cur + 0.5 * (o_t - c_t)
        cur = cur + o_t - c_t

    seg = d3["seg_of_p"]
    ann_stock = np.array([stock_int[seg == s].sum() / 3.0 for s in range(4)])
    ann_open = np.array([d3["opens"][seg == s].sum() / 3.0 for s in range(4)])
    ann_close = np.array([d3["closes"][seg == s].sum() / 3.0 for s in range(4)])
    vol_chf_m = np.round(d3["vol_chf_m"], 4)
    ann_vol = np.array([vol_chf_m[seg == s].sum() / 3.0 for s in range(4)])

    s3_exact = {
        "seg_of_p": seg,
        "s0_int": s0_int,
        "stock": stock_int,
        "opens": d3["opens"].astype(int),
        "closes": d3["closes"].astype(int),
        "vol_chf_m": vol_chf_m,
        "loss_chf": np.round(d3["loss_k"] * 1000.0, 2),
        "stock_2028": np.round(ann_stock * C.S3_STOCK_MULT_2028, 1),
        "open_2028": np.round(ann_open * C.S3_OPEN_MULT_2028, 0),
        "close_2028": np.round(ann_close * C.S3_CLOSE_MULT_2028, 0),
        "vol_2028_chf_m": np.round(ann_vol * C.S3_STOCK_MULT_2028, 2),
    }

    return {"d1": d1, "d2": d2, "d3": d3, "s2_cal": s2_cal, "s3_exact": s3_exact}


def build_metadata():
    """Return metadata.json dict (outside target/): provenance, as_of, distractors, never method or figures."""
    base_src = (
        "Simulated operational export for Limmat Merchant Clearing AG "
        "(generator/core.py, generator/world.py, generator/pack.py, generator/docs.py; "
        "no external or public records)."
    )
    return {
        "task": "task38",
        "as_of": AS_OF,
        "organisation": f"{ORG} (fictional licensed Swiss commercial merchant acquirer and instant-payment clearing processor in Zurich and Basel)",
        "decision": "which 2028 fraud-control suite prevents the largest total projected illicit losses across the merchant-acquiring and instant-payment book",
        "deliverables": [
            "a CSV ranking every candidate suite with its 2028 prevented-loss breakdown",
            "a supporting workbook opening on the recommended suite",
        ],
        "stated_inputs": [
            "December 2027",
            "2028",
            "CHF 8.5 million",
        ],
        "field_terms": [
            "3DS2",
            "card-not-present",
            "SIC",
            "SEPA Instant",
            "merchant acquiring",
            "bust-out",
            "chargeback",
            "interchange",
            "recall",
            "shift roster",
        ],
        "distractor_files": list(DISTRACTORS),
        "files": {
            FILES["mandate"]: {
                "covers": "Board Risk Committee Mandate LMC-BRM-2028-03 establishing 2028 suite evaluation scope and ranking rules",
                "pulled": "2027-12-20",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["suites"]: {
                "covers": "Filed 2028 candidate fraud-control suite parameter catalogue (Suite A through Suite J) and December 2027 baselines",
                "pulled": "2027-12-22",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["cnp"]: {
                "covers": "Card-not-present acquiring volume, 3DS2 friction rates, and fraud loss records by account, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["scheme"]: {
                "covers": "Quarterly Swiss payment-scheme acquiring telemetry and 2028 scheme outlook by commercial vertical-tier",
                "pulled": "2027-12-30",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["wire_alerts"]: {
                "covers": "Timestamped instant-wire anomaly events across SIC and SEPA Instant clearing corridors, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["recall_log"]: {
                "covers": "Fraud Operations Desk historical instant-wire manual review and settlement log, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["roster"]: {
                "covers": "Fraud Operations Desk 2028 shift staffing schedule by day of week and CET hour",
                "pulled": "2027-12-14",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["bustout"]: {
                "covers": "Commercial sub-portfolio account counts, cleared volume, and fraud loss ledger across 40 books, 2025 to 2027",
                "pulled": "2027-12-31",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["lifecycle"]: {
                "covers": "Commercial account onboarding and offboarding registry timestamps across 40 sub-portfolios through December 2027",
                "pulled": "2027-12-31",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["outlook"]: {
                "covers": "Commercial Planning 2028 volume, scheme reference, merchant-book expansion, and instant-wire corridor outlook workbook",
                "pulled": "2027-12-29",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["leases"]: {
                "covers": "Corporate real-estate Zurich and Basel headquarters floor lease and utility payments, 2027",
                "pulled": "2027-12-27",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
            FILES["rebates"]: {
                "covers": "Quarterly card-scheme commercial volume interchange rebate tier accruals, 2027",
                "pulled": "2027-12-28",
                "license": "proprietary, fictional organisation",
                "source": base_src,
            },
        },
    }
