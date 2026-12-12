#!/usr/bin/env python3
"""task38/generator/world.py: Shared constants, file layout, personas, and distinct per-file
timestamps for CoralPay Instant Clearing Pty Ltd FY2027/28 NPP real-time AML monitoring rule
selection (Australia, AUD, Sydney and Melbourne).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
WRITERS_DIR = os.path.join(
    REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"
)

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "CoralPay Instant Clearing Pty Ltd"
ORG_SHORT = "CoralPay"
MINUTE_REF = "CP-RC-FY28-04"
AS_OF = "2027-06-30"
FY_LABEL = "FY2027/28"
FY_WINDOW_TEXT = "1 July 2027 to 30 June 2028"
HIST_WINDOW_TEXT = "1 July 2024 to 30 June 2027"
CURRENCY = "AUD"

# Exact 3-year historical archive span: 1 July 2024 00:00:00 UTC to 1 July 2027 00:00:00 UTC
# (3 x 365 = 1,095 days; neither 2024-02-29 nor 2028-02-29 sits inside the interval).
HIST_START_UTC = dt.datetime(2024, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
HIST_DAYS = 1095
HIST_SECONDS = HIST_DAYS * 86400
AEST_OFFSET = dt.timedelta(hours=10)

# Frozen core constants imported verbatim from generator/core.py
SEED = core.SEED
PACK_FMT_SEED = 3802107
CEILING_AUD_M = core.CEILING_AUD_M
RAILS = list(core.RAILS)
RULES = list(core.RULES)
FEEDS = list(core.FEEDS)
HIST_FEEDS = list(core.HIST_FEEDS)
T_S1 = core.T_S1
N_WALLETS_HIST = core.N_WALLETS_HIST
S1_RAIL_PARAMS = core.S1_RAIL_PARAMS
S1_CAP_REDUCTION = core.S1_CAP_REDUCTION
S2_FEED_NOISE = core.S2_FEED_NOISE
G_SCAM_FY28_AUD_M = core.G_SCAM_FY28_AUD_M
S2_RULE_POOLS = core.S2_RULE_POOLS
T_S3 = core.T_S3
N_CASCADES = core.N_CASCADES
WIN_MINUTES = core.WIN_MINUTES
S3_GROWTH_FY28 = core.S3_GROWTH_FY28
ALPHA_ORIG = core.ALPHA_ORIG
ALPHA_DOWN = core.ALPHA_DOWN
S3_RULE_BREAKERS = core.S3_RULE_BREAKERS

# Strictly the five planned personas on cards/task38.json (zero unplanned names anywhere)
PERSONAS = {
    "cro": ("Christina Estrada", "Chief Risk Officer"),
    "chair": ("Patrick Ayala", "Chair, Board Risk Committee"),
    "analytics": ("Natasha Henderson", "VP, Financial Crime Analytics"),
    "treasury": ("Lance Scott", "Head of Treasury and Financial Planning"),
    "ops": ("Kenneth Ford", "Head of NPP Clearing Operations"),
}

RAIL_LABELS = {
    "payid_p2p": "PayID P2P",
    "qr_merchant": "QR Merchant",
    "outbound_remit": "Outbound Remittance",
    "gig_payout": "Gig Payout",
}

FEED_LABELS = {
    "feed_partner_bank": "Partner Bank Fraud Exchange",
    "feed_legacy_ops": "Legacy Operations Disposition Queue",
    "feed_branch_escalations": "Branch and Support Escalation Log",
    "feed_crowd_report": "Customer App Crowd-Report Feed",
    "feed_forensic_desk": "Dedicated Forensic Investigation Desk",
}

RULE_META = {
    "Keep Current": {
        "disruption_rank": 1,
        "est_annual_alerts": 18400,
        "control_profile": "Baseline FY2026/27 caps, three legacy training feeds, QR Merchant breaker only",
    },
    "Rule A": {
        "disruption_rank": 2,
        "est_annual_alerts": 24800,
        "control_profile": "Tight PayID P2P and QR Merchant caps, high-volume crowd-report feed, PayID P2P and Gig Payout breakers",
    },
    "Rule B": {
        "disruption_rank": 3,
        "est_annual_alerts": 33500,
        "control_profile": "Tight Outbound Remittance and Gig Payout caps, Forensic Desk plus Partner Bank pool, Outbound Remittance and Gig Payout breakers",
    },
    "Rule C": {
        "disruption_rank": 4,
        "est_annual_alerts": 46200,
        "control_profile": "High-friction caps on all four rails, expanded Forensic Desk and Partner Bank pool, circuit breakers on all four rails",
    },
}

# Exact 12 pack files under task38/target/ (0/6 house-template tells)
FILES = {
    "minute_pdf": "coralpay_risk_committee_minute_fy28.pdf",
    "rule_json": "npp_rule_catalogue_fy28.json",
    "forecast_xlsx": "coralpay_npp_operating_forecast_fy28.xlsx",
    "registry_csv": "wallet_pkyc_registry_fy25_fy27.csv",
    "reviews_csv": "pkyc_wallet_reviews_fy25_fy27.csv",
    "concordance_csv": "dual_review_concordance_fy25_fy27.csv",
    "retraining_csv": "model_retraining_cycles_fy25_fy27.csv",
    "cascades_csv": "npp_cascade_events_fy25_fy27.csv",
    "telemetry_csv": "rail_minute_telemetry_fy25_fy27.csv",
    "gateway_csv": "npp_gateway_availability_log_fy25_fy27.csv",
    "office_csv": "sydney_office_occupancy_fy27.csv",
    "rebates_csv": "npp_settlement_fee_rebates_fy27.csv",
}

DISTRACTOR_FILES = [
    FILES["office_csv"],
    FILES["rebates_csv"],
]

# Exact 2 golden deliverables matching prompt.txt (csv + pptx, zero workbook)
GOLDEN_FILES = {
    "csv": "coralpay_npp_rule_selection_fy28.csv",
    "pptx": "coralpay_risk_committee_deck_fy28.pptx",
}


def _utc(y, mo, d, h, mi, s=0):
    return dt.datetime(y, mo, d, h, mi, s, tzinfo=dt.timezone.utc)


def iso_z(t):
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Distinct per-file timestamps (all pack files strictly <= 2027-06-30; all golden files after as-of)
TARGET_STAMPS = {
    FILES["minute_pdf"]: (_utc(2027, 6, 30, 4, 15, 0), _utc(2027, 6, 30, 5, 40, 0)),
    FILES["rule_json"]: (_utc(2027, 6, 28, 1, 10, 0), _utc(2027, 6, 28, 3, 22, 14)),
    FILES["forecast_xlsx"]: (_utc(2027, 6, 24, 2, 30, 0), _utc(2027, 6, 27, 6, 18, 0)),
    FILES["registry_csv"]: (_utc(2027, 6, 30, 0, 12, 0), _utc(2027, 6, 30, 0, 14, 28)),
    FILES["reviews_csv"]: (_utc(2027, 6, 30, 0, 18, 0), _utc(2027, 6, 30, 0, 23, 42)),
    FILES["concordance_csv"]: (_utc(2027, 6, 29, 23, 40, 0), _utc(2027, 6, 29, 23, 45, 16)),
    FILES["retraining_csv"]: (_utc(2027, 6, 29, 7, 12, 0), _utc(2027, 6, 29, 7, 19, 34)),
    FILES["cascades_csv"]: (_utc(2027, 6, 30, 1, 5, 0), _utc(2027, 6, 30, 1, 8, 52)),
    FILES["telemetry_csv"]: (_utc(2027, 6, 30, 1, 16, 0), _utc(2027, 6, 30, 1, 24, 18)),
    FILES["gateway_csv"]: (_utc(2027, 6, 30, 2, 2, 0), _utc(2027, 6, 30, 2, 6, 44)),
    FILES["office_csv"]: (_utc(2027, 6, 29, 8, 15, 0), _utc(2027, 6, 29, 8, 21, 10)),
    FILES["rebates_csv"]: (_utc(2027, 6, 28, 7, 45, 0), _utc(2027, 6, 28, 7, 53, 36)),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["csv"]: (_utc(2027, 7, 2, 2, 10, 0), _utc(2027, 7, 2, 2, 16, 24)),
    GOLDEN_FILES["pptx"]: (_utc(2027, 7, 2, 4, 25, 0), _utc(2027, 7, 3, 1, 48, 0)),
}
