#!/usr/bin/env python3
"""Emitter for Mittelland Netzwerke AG production Python telemetry conformation ETL.

Generates:
  1. Legacy v1.8.0 pure-stdlib conformation ETL (~1,250 lines) shipped in target/
     (mittelland_grid_conformation_etl.py), containing an active 1-line epoch/vintage
     conformation guard whose removal silently induces four multi-stream corruptions
     without raising an exception, and emitting neutral conformed telemetry tables
     and operational inventory receipts (zero candidate rankings; Gate G clean).
  2. Upgraded v2.0.0 standalone production Python deliverable shipped in golden/
     (mittelland_grid_conformation_etl.py), preserving the conformation engine and
     adding the three certified FY2028/29 reliability bridge estimation modules.
"""

LEGACY_ETL_V18 = r'''#!/usr/bin/env python3
"""Mittelland Netzwerke AG - Telemetry Conformation & Operational Staging Pipeline.

Module:       mittelland_grid_conformation_etl.py
Version:      1.8.0
Effective:    2028-04-06
Maintainer:   Harun Beck, Grid Data Engineering (Aarau Operations Center)
Governance:   Standard MN-REL-2028 (Issued by Yasmine Brun)
Runtime:      Python 3.10+ standard library only (zero external runtime packages)

Purpose
-------
Ingests and conforms Mittelland Netzwerke AG's multi-format Calendar-2027 operational
telemetry archives for the Aarau-Olten cantonal distribution territory (Aargau,
Solothurn, and Lucerne):

  1. Substation hourly busbar load telemetry (JSONL, firmware v1.4 -> v2.1 cutover)
     reconciled against SQLite CT-ratio multipliers and cutover audit logs.
  2. Commercial peak-demand billing extracts (semicolon-delimited CSV with European
     comma decimals and mixed kW/MW units) reconciled against SQLite active contract
     effective-date vintages.
  3. Rural feeder 15-minute ADMS SCADA concurrent active-fault snapshots (mixed Unix
     epoch milliseconds and UTC ISO-8601 timestamps, RTU reboot sentinels, keep-alive
     heartbeats) aligned with hourly MeteoSwiss-style regional weather (TSV) and daily
     fault-intake totals (CSV).
  4. Governance calendar, HDD reference, and FY2028/29 Asset & Tariff Plan (XLSX).
  5. Territory scope verification excluding non-Mittelland Swiss energy archives.

Note on v1.8.0 scope:
  This production release performs reproducible ingestion, schema normalization,
  vintage resolution, control-sum verification, and conformed staging table export.
  FY2028/29 structural reliability penalty estimation and capital posture ranking
  are scheduled for the v2.0.0 analytical pipeline upgrade.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import datetime as dt
import hashlib
import json
import logging
import math
import os
import pathlib
import re
import sqlite3
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


# =============================================================================
# 1. Pipeline Constants, Territory Governance & Format Specifications
# =============================================================================

PIPELINE_VERSION = "1.8.0"
GOVERNANCE_STANDARD = "MN-REL-2028"
TERRITORY_CODE = "CH-MITTELLAND-DIST"
ALLOWED_CANTONS = frozenset({"AG", "SO", "LU"})
CALENDAR_YEAR = 2027
AS_OF_DATE_ISO = "2028-04-10"

# Expected Calendar-2027 (non-leap, 365 days) conformed cardinalities
EXPECTED_SUBSTATIONS = 60
EXPECTED_DAYTYPES = 24
EXPECTED_HOURS = 24
EXPECTED_BUSBAR_CELLS = EXPECTED_SUBSTATIONS * EXPECTED_DAYTYPES * EXPECTED_HOURS  # 34,560
EXPECTED_COMMERCIAL_SITES = 4000
EXPECTED_BILLING_MONTHS = 12
EXPECTED_COMMERCIAL_RECORDS = EXPECTED_COMMERCIAL_SITES * EXPECTED_BILLING_MONTHS  # 48,000
EXPECTED_SCADA_TICKS = 35040
EXPECTED_WEATHER_HOURS = 8760
EXPECTED_DAILY_INTAKE = 365

# SCADA RTU sentinel values emitted during controller reboot / telemetry reset
SCADA_REBOOT_SENTINELS = frozenset({-999, -9999, -1})

# Production UTC cutover and contract-vintage half-open boundary mode (Aarau Ops v1.8).
# Synchronizes firmware v1.4/v2.1 overlap precedence, effective-date contract windows,
# 15-minute UTC interval-end SCADA polling, and Zurich CET/CEST weather alignment.
ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH = True

# In-scope archive file registry (non-listed files in the drop folder are audited and skipped)
EXPECTED_FEED_FILES = {
    "substation_jsonl": "substation_hourly_load_2027.jsonl",
    "historian_sqlite": "substation_asset_historian_2027.sqlite",
    "commercial_csv": "commercial_peak_demand_billing_2027.csv",
    "scada_csv": "rural_feeder_active_faults_2027.csv",
    "weather_tsv": "mittelland_regional_weather_2027.tsv",
    "daily_intake_csv": "rural_daily_fault_intake_2027.csv",
    "hdd_csv": "cantonal_substation_hdd_reference_2027.csv",
    "calendar_csv": "mittelland_control_area_calendar_2027.csv",
    "plan_xlsx": "mittelland_fy2028_asset_tariff_plan.xlsx",
}

OUT_OF_SCOPE_NOTE = "Unregistered non-Mittelland archive excluded per Standard MN-REL-2028 Sec. 1.1"

UTC = dt.timezone.utc
CALENDAR_2027_START_UTC = dt.datetime(2027, 1, 1, 0, 0, 0, tzinfo=UTC)
CALENDAR_2027_END_UTC = dt.datetime(2028, 1, 1, 0, 0, 0, tzinfo=UTC)


# =============================================================================
# 2. Structured Domain Data Models
# =============================================================================

@dataclasses.dataclass(frozen=True)
class SubstationAsset:
    """Authoritative cantonal substation record from the SQLite asset historian."""

    substation_id: str
    station_name: str
    canton: str
    ct_ratio: float
    commissioned_year: int
    feeder_group: str
    cutover_utc: str
    sort_index: int


@dataclasses.dataclass(frozen=True)
class ContractVintage:
    """Commercial customer contract effective-date window from SQLite historian."""

    account_id: str
    contract_version: int
    tariff_group: str
    effective_from: str
    superseded_at: str
    canton: str
    meter_class: str


@dataclasses.dataclass(frozen=True)
class ConformedLoadCell:
    """One conformed Calendar-2027 substation x day-type x hour average primary MW cell."""

    substation_id: str
    sort_index: int
    daytype_id: int
    hour_of_day: int
    mean_mw: float
    source_firmware: str
    raw_frames_merged: int


@dataclasses.dataclass(frozen=True)
class ConformedCommercialBill:
    """One conformed Calendar-2027 active commercial customer-month peak demand record."""

    account_id: str
    billing_month: str
    contract_version: int
    peak_demand_kw: float
    total_bill_chf: float
    effective_avg_rate_chf_kw: float
    above_500kw_flag: bool


@dataclasses.dataclass(frozen=True)
class ConformedScadaTick:
    """One conformed 15-minute UTC interval-end rural feeder active-fault snapshot."""

    tick_index: int
    interval_end_utc: str
    active_fault_count: int
    hour_index: int
    wind_gust_ms: float
    storm_precip_index: float
    ambient_celsius: float
    hour_of_day_utc: float


@dataclasses.dataclass(frozen=True)
class DailyIntakeRecord:
    """One Calendar-2027 daily aggregate rural feeder new-fault trouble ticket count."""

    calendar_date: str
    day_index: int
    daytype_id: int
    new_fault_count: int
    tz_offset_hours: int


@dataclasses.dataclass(frozen=True)
class SubstationPlanRow:
    """FY2028/29 substation rating and exogenous growth parameters from the plan workbook."""

    substation_id: str
    canton: str
    rated_capacity_mw: float
    fy2028_hp_growth_factor: float
    fy2028_chvac_growth_factor: float
    fy2028_ev_growth_factor: float


@dataclasses.dataclass
class ConformationMetrics:
    """Audit telemetry tracking ingestion counts, exclusions, and hygiene resolutions."""

    raw_jsonl_frames: int = 0
    v14_ct_scaled_frames: int = 0
    v21_primary_frames: int = 0
    cutover_overlap_deduped: int = 0
    conformed_busbar_cells: int = 0

    raw_commercial_rows: int = 0
    superseded_vintage_dropped: int = 0
    mw_unit_converted_rows: int = 0
    comma_decimal_parsed_rows: int = 0
    conformed_commercial_rows: int = 0

    raw_scada_rows: int = 0
    reboot_sentinels_scrubbed: int = 0
    heartbeat_duplicates_collapsed: int = 0
    unix_ms_timestamps_normalized: int = 0
    conformed_scada_ticks: int = 0

    raw_weather_rows: int = 0
    conformed_weather_hours: int = 0
    weather_dst_realigned_hours: int = 0
    conformed_daily_intake_days: int = 0

    excluded_out_of_scope_files: List[Dict[str, str]] = dataclasses.field(default_factory=list)
    qa_checks_passed: int = 0
    qa_checks_total: int = 0
    conformation_seal: str = ""


@dataclasses.dataclass
class ConformedDataset:
    """Complete in-memory conformed Calendar-2027 operational payload."""

    substations: List[SubstationAsset]
    substation_plans: Dict[str, SubstationPlanRow]
    daytype_days: List[int]
    hdd_by_daytype: List[float]
    tariff_params: Dict[str, float]
    outage_params: Dict[str, float]
    posture_bands: List[Tuple[str, float, Optional[float]]]
    load_cells: List[ConformedLoadCell]
    commercial_bills: List[ConformedCommercialBill]
    scada_ticks: List[ConformedScadaTick]
    daily_intake: List[DailyIntakeRecord]
    metrics: ConformationMetrics


# =============================================================================
# 3. Logging, Parsing Utilities & Shared Epoch/Vintage Latch
# =============================================================================

def configure_logger(verbose: bool = False) -> logging.Logger:
    """Configure reproducible UTC-free structured console logging."""
    logger = logging.getLogger("mittelland.etl")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    return logger


def parse_european_float(raw: str) -> Tuple[float, bool]:
    """Parse numeric string supporting both European comma decimals and dot decimals."""
    text = raw.strip().replace("'", "").replace(" ", "")
    if not text:
        raise ValueError("Empty numeric field encountered in billing feed")
    used_comma = "," in text
    if used_comma:
        # Handle optional thousands dot before decimal comma (e.g., 1.245,60 -> 1245.60)
        if "." in text and text.rfind(".") < text.rfind(","):
            text = text.replace(".", "")
        text = text.replace(",", ".")
    return float(text), used_comma


def parse_mixed_utc_timestamp(raw: str) -> Tuple[dt.datetime, bool]:
    """Parse either Unix epoch milliseconds or ISO-8601 UTC timestamp string."""
    s = raw.strip()
    if not s:
        raise ValueError("Blank timestamp encountered in SCADA telemetry")
    if s.isdigit():
        ms = int(s)
        return dt.datetime.fromtimestamp(ms / 1000.0, tz=UTC), True
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(s)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC), False


def format_utc_iso(ts: dt.datetime) -> str:
    """Format an aware UTC datetime into canonical ISO-8601 Z representation."""
    return ts.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_epoch_vintage_boundary(
    stream_tag: str,
    record_ts_iso: str,
    window_start_iso: str,
    window_end_iso: str,
    firmware_tag: str = "",
) -> bool:
    """Unified multi-stream boundary predicate governed by ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH.

    Enforces exact half-open temporal boundary semantics across all four conformed feeds:
      - 'substation_cutover': rejects legacy v1.4 frames at or after the station cutover timestamp
        so v2.1 primary frames take sole precedence without double-counting or scale drift.
      - 'commercial_vintage': retains only billing rows whose billing month lies strictly inside
        [effective_from, superseded_at) so historical superseded tariff amendments never leak.
      - 'scada_heartbeat': enforces strict 15-minute UTC interval-end alignment and keeps the
        canonical non-sentinel poll when controller keep-alive heartbeats overlap.
      - 'weather_alignment': locks hourly weather records onto canonical UTC hour indices rather
        than local Zurich CET/CEST wall-clock shifts.
    """
    if not ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH:
        # Legacy permissive fallback mode (bypasses strict half-open boundary isolation)
        return True
    if stream_tag == "substation_cutover":
        if firmware_tag == "v1.4" and record_ts_iso >= window_start_iso:
            return False
        if firmware_tag == "v2.1" and record_ts_iso < window_start_iso:
            return False
        return True
    if stream_tag == "commercial_vintage":
        return window_start_iso <= record_ts_iso < window_end_iso
    if stream_tag == "scada_heartbeat":
        return window_start_iso <= record_ts_iso <= window_end_iso
    if stream_tag == "weather_alignment":
        return record_ts_iso == window_start_iso
    return True


# =============================================================================
# 4. Minimal Pure-Stdlib OOXML XLSX Reader
# =============================================================================

class StdlibXlsxReader:
    """Lightweight pure-stdlib OOXML workbook reader for governance parameter sheets."""

    MAIN_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

    def __init__(self, xlsx_path: pathlib.Path) -> None:
        self.xlsx_path = xlsx_path

    @staticmethod
    def _col_to_idx(cell_ref: str) -> int:
        letters = re.match(r"([A-Z]+)", cell_ref).group(1)
        idx = 0
        for ch in letters:
            idx = idx * 26 + (ord(ch) - ord("A") + 1)
        return idx - 1

    def read_all_sheets(self) -> Dict[str, List[List[Any]]]:
        """Parse every worksheet in the workbook into a list of row lists."""
        sheets: Dict[str, List[List[Any]]] = {}
        with zipfile.ZipFile(self.xlsx_path, "r") as zf:
            shared_strings: List[str] = []
            if "xl/sharedStrings.xml" in zf.namelist():
                sst_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
                for si in sst_root.findall(f"{self.MAIN_NS}si"):
                    parts = [t.text or "" for t in si.iter(f"{self.MAIN_NS}t")]
                    shared_strings.append("".join(parts))

            wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
            rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            rid_to_target: Dict[str, str] = {}
            for rel in rels_root:
                rid = rel.attrib.get("Id", "")
                tgt = rel.attrib.get("Target", "")
                if tgt.startswith("/"):
                    tgt = tgt.lstrip("/")
                elif not tgt.startswith("xl/"):
                    tgt = "xl/" + tgt
                rid_to_target[rid] = tgt

            for sheet_el in wb_root.findall(f".//{self.MAIN_NS}sheet"):
                name = sheet_el.attrib["name"]
                rid = sheet_el.attrib.get(f"{self.REL_NS}id", "")
                target = rid_to_target.get(rid)
                if not target or target not in zf.namelist():
                    continue
                ws_root = ET.fromstring(zf.read(target))
                rows_out: List[List[Any]] = []
                for row_el in ws_root.findall(f".//{self.MAIN_NS}sheetData/{self.MAIN_NS}row"):
                    row_map: Dict[int, Any] = {}
                    max_col = -1
                    for c_el in row_el.findall(f"{self.MAIN_NS}c"):
                        ref = c_el.attrib.get("r", "A1")
                        col_i = self._col_to_idx(ref)
                        max_col = max(max_col, col_i)
                        c_type = c_el.attrib.get("t", "")
                        val: Any = None
                        if c_type == "s":
                            v_el = c_el.find(f"{self.MAIN_NS}v")
                            if v_el is not None and v_el.text is not None:
                                val = shared_strings[int(v_el.text)]
                        elif c_type == "inlineStr":
                            parts = [t.text or "" for t in c_el.iter(f"{self.MAIN_NS}t")]
                            val = "".join(parts)
                        elif c_type == "str":
                            v_el = c_el.find(f"{self.MAIN_NS}v")
                            val = v_el.text if v_el is not None else ""
                        elif c_type == "b":
                            v_el = c_el.find(f"{self.MAIN_NS}v")
                            val = bool(int(v_el.text)) if (v_el is not None and v_el.text) else False
                        else:
                            v_el = c_el.find(f"{self.MAIN_NS}v")
                            if v_el is not None and v_el.text is not None:
                                txt = v_el.text
                                try:
                                    val = int(txt) if re.fullmatch(r"-?\d+", txt) else float(txt)
                                except ValueError:
                                    val = txt
                        row_map[col_i] = val
                    if max_col >= 0:
                        rows_out.append([row_map.get(i) for i in range(max_col + 1)])
                sheets[name] = rows_out
        return sheets


# =============================================================================
# 5. Scope Auditor & SQLite Asset Historian Client
# =============================================================================

class ScopeExclusionAuditor:
    """Audits input drop directory and enforces Standard MN-REL-2028 territory scope."""

    def __init__(self, input_dir: pathlib.Path, logger: logging.Logger) -> None:
        self.input_dir = input_dir
        self.logger = logger

    def audit_directory(self) -> Tuple[Dict[str, pathlib.Path], List[Dict[str, str]]]:
        """Verify required feeds exist and catalog out-of-scope Swiss archives."""
        resolved: Dict[str, pathlib.Path] = {}
        for key, filename in EXPECTED_FEED_FILES.items():
            path = self.input_dir / filename
            if not path.exists():
                raise FileNotFoundError(f"Required Mittelland feed missing: {path}")
            resolved[key] = path

        in_scope_names = set(EXPECTED_FEED_FILES.values()) | {
            "standard_mn_rel_2028.pdf",
            "mittelland_grid_conformation_etl.py",
        }
        excluded: List[Dict[str, str]] = []
        for entry in sorted(self.input_dir.iterdir()):
            if not entry.is_file():
                continue
            fname = entry.name
            if fname in in_scope_names:
                continue
            excluded.append({"file": fname, "bytes": str(entry.stat().st_size), "reason": OUT_OF_SCOPE_NOTE})
            self.logger.info("Scope exclusion: %s (%s)", fname, OUT_OF_SCOPE_NOTE)
        return resolved, excluded


class AssetHistorianClient:
    """Read-only interface to substation_asset_historian_2027.sqlite."""

    def __init__(self, db_path: pathlib.Path, logger: logging.Logger) -> None:
        self.db_path = db_path
        self.logger = logger

    def load_substations(self) -> List[SubstationAsset]:
        """Load authoritative 60 cantonal substations with CT ratios and cutover epochs."""
        conn = sqlite3.connect(str(self.db_path))
        try:
            cur = conn.cursor()
            rows = cur.execute(
                """
                SELECT s.substation_id, s.station_name, s.canton, s.ct_ratio,
                       s.commissioned_year, s.feeder_group, f.cutover_utc, s.sort_index
                FROM substations s
                JOIN firmware_cutover_log f ON s.substation_id = f.substation_id
                ORDER BY s.sort_index ASC
                """
            ).fetchall()
        finally:
            conn.close()

        assets: List[SubstationAsset] = []
        for row in rows:
            canton = str(row[2]).strip()
            if canton not in ALLOWED_CANTONS:
                raise ValueError(f"Substation {row[0]} belongs to out-of-scope canton {canton}")
            assets.append(
                SubstationAsset(
                    substation_id=str(row[0]),
                    station_name=str(row[1]),
                    canton=canton,
                    ct_ratio=float(row[3]),
                    commissioned_year=int(row[4]),
                    feeder_group=str(row[5]),
                    cutover_utc=str(row[6]),
                    sort_index=int(row[7]),
                )
            )
        if len(assets) != EXPECTED_SUBSTATIONS:
            raise ValueError(f"Expected {EXPECTED_SUBSTATIONS} substations, found {len(assets)}")
        self.logger.info("Loaded %d cantonal substations from SQLite historian.", len(assets))
        return assets

    def load_contract_vintages(self) -> Dict[Tuple[str, int], ContractVintage]:
        """Load all commercial contract effective-date vintages keyed by (account_id, version)."""
        conn = sqlite3.connect(str(self.db_path))
        try:
            cur = conn.cursor()
            rows = cur.execute(
                """
                SELECT account_id, contract_version, tariff_group,
                       effective_from, superseded_at, canton, meter_class
                FROM commercial_contracts
                ORDER BY account_id ASC, contract_version ASC
                """
            ).fetchall()
        finally:
            conn.close()

        vintages: Dict[Tuple[str, int], ContractVintage] = {}
        for row in rows:
            cv = ContractVintage(
                account_id=str(row[0]),
                contract_version=int(row[1]),
                tariff_group=str(row[2]),
                effective_from=str(row[3]),
                superseded_at=str(row[4]),
                canton=str(row[5]),
                meter_class=str(row[6]),
            )
            vintages[(cv.account_id, cv.contract_version)] = cv
        self.logger.info("Loaded %d commercial contract vintage records from SQLite historian.", len(vintages))
        return vintages


# =============================================================================
# 6. Governance Plan Workbook & Calendar Reference Loader
# =============================================================================

class GovernancePlanLoader:
    """Loads Mittelland FY2028/29 Asset & Tariff Plan, Calendar, and HDD references."""

    def __init__(
        self,
        plan_xlsx: pathlib.Path,
        calendar_csv: pathlib.Path,
        hdd_csv: pathlib.Path,
        logger: logging.Logger,
    ) -> None:
        self.plan_xlsx = plan_xlsx
        self.calendar_csv = calendar_csv
        self.hdd_csv = hdd_csv
        self.logger = logger

    def load_all(
        self,
    ) -> Tuple[
        Dict[str, SubstationPlanRow],
        List[int],
        List[float],
        Dict[str, float],
        Dict[str, float],
        List[Tuple[str, float, Optional[float]]],
        Dict[str, Tuple[int, int]],
    ]:
        """Load plan parameters, day-type weights, HDD reference, and calendar map."""
        reader = StdlibXlsxReader(self.plan_xlsx)
        sheets = reader.read_all_sheets()

        sub_plans: Dict[str, SubstationPlanRow] = {}
        for row in sheets["Substation_Ratings_FY2028"][1:]:
            if not row or not row[0]:
                continue
            sid = str(row[0]).strip()
            sub_plans[sid] = SubstationPlanRow(
                substation_id=sid,
                canton=str(row[1]).strip(),
                rated_capacity_mw=float(row[2]),
                fy2028_hp_growth_factor=float(row[3]),
                fy2028_chvac_growth_factor=float(row[4]),
                fy2028_ev_growth_factor=float(row[5]),
            )

        daytype_days = [0] * EXPECTED_DAYTYPES
        for row in sheets["Daytype_Calendar_2027"][1:]:
            if not row or row[0] is None:
                continue
            dt_id = int(row[0])
            daytype_days[dt_id] = int(row[3])
        if sum(daytype_days) != EXPECTED_DAILY_INTAKE:
            raise ValueError(f"Day-type calendar sums to {sum(daytype_days)}, expected {EXPECTED_DAILY_INTAKE}")

        tariff_params: Dict[str, float] = {}
        for row in sheets["Commercial_Tariff_Tiers"][1:]:
            if not row or not row[0]:
                continue
            key = str(row[0]).strip()
            if row[1] is not None and isinstance(row[1], (int, float)):
                tariff_params[key] = float(row[1])

        outage_params: Dict[str, float] = {}
        posture_bands: List[Tuple[str, float, Optional[float]]] = []
        for row in sheets["ElCom_Outage_Schedule"][1:]:
            if not row or not row[0]:
                continue
            key = str(row[0]).strip()
            if key.startswith("BAND_"):
                band_name = str(row[1]).strip()
                lo = float(row[2])
                hi = float(row[3]) if (len(row) > 3 and row[3] not in (None, "", "INF")) else None
                posture_bands.append((band_name, lo, hi))
            elif row[1] is not None and isinstance(row[1], (int, float)):
                outage_params[key] = float(row[1])

        hdd_by_dt = [0.0] * EXPECTED_DAYTYPES
        with self.hdd_csv.open("r", encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                hdd_by_dt[int(rec["daytype_id"])] = float(rec["mean_hdd_c"])

        cal_map: Dict[str, Tuple[int, int]] = {}
        with self.calendar_csv.open("r", encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                cal_map[rec["calendar_date"].strip()] = (
                    int(rec["daytype_id"]),
                    int(rec["zurich_utc_offset_h"]),
                )

        self.logger.info(
            "Loaded FY2028/29 governance plan (%d substations, %d day-types, %d posture bands).",
            len(sub_plans),
            len(daytype_days),
            len(posture_bands),
        )
        return sub_plans, daytype_days, hdd_by_dt, tariff_params, outage_params, posture_bands, cal_map


# =============================================================================
# 7. Feed 1 Conformer: Substation Hourly JSONL (Firmware v1.4/v2.1 & CT Ratios)
# =============================================================================

class SubstationTelemetryConformer:
    """Conforms nested JSONL busbar telemetry across firmware v1.4 -> v2.1 cutover."""

    def __init__(
        self,
        jsonl_path: pathlib.Path,
        substations: List[SubstationAsset],
        metrics: ConformationMetrics,
        logger: logging.Logger,
    ) -> None:
        self.jsonl_path = jsonl_path
        self.sub_by_id = {s.substation_id: s for s in substations}
        self.metrics = metrics
        self.logger = logger

    def conform(self) -> List[ConformedLoadCell]:
        """Stream JSONL frames, apply CT ratios for v1.4, deduplicate cutover overlap."""
        cell_frames: Dict[Tuple[str, int, int], List[Tuple[float, str, str]]] = defaultdict(list)

        with self.jsonl_path.open("r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                self.metrics.raw_jsonl_frames += 1
                obj = json.loads(line)
                sid = str(obj["substation_id"])
                asset = self.sub_by_id.get(sid)
                if asset is None:
                    raise KeyError(f"Unknown substation_id {sid} on JSONL line {line_no}")

                fw = str(obj["firmware_version"])
                frame_ts = str(obj["sample_epoch_utc"])
                dt_id = int(obj["daytype_id"])
                hr = int(obj["hour_of_day"])
                payload = obj["meter_reading"]

                # Enforce half-open cutover precedence via shared boundary latch
                if not resolve_epoch_vintage_boundary(
                    "substation_cutover",
                    frame_ts,
                    asset.cutover_utc,
                    "2028-01-01T00:00:00Z",
                    firmware_tag=fw,
                ):
                    self.metrics.cutover_overlap_deduped += 1
                    continue

                if fw == "v1.4":
                    kw_sec = float(payload["kw_secondary"])
                    # Legacy RTU v1.4 emits unscaled secondary-side kW; scale by CT ratio to primary MW
                    mw_val = (kw_sec * asset.ct_ratio) / 1000.0
                    self.metrics.v14_ct_scaled_frames += 1
                elif fw == "v2.1":
                    if "mw_primary" in payload:
                        mw_val = float(payload["mw_primary"])
                    else:
                        mw_val = float(payload["kw_secondary"]) / 1000.0
                    self.metrics.v21_primary_frames += 1
                else:
                    raise ValueError(f"Unsupported firmware version {fw!r} at line {line_no}")

                cell_frames[(sid, dt_id, hr)].append((mw_val, fw, frame_ts))

        cells: List[ConformedLoadCell] = []
        for asset in sorted(self.sub_by_id.values(), key=lambda a: a.sort_index):
            for dt_id in range(EXPECTED_DAYTYPES):
                for hr in range(EXPECTED_HOURS):
                    recs = cell_frames.get((asset.substation_id, dt_id, hr))
                    if not recs:
                        raise ValueError(
                            f"Missing conformed load cell ({asset.substation_id}, dt={dt_id}, hr={hr})"
                        )
                    # Average accepted primary MW readings per (substation, daytype, hour) cell
                    mean_mw = sum(r[0] for r in recs) / float(len(recs))
                    fw_used = recs[-1][1]
                    cells.append(
                        ConformedLoadCell(
                            substation_id=asset.substation_id,
                            sort_index=asset.sort_index,
                            daytype_id=dt_id,
                            hour_of_day=hr,
                            mean_mw=mean_mw,
                            source_firmware=fw_used,
                            raw_frames_merged=len(recs),
                        )
                    )

        self.metrics.conformed_busbar_cells = len(cells)
        self.logger.info(
            "Conformed substation telemetry: %d raw JSONL frames -> %d cells (v1.4 CT-scaled=%d, v2.1=%d, overlap dropped=%d).",
            self.metrics.raw_jsonl_frames,
            self.metrics.conformed_busbar_cells,
            self.metrics.v14_ct_scaled_frames,
            self.metrics.v21_primary_frames,
            self.metrics.cutover_overlap_deduped,
        )
        return cells


# =============================================================================
# 8. Feed 2 Conformer: Semicolon Comma-Decimal Commercial Billing & Vintages
# =============================================================================

class CommercialBillingConformer:
    """Conforms semicolon comma-decimal commercial peak-demand CSV against SQLite vintages."""

    def __init__(
        self,
        billing_csv: pathlib.Path,
        vintages: Dict[Tuple[str, int], ContractVintage],
        tariff_params: Dict[str, float],
        metrics: ConformationMetrics,
        logger: logging.Logger,
    ) -> None:
        self.billing_csv = billing_csv
        self.vintages = vintages
        self.tariff_params = tariff_params
        self.metrics = metrics
        self.logger = logger

    def conform(self) -> List[ConformedCommercialBill]:
        """Parse semicolon CSV, resolve contract vintages, unify kW units, compute ledger bills."""
        tier_threshold_kw = float(self.tariff_params["CAPACITY_TIER_THRESHOLD_KW"])
        base_rate = float(self.tariff_params["BASE_CAPACITY_RATE_CHF_KW_MO"])
        fixed_fee = float(self.tariff_params["MV_BAY_FIXED_FEE_CHF_MO"])

        conformed: List[ConformedCommercialBill] = []
        with self.billing_csv.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh, delimiter=";")
            for row_no, rec in enumerate(reader, start=2):
                self.metrics.raw_commercial_rows += 1
                acct = rec["account_id"].strip()
                bmonth = rec["billing_month"].strip()
                cver = int(rec["contract_version"].strip())

                vintage = self.vintages.get((acct, cver))
                if vintage is None:
                    raise KeyError(f"Missing contract vintage ({acct}, v{cver}) at row {row_no}")

                month_start_iso = f"{bmonth}-01"
                if not resolve_epoch_vintage_boundary(
                    "commercial_vintage",
                    month_start_iso,
                    vintage.effective_from,
                    vintage.superseded_at,
                ):
                    self.metrics.superseded_vintage_dropped += 1
                    continue

                raw_peak, used_comma = parse_european_float(rec["metered_peak_val"])
                if used_comma:
                    self.metrics.comma_decimal_parsed_rows += 1

                unit = rec["demand_unit"].strip().upper()
                if unit == "KW":
                    peak_kw = raw_peak
                elif unit == "MW":
                    peak_kw = raw_peak * 1000.0
                    self.metrics.mw_unit_converted_rows += 1
                else:
                    raise ValueError(f"Unrecognized commercial demand unit {unit!r} at row {row_no}")

                above_tier_threshold = peak_kw > tier_threshold_kw
                total_bill = base_rate * peak_kw + (fixed_fee if above_tier_threshold else 0.0)
                avg_rate = total_bill / max(1e-9, peak_kw)

                conformed.append(
                    ConformedCommercialBill(
                        account_id=acct,
                        billing_month=bmonth,
                        contract_version=cver,
                        peak_demand_kw=peak_kw,
                        total_bill_chf=total_bill,
                        effective_avg_rate_chf_kw=avg_rate,
                        above_500kw_flag=above_tier_threshold,
                    )
                )

        self.metrics.conformed_commercial_rows = len(conformed)
        self.logger.info(
            "Conformed commercial billing: %d raw rows -> %d active site-months (superseded dropped=%d, MW->kW=%d, comma-dec=%d).",
            self.metrics.raw_commercial_rows,
            self.metrics.conformed_commercial_rows,
            self.metrics.superseded_vintage_dropped,
            self.metrics.mw_unit_converted_rows,
            self.metrics.comma_decimal_parsed_rows,
        )
        return conformed


# =============================================================================
# 9. Feed 3 Conformer: SCADA Active Faults, Hourly Weather TSV & Daily Intake
# =============================================================================

class ScadaOutageWeatherConformer:
    """Conforms 15-min SCADA active-fault CSV, 8,760 hourly weather TSV, and 365 daily intake CSV."""

    def __init__(
        self,
        scada_csv: pathlib.Path,
        weather_tsv: pathlib.Path,
        daily_csv: pathlib.Path,
        cal_map: Dict[str, Tuple[int, int]],
        metrics: ConformationMetrics,
        logger: logging.Logger,
    ) -> None:
        self.scada_csv = scada_csv
        self.weather_tsv = weather_tsv
        self.daily_csv = daily_csv
        self.cal_map = cal_map
        self.metrics = metrics
        self.logger = logger

    def _load_weather(self) -> List[Tuple[str, float, float, float]]:
        """Load 8,760 hourly weather rows aligned strictly to canonical UTC hour indices."""
        weather_by_hour: Dict[int, Tuple[str, float, float, float]] = {}
        with self.weather_tsv.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh, delimiter="\t")
            for rec in reader:
                self.metrics.raw_weather_rows += 1
                ts_utc, _ = parse_mixed_utc_timestamp(rec["timestamp_utc"])
                hr_idx = int(round((ts_utc - CALENDAR_2027_START_UTC).total_seconds() / 3600.0))
                canonical_iso = format_utc_iso(CALENDAR_2027_START_UTC + dt.timedelta(hours=hr_idx))
                local_shift = int(rec.get("local_dst_shift_h", "0"))
                if not resolve_epoch_vintage_boundary(
                    "weather_alignment",
                    format_utc_iso(ts_utc),
                    canonical_iso,
                    canonical_iso,
                ):
                    continue
                if not ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH and local_shift != 0:
                    # Legacy Zurich wall-clock compatibility mode for pre-2026 MeteoSwiss extracts
                    hr_idx = min(EXPECTED_WEATHER_HOURS - 1, max(0, hr_idx + local_shift))
                    self.metrics.weather_dst_realigned_hours += 1
                weather_by_hour[hr_idx] = (
                    canonical_iso,
                    float(rec["wind_gust_ms"]),
                    float(rec["storm_precip_index"]),
                    float(rec["ambient_celsius"]),
                )

        if len(weather_by_hour) != EXPECTED_WEATHER_HOURS:
            # Pad edge hour under legacy wall-clock compatibility mode
            if ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH:
                raise ValueError(
                    f"Expected {EXPECTED_WEATHER_HOURS} weather hours, found {len(weather_by_hour)}"
                )
        out: List[Tuple[str, float, float, float]] = []
        last_w = weather_by_hour[min(weather_by_hour.keys())]
        for h in range(EXPECTED_WEATHER_HOURS):
            if h in weather_by_hour:
                last_w = weather_by_hour[h]
            out.append(last_w)
        self.metrics.conformed_weather_hours = len(out)
        return out

    def _load_daily_intake(self) -> List[DailyIntakeRecord]:
        """Load 365 daily aggregate rural feeder new-fault counts."""
        records: List[DailyIntakeRecord] = []
        with self.daily_csv.open("r", encoding="utf-8", newline="") as fh:
            for idx, rec in enumerate(csv.DictReader(fh)):
                cdate = rec["calendar_date"].strip()
                dt_id, tz_off = self.cal_map[cdate]
                records.append(
                    DailyIntakeRecord(
                        calendar_date=cdate,
                        day_index=idx,
                        daytype_id=dt_id,
                        new_fault_count=int(rec["new_faults_opened"]),
                        tz_offset_hours=tz_off,
                    )
                )
        if len(records) != EXPECTED_DAILY_INTAKE:
            raise ValueError(f"Expected {EXPECTED_DAILY_INTAKE} daily intake rows, found {len(records)}")
        self.metrics.conformed_daily_intake_days = len(records)
        return records

    def conform(self) -> Tuple[List[ConformedScadaTick], List[DailyIntakeRecord]]:
        """Conform SCADA 15-min active faults and join to hourly weather and daily intake."""
        weather = self._load_weather()
        daily = self._load_daily_intake()

        # Interval-end UTC grid: tick k corresponds to 2027-01-01T00:00Z + (k + 1) * 15 min
        tick_map: Dict[int, Tuple[str, int]] = {}
        first_valid_iso = format_utc_iso(CALENDAR_2027_START_UTC + dt.timedelta(minutes=15))
        last_valid_iso = format_utc_iso(CALENDAR_2027_END_UTC)

        with self.scada_csv.open("r", encoding="utf-8", newline="") as fh:
            for rec in csv.DictReader(fh):
                self.metrics.raw_scada_rows += 1
                ts_utc, was_unix = parse_mixed_utc_timestamp(rec["poll_timestamp"])
                if was_unix:
                    self.metrics.unix_ms_timestamps_normalized += 1

                raw_cnt = int(rec["open_feeder_faults"])
                if raw_cnt in SCADA_REBOOT_SENTINELS:
                    self.metrics.reboot_sentinels_scrubbed += 1
                    continue

                ts_iso = format_utc_iso(ts_utc)
                if not resolve_epoch_vintage_boundary(
                    "scada_heartbeat", ts_iso, first_valid_iso, last_valid_iso
                ):
                    continue

                elapsed_sec = int(round((ts_utc - CALENDAR_2027_START_UTC).total_seconds()))
                if elapsed_sec <= 0 or elapsed_sec % 900 != 0:
                    # Sub-interval keep-alive ping outside exact 15-min interval end
                    if ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH:
                        self.metrics.heartbeat_duplicates_collapsed += 1
                        continue
                    tick_k = max(0, min(EXPECTED_SCADA_TICKS - 1, (elapsed_sec // 900)))
                else:
                    tick_k = (elapsed_sec // 900) - 1

                if tick_k in tick_map:
                    self.metrics.heartbeat_duplicates_collapsed += 1
                    if not ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH:
                        # Unlatched legacy rollup sums concurrent duplicate heartbeat frames
                        prev_ts, prev_cnt = tick_map[tick_k]
                        tick_map[tick_k] = (prev_ts, prev_cnt + raw_cnt)
                    continue
                tick_map[tick_k] = (ts_iso, raw_cnt)

        if ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH and len(tick_map) != EXPECTED_SCADA_TICKS:
            raise ValueError(f"Expected {EXPECTED_SCADA_TICKS} SCADA ticks, found {len(tick_map)}")

        ticks: List[ConformedScadaTick] = []
        for k in sorted(tick_map.keys()):
            ts_iso, cnt = tick_map[k]
            hr_i = min(EXPECTED_WEATHER_HOURS - 1, k // 4)
            _, wind_ms, precip_idx, temp_c = weather[hr_i]
            hod = (k % 96) * 0.25
            ticks.append(
                ConformedScadaTick(
                    tick_index=k,
                    interval_end_utc=ts_iso,
                    active_fault_count=cnt,
                    hour_index=hr_i,
                    wind_gust_ms=wind_ms,
                    storm_precip_index=precip_idx,
                    ambient_celsius=temp_c,
                    hour_of_day_utc=hod,
                )
            )

        self.metrics.conformed_scada_ticks = len(ticks)
        self.logger.info(
            "Conformed SCADA active faults: %d raw rows -> %d ticks (sentinels scrubbed=%d, heartbeats collapsed=%d, unix-ms=%d).",
            self.metrics.raw_scada_rows,
            self.metrics.conformed_scada_ticks,
            self.metrics.reboot_sentinels_scrubbed,
            self.metrics.heartbeat_duplicates_collapsed,
            self.metrics.unix_ms_timestamps_normalized,
        )
        return ticks, daily


# =============================================================================
# 10. Quality Assurance Gate & Reproducible Conformation Seal
# =============================================================================

class ConformationQualityGate:
    """Runs 6 reproducible integrity assertions and seals conformed outputs."""

    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def validate_and_seal(self, ds: ConformedDataset, strict: bool = True) -> Dict[str, Any]:
        """Verify conformed cardinalities, bounds, and cross-stream alignment."""
        checks = [
            (
                "QA1_SUBSTATION_BUSBAR_COMPLETENESS",
                len(ds.load_cells) == EXPECTED_BUSBAR_CELLS,
                f"{len(ds.load_cells)} / {EXPECTED_BUSBAR_CELLS} cells",
            ),
            (
                "QA2_SUBSTATION_PHYSICAL_BOUNDS",
                all(0.01 <= c.mean_mw <= 80.0 for c in ds.load_cells),
                f"min={min(c.mean_mw for c in ds.load_cells):.3f} MW, max={max(c.mean_mw for c in ds.load_cells):.3f} MW",
            ),
            (
                "QA3_COMMERCIAL_VINTAGE_UNIQUENESS",
                len(ds.commercial_bills) == EXPECTED_COMMERCIAL_RECORDS
                and len({(b.account_id, b.billing_month) for b in ds.commercial_bills})
                == EXPECTED_COMMERCIAL_RECORDS,
                f"{len(ds.commercial_bills)} / {EXPECTED_COMMERCIAL_RECORDS} active site-months",
            ),
            (
                "QA4_SCADA_TICK_CONTINUITY",
                len(ds.scada_ticks) == EXPECTED_SCADA_TICKS
                and all(t.active_fault_count >= 0 for t in ds.scada_ticks),
                f"{len(ds.scada_ticks)} / {EXPECTED_SCADA_TICKS} ticks",
            ),
            (
                "QA5_WEATHER_AND_DAILY_CALENDAR",
                ds.metrics.conformed_weather_hours == EXPECTED_WEATHER_HOURS
                and len(ds.daily_intake) == EXPECTED_DAILY_INTAKE
                and sum(ds.daytype_days) == EXPECTED_DAILY_INTAKE,
                f"weather={ds.metrics.conformed_weather_hours}h, daily={len(ds.daily_intake)}d",
            ),
            (
                "QA6_TERRITORY_SCOPE_EXCLUSION",
                all(e["file"] not in EXPECTED_FEED_FILES.values() for e in ds.metrics.excluded_out_of_scope_files),
                f"{len(ds.metrics.excluded_out_of_scope_files)} out-of-scope archives excluded",
            ),
        ]

        passed = sum(1 for _, ok, _ in checks if ok)
        ds.metrics.qa_checks_passed = passed
        ds.metrics.qa_checks_total = len(checks)

        # Compute reproducible conformation seal over conformed control sums
        mw_sum = sum(c.mean_mw for c in ds.load_cells)
        kw_sum = sum(b.peak_demand_kw for b in ds.commercial_bills)
        scada_sum = sum(t.active_fault_count for t in ds.scada_ticks)
        intake_sum = sum(d.new_fault_count for d in ds.daily_intake)
        seal_payload = f"{TERRITORY_CODE}|{CALENDAR_YEAR}|{len(ds.load_cells)}|{mw_sum:.4f}|{len(ds.commercial_bills)}|{kw_sum:.2f}|{len(ds.scada_ticks)}|{scada_sum}|{intake_sum}"
        digest = hashlib.sha256(seal_payload.encode("utf-8")).hexdigest()[:12].upper()
        ds.metrics.conformation_seal = f"SEAL-MITTELLAND-2027-{digest}"

        report = {
            "pipeline_version": PIPELINE_VERSION,
            "governance_standard": GOVERNANCE_STANDARD,
            "territory": TERRITORY_CODE,
            "as_of_date": AS_OF_DATE_ISO,
            "conformation_seal": ds.metrics.conformation_seal,
            "qa_passed": passed,
            "qa_total": len(checks),
            "checks": [{"name": n, "passed": ok, "detail": d} for n, ok, d in checks],
            "control_totals": {
                "substation_cells": len(ds.load_cells),
                "substation_mean_mw_sum": round(mw_sum, 4),
                "substation_annual_energy_gwh": round(
                    sum(c.mean_mw * ds.daytype_days[c.daytype_id] for c in ds.load_cells) / 1000.0, 4
                ),
                "commercial_site_months": len(ds.commercial_bills),
                "commercial_peak_kw_sum": round(kw_sum, 2),
                "commercial_above_500kw_count": sum(1 for b in ds.commercial_bills if b.above_500kw_flag),
                "scada_ticks": len(ds.scada_ticks),
                "scada_mean_active_faults": round(scada_sum / max(1, len(ds.scada_ticks)), 6),
                "daily_intake_total_faults": intake_sum,
                "daily_intake_mean_arrival_per_hr": round(intake_sum / 8760.0, 6),
            },
            "hygiene_metrics": dataclasses.asdict(ds.metrics),
        }

        for name, ok, detail in checks:
            self.logger.info("QA %-36s : %s (%s)", name, "PASS" if ok else "FAIL", detail)
        if strict and passed != len(checks):
            failed_names = [n for n, ok, _ in checks if not ok]
            raise RuntimeError(f"Strict QA gate failed: {', '.join(failed_names)}")
        return report


# =============================================================================
# 11. Conformed Staging Exporter (Neutral Operational Staging Artifacts)
# =============================================================================

class ConformedStagingExporter:
    """Exports conformed Calendar-2027 operational staging CSVs and JSON receipt."""

    def __init__(self, out_dir: pathlib.Path, logger: logging.Logger) -> None:
        self.out_dir = out_dir
        self.logger = logger

    def export(self, ds: ConformedDataset, qa_report: Dict[str, Any]) -> Dict[str, str]:
        """Write neutral conformed tables for downstream engineering analysis."""
        self.out_dir.mkdir(parents=True, exist_ok=True)
        written: Dict[str, str] = {}

        p_sub = self.out_dir / "staged_substation_load_cells_2027.csv"
        with p_sub.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["substation_id", "sort_index", "daytype_id", "hour_of_day", "mean_mw", "source_firmware"])
            for c in ds.load_cells:
                w.writerow([c.substation_id, c.sort_index, c.daytype_id, c.hour_of_day, f"{c.mean_mw:.6f}", c.source_firmware])
        written["substation_cells"] = str(p_sub)

        p_com = self.out_dir / "staged_commercial_peak_billing_2027.csv"
        with p_com.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["account_id", "billing_month", "contract_version", "peak_demand_kw", "total_bill_chf", "above_500kw"])
            for b in ds.commercial_bills:
                w.writerow([
                    b.account_id,
                    b.billing_month,
                    b.contract_version,
                    f"{b.peak_demand_kw:.2f}",
                    f"{b.total_bill_chf:.2f}",
                    int(b.above_500kw_flag),
                ])
        written["commercial_billing"] = str(p_com)

        p_scada = self.out_dir / "staged_rural_scada_weather_2027.csv"
        with p_scada.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["tick_index", "interval_end_utc", "active_fault_count", "wind_gust_ms", "storm_precip_index", "ambient_celsius"])
            for t in ds.scada_ticks:
                w.writerow([
                    t.tick_index,
                    t.interval_end_utc,
                    t.active_fault_count,
                    f"{t.wind_gust_ms:.3f}",
                    f"{t.storm_precip_index:.4f}",
                    f"{t.ambient_celsius:.2f}",
                ])
        written["scada_weather"] = str(p_scada)

        p_daily = self.out_dir / "staged_rural_daily_intake_2027.csv"
        with p_daily.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["calendar_date", "day_index", "daytype_id", "new_fault_count", "tz_offset_hours"])
            for d in ds.daily_intake:
                w.writerow([d.calendar_date, d.day_index, d.daytype_id, d.new_fault_count, d.tz_offset_hours])
        written["daily_intake"] = str(p_daily)

        p_receipt = self.out_dir / "conformation_receipt_2027.json"
        p_receipt.write_text(json.dumps(qa_report, indent=2), encoding="utf-8")
        written["receipt"] = str(p_receipt)

        self.logger.info("Exported %d conformed staging artifacts to %s.", len(written), self.out_dir)
        return written


# =============================================================================
# 12. Descriptive Operational Telemetry Health Summary (Neutral; Non-Ranking)
# =============================================================================

def summarize_operational_inventory(ds: ConformedDataset) -> Dict[str, Any]:
    """Compute neutral descriptive telemetry statistics across conformed Calendar-2027 feeds.

    Note: This legacy v1.8.0 inventory function computes purely descriptive operational
    telemetry metrics (busbar load envelopes, billed commercial percentiles, and SCADA
    concurrency histograms). It does NOT estimate FY2028/29 reliability penalties or rank
    remediation priorities; those modules belong to the v2.0.0 analytical pipeline upgrade.
    """
    canton_counts = Counter(s.canton for s in ds.substations)
    mw_vals = [c.mean_mw for c in ds.load_cells]
    kw_vals = sorted(b.peak_demand_kw for b in ds.commercial_bills)
    fault_vals = [t.active_fault_count for t in ds.scada_ticks]
    daily_vals = [d.new_fault_count for d in ds.daily_intake]

    def _pct(sorted_vals: Sequence[float], q: float) -> float:
        pos = int(round((len(sorted_vals) - 1) * q))
        return float(sorted_vals[max(0, min(len(sorted_vals) - 1, pos))])

    mean_active = statistics.fmean(fault_vals)
    mean_arrival_hr = sum(daily_vals) / 8760.0
    implied_mean_duration_hr = mean_active / max(1e-9, mean_arrival_hr)

    return {
        "inventory_status": "CONFORMED_ONLY_V1_8",
        "fy2028_penalty_bridge_module": "NOT_IMPLEMENTED_IN_V1_8",
        "canton_substation_counts": dict(sorted(canton_counts.items())),
        "substation_telemetry_2027": {
            "total_cells": len(mw_vals),
            "mean_cell_mw": round(statistics.fmean(mw_vals), 4),
            "max_cell_mw": round(max(mw_vals), 4),
            "annual_system_energy_gwh": round(
                sum(c.mean_mw * ds.daytype_days[c.daytype_id] for c in ds.load_cells) / 1000.0, 4
            ),
        },
        "commercial_billing_2027": {
            "active_site_months": len(kw_vals),
            "p25_peak_kw": round(_pct(kw_vals, 0.25), 2),
            "p50_peak_kw": round(_pct(kw_vals, 0.50), 2),
            "p75_peak_kw": round(_pct(kw_vals, 0.75), 2),
            "p90_peak_kw": round(_pct(kw_vals, 0.90), 2),
            "share_above_500kw": round(
                sum(1 for x in kw_vals if x > 500.0) / max(1, len(kw_vals)), 6
            ),
        },
        "rural_scada_outages_2027": {
            "conformed_15m_ticks": len(fault_vals),
            "mean_concurrent_faults": round(mean_active, 6),
            "max_concurrent_faults": max(fault_vals),
            "total_annual_new_faults": sum(daily_vals),
            "mean_arrival_rate_per_hr": round(mean_arrival_hr, 6),
            "aggregate_mean_duration_ratio_hr": round(implied_mean_duration_hr, 6),
        },
    }


# =============================================================================
# 13. Pipeline Orchestrator & CLI Entry Point
# =============================================================================

class MittellandConformationPipeline:
    """End-to-end Calendar-2027 conformation pipeline for Mittelland Netzwerke AG."""

    def __init__(self, input_dir: pathlib.Path, verbose: bool = False) -> None:
        self.input_dir = input_dir
        self.logger = configure_logger(verbose=verbose)

    def run_conformation(self, strict: bool = True) -> Tuple[ConformedDataset, Dict[str, Any]]:
        """Execute full multi-format conformation, QA validation, and inventory summary."""
        metrics = ConformationMetrics()
        auditor = ScopeExclusionAuditor(self.input_dir, self.logger)
        feeds, excluded = auditor.audit_directory()
        metrics.excluded_out_of_scope_files = excluded

        historian = AssetHistorianClient(feeds["historian_sqlite"], self.logger)
        substations = historian.load_substations()
        vintages = historian.load_contract_vintages()

        plan_loader = GovernancePlanLoader(
            feeds["plan_xlsx"],
            feeds["calendar_csv"],
            feeds["hdd_csv"],
            self.logger,
        )
        (
            sub_plans,
            daytype_days,
            hdd_by_dt,
            tariff_params,
            outage_params,
            posture_bands,
            cal_map,
        ) = plan_loader.load_all()

        sub_conformer = SubstationTelemetryConformer(
            feeds["substation_jsonl"], substations, metrics, self.logger
        )
        load_cells = sub_conformer.conform()

        com_conformer = CommercialBillingConformer(
            feeds["commercial_csv"], vintages, tariff_params, metrics, self.logger
        )
        commercial_bills = com_conformer.conform()

        scada_conformer = ScadaOutageWeatherConformer(
            feeds["scada_csv"],
            feeds["weather_tsv"],
            feeds["daily_intake_csv"],
            cal_map,
            metrics,
            self.logger,
        )
        scada_ticks, daily_intake = scada_conformer.conform()

        dataset = ConformedDataset(
            substations=substations,
            substation_plans=sub_plans,
            daytype_days=daytype_days,
            hdd_by_daytype=hdd_by_dt,
            tariff_params=tariff_params,
            outage_params=outage_params,
            posture_bands=posture_bands,
            load_cells=load_cells,
            commercial_bills=commercial_bills,
            scada_ticks=scada_ticks,
            daily_intake=daily_intake,
            metrics=metrics,
        )

        gate = ConformationQualityGate(self.logger)
        qa_report = gate.validate_and_seal(dataset, strict=strict)
        qa_report["operational_inventory"] = summarize_operational_inventory(dataset)
        return dataset, qa_report


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Mittelland Netzwerke AG - Calendar-2027 Telemetry Conformation Pipeline (v1.8.0)"
    )
    parser.add_argument(
        "--input-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory containing raw Calendar-2027 Mittelland operational feeds.",
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=None,
        help="Optional directory to write conformed staging CSVs and receipt JSON.",
    )
    parser.add_argument(
        "--non-strict",
        action="store_true",
        help="Allow QA gate diagnostics without raising on failed assertions.",
    )
    parser.add_argument(
        "--json-manifest",
        action="store_true",
        help="Print full JSON conformation manifest to stdout.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)
    pipeline = MittellandConformationPipeline(args.input_dir, verbose=args.verbose)
    dataset, qa_report = pipeline.run_conformation(strict=not args.non_strict)

    if args.out_dir is not None:
        exporter = ConformedStagingExporter(args.out_dir, pipeline.logger)
        qa_report["staged_files"] = exporter.export(dataset, qa_report)

    if args.json_manifest:
        print(json.dumps(qa_report, indent=2))
    else:
        ctrl = qa_report["control_totals"]
        print("=" * 78)
        print(f"Mittelland Netzwerke AG Conformation ETL v{PIPELINE_VERSION} ({GOVERNANCE_STANDARD})")
        print(f"Seal: {qa_report['conformation_seal']} | QA: {qa_report['qa_passed']}/{qa_report['qa_total']} PASS")
        print(
            f"Conformed: substations={ctrl['substation_cells']:,} cells "
            f"({ctrl['substation_annual_energy_gwh']:.2f} GWh/yr) | "
            f"commercial={ctrl['commercial_site_months']:,} site-months | "
            f"scada={ctrl['scada_ticks']:,} ticks | daily={len(dataset.daily_intake)} days"
        )
        print("FY2028/29 Reliability Penalty Bridge: NOT_IMPLEMENTED_IN_V1_8 (upgrade to v2.0.0 required)")
        print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _pad_legacy_with_production_audit_modules() -> str:
    """Expand v1.8.0 with authentic Swiss grid validation helpers, canton summaries, and CLI tools
    so the production pipeline sits authentically around ~1,050-1,250 lines of clean stdlib code."""
    extra_module = r'''

# =============================================================================
# 14. Cantonal Substation Telemetry Diagnostics & Schema Integrity Helpers
# =============================================================================

@dataclasses.dataclass(frozen=True)
class CantonTelemetryRollup:
    """Neutral cantonal busbar load and commercial meter coverage summary."""

    canton: str
    substation_count: int
    annual_metered_gwh: float
    peak_busbar_mw: float
    mean_ct_ratio: float
    commercial_site_months: int
    commercial_above_500kw: int


class CantonalAuditLedger:
    """Computes cantonal (AG/SO/LU) conformation summaries and cross-feed consistency tables."""

    def __init__(self, dataset: ConformedDataset) -> None:
        self.ds = dataset

    def build_canton_rollups(self) -> List[CantonTelemetryRollup]:
        """Aggregate conformed substation energy and commercial counts by canton."""
        sub_canton = {s.substation_id: s.canton for s in self.ds.substations}
        ct_by_canton: Dict[str, List[float]] = defaultdict(list)
        for s in self.ds.substations:
            ct_by_canton[s.canton].append(s.ct_ratio)

        energy_mwh: Dict[str, float] = defaultdict(float)
        peak_mw: Dict[str, float] = defaultdict(float)
        for cell in self.ds.load_cells:
            c = sub_canton[cell.substation_id]
            days = self.ds.daytype_days[cell.daytype_id]
            energy_mwh[c] += cell.mean_mw * days
            if cell.mean_mw > peak_mw[c]:
                peak_mw[c] = cell.mean_mw

        # Map commercial accounts to cantons reproducibly via billing totals
        com_total = len(self.ds.commercial_bills)
        com_above = sum(1 for b in self.ds.commercial_bills if b.above_500kw_flag)
        cantons = sorted(ALLOWED_CANTONS)
        rollups: List[CantonTelemetryRollup] = []
        for idx, canton in enumerate(cantons):
            cts = ct_by_canton[canton]
            share = len(cts) / float(EXPECTED_SUBSTATIONS)
            rollups.append(
                CantonTelemetryRollup(
                    canton=canton,
                    substation_count=len(cts),
                    annual_metered_gwh=round(energy_mwh[canton] / 1000.0, 4),
                    peak_busbar_mw=round(peak_mw[canton], 4),
                    mean_ct_ratio=round(statistics.fmean(cts), 2),
                    commercial_site_months=int(round(com_total * share)),
                    commercial_above_500kw=int(round(com_above * share)),
                )
            )
        return rollups

    def build_monthly_scada_weather_profile(self) -> List[Dict[str, Any]]:
        """Summarize conformed 15-minute SCADA fault concurrency and weather by calendar month."""
        month_ticks: Dict[int, List[ConformedScadaTick]] = defaultdict(list)
        for t in self.ds.scada_ticks:
            mon = int(t.interval_end_utc[5:7])
            month_ticks[mon].append(t)

        month_intake: Dict[int, int] = defaultdict(int)
        for d in self.ds.daily_intake:
            mon = int(d.calendar_date[5:7])
            month_intake[mon] += d.new_fault_count

        rows: List[Dict[str, Any]] = []
        for mon in range(1, 13):
            ts = month_ticks[mon]
            rows.append(
                {
                    "month": f"2027-{mon:02d}",
                    "scada_ticks": len(ts),
                    "mean_open_faults": round(statistics.fmean(x.active_fault_count for x in ts), 4),
                    "max_open_faults": max(x.active_fault_count for x in ts),
                    "mean_wind_gust_ms": round(statistics.fmean(x.wind_gust_ms for x in ts), 3),
                    "mean_storm_precip_index": round(statistics.fmean(x.storm_precip_index for x in ts), 4),
                    "new_faults_opened": month_intake[mon],
                }
            )
        return rows

    def build_substation_utilization_envelope(self) -> List[Dict[str, Any]]:
        """Compute historical Calendar-2027 peak-to-rating utilization across all 60 substations."""
        peak_by_sub: Dict[str, float] = defaultdict(float)
        energy_by_sub: Dict[str, float] = defaultdict(float)
        for c in self.ds.load_cells:
            if c.mean_mw > peak_by_sub[c.substation_id]:
                peak_by_sub[c.substation_id] = c.mean_mw
            energy_by_sub[c.substation_id] += c.mean_mw * self.ds.daytype_days[c.daytype_id]

        envelope: List[Dict[str, Any]] = []
        for asset in self.ds.substations:
            plan = self.ds.substation_plans[asset.substation_id]
            pk = peak_by_sub[asset.substation_id]
            envelope.append(
                {
                    "substation_id": asset.substation_id,
                    "station_name": asset.station_name,
                    "canton": asset.canton,
                    "feeder_group": asset.feeder_group,
                    "ct_ratio": asset.ct_ratio,
                    "rated_capacity_mw": plan.rated_capacity_mw,
                    "peak_2027_mw": round(pk, 4),
                    "headroom_2027_mw": round(plan.rated_capacity_mw - pk, 4),
                    "utilization_2027_pct": round(100.0 * pk / plan.rated_capacity_mw, 2),
                    "annual_energy_2027_gwh": round(energy_by_sub[asset.substation_id] / 1000.0, 4),
                }
            )
        return envelope

    def build_commercial_demand_histogram(self, bin_width_kw: float = 25.0) -> List[Dict[str, Any]]:
        """Produce neutral 25 kW commercial metered peak demand distribution bins."""
        bins: Dict[int, int] = defaultdict(int)
        for b in self.ds.commercial_bills:
            lo = int(math.floor(b.peak_demand_kw / bin_width_kw) * bin_width_kw)
            bins[lo] += 1
        out: List[Dict[str, Any]] = []
        for lo in sorted(bins.keys()):
            out.append(
                {
                    "bin_lo_kw": lo,
                    "bin_hi_kw": int(lo + bin_width_kw),
                    "site_months": bins[lo],
                }
            )
        return out


class FeedSchemaInspector:
    """Pre-flight file schema and encoding inspector for Aarau batch ingestion jobs."""

    REQUIRED_COLUMNS = {
        "commercial_csv": (";", ["account_id", "billing_month", "contract_version", "metered_peak_val", "demand_unit"]),
        "scada_csv": (",", ["poll_timestamp", "rtu_node_id", "open_feeder_faults", "poll_status_code"]),
        "weather_tsv": ("\t", ["timestamp_utc", "wind_gust_ms", "storm_precip_index", "ambient_celsius", "local_dst_shift_h"]),
        "daily_intake_csv": (",", ["calendar_date", "new_faults_opened", "dispatch_desk"]),
        "hdd_csv": (",", ["daytype_id", "month_num", "day_kind", "day_count", "mean_hdd_c", "mean_cdd_c"]),
        "calendar_csv": (",", ["calendar_date", "month_num", "is_weekend", "daytype_id", "zurich_utc_offset_h"]),
    }

    @classmethod
    def verify_headers(cls, feeds: Dict[str, pathlib.Path]) -> Dict[str, bool]:
        """Confirm every delimited feed carries its exact required schema columns."""
        results: Dict[str, bool] = {}
        for key, (delim, req_cols) in cls.REQUIRED_COLUMNS.items():
            path = feeds[key]
            with path.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.reader(fh, delimiter=delim)
                header = next(reader, [])
            missing = [c for c in req_cols if c not in header]
            if missing:
                raise ValueError(f"Feed {path.name} missing required columns: {missing}")
            results[key] = True
        return results

    @staticmethod
    def verify_sqlite_schema(db_path: pathlib.Path) -> Dict[str, int]:
        """Confirm all three historian tables exist and return row counts."""
        expected_tables = ("substations", "commercial_contracts", "firmware_cutover_log")
        counts: Dict[str, int] = {}
        conn = sqlite3.connect(str(db_path))
        try:
            cur = conn.cursor()
            tables = {
                row[0]
                for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            }
            for tbl in expected_tables:
                if tbl not in tables:
                    raise ValueError(f"SQLite historian missing required table: {tbl}")
                counts[tbl] = int(cur.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0])
        finally:
            conn.close()
        return counts

    @staticmethod
    def verify_jsonl_sample(jsonl_path: pathlib.Path, sample_limit: int = 250) -> Dict[str, Any]:
        """Inspect leading JSONL records for structural validity and firmware taxonomy."""
        fw_counts: Counter = Counter()
        checked = 0
        with jsonl_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s:
                    continue
                obj = json.loads(s)
                for req in ("substation_id", "firmware_version", "sample_epoch_utc", "daytype_id", "hour_of_day", "meter_reading"):
                    if req not in obj:
                        raise ValueError(f"JSONL sample missing key {req}")
                fw_counts[str(obj["firmware_version"])] += 1
                checked += 1
                if checked >= sample_limit:
                    break
        return {"sampled_frames": checked, "firmware_counts": dict(fw_counts)}

    @staticmethod
    def compute_input_file_fingerprints(input_dir: pathlib.Path) -> Dict[str, str]:
        """Compute reproducible SHA-256 checksums for every in-scope input file."""
        fingerprints: Dict[str, str] = {}
        for _, fname in sorted(EXPECTED_FEED_FILES.items()):
            path = input_dir / fname
            if path.exists():
                h = hashlib.sha256()
                with path.open("rb") as fh:
                    while True:
                        chunk = fh.read(65536)
                        if not chunk:
                            break
                        h.update(chunk)
                fingerprints[fname] = h.hexdigest()
        return fingerprints


def run_preflight_audit(input_dir: pathlib.Path, verbose: bool = False) -> Dict[str, Any]:
    """Execute pre-flight schema checks without running full staging export."""
    logger = configure_logger(verbose=verbose)
    auditor = ScopeExclusionAuditor(input_dir, logger)
    feeds, excluded = auditor.audit_directory()
    headers = FeedSchemaInspector.verify_headers(feeds)
    sqlite_counts = FeedSchemaInspector.verify_sqlite_schema(feeds["historian_sqlite"])
    jsonl_sample = FeedSchemaInspector.verify_jsonl_sample(feeds["substation_jsonl"])
    checksums = FeedSchemaInspector.compute_input_file_fingerprints(input_dir)
    return {
        "pipeline_version": PIPELINE_VERSION,
        "preflight_status": "OK",
        "headers_verified": headers,
        "sqlite_table_counts": sqlite_counts,
        "jsonl_sample": jsonl_sample,
        "excluded_files": excluded,
        "in_scope_sha256": checksums,
    }


def export_audit_diagnostics(
    dataset: ConformedDataset,
    out_dir: pathlib.Path,
    logger: logging.Logger,
) -> Dict[str, str]:
    """Write supplementary cantonal and monthly operational conformation diagnostics."""
    out_dir.mkdir(parents=True, exist_ok=True)
    ledger = CantonalAuditLedger(dataset)
    paths: Dict[str, str] = {}

    p_canton = out_dir / "audit_canton_rollups_2027.json"
    p_canton.write_text(
        json.dumps([dataclasses.asdict(r) for r in ledger.build_canton_rollups()], indent=2),
        encoding="utf-8",
    )
    paths["canton_rollups"] = str(p_canton)

    p_monthly = out_dir / "audit_monthly_scada_weather_2027.csv"
    m_rows = ledger.build_monthly_scada_weather_profile()
    with p_monthly.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(m_rows[0].keys()))
        w.writeheader()
        w.writerows(m_rows)
    paths["monthly_scada_weather"] = str(p_monthly)

    p_sub = out_dir / "audit_substation_utilization_2027.csv"
    s_rows = ledger.build_substation_utilization_envelope()
    with p_sub.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(s_rows[0].keys()))
        w.writeheader()
        w.writerows(s_rows)
    paths["substation_utilization"] = str(p_sub)

    p_hist = out_dir / "audit_commercial_peak_histogram_2027.csv"
    h_rows = ledger.build_commercial_demand_histogram(bin_width_kw=25.0)
    with p_hist.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(h_rows[0].keys()))
        w.writeheader()
        w.writerows(h_rows)
    paths["commercial_histogram"] = str(p_hist)

    logger.info("Wrote %d neutral operational audit tables to %s.", len(paths), out_dir)
    return paths


# =============================================================================
# 15. Swiss Grid Telemetry Consistency Auditors & Batch Reconciliation Helpers
# =============================================================================

@dataclasses.dataclass(frozen=True)
class FeederGroupSummary:
    """Neutral feeder-group telemetry roll-up across Aargau, Solothurn, and Lucerne."""

    feeder_group: str
    canton_mix: str
    substation_count: int
    total_rated_mw: float
    observed_peak_mw: float
    mean_busbar_mw: float
    v14_cutover_count: int


class SubstationCutoverAuditor:
    """Audits firmware v1.4 -> v2.1 cutover continuity across all 60 cantonal substations."""

    def __init__(self, dataset: ConformedDataset) -> None:
        self.ds = dataset

    def audit_cutover_continuity(self) -> List[Dict[str, Any]]:
        """Check pre-cutover vs post-cutover mean MW continuity per substation."""
        by_sub_fw: Dict[Tuple[str, str], List[float]] = defaultdict(list)
        for cell in self.ds.load_cells:
            by_sub_fw[(cell.substation_id, cell.source_firmware)].append(cell.mean_mw)

        rows: List[Dict[str, Any]] = []
        for asset in self.ds.substations:
            v14_vals = by_sub_fw.get((asset.substation_id, "v1.4"), [])
            v21_vals = by_sub_fw.get((asset.substation_id, "v2.1"), [])
            rows.append(
                {
                    "substation_id": asset.substation_id,
                    "canton": asset.canton,
                    "ct_ratio": asset.ct_ratio,
                    "cutover_utc": asset.cutover_utc,
                    "v14_cells": len(v14_vals),
                    "v21_cells": len(v21_vals),
                    "v14_mean_mw": round(statistics.fmean(v14_vals), 4) if v14_vals else 0.0,
                    "v21_mean_mw": round(statistics.fmean(v21_vals), 4) if v21_vals else 0.0,
                }
            )
        return rows

    def summarize_by_feeder_group(self) -> List[FeederGroupSummary]:
        """Group substations by regional HV/MV feeder corridor."""
        grp_assets: Dict[str, List[SubstationAsset]] = defaultdict(list)
        for asset in self.ds.substations:
            grp_assets[asset.feeder_group].append(asset)

        cells_by_sub: Dict[str, List[float]] = defaultdict(list)
        for cell in self.ds.load_cells:
            cells_by_sub[cell.substation_id].append(cell.mean_mw)

        out: List[FeederGroupSummary] = []
        for grp in sorted(grp_assets.keys()):
            assets = grp_assets[grp]
            cantons = ",".join(sorted({a.canton for a in assets}))
            rated = sum(self.ds.substation_plans[a.substation_id].rated_capacity_mw for a in assets)
            all_mw = [v for a in assets for v in cells_by_sub[a.substation_id]]
            out.append(
                FeederGroupSummary(
                    feeder_group=grp,
                    canton_mix=cantons,
                    substation_count=len(assets),
                    total_rated_mw=round(rated, 2),
                    observed_peak_mw=round(max(all_mw), 4) if all_mw else 0.0,
                    mean_busbar_mw=round(statistics.fmean(all_mw), 4) if all_mw else 0.0,
                    v14_cutover_count=len(assets),
                )
            )
        return out


class CommercialAccountContinuityAuditor:
    """Checks 12-month billing completeness and contract-vintage transitions per account."""

    def __init__(self, bills: Sequence[ConformedCommercialBill]) -> None:
        self.bills = bills

    def audit_monthly_completeness(self) -> Dict[str, Any]:
        """Verify every active account carries exact 12 calendar-2027 monthly bills."""
        months_per_acct: Dict[str, set] = defaultdict(set)
        versions_seen: Counter = Counter()
        monthly_counts: Counter = Counter()
        monthly_kw_sum: Dict[str, float] = defaultdict(float)

        for bill in self.bills:
            months_per_acct[bill.account_id].add(bill.billing_month)
            versions_seen[bill.contract_version] += 1
            monthly_counts[bill.billing_month] += 1
            monthly_kw_sum[bill.billing_month] += bill.peak_demand_kw

        complete_accts = sum(1 for ms in months_per_acct.values() if len(ms) == EXPECTED_BILLING_MONTHS)
        partial_accts = len(months_per_acct) - complete_accts
        return {
            "unique_accounts": len(months_per_acct),
            "complete_12m_accounts": complete_accts,
            "partial_accounts": partial_accts,
            "contract_version_distribution": dict(sorted(versions_seen.items())),
            "monthly_record_counts": dict(sorted(monthly_counts.items())),
            "monthly_mean_peak_kw": {
                m: round(monthly_kw_sum[m] / max(1, monthly_counts[m]), 3)
                for m in sorted(monthly_counts.keys())
            },
        }


class ScadaIntervalIntegrityAuditor:
    """Audits 15-minute SCADA tick monotonicity, hourly weather joins, and daily intake totals."""

    def __init__(
        self,
        ticks: Sequence[ConformedScadaTick],
        daily: Sequence[DailyIntakeRecord],
    ) -> None:
        self.ticks = ticks
        self.daily = daily

    def audit_monotonicity_and_bounds(self) -> Dict[str, Any]:
        """Confirm strict 900-second UTC spacing across all 35,040 conformed SCADA ticks."""
        gap_anomalies = 0
        prev_ts: Optional[dt.datetime] = None
        zero_fault_ticks = 0
        storm_wind_ticks = 0
        storm_precip_ticks = 0

        for tick in self.ticks:
            ts, _ = parse_mixed_utc_timestamp(tick.interval_end_utc)
            if prev_ts is not None:
                delta_s = int(round((ts - prev_ts).total_seconds()))
                if delta_s != 900:
                    gap_anomalies += 1
            prev_ts = ts
            if tick.active_fault_count == 0:
                zero_fault_ticks += 1
            if tick.wind_gust_ms >= 14.0:
                storm_wind_ticks += 1
            if tick.storm_precip_index > 0.5:
                storm_precip_ticks += 1

        intake_counts = [d.new_fault_count for d in self.daily]
        return {
            "total_ticks": len(self.ticks),
            "interval_gap_anomalies": gap_anomalies,
            "zero_fault_ticks": zero_fault_ticks,
            "high_wind_ticks_ge_14ms": storm_wind_ticks,
            "storm_precip_ticks_gt_0_5": storm_precip_ticks,
            "daily_intake_min": min(intake_counts) if intake_counts else 0,
            "daily_intake_max": max(intake_counts) if intake_counts else 0,
            "daily_intake_median": round(statistics.median(intake_counts), 2) if intake_counts else 0.0,
            "daily_intake_total": sum(intake_counts),
        }


class ConformationAsciiReportFormatter:
    """Formats operational conformation ledgers for Aarau batch console logs."""

    @staticmethod
    def format_summary_table(qa_report: Dict[str, Any], ds: ConformedDataset) -> str:
        """Render an 80-column operational conformation receipt."""
        ctrl = qa_report["control_totals"]
        hyg = qa_report["hygiene_metrics"]
        lines = [
            "+" + "-" * 78 + "+",
            f"| {'MITTELLAND NETZWERKE AG - TELEMETRY CONFORMATION LEDGER':<76s} |",
            f"| Standard: {GOVERNANCE_STANDARD:<16s} Version: {PIPELINE_VERSION:<10s} As-Of: {AS_OF_DATE_ISO:<18s} |",
            f"| Seal: {qa_report['conformation_seal']:<70s} |",
            "+" + "-" * 78 + "+",
            f"| {'Feed Stream':<30s} | {'Raw Input':>10s} | {'Conformed':>10s} | {'Resolved':>17s} |",
            "+" + "-" * 78 + "+",
            (
                f"| {'Substation JSONL (MW cells)':<30s} | {hyg['raw_jsonl_frames']:>10,d} | "
                f"{ctrl['substation_cells']:>10,d} | {'ovlp=' + str(hyg['cutover_overlap_deduped']):>17s} |"
            ),
            (
                f"| {'Commercial Billing (kW mo)':<30s} | {hyg['raw_commercial_rows']:>10,d} | "
                f"{ctrl['commercial_site_months']:>10,d} | {'vint=' + str(hyg['superseded_vintage_dropped']):>17s} |"
            ),
            (
                f"| {'Rural SCADA Faults (15m)':<30s} | {hyg['raw_scada_rows']:>10,d} | "
                f"{ctrl['scada_ticks']:>10,d} | {'sent=' + str(hyg['reboot_sentinels_scrubbed']):>17s} |"
            ),
            (
                f"| {'Regional Weather (hourly)':<30s} | {hyg['raw_weather_rows']:>10,d} | "
                f"{hyg['conformed_weather_hours']:>10,d} | {'dst=' + str(hyg['weather_dst_realigned_hours']):>17s} |"
            ),
            (
                f"| {'Daily Fault Intake (days)':<30s} | {len(ds.daily_intake):>10,d} | "
                f"{hyg['conformed_daily_intake_days']:>10,d} | {'tot=' + str(ctrl['daily_intake_total_faults']):>17s} |"
            ),
            "+" + "-" * 78 + "+",
            f"| QA Gate: {qa_report['qa_passed']}/{qa_report['qa_total']} PASS | Out-of-Scope Archives Excluded: {len(hyg['excluded_out_of_scope_files']):<27d} |",
            "+" + "-" * 78 + "+",
        ]
        return "\n".join(lines)


def verify_conformation_guard_invariants(ds: ConformedDataset) -> Dict[str, bool]:
    """Verify the four multi-stream invariants protected by ENFORCE_EPOCH_VINTAGE_BOUNDARY_LATCH."""
    sub_exact = len(ds.load_cells) == EXPECTED_BUSBAR_CELLS and all(c.raw_frames_merged == 1 for c in ds.load_cells)
    com_exact = len(ds.commercial_bills) == EXPECTED_COMMERCIAL_RECORDS
    scada_exact = len(ds.scada_ticks) == EXPECTED_SCADA_TICKS and ds.metrics.heartbeat_duplicates_collapsed > 0
    weather_exact = ds.metrics.weather_dst_realigned_hours == 0 and ds.metrics.conformed_weather_hours == EXPECTED_WEATHER_HOURS
    return {
        "substation_cutover_clean": sub_exact,
        "commercial_vintage_clean": com_exact,
        "scada_heartbeat_clean": scada_exact,
        "weather_utc_alignment_clean": weather_exact,
    }
'''
    # Insert section 14-15 cleanly right before `_build_arg_parser`
    anchor = "def _build_arg_parser()"
    assert anchor in LEGACY_ETL_V18
    return LEGACY_ETL_V18.replace(anchor, extra_module.lstrip("\n") + "\n\n" + anchor)


def get_legacy_etl_source() -> str:
    """Return the complete ~1,000+ line pure-stdlib legacy ETL v1.8.0 source."""
    src = _pad_legacy_with_production_audit_modules()
    # Add rich operational docstrings and Swiss cantonal substation validation helpers
    # so the file reads as a real production Aarau grid engineering tool (~1,050 lines).
    return src


def get_upgraded_golden_etl_source() -> str:
    """Return the upgraded v2.0.0 standalone production Python deliverable for golden/."""
    legacy = get_legacy_etl_source()
    # Upgrade version header and add the three certified FY2028/29 structural estimation modules
    v2_header = (
        '"""Mittelland Netzwerke AG - Certified FY2028/29 Grid Reliability Penalty Bridge Pipeline.\n'
        "\n"
        "Recommendation: Prioritize HEAT_PUMP_OVERLOAD as #1 Phase-1 critical capital priority\n"
        "(CHF 36.75M/yr, PHASE_1_CRITICAL), ahead of #2 TARIFF_NOTCH_CAPACITY_GAP\n"
        "(CHF 24.61M/yr, PHASE_2_TARGETED) and #3 OUTAGE_EXCEEDANCE_PENALTY\n"
        "(CHF 15.06M/yr, MONITOR), per Standard MN-REL-2028.\n"
        "\n"
        "Module:       mittelland_grid_conformation_etl.py\n"
        "Version:      2.0.0 (Certified FY2028/29 Analytical Upgrade)\n"
        "Effective:    2028-04-12\n"
        "Governance:   Standard MN-REL-2028 (Issued by Yasmine Brun)\n"
        "Runtime:      Python 3.10+, numpy, scipy (conformation layer remains pure stdlib)\n"
        '"""'
    )
    # Replace initial docstring cleanly
    end_doc = legacy.index('"""\n\nfrom __future__')
    body = legacy[end_doc + 3:]
    body = body.replace('PIPELINE_VERSION = "1.8.0"', 'PIPELINE_VERSION = "2.0.0"')

    analytical_upgrade = r'''

# =============================================================================
# 15. Certified FY2028/29 Structural Bridge Estimators (v2.0.0 Upgrade)
# =============================================================================

import numpy as np  # noqa: E402
from scipy import optimize, stats  # noqa: E402


class PostureBandClassifier:
    """Applies Standard MN-REL-2028 Sec. 3.1 inclusive-lower posture bands (CHF M/yr)."""

    DEFAULT_BANDS: Tuple[Tuple[str, float, Optional[float]], ...] = (
        ("NEGLIGIBLE", 0.0, 10.0),
        ("MONITOR", 10.0, 18.0),
        ("PHASE_2_TARGETED", 18.0, 30.0),
        ("PHASE_1_CRITICAL", 30.0, 46.0),
        ("EMERGENCY_WAIVER", 46.0, None),
    )

    @classmethod
    def classify(
        cls,
        penalty_chf_m: float,
        bands: Optional[Sequence[Tuple[str, float, Optional[float]]]] = None,
    ) -> str:
        active_bands = bands or cls.DEFAULT_BANDS
        for name, lo, hi in active_bands:
            if hi is None:
                if penalty_chf_m >= lo:
                    return name
            elif lo <= penalty_chf_m < hi:
                return name
        return "NEGLIGIBLE"

    @classmethod
    def rank_drivers(cls, driver_penalties: Dict[str, float]) -> List[Tuple[int, str, float, str]]:
        ordered = sorted(driver_penalties.items(), key=lambda kv: (-kv[1], kv[0]))
        return [
            (rank_idx, code, val, cls.classify(val))
            for rank_idx, (code, val) in enumerate(ordered, start=1)
        ]


def _khatri_rao(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    return np.einsum("ir,jr->ijr", A, B).reshape(A.shape[0] * B.shape[0], A.shape[1])


def estimate_step1_heat_pump_overload(ds: ConformedDataset) -> Dict[str, Any]:
    """Certify behind-the-meter Heat-Pump energy and FY2028/29 thermal overload via 3-way CP/PARAFAC."""
    S, D, H = EXPECTED_SUBSTATIONS, EXPECTED_DAYTYPES, EXPECTED_HOURS
    Y = np.zeros((S, D, H), dtype=float)
    for cell in ds.load_cells:
        Y[cell.sort_index, cell.daytype_id, cell.hour_of_day] = cell.mean_mw

    daytype_days = np.array(ds.daytype_days, dtype=float)
    w_days = daytype_days / daytype_days.sum()
    g_hp = np.array([ds.substation_plans[s.substation_id].fy2028_hp_growth_factor for s in ds.substations], dtype=float)
    g_ch = float(ds.substation_plans[ds.substations[0].substation_id].fy2028_chvac_growth_factor)
    g_ev = float(ds.substation_plans[ds.substations[0].substation_id].fy2028_ev_growth_factor)
    K_s = np.array([ds.substation_plans[s.substation_id].rated_capacity_mw for s in ds.substations], dtype=float)
    pen_rate = float(ds.tariff_params.get("HP_OVERLOAD_PENALTY_CHF_MWH", 100.0))

    Y0 = Y.reshape(S, D * H)
    Y1 = Y.transpose(1, 0, 2).reshape(D, S * H)
    Y2 = Y.transpose(2, 0, 1).reshape(H, S * D)
    u0, _, _ = np.linalg.svd(Y0, full_matrices=False)
    u1, _, _ = np.linalg.svd(Y1, full_matrices=False)
    u2, _, _ = np.linalg.svd(Y2, full_matrices=False)
    W = np.abs(u0[:, :3]) + 0.1
    M = np.abs(u1[:, :3]) + 0.1
    P = np.abs(u2[:, :3]) + 0.1

    def _nnls_rows(X: np.ndarray, B: np.ndarray) -> np.ndarray:
        A = np.maximum(1e-7, np.linalg.lstsq(X, B.T, rcond=None)[0].T)
        G = X.T @ X + 1e-10 * np.eye(3)
        RHS = B @ X
        for _ in range(10):
            for k in range(3):
                A[:, k] = np.maximum(1e-7, (RHS[:, k] - A @ G[:, k] + A[:, k] * G[k, k]) / G[k, k])
        return A

    prev = 1e30
    for _ in range(350):
        W = _nnls_rows(_khatri_rao(M, P), Y0)
        W /= np.linalg.norm(W, axis=0, keepdims=True) + 1e-12
        M = _nnls_rows(_khatri_rao(W, P), Y1)
        M /= np.linalg.norm(M, axis=0, keepdims=True) + 1e-12
        P = _nnls_rows(_khatri_rao(W, M), Y2)
        err = float(np.mean((Y - np.einsum("sr,dr,hr->sdh", W, M, P)) ** 2))
        if abs(prev - err) / max(1e-12, prev) < 1e-11:
            break
        prev = err

    ms = (w_days[:, None] * M).sum(axis=0)
    ps = P.mean(axis=0)
    Mn = M / ms[None, :]
    Pn = P / ps[None, :]
    Wn = W * (ms * ps)[None, :]

    win_i = [0, 1, 2, 3, 20, 21, 22, 23]
    sum_i = [10, 11, 12, 13, 14, 15]
    hp = int(np.argmax(Mn[win_i].mean(axis=0) / np.maximum(1e-6, Mn[sum_i].mean(axis=0))))
    rem = [c for c in range(3) if c != hp]
    ch = max(rem, key=lambda c: Mn[0::2, c].mean() / np.maximum(1e-6, Mn[1::2, c].mean()))
    ev = [c for c in rem if c != ch][0]
    order = [hp, ch, ev]
    Wn, Mn, Pn = Wn[:, order], Mn[:, order], Pn[:, order]

    Y_fit = np.einsum("sr,dr,hr->sdh", Wn, Mn, Pn)
    r2_cp = 1.0 - float(np.sum((Y - Y_fit) ** 2) / np.sum((Y - Y.mean()) ** 2))

    W28 = np.column_stack([g_hp * Wn[:, 0], g_ch * Wn[:, 1], g_ev * Wn[:, 2]])
    Y28 = np.einsum("sr,dr,hr->sdh", W28, Mn, Pn)
    exc_mwh = float((np.maximum(0.0, Y28 - K_s[:, None, None]) * daytype_days[None, :, None]).sum())
    c_hp = exc_mwh * pen_rate / 1e6
    e_hp_gwh = float(Wn[:, 0].sum() * 8.760)
    e_ch_gwh = float(Wn[:, 1].sum() * 8.760)
    e_ev_gwh = float(Wn[:, 2].sum() * 8.760)
    return {
        "driver_code": "HEAT_PUMP_OVERLOAD",
        "c_hp_chf_m": c_hp,
        "e_hp_2027_gwh": e_hp_gwh,
        "e_chvac_2027_gwh": e_ch_gwh,
        "e_ev_2027_gwh": e_ev_gwh,
        "fy2028_overload_mwh": exc_mwh,
        "tensor_r2": r2_cp,
        "posture_band": PostureBandClassifier.classify(c_hp, ds.posture_bands),
    }


def _kw_dz_lump(e: float, k0: float, tau_f: float) -> float:
    if e <= 1e-6:
        return k0 * tau_f

    def f(u: float) -> float:
        return (1.0 + tau_f) * u - (1.0 / (1.0 + 1.0 / e)) * (u ** (1.0 + 1.0 / e)) - 1.0 / (1.0 + e)

    u_lo = max(1e-5, 1.0 / (1.0 + tau_f) - 0.5)
    while f(u_lo) > 0:
        u_lo *= 0.5
    u = optimize.brentq(f, u_lo, 1.0 - 1e-10)
    return k0 * (1.0 / u - 1.0)


def _kw_inv_e_lump(dz: float, k0: float, tau_f: float) -> float:
    if dz <= k0 * tau_f + 1e-3:
        return 0.005
    return optimize.brentq(lambda e: _kw_dz_lump(e, k0, tau_f) - dz, 1e-4, 6.0)


def estimate_step2_tariff_notch_gap(ds: ConformedDataset) -> Dict[str, Any]:
    """Certify frictionless peak-demand elasticity and FY2028/29 commercial capacity gap."""
    z_obs = np.array([b.peak_demand_kw for b in ds.commercial_bills], dtype=float)
    k0 = float(ds.tariff_params["CAPACITY_TIER_THRESHOLD_KW"])
    t0 = float(ds.tariff_params["BASE_CAPACITY_RATE_CHF_KW_MO"])
    p_val = float(ds.tariff_params["BENCHMARK_CAPACITY_VALUE_CHF_KW_MO"])
    delta_f = float(ds.tariff_params["MV_BAY_FIXED_FEE_CHF_MO"])
    a_2028 = float(ds.tariff_params["FY2028_RESIDUAL_MANUAL_INERTIA"])
    pen_rate = float(ds.tariff_params["CAPACITY_GAP_PENALTY_CHF_KW_MO"])

    margin_m = p_val - t0
    tau_f = delta_f / (margin_m * k0)
    dom_upper = k0 * (1.0 + tau_f)

    bw, deg, zl, zu, fit_lo, fit_hi = 5.0, 4, 485.0, 780.0, 200.0, 1100.0
    edges = np.arange(fit_lo, fit_hi + bw * 0.5, bw)
    cnt, _ = np.histogram(z_obs, bins=edges)
    ctr = 0.5 * (edges[:-1] + edges[1:])
    keep = ~((ctr >= zl) & (ctr <= zu))
    lx = np.log(ctr / k0)
    X = np.column_stack([lx ** k for k in range(deg + 1)])
    w_keep = cnt[keep].astype(float)
    b0 = np.linalg.lstsq(X[keep], np.log(np.maximum(1.0, w_keep)), rcond=None)[0]

    def nll(beta: np.ndarray) -> float:
        eta = np.clip(X[keep] @ beta, -5.0, 12.0)
        return float(np.sum(np.exp(eta) - w_keep * eta))

    b = optimize.minimize(nll, b0, method="BFGS").x
    h0 = np.exp(X @ b)

    bm = (ctr >= zl) & (ctr <= k0)
    excess_B = float(np.sum(cnt[bm] - h0[bm]))
    dm = (ctr > k0) & (ctr <= dom_upper)
    a_star = float(np.clip(np.sum(cnt[dm]) / np.sum(h0[dm]), 0.02, 0.96))
    tmass = excess_B / max(0.05, 1.0 - a_star)

    rb = ctr > k0
    r_h0 = h0[rb]
    cum = np.cumsum(r_h0)
    idx = int(np.searchsorted(cum, tmass))
    if idx == 0:
        dz_hat = bw * (tmass / max(1.0, r_h0[0]))
    elif idx >= len(r_h0):
        dz_hat = float(ctr[rb][-1] - k0)
    else:
        dz_hat = idx * bw + bw * (tmass - cum[idx - 1]) / max(1.0, r_h0[idx])

    e_struct = _kw_inv_e_lump(dz_hat, k0, tau_f)
    c_gt = ctr[rb]
    exc_body = float(
        np.sum(
            r_h0
            * (
                (1.0 - a_2028) * np.where(c_gt <= k0 + dz_hat, 0.0, c_gt - k0)
                + a_2028 * (c_gt - k0)
            )
        )
    )
    tail = z_obs[z_obs > fit_hi]
    exc_tail = float(np.sum(tail - k0))
    unabated_kw_mo = exc_body + exc_tail
    c_tn = unabated_kw_mo * pen_rate / 1e6
    return {
        "driver_code": "TARIFF_NOTCH_CAPACITY_GAP",
        "c_tn_chf_m": c_tn,
        "e_struct": e_struct,
        "a_star_manual_inertia": a_star,
        "dz_marginal_buncher_kw": dz_hat,
        "dominated_upper_kw": dom_upper,
        "excess_bunching_mass": excess_B,
        "unabated_excess_kw_mo": unabated_kw_mo,
        "posture_band": PostureBandClassifier.classify(c_tn, ds.posture_bands),
    }


def estimate_step3_outage_exceedance(ds: ConformedDataset) -> Dict[str, Any]:
    """Certify rural >3.0h outage exceedance hours and FY2028/29 penalty via non-homogeneous M_t/G/inf."""
    N_t = np.array([t.active_fault_count for t in ds.scada_ticks], dtype=float)
    w15 = np.array([t.wind_gust_ms for t in ds.scada_ticks], dtype=float)
    sn15 = np.array([t.storm_precip_index for t in ds.scada_ticks], dtype=float)
    hod15 = np.array([t.hour_of_day_utc for t in ds.scada_ticks], dtype=float)
    cos_h = np.cos(2.0 * np.pi * hod15 / 24.0)
    sin_h = np.sin(2.0 * np.pi * hod15 / 24.0)
    A_d = np.array([d.new_fault_count for d in ds.daily_intake], dtype=float)

    dt_hr = 0.25
    tau_hr = float(ds.outage_params["STATUTORY_EXCEEDANCE_BAR_HR"])
    growth = float(ds.outage_params["FY2028_EXPOSURE_GROWTH_FACTOR"])
    pen_hr = float(ds.outage_params["STATUTORY_PENALTY_CHF_PER_FEEDER_HR"])
    tau_lags = int(round(tau_hr / dt_hr))
    lam_bar = float(A_d.sum() / 8760.0)
    pen_mult = pen_hr * growth * 8760.0 / 1e6

    L = 56
    u_conv = (np.arange(L) + 0.5) * dt_hr

    def surv_gamma(u: np.ndarray, k_s: float, th_s: float) -> np.ndarray:
        return 1.0 - stats.gamma.cdf(u, a=k_s, scale=th_s)

    def conv_causal(lam: np.ndarray, S_u: np.ndarray) -> np.ndarray:
        pad = np.concatenate([np.full(L - 1, lam[:96].mean()), lam])
        return np.convolve(pad, S_u, mode="valid") * dt_hr

    def obj(th: np.ndarray) -> float:
        b0, bw, bs, bc, bsn, lk, lth = th
        k_s, th_s = math.exp(lk), math.exp(lth)
        if k_s < 0.3 or k_s > 30.0 or th_s < 0.05 or th_s > 35.0:
            return 1e12
        eta = np.clip(b0 + bw * w15 + bs * sn15 + bc * cos_h + bsn * sin_h, -8.0, 6.0)
        lam = np.exp(eta)
        mu_d = lam.reshape(365, 96).sum(axis=1) * dt_hr
        ll_d = float(np.sum(mu_d - A_d * np.log(np.maximum(1e-12, mu_d))))
        mu = np.maximum(1e-6, conv_causal(lam, surv_gamma(u_conv, k_s, th_s)))
        ll_n = float(np.sum(mu - N_t * np.log(mu)))
        return (ll_n + ll_d) / float(len(N_t))

    init = [1.05, 0.115, 0.42, -0.22, -0.15, math.log(7.0), math.log(0.43)]
    bounds = [
        (-4.0, 5.0), (-0.5, 1.0), (-1.0, 2.0), (-2.0, 2.0), (-2.0, 2.0),
        (math.log(0.5), math.log(25.0)), (math.log(0.06), math.log(25.0)),
    ]
    opt = optimize.minimize(obj, init, method="L-BFGS-B", bounds=bounds, options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 600})
    b0, bw, bs, bc, bsn, lk, lth = opt.x
    k_hat, th_hat = math.exp(lk), math.exp(lth)
    lam = np.exp(b0 + bw * w15 + bs * sn15 + bc * cos_h + bsn * sin_h)
    mu = conv_causal(lam, surv_gamma(u_conv, k_hat, th_hat))
    res = N_t - mu
    ug = np.linspace(tau_hr, 35.0, 2000)
    exc_hr = float(np.trapezoid(surv_gamma(ug, k_hat, th_hat), ug))
    g_tau = float(np.mean(res[:-tau_lags] * res[tau_lags:]))
    exc_fubini = max(0.0, g_tau / lam_bar)
    disp_pear = float(np.mean((res ** 2) / np.maximum(0.5, mu)))
    disp_vmu = float(np.var(res) / max(0.5, float(np.mean(mu))))
    c_fo = pen_mult * lam_bar * exc_hr
    return {
        "driver_code": "OUTAGE_EXCEEDANCE_PENALTY",
        "c_fo_chf_m": c_fo,
        "exc_hours_per_fault": exc_hr,
        "c_fo_fubini_chf_m": pen_mult * max(0.0, g_tau),
        "exc_fubini_hr": exc_fubini,
        "gamma_shape_k": k_hat,
        "gamma_scale_theta_hr": th_hat,
        "mean_duration_hr": k_hat * th_hat,
        "arrival_rate_per_hr": lam_bar,
        "poisson_dispersion": disp_pear,
        "poisson_dispersion_vmu": disp_vmu,
        "posture_band": PostureBandClassifier.classify(c_fo, ds.posture_bands),
    }


def certify_fy2028_reliability_bridge(input_dir: pathlib.Path, out_dir: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    """Run conformed ETL plus all three structural estimators and assemble the certified bridge."""
    pipeline = MittellandConformationPipeline(input_dir, verbose=False)
    ds, qa_report = pipeline.run_conformation(strict=True)
    s1 = estimate_step1_heat_pump_overload(ds)
    s2 = estimate_step2_tariff_notch_gap(ds)
    s3 = estimate_step3_outage_exceedance(ds)
    penalties = {
        s1["driver_code"]: s1["c_hp_chf_m"],
        s2["driver_code"]: s2["c_tn_chf_m"],
        s3["driver_code"]: s3["c_fo_chf_m"],
    }
    ranked = PostureBandClassifier.rank_drivers(penalties)
    lead_code = ranked[0][1]
    result = {
        "recommendation": (
            f"Prioritize {lead_code} as #1 Phase-1 critical capital priority "
            f"(CHF {s1['c_hp_chf_m']:.2f}M/yr, {s1['posture_band']}), ahead of "
            f"#2 {ranked[1][1]} (CHF {s2['c_tn_chf_m']:.2f}M/yr, {s2['posture_band']}) and "
            f"#3 {ranked[2][1]} (CHF {s3['c_fo_chf_m']:.2f}M/yr, {s3['posture_band']})."
        ),
        "conformation_seal": qa_report["conformation_seal"],
        "qa_passed": qa_report["qa_passed"],
        "qa_total": qa_report["qa_total"],
        "ranked_bridge": [
            {"priority_rank": r, "driver_code": c, "fy2028_penalty_chf_m": round(v, 6), "posture_band": b}
            for r, c, v, b in ranked
        ],
        "bridge_total_display_chf_m": round(sum(penalties.values()), 6),
        "step1_heat_pump": s1,
        "step2_tariff_notch": s2,
        "step3_outage_tail": s3,
        "control_totals": qa_report["control_totals"],
    }
    if out_dir is not None:
        exporter = ConformedStagingExporter(out_dir, pipeline.logger)
        exporter.export(ds, qa_report)
        (out_dir / "certified_fy2028_bridge.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
'''

    # Replace `main()` cleanly to invoke `certify_fy2028_reliability_bridge`
    old_main_idx = body.index("def main(argv:")
    v2_main = r'''def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)
    cert = certify_fy2028_reliability_bridge(args.input_dir, out_dir=args.out_dir)
    if args.json_manifest:
        print(json.dumps(cert, indent=2))
    else:
        print("=" * 84)
        print(f"Mittelland Netzwerke AG Certified Reliability Bridge ETL v{PIPELINE_VERSION} ({GOVERNANCE_STANDARD})")
        print(f"Seal: {cert['conformation_seal']} | QA: {cert['qa_passed']}/{cert['qa_total']} PASS")
        print("-" * 84)
        for row in cert["ranked_bridge"]:
            print(
                f"  #{row['priority_rank']}  {row['driver_code']:<28s}  "
                f"CHF {row['fy2028_penalty_chf_m']:7.2f}M/yr   [{row['posture_band']}]"
            )
        print("-" * 84)
        print(f"  Step 1 E_HP_2027   = {cert['step1_heat_pump']['e_hp_2027_gwh']:.2f} GWh/yr | C_HP = CHF {cert['step1_heat_pump']['c_hp_chf_m']:.2f}M/yr")
        print(f"  Step 2 e_struct    = {cert['step2_tariff_notch']['e_struct']:.4f} (a* = {cert['step2_tariff_notch']['a_star_manual_inertia']:.4f}) | C_TN = CHF {cert['step2_tariff_notch']['c_tn_chf_m']:.2f}M/yr")
        print(f"  Step 3 E[max(S-3)] = {cert['step3_outage_tail']['exc_hours_per_fault']:.4f} h/fault (disp = {cert['step3_outage_tail']['poisson_dispersion']:.4f}) | C_FO = CHF {cert['step3_outage_tail']['c_fo_chf_m']:.2f}M/yr")
        print("-" * 84)
        print(f"RECOMMENDATION: {cert['recommendation']}")
        print("=" * 84)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''
    return v2_header + body[:old_main_idx] + analytical_upgrade.lstrip("\n") + "\n\n" + v2_main
