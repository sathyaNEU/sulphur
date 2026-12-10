#!/usr/bin/env python3
"""task38/generator/world.py: Institutional constants, Danish regional clearing hub metadata,
file names, distinct container timestamps, and calendar schedules for Kattegat PayRail A/S.
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Kattegat PayRail A/S"
SHORT_ORG = "KPR"
REGULATOR = "Finanstilsynet"
STANDARD_ID = "KPR-AML-2027"
AS_OF = "2027-01-09"
BOOKS_CLOSE = "2026-12-31"
UTC = dt.timezone.utc

HUBS = list(core.HUBS)  # ["AAL-NRD", "AAR-OST", "CPH-MTR", "ESB-VST", "KOL-SYD", "ODE-FYN", "ROS-SJL"]
SEED = core.SEED        # 3801

HUB_META = {
    "AAL-NRD": {
        "name": "Aalborg North Jutland Hub",
        "city": "Aalborg",
        "region": "Nordjylland",
        "legacy": "DK-NJL-01",
        "bic": "KPRADKKKAAL",
        "closed_pre2024": 318,
    },
    "AAR-OST": {
        "name": "Aarhus East Jutland Hub",
        "city": "Aarhus",
        "region": "Midtjylland",
        "legacy": "DK-MJL-02",
        "bic": "KPRADKKKAAR",
        "closed_pre2024": 487,
    },
    "CPH-MTR": {
        "name": "Copenhagen Metro Clearing Hub",
        "city": "Copenhagen",
        "region": "Hovedstaden",
        "legacy": "DK-HVS-03",
        "bic": "KPRADKKKCPH",
        "closed_pre2024": 629,
    },
    "ESB-VST": {
        "name": "Esbjerg West Jutland Hub",
        "city": "Esbjerg",
        "region": "Syddanmark-Vest",
        "legacy": "DK-VJL-04",
        "bic": "KPRADKKKESB",
        "closed_pre2024": 274,
    },
    "KOL-SYD": {
        "name": "Kolding South Jutland Hub",
        "city": "Kolding",
        "region": "Syddanmark-Syd",
        "legacy": "DK-SJL-05",
        "bic": "KPRADKKKKOL",
        "closed_pre2024": 391,
    },
    "ODE-FYN": {
        "name": "Odense Funen Clearing Hub",
        "city": "Odense",
        "region": "Fyn",
        "legacy": "DK-FYN-06",
        "bic": "KPRADKKKODE",
        "closed_pre2024": 445,
    },
    "ROS-SJL": {
        "name": "Roskilde Zealand Clearing Hub",
        "city": "Roskilde",
        "region": "Sjaelland",
        "legacy": "DK-SJL-07",
        "bic": "KPRADKKKROS",
        "closed_pre2024": 518,
    },
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in HUB_META.items()}

# Personas drawn via guard.py names --geo Denmark --seed 3801
PEOPLE = {
    "mlro": "Klaus Bruun",
    "head_compliance": "Benthe Carlsen",
    "lead_surveillance": "Tonny Jepsen",
    "clearing_ops": "Nicolaj Andreasen",
    "disputes_lead": "Benjamin Krogh",
    "kyc_lead": "Clara Lassen",
}

FILES = {
    "standard_pdf": "KPR_AML_2027_supervisory_standard.pdf",
    "plan_xlsx": "clearing_hub_crosswalk_and_2027_plan.xlsx",
    "tm_alerts": "tm_structuring_alerts_2024_2026.csv",
    "fiu_rfis": "fiu_correspondent_inquiries_2024_2026.csv",
    "ops_cal": "clearing_ops_calendar_2024_2026.csv",
    "app_disputes": "app_dispute_cases_2023_2026.csv",
    "pkyc_reviews": "pkyc_wallet_reviews_2024_2026.csv",
    "pkyc_roster": "pkyc_monitored_wallet_roster_2024_2026.csv",
    "nb_bench": "nationalbank_payment_benchmarks_2023_2026.csv",
    "etl_script": "clearing_etl_ingest_pipeline.py",
    "s3_log": "s3_landing_audit_log_2026q4.csv",
    "drop_a1": "clearing_drop_a1_20261218.csv",
    "drop_b5": "clearing_drop_b5_20261218.csv",
    "drop_b7": "clearing_drop_b7_20261218.csv",
    "drop_b8": "clearing_drop_b8_20261218.csv",
    "dist_cards": "retail_card_issuance_fees_2025_2026.csv",
    "dist_atm": "branch_atm_cash_logistics_2026.csv",
}

GOLDEN_FILES = {
    "csv": "kattegat_aml_triage_2027.csv",
    "xlsx": "kattegat_aml_supervisory_2027.xlsx",
    "pptx": "kattegat_aml_briefing_2027.pptx",
}

# Distinct container timestamps (all pack files <= AS_OF 2027-01-09; all golden files > AS_OF)
PDF_STAMP = (
    FILES["standard_pdf"],
    PEOPLE["mlro"],
    dt.datetime(2026, 11, 12, 10, 18, 22, tzinfo=UTC),
    dt.datetime(2026, 11, 14, 15, 41, 9, tzinfo=UTC),
)

OFFICE_STAMPS = [
    (
        FILES["plan_xlsx"],
        PEOPLE["head_compliance"],
        PEOPLE["clearing_ops"],
        "2026-11-20T09:14:00Z",
        "2026-12-16T15:33:42Z",
    ),
]

GOLDEN_XLSX_STAMP = (
    GOLDEN_FILES["xlsx"],
    PEOPLE["mlro"],
    PEOPLE["lead_surveillance"],
    "2027-01-11T08:42:00Z",
    "2027-01-12T14:27:16Z",
)

GOLDEN_PPTX_STAMP = (
    GOLDEN_FILES["pptx"],
    PEOPLE["head_compliance"],
    PEOPLE["mlro"],
    "2027-01-12T15:10:00Z",
    "2027-01-13T11:54:08Z",
)

# Distinct export mtimes for every file under target/ (every file has its own second!)
EXPORTED = {
    FILES["standard_pdf"]: dt.datetime(2026, 11, 14, 15, 41, 9, tzinfo=UTC),
    FILES["etl_script"]:   dt.datetime(2026, 11, 24, 13, 22, 47, tzinfo=UTC),
    FILES["plan_xlsx"]:    dt.datetime(2026, 12, 16, 15, 33, 42, tzinfo=UTC),
    FILES["drop_a1"]:      dt.datetime(2026, 12, 18, 1, 55, 10, tzinfo=UTC),
    FILES["drop_b7"]:      dt.datetime(2026, 12, 18, 1, 58, 24, tzinfo=UTC),
    FILES["drop_b8"]:      dt.datetime(2026, 12, 18, 1, 59, 52, tzinfo=UTC),
    FILES["drop_b5"]:      dt.datetime(2026, 12, 18, 2, 1, 30, tzinfo=UTC),
    FILES["s3_log"]:       dt.datetime(2027, 1, 2, 6, 48, 15, tzinfo=UTC),
    FILES["dist_atm"]:     dt.datetime(2027, 1, 3, 9, 14, 33, tzinfo=UTC),
    FILES["dist_cards"]:   dt.datetime(2027, 1, 4, 8, 37, 51, tzinfo=UTC),
    FILES["nb_bench"]:     dt.datetime(2027, 1, 4, 14, 19, 6, tzinfo=UTC),
    FILES["ops_cal"]:      dt.datetime(2027, 1, 5, 7, 52, 28, tzinfo=UTC),
    FILES["pkyc_roster"]:  dt.datetime(2027, 1, 5, 16, 11, 44, tzinfo=UTC),
    FILES["app_disputes"]: dt.datetime(2027, 1, 6, 10, 29, 17, tzinfo=UTC),
    FILES["fiu_rfis"]:     dt.datetime(2027, 1, 7, 8, 43, 55, tzinfo=UTC),
    FILES["tm_alerts"]:    dt.datetime(2027, 1, 7, 14, 26, 39, tzinfo=UTC),
    FILES["pkyc_reviews"]: dt.datetime(2027, 1, 8, 11, 15, 12, tzinfo=UTC),
}

GOLDEN_EXPORTED = {
    GOLDEN_FILES["csv"]:  dt.datetime(2027, 1, 11, 16, 34, 21, tzinfo=UTC),
    GOLDEN_FILES["xlsx"]: dt.datetime(2027, 1, 12, 14, 27, 16, tzinfo=UTC),
    GOLDEN_FILES["pptx"]: dt.datetime(2027, 1, 13, 11, 54, 8, tzinfo=UTC),
}

# Historical calendar: 2024-01-01 .. 2026-12-31 (1,096 calendar days because 2024 is a leap year)
# 12 quarterly 15-day STATUTORY_CLOSE_FREEZE blocks = 180 freeze days, 916 normal days
HIST_START = dt.date(2024, 1, 1)
HIST_END = dt.date(2026, 12, 31)
HIST_N_DAYS = (HIST_END - HIST_START).days + 1  # 1096

FREEZE_BLOCKS_HIST = [
    (dt.date(yr, mo, 1), dt.date(yr, mo, 15))
    for yr in (2024, 2025, 2026)
    for mo in (3, 6, 9, 12)
]

# 2027 calendar: 6 bi-monthly 15-day STATUTORY_CLOSE_FREEZE blocks = 90 freeze days, 275 normal days
FREEZE_BLOCKS_2027 = [
    (dt.date(2027, mo, 1), dt.date(2027, mo, 15))
    for mo in (2, 4, 6, 8, 10, 12)
]

OPTIMIZATION_DAY = dt.date(2026, 12, 18)


def is_freeze_date(d):
    for a, b in FREEZE_BLOCKS_HIST:
        if a <= d <= b:
            return True
    return False


def build_hist_dates():
    """Return list of all 1,096 dates in 2024-2026 plus boolean freeze flags and mapping to core's 1,095 indices."""
    dates = [HIST_START + dt.timedelta(days=i) for i in range(HIST_N_DAYS)]
    fz = [is_freeze_date(d) for d in dates]
    assert sum(fz) == core.DAYS_HIST_FREEZE  # exact 180 freeze days
    # Map core's 915 normal indices and 180 freeze indices onto calendar dates (leap day 2024-02-29 is extra normal day)
    return dates, fz


# Benign IT/clearing operations events (zero capture impact)
BENIGN_OPS_EVENTS = [
    ("CERT_ROTATION", "TLS mTLS gateway certificate rotation"),
    ("DR_FAILOVER_DRILL", "Secondary data-center clearing failover exercise"),
    ("ISO20022_PATCH", "ISO 20022 pacs.008 schema validation maintenance"),
    ("SWIFT_KEY_ROLL", "Correspondent SWIFT RMA signing key renewal"),
]
