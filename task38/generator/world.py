#!/usr/bin/env python3
"""task38/generator/world.py: Shared constants, file layout, personas, calendars, and distinct
per-file timestamps for CoralPay Instant Clearing Pty Ltd FY2027/28 NPP real-time AML monitoring
rule selection (Architecture v3, Australia, AUD, Sydney and Melbourne).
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
HIST_START_DATE = dt.date(2024, 7, 1)  # Monday, 1 July 2024
HIST_DAYS = 1095
HIST_SECONDS = HIST_DAYS * 86400

# 12 closed Australian financial quarters (FY25Q1 to FY27Q4), every date <= 2027-06-30
QUARTERS = [
    ("FY25Q1", dt.date(2024, 7, 1), dt.date(2024, 9, 30)),
    ("FY25Q2", dt.date(2024, 10, 1), dt.date(2024, 12, 31)),
    ("FY25Q3", dt.date(2025, 1, 1), dt.date(2025, 3, 31)),
    ("FY25Q4", dt.date(2025, 4, 1), dt.date(2025, 6, 30)),
    ("FY26Q1", dt.date(2025, 7, 1), dt.date(2025, 9, 30)),
    ("FY26Q2", dt.date(2025, 10, 1), dt.date(2025, 12, 31)),
    ("FY26Q3", dt.date(2026, 1, 1), dt.date(2026, 3, 31)),
    ("FY26Q4", dt.date(2026, 4, 1), dt.date(2026, 6, 30)),
    ("FY27Q1", dt.date(2026, 7, 1), dt.date(2026, 9, 30)),
    ("FY27Q2", dt.date(2026, 10, 1), dt.date(2026, 12, 31)),
    ("FY27Q3", dt.date(2027, 1, 1), dt.date(2027, 3, 31)),
    ("FY27Q4", dt.date(2027, 4, 1), dt.date(2027, 6, 30)),
]
QUARTER_IDS = [q[0] for q in QUARTERS]

# Frozen core constants imported verbatim from generator/core.py
SEED = core.SEED
BOOTSTRAP_SEED = core.BOOTSTRAP_SEED
PACK_FMT_SEED = 3803107
CEILING_AUD_M = core.CEILING_AUD_M
RAILS = list(core.RAILS)
RULES = list(core.RULES)

# Step 1 frozen constants
T_S1 = core.T_S1
N_WALLETS_HIST = core.N_WALLETS_HIST
S1_RAIL_PARAMS = core.S1_RAIL_PARAMS
S1_CAP_REDUCTION = core.S1_CAP_REDUCTION

# Step 2 frozen constants
W_S2 = core.W_S2
N_ENDPOINTS_RAIL = core.N_ENDPOINTS_RAIL
S2_TIERS = core.S2_TIERS
S2_RAIL_PARAMS = core.S2_RAIL_PARAMS
S2_API_SCREEN_REDUCTION = core.S2_API_SCREEN_REDUCTION

# Step 3 frozen constants
Q_S3 = core.Q_S3
T_S3 = core.T_S3
N_ACCOUNTS_RAIL = core.N_ACCOUNTS_RAIL
S3_RAIL_PARAMS = core.S3_RAIL_PARAMS
S3_RULE_CONTROLS = core.S3_RULE_CONTROLS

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

RULE_META = {
    "Keep Current": {
        "disruption_rank": 1,
        "est_annual_alerts": 18400,
        "control_profile": (
            "Baseline FY2026/27 wallet velocity caps, retail-focused endpoint API screening, "
            "and legacy third-party ATO disputed-transfer controls."
        ),
    },
    "Rule A": {
        "disruption_rank": 2,
        "est_annual_alerts": 24800,
        "control_profile": (
            "Tighter PayID P2P and QR Merchant wallet velocity caps, retail-weighted endpoint API "
            "screening, and moderate APP scam controls across all four rails."
        ),
    },
    "Rule B": {
        "disruption_rank": 3,
        "est_annual_alerts": 33500,
        "control_profile": (
            "Tighter Outbound Remittance and Gig Payout wallet velocity caps, elevated cross-border "
            "endpoint API screening, and rail-tailored APP scam controls on retail rails paired with "
            "strong ATO controls on cross-border rails."
        ),
    },
    "Rule C": {
        "disruption_rank": 4,
        "est_annual_alerts": 46200,
        "control_profile": (
            "High-friction wallet velocity caps, broad endpoint API screening, and maximum ATO and "
            "APP scam controls across all four rails."
        ),
    },
}

# Exact 12 pack files under task38/target/ (Architecture v3, 0/6 house-template tells)
FILES = {
    "minute_pdf": "coralpay_risk_committee_minute_fy28.pdf",
    "rule_json": "npp_rule_catalogue_fy28.json",
    "forecast_xlsx": "coralpay_npp_operating_forecast_fy28.xlsx",
    "registry_csv": "wallet_pkyc_registry_fy25_fy27.csv",
    "reviews_csv": "pkyc_wallet_reviews_fy25_fy27.csv",
    "ep_audits_csv": "endpoint_security_audits_fy25_fy27.csv",
    "ep_claims_csv": "endpoint_weekly_claims_fy25_fy27.csv",
    "disputes_csv": "npp_disputed_transfers_fy25_fy27.csv",
    "auth_posture_csv": "account_auth_posture_fy25_fy27.csv",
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
    FILES["minute_pdf"]: (_utc(2027, 6, 30, 4, 15, 0), _utc(2027, 6, 30, 5, 42, 0)),
    FILES["rule_json"]: (_utc(2027, 6, 28, 1, 12, 0), _utc(2027, 6, 28, 3, 24, 18)),
    FILES["forecast_xlsx"]: (_utc(2027, 6, 24, 2, 30, 0), _utc(2027, 6, 27, 6, 18, 0)),
    FILES["registry_csv"]: (_utc(2027, 6, 30, 0, 10, 0), _utc(2027, 6, 30, 0, 14, 22)),
    FILES["reviews_csv"]: (_utc(2027, 6, 30, 0, 19, 0), _utc(2027, 6, 30, 0, 25, 44)),
    FILES["ep_audits_csv"]: (_utc(2027, 6, 29, 23, 32, 0), _utc(2027, 6, 29, 23, 38, 16)),
    FILES["ep_claims_csv"]: (_utc(2027, 6, 29, 23, 46, 0), _utc(2027, 6, 29, 23, 52, 38)),
    FILES["disputes_csv"]: (_utc(2027, 6, 30, 1, 6, 0), _utc(2027, 6, 30, 1, 11, 50)),
    FILES["auth_posture_csv"]: (_utc(2027, 6, 30, 1, 18, 0), _utc(2027, 6, 30, 1, 26, 14)),
    FILES["gateway_csv"]: (_utc(2027, 6, 30, 2, 4, 0), _utc(2027, 6, 30, 2, 9, 48)),
    FILES["office_csv"]: (_utc(2027, 6, 29, 8, 15, 0), _utc(2027, 6, 29, 8, 21, 12)),
    FILES["rebates_csv"]: (_utc(2027, 6, 28, 7, 45, 0), _utc(2027, 6, 28, 7, 53, 34)),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["csv"]: (_utc(2027, 7, 2, 2, 12, 0), _utc(2027, 7, 2, 2, 18, 26)),
    GOLDEN_FILES["pptx"]: (_utc(2027, 7, 2, 4, 28, 0), _utc(2027, 7, 3, 1, 52, 0)),
}
