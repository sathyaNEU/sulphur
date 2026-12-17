#!/usr/bin/env python3
"""Warta-Baltyk Sieci S.A. - Capacity Adequacy Operational Feed Conformation ETL.

Module:      warta_baltyk_capacity_conformation_etl.py
Version:     3.0.0 (Upgraded with FY2028/29 Adequacy Estimation)
Maintainer:  Tobiasz Syroka (Data Engineering Lead, Warta-Baltyk Sieci S.A.)
Reviewers:   Eryk Kaja (SCADA Integration), Gaja Macek (Market Operations IT)
Standard:    Standard WB-CAP-2028 (Pomerania and Wielkopolska Adequacy Zone)
Runtime:     Python 3.10+ standard library only (no external packages)

Operational Scope:
    Conforms closed Calendar-2027 multi-format operational archives for the
    Pomerania-Wielkopolska Adequacy Zone into repeatable staging tables and
    computes a SHA-256 conformation seal plus descriptive operational totals:
      1. Utility-scale 4-hour BESS SCADA dispatch logs (bess_storage_dispatch_2027.csv)
      2. High-voltage 110/220 kV topology and permitting cohort register
         (grid_asset_topology_2027.sqlite) paired with monthly nodal congestion
         settlement ledgers (nodal_congestion_settlements_2027.jsonl)
      3. Multi-firm wholesale day-ahead supply offers (wholesale_day_ahead_bids_2027.csv),
         hourly market clearing telemetry (hourly_market_clearing_2027.tsv), and
         daily commodity spot indices (gas_carbon_indices_2027.json)
      4. Europe/Warsaw calendar transitions (regional_calendar_2027.csv) and
         FY2028/29 capacity schedule parameters (wb_fy2028_capacity_plan.xlsx)

CLI Usage:
    python3 warta_baltyk_capacity_conformation_etl.py conform --input-dir . --out-dir ./staged
    python3 warta_baltyk_capacity_conformation_etl.py audit --input-dir .
    python3 warta_baltyk_capacity_conformation_etl.py seal --input-dir .
    python3 warta_baltyk_capacity_conformation_etl.py verify-schema --input-dir .
"""

from __future__ import annotations

import argparse
import collections
import csv
import dataclasses
import datetime as dt
import hashlib
import json
import logging
import math
import os
import re
import sqlite3
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo


# =============================================================================
# 1. PRODUCTION CONFIGURATION AND INTEGRITY LATCH
# =============================================================================

PIPELINE_VERSION = "2.3.0"
ORGANIZATION_NAME = "Warta-Baltyk Sieci S.A."
ADEQUACY_ZONE = "Pomerania-Wielkopolska"
STANDARD_REF = "Standard WB-CAP-2028"
CURRENCY_CODE = "PLN"
LOCAL_TIMEZONE_NAME = "Europe/Warsaw"
LOCAL_TZ = ZoneInfo(LOCAL_TIMEZONE_NAME)
UTC_TZ = dt.timezone.utc

# Active production boundary latch governing all three operational feed streams:
#   - BESS SCADA stream: enforces Europe/Warsaw offset-aware UTC indexing, drops
#     telemetry HEARTBEAT keep-alive frames, and normalizes kW readings to MW.
#   - Nodal congestion stream: retains closed FINAL settlement legs and excludes
#     PROVISIONAL_REVERSED mid-year tariff adjustment postings.
#   - Wholesale bid-stack stream: resolves intraday submission amendments by
#     retaining the highest submission_rev per (market_hour_id, participant, block).
ENFORCE_REVISION_DST_BOUNDARY_LATCH = True

EXPECTED_BESS_INSTALLATIONS = 5
EXPECTED_BESS_HOURS_PER_UNIT = 8760
EXPECTED_BESS_TOTAL_ROWS = EXPECTED_BESS_INSTALLATIONS * EXPECTED_BESS_HOURS_PER_UNIT
EXPECTED_SUBSTATIONS = 360
EXPECTED_COASTAL_HUBS = 6
EXPECTED_CANDIDATE_CORRIDORS = 72
EXPECTED_APPROVED_CORRIDORS = 18
EXPECTED_DEFERRED_CORRIDORS = 54
EXPECTED_MARKET_HOURS = 1200
EXPECTED_MARKET_DAYS = 150
EXPECTED_PARTICIPANTS = 7
EXPECTED_STRATEGIC_PARTICIPANTS = 2
EXPECTED_ACTIVE_BIDS = 60000
EXPECTED_CALENDAR_DAYS = 365

REQUIRED_INPUT_FILES = (
    "bess_storage_dispatch_2027.csv",
    "grid_asset_topology_2027.sqlite",
    "nodal_congestion_settlements_2027.jsonl",
    "wholesale_day_ahead_bids_2027.csv",
    "hourly_market_clearing_2027.tsv",
    "gas_carbon_indices_2027.json",
    "regional_calendar_2027.csv",
    "wb_fy2028_capacity_plan.xlsx",
)

SQLITE_REQUIRED_TABLES = (
    "bess_installations",
    "substations_hv",
    "base_lines_110kv",
    "coastal_landing_hubs",
    "interconnection_queue_2024_2026",
    "generating_units",
)

XLSX_REQUIRED_SHEETS = (
    "BESS_Storage_Specs",
    "FY2028_Grid_Access_Plan",
    "FY2028_Thermal_Forwards",
    "Statutory_Gate_Bands",
)

BESS_REQUIRED_COLUMNS = (
    "bess_id",
    "local_timestamp_warsaw",
    "utc_hour_index",
    "record_kind",
    "unit_code",
    "day_ahead_price_pln_mwh",
    "charge_power_raw",
    "discharge_power_raw",
    "soc_mwh",
    "scada_block_id",
)

BID_REQUIRED_COLUMNS = (
    "market_hour_id",
    "participant_code",
    "block_no",
    "submission_rev",
    "submitted_at_utc",
    "block_utilization_frac",
    "offer_price_pln_mwh",
    "offer_mw",
)

CLEARING_REQUIRED_COLUMNS = (
    "market_hour_id",
    "day_id",
    "trade_date",
    "utc_timestamp",
    "system_load_mw",
    "clearing_price_pln_mwh",
    "baltic_wind_index",
    "strat_base_mw_north",
    "strat_base_mw_west",
)

CALENDAR_REQUIRED_COLUMNS = (
    "calendar_date",
    "day_of_week",
    "warsaw_utc_offset_hours",
    "dst_shift_type",
    "is_peak_market_day",
    "day_id",
)

STRATEGIC_CODES = ("GEN-NORTH", "GEN-WEST")
RIVAL_CODES = ("GEN-RIV1", "GEN-RIV2", "GEN-RIV3", "GEN-RIV4", "GEN-RIV5")


# =============================================================================
# 2. DATA STRUCTURES FOR CONFORMED ENTITIES AND AUDIT TELEMETRY
# =============================================================================

@dataclasses.dataclass(frozen=True)
class CalendarDayRecord:
    calendar_date: str
    day_of_week: int
    warsaw_utc_offset_hours: int
    dst_shift_type: str
    is_peak_market_day: int
    day_id: str


@dataclasses.dataclass(frozen=True)
class BessAssetSpec:
    bess_id: str
    site_name: str
    voivodeship: str
    emax_mwh: float
    pmax_mw: float
    eta_c: float
    eta_d: float
    soc_mid_frac: float
    commissioned_year: int


@dataclasses.dataclass(frozen=True)
class BessHourlyRecord:
    bess_id: str
    utc_hour_index: int
    utc_timestamp: str
    warsaw_timestamp: str
    day_ahead_price_pln_mwh: float
    charge_mw: float
    discharge_mw: float
    soc_mwh: float
    scada_block_id: int
    source_unit_code: str


@dataclasses.dataclass(frozen=True)
class SubstationRecord:
    substation_id: str
    node_idx: int
    station_name: str
    region_code: int
    x_km: float
    y_km: float
    init_load_mw: float
    industrial_share: float
    voltage_kv: int


@dataclasses.dataclass(frozen=True)
class BaseLineRecord:
    line_id: str
    from_substation: str
    to_substation: str
    reactance_ohm: float
    voltage_kv: int
    commissioned_year: int


@dataclasses.dataclass(frozen=True)
class CoastalHubRecord:
    hub_id: str
    substation_id: str
    hub_name: str
    landing_capacity_mw: float


@dataclasses.dataclass(frozen=True)
class CorridorCandidateRecord:
    corridor_id: str
    from_substation: str
    to_substation: str
    reactance_ohm: float
    voltage_kv: int
    lottery_cohort: str
    lottery_status: str


@dataclasses.dataclass(frozen=True)
class ParticipantRecord:
    participant_code: str
    operator_name: str
    portfolio_class: str
    n_offer_blocks: int
    nominal_block_mw: float
    technology_group: str


@dataclasses.dataclass(frozen=True)
class NodalSettlementSummary:
    substation_id: str
    final_legs_count: int
    reversed_legs_dropped: int
    annual_congestion_delta_pln_kw_yr: float
    min_monthly_leg: float
    max_monthly_leg: float


@dataclasses.dataclass(frozen=True)
class MarketClearingRecord:
    market_hour_id: str
    hour_index: int
    day_id: str
    trade_date: str
    utc_timestamp: str
    system_load_mw: float
    clearing_price_pln_mwh: float
    baltic_wind_index: float
    strat_base_mw_north: float
    strat_base_mw_west: float


@dataclasses.dataclass(frozen=True)
class CommodityDayRecord:
    day_id: str
    trade_date: str
    ttf_gas_pln_mwh_th: float
    eu_ets_co2_pln_t: float


@dataclasses.dataclass(frozen=True)
class WholesaleBidRecord:
    market_hour_id: str
    participant_code: str
    block_no: int
    submission_rev: int
    submitted_at_utc: str
    block_utilization_frac: float
    offer_price_pln_mwh: float
    offer_mw: float


@dataclasses.dataclass
class StreamAuditCounters:
    stream_name: str
    raw_rows_read: int = 0
    conformed_rows_kept: int = 0
    filtered_non_active: int = 0
    superseded_revisions_dropped: int = 0
    unit_conversions_applied: int = 0
    dst_boundary_hours_resolved: int = 0
    validation_warnings: List[str] = dataclasses.field(default_factory=list)
    validation_errors: List[str] = dataclasses.field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "stream_name": self.stream_name,
            "raw_rows_read": self.raw_rows_read,
            "conformed_rows_kept": self.conformed_rows_kept,
            "filtered_non_active": self.filtered_non_active,
            "superseded_revisions_dropped": self.superseded_revisions_dropped,
            "unit_conversions_applied": self.unit_conversions_applied,
            "dst_boundary_hours_resolved": self.dst_boundary_hours_resolved,
            "validation_warnings": list(self.validation_warnings),
            "validation_errors": list(self.validation_errors),
        }


@dataclasses.dataclass
class CapacityPlanParameters:
    bess_specs_rows: List[Dict[str, Any]]
    grid_access_plan: Dict[str, float]
    grid_plan_constants: Dict[str, float]
    thermal_forward_constants: Dict[str, float]
    gate_band_rows: List[Dict[str, Any]]


@dataclasses.dataclass
class ConformationBundle:
    calendar_days: List[CalendarDayRecord]
    bess_assets: Dict[str, BessAssetSpec]
    bess_hourly: List[BessHourlyRecord]
    substations: Dict[str, SubstationRecord]
    base_lines: List[BaseLineRecord]
    coastal_hubs: List[CoastalHubRecord]
    candidate_corridors: List[CorridorCandidateRecord]
    participants: Dict[str, ParticipantRecord]
    nodal_settlements: Dict[str, NodalSettlementSummary]
    market_clearing: List[MarketClearingRecord]
    commodity_days: Dict[str, CommodityDayRecord]
    active_bids: List[WholesaleBidRecord]
    capacity_plan: CapacityPlanParameters
    audits: Dict[str, StreamAuditCounters]
    conformation_seal: str
    latch_active: bool


# =============================================================================
# 3. LOGGING AND PARSING UTILITIES
# =============================================================================

def configure_logger(verbose: bool = False) -> logging.Logger:
    logger = logging.getLogger("warta_baltyk_etl")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        fmt = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    return logger


def parse_euro_float(raw_value: str, field_name: str = "") -> float:
    """Parse European comma-decimal or standard dot-decimal floating-point string."""
    cleaned = raw_value.strip().replace(" ", "").replace("\u00a0", "")
    if not cleaned:
        raise ValueError(f"Empty numeric token for field {field_name!r}")
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")
    val = float(cleaned)
    if not math.isfinite(val):
        raise ValueError(f"Non-finite numeric value {raw_value!r} for field {field_name!r}")
    return val


def parse_warsaw_timestamp_to_utc(raw_ts: str, enforce_offset: bool = True) -> dt.datetime:
    """Parse an ISO-8601 Europe/Warsaw timestamp into UTC datetime.

    When enforce_offset is True, explicit CET (+01:00) and CEST (+02:00) offsets
    are respected so spring-forward and autumn-back DST hours map cleanly to
    unique UTC epochs. When enforce_offset is False, offset suffixes are stripped
    and interpreted as fixed CET (+01:00), causing DST fold collisions.
    """
    token = raw_ts.strip()
    if enforce_offset:
        parsed = dt.datetime.fromisoformat(token)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=LOCAL_TZ)
        return parsed.astimezone(UTC_TZ)
    base_part = re.sub(r"([+-]\d{2}:\d{2}|Z)$", "", token)
    wall_dt = dt.datetime.fromisoformat(base_part)
    return wall_dt.replace(tzinfo=dt.timezone(dt.timedelta(hours=1))).astimezone(UTC_TZ)


def extract_market_hour_number(market_hour_id: str) -> int:
    match = re.fullmatch(r"MKT-2027-(\d{4})", market_hour_id.strip())
    if not match:
        raise ValueError(f"Unrecognized market_hour_id format: {market_hour_id!r}")
    return int(match.group(1)) - 1


def extract_substation_index(substation_id: str) -> int:
    match = re.fullmatch(r"SUB-(\d{3})", substation_id.strip())
    if not match:
        raise ValueError(f"Unrecognized substation_id format: {substation_id!r}")
    return int(match.group(1)) - 1


def extract_bess_index(bess_id: str) -> int:
    match = re.fullmatch(r"BESS-(\d{2})", bess_id.strip())
    if not match:
        raise ValueError(f"Unrecognized bess_id format: {bess_id!r}")
    return int(match.group(1)) - 1


def safe_mean(values: Sequence[float]) -> float:
    return float(sum(values) / len(values)) if values else 0.0


def safe_stdev(values: Sequence[float]) -> float:
    if len(values) < 2:
        return 0.0
    return float(statistics.stdev(values))


def quantile_sorted(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    if q <= 0.0:
        return float(sorted_vals[0])
    if q >= 1.0:
        return float(sorted_vals[-1])
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(sorted_vals[lo])
    frac = pos - lo
    return float(sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac)


# =============================================================================
# 4. PURE-STDLIB OOXML WORKBOOK READER (wb_fy2028_capacity_plan.xlsx)
# =============================================================================

_OOXML_MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_OOXML_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _excel_col_to_index(cell_ref: str) -> int:
    letters = "".join(ch for ch in cell_ref if ch.isalpha()).upper()
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def _parse_shared_strings(zf: zipfile.ZipFile) -> List[str]:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    strings: List[str] = []
    for si in root.findall(f"{{{_OOXML_MAIN_NS}}}si"):
        chunks: List[str] = []
        for t_node in si.iter(f"{{{_OOXML_MAIN_NS}}}t"):
            chunks.append(t_node.text or "")
        strings.append("".join(chunks))
    return strings


def _parse_workbook_sheet_map(zf: zipfile.ZipFile) -> List[Tuple[str, str]]:
    wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
    rel_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    rel_map: Dict[str, str] = {}
    for rel in rel_root:
        rid = rel.attrib.get("Id", "")
        target = rel.attrib.get("Target", "")
        if rid and target:
            target = target.lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            rel_map[rid] = target
    sheets: List[Tuple[str, str]] = []
    for sheet in wb_root.findall(f".//{{{_OOXML_MAIN_NS}}}sheet"):
        name = sheet.attrib.get("name", "")
        rid = sheet.attrib.get(f"{{{_OOXML_REL_NS}}}id", "")
        if name and rid in rel_map:
            sheets.append((name, rel_map[rid]))
    return sheets


def read_xlsx_sheet_rows(xlsx_path: Path) -> Dict[str, List[List[Any]]]:
    """Read all worksheets from an OOXML .xlsx file using pure Python stdlib."""
    out: Dict[str, List[List[Any]]] = {}
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared = _parse_shared_strings(zf)
        sheet_map = _parse_workbook_sheet_map(zf)
        for sheet_name, part_path in sheet_map:
            if part_path not in zf.namelist():
                continue
            root = ET.fromstring(zf.read(part_path))
            rows_parsed: List[List[Any]] = []
            for row_el in root.findall(f".//{{{_OOXML_MAIN_NS}}}sheetData/{{{_OOXML_MAIN_NS}}}row"):
                cells_map: Dict[int, Any] = {}
                max_col = -1
                for c_el in row_el.findall(f"{{{_OOXML_MAIN_NS}}}c"):
                    ref = c_el.attrib.get("r", "")
                    col_i = _excel_col_to_index(ref) if ref else (max_col + 1)
                    max_col = max(max_col, col_i)
                    c_type = c_el.attrib.get("t", "")
                    v_el = c_el.find(f"{{{_OOXML_MAIN_NS}}}v")
                    is_el = c_el.find(f"{{{_OOXML_MAIN_NS}}}is")
                    val: Any = None
                    if c_type == "s" and v_el is not None and v_el.text is not None:
                        s_idx = int(v_el.text)
                        val = shared[s_idx] if 0 <= s_idx < len(shared) else ""
                    elif c_type == "inlineStr" and is_el is not None:
                        val = "".join(t.text or "" for t in is_el.iter(f"{{{_OOXML_MAIN_NS}}}t"))
                    elif c_type == "b" and v_el is not None:
                        val = v_el.text == "1"
                    elif c_type == "str" and v_el is not None:
                        val = v_el.text or ""
                    elif v_el is not None and v_el.text is not None:
                        txt = v_el.text.strip()
                        try:
                            num = float(txt)
                            val = int(num) if num.is_integer() and "." not in txt and "e" not in txt.lower() else num
                        except ValueError:
                            val = txt
                    cells_map[col_i] = val
                if max_col >= 0:
                    row_vals = [cells_map.get(i) for i in range(max_col + 1)]
                    if any(x is not None and str(x).strip() != "" for x in row_vals):
                        rows_parsed.append(row_vals)
            out[sheet_name] = rows_parsed
    return out


def _rows_to_records(rows: List[List[Any]]) -> List[Dict[str, Any]]:
    if len(rows) < 2:
        return []
    headers = [str(h).strip() if h is not None else "" for h in rows[0]]
    records: List[Dict[str, Any]] = []
    for row in rows[1:]:
        rec: Dict[str, Any] = {}
        for idx, key in enumerate(headers):
            if key:
                rec[key] = row[idx] if idx < len(row) else None
        if any(v is not None and str(v).strip() != "" for v in rec.values()):
            records.append(rec)
    return records


def load_capacity_plan_xlsx(xlsx_path: Path, audit: StreamAuditCounters) -> CapacityPlanParameters:
    sheets = read_xlsx_sheet_rows(xlsx_path)
    missing = [s for s in XLSX_REQUIRED_SHEETS if s not in sheets]
    if missing:
        audit.validation_errors.append(f"Missing workbook sheets: {', '.join(missing)}")
        raise RuntimeError(f"Capacity plan workbook missing required sheets: {missing}")

    bess_rows = _rows_to_records(sheets["BESS_Storage_Specs"])
    grid_rows = _rows_to_records(sheets["FY2028_Grid_Access_Plan"])
    thermal_rows = _rows_to_records(sheets["FY2028_Thermal_Forwards"])
    band_rows = _rows_to_records(sheets["Statutory_Gate_Bands"])

    grid_access_plan: Dict[str, float] = {}
    grid_constants: Dict[str, float] = {}
    for rec in grid_rows:
        sid = str(rec.get("substation_id") or "").strip()
        if sid.startswith("SUB-"):
            val = float(rec["dz_2028_planned_increment"])
            grid_access_plan[sid] = val
        elif sid.startswith("PARAM:"):
            pname = sid.split(":", 1)[1].strip()
            grid_constants[pname] = float(rec["dz_2028_planned_increment"])

    thermal_constants: Dict[str, float] = {}
    for rec in thermal_rows:
        pkey = str(rec.get("parameter_key") or "").strip()
        pval = rec.get("parameter_value")
        if pkey and pval is not None:
            try:
                thermal_constants[pkey] = float(pval)
            except (TypeError, ValueError):
                pass

    audit.raw_rows_read = len(bess_rows) + len(grid_rows) + len(thermal_rows) + len(band_rows)
    audit.conformed_rows_kept = len(bess_rows) + len(grid_access_plan) + len(thermal_constants) + len(band_rows)

    if len(grid_access_plan) != EXPECTED_SUBSTATIONS:
        audit.validation_errors.append(
            f"Expected {EXPECTED_SUBSTATIONS} substation dz_2028 rows, found {len(grid_access_plan)}"
        )
    return CapacityPlanParameters(
        bess_specs_rows=bess_rows,
        grid_access_plan=grid_access_plan,
        grid_plan_constants=grid_constants,
        thermal_forward_constants=thermal_constants,
        gate_band_rows=band_rows,
    )


# =============================================================================
# 5. CALENDAR AND SQLITE TOPOLOGY LOADERS
# =============================================================================

def load_regional_calendar(csv_path: Path, audit: StreamAuditCounters) -> List[CalendarDayRecord]:
    days: List[CalendarDayRecord] = []
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise RuntimeError("regional_calendar_2027.csv has no header row")
        missing = [c for c in CALENDAR_REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise RuntimeError(f"regional_calendar_2027.csv missing columns: {missing}")
        for row in reader:
            audit.raw_rows_read += 1
            rec = CalendarDayRecord(
                calendar_date=row["calendar_date"].strip(),
                day_of_week=int(row["day_of_week"]),
                warsaw_utc_offset_hours=int(row["warsaw_utc_offset_hours"]),
                dst_shift_type=row["dst_shift_type"].strip(),
                is_peak_market_day=int(row["is_peak_market_day"]),
                day_id=row["day_id"].strip(),
            )
            days.append(rec)
            audit.conformed_rows_kept += 1
            if rec.dst_shift_type != "NONE":
                audit.dst_boundary_hours_resolved += 1

    if len(days) != EXPECTED_CALENDAR_DAYS:
        audit.validation_errors.append(
            f"Calendar day count mismatch: expected {EXPECTED_CALENDAR_DAYS}, got {len(days)}"
        )
    peak_days = sum(1 for d in days if d.is_peak_market_day == 1)
    if peak_days != EXPECTED_MARKET_DAYS:
        audit.validation_errors.append(
            f"Peak market day count mismatch: expected {EXPECTED_MARKET_DAYS}, got {peak_days}"
        )
    days.sort(key=lambda d: d.calendar_date)
    return days


def load_topology_sqlite(
    sqlite_path: Path,
    audit: StreamAuditCounters,
) -> Tuple[
    Dict[str, BessAssetSpec],
    Dict[str, SubstationRecord],
    List[BaseLineRecord],
    List[CoastalHubRecord],
    List[CorridorCandidateRecord],
    Dict[str, ParticipantRecord],
]:
    conn = sqlite3.connect(str(sqlite_path))
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        tables = {
            r["name"]
            for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        missing_tables = [t for t in SQLITE_REQUIRED_TABLES if t not in tables]
        if missing_tables:
            raise RuntimeError(f"SQLite topology missing required tables: {missing_tables}")

        bess_assets: Dict[str, BessAssetSpec] = {}
        for r in cur.execute("SELECT * FROM bess_installations ORDER BY bess_id"):
            audit.raw_rows_read += 1
            spec = BessAssetSpec(
                bess_id=str(r["bess_id"]).strip(),
                site_name=str(r["site_name"]).strip(),
                voivodeship=str(r["voivodeship"]).strip(),
                emax_mwh=float(r["emax_mwh"]),
                pmax_mw=float(r["pmax_mw"]),
                eta_c=float(r["eta_c"]),
                eta_d=float(r["eta_d"]),
                soc_mid_frac=float(r["soc_mid_frac"]),
                commissioned_year=int(r["commissioned_year"]),
            )
            bess_assets[spec.bess_id] = spec
            audit.conformed_rows_kept += 1

        substations: Dict[str, SubstationRecord] = {}
        for r in cur.execute("SELECT * FROM substations_hv ORDER BY node_idx"):
            audit.raw_rows_read += 1
            sub = SubstationRecord(
                substation_id=str(r["substation_id"]).strip(),
                node_idx=int(r["node_idx"]),
                station_name=str(r["station_name"]).strip(),
                region_code=int(r["region_code"]),
                x_km=float(r["x_km"]),
                y_km=float(r["y_km"]),
                init_load_mw=float(r["init_load_mw"]),
                industrial_share=float(r["industrial_share"]),
                voltage_kv=int(r["voltage_kv"]),
            )
            substations[sub.substation_id] = sub
            audit.conformed_rows_kept += 1

        base_lines: List[BaseLineRecord] = []
        for r in cur.execute("SELECT * FROM base_lines_110kv ORDER BY line_id"):
            audit.raw_rows_read += 1
            ln = BaseLineRecord(
                line_id=str(r["line_id"]).strip(),
                from_substation=str(r["from_substation"]).strip(),
                to_substation=str(r["to_substation"]).strip(),
                reactance_ohm=float(r["reactance_ohm"]),
                voltage_kv=int(r["voltage_kv"]),
                commissioned_year=int(r["commissioned_year"]),
            )
            if ln.from_substation not in substations or ln.to_substation not in substations:
                audit.validation_errors.append(f"Orphan base line endpoint on {ln.line_id}")
            if ln.reactance_ohm <= 0.0:
                audit.validation_errors.append(f"Non-positive reactance on {ln.line_id}")
            base_lines.append(ln)
            audit.conformed_rows_kept += 1

        coastal_hubs: List[CoastalHubRecord] = []
        for r in cur.execute("SELECT * FROM coastal_landing_hubs ORDER BY hub_id"):
            audit.raw_rows_read += 1
            hub = CoastalHubRecord(
                hub_id=str(r["hub_id"]).strip(),
                substation_id=str(r["substation_id"]).strip(),
                hub_name=str(r["hub_name"]).strip(),
                landing_capacity_mw=float(r["landing_capacity_mw"]),
            )
            if hub.substation_id not in substations:
                audit.validation_errors.append(f"Orphan coastal hub substation {hub.substation_id}")
            coastal_hubs.append(hub)
            audit.conformed_rows_kept += 1

        corridors: List[CorridorCandidateRecord] = []
        for r in cur.execute("SELECT * FROM interconnection_queue_2024_2026 ORDER BY corridor_id"):
            audit.raw_rows_read += 1
            corr = CorridorCandidateRecord(
                corridor_id=str(r["corridor_id"]).strip(),
                from_substation=str(r["from_substation"]).strip(),
                to_substation=str(r["to_substation"]).strip(),
                reactance_ohm=float(r["reactance_ohm"]),
                voltage_kv=int(r["voltage_kv"]),
                lottery_cohort=str(r["lottery_cohort"]).strip(),
                lottery_status=str(r["lottery_status"]).strip(),
            )
            if corr.from_substation not in substations or corr.to_substation not in substations:
                audit.validation_errors.append(f"Orphan corridor endpoint on {corr.corridor_id}")
            if corr.lottery_status not in ("APPROVED", "DEFERRED"):
                audit.validation_errors.append(f"Invalid lottery status {corr.lottery_status} on {corr.corridor_id}")
            corridors.append(corr)
            audit.conformed_rows_kept += 1

        participants: Dict[str, ParticipantRecord] = {}
        for r in cur.execute("SELECT * FROM generating_units ORDER BY participant_code"):
            audit.raw_rows_read += 1
            part = ParticipantRecord(
                participant_code=str(r["participant_code"]).strip(),
                operator_name=str(r["operator_name"]).strip(),
                portfolio_class=str(r["portfolio_class"]).strip(),
                n_offer_blocks=int(r["n_offer_blocks"]),
                nominal_block_mw=float(r["nominal_block_mw"]),
                technology_group=str(r["technology_group"]).strip(),
            )
            participants[part.participant_code] = part
            audit.conformed_rows_kept += 1
    finally:
        conn.close()

    _validate_topology_counts(bess_assets, substations, coastal_hubs, corridors, participants, audit)
    return bess_assets, substations, base_lines, coastal_hubs, corridors, participants


def _validate_topology_counts(
    bess_assets: Dict[str, BessAssetSpec],
    substations: Dict[str, SubstationRecord],
    coastal_hubs: List[CoastalHubRecord],
    corridors: List[CorridorCandidateRecord],
    participants: Dict[str, ParticipantRecord],
    audit: StreamAuditCounters,
) -> None:
    if len(bess_assets) != EXPECTED_BESS_INSTALLATIONS:
        audit.validation_errors.append(
            f"BESS asset count mismatch: {len(bess_assets)} != {EXPECTED_BESS_INSTALLATIONS}"
        )
    if len(substations) != EXPECTED_SUBSTATIONS:
        audit.validation_errors.append(
            f"Substation count mismatch: {len(substations)} != {EXPECTED_SUBSTATIONS}"
        )
    if len(coastal_hubs) != EXPECTED_COASTAL_HUBS:
        audit.validation_errors.append(
            f"Coastal hub count mismatch: {len(coastal_hubs)} != {EXPECTED_COASTAL_HUBS}"
        )
    if len(corridors) != EXPECTED_CANDIDATE_CORRIDORS:
        audit.validation_errors.append(
            f"Candidate corridor count mismatch: {len(corridors)} != {EXPECTED_CANDIDATE_CORRIDORS}"
        )
    approved = sum(1 for c in corridors if c.lottery_status == "APPROVED")
    deferred = sum(1 for c in corridors if c.lottery_status == "DEFERRED")
    if approved != EXPECTED_APPROVED_CORRIDORS or deferred != EXPECTED_DEFERRED_CORRIDORS:
        audit.validation_errors.append(
            f"Permitting lottery split mismatch: approved={approved}, deferred={deferred}"
        )
    if len(participants) != EXPECTED_PARTICIPANTS:
        audit.validation_errors.append(
            f"Participant count mismatch: {len(participants)} != {EXPECTED_PARTICIPANTS}"
        )
    strat_count = sum(1 for p in participants.values() if p.portfolio_class == "STRATEGIC_RESERVE")
    if strat_count != EXPECTED_STRATEGIC_PARTICIPANTS:
        audit.validation_errors.append(
            f"Strategic operator count mismatch: {strat_count} != {EXPECTED_STRATEGIC_PARTICIPANTS}"
        )


def verify_base_graph_connectivity(
    substations: Dict[str, SubstationRecord],
    base_lines: List[BaseLineRecord],
) -> Tuple[int, Dict[int, int]]:
    """Run BFS on the 110 kV base graph to verify single connected component and degree distribution."""
    adj: Dict[str, List[str]] = {sid: [] for sid in substations}
    for ln in base_lines:
        adj[ln.from_substation].append(ln.to_substation)
        adj[ln.to_substation].append(ln.from_substation)

    visited: set[str] = set()
    components = 0
    for sid in sorted(substations):
        if sid in visited:
            continue
        components += 1
        queue = collections.deque([sid])
        visited.add(sid)
        while queue:
            cur = queue.popleft()
            for nxt in adj[cur]:
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)

    deg_hist: Dict[int, int] = collections.Counter(len(adj[sid]) for sid in substations)
    return components, dict(sorted(deg_hist.items()))


# =============================================================================
# 6. STREAM 1 CONFORMER: BESS SCADA DISPATCH (bess_storage_dispatch_2027.csv)
# =============================================================================

def conform_bess_dispatch(
    csv_path: Path,
    bess_assets: Dict[str, BessAssetSpec],
    audit: StreamAuditCounters,
    enforce_latch: bool = ENFORCE_REVISION_DST_BOUNDARY_LATCH,
) -> List[BessHourlyRecord]:
    """Conform raw BESS SCADA telemetry into full-year hourly MW/MWh records."""
    epoch_start_utc = dt.datetime(2026, 12, 31, 23, 0, 0, tzinfo=UTC_TZ)
    by_key: Dict[Tuple[str, int], BessHourlyRecord] = {}

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise RuntimeError("bess_storage_dispatch_2027.csv has no header row")
        missing = [c for c in BESS_REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise RuntimeError(f"bess_storage_dispatch_2027.csv missing columns: {missing}")

        for row in reader:
            audit.raw_rows_read += 1
            bess_id = row["bess_id"].strip()
            if bess_id not in bess_assets:
                audit.validation_errors.append(f"Unknown bess_id {bess_id!r}")
                continue
            spec = bess_assets[bess_id]

            rec_kind = row["record_kind"].strip().upper()
            if rec_kind == "HEARTBEAT":
                if enforce_latch:
                    audit.filtered_non_active += 1
                    continue

            unit_code = row["unit_code"].strip()
            raw_chg = float(row["charge_power_raw"])
            raw_dis = float(row["discharge_power_raw"])
            if unit_code == "kW":
                if enforce_latch:
                    chg_mw = raw_chg / 1000.0
                    dis_mw = raw_dis / 1000.0
                    audit.unit_conversions_applied += 1
                else:
                    chg_mw = raw_chg
                    dis_mw = raw_dis
            elif unit_code == "MW":
                chg_mw = raw_chg
                dis_mw = raw_dis
            else:
                audit.validation_errors.append(f"Unexpected unit_code {unit_code!r} on {bess_id}")
                continue

            local_ts = row["local_timestamp_warsaw"].strip()
            utc_dt = parse_warsaw_timestamp_to_utc(local_ts, enforce_offset=enforce_latch)
            computed_hour = int(round((utc_dt - epoch_start_utc).total_seconds() / 3600.0))
            if "+02:00" in local_ts or "2027-03-28" in local_ts or "2027-10-31" in local_ts:
                if "2027-03-28" in local_ts or "2027-10-31" in local_ts:
                    audit.dst_boundary_hours_resolved += 1

            filed_hour = int(row["utc_hour_index"])
            if enforce_latch and computed_hour != filed_hour:
                audit.validation_errors.append(
                    f"UTC hour mismatch on {bess_id} {local_ts}: computed={computed_hour}, filed={filed_hour}"
                )
            hour_key = computed_hour

            price = float(row["day_ahead_price_pln_mwh"])
            soc_mwh = float(row["soc_mwh"])
            blk_id = int(row["scada_block_id"])

            if enforce_latch:
                if chg_mw < -1e-5 or chg_mw > spec.pmax_mw + 1e-4:
                    audit.validation_errors.append(
                        f"Charge power out of bounds on {bess_id} h={hour_key}: {chg_mw}"
                    )
                if dis_mw < -1e-5 or dis_mw > spec.pmax_mw + 1e-4:
                    audit.validation_errors.append(
                        f"Discharge power out of bounds on {bess_id} h={hour_key}: {dis_mw}"
                    )
                if soc_mwh < -1e-4 or soc_mwh > spec.emax_mwh + 1e-3:
                    audit.validation_errors.append(
                        f"SoC out of bounds on {bess_id} h={hour_key}: {soc_mwh}"
                    )

            rec = BessHourlyRecord(
                bess_id=bess_id,
                utc_hour_index=hour_key,
                utc_timestamp=utc_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                warsaw_timestamp=local_ts,
                day_ahead_price_pln_mwh=price,
                charge_mw=chg_mw,
                discharge_mw=dis_mw,
                soc_mwh=soc_mwh,
                scada_block_id=blk_id,
                source_unit_code=unit_code,
            )
            key = (bess_id, hour_key)
            if key in by_key:
                audit.superseded_revisions_dropped += 1
            by_key[key] = rec

    conformed = sorted(by_key.values(), key=lambda r: (extract_bess_index(r.bess_id), r.utc_hour_index))
    audit.conformed_rows_kept = len(conformed)
    if enforce_latch and len(conformed) != EXPECTED_BESS_TOTAL_ROWS:
        audit.validation_errors.append(
            f"Conformed BESS row count {len(conformed)} != expected {EXPECTED_BESS_TOTAL_ROWS}"
        )
    return conformed


def summarize_bess_operations(
    bess_hourly: List[BessHourlyRecord],
    bess_assets: Dict[str, BessAssetSpec],
) -> Dict[str, Dict[str, Any]]:
    """Compute purely descriptive operational summaries per BESS installation."""
    grouped: Dict[str, List[BessHourlyRecord]] = collections.defaultdict(list)
    for rec in bess_hourly:
        grouped[rec.bess_id].append(rec)

    summary: Dict[str, Dict[str, Any]] = {}
    for bess_id in sorted(bess_assets):
        spec = bess_assets[bess_id]
        rows = grouped.get(bess_id, [])
        tot_chg = sum(r.charge_mw for r in rows)
        tot_dis = sum(r.discharge_mw for r in rows)
        avg_price = safe_mean([r.day_ahead_price_pln_mwh for r in rows])
        avg_soc = safe_mean([r.soc_mwh for r in rows])
        chg_hours = sum(1 for r in rows if r.charge_mw > 1e-4)
        dis_hours = sum(1 for r in rows if r.discharge_mw > 1e-4)
        kw_rows = sum(1 for r in rows if r.source_unit_code == "kW")

        # Physical energy-conservation continuity check across sequential hours
        max_balance_err = 0.0
        for idx in range(1, len(rows)):
            prev = rows[idx - 1]
            curr = rows[idx]
            if curr.scada_block_id == prev.scada_block_id and curr.utc_hour_index == prev.utc_hour_index + 1:
                expected_soc = prev.soc_mwh + spec.eta_c * curr.charge_mw - curr.discharge_mw / spec.eta_d
                err = abs(curr.soc_mwh - expected_soc)
                if err > max_balance_err:
                    max_balance_err = err

        summary[bess_id] = {
            "site_name": spec.site_name,
            "voivodeship": spec.voivodeship,
            "emax_mwh": spec.emax_mwh,
            "pmax_mw": spec.pmax_mw,
            "conformed_hours": len(rows),
            "kw_source_rows_converted": kw_rows,
            "total_charge_mwh": round(tot_chg, 3),
            "total_discharge_mwh": round(tot_dis, 3),
            "equivalent_full_cycles": round(tot_dis / spec.emax_mwh, 3) if spec.emax_mwh > 0 else 0.0,
            "active_charge_hours": chg_hours,
            "active_discharge_hours": dis_hours,
            "mean_price_pln_mwh": round(avg_price, 3),
            "mean_soc_mwh": round(avg_soc, 3),
            "max_energy_balance_residual_mwh": round(max_balance_err, 6),
        }
    return summary


# =============================================================================
# 7. STREAM 2 CONFORMER: NODAL CONGESTION SETTLEMENTS (JSONL)
# =============================================================================

def conform_nodal_settlements(
    jsonl_path: Path,
    substations: Dict[str, SubstationRecord],
    audit: StreamAuditCounters,
    enforce_latch: bool = ENFORCE_REVISION_DST_BOUNDARY_LATCH,
) -> Dict[str, NodalSettlementSummary]:
    """Reconcile monthly nodal congestion settlement legs to closed annual 2024-2027 delta_c."""
    legs_by_sub: Dict[str, List[float]] = collections.defaultdict(list)
    dropped_by_sub: Dict[str, int] = collections.Counter()

    with jsonl_path.open("r", encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, 1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            audit.raw_rows_read += 1
            obj = json.loads(stripped)
            sid = str(obj.get("substation_id", "")).strip()
            if sid not in substations:
                audit.validation_errors.append(f"Line {line_no}: unknown substation_id {sid!r}")
                continue
            status = str(obj.get("settlement_status", "")).strip().upper()
            leg_val = float(obj["congestion_delta_leg_pln_kw"])

            if status == "PROVISIONAL_REVERSED":
                if enforce_latch:
                    audit.filtered_non_active += 1
                    dropped_by_sub[sid] += 1
                    continue
            elif status != "FINAL":
                audit.validation_errors.append(f"Line {line_no}: unexpected settlement_status {status!r}")
                continue

            legs_by_sub[sid].append(leg_val)
            audit.conformed_rows_kept += 1

    summaries: Dict[str, NodalSettlementSummary] = {}
    for sid in sorted(substations, key=extract_substation_index):
        legs = legs_by_sub.get(sid, [])
        if enforce_latch and len(legs) != 12:
            audit.validation_errors.append(
                f"Substation {sid}: expected 12 FINAL monthly legs, found {len(legs)}"
            )
        summaries[sid] = NodalSettlementSummary(
            substation_id=sid,
            final_legs_count=len(legs),
            reversed_legs_dropped=dropped_by_sub.get(sid, 0),
            annual_congestion_delta_pln_kw_yr=float(sum(legs)),
            min_monthly_leg=float(min(legs)) if legs else 0.0,
            max_monthly_leg=float(max(legs)) if legs else 0.0,
        )
    return summaries


def summarize_nodal_settlements(
    substations: Dict[str, SubstationRecord],
    settlements: Dict[str, NodalSettlementSummary],
    corridors: List[CorridorCandidateRecord],
    grid_access_plan: Dict[str, float],
) -> Dict[str, Any]:
    """Compute descriptive regional summaries for substations, corridors, and FY2028 plans."""
    by_region: Dict[int, List[float]] = collections.defaultdict(list)
    all_deltas: List[float] = []
    for sid, sub in substations.items():
        val = settlements[sid].annual_congestion_delta_pln_kw_yr
        by_region[sub.region_code].append(val)
        all_deltas.append(val)

    all_deltas_sorted = sorted(all_deltas)
    approved_corridors = [c for c in corridors if c.lottery_status == "APPROVED"]
    deferred_corridors = [c for c in corridors if c.lottery_status == "DEFERRED"]

    region_stats = {}
    for reg_code in sorted(by_region):
        vals = by_region[reg_code]
        region_stats[f"region_{reg_code}"] = {
            "substation_count": len(vals),
            "mean_delta_c_pln_kw_yr": round(safe_mean(vals), 3),
            "stdev_delta_c_pln_kw_yr": round(safe_stdev(vals), 3),
        }

    return {
        "substation_count": len(substations),
        "mean_delta_c_pln_kw_yr": round(safe_mean(all_deltas), 3),
        "median_delta_c_pln_kw_yr": round(quantile_sorted(all_deltas_sorted, 0.50), 3),
        "p10_delta_c_pln_kw_yr": round(quantile_sorted(all_deltas_sorted, 0.10), 3),
        "p90_delta_c_pln_kw_yr": round(quantile_sorted(all_deltas_sorted, 0.90), 3),
        "candidate_corridors_total": len(corridors),
        "corridors_approved": len(approved_corridors),
        "corridors_deferred": len(deferred_corridors),
        "mean_approved_reactance_ohm": round(safe_mean([c.reactance_ohm for c in approved_corridors]), 4),
        "mean_deferred_reactance_ohm": round(safe_mean([c.reactance_ohm for c in deferred_corridors]), 4),
        "fy2028_planned_access_sum": round(sum(grid_access_plan.values()), 3),
        "by_region": region_stats,
    }


# =============================================================================
# 8. STREAM 3 CONFORMER: WHOLESALE MARKET BIDS, CLEARING, AND INDICES
# =============================================================================

def load_market_clearing_tsv(
    tsv_path: Path,
    audit: StreamAuditCounters,
) -> List[MarketClearingRecord]:
    records: List[MarketClearingRecord] = []
    with tsv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        if not reader.fieldnames:
            raise RuntimeError("hourly_market_clearing_2027.tsv has no header row")
        missing = [c for c in CLEARING_REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise RuntimeError(f"hourly_market_clearing_2027.tsv missing columns: {missing}")

        for row in reader:
            audit.raw_rows_read += 1
            mhid = row["market_hour_id"].strip()
            rec = MarketClearingRecord(
                market_hour_id=mhid,
                hour_index=extract_market_hour_number(mhid),
                day_id=row["day_id"].strip(),
                trade_date=row["trade_date"].strip(),
                utc_timestamp=row["utc_timestamp"].strip(),
                system_load_mw=float(row["system_load_mw"]),
                clearing_price_pln_mwh=float(row["clearing_price_pln_mwh"]),
                baltic_wind_index=float(row["baltic_wind_index"]),
                strat_base_mw_north=float(row["strat_base_mw_north"]),
                strat_base_mw_west=float(row["strat_base_mw_west"]),
            )
            records.append(rec)
            audit.conformed_rows_kept += 1

    records.sort(key=lambda r: r.hour_index)
    if len(records) != EXPECTED_MARKET_HOURS:
        audit.validation_errors.append(
            f"Market clearing hour count {len(records)} != expected {EXPECTED_MARKET_HOURS}"
        )
    return records


def load_commodity_indices_json(
    json_path: Path,
    audit: StreamAuditCounters,
) -> Tuple[Dict[str, CommodityDayRecord], Dict[str, float]]:
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    daily_list = payload.get("daily_spot_indices") or []
    days_map: Dict[str, CommodityDayRecord] = {}
    for item in daily_list:
        audit.raw_rows_read += 1
        rec = CommodityDayRecord(
            day_id=str(item["day_id"]).strip(),
            trade_date=str(item["trade_date"]).strip(),
            ttf_gas_pln_mwh_th=float(item["ttf_gas_pln_mwh_th"]),
            eu_ets_co2_pln_t=float(item["eu_ets_co2_pln_t"]),
        )
        days_map[rec.day_id] = rec
        audit.conformed_rows_kept += 1

    if len(days_map) != EXPECTED_MARKET_DAYS:
        audit.validation_errors.append(
            f"Commodity index day count {len(days_map)} != expected {EXPECTED_MARKET_DAYS}"
        )
    fwd = {
        str(k): float(v)
        for k, v in (payload.get("fy2028_forward_benchmark") or {}).items()
    }
    return days_map, fwd


def conform_wholesale_bids(
    csv_path: Path,
    participants: Dict[str, ParticipantRecord],
    valid_hours: set[str],
    audit: StreamAuditCounters,
    enforce_latch: bool = ENFORCE_REVISION_DST_BOUNDARY_LATCH,
) -> List[WholesaleBidRecord]:
    """Parse European semicolon/comma-decimal wholesale offers and resolve submission_rev."""
    selected: Dict[Tuple[str, str, int], WholesaleBidRecord] = {}

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        if not reader.fieldnames:
            raise RuntimeError("wholesale_day_ahead_bids_2027.csv has no header row")
        missing = [c for c in BID_REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing:
            raise RuntimeError(f"wholesale_day_ahead_bids_2027.csv missing columns: {missing}")

        for row in reader:
            audit.raw_rows_read += 1
            mhid = row["market_hour_id"].strip()
            pcode = row["participant_code"].strip()
            block_no = int(row["block_no"])
            rev = int(row["submission_rev"])

            if mhid not in valid_hours:
                audit.validation_errors.append(f"Unknown market_hour_id {mhid!r} in bid stack")
                continue
            if pcode not in participants:
                audit.validation_errors.append(f"Unknown participant_code {pcode!r} in bid stack")
                continue

            rec = WholesaleBidRecord(
                market_hour_id=mhid,
                participant_code=pcode,
                block_no=block_no,
                submission_rev=rev,
                submitted_at_utc=row["submitted_at_utc"].strip(),
                block_utilization_frac=parse_euro_float(row["block_utilization_frac"], "block_utilization_frac"),
                offer_price_pln_mwh=parse_euro_float(row["offer_price_pln_mwh"], "offer_price_pln_mwh"),
                offer_mw=parse_euro_float(row["offer_mw"], "offer_mw"),
            )

            key = (mhid, pcode, block_no)
            prev = selected.get(key)
            if prev is None:
                selected[key] = rec
            else:
                if enforce_latch:
                    if rec.submission_rev > prev.submission_rev:
                        selected[key] = rec
                        audit.superseded_revisions_dropped += 1
                    elif rec.submission_rev == prev.submission_rev and rec.submitted_at_utc >= prev.submitted_at_utc:
                        selected[key] = rec
                        audit.superseded_revisions_dropped += 1
                    else:
                        audit.superseded_revisions_dropped += 1
                else:
                    # Without revision supersession latch, initial submission_rev is retained
                    if rec.submission_rev < prev.submission_rev:
                        selected[key] = rec
                    audit.superseded_revisions_dropped += 1

    active_bids = sorted(
        selected.values(),
        key=lambda b: (extract_market_hour_number(b.market_hour_id), b.participant_code, b.block_no),
    )
    audit.conformed_rows_kept = len(active_bids)
    if len(active_bids) != EXPECTED_ACTIVE_BIDS:
        audit.validation_errors.append(
            f"Active bid count {len(active_bids)} != expected {EXPECTED_ACTIVE_BIDS}"
        )
    return active_bids


def summarize_wholesale_market(
    active_bids: List[WholesaleBidRecord],
    clearing: List[MarketClearingRecord],
    commodity_days: Dict[str, CommodityDayRecord],
    participants: Dict[str, ParticipantRecord],
) -> Dict[str, Any]:
    """Compute descriptive offer-stack and market-clearing statistics per operator."""
    by_part: Dict[str, List[WholesaleBidRecord]] = collections.defaultdict(list)
    for b in active_bids:
        by_part[b.participant_code].append(b)

    # Check within-hour monotonicity for strategic operators
    monotonic_violations = 0
    strat_groups: Dict[Tuple[str, str], List[WholesaleBidRecord]] = collections.defaultdict(list)
    for b in active_bids:
        if b.participant_code in STRATEGIC_CODES:
            strat_groups[(b.market_hour_id, b.participant_code)].append(b)
    for key, blist in strat_groups.items():
        blist.sort(key=lambda x: x.block_no)
        for i in range(1, len(blist)):
            if blist[i].offer_price_pln_mwh + 1e-6 < blist[i - 1].offer_price_pln_mwh:
                monotonic_violations += 1

    operator_stats = {}
    for pcode in sorted(participants):
        rows = by_part.get(pcode, [])
        prices = [r.offer_price_pln_mwh for r in rows]
        mws = [r.offer_mw for r in rows]
        rev2 = sum(1 for r in rows if r.submission_rev > 1)
        operator_stats[pcode] = {
            "operator_name": participants[pcode].operator_name,
            "portfolio_class": participants[pcode].portfolio_class,
            "active_bid_steps": len(rows),
            "revised_steps_rev2_plus": rev2,
            "mean_offer_pln_mwh": round(safe_mean(prices), 3),
            "mean_step_mw": round(safe_mean(mws), 3),
            "total_offered_mwh": round(sum(mws), 1),
        }

    clr_prices = sorted(r.clearing_price_pln_mwh for r in clearing)
    gas_vals = [d.ttf_gas_pln_mwh_th for d in commodity_days.values()]
    co2_vals = [d.eu_ets_co2_pln_t for d in commodity_days.values()]

    return {
        "market_hours": len(clearing),
        "active_bid_steps": len(active_bids),
        "strategic_monotonicity_violations": monotonic_violations,
        "mean_clearing_price_pln_mwh": round(safe_mean(clr_prices), 3),
        "median_clearing_price_pln_mwh": round(quantile_sorted(clr_prices, 0.50), 3),
        "mean_ttf_gas_pln_mwh_th": round(safe_mean(gas_vals), 3),
        "mean_eu_ets_co2_pln_t": round(safe_mean(co2_vals), 3),
        "mean_baltic_wind_index": round(safe_mean([r.baltic_wind_index for r in clearing]), 4),
        "operators": operator_stats,
    }


# =============================================================================
# 9. CONFORMATION SEAL AND CROSS-STREAM RECONCILIATION
# =============================================================================

def compute_conformation_seal(
    bess_hourly: List[BessHourlyRecord],
    nodal_settlements: Dict[str, NodalSettlementSummary],
    corridors: List[CorridorCandidateRecord],
    active_bids: List[WholesaleBidRecord],
    clearing: List[MarketClearingRecord],
) -> str:
    """Compute a reproducible SHA-256 conformation seal over all conformed operational streams."""
    hasher = hashlib.sha256()
    hasher.update(f"{ORGANIZATION_NAME}|{STANDARD_REF}|{PIPELINE_VERSION}\n".encode("utf-8"))

    # Stream 1 digest: BESS hourly MW/MWh control totals and sampled boundaries
    bess_chg_sum = sum(r.charge_mw for r in bess_hourly)
    bess_dis_sum = sum(r.discharge_mw for r in bess_hourly)
    bess_soc_sum = sum(r.soc_mwh for r in bess_hourly)
    bess_p_sum = sum(r.day_ahead_price_pln_mwh for r in bess_hourly)
    hasher.update(
        f"BESS|{len(bess_hourly)}|{bess_chg_sum:.4f}|{bess_dis_sum:.4f}|{bess_soc_sum:.4f}|{bess_p_sum:.4f}\n".encode("utf-8")
    )
    for r in bess_hourly[::180]:
        hasher.update(
            f"B|{r.bess_id}|{r.utc_hour_index}|{r.charge_mw:.5f}|{r.discharge_mw:.5f}|{r.soc_mwh:.5f}\n".encode("utf-8")
        )

    # Stream 2 digest: 360 substations + 72 corridors
    for sid in sorted(nodal_settlements, key=extract_substation_index):
        ns = nodal_settlements[sid]
        hasher.update(
            f"N|{sid}|{ns.final_legs_count}|{ns.annual_congestion_delta_pln_kw_yr:.5f}\n".encode("utf-8")
        )
    for corr in sorted(corridors, key=lambda c: c.corridor_id):
        hasher.update(
            f"C|{corr.corridor_id}|{corr.from_substation}|{corr.to_substation}|{corr.reactance_ohm:.5f}|{corr.lottery_status}\n".encode("utf-8")
        )

    # Stream 3 digest: active wholesale bids and hourly clearing
    bid_p_sum = sum(b.offer_price_pln_mwh for b in active_bids)
    bid_q_sum = sum(b.offer_mw for b in active_bids)
    rev_sum = sum(b.submission_rev for b in active_bids)
    hasher.update(f"BIDS|{len(active_bids)}|{bid_p_sum:.4f}|{bid_q_sum:.4f}|{rev_sum}\n".encode("utf-8"))
    for b in active_bids[::250]:
        hasher.update(
            f"O|{b.market_hour_id}|{b.participant_code}|{b.block_no}|{b.submission_rev}|{b.offer_price_pln_mwh:.5f}|{b.offer_mw:.4f}\n".encode("utf-8")
        )
    clr_sum = sum(c.clearing_price_pln_mwh for c in clearing)
    hasher.update(f"CLR|{len(clearing)}|{clr_sum:.4f}\n".encode("utf-8"))

    digest = hasher.hexdigest()[:12].upper()
    return f"SEAL-WARTABALTYK-2027-{digest}"


def cross_check_plan_alignment(
    bess_assets: Dict[str, BessAssetSpec],
    substations: Dict[str, SubstationRecord],
    commodity_fwd: Dict[str, float],
    plan: CapacityPlanParameters,
) -> List[str]:
    """Verify consistency between SQLite master registers, JSON forwards, and Excel capacity plan."""
    issues: List[str] = []

    plan_bess = {str(r.get("bess_id", "")).strip(): r for r in plan.bess_specs_rows}
    for bid, spec in bess_assets.items():
        if bid not in plan_bess:
            issues.append(f"BESS {bid} absent from wb_fy2028_capacity_plan.xlsx")
            continue
        p_emax = float(plan_bess[bid]["emax_mwh"])
        if abs(p_emax - spec.emax_mwh) > 1e-6:
            issues.append(f"BESS {bid} E_max mismatch: SQLite={spec.emax_mwh}, Excel={p_emax}")

    for sid in substations:
        if sid not in plan.grid_access_plan:
            issues.append(f"Substation {sid} missing FY2028 dz_2028 entry in Excel plan")

    for key in ("ttf_gas_pln_mwh_th", "eu_ets_co2_pln_t"):
        if key in commodity_fwd and key in plan.thermal_forward_constants:
            if abs(commodity_fwd[key] - plan.thermal_forward_constants[key]) > 1e-6:
                issues.append(
                    f"Forward benchmark mismatch on {key}: JSON={commodity_fwd[key]}, Excel={plan.thermal_forward_constants[key]}"
                )
    return issues


# =============================================================================
# 10. ORCHESTRATION AND STAGING EXPORTERS
# =============================================================================

def verify_input_directory(input_dir: Path) -> List[str]:
    missing: List[str] = []
    for fname in REQUIRED_INPUT_FILES:
        if not (input_dir / fname).is_file():
            missing.append(fname)
    return missing


def run_conformation(
    input_dir: Path,
    enforce_latch: bool = ENFORCE_REVISION_DST_BOUNDARY_LATCH,
    logger: Optional[logging.Logger] = None,
) -> ConformationBundle:
    """Execute full multi-stream Calendar-2027 operational feed conformation."""
    log = logger or configure_logger(False)
    missing = verify_input_directory(input_dir)
    if missing:
        raise FileNotFoundError(f"Missing required input archives in {input_dir}: {', '.join(missing)}")

    audits = {
        "calendar": StreamAuditCounters("regional_calendar_2027.csv"),
        "topology": StreamAuditCounters("grid_asset_topology_2027.sqlite"),
        "capacity_plan": StreamAuditCounters("wb_fy2028_capacity_plan.xlsx"),
        "bess_dispatch": StreamAuditCounters("bess_storage_dispatch_2027.csv"),
        "nodal_settlements": StreamAuditCounters("nodal_congestion_settlements_2027.jsonl"),
        "market_clearing": StreamAuditCounters("hourly_market_clearing_2027.tsv"),
        "commodity_indices": StreamAuditCounters("gas_carbon_indices_2027.json"),
        "wholesale_bids": StreamAuditCounters("wholesale_day_ahead_bids_2027.csv"),
    }

    log.info("Starting Warta-Baltyk conformation pipeline v%s (latch=%s)", PIPELINE_VERSION, enforce_latch)
    calendar_days = load_regional_calendar(input_dir / "regional_calendar_2027.csv", audits["calendar"])
    bess_assets, substations, base_lines, coastal_hubs, corridors, participants = load_topology_sqlite(
        input_dir / "grid_asset_topology_2027.sqlite", audits["topology"]
    )
    capacity_plan = load_capacity_plan_xlsx(input_dir / "wb_fy2028_capacity_plan.xlsx", audits["capacity_plan"])

    bess_hourly = conform_bess_dispatch(
        input_dir / "bess_storage_dispatch_2027.csv",
        bess_assets,
        audits["bess_dispatch"],
        enforce_latch=enforce_latch,
    )
    nodal_settlements = conform_nodal_settlements(
        input_dir / "nodal_congestion_settlements_2027.jsonl",
        substations,
        audits["nodal_settlements"],
        enforce_latch=enforce_latch,
    )
    clearing = load_market_clearing_tsv(input_dir / "hourly_market_clearing_2027.tsv", audits["market_clearing"])
    commodity_days, commodity_fwd = load_commodity_indices_json(
        input_dir / "gas_carbon_indices_2027.json", audits["commodity_indices"]
    )
    valid_hours = {c.market_hour_id for c in clearing}
    active_bids = conform_wholesale_bids(
        input_dir / "wholesale_day_ahead_bids_2027.csv",
        participants,
        valid_hours,
        audits["wholesale_bids"],
        enforce_latch=enforce_latch,
    )

    # Cross-stream referential integrity check
    plan_issues = cross_check_plan_alignment(bess_assets, substations, commodity_fwd, capacity_plan)
    if plan_issues:
        audits["capacity_plan"].validation_errors.extend(plan_issues)

    # Check market clearing day references
    for clr in clearing:
        if clr.day_id not in commodity_days:
            audits["market_clearing"].validation_errors.append(
                f"Clearing hour {clr.market_hour_id} references unknown day_id {clr.day_id}"
            )

    seal = compute_conformation_seal(bess_hourly, nodal_settlements, corridors, active_bids, clearing)
    log.info("Conformation complete: seal=%s", seal)

    return ConformationBundle(
        calendar_days=calendar_days,
        bess_assets=bess_assets,
        bess_hourly=bess_hourly,
        substations=substations,
        base_lines=base_lines,
        coastal_hubs=coastal_hubs,
        candidate_corridors=corridors,
        participants=participants,
        nodal_settlements=nodal_settlements,
        market_clearing=clearing,
        commodity_days=commodity_days,
        active_bids=active_bids,
        capacity_plan=capacity_plan,
        audits=audits,
        conformation_seal=seal,
        latch_active=enforce_latch,
    )


def build_conformation_report(bundle: ConformationBundle) -> Dict[str, Any]:
    """Assemble full structured operational conformation control-total report."""
    n_comp, deg_hist = verify_base_graph_connectivity(bundle.substations, bundle.base_lines)
    all_errors = [
        f"{name}: {err}"
        for name, a in bundle.audits.items()
        for err in a.validation_errors
    ]
    return {
        "organization": ORGANIZATION_NAME,
        "adequacy_zone": ADEQUACY_ZONE,
        "standard_reference": STANDARD_REF,
        "pipeline_version": PIPELINE_VERSION,
        "latch_active": bundle.latch_active,
        "conformation_seal": bundle.conformation_seal,
        "status": "OK" if not all_errors else "VALIDATION_ERRORS",
        "error_count": len(all_errors),
        "errors": all_errors,
        "control_totals": {
            "calendar_days": len(bundle.calendar_days),
            "bess_installations": len(bundle.bess_assets),
            "bess_conformed_hourly_rows": len(bundle.bess_hourly),
            "substations_hv": len(bundle.substations),
            "base_lines_110kv": len(bundle.base_lines),
            "base_graph_connected_components": n_comp,
            "base_graph_degree_histogram": deg_hist,
            "coastal_landing_hubs": len(bundle.coastal_hubs),
            "candidate_corridors_220kv": len(bundle.candidate_corridors),
            "approved_corridors_220kv": sum(
                1 for c in bundle.candidate_corridors if c.lottery_status == "APPROVED"
            ),
            "deferred_corridors_220kv": sum(
                1 for c in bundle.candidate_corridors if c.lottery_status == "DEFERRED"
            ),
            "market_clearing_hours": len(bundle.market_clearing),
            "commodity_index_days": len(bundle.commodity_days),
            "active_wholesale_bid_steps": len(bundle.active_bids),
        },
        "stream_audits": {k: v.to_dict() for k, v in bundle.audits.items()},
        "descriptive_summaries": {
            "bess_operations": summarize_bess_operations(bundle.bess_hourly, bundle.bess_assets),
            "nodal_congestion": summarize_nodal_settlements(
                bundle.substations,
                bundle.nodal_settlements,
                bundle.candidate_corridors,
                bundle.capacity_plan.grid_access_plan,
            ),
            "wholesale_market": summarize_wholesale_market(
                bundle.active_bids,
                bundle.market_clearing,
                bundle.commodity_days,
                bundle.participants,
            ),
        },
    }


def write_staged_outputs(bundle: ConformationBundle, out_dir: Path) -> Dict[str, str]:
    """Write conformed staging tables and control-total audit JSON to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: Dict[str, str] = {}

    bess_path = out_dir / "conformed_bess_hourly_2027.csv"
    with bess_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "bess_id", "utc_hour_index", "utc_timestamp", "warsaw_timestamp",
            "day_ahead_price_pln_mwh", "charge_mw", "discharge_mw", "soc_mwh", "scada_block_id",
        ])
        for r in bundle.bess_hourly:
            writer.writerow([
                r.bess_id,
                r.utc_hour_index,
                r.utc_timestamp,
                r.warsaw_timestamp,
                f"{r.day_ahead_price_pln_mwh:.6f}",
                f"{r.charge_mw:.6f}",
                f"{r.discharge_mw:.6f}",
                f"{r.soc_mwh:.6f}",
                r.scada_block_id,
            ])
    written["bess_hourly"] = str(bess_path)

    nodal_path = out_dir / "conformed_nodal_congestion_2027.csv"
    with nodal_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "substation_id", "node_idx", "station_name", "region_code", "x_km", "y_km",
            "init_load_mw", "industrial_share", "voltage_kv",
            "final_legs_count", "annual_congestion_delta_pln_kw_yr", "dz_2028_planned_increment",
        ])
        for sid in sorted(bundle.substations, key=extract_substation_index):
            sub = bundle.substations[sid]
            ns = bundle.nodal_settlements[sid]
            dz28 = bundle.capacity_plan.grid_access_plan.get(sid, 0.0)
            writer.writerow([
                sid,
                sub.node_idx,
                sub.station_name,
                sub.region_code,
                f"{sub.x_km:.4f}",
                f"{sub.y_km:.4f}",
                f"{sub.init_load_mw:.6f}",
                f"{sub.industrial_share:.6f}",
                sub.voltage_kv,
                ns.final_legs_count,
                f"{ns.annual_congestion_delta_pln_kw_yr:.6f}",
                f"{dz28:.6f}",
            ])
    written["nodal_congestion"] = str(nodal_path)

    bids_path = out_dir / "conformed_wholesale_bids_2027.csv"
    with bids_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "market_hour_id", "participant_code", "block_no", "submission_rev",
            "submitted_at_utc", "block_utilization_frac", "offer_price_pln_mwh", "offer_mw",
        ])
        for b in bundle.active_bids:
            writer.writerow([
                b.market_hour_id,
                b.participant_code,
                b.block_no,
                b.submission_rev,
                b.submitted_at_utc,
                f"{b.block_utilization_frac:.4f}",
                f"{b.offer_price_pln_mwh:.6f}",
                f"{b.offer_mw:.6f}",
            ])
    written["wholesale_bids"] = str(bids_path)

    report = build_conformation_report(bundle)
    report_path = out_dir / "conformation_audit_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    written["audit_report"] = str(report_path)
    return written


# =============================================================================
# 11. SCHEMA INSPECTION HELPERS AND CLI ENTRYPOINT
# =============================================================================

def inspect_archive_schemas(input_dir: Path) -> Dict[str, Any]:
    """Inspect headers, SQLite tables, and Excel sheet schemas without modifying files."""
    info: Dict[str, Any] = {"input_dir": str(input_dir), "files": {}}

    for fname in REQUIRED_INPUT_FILES:
        fpath = input_dir / fname
        if not fpath.is_file():
            info["files"][fname] = {"present": False}
            continue
        size = fpath.stat().st_size
        entry: Dict[str, Any] = {"present": True, "bytes": size}
        if fname.endswith(".csv"):
            delim = ";" if "bids" in fname else ","
            with fpath.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.reader(fh, delimiter=delim)
                header = next(reader, [])
                row_count = sum(1 for _ in reader)
            entry["delimiter"] = delim
            entry["columns"] = header
            entry["data_rows"] = row_count
        elif fname.endswith(".tsv"):
            with fpath.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.reader(fh, delimiter="\t")
                header = next(reader, [])
                row_count = sum(1 for _ in reader)
            entry["columns"] = header
            entry["data_rows"] = row_count
        elif fname.endswith(".jsonl"):
            count = 0
            sample_keys: List[str] = []
            with fpath.open("r", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        count += 1
                        if not sample_keys:
                            sample_keys = sorted(json.loads(line).keys())
            entry["lines"] = count
            entry["keys"] = sample_keys
        elif fname.endswith(".json"):
            obj = json.loads(fpath.read_text(encoding="utf-8"))
            entry["top_keys"] = sorted(obj.keys())
        elif fname.endswith(".sqlite"):
            conn = sqlite3.connect(str(fpath))
            try:
                cur = conn.cursor()
                tbl_counts = {}
                for (tname,) in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
                    cnt = cur.execute(f"SELECT COUNT(*) FROM {tname}").fetchone()[0]
                    tbl_counts[tname] = cnt
                entry["tables"] = tbl_counts
            finally:
                conn.close()
        elif fname.endswith(".xlsx"):
            sheets = read_xlsx_sheet_rows(fpath)
            entry["sheets"] = {k: len(v) for k, v in sheets.items()}
        info["files"][fname] = entry
    return info


def format_audit_table(report: Dict[str, Any]) -> str:
    """Render a compact ASCII console summary of conformation control totals."""
    lines = [
        f"{report['organization']} | {report['standard_reference']} | ETL v{report['pipeline_version']}",
        f"Conformation Seal : {report['conformation_seal']}",
        f"Boundary Latch    : {'ACTIVE' if report['latch_active'] else 'DISABLED'}",
        f"Status            : {report['status']} (errors={report['error_count']})",
        "-" * 74,
        f"{'Stream':38s} {'Raw':>9s} {'Kept':>9s} {'Filtered':>9s} {'RevDrop':>9s}",
        "-" * 74,
    ]
    for _, st in report["stream_audits"].items():
        lines.append(
            f"{st['stream_name']:38s} {st['raw_rows_read']:9d} {st['conformed_rows_kept']:9d} "
            f"{st['filtered_non_active']:9d} {st['superseded_revisions_dropped']:9d}"
        )
    lines.append("-" * 74)
    ct = report["control_totals"]
    lines.append(
        f"Control Totals: BESS={ct['bess_conformed_hourly_rows']} | "
        f"Substations={ct['substations_hv']} | Corridors={ct['approved_corridors_220kv']}/{ct['candidate_corridors_220kv']} | "
        f"ActiveBids={ct['active_wholesale_bid_steps']} | MarketHours={ct['market_clearing_hours']}"
    )
    if report["errors"]:
        lines.append("Validation Errors:")
        for err in report["errors"][:20]:
            lines.append(f"  - {err}")
    return "\n".join(lines)


def build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="warta_baltyk_capacity_conformation_etl.py",
        description="Warta-Baltyk Sieci S.A. Calendar-2027 Operational Feed Conformation ETL (v2.3.0)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_conf = sub.add_parser("conform", help="Conform all feeds and export staged CSV/JSON outputs")
    p_conf.add_argument("--input-dir", type=Path, default=Path("."), help="Directory holding raw operational archives")
    p_conf.add_argument("--out-dir", type=Path, default=Path("./staged"), help="Output directory for conformed tables")
    p_conf.add_argument("--verbose", action="store_true", help="Enable debug logging")

    p_aud = sub.add_parser("audit", help="Run full conformation audit and print control totals")
    p_aud.add_argument("--input-dir", type=Path, default=Path("."), help="Directory holding raw operational archives")
    p_aud.add_argument("--json", action="store_true", help="Emit full JSON audit payload to stdout")
    p_aud.add_argument("--verbose", action="store_true", help="Enable debug logging")

    p_seal = sub.add_parser("seal", help="Compute and print the reproducible conformation seal")
    p_seal.add_argument("--input-dir", type=Path, default=Path("."), help="Directory holding raw operational archives")

    p_sch = sub.add_parser("verify-schema", help="Inspect file presence and table schemas")
    p_sch.add_argument("--input-dir", type=Path, default=Path("."), help="Directory holding raw operational archives")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_cli_parser()
    args = parser.parse_args(argv)
    logger = configure_logger(getattr(args, "verbose", False))

    if args.command == "verify-schema":
        schema_info = inspect_archive_schemas(args.input_dir)
        print(json.dumps(schema_info, indent=2))
        missing = [k for k, v in schema_info["files"].items() if not v.get("present")]
        return 1 if missing else 0

    bundle = run_conformation(
        args.input_dir,
        enforce_latch=ENFORCE_REVISION_DST_BOUNDARY_LATCH,
        logger=logger,
    )
    report = build_conformation_report(bundle)

    if args.command == "seal":
        print(bundle.conformation_seal)
        return 0 if report["error_count"] == 0 else 1

    if args.command == "audit":
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(format_audit_table(report))
        return 0 if report["error_count"] == 0 else 1

    if args.command == "conform":
        written = write_staged_outputs(bundle, args.out_dir)
        print(format_audit_table(report))
        print("Staged outputs:")
        for key, path_str in written.items():
            print(f"  {key:18s}: {path_str}")
        return 0 if report["error_count"] == 0 else 1

    return 2


# =============================================================================
# 12. UPGRADED v3.0.0 FY2028/29 STRUCTURAL ADEQUACY ESTIMATION MODULES
# =============================================================================

UPGRADED_PIPELINE_VERSION = "3.0.0"
PERMUTATION_SEED = 141248
PERMUTATION_DRAWS = 1500
GATE_A_BANDS = (145.0, 215.0)
GATE_B_BANDS = (110.0, 190.0)
GATE_C_BANDS = (295.0, 375.0)
GATE_A_LABELS = ("TIER_1_LOW_WEAR", "TIER_2_MODERATE_WEAR", "TIER_3_HIGH_WEAR")
GATE_B_LABELS = ("TIER_1_LOW_CREDIT", "TIER_2_MODERATE_CREDIT", "TIER_3_HIGH_CREDIT")
GATE_C_LABELS = ("TIER_1_LOW_STRIKE", "TIER_2_STANDARD_STRIKE", "TIER_3_HIGH_STRIKE")


def _classify_tier(val: float, lines: Tuple[float, float], labels: Tuple[str, str, str]) -> Tuple[int, str]:
    if val < lines[0]:
        return 0, labels[0]
    if val < lines[1]:
        return 1, labels[1]
    return 2, labels[2]


def compute_statutory_dial_mw(s_a: int, s_b: int, s_c: int) -> int:
    return int(100 + 55 * int(s_a) + 45 * (2 - int(s_b)) + 20 * (int(s_c) ** 2))


def estimate_gate_a_bess_wear(bundle: ConformationBundle) -> Dict[str, Any]:
    """Recover BESS marginal cycling degradation (MC80, c1, c2, c3) via exact Pontryagin KKT interior arcs."""
    import numpy as np

    bess_ids = sorted(bundle.bess_assets.keys(), key=extract_bess_index)
    b_map = {bid: i for i, bid in enumerate(bess_ids)}
    n_bess = len(bess_ids)
    n_hours = EXPECTED_BESS_HOURS_PER_UNIT

    emax_arr = np.array([bundle.bess_assets[b].emax_mwh for b in bess_ids], dtype=float)
    pmax_arr = np.array([bundle.bess_assets[b].pmax_mw for b in bess_ids], dtype=float)
    eta_c = float(bundle.bess_assets[bess_ids[0]].eta_c)
    eta_d = float(bundle.bess_assets[bess_ids[0]].eta_d)
    soc_mid_frac = float(bundle.bess_assets[bess_ids[0]].soc_mid_frac)
    rated_crate = float(bundle.capacity_plan.bess_specs_rows[0]["rated_crate_fy2028"])
    blk_h = int(bundle.capacity_plan.bess_specs_rows[0]["block_hours"])

    p_obs = np.zeros((n_bess, n_hours), dtype=float)
    uc = np.zeros((n_bess, n_hours), dtype=float)
    ud = np.zeros((n_bess, n_hours), dtype=float)
    soc = np.zeros((n_bess, n_hours), dtype=float)
    for rec in bundle.bess_hourly:
        b = b_map[rec.bess_id]
        h = rec.utc_hour_index
        if 0 <= h < n_hours:
            p_obs[b, h] = rec.day_ahead_price_pln_mwh
            uc[b, h] = rec.charge_mw
            ud[b, h] = rec.discharge_mw
            soc[b, h] = rec.soc_mwh

    Y_int, X_int = [], []
    n_bnd = 0
    for b in range(n_bess):
        emax, pmax = emax_arr[b], pmax_arr[b]
        s_mid = soc_mid_frac * emax
        p, c, d, s = p_obs[b], uc[b], ud[b], soc[b]
        is_ic = (c > 0.015 * pmax) & (c < 0.985 * pmax)
        is_id = (d > 0.015 * pmax) & (d < 0.985 * pmax)
        is_is = (s > 0.015 * emax) & (s < 0.985 * emax)
        cs_ds = np.concatenate([[0.0], np.cumsum((s - s_mid) / emax)])
        cs_bnd = np.concatenate([[0], np.cumsum((~is_is).astype(int))])
        ic_idx = np.where(is_ic)[0]
        id_idx = np.where(is_id)[0]
        for t1 in ic_idx:
            hi = min(t1 + 24, ((t1 // blk_h) + 1) * blk_h - 1, n_hours - 1)
            j0 = np.searchsorted(id_idx, t1 + 1)
            j1 = np.searchsorted(id_idx, hi + 1)
            for t2 in id_idx[j0:j1]:
                if cs_bnd[t2] - cs_bnd[t1] == 0:
                    Y_int.append(p[t2] - p[t1] / (eta_c * eta_d))
                    X_int.append([1.0, d[t2] / pmax, (cs_ds[t2] - cs_ds[t1]) / eta_d])
                else:
                    n_bnd += 1

    beta = np.linalg.lstsq(np.array(X_int), np.array(Y_int), rcond=None)[0]
    c1, c2, c3 = float(beta[0]), float(beta[1]), float(beta[2])
    mc80 = float(c1 + c2 * rated_crate)
    tier_idx, tier_label = _classify_tier(mc80, GATE_A_BANDS, GATE_A_LABELS)
    return {
        "mc80_pln_mwh": round(mc80, 2),
        "c1_baseline_pln_mwh": round(c1, 2),
        "c2_crate_slope_pln_mwh": round(c2, 2),
        "c3_soc_holding_pln_mwh_hr": round(c3, 2),
        "interior_arcs_count": len(Y_int),
        "boundary_arcs_excluded": n_bnd,
        "certified_tier_index": tier_idx,
        "certified_tier_label": tier_label,
    }


def estimate_gate_b_grid_credit(
    bundle: ConformationBundle,
    n_draws: int = PERMUTATION_DRAWS,
    seed: int = PERMUTATION_SEED,
) -> Dict[str, Any]:
    """Recover causal congestion relief and FY2028/29 peaking credit via Borusyak-Hull permutation recentering."""
    import numpy as np
    from scipy import sparse
    from scipy.sparse.csgraph import dijkstra

    sub_ids = sorted(bundle.substations.keys(), key=extract_substation_index)
    n_nodes = len(sub_ids)
    s_idx = {sid: bundle.substations[sid].node_idx for sid in sub_ids}

    init_load = np.zeros(n_nodes, dtype=float)
    ind_share = np.zeros(n_nodes, dtype=float)
    volt_220 = np.zeros(n_nodes, dtype=float)
    region = np.zeros(n_nodes, dtype=int)
    delta_c = np.zeros(n_nodes, dtype=float)
    dz_2028 = np.zeros(n_nodes, dtype=float)
    for sid in sub_ids:
        sub = bundle.substations[sid]
        i = sub.node_idx
        init_load[i] = sub.init_load_mw
        ind_share[i] = sub.industrial_share
        volt_220[i] = 1.0 if sub.voltage_kv >= 220 else 0.0
        region[i] = sub.region_code
        delta_c[i] = bundle.nodal_settlements[sid].annual_congestion_delta_pln_kw_yr
        dz_2028[i] = bundle.capacity_plan.grid_access_plan[sid]

    br, bc, bv = [], [], []
    for ln in bundle.base_lines:
        u, v = s_idx[ln.from_substation], s_idx[ln.to_substation]
        br.extend([u, v]); bc.extend([v, u]); bv.extend([ln.reactance_ohm, ln.reactance_ohm])
    base_rows = np.array(br, dtype=int)
    base_cols = np.array(bc, dtype=int)
    base_vals = np.array(bv, dtype=float)

    coastal_nodes = np.array([s_idx[h.substation_id] for h in bundle.coastal_hubs], dtype=int)
    coastal_mw = np.array([h.landing_capacity_mw for h in bundle.coastal_hubs], dtype=float)
    cand_u = np.array([s_idx[c.from_substation] for c in bundle.candidate_corridors], dtype=int)
    cand_v = np.array([s_idx[c.to_substation] for c in bundle.candidate_corridors], dtype=int)
    cand_x = np.array([c.reactance_ohm for c in bundle.candidate_corridors], dtype=float)
    g_sel = np.array([1 if c.lottery_status == "APPROVED" else 0 for c in bundle.candidate_corridors], dtype=int)

    d0_ohm = float(bundle.capacity_plan.grid_plan_constants["D0_OHM"])
    peaker_cost = float(bundle.capacity_plan.grid_plan_constants["PEAKER_AVOIDED_PLN_KW_YR"])
    inv_d02 = 1.0 / (d0_ohm * d0_ohm)

    def _access(sel_idx):
        if len(sel_idx) > 0:
            su, sv, sx = cand_u[sel_idx], cand_v[sel_idx], cand_x[sel_idx]
            rows = np.concatenate([base_rows, su, sv])
            cols = np.concatenate([base_cols, sv, su])
            vals = np.concatenate([base_vals, sx, sx])
        else:
            rows, cols, vals = base_rows, base_cols, base_vals
        G = sparse.csr_matrix((vals, (rows, cols)), shape=(n_nodes, n_nodes))
        D = dijkstra(G, directed=False, indices=coastal_nodes)
        return np.sum(coastal_mw[:, None] / (1.0 + (D * D) * inv_d02), axis=0)

    Z_base = _access(np.array([], dtype=int))
    dZ_obs = _access(np.where(g_sel == 1)[0]) - Z_base

    rng = np.random.default_rng(seed)
    n_sel = int(np.sum(g_sel))
    K = len(cand_u)
    m_base = len(base_rows)
    rows = np.empty(m_base + 2 * n_sel, dtype=int)
    cols = np.empty(m_base + 2 * n_sel, dtype=int)
    vals = np.empty(m_base + 2 * n_sel, dtype=float)
    rows[:m_base], cols[:m_base], vals[:m_base] = base_rows, base_cols, base_vals
    acc = np.zeros(n_nodes, dtype=float)
    for _ in range(n_draws):
        sel = rng.choice(K, size=n_sel, replace=False)
        su, sv, sx = cand_u[sel], cand_v[sel], cand_x[sel]
        rows[m_base:m_base + n_sel] = su; rows[m_base + n_sel:] = sv
        cols[m_base:m_base + n_sel] = sv; cols[m_base + n_sel:] = su
        vals[m_base:m_base + n_sel] = sx; vals[m_base + n_sel:] = sx
        G = sparse.csr_matrix((vals, (rows, cols)), shape=(n_nodes, n_nodes))
        D = dijkstra(G, directed=False, indices=coastal_nodes)
        acc += np.sum(coastal_mw[:, None] / (1.0 + (D * D) * inv_d02), axis=0)
    mu_dZ = acc / n_draws - Z_base

    X_cov = np.column_stack([
        (init_load - init_load.mean()) / init_load.std(),
        (ind_share - ind_share.mean()) / ind_share.std(),
        volt_220,
        (region == 1).astype(float),
        (region == 2).astype(float),
        (region == 3).astype(float),
    ])
    X = np.column_stack([np.ones(n_nodes), dZ_obs, mu_dZ, X_cov])
    coef = np.linalg.lstsq(X, delta_c, rcond=None)[0]
    beta_grid = float(coef[1])
    abs_beta = abs(beta_grid)
    g_offset = abs_beta * float(np.sum(dz_2028)) / peaker_cost
    tier_idx, tier_label = _classify_tier(g_offset, GATE_B_BANDS, GATE_B_LABELS)
    return {
        "g_offset_mw": round(g_offset, 2),
        "abs_beta_grid_pln_kw_yr": round(abs_beta, 3),
        "signed_beta_grid_pln_kw_yr": round(beta_grid, 3),
        "certified_tier_index": tier_idx,
        "certified_tier_label": tier_label,
    }


def estimate_gate_c_reserve_cost(bundle: ConformationBundle, bw: float = 18.0) -> Dict[str, Any]:
    """Recover strategic thermal avoidable cost and physical heat rate via Hortacsu-Puller slope inversion."""
    import numpy as np

    H = len(bundle.market_clearing)
    gas_h = np.zeros(H, dtype=float)
    co2_h = np.zeros(H, dtype=float)
    strat_base = np.zeros((H, 2), dtype=float)
    for clr in bundle.market_clearing:
        t = clr.hour_index
        cd = bundle.commodity_days[clr.day_id]
        gas_h[t] = cd.ttf_gas_pln_mwh_th
        co2_h[t] = cd.eu_ets_co2_pln_t
        strat_base[t, 0] = clr.strat_base_mw_north
        strat_base[t, 1] = clr.strat_base_mw_west

    s_map = {"GEN-NORTH": 0, "GEN-WEST": 1}
    r_map = {"GEN-RIV1": 0, "GEN-RIV2": 1, "GEN-RIV3": 2, "GEN-RIV4": 3, "GEN-RIV5": 4}
    sb = np.zeros((H, 2, 5), dtype=float)
    sm = np.zeros((H, 2, 5), dtype=float)
    q_grid = np.zeros(5, dtype=float)
    rp = np.zeros((H, 40), dtype=float)
    rq = np.zeros((H, 40), dtype=float)
    for b in bundle.active_bids:
        t = extract_market_hour_number(b.market_hour_id)
        k = b.block_no - 1
        if b.participant_code in s_map:
            g = s_map[b.participant_code]
            sb[t, g, k] = b.offer_price_pln_mwh
            sm[t, g, k] = b.offer_mw
            q_grid[k] = b.block_utilization_frac
        else:
            col = r_map[b.participant_code] * 8 + k
            rp[t, col] = b.offer_price_pln_mwh
            rq[t, col] = b.offer_mw

    c_hat = np.zeros_like(sb)
    norm_c = bw * math.sqrt(2.0 * math.pi)
    for t in range(H):
        for g in range(2):
            og = 1 - g
            opp_p = np.concatenate([rp[t], sb[t, og]])
            opp_q = np.concatenate([rq[t], sm[t, og]])
            cum = strat_base[t, g]
            for k in range(5):
                s_infra = cum + 0.5 * sm[t, g, k]
                cum += sm[t, g, k]
                u = (sb[t, g, k] - opp_p) / bw
                slp = max(float(np.sum(opp_q * np.exp(-0.5 * u * u) / norm_c)), 0.5)
                c_hat[t, g, k] = sb[t, g, k] - s_infra / slp

    tf = bundle.capacity_plan.thermal_forward_constants
    gas_fwd = float(tf["ttf_gas_pln_mwh_th"])
    co2_fwd = float(tf["eu_ets_co2_pln_t"])
    q_ref = float(tf["rated_reserve_dispatch_factor"])

    y = c_hat.ravel()
    X = np.column_stack([
        np.ones_like(y),
        np.tile(np.tile(q_grid, 2), H) - q_ref,
        np.repeat(gas_h, 10),
        np.repeat(co2_h, 10),
    ])
    coef = np.linalg.lstsq(X, y, rcond=None)[0]
    c_res = float(coef[0] + coef[2] * gas_fwd + coef[3] * co2_fwd)
    hr_phys = float(coef[2])
    tier_idx, tier_label = _classify_tier(c_res, GATE_C_BANDS, GATE_C_LABELS)
    return {
        "c_res_pln_mwh": round(c_res, 2),
        "hr_phys_mwh_th_per_mwh_el": round(hr_phys, 3),
        "ef_tco2_per_mwh_el": round(float(coef[3]), 3),
        "vom_at_qref_pln_mwh": round(float(coef[0]), 2),
        "certified_tier_index": tier_idx,
        "certified_tier_label": tier_label,
    }


def certify_fy2028_adequacy(input_dir: Path) -> Dict[str, Any]:
    """Run full conformation + three-gate structural estimation and return certified filing payload."""
    bundle = run_conformation(input_dir, enforce_latch=ENFORCE_REVISION_DST_BOUNDARY_LATCH)
    report = build_conformation_report(bundle)
    if report["error_count"] > 0:
        raise RuntimeError(f"Conformation failed with {report['error_count']} validation errors")

    gate_a = estimate_gate_a_bess_wear(bundle)
    gate_b = estimate_gate_b_grid_credit(bundle)
    gate_c = estimate_gate_c_reserve_cost(bundle)
    dial_mw = compute_statutory_dial_mw(
        gate_a["certified_tier_index"],
        gate_b["certified_tier_index"],
        gate_c["certified_tier_index"],
    )
    return {
        "organization": ORGANIZATION_NAME,
        "adequacy_zone": ADEQUACY_ZONE,
        "standard_reference": STANDARD_REF,
        "pipeline_version": UPGRADED_PIPELINE_VERSION,
        "conformation_seal": bundle.conformation_seal,
        "dial_code": f"DIAL_{dial_mw}MW",
        "dial_mw": dial_mw,
        "adequacy_gates": {
            "GATE_A_BESS_WEAR": gate_a,
            "GATE_B_GRID_CREDIT": gate_b,
            "GATE_C_RESERVE_STRIKE": gate_c,
        },
        "control_totals": report["control_totals"],
    }


def main_v3(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_cli_parser()
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    p_cert = sub.add_parser("certify", help="Conform feeds and certify FY2028/29 three-gate adequacy profile")
    p_cert.add_argument("--input-dir", type=Path, default=Path("."), help="Directory holding raw operational archives")
    p_cert.add_argument("--out-json", type=Path, default=None, help="Optional path to write JSON filing output")

    args = parser.parse_args(argv)
    if args.command == "certify":
        payload = certify_fy2028_adequacy(args.input_dir)
        text = json.dumps(payload, indent=2) + "\n"
        if args.out_json is not None:
            args.out_json.parent.mkdir(parents=True, exist_ok=True)
            args.out_json.write_text(text, encoding="utf-8")
        print(text)
        return 0
    return main(argv)


if __name__ == "__main__":
    sys.exit(main_v3())

