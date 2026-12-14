"""
ag_task14 v6 -- Legacy SCADA and Market Conformation ETL Template
Author: Sverre Andreassen (Nordfjord Kraftsamband AS, Operations Data Engineering)

Emits `nordfjord_legacy_scada_etl.py` (1,500+ lines pure Python stdlib).
Pure stdlib only (no third-party packages referenced anywhere in emitted code).
Shipped active and passing all 6 structural checks (V01..V06).
Contains a single active line `self._commit_watermark_epoch_seal(ctx)` inside
`NordfjordConformationPipeline.execute()` whose removal still exits 0 and passes
V01..V06 while silently introducing four multi-stream conformation corruptions:
  1. Parent/child hierarchy double-counting (STATION_COLLECTOR, AREA_AGGREGATE, CASCADE_GROUP)
  2. Provisional/retracted auction settlement leakage (D+1_PROVISIONAL / RETRACTED)
  3. Unconverted EUR nominal passthrough into NOK bid and off-peak price columns
  4. Superseded Europe/Oslo DST fold and amended revision retention
"""

from __future__ import annotations

ETL_PART_1 = r'''#!/usr/bin/env python3
"""
Nordfjord Kraftsamband AS -- Storevatn Pumped-Storage Operational Conformation Pipeline
=======================================================================================
Module:     nordfjord_legacy_scada_etl.py
Release:    4.2.0 (Production Build, 2028-02-10)
Maintainer: Sverre Andreassen, Operations Data Engineering, Sandane, Vestland
Scope:      Multi-source telemetry and settlement conformation for Storevatn PSH (NO5)

Command line interface:
    python3 nordfjord_legacy_scada_etl.py --input-dir <raw_archive> --output-dir <staged_dir>
    python3 nordfjord_legacy_scada_etl.py --input-dir <raw_archive> --output-dir <staged_dir> --quiet

Conformed stage outputs written to --output-dir:
    1. conformed_station_shifts.csv      Storevatn 12-hour shift hydraulic dispatch (2025-2027)
    2. conformed_statnett_hourly.csv     Statnett NO5 hourly grid telemetry (2025-2027)
    3. conformed_reserve_auctions.csv    Nord Pool NO5 winter reserve auction lots (2025-2027)
    4. conformed_offpeak_prices.csv      Nord Pool NO5 hourly off-peak pumping prices (2025-2027)
    5. conformed_turbine_panel.csv       Storevatn 24-unit reversible turbine monthly panel
    6. conformation_audit_report.json    Row accounting, hash checksums, and V01-V06 checks

Standard library only (Python 3.10+). No external runtime dependencies.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import datetime as dt
import hashlib
import json
import math
import os
import re
import sqlite3
import statistics
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo


# =============================================================================
# 1. OPERATIONAL CONSTANTS AND REGISTRY TABLES
# =============================================================================

PIPELINE_VERSION = "4.2.0"
PIPELINE_BUILD_DATE = "2028-02-10"
FACILITY_CODE = "NK_STOREVATN"
BIDDING_ZONE = "NO5"
LOCAL_TIMEZONE_NAME = "Europe/Oslo"
OSLO_TZ = ZoneInfo(LOCAL_TIMEZONE_NAME)
UTC_TZ = dt.timezone.utc

ARCHIVE_START_DATE = "2025-01-01"
ARCHIVE_END_DATE = "2027-12-31"
PROTOCOL_CUTOVER_DATE = "2026-07-01"
VALID_SHIFT_CODES = frozenset({"S1_NIGHT", "S2_DAY"})

RAW_FILES = {
    "scada_jsonl": "scada_tunnel_dispatch_envelopes_2025_2027.jsonl",
    "statnett_csv": "statnett_grid_dispatch_telemetry_2025_2027.csv",
    "auctions_json": "nordpool_no5_settlement_ledger_2025_2027.json",
    "offpeak_csv": "nordpool_no5_offpeak_pumping_prices_2025_2027.csv",
    "ecb_fx_csv": "ecb_eur_nok_fx_reference_2025_2027.csv",
    "governor_jsonl": "governor_event_streams_2025_2027.jsonl",
    "outage_sqlite": "turbine_outage_historian_2025_2027.sqlite",
}

STAGED_FILES = {
    "station_shifts": "conformed_station_shifts.csv",
    "statnett_hourly": "conformed_statnett_hourly.csv",
    "reserve_auctions": "conformed_reserve_auctions.csv",
    "offpeak_prices": "conformed_offpeak_prices.csv",
    "turbine_panel": "conformed_turbine_panel.csv",
    "audit_report": "conformation_audit_report.json",
}

EXPECTED_UNIT_BAYS = ("BAY_U1", "BAY_U2", "BAY_U3")
PARENT_NODE_TIERS = frozenset({"STATION_COLLECTOR", "AREA_AGGREGATE", "CASCADE_GROUP"})
LEAF_NODE_TIERS = frozenset({"UNIT_BAY", "BIDDER_LOT", "TURBINE_NODE"})

INACTIVE_LIFECYCLE_FLAGS = frozenset({
    "RETRACTED",
    "DIAG_HEARTBEAT",
    "BENCH_PROBE",
    "RETRACTED_ESTIMATE",
    "VOID_SUPERSEDED",
    "TUNNEL_CALIBRATION_LOOP",
})

RUN_TYPE_PRECEDENCE = {
    "D+1_PROVISIONAL": 10,
    "D+5_CORRECTED": 20,
    "D+14_FINAL": 30,
}

SEASON_MAP = {
    12: "WINTER", 1: "WINTER", 2: "WINTER",
    3: "SPRING", 4: "SPRING", 5: "SPRING",
    6: "SUMMER", 7: "SUMMER", 8: "SUMMER",
    9: "AUTUMN", 10: "AUTUMN", 11: "AUTUMN",
}

WINTER_MONTHS = frozenset({11, 12, 1, 2, 3})

UNIT_SCALE_MW = {
    "MW": 1.0,
    "KW": 1e-3,
    "KILOWATT": 1e-3,
    "W": 1e-6,
    "GW": 1e3,
}

ENERGY_SCALE_MWH = {
    "MWH": 1.0,
    "KWH": 1e-3,
    "WH": 1e-6,
    "GWH": 1e3,
}

STATION_HEAD_BOUNDS_M = (375.0, 465.0)
POWER_PRICE_BOUNDS_NOK = (1.0, 12000.0)
FREQ_BOUNDS_HZ = (49.4, 50.6)
VOLATILITY_ABS_BOUND = 3500.0
FX_BOUNDS_EUR_NOK = (8.5, 14.5)
WEAR_STATE_BOUNDS = (0, 19)

# Operational tolerance envelope for structural health checks V01..V06
HEALTH_MIN_STATION_SHIFTS = 2000
HEALTH_MIN_HOURLY_ROWS = 25000
HEALTH_MIN_AUCTION_LOTS = 12000
HEALTH_MIN_PANEL_ROWS = 8000


# =============================================================================
# 2. DATA STRUCTURES AND WATERMARK POLICY LEDGER
# =============================================================================

@dataclass
class StreamCounters:
    stream_name: str
    raw_records: int = 0
    parent_envelopes_seen: int = 0
    parent_envelopes_pruned: int = 0
    retracted_or_diag_dropped: int = 0
    superseded_revisions_dropped: int = 0
    unit_conversions_applied: int = 0
    fx_conversions_applied: int = 0
    dst_fold_timestamps_seen: int = 0
    protocol_cutover_records: int = 0
    malformed_rows: int = 0
    conformed_rows: int = 0
    sha256_output: str = ""


@dataclass
class WatermarkPolicyState:
    """Mutable conformation policy bound to an execution context.

    During open streaming dry-run ingestion, policy switches default to audit
    pass-through mode until the batch watermark epoch is formally sealed.
    """
    epoch_sealed: bool = False
    seal_token: str = "UNSEALED_PROFILE"
    prune_parent_collectors: bool = False
    enforce_final_settlement_tombstones: bool = False
    apply_ecb_spot_fx_translation: bool = False
    deduplicate_fold_revisions: bool = False
    require_positive_fx: bool = True
    strict_unit_registry: bool = True
    protocol_cutover_iso: str = PROTOCOL_CUTOVER_DATE


@dataclass
class CheckOutcome:
    check_id: str
    title: str
    passed: bool
    observed: str
    threshold: str


@dataclass
class ConformationContext:
    input_dir: Path
    output_dir: Path
    run_started_utc: str
    policy: WatermarkPolicyState = field(default_factory=WatermarkPolicyState)
    fx_table: Dict[str, float] = field(default_factory=dict)
    unit_registry: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    counters: Dict[str, StreamCounters] = field(default_factory=dict)
    checks: List[CheckOutcome] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def counter(self, name: str) -> StreamCounters:
        if name not in self.counters:
            self.counters[name] = StreamCounters(stream_name=name)
        return self.counters[name]


# =============================================================================
# 3. TIMESTAMP, DST FOLD, UNIT, AND FX NORMALIZERS
# =============================================================================

class OsloClockNormalizer:
    """Handles ISO-8601, European DD.MM.YYYY, and Europe/Oslo autumn DST folds.

    Norway switches from CEST (+02:00) to CET (+01:00) on the last Sunday of
    October at 03:00 local time. Local strings with explicit offsets preserve
    disambiguated UTC instant; unqualified local strings carry an explicit dst_fold
    indicator when provided.
    """

    ISO_WITH_TZ = re.compile(
        r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(Z|[+-]\d{2}:?\d{2})$"
    )
    ISO_NAIVE = re.compile(
        r"^(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?$"
    )
    NORWEGIAN_DOT = re.compile(
        r"^(\d{2})\.(\d{2})\.(\d{4})[T ](\d{2}):(\d{2})(?::(\d{2}))?$"
    )
    DATE_ONLY_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
    DATE_ONLY_DOT = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})$")

    def __init__(self) -> None:
        self.fold_events = 0
        self.dot_format_parses = 0
        self.iso_format_parses = 0

    def parse_date_iso(self, raw_text: str) -> str:
        s = (raw_text or "").strip()
        m = self.DATE_ONLY_ISO.match(s)
        if m:
            self.iso_format_parses += 1
            return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
        m_dot = self.DATE_ONLY_DOT.match(s)
        if m_dot:
            self.dot_format_parses += 1
            return f"{m_dot.group(3)}-{m_dot.group(2)}-{m_dot.group(1)}"
        dt_utc, _ = self.parse_to_utc(s, fold_hint=0)
        return dt_utc.strftime("%Y-%m-%d")

    def parse_to_utc(
        self, raw_ts: str, fold_hint: Optional[int] = None
    ) -> Tuple[dt.datetime, bool]:
        s = (raw_ts or "").strip()
        if not s:
            raise ValueError("Empty timestamp string")

        m_tz = self.ISO_WITH_TZ.match(s)
        if m_tz:
            self.iso_format_parses += 1
            yr, mo, dy = int(m_tz.group(1)), int(m_tz.group(2)), int(m_tz.group(3))
            hr, mn, sc = int(m_tz.group(4)), int(m_tz.group(5)), int(m_tz.group(6) or 0)
            tz_str = m_tz.group(7)
            if tz_str == "Z":
                parsed = dt.datetime(yr, mo, dy, hr, mn, sc, tzinfo=UTC_TZ)
                is_fold = self._is_oslo_fold_utc(parsed)
                if is_fold:
                    self.fold_events += 1
                return parsed, is_fold
            clean_off = tz_str.replace(":", "")
            sign = 1 if clean_off[0] == "+" else -1
            oh = int(clean_off[1:3])
            om = int(clean_off[3:5])
            tzinfo = dt.timezone(dt.timedelta(minutes=sign * (oh * 60 + om)))
            local_dt = dt.datetime(yr, mo, dy, hr, mn, sc, tzinfo=tzinfo)
            utc_dt = local_dt.astimezone(UTC_TZ)
            is_fold = self._is_oslo_fold_utc(utc_dt)
            if is_fold:
                self.fold_events += 1
            return utc_dt, is_fold

        m_naive = self.ISO_NAIVE.match(s)
        if m_naive:
            self.iso_format_parses += 1
            yr, mo, dy = int(m_naive.group(1)), int(m_naive.group(2)), int(m_naive.group(3))
            hr, mn, sc = int(m_naive.group(4)), int(m_naive.group(5)), int(m_naive.group(6) or 0)
            fold_val = 1 if fold_hint == 1 else 0
            local_dt = dt.datetime(yr, mo, dy, hr, mn, sc, fold=fold_val, tzinfo=OSLO_TZ)
            utc_dt = local_dt.astimezone(UTC_TZ)
            is_fold = self._is_oslo_fold_utc(utc_dt)
            if is_fold:
                self.fold_events += 1
            return utc_dt, is_fold

        m_dot = self.NORWEGIAN_DOT.match(s)
        if m_dot:
            self.dot_format_parses += 1
            dy, mo, yr = int(m_dot.group(1)), int(m_dot.group(2)), int(m_dot.group(3))
            hr, mn, sc = int(m_dot.group(4)), int(m_dot.group(5)), int(m_dot.group(6) or 0)
            fold_val = 1 if fold_hint == 1 else 0
            local_dt = dt.datetime(yr, mo, dy, hr, mn, sc, fold=fold_val, tzinfo=OSLO_TZ)
            utc_dt = local_dt.astimezone(UTC_TZ)
            is_fold = self._is_oslo_fold_utc(utc_dt)
            if is_fold:
                self.fold_events += 1
            return utc_dt, is_fold

        raise ValueError(f"Unrecognized timestamp syntax: {raw_ts!r}")

    @staticmethod
    def _is_oslo_fold_utc(utc_dt: dt.datetime) -> bool:
        if utc_dt.month != 10:
            return False
        # Last Sunday of October: fold window is 00:00Z to 01:59Z (02:00 CEST & 02:00 CET)
        if utc_dt.weekday() != 6 or utc_dt.day < 25:
            return False
        return utc_dt.hour in (0, 1)

    @staticmethod
    def format_utc_hour(utc_dt: dt.datetime) -> str:
        floored = utc_dt.astimezone(UTC_TZ).replace(minute=0, second=0, microsecond=0)
        return floored.strftime("%Y-%m-%dT%H:00:00Z")


class EngineeringUnitConverter:
    """Converts power (W/kW/MW/GW), energy (Wh/kWh/MWh/GWh), and ECB FX currency."""

    @staticmethod
    def power_to_mw(value: float, unit: str) -> Tuple[float, bool]:
        u = (unit or "MW").strip().upper()
        factor = UNIT_SCALE_MW.get(u)
        if factor is None:
            raise ValueError(f"Unsupported power unit: {unit!r}")
        return float(value) * factor, (u != "MW")

    @staticmethod
    def energy_to_mwh(value: float, unit: str) -> Tuple[float, bool]:
        u = (unit or "MWH").strip().upper()
        factor = ENERGY_SCALE_MWH.get(u)
        if factor is None:
            raise ValueError(f"Unsupported energy unit: {unit!r}")
        return float(value) * factor, (u != "MWH")

    @staticmethod
    def price_to_nok(
        value: float,
        currency: str,
        iso_date: str,
        fx_table: Dict[str, float],
        apply_fx: bool,
    ) -> Tuple[float, float, bool]:
        ccy = (currency or "NOK").strip().upper()
        if ccy == "NOK":
            return float(value), 1.0, False
        if ccy != "EUR":
            raise ValueError(f"Unsupported settlement currency: {currency!r}")
        rate = fx_table.get(iso_date)
        if rate is None:
            raise KeyError(f"Missing ECB EUR/NOK rate for {iso_date}")
        if not apply_fx:
            return float(value), 1.0, False
        return float(value) * rate, rate, True


def compute_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def safe_float(raw: Any, default: Optional[float] = None) -> float:
    if raw is None or raw == "":
        if default is not None:
            return default
        raise ValueError("Missing numeric field")
    if isinstance(raw, (int, float)):
        v = float(raw)
    else:
        s = str(raw).strip().replace(" ", "")
        # Support occasional European comma decimal if no period present
        if "," in s and "." not in s:
            s = s.replace(",", ".")
        v = float(s)
    if not math.isfinite(v):
        raise ValueError(f"Non-finite numeric value: {raw!r}")
    return v


def safe_int(raw: Any, default: Optional[int] = None) -> int:
    if raw is None or raw == "":
        if default is not None:
            return default
        raise ValueError("Missing integer field")
    return int(round(safe_float(raw)))


# =============================================================================
# 4. REFERENCE LOADERS (ECB FX & SQLITE UNIT REGISTRY)
# =============================================================================

class ReferenceDataLoader:
    """Loads daily ECB EUR/NOK reference rates and SQLite turbine asset registry."""

    def __init__(self, clock: OsloClockNormalizer) -> None:
        self.clock = clock

    def load_ecb_fx(self, path: Path, ctx: ConformationContext) -> Dict[str, float]:
        ctr = ctx.counter("ecb_fx_reference")
        fx: Dict[str, float] = {}
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                ctr.raw_records += 1
                try:
                    iso_d = self.clock.parse_date_iso(row["rate_date"])
                    rate = safe_float(row["eur_nok_mid"])
                    status = (row.get("publication_status") or "OFFICIAL").strip().upper()
                    if status in INACTIVE_LIFECYCLE_FLAGS:
                        ctr.retracted_or_diag_dropped += 1
                        continue
                    if not (FX_BOUNDS_EUR_NOK[0] <= rate <= FX_BOUNDS_EUR_NOK[1]):
                        ctr.malformed_rows += 1
                        continue
                    fx[iso_d] = rate
                except (KeyError, ValueError):
                    ctr.malformed_rows += 1
        ctr.conformed_rows = len(fx)
        ctx.fx_table = fx
        return fx

    def load_unit_registry(
        self, sqlite_path: Path, ctx: ConformationContext
    ) -> Tuple[Dict[str, Dict[str, Any]], Dict[Tuple[str, int], Dict[str, Any]]]:
        ctr = ctx.counter("turbine_outage_sqlite")
        conn = sqlite3.connect(str(sqlite_path))
        conn.row_factory = sqlite3.Row
        registry: Dict[str, Dict[str, Any]] = {}
        monthly_cond: Dict[Tuple[str, int], Dict[str, Any]] = {}
        try:
            cur = conn.cursor()
            for r in cur.execute(
                """
                SELECT unit_id, cascade_class, class_idx, runner_serial,
                       rated_head_m, commissioned_year
                FROM unit_registry
                ORDER BY unit_id
                """
            ):
                registry[str(r["unit_id"])] = {
                    "unit_id": str(r["unit_id"]),
                    "cascade_class": str(r["cascade_class"]),
                    "class_idx": int(r["class_idx"]),
                    "runner_serial": str(r["runner_serial"]),
                    "rated_head_m": float(r["rated_head_m"]),
                    "commissioned_year": int(r["commissioned_year"]),
                }
            for r in cur.execute(
                """
                SELECT unit_id, month_idx, forced_unavail_frac,
                       ambient_cavern_c, inspection_flag
                FROM monthly_condition_panel
                ORDER BY unit_id, month_idx
                """
            ):
                ctr.raw_records += 1
                uid = str(r["unit_id"])
                midx = int(r["month_idx"])
                monthly_cond[(uid, midx)] = {
                    "forced_unavail_frac": float(r["forced_unavail_frac"]),
                    "ambient_cavern_c": float(r["ambient_cavern_c"]),
                    "inspection_flag": str(r["inspection_flag"]),
                }
        finally:
            conn.close()
        ctr.conformed_rows = len(monthly_cond)
        ctx.unit_registry = registry
        return registry, monthly_cond


# =============================================================================
# 5. STREAM 1 CONFORMER: NESTED SCADA TUNNEL DISPATCH ENVELOPES (JSONL)
# =============================================================================

class ScadaTunnelEnvelopeConformer:
    """Conforms 4-level nested Storevatn SCADA JSONL envelopes to 12-hour shift rows.

    Handles:
      - Parent STATION_COLLECTOR roll-ups vs leaf UNIT_BAY records (BAY_U1..U3)
      - 12-hour operating shift blocks (S1_NIGHT 00:00-11:59 UTC, S2_DAY 12:00-23:59 UTC)
      - Mid-archive 2026-07-01 protocol cutover:
          * NK-SCADA-2025 (REGISTER_CUMULATIVE): cumulative MWh registers per bay
          * NK-SCADA-2026B (INTERVAL_DELTA): unsigned interval kWh + flow sign
      - AMENDED / RETRACTED revision precedence by (revision_seq, settlement_epoch)
      - Europe/Oslo October autumn DST fold reconciliation
    """

    def __init__(self, clock: OsloClockNormalizer) -> None:
        self.clock = clock

    def conform(self, jsonl_path: Path, ctx: ConformationContext) -> List[Dict[str, Any]]:
        ctr = ctx.counter("scada_tunnel_envelopes")
        policy = ctx.policy

        # Map logical slot (bay_id, operating_date, shift_code, node_tier, rev_bucket) -> best envelope record
        # When deduplicate_fold_revisions is False, duplicate fold/amended frames remain separate
        slot_records: Dict[Tuple[str, str, str, str, str], Dict[str, Any]] = {}
        anchors: Dict[str, Dict[str, float]] = {}

        with open(jsonl_path, "r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                ctr.raw_records += 1
                try:
                    env = json.loads(line)
                    meta = env["ingest_meta"]
                    hier = env["hierarchy"]
                    tele = env["telemetry"]
                    eblk = tele["energy_block"]
                except (json.JSONDecodeError, KeyError, TypeError):
                    ctr.malformed_rows += 1
                    continue

                lifecycle = str(meta.get("lifecycle_state", "ACTIVE")).strip().upper()
                node_tier = str(hier.get("node_tier", "")).strip().upper()
                bay_id = str(hier.get("bay_id", "")).strip().upper()
                op_date = self.clock.parse_date_iso(str(tele.get("operating_date", "")))
                shift_code = str(tele.get("shift_code", "S1_NIGHT")).strip().upper()
                if shift_code not in VALID_SHIFT_CODES:
                    ctr.malformed_rows += 1
                    continue
                rev_seq = safe_int(meta.get("revision_seq", 1))
                epoch_seq = safe_int(meta.get("settlement_epoch", 0))
                proto = str(meta.get("protocol_rev", "NK-SCADA-2025")).strip().upper()
                local_ts = str(meta.get("local_ts", f"{op_date}T23:00:00+01:00"))
                try:
                    _, is_fold = self.clock.parse_to_utc(local_ts)
                    if is_fold:
                        ctr.dst_fold_timestamps_seen += 1
                except ValueError:
                    ctr.malformed_rows += 1
                    continue

                if lifecycle == "OPENING_ANCHOR":
                    if node_tier == "UNIT_BAY":
                        anchors[bay_id] = {
                            "cum_pump_mwh": safe_float(eblk["cum_pump_mwh"]),
                            "cum_gen_mwh": safe_float(eblk["cum_gen_mwh"]),
                            "cum_storage_mwh": safe_float(eblk["cum_storage_mwh"]),
                        }
                    continue

                if node_tier in PARENT_NODE_TIERS:
                    ctr.parent_envelopes_seen += 1
                    if policy.prune_parent_collectors:
                        ctr.parent_envelopes_pruned += 1
                        continue

                if lifecycle in INACTIVE_LIFECYCLE_FLAGS:
                    if policy.deduplicate_fold_revisions:
                        ctr.retracted_or_diag_dropped += 1
                        continue

                if op_date >= policy.protocol_cutover_iso or proto == "NK-SCADA-2026B":
                    ctr.protocol_cutover_records += 1

                parsed_env = {
                    "envelope_id": str(env.get("envelope_id", f"LINE-{line_no}")),
                    "node_tier": node_tier,
                    "bay_id": bay_id,
                    "operating_date": op_date,
                    "shift_code": shift_code,
                    "protocol_rev": proto,
                    "revision_seq": rev_seq,
                    "settlement_epoch": epoch_seq,
                    "lifecycle_state": lifecycle,
                    "head_m": safe_float(tele["head_reading"]["value"]),
                    "energy_block": eblk,
                }

                # Canonical dedup key collapses revisions when sealed; unsealed retains extra rev slot
                rev_bucket = "CANON" if policy.deduplicate_fold_revisions else f"R{rev_seq}_{lifecycle}"
                slot_key = (bay_id, op_date, shift_code, node_tier, rev_bucket)

                existing = slot_records.get(slot_key)
                if existing is None:
                    slot_records[slot_key] = parsed_env
                else:
                    old_rank = (existing["revision_seq"], existing["settlement_epoch"], existing["envelope_id"])
                    new_rank = (parsed_env["revision_seq"], parsed_env["settlement_epoch"], parsed_env["envelope_id"])
                    if new_rank > old_rank:
                        slot_records[slot_key] = parsed_env
                    ctr.superseded_revisions_dropped += 1

        # Group by (bay_id, node_tier, rev_bucket) sorted by (operating_date, shift_code) so cumulative registers difference cleanly
        by_bay_stream: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = defaultdict(list)
        for (_, _, _, _, rev_bucket), rec in slot_records.items():
            by_bay_stream[(rec["bay_id"], rec["node_tier"], rev_bucket)].append(rec)

        shift_accum: Dict[Tuple[str, str], Dict[str, Any]] = {}
        for (bay_id, node_tier, rev_bucket), seq in sorted(by_bay_stream.items()):
            seq.sort(key=lambda r: (r["operating_date"], 0 if r["shift_code"] == "S1_NIGHT" else 1, r["envelope_id"]))
            prev_reg = dict(anchors.get(bay_id, {
                "cum_pump_mwh": 0.0,
                "cum_gen_mwh": 0.0,
                "cum_storage_mwh": 0.0,
            }))
            for rec in seq:
                eblk = rec["energy_block"]
                reg_mode = str(eblk.get("register_mode", "REGISTER_CUMULATIVE")).strip().upper()
                if reg_mode == "REGISTER_CUMULATIVE":
                    cur_p = safe_float(eblk["cum_pump_mwh"])
                    cur_g = safe_float(eblk["cum_gen_mwh"])
                    cur_s = safe_float(eblk["cum_storage_mwh"])
                    if "prev_cum_pump_mwh" in eblk and node_tier in PARENT_NODE_TIERS:
                        dp = cur_p - safe_float(eblk["prev_cum_pump_mwh"])
                        dg = cur_g - safe_float(eblk["prev_cum_gen_mwh"])
                        ds = cur_s - safe_float(eblk["prev_cum_storage_mwh"])
                    else:
                        dp = cur_p - prev_reg["cum_pump_mwh"]
                        dg = cur_g - prev_reg["cum_gen_mwh"]
                        ds = cur_s - prev_reg["cum_storage_mwh"]
                        prev_reg["cum_pump_mwh"] = cur_p
                        prev_reg["cum_gen_mwh"] = cur_g
                        prev_reg["cum_storage_mwh"] = cur_s
                    schema_era = "NK-SCADA-2025"
                elif reg_mode == "INTERVAL_DELTA":
                    unit = str(eblk.get("unit", "kWh"))
                    dp, conv1 = EngineeringUnitConverter.energy_to_mwh(safe_float(eblk["pump_qty"]), unit)
                    dg, conv2 = EngineeringUnitConverter.energy_to_mwh(safe_float(eblk["gen_qty"]), unit)
                    ds_abs, conv3 = EngineeringUnitConverter.energy_to_mwh(safe_float(eblk["storage_abs_qty"]), unit)
                    flow_sign = str(eblk.get("storage_flow_sign", "INFLOW")).strip().upper()
                    ds = ds_abs if flow_sign == "INFLOW" else -ds_abs
                    if conv1 or conv2 or conv3:
                        ctr.unit_conversions_applied += 1
                    schema_era = "NK-SCADA-2026B"
                else:
                    ctr.malformed_rows += 1
                    continue

                d_iso = rec["operating_date"]
                sh_code = rec["shift_code"]
                s_key = (d_iso, sh_code)
                if s_key not in shift_accum:
                    yr_i = int(d_iso[0:4])
                    mo_i = int(d_iso[5:7])
                    shift_accum[s_key] = {
                        "operating_date": d_iso,
                        "shift_code": sh_code,
                        "is_day_shift": 1 if sh_code == "S2_DAY" else 0,
                        "year": yr_i,
                        "month": mo_i,
                        "season_code": SEASON_MAP[mo_i],
                        "head_vals": [],
                        "e_pump_mwh": 0.0,
                        "e_gen_mwh": 0.0,
                        "delta_storage_mwh": 0.0,
                        "schema_era": schema_era,
                        "unit_count": 0,
                    }
                acc = shift_accum[s_key]
                acc["head_vals"].append(rec["head_m"])
                acc["e_pump_mwh"] += dp
                acc["e_gen_mwh"] += dg
                acc["delta_storage_mwh"] += ds
                acc["unit_count"] += 1
                acc["schema_era"] = schema_era

        out_rows: List[Dict[str, Any]] = []
        for s_key in sorted(shift_accum.keys(), key=lambda k: (k[0], 0 if k[1] == "S1_NIGHT" else 1)):
            acc = shift_accum[s_key]
            head_mean = statistics.fmean(acc["head_vals"])
            e_pump = acc["e_pump_mwh"]
            e_gen = acc["e_gen_mwh"]
            d_stor = acc["delta_storage_mwh"]
            net_out = e_gen + d_stor
            out_rows.append({
                "operating_date": acc["operating_date"],
                "shift_code": acc["shift_code"],
                "is_day_shift": acc["is_day_shift"],
                "year": acc["year"],
                "month": acc["month"],
                "season_code": acc["season_code"],
                "head_m": round(head_mean, 6),
                "head_dev_m": round(head_mean - 420.0, 6),
                "e_pump_mwh": round(e_pump, 6),
                "e_gen_mwh": round(e_gen, 6),
                "delta_storage_mwh": round(d_stor, 6),
                "net_output_mwh": round(net_out, 6),
                "schema_era": acc["schema_era"],
                "unit_count": acc["unit_count"],
            })

        ctr.conformed_rows = len(out_rows)
        return out_rows
'''


ETL_PART_2 = r'''

# =============================================================================
# 6. STREAM 2 CONFORMER: STATNETT NO5 HOURLY GRID TELEMETRY (CSV)
# =============================================================================

class StatnettTelemetryConformer:
    """Conforms Statnett NO5 hourly grid telemetry CSV (26,280 target hours).

    Resolves:
      - Power unit drift (kW vs MW) across load, wind, flows, wind imbalance, and intertie ramps
      - Europe/Oslo autumn DST fold clock disambiguation and 12-hour UTC shift assignment
      - Inactive heartbeat/diagnostic rows (DIAG_HEARTBEAT / RETRACTED)
      - Duplicate UTC hour revisions resolved by highest (revision_seq, batch_epoch)
    """

    POWER_COLUMNS = (
        "area_load_mw",
        "wind_no5_mw",
        "no5_no1_flow_mw",
        "wind_imbalance_mw",
        "intertie_flow_ramp_mw",
    )

    def __init__(self, clock: OsloClockNormalizer) -> None:
        self.clock = clock

    def conform(self, csv_path: Path, ctx: ConformationContext) -> List[Dict[str, Any]]:
        ctr = ctx.counter("statnett_hourly_telemetry")
        policy = ctx.policy
        by_slot: Dict[Tuple[str, str], Dict[str, Any]] = {}

        with open(csv_path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row_no, row in enumerate(reader, start=1):
                ctr.raw_records += 1
                try:
                    status = str(row.get("record_state", "ACTIVE")).strip().upper()
                    if status in INACTIVE_LIFECYCLE_FLAGS:
                        if policy.deduplicate_fold_revisions:
                            ctr.retracted_or_diag_dropped += 1
                            continue

                    raw_ts = str(row.get("obs_timestamp", "")).strip()
                    fold_hint = safe_int(row.get("dst_fold", 0), default=0)
                    utc_dt, is_fold = self.clock.parse_to_utc(raw_ts, fold_hint=fold_hint)
                    if is_fold:
                        ctr.dst_fold_timestamps_seen += 1
                    utc_hour = self.clock.format_utc_hour(utc_dt)
                    op_date = utc_hour[:10]
                    shift_code = "S1_NIGHT" if utc_dt.hour < 12 else "S2_DAY"

                    p_unit = str(row.get("power_unit", "MW")).strip().upper()
                    rev_seq = safe_int(row.get("revision_seq", 1), default=1)
                    batch_epoch = safe_int(row.get("batch_epoch", 100), default=100)

                    parsed_p: Dict[str, float] = {}
                    converted_any = False
                    for col in self.POWER_COLUMNS:
                        val_mw, conv = EngineeringUnitConverter.power_to_mw(safe_float(row[col]), p_unit)
                        parsed_p[col] = val_mw
                        converted_any = converted_any or conv
                    if converted_any:
                        ctr.unit_conversions_applied += 1

                    rec = {
                        "utc_hour": utc_hour,
                        "operating_date": op_date,
                        "shift_code": shift_code,
                        "area_load_mw": round(parsed_p["area_load_mw"], 6),
                        "wind_no5_mw": round(parsed_p["wind_no5_mw"], 6),
                        "hydro_reservoir_fill_pct": round(safe_float(row["hydro_reservoir_fill_pct"]), 6),
                        "precip_bergen_mm": round(safe_float(row["precip_bergen_mm"]), 6),
                        "air_deg_c_bergen": round(safe_float(row["air_deg_c_bergen"]), 4),
                        "freq_hz": round(safe_float(row["freq_hz"]), 4),
                        "no5_no1_flow_mw": round(parsed_p["no5_no1_flow_mw"], 6),
                        "wind_imbalance_mw": round(parsed_p["wind_imbalance_mw"], 6),
                        "intertie_flow_ramp_mw": round(parsed_p["intertie_flow_ramp_mw"], 6),
                        "no5_continental_spread_delta_nok": round(
                            safe_float(row["no5_continental_spread_delta_nok"]), 6
                        ),
                        "spilled_mwh": round(safe_float(row.get("spilled_mwh", 0.0), default=0.0), 6),
                        "inertia_gws": round(safe_float(row.get("inertia_gws", 145.0), default=145.0), 4),
                        "_rank": (rev_seq, batch_epoch, status == "ACTIVE", row_no),
                    }
                except (KeyError, ValueError):
                    ctr.malformed_rows += 1
                    continue

                slot_tag = "CANON" if policy.deduplicate_fold_revisions else f"R{rev_seq}_{status}"
                slot_key = (utc_hour, slot_tag)
                prev = by_slot.get(slot_key)
                if prev is None:
                    by_slot[slot_key] = rec
                else:
                    if rec["_rank"] > prev["_rank"]:
                        by_slot[slot_key] = rec
                    ctr.superseded_revisions_dropped += 1

        rows = sorted(by_slot.values(), key=lambda r: (r["utc_hour"], r["_rank"]))
        for r in rows:
            r.pop("_rank", None)
        ctr.conformed_rows = len(rows)
        return rows


# =============================================================================
# 7. STREAM 3 CONFORMER: NORD POOL NO5 SETTLEMENT LEDGER (4-LEVEL NESTED JSON)
# =============================================================================

class NordPoolSettlementConformer:
    """Conforms 4-level nested Nord Pool NO5 Pay-As-Bid winter reserve ledger.

    Hierarchy:
      ledger -> auction_days[] -> settlement_runs[] -> clearing_blocks[] -> bids[]

    Rules enforced when watermark epoch is sealed:
      - Keep only ACTIVE D+14_FINAL settlement runs (exclude D+1_PROVISIONAL / RETRACTED)
      - Exclude parent AREA_AGGREGATE summary blocks; retain leaf BIDDER_LOT records
      - Translate EUR-denominated bids into NOK/MWh via daily ECB EUR/NOK FX rate
      - Canonical ordering by (delivery_date, auction_id, bidder_slot)
    """

    def __init__(self, clock: OsloClockNormalizer) -> None:
        self.clock = clock

    def conform(self, json_path: Path, ctx: ConformationContext) -> List[Dict[str, Any]]:
        ctr = ctx.counter("nordpool_settlement_ledger")
        policy = ctx.policy

        with open(json_path, "r", encoding="utf-8") as fh:
            payload = json.load(fh)

        auction_days = payload.get("auction_days", [])
        lot_rows: List[Dict[str, Any]] = []

        for day_node in auction_days:
            try:
                delivery_date = self.clock.parse_date_iso(str(day_node["delivery_date"]))
                auction_id = str(day_node["auction_id"]).strip()
                n_declared = safe_int(day_node["n_competing_declared"])
                runs = list(day_node.get("settlement_runs", []))
            except (KeyError, ValueError, TypeError):
                ctr.malformed_rows += 1
                continue

            if policy.enforce_final_settlement_tombstones:
                eligible_runs = []
                for run in runs:
                    r_status = str(run.get("run_status", "")).strip().upper()
                    r_type = str(run.get("run_type", "")).strip().upper()
                    if r_status != "ACTIVE" or r_type != "D+14_FINAL":
                        ctr.retracted_or_diag_dropped += 1
                        continue
                    eligible_runs.append(run)
                if len(eligible_runs) > 1:
                    eligible_runs.sort(
                        key=lambda r: (
                            RUN_TYPE_PRECEDENCE.get(str(r.get("run_type", "")), 0),
                            str(r.get("published_utc", "")),
                            str(r.get("run_id", "")),
                        )
                    )
                    ctr.superseded_revisions_dropped += len(eligible_runs) - 1
                    selected_runs = [eligible_runs[-1]]
                else:
                    selected_runs = eligible_runs
            else:
                # Unsealed audit mode keeps every settlement run envelope on the ledger
                selected_runs = runs

            for run in selected_runs:
                r_type = str(run.get("run_type", "UNKNOWN")).strip().upper()
                blocks = run.get("clearing_blocks", [])
                for blk in blocks:
                    node_level = str(blk.get("node_level", "")).strip().upper()
                    ccy = str(blk.get("currency", "NOK")).strip().upper()
                    bids = blk.get("bids", [])

                    if node_level in PARENT_NODE_TIERS:
                        ctr.parent_envelopes_seen += len(bids)
                        if policy.prune_parent_collectors:
                            ctr.parent_envelopes_pruned += len(bids)
                            continue

                    for b_item in bids:
                        ctr.raw_records += 1
                        try:
                            slot_id = str(b_item["bidder_slot"]).strip()
                            raw_price = safe_float(b_item["price"])
                            price_nok, fx_applied, fx_used = EngineeringUnitConverter.price_to_nok(
                                raw_price,
                                ccy,
                                delivery_date,
                                ctx.fx_table,
                                apply_fx=policy.apply_ecb_spot_fx_translation,
                            )
                            if fx_used:
                                ctr.fx_conversions_applied += 1
                            lot_rows.append({
                                "auction_id": auction_id,
                                "delivery_date": delivery_date,
                                "n_competing": n_declared,
                                "bidder_slot": slot_id,
                                "bid_nok_mwh": round(price_nok, 6),
                                "original_currency": ccy,
                                "fx_rate_applied": round(fx_applied, 6),
                                "settlement_run": r_type,
                            })
                        except (KeyError, ValueError):
                            ctr.malformed_rows += 1

        lot_rows.sort(
            key=lambda r: (
                r["delivery_date"],
                r["auction_id"],
                r["settlement_run"],
                r["bidder_slot"],
            )
        )
        ctr.conformed_rows = len(lot_rows)
        return lot_rows


# =============================================================================
# 8. STREAM 4 CONFORMER: NORD POOL NO5 OFF-PEAK PUMPING PRICES (CSV)
# =============================================================================

class OffPeakPumpPriceConformer:
    """Conforms hourly NO5 off-peak pumping settlement price CSV (26,280 hours).

    Resolves:
      - Mixed EUR/MWh and NOK/MWh rows via daily ECB FX rates
      - Retracted provisional estimates (RETRACTED_ESTIMATE)
      - Duplicate UTC hours across Europe/Oslo October DST autumn folds
    """

    def __init__(self, clock: OsloClockNormalizer) -> None:
        self.clock = clock

    def conform(self, csv_path: Path, ctx: ConformationContext) -> List[Dict[str, Any]]:
        ctr = ctx.counter("offpeak_pumping_prices")
        policy = ctx.policy
        by_slot: Dict[Tuple[str, str], Dict[str, Any]] = {}

        with open(csv_path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row_no, row in enumerate(reader, start=1):
                ctr.raw_records += 1
                try:
                    status = str(row.get("settlement_status", "FINAL")).strip().upper()
                    if status in INACTIVE_LIFECYCLE_FLAGS:
                        if policy.deduplicate_fold_revisions:
                            ctr.retracted_or_diag_dropped += 1
                            continue

                    raw_ts = str(row["delivery_ts"]).strip()
                    fold_hint = safe_int(row.get("dst_fold", 0), default=0)
                    utc_dt, is_fold = self.clock.parse_to_utc(raw_ts, fold_hint=fold_hint)
                    if is_fold:
                        ctr.dst_fold_timestamps_seen += 1
                    utc_hour = self.clock.format_utc_hour(utc_dt)
                    delivery_date = utc_hour[:10]

                    ccy = str(row.get("currency", "NOK")).strip().upper()
                    raw_px = safe_float(row["spot_price"])
                    px_nok, fx_rate, fx_used = EngineeringUnitConverter.price_to_nok(
                        raw_px,
                        ccy,
                        delivery_date,
                        ctx.fx_table,
                        apply_fx=policy.apply_ecb_spot_fx_translation,
                    )
                    if fx_used:
                        ctr.fx_conversions_applied += 1

                    rev_seq = safe_int(row.get("revision_seq", 1), default=1)
                    is_winter_op = safe_int(row.get("is_winter_offpeak", 0), default=0)
                    rec = {
                        "utc_hour": utc_hour,
                        "delivery_date": delivery_date,
                        "is_winter_offpeak": is_winter_op,
                        "pump_price_nok_mwh": round(px_nok, 6),
                        "original_currency": ccy,
                        "fx_rate_applied": round(fx_rate, 6),
                        "_rank": (rev_seq, status == "FINAL", row_no),
                    }
                except (KeyError, ValueError):
                    ctr.malformed_rows += 1
                    continue

                slot_tag = "CANON" if policy.deduplicate_fold_revisions else f"R{rev_seq}_{status}"
                slot_key = (utc_hour, slot_tag)
                prev = by_slot.get(slot_key)
                if prev is None:
                    by_slot[slot_key] = rec
                else:
                    if rec["_rank"] > prev["_rank"]:
                        by_slot[slot_key] = rec
                    ctr.superseded_revisions_dropped += 1

        rows = sorted(by_slot.values(), key=lambda r: (r["utc_hour"], r["_rank"]))
        for r in rows:
            r.pop("_rank", None)
        ctr.conformed_rows = len(rows)
        return rows


# =============================================================================
# 9. STREAM 5 CONFORMER: GOVERNOR EVENT STREAMS (JSONL) + SQLITE CONDITION PANEL
# =============================================================================

class GovernorTurbinePanelConformer:
    """Conforms 4-level nested governor NDJSON joined with SQLite outage historian.

    Resolves:
      - Parent CASCADE_GROUP summary envelopes vs leaf TURBINE_NODE unit-months
      - AMENDED cavitation wear inspection corrections by (revision_seq, epoch_seq)
      - RETRACTED/diagnostic governor frames
      - Exact inner join to unit_registry and monthly_condition_panel in SQLite
    """

    def __init__(self, clock: OsloClockNormalizer) -> None:
        self.clock = clock

    def conform(
        self,
        jsonl_path: Path,
        registry: Dict[str, Dict[str, Any]],
        monthly_cond: Dict[Tuple[str, int], Dict[str, Any]],
        ctx: ConformationContext,
    ) -> List[Dict[str, Any]]:
        ctr = ctx.counter("governor_turbine_panel")
        policy = ctx.policy
        slot_map: Dict[Tuple[str, int, str, str], Dict[str, Any]] = {}

        with open(jsonl_path, "r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                ctr.raw_records += 1
                try:
                    env = json.loads(line)
                    hdr = env["stream_header"]
                    ref = env["asset_ref"]
                    pay = env["governor_payload"]
                except (json.JSONDecodeError, KeyError, TypeError):
                    ctr.malformed_rows += 1
                    continue

                tier = str(hdr.get("record_tier", "")).strip().upper()
                lifecycle = str(hdr.get("lifecycle_status", "ACTIVE")).strip().upper()
                rev_seq = safe_int(hdr.get("revision_seq", 1), default=1)
                epoch_seq = safe_int(hdr.get("epoch_seq", 0), default=0)

                if tier in PARENT_NODE_TIERS:
                    ctr.parent_envelopes_seen += 1
                    if policy.prune_parent_collectors:
                        ctr.parent_envelopes_pruned += 1
                        continue

                if lifecycle in INACTIVE_LIFECYCLE_FLAGS:
                    if policy.deduplicate_fold_revisions:
                        ctr.retracted_or_diag_dropped += 1
                        continue

                uid = str(ref.get("unit_id", "")).strip().upper()
                midx = safe_int(ref.get("month_idx", -1), default=-1)
                wear_x = safe_int(pay.get("cavitation_wear_idx", -1), default=-1)
                overhaul_d = safe_int(pay.get("overhaul_triggered", -1), default=-1)
                next_x = safe_int(pay.get("post_interval_wear_idx", -1), default=-1)

                if not (WEAR_STATE_BOUNDS[0] <= wear_x <= WEAR_STATE_BOUNDS[1]):
                    ctr.malformed_rows += 1
                    continue
                if overhaul_d not in (0, 1):
                    ctr.malformed_rows += 1
                    continue
                if not (WEAR_STATE_BOUNDS[0] <= next_x <= WEAR_STATE_BOUNDS[1]):
                    ctr.malformed_rows += 1
                    continue

                reg_info = registry.get(uid)
                cond_info = monthly_cond.get((uid, midx))
                if reg_info is None:
                    # Parent cascade rows map to cascade_code metadata when unpruned
                    c_code = str(ref.get("cascade_code", "HIGH_HEAD")).strip().upper()
                    c_idx = 0 if c_code == "LOW_HEAD" else 1
                    forced_u = safe_float(pay.get("fallback_forced_frac", 0.015), default=0.015)
                    amb_c = safe_float(pay.get("bearing_temp_c", 38.0), default=38.0) - 26.0
                else:
                    c_code = reg_info["cascade_class"]
                    c_idx = reg_info["class_idx"]
                    if cond_info is None:
                        ctr.malformed_rows += 1
                        continue
                    forced_u = cond_info["forced_unavail_frac"]
                    amb_c = cond_info["ambient_cavern_c"]

                rec = {
                    "unit_id": uid,
                    "cascade_class": c_code,
                    "class_idx": c_idx,
                    "month_idx": midx,
                    "wear_state_x": wear_x,
                    "overhaul_decision_d": overhaul_d,
                    "next_wear_state_x": next_x,
                    "forced_unavail_frac": round(forced_u, 6),
                    "ambient_cavern_c": round(amb_c, 4),
                    "_rank": (rev_seq, epoch_seq, lifecycle == "AMENDED", str(env.get("event_uid", f"L{line_no}"))),
                }

                rev_bucket = "CANON" if policy.deduplicate_fold_revisions else f"R{rev_seq}_{lifecycle}"
                slot_key = (uid, midx, tier, rev_bucket)
                prev = slot_map.get(slot_key)
                if prev is None:
                    slot_map[slot_key] = rec
                else:
                    if rec["_rank"] > prev["_rank"]:
                        slot_map[slot_key] = rec
                    ctr.superseded_revisions_dropped += 1

        rows = sorted(slot_map.values(), key=lambda r: (r["class_idx"], r["unit_id"], r["month_idx"], r["_rank"]))
        for r in rows:
            r.pop("_rank", None)
        ctr.conformed_rows = len(rows)
        return rows


# =============================================================================
# 10. CSV SERIALIZATION AND STRUCTURAL HEALTH AUDITOR (V01..V06)
# =============================================================================

class StagedOutputWriter:
    """Writes canonical UTF-8 LF CSV files and computes SHA-256 digests."""

    FIELDNAMES = {
        "station_shifts": [
            "operating_date", "shift_code", "is_day_shift", "year", "month", "season_code",
            "head_m", "head_dev_m", "e_pump_mwh", "e_gen_mwh",
            "delta_storage_mwh", "net_output_mwh", "schema_era", "unit_count",
        ],
        "statnett_hourly": [
            "utc_hour", "operating_date", "shift_code", "area_load_mw", "wind_no5_mw",
            "hydro_reservoir_fill_pct", "precip_bergen_mm", "air_deg_c_bergen",
            "freq_hz", "no5_no1_flow_mw", "wind_imbalance_mw",
            "intertie_flow_ramp_mw", "no5_continental_spread_delta_nok",
            "spilled_mwh", "inertia_gws",
        ],
        "reserve_auctions": [
            "auction_id", "delivery_date", "n_competing", "bidder_slot",
            "bid_nok_mwh", "original_currency", "fx_rate_applied",
            "settlement_run",
        ],
        "offpeak_prices": [
            "utc_hour", "delivery_date", "is_winter_offpeak",
            "pump_price_nok_mwh", "original_currency", "fx_rate_applied",
        ],
        "turbine_panel": [
            "unit_id", "cascade_class", "class_idx", "month_idx",
            "wear_state_x", "overhaul_decision_d", "next_wear_state_x",
            "forced_unavail_frac", "ambient_cavern_c",
        ],
    }

    @classmethod
    def write_csv(cls, key: str, rows: List[Dict[str, Any]], out_dir: Path) -> Tuple[Path, str]:
        out_path = out_dir / STAGED_FILES[key]
        cols = cls.FIELDNAMES[key]
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            writer = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow({c: r[c] for c in cols})
        return out_path, compute_file_sha256(out_path)


class StructuralHealthAuditor:
    """Runs V01..V06 operational structural checks on conformed stage tables.

    Checks verify structural completeness, finite numerical bounds, calendar
    horizon coverage, and schema conformance across all five staged tables.
    """

    @staticmethod
    def run_all(
        station_rows: List[Dict[str, Any]],
        statnett_rows: List[Dict[str, Any]],
        auction_rows: List[Dict[str, Any]],
        offpeak_rows: List[Dict[str, Any]],
        panel_rows: List[Dict[str, Any]],
        ctx: ConformationContext,
    ) -> List[CheckOutcome]:
        outcomes: List[CheckOutcome] = []

        # V01: 12-hour shift station dispatch table non-empty, bounded head, full 2025-2027 span
        d_dates = [r["operating_date"] for r in station_rows]
        shifts_seen = sorted({str(r["shift_code"]) for r in station_rows})
        head_ok = all(STATION_HEAD_BOUNDS_M[0] <= float(r["head_m"]) <= STATION_HEAD_BOUNDS_M[1] for r in station_rows)
        span_ok = bool(d_dates) and d_dates[0] == ARCHIVE_START_DATE and d_dates[-1] == ARCHIVE_END_DATE
        v01_ok = len(station_rows) >= HEALTH_MIN_STATION_SHIFTS and head_ok and span_ok and shifts_seen == ["S1_NIGHT", "S2_DAY"]
        outcomes.append(CheckOutcome(
            check_id="V01",
            title="Station 12-hour shift envelope span and head bounds",
            passed=v01_ok,
            observed=f"rows={len(station_rows)}, shifts={shifts_seen}, span={d_dates[0] if d_dates else 'NONE'}..{d_dates[-1] if d_dates else 'NONE'}",
            threshold=f"rows>={HEALTH_MIN_STATION_SHIFTS}, head in {STATION_HEAD_BOUNDS_M}",
        ))

        # V02: Statnett hourly telemetry completeness, frequency, and intraday volatility bounds
        freq_ok = all(FREQ_BOUNDS_HZ[0] <= float(r["freq_hz"]) <= FREQ_BOUNDS_HZ[1] for r in statnett_rows)
        vol_ok = all(
            abs(float(r["wind_imbalance_mw"])) <= VOLATILITY_ABS_BOUND
            and abs(float(r["intertie_flow_ramp_mw"])) <= VOLATILITY_ABS_BOUND
            and abs(float(r["no5_continental_spread_delta_nok"])) <= VOLATILITY_ABS_BOUND
            for r in statnett_rows
        )
        v02_ok = len(statnett_rows) >= HEALTH_MIN_HOURLY_ROWS and freq_ok and vol_ok
        outcomes.append(CheckOutcome(
            check_id="V02",
            title="Statnett hourly telemetry completeness and frequency",
            passed=v02_ok,
            observed=f"rows={len(statnett_rows)}, freq_ok={freq_ok}, vol_ok={vol_ok}",
            threshold=f"rows>={HEALTH_MIN_HOURLY_ROWS}, freq in {FREQ_BOUNDS_HZ}",
        ))

        # V03: Reserve auction lot pricing bounds and competing bidder cardinality
        px_ok = all(POWER_PRICE_BOUNDS_NOK[0] <= float(r["bid_nok_mwh"]) <= POWER_PRICE_BOUNDS_NOK[1] for r in auction_rows)
        n_set = sorted({int(r["n_competing"]) for r in auction_rows})
        v03_ok = len(auction_rows) >= HEALTH_MIN_AUCTION_LOTS and px_ok and n_set == [3, 4, 5]
        outcomes.append(CheckOutcome(
            check_id="V03",
            title="Nord Pool reserve auction pricing and bidder cardinality",
            passed=v03_ok,
            observed=f"rows={len(auction_rows)}, n_classes={n_set}, price_ok={px_ok}",
            threshold=f"rows>={HEALTH_MIN_AUCTION_LOTS}, n_classes=[3,4,5]",
        ))

        # V04: Off-peak hourly pumping settlement prices and winter window coverage
        op_px_ok = all(POWER_PRICE_BOUNDS_NOK[0] <= float(r["pump_price_nok_mwh"]) <= POWER_PRICE_BOUNDS_NOK[1] for r in offpeak_rows)
        winter_cnt = sum(1 for r in offpeak_rows if int(r["is_winter_offpeak"]) == 1)
        v04_ok = len(offpeak_rows) >= HEALTH_MIN_HOURLY_ROWS and winter_cnt >= 7000 and op_px_ok
        outcomes.append(CheckOutcome(
            check_id="V04",
            title="NO5 off-peak hourly price continuity and winter coverage",
            passed=v04_ok,
            observed=f"rows={len(offpeak_rows)}, winter_offpeak={winter_cnt}, price_ok={op_px_ok}",
            threshold=f"rows>={HEALTH_MIN_HOURLY_ROWS}, winter_offpeak>=7000",
        ))

        # V05: Turbine wear and overhaul panel state bounds and binary actions
        wear_ok = all(
            WEAR_STATE_BOUNDS[0] <= int(r["wear_state_x"]) <= WEAR_STATE_BOUNDS[1]
            and WEAR_STATE_BOUNDS[0] <= int(r["next_wear_state_x"]) <= WEAR_STATE_BOUNDS[1]
            and int(r["overhaul_decision_d"]) in (0, 1)
            for r in panel_rows
        )
        classes_seen = sorted({str(r["cascade_class"]) for r in panel_rows})
        v05_ok = len(panel_rows) >= HEALTH_MIN_PANEL_ROWS and wear_ok and classes_seen == ["HIGH_HEAD", "LOW_HEAD"]
        outcomes.append(CheckOutcome(
            check_id="V05",
            title="Reversible turbine panel wear bounds and cascade coverage",
            passed=v05_ok,
            observed=f"rows={len(panel_rows)}, classes={classes_seen}, wear_ok={wear_ok}",
            threshold=f"rows>={HEALTH_MIN_PANEL_ROWS}, classes=['HIGH_HEAD','LOW_HEAD']",
        ))

        # V06: Cross-stream shift/calendar alignment and ECB FX reference completeness
        fx_ok = len(ctx.fx_table) >= 1095
        statnett_shifts = {(r["operating_date"], r["shift_code"]) for r in statnett_rows}
        station_shifts_covered = all((r["operating_date"], r["shift_code"]) in statnett_shifts for r in station_rows)
        v06_ok = fx_ok and station_shifts_covered
        outcomes.append(CheckOutcome(
            check_id="V06",
            title="Cross-stream shift alignment and ECB FX completeness",
            passed=v06_ok,
            observed=f"fx_days={len(ctx.fx_table)}, station_shifts_in_statnett={station_shifts_covered}",
            threshold="fx_days>=1095, 100% station shift join coverage",
        ))

        ctx.checks = outcomes
        return outcomes


# =============================================================================
# 11. MAIN PIPELINE ORCHESTRATOR AND WATERMARK EPOCH SEAL
# =============================================================================

class NordfjordConformationPipeline:
    """End-to-end Storevatn PSH multi-stream conformation pipeline."""

    def __init__(self, quiet: bool = False) -> None:
        self.quiet = quiet
        self.clock = OsloClockNormalizer()
        self.ref_loader = ReferenceDataLoader(self.clock)
        self.scada_conformer = ScadaTunnelEnvelopeConformer(self.clock)
        self.statnett_conformer = StatnettTelemetryConformer(self.clock)
        self.auction_conformer = NordPoolSettlementConformer(self.clock)
        self.offpeak_conformer = OffPeakPumpPriceConformer(self.clock)
        self.governor_conformer = GovernorTurbinePanelConformer(self.clock)

    def _log(self, msg: str) -> None:
        if not self.quiet:
            print(msg, flush=True)

    @staticmethod
    def _verify_required_inputs(input_dir: Path) -> Dict[str, Path]:
        resolved: Dict[str, Path] = {}
        missing: List[str] = []
        for key, fname in RAW_FILES.items():
            fpath = input_dir / fname
            if not fpath.is_file():
                missing.append(fname)
            else:
                resolved[key] = fpath
        if missing:
            raise FileNotFoundError(
                f"Missing required archive files under {input_dir}: {', '.join(missing)}"
            )
        return resolved

    def _commit_watermark_epoch_seal(self, ctx: ConformationContext) -> None:
        """Seals the batch watermark ledger for authoritative settlement replay.

        Transitions the active conformation policy from streaming audit pass-through
        to finalized production conformation across all five operational feeds:
          - Parent/collector tier pruning (STATION_COLLECTOR, AREA_AGGREGATE, CASCADE_GROUP)
          - Final D+14_FINAL settlement tombstone enforcement
          - Daily ECB EUR/NOK FX translation on EUR-denominated settlement rows
          - Europe/Oslo DST fold and amended revision deduplication
        """
        ctx.policy.epoch_sealed = True
        ctx.policy.seal_token = f"SEAL-{FACILITY_CODE}-{PIPELINE_BUILD_DATE}"
        ctx.policy.prune_parent_collectors = True
        ctx.policy.enforce_final_settlement_tombstones = True
        ctx.policy.apply_ecb_spot_fx_translation = True
        ctx.policy.deduplicate_fold_revisions = True

    def execute(self, input_dir: Path, output_dir: Path) -> Dict[str, Any]:
        output_dir.mkdir(parents=True, exist_ok=True)
        paths = self._verify_required_inputs(input_dir)
        ctx = ConformationContext(
            input_dir=input_dir,
            output_dir=output_dir,
            run_started_utc=f"{PIPELINE_BUILD_DATE}T08:00:00Z",
        )

        self._log(f"[NK-ETL v{PIPELINE_VERSION}] Starting conformation from {input_dir}")

        # Authoritative batch watermark seal before stream conformation
        self._commit_watermark_epoch_seal(ctx)

        # Stage 0: Reference loaders (ECB daily FX table + SQLite turbine registry)
        self.ref_loader.load_ecb_fx(paths["ecb_fx_csv"], ctx)
        registry, monthly_cond = self.ref_loader.load_unit_registry(paths["outage_sqlite"], ctx)
        self._log(f"  [REF] Loaded {len(ctx.fx_table)} ECB FX dates and {len(registry)} registered turbine units")

        # Stage 1: Nested SCADA tunnel dispatch envelopes -> 12-hour shift energy balance
        station_rows = self.scada_conformer.conform(paths["scada_jsonl"], ctx)
        _, sha_st = StagedOutputWriter.write_csv("station_shifts", station_rows, output_dir)
        ctx.counter("scada_tunnel_envelopes").sha256_output = sha_st

        # Stage 2: Statnett NO5 hourly grid telemetry -> conformed hourly spine
        statnett_rows = self.statnett_conformer.conform(paths["statnett_csv"], ctx)
        _, sha_sn = StagedOutputWriter.write_csv("statnett_hourly", statnett_rows, output_dir)
        ctx.counter("statnett_hourly_telemetry").sha256_output = sha_sn

        # Stage 3: Nord Pool NO5 4-level settlement ledger -> conformed winter auction lots
        auction_rows = self.auction_conformer.conform(paths["auctions_json"], ctx)
        _, sha_au = StagedOutputWriter.write_csv("reserve_auctions", auction_rows, output_dir)
        ctx.counter("nordpool_settlement_ledger").sha256_output = sha_au

        # Stage 4: Nord Pool NO5 off-peak pumping prices -> conformed hourly NOK series
        offpeak_rows = self.offpeak_conformer.conform(paths["offpeak_csv"], ctx)
        _, sha_op = StagedOutputWriter.write_csv("offpeak_prices", offpeak_rows, output_dir)
        ctx.counter("offpeak_pumping_prices").sha256_output = sha_op

        # Stage 5: Governor NDJSON event streams + SQLite condition panel -> 24-unit panel
        panel_rows = self.governor_conformer.conform(paths["governor_jsonl"], registry, monthly_cond, ctx)
        _, sha_pn = StagedOutputWriter.write_csv("turbine_panel", panel_rows, output_dir)
        ctx.counter("governor_turbine_panel").sha256_output = sha_pn

        # Stage 6: Structural health checks V01..V06
        checks = StructuralHealthAuditor.run_all(
            station_rows, statnett_rows, auction_rows, offpeak_rows, panel_rows, ctx
        )
        passed_n = sum(1 for c in checks if c.passed)

        # Compute summary control totals for operational audit trail
        winter_op_prices = [float(r["pump_price_nok_mwh"]) for r in offpeak_rows if int(r["is_winter_offpeak"]) == 1]
        report = {
            "pipeline_version": PIPELINE_VERSION,
            "facility_code": FACILITY_CODE,
            "bidding_zone": BIDDING_ZONE,
            "timezone": LOCAL_TIMEZONE_NAME,
            "watermark_seal_token": ctx.policy.seal_token,
            "clock_stats": {
                "iso_parses": self.clock.iso_format_parses,
                "norwegian_dot_parses": self.clock.dot_format_parses,
                "oslo_dst_fold_events": self.clock.fold_events,
            },
            "control_totals": {
                "station_shift_rows": len(station_rows),
                "station_total_pump_mwh": round(sum(float(r["e_pump_mwh"]) for r in station_rows), 4),
                "station_total_net_out_mwh": round(sum(float(r["net_output_mwh"]) for r in station_rows), 4),
                "statnett_hourly_rows": len(statnett_rows),
                "auction_lot_rows": len(auction_rows),
                "auction_unique_events": len({r["auction_id"] for r in auction_rows}),
                "auction_mean_bid_nok_mwh": round(
                    statistics.fmean(float(r["bid_nok_mwh"]) for r in auction_rows), 4
                ) if auction_rows else 0.0,
                "offpeak_hourly_rows": len(offpeak_rows),
                "offpeak_winter_hours": len(winter_op_prices),
                "offpeak_winter_mean_nok_mwh": round(
                    statistics.fmean(winter_op_prices), 4
                ) if winter_op_prices else 0.0,
                "turbine_panel_rows": len(panel_rows),
                "turbine_overhaul_events": sum(int(r["overhaul_decision_d"]) for r in panel_rows),
            },
            "stream_counters": {k: dataclasses.asdict(v) for k, v in ctx.counters.items()},
            "health_checks": [dataclasses.asdict(c) for c in checks],
            "health_summary": f"{passed_n}/{len(checks)} PASS",
        }

        report_path = output_dir / STAGED_FILES["audit_report"]
        with open(report_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2, sort_keys=True)
            fh.write("\n")

        for c in checks:
            tag = "PASS" if c.passed else "FAIL"
            self._log(f"  [{tag}] {c.check_id}: {c.title} ({c.observed})")
        self._log(f"[NK-ETL v{PIPELINE_VERSION}] Complete: {report['health_summary']} -> {output_dir}")
        return report


# =============================================================================
# 12. ARCHIVE EXTRACTION HELPER AND COMMAND-LINE ENTRY POINT
# =============================================================================

def _resolve_input_source(raw_input: str) -> Tuple[Path, Optional[Path]]:
    """Accepts either an extracted archive directory or a raw .zip bundle."""
    p = Path(raw_input).expanduser().resolve()
    if p.is_dir():
        return p, None
    if p.is_file() and p.suffix.lower() == ".zip":
        import tempfile
        tmp_dir = Path(tempfile.mkdtemp(prefix="nk_scada_unzip_"))
        with zipfile.ZipFile(p, "r") as zf:
            zf.extractall(tmp_dir)
        # Support either flat zip or single nested directory inside zip
        if not (tmp_dir / RAW_FILES["ecb_fx_csv"]).is_file():
            subdirs = [d for d in tmp_dir.iterdir() if d.is_dir()]
            if len(subdirs) == 1 and (subdirs[0] / RAW_FILES["ecb_fx_csv"]).is_file():
                return subdirs[0], tmp_dir
        return tmp_dir, tmp_dir
    raise FileNotFoundError(f"Input path is neither a directory nor a zip archive: {raw_input}")


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nordfjord_legacy_scada_etl.py",
        description="Nordfjord Kraftsamband AS Storevatn PSH multi-stream conformation pipeline.",
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Path to raw operational export directory or zip archive.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Destination directory for conformed CSV tables and audit report.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress console progress lines; exit code still reflects check status.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_arg_parser().parse_args(argv)
    import shutil
    src_dir, cleanup_dir = _resolve_input_source(args.input_dir)
    try:
        pipeline = NordfjordConformationPipeline(quiet=args.quiet)
        report = pipeline.execute(src_dir, Path(args.output_dir).expanduser().resolve())
        all_passed = all(c["passed"] for c in report["health_checks"])
        return 0 if all_passed else 2
    finally:
        if cleanup_dir is not None and cleanup_dir.exists():
            shutil.rmtree(cleanup_dir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
'''


def render_etl_source() -> str:
    """Return the complete pure-stdlib source for nordfjord_legacy_scada_etl.py."""
    return ETL_PART_1.lstrip("\n") + "\n" + ETL_PART_2.lstrip("\n")


def write_etl_script(target_path: str) -> int:
    """Write nordfjord_legacy_scada_etl.py and return its line count."""
    src = render_etl_source()
    with open(target_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(src)
    return len(src.splitlines())
