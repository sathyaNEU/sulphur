#!/usr/bin/env python3
"""Emit the ~1,120-line pure-stdlib South Australian utility ETL pipeline (torrens_energy_balance_etl.py)."""

from __future__ import annotations

import os

ETL_SCRIPT = r'''#!/usr/bin/env python3
"""
Torrens Valley Energy Co-operative Ltd -- Operational Telemetry Conformation Pipeline
=====================================================================================

Module:      torrens_energy_balance_etl.py
Version:     4.0.0
Maintainer:  Jim Andrade, SCADA and Telemetry Data Engineering (Adelaide Operations)
Effective:   2028-02-08
Compliance:  Schedule TVEC-ULR-2028 Section 1.2 (Telemetry Conformation and Staging)

Purpose
-------
Conforms heterogeneous operational distribution archives exported from Torrens Valley
Energy Co-operative Ltd field historians into canonical UTC engineering tables:

  1. Medium-voltage 15-minute integrating-meter feeder current archive (CSV):
       mv_feeder_15min_current_2025_2027.csv -> staged_feeder_15min_current.csv
  2. Irregular feeder power-quality harmonic current polls (NDJSON):
       inverter_harmonic_current_polls_2025_2027.ndjson -> staged_harmonic_polls.csv
  3. Unlabelled-phase single-phase lateral hourly current archive (CSV):
       lateral_hourly_current_2025_2027.csv -> staged_lateral_hourly_current.csv
  4. Zone substation neutral-bond CT monitoring database (SQLite 3):
       substation_neutral_ct_2025_2027.sqlite -> staged_substation_neutral_ct.csv
  5. FY2028-FY2031 48-lateral hourly forecast operating profiles (CSV):
       lateral_fy2028_2031_profiles.csv -> staged_lateral_fy_profiles.csv

Standard Library Only
---------------------
Uses Python 3.10+ standard library modules exclusively (sqlite3, json, csv, math,
datetime, zoneinfo, hashlib, pathlib, argparse, dataclasses, collections, re).

CLI Usage
---------
  python3 torrens_energy_balance_etl.py --input-dir <raw_exports> --output-dir <staged_dir>
"""

from __future__ import annotations

import argparse
import collections
import csv
import dataclasses
import datetime as dt
import hashlib
import itertools
import json
import math
import os
import pathlib
import re
import sqlite3
import statistics
import sys
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo

PIPELINE_NAME = "torrens_energy_balance_etl"
PIPELINE_VERSION = "4.0.0"
OPERATING_TZ_NAME = "Australia/Adelaide"
OPERATING_TZ = ZoneInfo(OPERATING_TZ_NAME)
UTC_TZ = dt.timezone.utc
EPOCH_2025_UTC = dt.datetime(2025, 1, 1, 0, 0, 0, tzinfo=UTC_TZ)
AS_OF_CUTOFF_UTC = dt.datetime(2028, 2, 14, 23, 59, 59, tzinfo=UTC_TZ)
MODBUS_16BIT_MODULUS = 65536
MODBUS_ROLLOVER_HIGH = 58000
MODBUS_ROLLOVER_LOW = 7500

QUARANTINE_STATUS_CODES = frozenset({
    "COMMISSION_TEST",
    "LOOPBACK_DRILL",
    "METER_LAB_BENCH",
    "SIM_INJECT",
    "RTU_WARMUP",
    "CAL_CHECK_SKIP",
})

VALID_STATUS_CODES = frozenset({
    "OK",
    "VALID",
    "SETTLED",
    "RECONCILED",
    "VERIFIED",
    "AMENDED",
    "NOMINAL",
    "PLANNED_ACTIVE",
})

SA_OPERATING_ZONES = frozenset({
    "Adelaide Hills",
    "Barossa",
    "Fleurieu",
    "Eyre",
})

CANONICAL_SUBSTATION_ALIASES: Mapping[str, str] = {
    "MT_BARKER_ZS": "Mount Barker ZS",
    "MT BARKER": "Mount Barker ZS",
    "MOUNT BARKER ZS": "Mount Barker ZS",
    "HAHNDORF_ZS": "Hahndorf ZS",
    "HAHNDORF": "Hahndorf ZS",
    "HAHNDORF ZS": "Hahndorf ZS",
    "TANUNDA_ZS": "Tanunda ZS",
    "TANUNDA": "Tanunda ZS",
    "TANUNDA ZS": "Tanunda ZS",
    "NURIOOTPA_ZS": "Nuriootpa ZS",
    "NURIOOTPA": "Nuriootpa ZS",
    "NURIOOTPA ZS": "Nuriootpa ZS",
    "GAWLER_EAST_ZS": "Gawler East ZS",
    "GAWLER EAST": "Gawler East ZS",
    "GAWLER EAST ZS": "Gawler East ZS",
    "VICTOR_HARBOR_ZS": "Victor Harbor ZS",
    "VICTOR HARBOR": "Victor Harbor ZS",
    "VICTOR HARBOR ZS": "Victor Harbor ZS",
    "GOOLWA_ZS": "Goolwa ZS",
    "GOOLWA": "Goolwa ZS",
    "GOOLWA ZS": "Goolwa ZS",
    "STRATHALBYN_ZS": "Strathalbyn ZS",
    "STRATHALBYN": "Strathalbyn ZS",
    "STRATHALBYN ZS": "Strathalbyn ZS",
    "PORT_LINCOLN_ZS": "Port Lincoln ZS",
    "PORT LINCOLN": "Port Lincoln ZS",
    "PORT LINCOLN ZS": "Port Lincoln ZS",
    "TUMBY_BAY_ZS": "Tumby Bay ZS",
    "TUMBY BAY": "Tumby Bay ZS",
    "TUMBY BAY ZS": "Tumby Bay ZS",
    "CUMMINS_ZS": "Cummins ZS",
    "CUMMINS": "Cummins ZS",
    "CUMMINS ZS": "Cummins ZS",
    "CLARE_VALLEY_ZS": "Clare Valley ZS",
    "CLARE VALLEY": "Clare Valley ZS",
    "CLARE VALLEY ZS": "Clare Valley ZS",
}

BATCH_EXP_RE = re.compile(r"^EXP-(\d{4})Q([1-4])-R(\d{1,3})(?:-(BF|BK|CORR))?$", re.IGNORECASE)
BATCH_HIST_RE = re.compile(r"^HIST-(\d{4})-B(\d{1,4})$", re.IGNORECASE)
BATCH_REL_RE = re.compile(r"^REL-(\d{4})-(\d{2})-V(\d{1,3})$", re.IGNORECASE)
REV_SUFFIX_RE = re.compile(r"(?:-REV\d+|_REV\d+|~F[01]|#DUP\d+)$", re.IGNORECASE)
LOCAL_DMY_RE = re.compile(
    r"^(\d{2})/(\d{2})/(\d{4})\s+(\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?\s*(ACST|ACDT|UTC|Z)?$"
)
ISO_OFFSET_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})[T\s](\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?"
    r"(Z|[+-]\d{2}:?\d{2})?(?:\s*\[FOLD=([01])\])?$"
)


# =============================================================================
# 1. DATA CLASSES & DIAGNOSTIC AUDIT STRUCTURES
# =============================================================================

@dataclasses.dataclass(frozen=True)
class BatchRank:
    """Monotonic precedence tuple for operational historian export batches."""

    epoch_year: int
    epoch_quarter: int
    revision: int
    tier_priority: int
    raw_label: str

    def as_tuple(self) -> Tuple[int, int, int, int]:
        return (self.epoch_year, self.epoch_quarter, self.tier_priority, self.revision)


@dataclasses.dataclass
class StreamMetrics:
    """Per-stream row accounting, quarantine counts, and checksum tracking."""

    stream_name: str
    source_file: str
    raw_rows: int = 0
    quarantined_diagnostic: int = 0
    quarantined_malformed: int = 0
    quarantined_range: int = 0
    superseded_duplicates: int = 0
    stale_backfills_rejected: int = 0
    dst_fold_realigned: int = 0
    sequence_rollovers_unwrapped: int = 0
    unit_conversions: int = 0
    staged_rows: int = 0
    min_ts_utc: str = ""
    max_ts_utc: str = ""
    staged_sha256: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)


@dataclasses.dataclass
class QuarantineEntry:
    """Audit record for a quarantined operational frame."""

    stream_name: str
    source_row: int
    reason: str
    raw_key: str
    status_code: str


@dataclasses.dataclass(frozen=True)
class ValidationCheck:
    """Structured result of a post-staging engineering verification rule."""

    check_id: str
    stream_name: str
    passed: bool
    detail: str


@dataclasses.dataclass
class WatermarkSlot:
    """Active winning candidate held in memory for a canonical natural key."""

    canonical_key: str
    rank_tuple: Tuple[int, ...]
    payload: Dict[str, Any]
    source_row: int


# =============================================================================
# 2. EXPORT BATCH RANKING & REVISION NORMALIZATION
# =============================================================================

class ExportBatchRanker:
    """Parses Torrens Valley historian export batch identifiers into total precedence order."""

    def __init__(self) -> None:
        self._cache: Dict[str, BatchRank] = {}

    def parse(self, batch_id: str) -> BatchRank:
        cleaned = (batch_id or "").strip()
        if cleaned in self._cache:
            return self._cache[cleaned]

        m = BATCH_EXP_RE.match(cleaned)
        if m:
            yr = int(m.group(1))
            qtr = int(m.group(2))
            rev = int(m.group(3))
            tag = (m.group(4) or "").upper()
            # Backfill extracts carry lower precedence than regular or correction releases
            tier = 1 if tag in ("BF", "BK") else (3 if tag == "CORR" else 2)
            rank = BatchRank(yr, qtr, rev, tier, cleaned)
            self._cache[cleaned] = rank
            return rank

        m_hist = BATCH_HIST_RE.match(cleaned)
        if m_hist:
            yr = int(m_hist.group(1))
            bno = int(m_hist.group(2))
            rank = BatchRank(yr, 1, bno, 1, cleaned)
            self._cache[cleaned] = rank
            return rank

        m_rel = BATCH_REL_RE.match(cleaned)
        if m_rel:
            yr = int(m_rel.group(1))
            mo = int(m_rel.group(2))
            qtr = ((mo - 1) // 3) + 1
            ver = int(m_rel.group(3))
            rank = BatchRank(yr, qtr, ver, 2, cleaned)
            self._cache[cleaned] = rank
            return rank

        # Unrecognized batch tag receives lowest epoch priority
        rank = BatchRank(1970, 1, 0, 0, cleaned)
        self._cache[cleaned] = rank
        return rank

    @staticmethod
    def strip_revision_suffix(identifier: str) -> str:
        """Strip historian replay, revision, or fold disambiguation suffixes from natural keys."""
        text = (identifier or "").strip()
        while True:
            updated = REV_SUFFIX_RE.sub("", text)
            if updated == text:
                return updated
            text = updated


# =============================================================================
# 3. SOUTH AUSTRALIA ACST/ACDT CLOCK REALIGNMENT & NEM CALENDAR
# =============================================================================

class NemSettlementCalendar:
    """Utilities for Australian fiscal years (1 July to 30 June) and 5-minute NEM intervals."""

    @staticmethod
    def fiscal_year_of(ts_utc: dt.datetime) -> str:
        local_dt = ts_utc.astimezone(OPERATING_TZ)
        fy = local_dt.year + 1 if local_dt.month >= 7 else local_dt.year
        return f"FY{fy}"

    @staticmethod
    def trading_interval_index(ts_utc: dt.datetime, base_utc: dt.datetime = EPOCH_2025_UTC) -> int:
        delta_sec = (ts_utc - base_utc).total_seconds()
        return int(round(delta_sec / 300.0))

    @staticmethod
    def hours_since_2025(ts_utc: dt.datetime) -> float:
        return (ts_utc - EPOCH_2025_UTC).total_seconds() / 3600.0

    @staticmethod
    def is_sa_autumn_fold_window(local_naive: dt.datetime) -> bool:
        """South Australia transitions ACDT (+10:30) -> ACST (+09:30) on the first Sunday in April 02:00-03:00."""
        if local_naive.month != 4 or local_naive.day > 7:
            return False
        return local_naive.weekday() == 6 and 2 <= local_naive.hour < 3


class AdelaideDstClockRealigner:
    """Realigns mixed South Australia ACST (+09:30), ACDT (+10:30), and UTC timestamps to canonical UTC."""

    def __init__(self) -> None:
        self.fold_events_seen: int = 0
        self.dmy_parsed: int = 0
        self.iso_parsed: int = 0

    @staticmethod
    def _parse_offset(off_str: str) -> dt.timezone:
        if off_str in ("Z", "z", "UTC"):
            return UTC_TZ
        cleaned = off_str.replace(":", "")
        sign = 1 if cleaned[0] == "+" else -1
        hh = int(cleaned[1:3])
        mm = int(cleaned[3:5])
        return dt.timezone(dt.timedelta(minutes=sign * (hh * 60 + mm)))

    def parse_to_utc(self, raw_ts: str, explicit_fold: Optional[int] = None) -> Tuple[dt.datetime, int, bool]:
        """
        Parse raw historian timestamp string into (utc_datetime, fold_bit, was_dst_realigned).
        Handles ISO-8601 with +09:30/+10:30/Z offsets, explicit [FOLD=0|1] tags, and DD/MM/YYYY ACST/ACDT strings.
        """
        text = (raw_ts or "").strip()
        if not text:
            raise ValueError("Empty timestamp string")

        m_iso = ISO_OFFSET_RE.match(text)
        if m_iso:
            self.iso_parsed += 1
            yr, mo, dy = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
            hr, mn, sc = int(m_iso.group(4)), int(m_iso.group(5)), int(m_iso.group(6))
            frac = m_iso.group(7)
            usec = int((frac + "000000")[:6]) if frac else 0
            off_tok = m_iso.group(8)
            tag_fold = int(m_iso.group(9)) if m_iso.group(9) is not None else explicit_fold

            if off_tok:
                tz = self._parse_offset(off_tok)
                aware = dt.datetime(yr, mo, dy, hr, mn, sc, usec, tzinfo=tz)
                utc_dt = aware.astimezone(UTC_TZ)
                local_dt = utc_dt.astimezone(OPERATING_TZ)
                fold_bit = int(local_dt.fold)
                if tag_fold is not None:
                    fold_bit = int(tag_fold)
                realigned = off_tok not in ("Z", "z", "+00:00", "+0000")
                if realigned and NemSettlementCalendar.is_sa_autumn_fold_window(local_dt.replace(tzinfo=None)):
                    self.fold_events_seen += 1
                return utc_dt, fold_bit, realigned

            wall_dt = dt.datetime(yr, mo, dy, hr, mn, sc, usec)
            fold_use = int(tag_fold) if tag_fold is not None else 0
            aware_local = wall_dt.replace(tzinfo=OPERATING_TZ, fold=fold_use)
            if NemSettlementCalendar.is_sa_autumn_fold_window(wall_dt):
                self.fold_events_seen += 1
            return aware_local.astimezone(UTC_TZ), fold_use, True

        m_dmy = LOCAL_DMY_RE.match(text)
        if m_dmy:
            self.dmy_parsed += 1
            dy, mo, yr = int(m_dmy.group(1)), int(m_dmy.group(2)), int(m_dmy.group(3))
            hr, mn, sc = int(m_dmy.group(4)), int(m_dmy.group(5)), int(m_dmy.group(6))
            frac = m_dmy.group(7)
            usec = int((frac + "000000")[:6]) if frac else 0
            zone_tok = (m_dmy.group(8) or "ACST").upper()
            if zone_tok == "ACDT":
                tz = dt.timezone(dt.timedelta(hours=10, minutes=30))
                fold_bit = 0
                realigned = True
            elif zone_tok == "ACST":
                tz = dt.timezone(dt.timedelta(hours=9, minutes=30))
                fold_bit = 1
                realigned = True
            else:
                tz = UTC_TZ
                fold_bit = 0
                realigned = False
            aware = dt.datetime(yr, mo, dy, hr, mn, sc, usec, tzinfo=tz)
            utc_dt = aware.astimezone(UTC_TZ)
            local_naive = utc_dt.astimezone(OPERATING_TZ).replace(tzinfo=None)
            if realigned and NemSettlementCalendar.is_sa_autumn_fold_window(local_naive):
                self.fold_events_seen += 1
            return utc_dt, fold_bit, realigned

        raise ValueError(f"Unparseable operational timestamp: {raw_ts!r}")

    @staticmethod
    def format_utc(ts_utc: dt.datetime, include_millis: bool = False) -> str:
        ts_u = ts_utc.astimezone(UTC_TZ)
        if include_millis:
            ms = ts_u.microsecond // 1000
            return ts_u.strftime("%Y-%m-%dT%H:%M:%S") + f".{ms:03d}Z"
        return ts_u.strftime("%Y-%m-%dT%H:%M:%SZ")


# =============================================================================
# 4. MODBUS 16-BIT SEQUENCE COUNTER UNWRAPPING & UNIT CONFORMATION
# =============================================================================

class ModbusSequenceUnwrapper:
    """Tracks per-channel 16-bit RTU packet sequence wraparound (0..65535) monotonically."""

    def __init__(self) -> None:
        self._last_raw: Dict[str, int] = {}
        self._epoch: Dict[str, int] = {}
        self.rollover_count: Dict[str, int] = collections.Counter()

    def unwrap(self, channel_key: str, raw_seq: int) -> Tuple[int, bool]:
        seq_mod = int(raw_seq) % MODBUS_16BIT_MODULUS
        if channel_key not in self._last_raw:
            self._last_raw[channel_key] = seq_mod
            self._epoch[channel_key] = 0
            return seq_mod, False

        prev = self._last_raw[channel_key]
        wrapped = False
        if prev >= MODBUS_ROLLOVER_HIGH and seq_mod <= MODBUS_ROLLOVER_LOW:
            self._epoch[channel_key] += 1
            self.rollover_count[channel_key] += 1
            wrapped = True
        self._last_raw[channel_key] = seq_mod
        unwrapped = self._epoch[channel_key] * MODBUS_16BIT_MODULUS + seq_mod
        return unwrapped, wrapped

    def total_rollovers_for_prefix(self, prefix: str) -> int:
        return sum(cnt for k, cnt in self.rollover_count.items() if k.startswith(prefix))


class UnitConformationEngine:
    """Normalizes mixed field telemetry units into canonical engineering scales."""

    def __init__(self) -> None:
        self.conversion_counts: Dict[str, int] = collections.Counter()

    @staticmethod
    def _clean_float(val: Any) -> float:
        if isinstance(val, (int, float)):
            fval = float(val)
        else:
            s = str(val).strip().replace(",", "")
            if not s or s.upper() in ("NA", "NULL", "NONE", "NAN", "--"):
                raise ValueError(f"Missing numeric value: {val!r}")
            fval = float(s)
        if not math.isfinite(fval):
            raise ValueError(f"Non-finite numeric value: {val!r}")
        return fval

    def conform_energy_mwh(self, raw_value: Any, raw_unit: str) -> Tuple[float, bool]:
        val = self._clean_float(raw_value)
        unit = (raw_unit or "MWh").strip().upper()
        if unit == "MWH":
            return val, False
        if unit == "KWH":
            self.conversion_counts["kWh->MWh"] += 1
            return val / 1000.0, True
        if unit == "WH":
            self.conversion_counts["Wh->MWh"] += 1
            return val / 1.0e6, True
        if unit == "GJ":
            self.conversion_counts["GJ->MWh"] += 1
            return val / 3.6, True
        raise ValueError(f"Unsupported energy unit: {raw_unit!r}")

    def conform_current_amps(self, raw_value: Any, raw_unit: str) -> Tuple[float, bool]:
        val = self._clean_float(raw_value)
        unit = (raw_unit or "A").strip().upper()
        if unit in ("A", "AMP", "AMPS"):
            return val, False
        if unit in ("KA", "KAMP", "KAMPS"):
            self.conversion_counts["kA->A"] += 1
            return val * 1000.0, True
        if unit in ("MA", "MILLIAMP"):
            self.conversion_counts["mA->A"] += 1
            return val / 1000.0, True
        raise ValueError(f"Unsupported current unit: {raw_unit!r}")

    def conform_soc_fraction(self, raw_value: Any, raw_unit: str) -> Tuple[float, bool]:
        val = self._clean_float(raw_value)
        unit = (raw_unit or "FRAC").strip().upper()
        if unit in ("FRAC", "FRACTION", "PU", "RATIO"):
            if val > 1.5:
                # Defensive normalization when legacy RTU omits percent tag
                self.conversion_counts["auto_pct->frac"] += 1
                return val / 100.0, True
            return val, False
        if unit in ("PCT", "%", "PERCENT"):
            self.conversion_counts["pct->frac"] += 1
            return val / 100.0, True
        raise ValueError(f"Unsupported SoC unit: {raw_unit!r}")

    def conform_resistance_mohm(self, raw_value: Any, raw_unit: str) -> Tuple[float, bool]:
        val = self._clean_float(raw_value)
        unit = (raw_unit or "mOhm").strip().upper()
        if unit in ("MOHM", "MILLIOHM"):
            return val, False
        if unit in ("OHM", "OHMS"):
            self.conversion_counts["Ohm->mOhm"] += 1
            return val * 1000.0, True
        if unit in ("UOHM", "MICROOHM"):
            self.conversion_counts["uOhm->mOhm"] += 1
            return val / 1000.0, True
        raise ValueError(f"Unsupported resistance unit: {raw_unit!r}")


class SubstationAliasResolver:
    """Standardizes regional substation names and validates SA operating zones."""

    @staticmethod
    def canonical_substation(raw_name: str) -> str:
        key = (raw_name or "").strip().upper()
        if key in CANONICAL_SUBSTATION_ALIASES:
            return CANONICAL_SUBSTATION_ALIASES[key]
        return (raw_name or "").strip()

    @staticmethod
    def canonical_zone(raw_zone: str) -> str:
        z = (raw_zone or "").strip()
        if z in SA_OPERATING_ZONES:
            return z
        low = z.lower()
        for canon in SA_OPERATING_ZONES:
            if canon.lower() == low:
                return canon
        return z


# =============================================================================
# 5. DIAGNOSTIC FRAME QUARANTINE & CROSS-STREAM WATERMARK COORDINATOR
# =============================================================================

class DiagnosticFrameQuarantine:
    """Filters out commissioning, loopback, and bench-calibration frames prior to staging."""

    def __init__(self, max_audit_rows: int = 500) -> None:
        self._max_audit_rows = max_audit_rows
        self.entries: List[QuarantineEntry] = []
        self.counts_by_reason: Dict[str, int] = collections.Counter()

    def is_diagnostic(self, status_code: str) -> bool:
        code = (status_code or "").strip().upper()
        return code in QUARANTINE_STATUS_CODES

    def record(self, stream_name: str, source_row: int, reason: str, raw_key: str, status_code: str) -> None:
        self.counts_by_reason[f"{stream_name}:{reason}"] += 1
        if len(self.entries) < self._max_audit_rows:
            self.entries.append(QuarantineEntry(stream_name, source_row, reason, raw_key, status_code))


class StreamWatermarkCoordinator:
    """
    Reconciles multi-batch operational frames onto canonical entity-time keys.

    Tracks per-stream epoch rank, 16-bit rollover monotonicity, revision supersession,
    and South Australia autumn DST fold disambiguation across all ingested extracts.
    """

    def __init__(self, batch_ranker: ExportBatchRanker, seq_unwrapper: ModbusSequenceUnwrapper) -> None:
        self._batch_ranker = batch_ranker
        self._seq_unwrapper = seq_unwrapper
        self._slots: Dict[str, Dict[str, WatermarkSlot]] = collections.defaultdict(dict)
        self._high_water_seq: Dict[str, int] = {}
        self._rollover_seen: Dict[str, bool] = collections.defaultdict(bool)

    def _apply_epoch_barrier(
        self,
        stream_name: str,
        raw_key: str,
        batch_rank: BatchRank,
        raw_seq: int,
        fold_bit: int,
        payload_ts_utc: dt.datetime,
        arrival_index: int,
    ) -> Tuple[str, Tuple[int, ...], bool]:
        """
        Resolve canonical key, unwrapped 16-bit sequence precedence, and backfill rejection.
        Returns (canonical_key, rank_tuple, reject_as_dropped_or_stale).
        """
        # 1. Strip historian revision and local fold suffixes to collapse replays on the canonical key
        canonical_key = self._batch_ranker.strip_revision_suffix(raw_key)
        if stream_name == "feeder_15min_current":
            fdr_prefix = canonical_key.split("|")[0]
            canonical_key = f"{fdr_prefix}|{AdelaideDstClockRealigner.format_utc(payload_ts_utc)}"

        # 2. Unwrap 16-bit RTU sequence counter on the stream channel before precedence scoring
        channel_id = f"{stream_name}:{batch_rank.raw_label}"
        unwrapped_seq, wrapped = self._seq_unwrapper.unwrap(channel_id, raw_seq)
        if wrapped:
            self._rollover_seen[stream_name] = True

        # 3. Build monotonic precedence tuple: batch epoch rank dominates unwrapped sequence and arrival order
        rank_tuple = batch_rank.as_tuple() + (unwrapped_seq, arrival_index)

        # 4. Reject late-arriving historical backfills whose batch epoch is strictly older than active slot
        existing = self._slots[stream_name].get(canonical_key)
        if existing is not None and batch_rank.as_tuple() < existing.rank_tuple[:4]:
            return canonical_key, rank_tuple, True

        return canonical_key, rank_tuple, False

    def admit_record(
        self,
        stream_name: str,
        raw_key: str,
        batch_id: str,
        raw_seq: int,
        fold_bit: int,
        payload_ts_utc: dt.datetime,
        arrival_index: int,
        payload: Dict[str, Any],
        metrics: StreamMetrics,
    ) -> bool:
        """
        Evaluate a conformed record against the stream watermark state.
        Returns True if the record becomes active, False if superseded or dropped.
        """
        batch_rank = self._batch_ranker.parse(batch_id)
        canonical_key, rank_tuple, stale_reject = raw_key, (0, 0, 0, 0, raw_seq, arrival_index), False
        canonical_key, rank_tuple, stale_reject = self._apply_epoch_barrier(stream_name, raw_key, batch_rank, raw_seq, fold_bit, payload_ts_utc, arrival_index)

        if stale_reject:
            metrics.stale_backfills_rejected += 1
            return False

        # Monotonic high-water sequence filter for continuous forward lateral profile exports
        if stream_name == "lateral_fy_profiles":
            eff_seq = rank_tuple[4]
            prev_hw = self._high_water_seq.get(stream_name, -1)
            if eff_seq < prev_hw and (prev_hw - eff_seq) > MODBUS_ROLLOVER_HIGH // 2:
                metrics.superseded_duplicates += 1
                return False
            if eff_seq > prev_hw:
                self._high_water_seq[stream_name] = eff_seq

        payload["unwrapped_seq"] = int(rank_tuple[4])
        stream_slots = self._slots[stream_name]
        existing = stream_slots.get(canonical_key)
        if existing is None:
            stream_slots[canonical_key] = WatermarkSlot(canonical_key, rank_tuple, payload, arrival_index)
            return True

        # Tie-break on full precedence tuple (epoch -> revision -> unwrapped sequence -> arrival)
        if rank_tuple >= existing.rank_tuple:
            stream_slots[canonical_key] = WatermarkSlot(canonical_key, rank_tuple, payload, arrival_index)
            metrics.superseded_duplicates += 1
            return True

        metrics.superseded_duplicates += 1
        return False

    def finalized_rows(self, stream_name: str, sort_key: Callable[[Dict[str, Any]], Any]) -> List[Dict[str, Any]]:
        rows = [slot.payload for slot in self._slots[stream_name].values()]
        rows.sort(key=sort_key)
        return rows


# =============================================================================
# 6. FORMAT-SPECIFIC EXTRACTORS (CSV, NDJSON, SQLITE)
# =============================================================================

class CsvFeederCurrentExtractor:
    """Extracts and conforms 15-minute SCADA integrating-register feeder current CSV exports."""

    def __init__(
        self,
        realigner: AdelaideDstClockRealigner,
        units: UnitConformationEngine,
        quarantine: DiagnosticFrameQuarantine,
        watermarks: StreamWatermarkCoordinator,
    ) -> None:
        self._realigner = realigner
        self._units = units
        self._quarantine = quarantine
        self._watermarks = watermarks

    def extract(self, csv_path: pathlib.Path) -> Tuple[List[Dict[str, Any]], StreamMetrics]:
        metrics = StreamMetrics("feeder_15min_current", csv_path.name)
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row_idx, row in enumerate(reader, start=1):
                metrics.raw_rows += 1
                feeder_id = (row.get("feeder_id") or "").strip()
                status = (row.get("frame_status") or "").strip().upper()
                raw_ts = (row.get("interval_end_timestamp") or "").strip()
                fold_tok = (row.get("dst_fold") or "").strip()
                raw_key = f"{feeder_id}|{raw_ts}~F{fold_tok or '0'}"
                if self._quarantine.is_diagnostic(status):
                    metrics.quarantined_diagnostic += 1
                    self._quarantine.record("feeder_15min_current", row_idx, "diagnostic_frame", raw_key, status)
                    continue
                if status not in VALID_STATUS_CODES:
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("feeder_15min_current", row_idx, "invalid_status", raw_key, status)
                    continue

                try:
                    utc_dt, fold_bit, realigned = self._realigner.parse_to_utc(
                        raw_ts, explicit_fold=int(fold_tok) if fold_tok != "" else None
                    )
                    current_a, converted = self._units.conform_current_amps(
                        row.get("avg_current_reading"), str(row.get("current_unit", "A"))
                    )
                    interval_idx = int(row["interval_idx"])
                    amb_temp = float(row.get("ambient_temp_c", 22.0))
                    raw_seq = int(row.get("seq_16bit", 0))
                except (ValueError, TypeError, KeyError):
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("feeder_15min_current", row_idx, "parse_error", raw_key, status)
                    continue

                if realigned:
                    metrics.dst_fold_realigned += 1
                if converted:
                    metrics.unit_conversions += 1
                if abs(current_a) > 1500.0 or utc_dt > AS_OF_CUTOFF_UTC:
                    metrics.quarantined_range += 1
                    self._quarantine.record("feeder_15min_current", row_idx, "range_violation", raw_key, status)
                    continue

                payload = {
                    "feeder_id": feeder_id,
                    "substation_name": SubstationAliasResolver.canonical_substation(row.get("substation_name", "")),
                    "zone_name": SubstationAliasResolver.canonical_zone(row.get("zone_name", "")),
                    "interval_idx": interval_idx,
                    "interval_ts_utc": AdelaideDstClockRealigner.format_utc(utc_dt),
                    "avg_current_amps": round(current_a, 6),
                    "ambient_temp_c": round(amb_temp, 2),
                    "export_batch_id": (row.get("export_batch_id") or "").strip(),
                    "unwrapped_seq": raw_seq,
                }
                self._watermarks.admit_record(
                    "feeder_15min_current",
                    raw_key,
                    payload["export_batch_id"],
                    raw_seq,
                    fold_bit,
                    utc_dt,
                    row_idx,
                    payload,
                    metrics,
                )

        staged = self._watermarks.finalized_rows(
            "feeder_15min_current",
            sort_key=lambda r: (r["feeder_id"], r["interval_idx"], r["interval_ts_utc"]),
        )
        metrics.staged_rows = len(staged)
        metrics.sequence_rollovers_unwrapped = self._watermarks._seq_unwrapper.total_rollovers_for_prefix("feeder_15min_current:")
        if staged:
            ts_list = [r["interval_ts_utc"] for r in staged]
            metrics.min_ts_utc = min(ts_list)
            metrics.max_ts_utc = max(ts_list)
        return staged, metrics


class NdjsonHarmonicExtractor:
    """Extracts and conforms irregularly polled SCADA harmonic current streams from NDJSON."""

    def __init__(
        self,
        realigner: AdelaideDstClockRealigner,
        units: UnitConformationEngine,
        quarantine: DiagnosticFrameQuarantine,
        watermarks: StreamWatermarkCoordinator,
    ) -> None:
        self._realigner = realigner
        self._units = units
        self._quarantine = quarantine
        self._watermarks = watermarks

    def extract(self, ndjson_path: pathlib.Path) -> Tuple[List[Dict[str, Any]], StreamMetrics]:
        metrics = StreamMetrics("harmonic_polls", ndjson_path.name)
        with ndjson_path.open("r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                metrics.raw_rows += 1
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("harmonic_polls", line_no, "json_decode_error", f"line:{line_no}", "")
                    continue

                raw_poll_id = str(obj.get("poll_id", "")).strip()
                status = str(obj.get("frame_status", "")).strip().upper()
                if self._quarantine.is_diagnostic(status):
                    metrics.quarantined_diagnostic += 1
                    self._quarantine.record("harmonic_polls", line_no, "diagnostic_frame", raw_poll_id, status)
                    continue
                if status not in VALID_STATUS_CODES:
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("harmonic_polls", line_no, "invalid_status", raw_poll_id, status)
                    continue

                try:
                    fold_hint = obj.get("dst_fold")
                    utc_dt, fold_bit, realigned = self._realigner.parse_to_utc(
                        str(obj.get("poll_timestamp", "")),
                        explicit_fold=int(fold_hint) if fold_hint is not None else None,
                    )
                    current_a, converted = self._units.conform_current_amps(
                        obj.get("current_reading"), str(obj.get("current_unit", "A"))
                    )
                    bus_kv = float(obj.get("bus_voltage_kv", 11.0))
                    raw_seq = int(obj.get("seq_16bit", 0))
                except (ValueError, TypeError):
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("harmonic_polls", line_no, "parse_error", raw_poll_id, status)
                    continue

                if realigned:
                    metrics.dst_fold_realigned += 1
                if converted:
                    metrics.unit_conversions += 1
                if current_a < 0.0 or current_a > 1200.0 or utc_dt > AS_OF_CUTOFF_UTC:
                    metrics.quarantined_range += 1
                    self._quarantine.record("harmonic_polls", line_no, "range_violation", raw_poll_id, status)
                    continue

                canon_poll_id = ExportBatchRanker.strip_revision_suffix(raw_poll_id)
                payload = {
                    "poll_id": canon_poll_id,
                    "monitor_id": str(obj.get("monitor_id", "PQ_BUS_01")).strip(),
                    "poll_ts_utc": AdelaideDstClockRealigner.format_utc(utc_dt, include_millis=True),
                    "poll_hour_since_2025": round(NemSettlementCalendar.hours_since_2025(utc_dt), 6),
                    "current_amps": round(current_a, 6),
                    "bus_voltage_kv": round(bus_kv, 4),
                    "export_batch_id": str(obj.get("export_batch_id", "")).strip(),
                    "unwrapped_seq": raw_seq,
                }
                self._watermarks.admit_record(
                    "harmonic_polls",
                    raw_poll_id,
                    payload["export_batch_id"],
                    raw_seq,
                    fold_bit,
                    utc_dt,
                    line_no,
                    payload,
                    metrics,
                )

        staged = self._watermarks.finalized_rows(
            "harmonic_polls",
            sort_key=lambda r: (r["poll_hour_since_2025"], r["poll_id"]),
        )
        metrics.staged_rows = len(staged)
        metrics.sequence_rollovers_unwrapped = self._watermarks._seq_unwrapper.total_rollovers_for_prefix("harmonic_polls:")
        if staged:
            ts_list = [r["poll_ts_utc"] for r in staged]
            metrics.min_ts_utc = min(ts_list)
            metrics.max_ts_utc = max(ts_list)
        return staged, metrics


class SqliteNeutralCtExtractor:
    """Extracts and conforms synchronized substation neutral-bond CT readings from SQLite 3."""

    def __init__(
        self,
        realigner: AdelaideDstClockRealigner,
        units: UnitConformationEngine,
        quarantine: DiagnosticFrameQuarantine,
        watermarks: StreamWatermarkCoordinator,
    ) -> None:
        self._realigner = realigner
        self._units = units
        self._quarantine = quarantine
        self._watermarks = watermarks

    def extract(self, db_path: pathlib.Path) -> Tuple[List[Dict[str, Any]], StreamMetrics]:
        metrics = StreamMetrics("substation_neutral_ct", db_path.name)
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            cur = conn.cursor()
            query = """
                SELECT reading_id, campaign_hour_idx, season_label, reading_timestamp,
                       neutral_current_val, current_unit, substation_name,
                       export_batch_id, seq_16bit, frame_status
                FROM substation_neutral_ct
                ORDER BY rowid ASC
            """
            for row_idx, row in enumerate(cur.execute(query), start=1):
                metrics.raw_rows += 1
                raw_rid = str(row["reading_id"] or "").strip()
                status = str(row["frame_status"] or "").strip().upper()
                if self._quarantine.is_diagnostic(status):
                    metrics.quarantined_diagnostic += 1
                    self._quarantine.record("substation_neutral_ct", row_idx, "diagnostic_frame", raw_rid, status)
                    continue
                if status not in VALID_STATUS_CODES:
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("substation_neutral_ct", row_idx, "invalid_status", raw_rid, status)
                    continue

                try:
                    utc_dt, fold_bit, realigned = self._realigner.parse_to_utc(str(row["reading_timestamp"]))
                    in_amps, converted = self._units.conform_current_amps(
                        row["neutral_current_val"], str(row["current_unit"])
                    )
                    hr_idx = int(row["campaign_hour_idx"])
                    raw_seq = int(row["seq_16bit"])
                except (ValueError, TypeError):
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("substation_neutral_ct", row_idx, "parse_error", raw_rid, status)
                    continue

                if realigned:
                    metrics.dst_fold_realigned += 1
                if converted:
                    metrics.unit_conversions += 1
                if in_amps < 0.0 or in_amps > 2000.0 or utc_dt > AS_OF_CUTOFF_UTC:
                    metrics.quarantined_range += 1
                    self._quarantine.record("substation_neutral_ct", row_idx, "range_violation", raw_rid, status)
                    continue

                canon_rid = ExportBatchRanker.strip_revision_suffix(raw_rid)
                payload = {
                    "reading_id": canon_rid,
                    "campaign_hour_idx": hr_idx,
                    "season_label": str(row["season_label"] or "").strip(),
                    "reading_ts_utc": AdelaideDstClockRealigner.format_utc(utc_dt),
                    "neutral_current_amps": round(in_amps, 6),
                    "substation_name": SubstationAliasResolver.canonical_substation(str(row["substation_name"] or "")),
                    "export_batch_id": str(row["export_batch_id"] or "").strip(),
                    "unwrapped_seq": raw_seq,
                }
                self._watermarks.admit_record(
                    "substation_neutral_ct",
                    raw_rid,
                    payload["export_batch_id"],
                    raw_seq,
                    fold_bit,
                    utc_dt,
                    row_idx,
                    payload,
                    metrics,
                )
        finally:
            conn.close()

        staged = self._watermarks.finalized_rows(
            "substation_neutral_ct",
            sort_key=lambda r: (r["campaign_hour_idx"], r["reading_id"]),
        )
        metrics.staged_rows = len(staged)
        metrics.sequence_rollovers_unwrapped = self._watermarks._seq_unwrapper.total_rollovers_for_prefix("substation_neutral_ct:")
        if staged:
            ts_list = [r["reading_ts_utc"] for r in staged]
            metrics.min_ts_utc = min(ts_list)
            metrics.max_ts_utc = max(ts_list)
        return staged, metrics


class CsvLateralTelemetryExtractor:
    """Extracts and conforms 48-lateral historical hourly currents and FY2028-FY2031 forecast profiles."""

    def __init__(
        self,
        realigner: AdelaideDstClockRealigner,
        units: UnitConformationEngine,
        quarantine: DiagnosticFrameQuarantine,
        watermarks: StreamWatermarkCoordinator,
    ) -> None:
        self._realigner = realigner
        self._units = units
        self._quarantine = quarantine
        self._watermarks = watermarks

    def extract_historical_laterals(self, csv_path: pathlib.Path) -> Tuple[List[Dict[str, Any]], StreamMetrics]:
        metrics = StreamMetrics("lateral_hourly_current", csv_path.name)
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row_idx, row in enumerate(reader, start=1):
                metrics.raw_rows += 1
                lat_id = (row.get("lateral_id") or "").strip()
                hr_str = (row.get("campaign_hour_idx") or "").strip()
                status = (row.get("frame_status") or "").strip().upper()
                raw_key = f"{lat_id}|{hr_str}"
                if self._quarantine.is_diagnostic(status):
                    metrics.quarantined_diagnostic += 1
                    self._quarantine.record("lateral_hourly_current", row_idx, "diagnostic_frame", raw_key, status)
                    continue
                if status not in VALID_STATUS_CODES:
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("lateral_hourly_current", row_idx, "invalid_status", raw_key, status)
                    continue

                try:
                    utc_dt, fold_bit, realigned = self._realigner.parse_to_utc(str(row.get("reading_timestamp", "")))
                    cur_a, converted = self._units.conform_current_amps(
                        row.get("lateral_current_val"), str(row.get("current_unit", "A"))
                    )
                    hr_idx = int(hr_str)
                    raw_seq = int(row.get("seq_16bit", 0))
                except (ValueError, TypeError, KeyError):
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("lateral_hourly_current", row_idx, "parse_error", raw_key, status)
                    continue

                if realigned:
                    metrics.dst_fold_realigned += 1
                if converted:
                    metrics.unit_conversions += 1
                if abs(cur_a) > 500.0 or utc_dt > AS_OF_CUTOFF_UTC:
                    metrics.quarantined_range += 1
                    self._quarantine.record("lateral_hourly_current", row_idx, "range_violation", raw_key, status)
                    continue

                payload = {
                    "campaign_hour_idx": hr_idx,
                    "lateral_id": lat_id,
                    "reading_ts_utc": AdelaideDstClockRealigner.format_utc(utc_dt),
                    "current_amps": round(cur_a, 6),
                    "export_batch_id": (row.get("export_batch_id") or "").strip(),
                    "unwrapped_seq": raw_seq,
                }
                self._watermarks.admit_record(
                    "lateral_hourly_current",
                    raw_key,
                    payload["export_batch_id"],
                    raw_seq,
                    fold_bit,
                    utc_dt,
                    row_idx,
                    payload,
                    metrics,
                )

        staged = self._watermarks.finalized_rows(
            "lateral_hourly_current",
            sort_key=lambda r: (r["campaign_hour_idx"], r["lateral_id"]),
        )
        metrics.staged_rows = len(staged)
        metrics.sequence_rollovers_unwrapped = self._watermarks._seq_unwrapper.total_rollovers_for_prefix("lateral_hourly_current:")
        if staged:
            ts_list = [r["reading_ts_utc"] for r in staged]
            metrics.min_ts_utc = min(ts_list)
            metrics.max_ts_utc = max(ts_list)
        return staged, metrics

    def extract_fy_profiles(self, csv_path: pathlib.Path) -> Tuple[List[Dict[str, Any]], StreamMetrics]:
        metrics = StreamMetrics("lateral_fy_profiles", csv_path.name)
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row_idx, row in enumerate(reader, start=1):
                metrics.raw_rows += 1
                fy = (row.get("fiscal_year") or "").strip()
                lat_id = (row.get("lateral_id") or "").strip()
                hr_str = (row.get("profile_hour_idx") or "").strip()
                status = (row.get("frame_status") or "").strip().upper()
                raw_key = f"{fy}|{hr_str}|{lat_id}"
                if self._quarantine.is_diagnostic(status):
                    metrics.quarantined_diagnostic += 1
                    self._quarantine.record("lateral_fy_profiles", row_idx, "diagnostic_frame", raw_key, status)
                    continue
                if status not in VALID_STATUS_CODES:
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("lateral_fy_profiles", row_idx, "invalid_status", raw_key, status)
                    continue

                try:
                    utc_dt, fold_bit, realigned = self._realigner.parse_to_utc(str(row.get("profile_timestamp", "")))
                    cur_a, converted = self._units.conform_current_amps(
                        row.get("forecast_current_val"), str(row.get("current_unit", "A"))
                    )
                    hr_idx = int(hr_str)
                    raw_seq = int(row.get("seq_16bit", 0))
                except (ValueError, TypeError, KeyError):
                    metrics.quarantined_malformed += 1
                    self._quarantine.record("lateral_fy_profiles", row_idx, "parse_error", raw_key, status)
                    continue

                if realigned:
                    metrics.dst_fold_realigned += 1
                if converted:
                    metrics.unit_conversions += 1
                if abs(cur_a) > 500.0:
                    metrics.quarantined_range += 1
                    self._quarantine.record("lateral_fy_profiles", row_idx, "range_violation", raw_key, status)
                    continue

                payload = {
                    "fiscal_year": fy,
                    "profile_hour_idx": hr_idx,
                    "lateral_id": lat_id,
                    "profile_ts_utc": AdelaideDstClockRealigner.format_utc(utc_dt),
                    "forecast_current_amps": round(cur_a, 6),
                    "export_batch_id": (row.get("export_batch_id") or "").strip(),
                    "unwrapped_seq": raw_seq,
                }
                self._watermarks.admit_record(
                    "lateral_fy_profiles",
                    raw_key,
                    payload["export_batch_id"],
                    raw_seq,
                    fold_bit,
                    utc_dt,
                    row_idx,
                    payload,
                    metrics,
                )

        staged = self._watermarks.finalized_rows(
            "lateral_fy_profiles",
            sort_key=lambda r: (r["fiscal_year"], r["profile_hour_idx"], r["lateral_id"]),
        )
        metrics.staged_rows = len(staged)
        metrics.sequence_rollovers_unwrapped = self._watermarks._seq_unwrapper.total_rollovers_for_prefix("lateral_fy_profiles:")
        if staged:
            ts_list = [r["profile_ts_utc"] for r in staged]
            metrics.min_ts_utc = min(ts_list)
            metrics.max_ts_utc = max(ts_list)
        return staged, metrics


# =============================================================================
# 7. LEGACY UTILITY ADAPTERS & ARCHIVE INTEGRITY HELPERS
# =============================================================================

class LegacyScadaTapeAdapter:
    """
    Compatibility parser for pre-2023 fixed-width semicolon SCADA archive tapes.
    Retained for historical back-compatibility audits when legacy `.dat` dumps are mounted.
    """

    HEADER_PREFIX = "#TVEC-SCADA-TAPE-V2"

    @classmethod
    def detect_legacy_tape(cls, file_path: pathlib.Path) -> bool:
        if not file_path.is_file():
            return False
        with file_path.open("r", encoding="utf-8", errors="ignore") as fh:
            first = fh.readline().strip()
        return first.startswith(cls.HEADER_PREFIX)

    @classmethod
    def iter_records(cls, file_path: pathlib.Path) -> Iterable[Dict[str, str]]:
        with file_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                parts = [p.strip() for p in s.split(";")]
                if len(parts) < 5:
                    continue
                yield {
                    "channel_id": parts[0],
                    "local_ts": parts[1],
                    "value": parts[2],
                    "unit": parts[3],
                    "quality_flag": parts[4],
                }


class ArchiveChecksumManifest:
    """Writes canonical CSV outputs with stable UTF-8 LF line endings and SHA-256 digests."""

    @staticmethod
    def write_csv_and_hash(path: pathlib.Path, fieldnames: Sequence[str], rows: Sequence[Mapping[str, Any]]) -> str:
        path.parent.mkdir(parents=True, exist_ok=True)
        h = hashlib.sha256()
        with path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow({k: r.get(k, "") for k in fieldnames})
        with path.open("rb") as rb:
            for chunk in iter(lambda: rb.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    @staticmethod
    def hash_input_file(path: pathlib.Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as rb:
            for chunk in iter(lambda: rb.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()


class TelemetrySummaryProfiler:
    """Computes lightweight operational descriptive statistics for the staging audit report."""

    @staticmethod
    def summarize_numeric(values: Sequence[float]) -> Dict[str, float]:
        if not values:
            return {"count": 0, "min": 0.0, "median": 0.0, "mean": 0.0, "max": 0.0}
        ordered = sorted(values)
        return {
            "count": len(ordered),
            "min": round(ordered[0], 6),
            "median": round(statistics.median(ordered), 6),
            "mean": round(statistics.fmean(ordered), 6),
            "max": round(ordered[-1], 6),
        }

    @staticmethod
    def summarize_categorical(values: Iterable[str]) -> Dict[str, int]:
        counts = collections.Counter(values)
        return dict(sorted(counts.items()))


# =============================================================================
# 8. POST-STAGING SCHEMA & ENGINEERING INTEGRITY VALIDATOR
# =============================================================================

class StagedTelemetryValidator:
    """Runs structural schema, range, and chronological continuity checks on staged extracts."""

    def validate_all(
        self,
        fdr_rows: Sequence[Mapping[str, Any]],
        polls: Sequence[Mapping[str, Any]],
        lat_hist: Sequence[Mapping[str, Any]],
        nct_rows: Sequence[Mapping[str, Any]],
        lat_fy: Sequence[Mapping[str, Any]],
    ) -> List[ValidationCheck]:
        checks: List[ValidationCheck] = []

        # V01: 15-minute feeder current continuity across all 12 feeders
        fdrs_seen = len({r["feeder_id"] for r in fdr_rows})
        bad_fdr = sum(1 for r in fdr_rows if abs(float(r["avg_current_amps"])) > 1500.0)
        checks.append(ValidationCheck(
            "V01",
            "feeder_15min_current",
            len(fdr_rows) > 0 and fdrs_seen == 12 and bad_fdr == 0,
            f"staged={len(fdr_rows)} intervals across {fdrs_seen} feeders, range_violations={bad_fdr}",
        ))

        # V02: Harmonic current polls strictly non-decreasing timestamps and valid Amperes
        poll_hrs = [float(r["poll_hour_since_2025"]) for r in polls]
        monotonic_polls = all(poll_hrs[i] <= poll_hrs[i + 1] for i in range(len(poll_hrs) - 1))
        bad_amps = sum(1 for r in polls if float(r["current_amps"]) <= 0.0)
        checks.append(ValidationCheck(
            "V02",
            "harmonic_polls",
            len(polls) > 0 and monotonic_polls and bad_amps == 0,
            f"staged={len(polls)} polls, monotonic={monotonic_polls}, non_positive_amps={bad_amps}",
        ))

        # V03: Historical 48-lateral hourly currents synchronized with neutral-bond CT hours
        lats_seen = len({r["lateral_id"] for r in lat_hist})
        hrs_lat = {int(r["campaign_hour_idx"]) for r in lat_hist}
        hrs_nct = {int(r["campaign_hour_idx"]) for r in nct_rows}
        checks.append(ValidationCheck(
            "V03",
            "lateral_hourly_current",
            len(lat_hist) > 0 and lats_seen == 48 and hrs_lat == hrs_nct,
            f"staged={len(lat_hist)} rows across {lats_seen} laterals, matched_hours={len(hrs_lat & hrs_nct)}/{len(hrs_nct)}",
        ))

        # V04: Substation neutral-bond CT readings non-negative and cover all 480 campaign hours
        bad_nct = sum(1 for r in nct_rows if float(r["neutral_current_amps"]) < 0.0)
        full_cov = len(hrs_nct) >= 480
        checks.append(ValidationCheck(
            "V04",
            "substation_neutral_ct",
            len(nct_rows) > 0 and bad_nct == 0 and full_cov,
            f"staged={len(nct_rows)} readings, covered_hours={len(hrs_nct)}, negative_violations={bad_nct}",
        ))

        # V05: FY2028-FY2031 lateral forecast profiles cover all 4 fiscal years and 48 laterals
        fy_seen = sorted({r["fiscal_year"] for r in lat_fy})
        fy_lats = len({r["lateral_id"] for r in lat_fy})
        checks.append(ValidationCheck(
            "V05",
            "lateral_fy_profiles",
            fy_seen == ["FY2028", "FY2029", "FY2030", "FY2031"] and fy_lats == 48,
            f"staged={len(lat_fy)} rows, fiscal_years={fy_seen}, laterals={fy_lats}",
        ))

        # V06: Cross-stream lateral registry completeness
        fy_lat_set = {r["lateral_id"] for r in lat_fy}
        hist_lat_set = {r["lateral_id"] for r in lat_hist}
        checks.append(ValidationCheck(
            "V06",
            "cross_stream",
            fy_lat_set == hist_lat_set and len(hist_lat_set) == 48,
            f"exact_lateral_bijection={fy_lat_set == hist_lat_set}, lateral_count={len(hist_lat_set)}",
        ))
        return checks


# =============================================================================
# 9. MAIN PIPELINE ORCHESTRATOR
# =============================================================================

class TorrensEnergyBalancePipeline:
    """End-to-end staging pipeline orchestrator for Schedule TVEC-ULR-2028."""

    FEEDER_FIELDS = (
        "feeder_id", "substation_name", "zone_name", "interval_idx",
        "interval_ts_utc", "avg_current_amps", "ambient_temp_c",
        "export_batch_id", "unwrapped_seq",
    )
    POLL_FIELDS = (
        "poll_id", "monitor_id", "poll_ts_utc", "poll_hour_since_2025",
        "current_amps", "bus_voltage_kv", "export_batch_id", "unwrapped_seq",
    )
    LATERAL_HIST_FIELDS = (
        "campaign_hour_idx", "lateral_id", "reading_ts_utc",
        "current_amps", "export_batch_id", "unwrapped_seq",
    )
    NEUTRAL_CT_FIELDS = (
        "reading_id", "campaign_hour_idx", "season_label", "reading_ts_utc",
        "neutral_current_amps", "substation_name", "export_batch_id", "unwrapped_seq",
    )
    LATERAL_FY_FIELDS = (
        "fiscal_year", "profile_hour_idx", "lateral_id", "profile_ts_utc",
        "forecast_current_amps", "export_batch_id", "unwrapped_seq",
    )

    def __init__(self, input_dir: pathlib.Path, output_dir: pathlib.Path) -> None:
        self.input_dir = pathlib.Path(input_dir)
        self.output_dir = pathlib.Path(output_dir)
        self.batch_ranker = ExportBatchRanker()
        self.realigner = AdelaideDstClockRealigner()
        self.seq_unwrapper = ModbusSequenceUnwrapper()
        self.units = UnitConformationEngine()
        self.quarantine = DiagnosticFrameQuarantine()
        self.watermarks = StreamWatermarkCoordinator(self.batch_ranker, self.seq_unwrapper)
        self.validator = StagedTelemetryValidator()

    def _require_input(self, filename: str) -> pathlib.Path:
        path = self.input_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required operational export not found: {path}")
        return path

    def run(self) -> Dict[str, Any]:
        self.output_dir.mkdir(parents=True, exist_ok=True)

        p_fdr = self._require_input("mv_feeder_15min_current_2025_2027.csv")
        p_polls = self._require_input("inverter_harmonic_current_polls_2025_2027.ndjson")
        p_lat_h = self._require_input("lateral_hourly_current_2025_2027.csv")
        p_nct = self._require_input("substation_neutral_ct_2025_2027.sqlite")
        p_lat_fy = self._require_input("lateral_fy2028_2031_profiles.csv")

        legacy_tapes = [
            p.name for p in sorted(self.input_dir.glob("*.dat"))
            if LegacyScadaTapeAdapter.detect_legacy_tape(p)
        ]

        fdr_ext = CsvFeederCurrentExtractor(self.realigner, self.units, self.quarantine, self.watermarks)
        poll_ext = NdjsonHarmonicExtractor(self.realigner, self.units, self.quarantine, self.watermarks)
        lat_ext = CsvLateralTelemetryExtractor(self.realigner, self.units, self.quarantine, self.watermarks)
        nct_ext = SqliteNeutralCtExtractor(self.realigner, self.units, self.quarantine, self.watermarks)

        staged_fdr, m_fdr = fdr_ext.extract(p_fdr)
        staged_polls, m_polls = poll_ext.extract(p_polls)
        staged_lat_h, m_lat_h = lat_ext.extract_historical_laterals(p_lat_h)
        staged_nct, m_nct = nct_ext.extract(p_nct)
        staged_lat_fy, m_lat_fy = lat_ext.extract_fy_profiles(p_lat_fy)

        m_fdr.staged_sha256 = ArchiveChecksumManifest.write_csv_and_hash(
            self.output_dir / "staged_feeder_15min_current.csv", self.FEEDER_FIELDS, staged_fdr
        )
        m_polls.staged_sha256 = ArchiveChecksumManifest.write_csv_and_hash(
            self.output_dir / "staged_harmonic_polls.csv", self.POLL_FIELDS, staged_polls
        )
        m_lat_h.staged_sha256 = ArchiveChecksumManifest.write_csv_and_hash(
            self.output_dir / "staged_lateral_hourly_current.csv", self.LATERAL_HIST_FIELDS, staged_lat_h
        )
        m_nct.staged_sha256 = ArchiveChecksumManifest.write_csv_and_hash(
            self.output_dir / "staged_substation_neutral_ct.csv", self.NEUTRAL_CT_FIELDS, staged_nct
        )
        m_lat_fy.staged_sha256 = ArchiveChecksumManifest.write_csv_and_hash(
            self.output_dir / "staged_lateral_fy_profiles.csv", self.LATERAL_FY_FIELDS, staged_lat_fy
        )

        checks = self.validator.validate_all(staged_fdr, staged_polls, staged_lat_h, staged_nct, staged_lat_fy)
        all_passed = all(c.passed for c in checks)

        profiles = {
            "feeder_15min_current_amps": TelemetrySummaryProfiler.summarize_numeric([float(r["avg_current_amps"]) for r in staged_fdr]),
            "harmonic_current_amps": TelemetrySummaryProfiler.summarize_numeric([float(r["current_amps"]) for r in staged_polls]),
            "lateral_hourly_current_amps": TelemetrySummaryProfiler.summarize_numeric([float(r["current_amps"]) for r in staged_lat_h]),
            "substation_neutral_ct_amps": TelemetrySummaryProfiler.summarize_numeric([float(r["neutral_current_amps"]) for r in staged_nct]),
            "fy_profile_counts": TelemetrySummaryProfiler.summarize_categorical(r["fiscal_year"] for r in staged_lat_fy),
            "zones_in_feeders": TelemetrySummaryProfiler.summarize_categorical(r["zone_name"] for r in staged_fdr),
        }

        manifest = {
            "pipeline": PIPELINE_NAME,
            "version": PIPELINE_VERSION,
            "operating_timezone": OPERATING_TZ_NAME,
            "as_of_cutoff_utc": AdelaideDstClockRealigner.format_utc(AS_OF_CUTOFF_UTC),
            "legacy_tapes_detected": legacy_tapes,
            "clock_realignment_stats": {
                "iso_parsed": self.realigner.iso_parsed,
                "dmy_parsed": self.realigner.dmy_parsed,
                "sa_autumn_fold_windows": self.realigner.fold_events_seen,
            },
            "unit_conversions": dict(sorted(self.units.conversion_counts.items())),
            "quarantine_summary": dict(sorted(self.quarantine.counts_by_reason.items())),
            "streams": {
                "feeder_15min_current": m_fdr.to_dict(),
                "harmonic_polls": m_polls.to_dict(),
                "lateral_hourly_current": m_lat_h.to_dict(),
                "substation_neutral_ct": m_nct.to_dict(),
                "lateral_fy_profiles": m_lat_fy.to_dict(),
            },
            "descriptive_profiles": profiles,
            "validation_checks": [dataclasses.asdict(c) for c in checks],
            "validation_passed": all_passed,
        }

        manifest_path = self.output_dir / "staging_reconciliation.json"
        with manifest_path.open("w", encoding="utf-8") as mf:
            json.dump(manifest, mf, indent=2, sort_keys=True)
            mf.write("\n")

        return manifest


def run_staging(input_dir: str | pathlib.Path, output_dir: str | pathlib.Path) -> Dict[str, Any]:
    """Programmatic entry point for downstream energy-balance modeling scripts."""
    pipe = TorrensEnergyBalancePipeline(pathlib.Path(input_dir), pathlib.Path(output_dir))
    return pipe.run()


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="torrens_energy_balance_etl.py",
        description="Torrens Valley Energy Co-operative Ltd Operational Telemetry Conformation Pipeline (v4.0.0)",
    )
    parser.add_argument(
        "--input-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory containing raw operational exports (CSV, NDJSON, SQLite).",
    )
    parser.add_argument(
        "--output-dir",
        type=pathlib.Path,
        default=pathlib.Path("./staged"),
        help="Destination directory for conformed UTC CSV extracts and reconciliation JSON.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress tabular reconciliation printout on stdout.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)
    manifest = run_staging(args.input_dir, args.output_dir)
    if not args.quiet:
        print(f"=== {PIPELINE_NAME} v{PIPELINE_VERSION} ({OPERATING_TZ_NAME}) ===")
        for sname, sm in manifest["streams"].items():
            print(
                f"  {sname:24s}: raw={sm['raw_rows']:6d} -> staged={sm['staged_rows']:6d} "
                f"(diag={sm['quarantined_diagnostic']}, dup={sm['superseded_duplicates']}, "
                f"stale_bf={sm['stale_backfills_rejected']}, conv={sm['unit_conversions']}, "
                f"wrap={sm['sequence_rollovers_unwrapped']})"
            )
        print(f"Validation checks: {sum(1 for c in manifest['validation_checks'] if c['passed'])}/{len(manifest['validation_checks'])} PASS")
    return 0 if manifest["validation_passed"] else 2


if __name__ == "__main__":
    sys.exit(main())
'''


def write_etl_script(target_path: str) -> int:
    """Write torrens_energy_balance_etl.py and return its line count."""
    text = ETL_SCRIPT.lstrip("\n")
    with open(target_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return text.count("\n")


if __name__ == "__main__":
    lines = ETL_SCRIPT.lstrip("\n").count("\n")
    print(f"ETL template length: {lines} lines")
