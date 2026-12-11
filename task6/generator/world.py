#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 14): Institutional constants, New Zealand regional
industrial sensor network metadata, file names, distinct container timestamps, and frozen
core.py references for Tasman Precision Instruments Ltd. (TPI).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Tasman Precision Instruments Ltd."
SHORT_ORG = "TPI"
STANDARD_ID = "TPI-RM-2027"
AS_OF = "2027-01-15"
UTC = dt.timezone.utc

SEED = core.SEED  # 61401

# Core canonical order (matches core.py) and neutral station-ID display order (01..07, non-alphabetical,
# non-answer-ordered: Top-3 sit at indices 0, 1, 3; runner-up at 6; deferred at 2, 4, 5).
NETWORKS_CORE = list(core.NETWORKS)
NETWORKS = ["AKL-01", "WLG-02", "CHC-03", "HLZ-04", "TRG-05", "DUD-06", "NPE-07"]

W1 = float(core.W1)  # 1.00 NZD k per 1/1,000 point of R1 per 100 active rigs
W2 = float(core.W2)  # 0.70 NZD k per 1/1,000 point of R2 per 100 active rigs
W3 = float(core.W3)  # 0.65 NZD k per 1/1,000 point of R3 per 100 active rigs
SCREEN_NZD_K = float(core.SCREEN_NZD_K)  # 340.0

S1_TAU_NZD_K = float(core.S1_TAU)       # 100.0 NZD k
S2_TOL_MV = float(core.S2_TOL_MV)       # +/- 4.0 mV
S2_OP_DAYS_PER_YR = 250                 # 250 active industrial operating days/yr (750 across 2024-2026)

# Exact affine scaling for Step 3 baseline risk index (zero clipping -> exact linear invariance with core.py)
RISK_IDX_BASE = 50.0
RISK_IDX_SCALE = 12.0

# Exact Step 1 bracket labels and randomized form protocol codes
S1_BRACKET_LABELS = (
    "UNDER_25K",
    "25K_TO_45K",
    "45K_TO_70K",
    "70K_TO_100K",
    "100K_TO_145K",
    "145K_AND_OVER",
)
S1_FORM_CODES = ("FORM_A20", "FORM_B52", "FORM_C155")
S1_ARM_VALUES = tuple(float(v) for v in core.S1_ARMS)  # (20.0, 52.0, 155.0)

# Exact Step 3 outreach tier labels and channels
S3_TIER_LABELS = ("TIER_1", "TIER_2", "TIER_3", "TIER_4")
S3_TIER_CHANNELS = ("EMAIL_ONLY", "EMAIL_SMS", "PHONE_CALLBACK", "ONSITE_REMINDER")

# Neutral station-ID order metadata (CHC-03 is the largest network by active rigs yet defers)
NETWORK_META = {
    "AKL-01": {
        "name": "Auckland",
        "legacy": "NZ-NI-A1",
        "island": "North Island",
        "corridor": "Upper North Industrial",
        "depot": "Penrose Metrology Centre",
        "active_rigs": 198,
        "draft_c_2027": 56,
        "base_temp_c": 16.4,
        "temp_amp_c": 4.9,
        "tariff_base_nzd_mwh": 178.4,
        "freight_lane": "Auckland Local / Northland Linehaul",
        "date_fmt": "iso",
    },
    "WLG-02": {
        "name": "Wellington",
        "legacy": "NZ-NI-W2",
        "island": "North Island",
        "corridor": "Lower North Basin",
        "depot": "Seaview Calibration Hub",
        "active_rigs": 164,
        "draft_c_2027": 52,
        "base_temp_c": 13.8,
        "temp_amp_c": 4.2,
        "tariff_base_nzd_mwh": 171.2,
        "freight_lane": "Lower North / Cook Strait Terminal",
        "date_fmt": "iso",
    },
    "CHC-03": {
        "name": "Christchurch",
        "legacy": "NZ-SI-C3",
        "island": "South Island",
        "corridor": "Canterbury Plains",
        "depot": "Hornby Precision Depot",
        "active_rigs": 214,
        "draft_c_2027": 66,
        "base_temp_c": 12.6,
        "temp_amp_c": 5.8,
        "tariff_base_nzd_mwh": 159.8,
        "freight_lane": "Cook Strait Ferry -> Canterbury",
        "date_fmt": "dmy",
    },
    "HLZ-04": {
        "name": "Hamilton",
        "legacy": "NZ-NI-H4",
        "island": "North Island",
        "corridor": "Waikato Processing Belt",
        "depot": "Te Rapa Service Station",
        "active_rigs": 146,
        "draft_c_2027": 64,
        "base_temp_c": 14.5,
        "temp_amp_c": 5.4,
        "tariff_base_nzd_mwh": 173.6,
        "freight_lane": "Waikato Express Corridor",
        "date_fmt": "iso",
    },
    "TRG-05": {
        "name": "Tauranga",
        "legacy": "NZ-NI-T5",
        "island": "North Island",
        "corridor": "Bay of Plenty Port",
        "depot": "Mount Maunganui Workshop",
        "active_rigs": 132,
        "draft_c_2027": 48,
        "base_temp_c": 15.6,
        "temp_amp_c": 4.8,
        "tariff_base_nzd_mwh": 175.1,
        "freight_lane": "Bay of Plenty Port Shuttle",
        "date_fmt": "iso",
    },
    "DUD-06": {
        "name": "Dunedin",
        "legacy": "NZ-SI-D6",
        "island": "South Island",
        "corridor": "Otago Southland",
        "depot": "Kaikorai Valley Lab",
        "active_rigs": 118,
        "draft_c_2027": 60,
        "base_temp_c": 11.4,
        "temp_amp_c": 4.6,
        "tariff_base_nzd_mwh": 154.3,
        "freight_lane": "Cook Strait Ferry -> Southern Linehaul",
        "date_fmt": "dmy",
    },
    "NPE-07": {
        "name": "Napier",
        "legacy": "NZ-NI-N7",
        "island": "North Island",
        "corridor": "Hawke's Bay Basin",
        "depot": "Onekawa Instrumentation Depot",
        "active_rigs": 128,
        "draft_c_2027": 54,
        "base_temp_c": 14.9,
        "temp_amp_c": 5.3,
        "tariff_base_nzd_mwh": 176.9,
        "freight_lane": "East Coast Arterial Freight",
        "date_fmt": "iso",
    },
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in NETWORK_META.items()}

# Strictly drawn from guard.py names --geo "New Zealand" --seed 61401
PEOPLE = {
    "ops_dir": "Vincent Gardiner",
    "sev_lead": "Bernard Beattie",
    "cal_lead": "Shane Hanson",
    "comm_lead": "Andrea Stokes",
    "plan_lead": "Sarah Robson",
    "gov_lead": "Lisa Franklin",
    "fin_lead": "Abby Gore",
}

FILES = {
    "basis_pdf": "TPI_RM_2027_Reliability_Measurement_Basis.pdf",
    "minutes_docx": "board_reliability_review_minutes_dec2026.docx",
    "crosswalk": "network_code_crosswalk.csv",
    "plan_xlsx": "network_calibration_plan_2027.xlsx",
    "brackets_csv": "field_severity_brackets_2024_2026.csv",
    "dispatch_csv": "field_assessment_dispatch_2024_2026.csv",
    "telemetry_csv": "daily_rig_telemetry_2024_2026.csv",
    "resets_csv": "calibration_reset_log_2024_2026.csv",
    "verif_csv": "commissioning_verification_2024_2026.csv",
    "outreach_csv": "outreach_contact_attempts_2024_2026.csv",
    "dist_power": "nz_industrial_power_tariffs_2024_2026.csv",
    "dist_fleet": "depot_fleet_fuel_and_lease_ledger_2024_2026.xlsx",
    "dist_freight": "spare_sensor_freight_log_2024_2026.csv",
}

GOLDEN_FILES = {
    "csv": "tasman_2027_network_triage.csv",
    "xlsx": "tasman_2027_quality_loss_model.xlsx",
    "pptx": "tasman_2027_board_briefing.pptx",
}

# Strictly distinct per-file timestamps (every pack file <= 2027-01-14 < AS_OF 2027-01-15)
PDF_STAMP = (
    FILES["basis_pdf"],
    PEOPLE["ops_dir"],
    dt.datetime(2026, 12, 16, 2, 18, 0, tzinfo=UTC),
    dt.datetime(2026, 12, 16, 3, 41, 12, tzinfo=UTC),
)

DOCX_STAMP = (
    FILES["minutes_docx"],
    PEOPLE["gov_lead"],
    PEOPLE["ops_dir"],
    "2026-12-14T22:35:00Z",
    "2026-12-15T04:12:00Z",
)

XLSX_STAMPS = {
    FILES["plan_xlsx"]: (
        PEOPLE["plan_lead"],
        PEOPLE["ops_dir"],
        "2026-12-10T21:14:27Z",
        "2026-12-14T03:49:18Z",
    ),
    FILES["dist_fleet"]: (
        PEOPLE["fin_lead"],
        PEOPLE["fin_lead"],
        "2027-01-03T21:08:33Z",
        "2027-01-04T02:27:49Z",
    ),
}

FILE_MTIMES = {
    FILES["crosswalk"]: dt.datetime(2026, 10, 22, 1, 14, 29, tzinfo=UTC),
    FILES["plan_xlsx"]: dt.datetime(2026, 12, 14, 3, 49, 18, tzinfo=UTC),
    FILES["minutes_docx"]: dt.datetime(2026, 12, 15, 4, 12, 0, tzinfo=UTC),
    FILES["basis_pdf"]: dt.datetime(2026, 12, 16, 3, 41, 12, tzinfo=UTC),
    FILES["dist_fleet"]: dt.datetime(2027, 1, 4, 2, 27, 49, tzinfo=UTC),
    FILES["dist_power"]: dt.datetime(2027, 1, 4, 22, 41, 15, tzinfo=UTC),
    FILES["dist_freight"]: dt.datetime(2027, 1, 5, 23, 19, 37, tzinfo=UTC),
    FILES["dispatch_csv"]: dt.datetime(2027, 1, 6, 21, 52, 11, tzinfo=UTC),
    FILES["brackets_csv"]: dt.datetime(2027, 1, 7, 23, 8, 44, tzinfo=UTC),
    FILES["resets_csv"]: dt.datetime(2027, 1, 8, 22, 33, 52, tzinfo=UTC),
    FILES["telemetry_csv"]: dt.datetime(2027, 1, 10, 1, 47, 19, tzinfo=UTC),
    FILES["outreach_csv"]: dt.datetime(2027, 1, 11, 2, 11, 28, tzinfo=UTC),
    FILES["verif_csv"]: dt.datetime(2027, 1, 12, 4, 36, 41, tzinfo=UTC),
}

# Strictly distinct golden stamps (> AS_OF 2027-01-15, <= 2027-01-19)
GOLDEN_XLSX_STAMP = (
    GOLDEN_FILES["xlsx"],
    PEOPLE["plan_lead"],
    PEOPLE["ops_dir"],
    "2027-01-16T21:14:32Z",
    "2027-01-17T03:48:19Z",
)

GOLDEN_PPTX_STAMP = (
    GOLDEN_FILES["pptx"],
    PEOPLE["ops_dir"],
    PEOPLE["gov_lead"],
    "2027-01-17T22:09:44Z",
    "2027-01-18T02:51:26Z",
)

GOLDEN_EXPORTED = {
    GOLDEN_FILES["csv"]: dt.datetime(2027, 1, 16, 4, 23, 17, tzinfo=UTC),
    GOLDEN_FILES["xlsx"]: dt.datetime(2027, 1, 17, 3, 48, 19, tzinfo=UTC),
    GOLDEN_FILES["pptx"]: dt.datetime(2027, 1, 18, 2, 51, 26, tzinfo=UTC),
}


def build_operating_calendar():
    """Return exactly 750 New Zealand industrial operating dates (250/yr across 2024-2026),
    skipping weekends, Waitangi Day (6 Feb), ANZAC Day (25 Apr), Christmas/Boxing Day,
    and New Year shutdown days, strictly <= 2026-12-31.
    """
    out = []
    # Standard NZ national statutory public holidays (leaves 250-251 industrial weekdays/yr)
    fixed_closed = {(1, 1), (1, 2), (2, 6), (4, 25), (12, 25), (12, 26)}
    # Easter, King's Birthday, Matariki, Labour Day weekdays per year
    extra_closed = {
        2024: {
            dt.date(2024, 3, 29), dt.date(2024, 4, 1), dt.date(2024, 6, 3),
            dt.date(2024, 6, 28), dt.date(2024, 10, 28),
        },
        2025: {
            dt.date(2025, 4, 18), dt.date(2025, 4, 21), dt.date(2025, 6, 2),
            dt.date(2025, 6, 20), dt.date(2025, 10, 27),
        },
        2026: {
            dt.date(2026, 4, 3), dt.date(2026, 4, 6), dt.date(2026, 6, 1),
            dt.date(2026, 7, 10), dt.date(2026, 10, 26),
        },
    }
    for yr in (2024, 2025, 2026):
        yr_days = []
        d = dt.date(yr, 1, 1)
        end = dt.date(yr, 12, 31)
        while d <= end:
            if d.weekday() < 5 and (d.month, d.day) not in fixed_closed and d not in extra_closed[yr]:
                yr_days.append(d)
            d += dt.timedelta(days=1)
        # Keep exact 250 active industrial operating days per year (trim trailing Dec 30-31 stocktake days)
        assert len(yr_days) >= S2_OP_DAYS_PER_YR, f"{yr}: only {len(yr_days)} open weekdays"
        yr_days = yr_days[:S2_OP_DAYS_PER_YR]
        out.extend(yr_days)
    assert len(out) == core.S2_T_DAYS, f"Expected {core.S2_T_DAYS}, got {len(out)}"
    assert out[-1] <= dt.date(2026, 12, 31)
    return out
