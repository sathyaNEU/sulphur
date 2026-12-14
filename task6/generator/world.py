#!/usr/bin/env python3
"""task6/generator/world.py -- Architecture 22 world metadata
(Rijnveld Datatechniek B.V., Vortex-ML v4.0 release certification at Hub-Maasvlakte, Netherlands).
"""
import datetime as _dt
from zoneinfo import ZoneInfo as _ZoneInfo

ORG = "Rijnveld Datatechniek B.V."
ORG_SHORT = "RDT"
STANDARD_CODE = "MRGC-2027"
GEOGRAPHY = "Netherlands (Eindhoven and Rotterdam)"
CURRENCY = "EUR"
ZONE = "Europe/Amsterdam"
PLAN_YEAR = 2027
AS_OF = "2026-12-31"
ARCHIVE_START = "2024-01-01"
ARCHIVE_END = "2026-12-31"
SEED = 62201

# Approved fresh Dutch personas drawn via guard.py names --geo Netherlands
PEOPLE = {
    "release_director": "Niels Appelman",
    "lead_engineer": "Timo Brumleve",
    "governance_analyst": "Ceylin Wunderink",
    "commercial_ops": "Norah Lonen",
    "ml_lead": "Nikki Blom",
    "qa_reviewer": "Aron Aschman",
    "site_manager": "Elisa Stichter",
}

MODULES = ("Core-Sorting", "Cold-Chain", "Peak-Automated")
VOLUMES = {
    "Core-Sorting": 168000,
    "Cold-Chain": 295000,
    "Peak-Automated": 182000,
}
ALPHA_CASC = 3.60
RISK_CEILING = 4.50       # EUR millions/yr (< 4.50 Deploy, >= 4.50 Hold)
SURGE_THRESH = 38.0       # overload_score_pts > 38.0
DEV_THRESH = 32.0         # |lane_deviation_pts| > 32.0
K_HIST = 5                # regional historical hubs run 5 parallel sorter lanes per window
K_TARG = 12               # Hub-Maasvlakte runs 12 parallel sorter lanes per window
K_MIN = 6                 # escalation triggers when >= 6 of 12 lanes breach simultaneously

# Superseded provisional October 2026 parameters (in PROVISIONAL_OCT2026 tab only)
PROVISIONAL_VOLUMES = {
    "Core-Sorting": 152000,
    "Cold-Chain": 268000,
    "Peak-Automated": 198000,
}
PROVISIONAL_ALPHA_CASC = 2.40
PROVISIONAL_RISK_CEILING = 4.80
PROVISIONAL_SURGE_THRESH = 40.0
PROVISIONAL_DEV_THRESH = 36.0

HUBS = ("Hub-Alkmaar", "Hub-Breda", "Hub-Zwolle", "Hub-Venlo", "Hub-Arnhem")
TARGET_HUB = "Hub-Maasvlakte"

MODULE_META = {
    "Core-Sorting": {
        "code": "VTX-CS-40",
        "track": "High-Speed Parcel Sortation",
        "site_zone": "Maasvlakte Hall A",
    },
    "Cold-Chain": {
        "code": "VTX-CC-40",
        "track": "Temperature-Controlled Flow",
        "site_zone": "Maasvlakte Cold Annex B",
    },
    "Peak-Automated": {
        "code": "VTX-PA-40",
        "track": "Automated Peak Surge Routing",
        "site_zone": "Maasvlakte Cross-Dock C",
    },
}

# Step 1 operational telemetry channels (0..3 causal intake; 4..8 neutral stable; 9..11 environment-varying)
S1_FEATURE_COLS = (
    "intake_density",
    "conveyor_load",
    "parcel_mix_index",
    "diverter_duty",
    "motor_thermal_index",
    "belt_harmonic_index",
    "optical_skew_index",
    "drive_torque_index",
    "roller_drag_index",
    "lane_recirculation_idx",
    "buffer_utilization_idx",
    "routing_telemetry_idx",
)

FIRMWARE_CUTOVER_DATE = "2025-07-01"
V1_GAINS = {
    ("Hub-Alkmaar", "intake_density"): 1.28,
    ("Hub-Alkmaar", "conveyor_load"): 0.80,
    ("Hub-Venlo", "intake_density"): 0.85,
    ("Hub-Venlo", "conveyor_load"): 1.22,
}

# Step 2 dispatch shift features (f01..f08; identical schema in train and target)
S2_FEATURE_COLS = tuple(f"f{i:02d}" for i in range(1, 9))

# Step 3 peak-window and lane telemetry features (k01, k02 window-level; k03, k04 lane-level)
S3_FEATURE_COLS = ("k01", "k02", "k03", "k04")

# All 12 shipped target/ input files (10 usable + 2 distractors across 7 formats, 4 categories)
FILES = {
    "spec_pdf": "MRGC_2027_Release_Governance_Standard.pdf",
    "memo_docx": "vortex_engineering_handoff_memo_dec2026.docx",
    "params_xlsx": "MRGC_2027_Parameters.xlsx",
    "cal_sqlite": "sensor_firmware_calibration_2024_2026.sqlite",
    "s1_train_csv": "hub_environment_training_2024_2026.csv",
    "s1_target_csv": "maasvlakte_shift_features_2027.csv",
    "s2_train_csv": "dispatch_telemetry_history_2024_2026.csv",
    "s2_target_csv": "maasvlakte_dispatch_plan_2027.csv",
    "s3_train_tsv": "peak_lane_archive_2024_2026.tsv",
    "s3_target_json": "maasvlakte_peak_lane_plan_2027.json",
    "grid_xlsx": "nl_grid_wholesale_clearing_2024_2026.xlsx",
    "berth_json": "rotterdam_berth_throughput_2026.json",
}

DISTRACTOR_FILES = (
    FILES["grid_xlsx"],
    FILES["berth_json"],
)

GOLDEN_FILES = {
    "pipeline_py": "rijnveld_vortex_ml_pipeline.py",
    "predictions_csv": "rijnveld_maasvlakte_2027_predictions.csv",
    "audit_xlsx": "rijnveld_vortex_v4_release_audit.xlsx",
}

# Distinct per-file timestamps (no two files share a stamp; all <= 2026-12-31 in Europe/Amsterdam, CET = UTC+1)
_TZ = _ZoneInfo(ZONE)

SPEC_CREATED = _dt.datetime(2026, 12, 14, 9, 18, 0, tzinfo=_TZ)
SPEC_MODIFIED = _dt.datetime(2026, 12, 14, 10, 42, 0, tzinfo=_TZ)

PARAMS_CREATED_UTC = "2026-12-14T11:15:00Z"
PARAMS_MODIFIED_UTC = "2026-12-14T14:22:00Z"

MEMO_CREATED_UTC = "2026-12-18T09:40:00Z"
MEMO_MODIFIED_UTC = "2026-12-18T11:16:00Z"

GRID_CREATED_UTC = "2026-12-21T08:30:00Z"
GRID_MODIFIED_UTC = "2026-12-21T10:12:00Z"

AUDIT_CREATED_UTC = "2026-12-31T15:40:00Z"
AUDIT_MODIFIED_UTC = "2026-12-31T16:38:00Z"

TARGET_EXPORT_STAMPS = {
    FILES["cal_sqlite"]:     "2026-12-30T16:14:22",
    FILES["s1_train_csv"]:   "2026-12-31T09:11:37",
    FILES["s1_target_csv"]:  "2026-12-31T09:28:14",
    FILES["s2_train_csv"]:   "2026-12-31T10:44:52",
    FILES["s2_target_csv"]:  "2026-12-31T11:03:19",
    FILES["s3_train_tsv"]:   "2026-12-31T12:18:41",
    FILES["s3_target_json"]: "2026-12-31T13:05:27",
    FILES["berth_json"]:     "2026-12-22T15:19:08",
}

GOLDEN_EXPORT_STAMPS = {
    GOLDEN_FILES["pipeline_py"]:     "2026-12-31T16:52:11",
    GOLDEN_FILES["predictions_csv"]: "2026-12-31T17:14:33",
}

TARGET_MTIMES = {
    fn: _dt.datetime.fromisoformat(ts).replace(tzinfo=_TZ)
    for fn, ts in TARGET_EXPORT_STAMPS.items()
}

GOLDEN_MTIMES = {
    fn: _dt.datetime.fromisoformat(ts).replace(tzinfo=_TZ)
    for fn, ts in GOLDEN_EXPORT_STAMPS.items()
}

STAMPS = {
    FILES["spec_pdf"]: SPEC_MODIFIED.strftime("%Y-%m-%dT%H:%M:%S"),
    FILES["params_xlsx"]: PARAMS_MODIFIED_UTC,
    FILES["memo_docx"]: MEMO_MODIFIED_UTC,
    FILES["grid_xlsx"]: GRID_MODIFIED_UTC,
    GOLDEN_FILES["audit_xlsx"]: AUDIT_MODIFIED_UTC,
    **TARGET_EXPORT_STAMPS,
    **GOLDEN_EXPORT_STAMPS,
}
