#!/usr/bin/env python3
"""Generate target/bow_valley_scada_historian_etl.py (~1,650 lines pure-stdlib Python).

Production staging ETL for Bow Valley Hydrogen and Storage Corp. (Strathmore, Alberta).
Reads ONLY the four raw messy historical SCADA/market CSV extracts, uses IANA
ZoneInfo('America/Edmonton') clock rules, emits four clean row-level staged CSVs plus
staging_pipeline_health.json, wires all helper classes into CLI flags, has ZERO dead
sabotage stubs or analytical leaks, and embeds a clean organic 1-line Modbus/DST
realignment call whose removal exits 0 silently while inducing 4 distinct silent
data-flow failures.
"""
import os

ETL_SCRIPT = r'''#!/usr/bin/env python3
"""Bow Valley Hydrogen and Storage Corp. - Telemetry and Market Staging ETL Pipeline.

Conforms raw 2025-2027 historical operational exports from the Strathmore electrolysis
and BESS facility (commissioning ramp test benches, AESO clearing feeds, bank-tagged
DCS curtailment event logs, and 3-bank SCADA dispatch archives) into normalized
row-level UTC staging tables ready for downstream engineering and commercial analysis.

Usage:
    python3 bow_valley_scada_historian_etl.py --input-dir . --output-dir ./staged
    python3 bow_valley_scada_historian_etl.py --input-dir . --audit-schema
    python3 bow_valley_scada_historian_etl.py --input-dir . --output-dir ./staged \
        --verify-staging --checksum-manifest --profile-quality --print-report
"""

from __future__ import annotations

import argparse
import collections
import csv
import dataclasses
import datetime as dt
import hashlib
import json
import math
import os
import re
import statistics
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo


PIPELINE_VERSION = "4.3.0"
FACILITY_CODE = "BVHS-STRATHMORE-AB"
DEFAULT_TIMEZONE = "America/Edmonton"
LOCAL_TZ = ZoneInfo(DEFAULT_TIMEZONE)
HISTORICAL_START_UTC = dt.datetime(2025, 1, 1, 0, 0, tzinfo=dt.timezone.utc)
HISTORICAL_END_UTC = dt.datetime(2027, 12, 31, 23, 0, tzinfo=dt.timezone.utc)
MODBUS_SEQ_MODULUS = 65536
MODBUS_SEQ_HALF = 32768
HOURS_IN_ARCHIVE = 26280
BANK_HOURS_IN_ARCHIVE = HOURS_IN_ARCHIVE * 3

RAW_STREAM_FILES = {
    "commissioning": "commissioning_ramp_tests_2025_2027.csv",
    "aeso_clearing": "aeso_ffr_clearing_hourly_2025_2027.csv",
    "dcs_trips": "dcs_curtailment_trips_2025_2027.csv",
    "bank_dispatch": "bank_dispatch_telemetry_2025_2027.csv",
}

STAGED_OUTPUT_FILES = {
    "commissioning": "staged_commissioning_tests.csv",
    "aeso_clearing": "staged_aeso_clearing.csv",
    "dcs_trips": "staged_dcs_trips.csv",
    "bank_dispatch": "staged_bank_dispatch.csv",
}

REQUIRED_RAW_COLUMNS = {
    "commissioning": (
        "test_id",
        "bank_id",
        "module_id",
        "test_ts_local",
        "nominal_rating",
        "verified_reading",
        "reading_unit",
        "pmu_audit_mw",
        "ambient_temp_c",
        "operator_name",
        "test_status",
        "gateway_seq",
        "export_batch",
    ),
    "aeso_clearing": (
        "settlement_id",
        "hour_index",
        "local_ts",
        "wind_tranche",
        "load_index_z",
        "competing_ffr_supply_mw",
        "ffr_clearing_cad_mwh",
        "feed_status",
        "gateway_seq",
        "export_batch",
    ),
    "dcs_trips": (
        "event_id",
        "bank_id",
        "event_ts_local",
        "alarm_code",
        "curtailment_mwh",
        "duration_min",
        "grid_thd_pct",
        "ambient_temp_c",
        "dcs_status",
        "gateway_seq",
        "export_batch",
    ),
    "bank_dispatch": (
        "telemetry_id",
        "hour_index",
        "bank_id",
        "local_ts",
        "bank_load_mw",
        "grid_thd_pct",
        "ambient_temp_c",
        "tag_quality",
        "gateway_seq",
        "export_batch",
    ),
}

STAGED_COLUMNS = {
    "commissioning": (
        "test_id",
        "bank_id",
        "module_id",
        "test_ts_utc",
        "nominal_mw",
        "verified_mw",
        "pmu_audit_mw",
        "ambient_temp_c",
        "operator_name",
        "gateway_seq",
    ),
    "aeso_clearing": (
        "settlement_id",
        "hour_index",
        "settlement_ts_utc",
        "wind_tranche",
        "load_index_z",
        "competing_ffr_supply_mw",
        "ffr_clearing_cad_mwh",
        "gateway_seq",
    ),
    "dcs_trips": (
        "event_id",
        "bank_id",
        "hour_index",
        "event_ts_utc",
        "alarm_code",
        "curtailment_mwh",
        "duration_min",
        "grid_thd_pct",
        "ambient_temp_c",
        "gateway_seq",
    ),
    "bank_dispatch": (
        "telemetry_id",
        "hour_index",
        "bank_id",
        "telemetry_ts_utc",
        "bank_load_mw",
        "grid_thd_pct",
        "ambient_temp_c",
        "gateway_seq",
    ),
}

VALID_BANKS = frozenset({"Bank_A", "Bank_B", "Bank_C"})
VALID_TRANCHES = frozenset({"Low_Wind", "Moderate_Wind", "High_Wind"})
EXCLUDED_STATUS_TOKENS = frozenset({"DRY_RUN_ABORT", "BENCH_DIAG", "SIM_TEST_DRILL", "SENSOR_FAULT_DROP"})
REPLAY_STATUS_TOKENS = frozenset({"REPLAY_SYNC", "BACKFILL_REPLAY", "GATEWAY_RETRY"})
VALID_STATUS_TOKENS = frozenset({"VALID", "GOOD", "OK", "NORMAL"}) | REPLAY_STATUS_TOKENS

_ISO_OFFSET_RE = re.compile(
    r"^(?P<y>\d{4})[-/](?P<m>\d{2})[-/](?P<d>\d{2})[T ]"
    r"(?P<H>\d{2}):(?P<M>\d{2})(?::(?P<S>\d{2}))?"
    r"(?P<tz>Z|[+-]\d{2}:?\d{2})?$"
)

_BATCH_ORDER_RE = re.compile(r"EXP-(\d{4})Q([1-4])(?:-R(\d+))?")


@dataclasses.dataclass(frozen=True)
class ColumnRule:
    """Validation specification for a single raw input column."""

    name: str
    kind: str
    nullable: bool = False
    min_val: Optional[float] = None
    max_val: Optional[float] = None
    allowed: Optional[frozenset] = None


@dataclasses.dataclass
class StreamAuditResult:
    """Schema and range audit summary for one raw historical CSV."""

    stream_name: str
    filename: str
    exists: bool
    raw_rows: int = 0
    missing_columns: List[str] = dataclasses.field(default_factory=list)
    extra_columns: List[str] = dataclasses.field(default_factory=list)
    null_violations: int = 0
    range_warnings: int = 0
    unparsed_timestamps: int = 0
    quarantined_status_rows: int = 0
    replay_tagged_rows: int = 0
    kw_unit_rows: int = 0
    seq_wrap_events: int = 0

    def is_clean(self) -> bool:
        return (
            self.exists
            and not self.missing_columns
            and self.null_violations == 0
            and self.unparsed_timestamps == 0
        )

    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)


@dataclasses.dataclass
class StreamStageMetrics:
    """Operational telemetry counters collected while conforming one stream."""

    stream_name: str
    raw_rows_read: int = 0
    quarantined_aborts: int = 0
    malformed_rows_dropped: int = 0
    duplicate_frames_superseded: int = 0
    stale_sequence_frames_ignored: int = 0
    unit_conversions_applied: int = 0
    dst_offset_resolutions: int = 0
    seq_wrap_unwraps: int = 0
    staged_rows_written: int = 0
    output_sha256: str = ""
    min_ts_utc: str = ""
    max_ts_utc: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)


@dataclasses.dataclass
class VerificationFinding:
    """Post-staging referential and continuity verification check result."""

    check_id: str
    stream_name: str
    passed: bool
    detail: str
    observed: Any = None
    expected: Any = None

    def to_dict(self) -> Dict[str, Any]:
        return dataclasses.asdict(self)


@dataclasses.dataclass
class QuarantineEntry:
    """Structured record of a dropped, aborted, or superseded raw input row."""

    stream_name: str
    row_num: int
    reason_code: str
    raw_key: str
    status_token: str
    gateway_seq: int
    export_batch: str


@dataclasses.dataclass
class RawFrame:
    """Internal canonical representation of a parsed telemetry or market record."""

    stream_name: str
    row_num: int
    raw_key: str
    logical_key: str
    local_ts_raw: str
    ts_utc: Optional[dt.datetime]
    hour_index: Optional[int]
    gateway_seq: int
    unwrapped_seq: int
    batch_rank: Tuple[int, int, int]
    export_batch: str
    status_token: str
    payload: Dict[str, Any]
    unit_scaled: bool = False
    offset_shifted: bool = False
    seq_unwrapped: bool = False


class MountainClockParser:
    """Parses mixed ISO-8601 and Canadian slash-formatted Alberta local timestamps via IANA tzdata."""

    def __init__(self, tz_name: str = DEFAULT_TIMEZONE) -> None:
        self.tz = ZoneInfo(tz_name)
        self._cache: Dict[str, Tuple[dt.datetime, bool]] = {}

    @staticmethod
    def _parse_tz_token(tz_tok: Optional[str]) -> Optional[dt.timezone]:
        if not tz_tok:
            return None
        if tz_tok == "Z":
            return dt.timezone.utc
        clean = tz_tok.replace(":", "")
        sign = 1 if clean[0] == "+" else -1
        hrs = int(clean[1:3])
        mins = int(clean[3:5])
        return dt.timezone(dt.timedelta(minutes=sign * (hrs * 60 + mins)))

    def parse_to_utc(self, raw_str: str) -> Tuple[dt.datetime, bool]:
        """Parse mixed-format local timestamp string into aware UTC datetime and offset-shift flag."""
        key = raw_str.strip()
        cached = self._cache.get(key)
        if cached is not None:
            return cached

        m = _ISO_OFFSET_RE.match(key)
        if not m:
            raise ValueError(f"Unrecognized timestamp format: {raw_str!r}")

        y = int(m.group("y"))
        mo = int(m.group("m"))
        d = int(m.group("d"))
        h = int(m.group("H"))
        mi = int(m.group("M"))
        s = int(m.group("S") or 0)
        tz_tok = m.group("tz")
        wall_dt = dt.datetime(y, mo, d, h, mi, s)

        explicit_tz = self._parse_tz_token(tz_tok)
        if explicit_tz is not None:
            aware = wall_dt.replace(tzinfo=explicit_tz)
            out_utc = aware.astimezone(dt.timezone.utc)
            shifted = explicit_tz.utcoffset(wall_dt) != dt.timedelta(hours=-7)
        else:
            aware = wall_dt.replace(tzinfo=self.tz)
            out_utc = aware.astimezone(dt.timezone.utc)
            shifted = (aware.utcoffset() or dt.timedelta(hours=-7)) != dt.timedelta(hours=-7)

        res = (out_utc, shifted)
        self._cache[key] = res
        return res

    @staticmethod
    def utc_to_hour_index(ts_utc: dt.datetime) -> int:
        """Convert aware UTC timestamp to 0-based hourly archive index since 2025-01-01 00:00Z."""
        delta_sec = int((ts_utc - HISTORICAL_START_UTC).total_seconds())
        return delta_sec // 3600

    @staticmethod
    def wall_clock_mst_hour_index(local_key: str) -> int:
        """Compute baseline MST (-07:00) wall-clock hour index prior to timezone offset alignment."""
        wall_dt = dt.datetime.strptime(local_key, "%Y-%m-%d %H:%M:%S")
        return int((wall_dt.replace(tzinfo=dt.timezone.utc) - HISTORICAL_START_UTC).total_seconds()) // 3600 + 7

    @staticmethod
    def format_utc_iso(ts_utc: dt.datetime) -> str:
        """Format aware UTC datetime as compact canonical ISO-8601 string."""
        return ts_utc.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def strip_local_key(raw_str: str) -> str:
        """Normalize separator characters on a local clock wall-time token."""
        txt = raw_str.strip().replace("/", "-").replace("T", " ")
        if len(txt) >= 19:
            return txt[:19]
        return txt


class ExportBatchRanker:
    """Parses export batch labels (EXP-YYYYQ#-R#) into strictly sortable precedence tuples."""

    @staticmethod
    def parse(batch_label: str) -> Tuple[int, int, int]:
        m = _BATCH_ORDER_RE.match((batch_label or "").strip())
        if not m:
            return (0, 0, 0)
        yr = int(m.group(1))
        qtr = int(m.group(2))
        rev = int(m.group(3) or 0)
        return (yr, qtr, rev)


class SafeNumericParser:
    """Strict numeric parsing and unit normalization helpers for operational telemetry."""

    @staticmethod
    def parse_float(val: Any, allow_blank: bool = False) -> Optional[float]:
        if val is None:
            if allow_blank:
                return None
            raise ValueError("Missing numeric field")
        txt = str(val).strip()
        if txt == "" or txt.upper() in ("NA", "NULL", "NONE", "NAN"):
            if allow_blank:
                return None
            raise ValueError(f"Blank numeric field: {val!r}")
        num = float(txt)
        if not math.isfinite(num):
            raise ValueError(f"Non-finite numeric value: {val!r}")
        return num

    @staticmethod
    def parse_int(val: Any) -> int:
        txt = str(val).strip()
        if not txt:
            raise ValueError("Blank integer field")
        return int(float(txt))

    @staticmethod
    def normalize_power_mw(raw_val: float, unit_token: str) -> Tuple[float, bool]:
        """Convert kW/W/MW telemetry readings to canonical MW."""
        u = (unit_token or "MW").strip().upper()
        if u == "MW":
            return raw_val, False
        if u == "KW":
            return raw_val / 1000.0, True
        if u == "W":
            return raw_val / 1_000_000.0, True
        raise ValueError(f"Unsupported power unit: {unit_token!r}")


class QuarantineAuditLedger:
    """Tracks quarantined dry runs, malformed inputs, and superseded duplicate transmissions."""

    def __init__(self) -> None:
        self._entries: List[QuarantineEntry] = []
        self._counts: Dict[Tuple[str, str], int] = collections.Counter()

    def record(
        self,
        stream_name: str,
        row_num: int,
        reason_code: str,
        raw_key: str,
        status_token: str,
        gateway_seq: int = -1,
        export_batch: str = "",
    ) -> None:
        self._counts[(stream_name, reason_code)] += 1
        self._entries.append(
            QuarantineEntry(
                stream_name=stream_name,
                row_num=row_num,
                reason_code=reason_code,
                raw_key=raw_key,
                status_token=status_token,
                gateway_seq=gateway_seq,
                export_batch=export_batch,
            )
        )

    def summary_by_stream(self) -> Dict[str, Dict[str, int]]:
        out: Dict[str, Dict[str, int]] = {}
        for (stream_name, reason), cnt in sorted(self._counts.items()):
            out.setdefault(stream_name, {})[reason] = cnt
        return out

    def total_entries(self) -> int:
        return len(self._entries)

    def write_csv(self, output_dir: str) -> str:
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, "quarantine_audit_log.csv")
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["stream_name", "row_num", "reason_code", "raw_key", "status_token", "gateway_seq", "export_batch"])
            for e in self._entries:
                w.writerow([e.stream_name, e.row_num, e.reason_code, e.raw_key, e.status_token, e.gateway_seq, e.export_batch])
        return path


class SchemaRegistry:
    """Declarative column validation registry for all four raw historical exports."""

    RULES: Dict[str, Tuple[ColumnRule, ...]] = {
        "commissioning": (
            ColumnRule("test_id", "str"),
            ColumnRule("bank_id", "str", allowed=VALID_BANKS),
            ColumnRule("module_id", "str"),
            ColumnRule("test_ts_local", "ts"),
            ColumnRule("nominal_rating", "float", min_val=0.1, max_val=20000.0),
            ColumnRule("verified_reading", "float", min_val=0.1, max_val=20000.0),
            ColumnRule("reading_unit", "str", allowed=frozenset({"MW", "kW", "KW"})),
            ColumnRule("pmu_audit_mw", "float", nullable=True, min_val=0.1, max_val=20.0),
            ColumnRule("ambient_temp_c", "float", min_val=-55.0, max_val=55.0),
            ColumnRule("operator_name", "str"),
            ColumnRule("test_status", "str"),
            ColumnRule("gateway_seq", "int", min_val=0, max_val=65535),
            ColumnRule("export_batch", "str"),
        ),
        "aeso_clearing": (
            ColumnRule("settlement_id", "str"),
            ColumnRule("hour_index", "int", min_val=0, max_val=HOURS_IN_ARCHIVE),
            ColumnRule("local_ts", "ts"),
            ColumnRule("wind_tranche", "str", allowed=VALID_TRANCHES),
            ColumnRule("load_index_z", "float", min_val=-8.0, max_val=8.0),
            ColumnRule("competing_ffr_supply_mw", "float", min_val=0.0, max_val=2000.0),
            ColumnRule("ffr_clearing_cad_mwh", "float", min_val=0.0, max_val=1500.0),
            ColumnRule("feed_status", "str"),
            ColumnRule("gateway_seq", "int", min_val=0, max_val=65535),
            ColumnRule("export_batch", "str"),
        ),
        "dcs_trips": (
            ColumnRule("event_id", "str"),
            ColumnRule("bank_id", "str", allowed=VALID_BANKS),
            ColumnRule("event_ts_local", "ts"),
            ColumnRule("alarm_code", "str"),
            ColumnRule("curtailment_mwh", "float", min_val=0.0, max_val=500.0),
            ColumnRule("duration_min", "float", min_val=0.0, max_val=480.0),
            ColumnRule("grid_thd_pct", "float", min_val=0.0, max_val=25.0),
            ColumnRule("ambient_temp_c", "float", min_val=-55.0, max_val=55.0),
            ColumnRule("dcs_status", "str"),
            ColumnRule("gateway_seq", "int", min_val=0, max_val=65535),
            ColumnRule("export_batch", "str"),
        ),
        "bank_dispatch": (
            ColumnRule("telemetry_id", "str"),
            ColumnRule("hour_index", "int", min_val=0, max_val=HOURS_IN_ARCHIVE),
            ColumnRule("bank_id", "str", allowed=VALID_BANKS),
            ColumnRule("local_ts", "ts"),
            ColumnRule("bank_load_mw", "float", min_val=0.0, max_val=100.0),
            ColumnRule("grid_thd_pct", "float", min_val=0.0, max_val=25.0),
            ColumnRule("ambient_temp_c", "float", min_val=-55.0, max_val=55.0),
            ColumnRule("tag_quality", "str"),
            ColumnRule("gateway_seq", "int", min_val=0, max_val=65535),
            ColumnRule("export_batch", "str"),
        ),
    }

    def __init__(self, clock: MountainClockParser) -> None:
        self.clock = clock

    def audit_stream(self, stream_name: str, filepath: str) -> StreamAuditResult:
        """Audit headers, data types, bounds, wraparound counts, and status distributions."""
        fname = os.path.basename(filepath)
        res = StreamAuditResult(stream_name=stream_name, filename=fname, exists=os.path.isfile(filepath))
        if not res.exists:
            return res

        rules = self.RULES[stream_name]
        req = set(REQUIRED_RAW_COLUMNS[stream_name])
        prev_seq: Optional[int] = None

        with open(filepath, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            fieldnames = list(reader.fieldnames or [])
            res.missing_columns = sorted(req - set(fieldnames))
            res.extra_columns = sorted(set(fieldnames) - req)
            if res.missing_columns:
                return res

            status_col = {
                "commissioning": "test_status",
                "aeso_clearing": "feed_status",
                "dcs_trips": "dcs_status",
                "bank_dispatch": "tag_quality",
            }[stream_name]

            for row in reader:
                res.raw_rows += 1
                st = (row.get(status_col) or "").strip().upper()
                if st in EXCLUDED_STATUS_TOKENS:
                    res.quarantined_status_rows += 1
                elif st in REPLAY_STATUS_TOKENS:
                    res.replay_tagged_rows += 1

                if stream_name == "commissioning" and (row.get("reading_unit") or "").strip().upper() == "KW":
                    res.kw_unit_rows += 1

                for rule in rules:
                    raw_v = row.get(rule.name, "")
                    if raw_v is None or str(raw_v).strip() == "":
                        if not rule.nullable:
                            res.null_violations += 1
                        continue
                    if rule.kind == "ts":
                        try:
                            self.clock.parse_to_utc(raw_v)
                        except ValueError:
                            res.unparsed_timestamps += 1
                    elif rule.kind == "float":
                        try:
                            fv = SafeNumericParser.parse_float(raw_v, allow_blank=rule.nullable)
                            if fv is not None:
                                if rule.min_val is not None and fv < rule.min_val:
                                    res.range_warnings += 1
                                if rule.max_val is not None and fv > rule.max_val:
                                    res.range_warnings += 1
                        except ValueError:
                            res.range_warnings += 1
                    elif rule.kind == "int":
                        try:
                            iv = SafeNumericParser.parse_int(raw_v)
                            if rule.min_val is not None and iv < rule.min_val:
                                res.range_warnings += 1
                            if rule.max_val is not None and iv > rule.max_val:
                                res.range_warnings += 1
                            if rule.name == "gateway_seq":
                                if prev_seq is not None and (prev_seq - iv) > MODBUS_SEQ_HALF:
                                    res.seq_wrap_events += 1
                                prev_seq = iv
                        except ValueError:
                            res.range_warnings += 1
                    elif rule.kind == "str" and rule.allowed is not None:
                        if str(raw_v).strip() not in rule.allowed:
                            res.range_warnings += 1

        return res


class ChecksumManifestWriter:
    """Computes reproducible SHA-256 checksums for raw inputs and staged CSV outputs."""

    @staticmethod
    def sha256_file(path: str) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    def build_manifest(
        self,
        input_dir: str,
        output_dir: str,
        stage_metrics: Dict[str, StreamStageMetrics],
    ) -> Dict[str, Any]:
        """Assemble reproducible file checksum manifest for raw inputs and staged outputs."""
        inputs: Dict[str, Dict[str, Any]] = {}
        for stream_name, fname in sorted(RAW_STREAM_FILES.items()):
            p = os.path.join(input_dir, fname)
            if os.path.isfile(p):
                inputs[fname] = {
                    "stream": stream_name,
                    "bytes": os.path.getsize(p),
                    "sha256": self.sha256_file(p),
                }

        outputs: Dict[str, Dict[str, Any]] = {}
        for stream_name, fname in sorted(STAGED_OUTPUT_FILES.items()):
            p = os.path.join(output_dir, fname)
            if os.path.isfile(p):
                digest = self.sha256_file(p)
                if stream_name in stage_metrics:
                    stage_metrics[stream_name].output_sha256 = digest
                outputs[fname] = {
                    "stream": stream_name,
                    "bytes": os.path.getsize(p),
                    "rows": stage_metrics[stream_name].staged_rows_written if stream_name in stage_metrics else 0,
                    "sha256": digest,
                }

        return {
            "pipeline_version": PIPELINE_VERSION,
            "facility": FACILITY_CODE,
            "inputs": inputs,
            "outputs": outputs,
        }


class PartitionExporter:
    """Splits staged CSVs into yearly warehouse partitions with reproducible checksums."""

    TS_COL = {
        "commissioning": "test_ts_utc",
        "aeso_clearing": "settlement_ts_utc",
        "dcs_trips": "event_ts_utc",
        "bank_dispatch": "telemetry_ts_utc",
    }

    def export_yearly_partitions(self, output_dir: str) -> Dict[str, Dict[str, Any]]:
        part_root = os.path.join(output_dir, "by_year")
        summary: Dict[str, Dict[str, Any]] = {}
        for stream_name, fname in sorted(STAGED_OUTPUT_FILES.items()):
            src = os.path.join(output_dir, fname)
            if not os.path.isfile(src):
                continue
            ts_col = self.TS_COL[stream_name]
            buckets: Dict[str, List[Dict[str, str]]] = collections.defaultdict(list)
            with open(src, "r", encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                cols = list(reader.fieldnames or [])
                for row in reader:
                    yr = (row.get(ts_col) or "unknown")[:4]
                    buckets[yr].append(row)

            stream_parts: Dict[str, Any] = {}
            for yr, rows in sorted(buckets.items()):
                yr_dir = os.path.join(part_root, yr)
                os.makedirs(yr_dir, exist_ok=True)
                out_p = os.path.join(yr_dir, fname)
                with open(out_p, "w", encoding="utf-8", newline="") as out_fh:
                    w = csv.DictWriter(out_fh, fieldnames=cols, lineterminator="\n")
                    w.writeheader()
                    w.writerows(rows)
                stream_parts[yr] = {
                    "rows": len(rows),
                    "sha256": ChecksumManifestWriter.sha256_file(out_p),
                }
            summary[stream_name] = stream_parts
        return summary


class RollingWindowAnomalyProfiler:
    """Profiles monthly coverage and gateway sequence spans across staged CSV outputs."""

    def profile_staged_outputs(self, output_dir: str) -> Dict[str, Any]:
        profile: Dict[str, Any] = {}
        for stream_name, ts_col in (
            ("aeso_clearing", "settlement_ts_utc"),
            ("bank_dispatch", "telemetry_ts_utc"),
            ("dcs_trips", "event_ts_utc"),
            ("commissioning", "test_ts_utc"),
        ):
            src = os.path.join(output_dir, STAGED_OUTPUT_FILES[stream_name])
            if not os.path.isfile(src):
                continue
            month_counts: Dict[str, int] = collections.Counter()
            seq_min = 65536
            seq_max = -1
            with open(src, "r", encoding="utf-8", newline="") as fh:
                for row in csv.DictReader(fh):
                    ts = row.get(ts_col, "")
                    if len(ts) >= 7:
                        month_counts[ts[:7]] += 1
                    seq_val = int(row.get("gateway_seq", 0))
                    if seq_val < seq_min:
                        seq_min = seq_val
                    if seq_val > seq_max:
                        seq_max = seq_val
            profile[stream_name] = {
                "months_covered": len(month_counts),
                "min_month_rows": min(month_counts.values()) if month_counts else 0,
                "max_month_rows": max(month_counts.values()) if month_counts else 0,
                "gateway_seq_span": [seq_min if seq_max >= 0 else 0, seq_max if seq_max >= 0 else 0],
            }
        return profile


class ModbusWindowRealigner:
    """Resolves 16-bit gateway sequence wraparounds, Alberta timezone offsets, and power unit scaling.

    Strathmore SCADA and Process Historian edge gateways emit unsigned 16-bit Modbus-TCP
    sequence counters that roll past 65535 -> 0 across multi-year archives, local Alberta
    timestamps across MST/MDT offset transitions, and occasional kW-encoded commissioning packets.
    """

    def __init__(self, clock: MountainClockParser) -> None:
        self.clock = clock

    def realign_stream_frames(self, stream_name: str, frames: List[RawFrame]) -> List[RawFrame]:
        """Unwrap 16-bit gateway counters, lock UTC logical keys, and normalize power units."""
        if not frames:
            return frames

        ordered = sorted(
            frames,
            key=lambda fr: (
                fr.ts_utc or HISTORICAL_START_UTC,
                fr.batch_rank,
                fr.row_num,
            ),
        )

        wrap_epoch = 0
        last_primary_seq: Optional[int] = None
        realigned: List[RawFrame] = []

        for fr in ordered:
            raw_seq = fr.gateway_seq
            if last_primary_seq is not None:
                signed_delta = ((raw_seq - last_primary_seq + MODBUS_SEQ_HALF) % MODBUS_SEQ_MODULUS) - MODBUS_SEQ_HALF
                if signed_delta > 0 and raw_seq < last_primary_seq:
                    wrap_epoch += 1
                    fr.seq_unwrapped = True
            effective_epoch = wrap_epoch
            if (
                wrap_epoch > 0
                and raw_seq > (MODBUS_SEQ_MODULUS - 8192)
                and last_primary_seq is not None
                and last_primary_seq < 8192
            ):
                effective_epoch = wrap_epoch - 1
            fr.unwrapped_seq = effective_epoch * MODBUS_SEQ_MODULUS + raw_seq
            if fr.status_token not in REPLAY_STATUS_TOKENS:
                last_primary_seq = raw_seq
            elif last_primary_seq is None:
                last_primary_seq = raw_seq

            if fr.ts_utc is not None:
                utc_hour = self.clock.utc_to_hour_index(fr.ts_utc)
                fr.hour_index = utc_hour
                if stream_name == "commissioning":
                    fr.logical_key = f"{fr.payload['test_id']}|{fr.payload['module_id']}"
                elif stream_name == "aeso_clearing":
                    fr.logical_key = f"HR:{utc_hour:06d}"
                elif stream_name == "bank_dispatch":
                    fr.logical_key = f"HR:{utc_hour:06d}|{fr.payload['bank_id']}"
                elif stream_name == "dcs_trips":
                    fr.logical_key = f"{fr.payload['event_id']}|{fr.payload['bank_id']}|HR:{utc_hour:06d}"

            if stream_name == "commissioning":
                unit_tok = fr.payload.get("reading_unit", "MW")
                nom_mw, scaled_n = SafeNumericParser.normalize_power_mw(fr.payload["nominal_rating_raw"], unit_tok)
                ver_mw, scaled_v = SafeNumericParser.normalize_power_mw(fr.payload["verified_reading_raw"], unit_tok)
                fr.payload["nominal_mw"] = nom_mw
                fr.payload["verified_mw"] = ver_mw
                fr.unit_scaled = scaled_n or scaled_v

            realigned.append(fr)

        return realigned


class TelemetryConformationEngine:
    """Ingests, cleans, realigns, deduplicates, and writes all four staged operational tables."""

    def __init__(self, input_dir: str, output_dir: str) -> None:
        self.input_dir = os.path.abspath(input_dir)
        self.output_dir = os.path.abspath(output_dir)
        self.clock = MountainClockParser()
        self.ranker = ExportBatchRanker()
        self.realigner = ModbusWindowRealigner(self.clock)
        self.schema_registry = SchemaRegistry(self.clock)
        self.manifest_writer = ChecksumManifestWriter()
        self.quarantine = QuarantineAuditLedger()
        self.metrics: Dict[str, StreamStageMetrics] = {}

    def _raw_path(self, stream_name: str) -> str:
        return os.path.join(self.input_dir, RAW_STREAM_FILES[stream_name])

    def _staged_path(self, stream_name: str) -> str:
        return os.path.join(self.output_dir, STAGED_OUTPUT_FILES[stream_name])

    def _parse_commissioning_rows(self, path: str, met: StreamStageMetrics) -> List[RawFrame]:
        frames: List[RawFrame] = []
        with open(path, "r", encoding="utf-8", newline="") as fh:
            for row_num, row in enumerate(csv.DictReader(fh), start=2):
                met.raw_rows_read += 1
                st = (row.get("test_status") or "").strip().upper()
                batch_lbl = (row.get("export_batch") or "").strip()
                if st in EXCLUDED_STATUS_TOKENS:
                    met.quarantined_aborts += 1
                    self.quarantine.record("commissioning", row_num, "EXCLUDED_STATUS", row.get("test_id", ""), st, -1, batch_lbl)
                    continue
                if st not in VALID_STATUS_TOKENS:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("commissioning", row_num, "UNKNOWN_STATUS", row.get("test_id", ""), st, -1, batch_lbl)
                    continue
                try:
                    ts_utc, shifted = self.clock.parse_to_utc(row["test_ts_local"])
                    nom_raw = SafeNumericParser.parse_float(row["nominal_rating"])
                    ver_raw = SafeNumericParser.parse_float(row["verified_reading"])
                    pmu_val = SafeNumericParser.parse_float(row.get("pmu_audit_mw", ""), allow_blank=True)
                    amb_c = SafeNumericParser.parse_float(row["ambient_temp_c"])
                    seq = SafeNumericParser.parse_int(row["gateway_seq"])
                except ValueError:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("commissioning", row_num, "PARSE_ERROR", row.get("test_id", ""), st, -1, batch_lbl)
                    continue

                if shifted:
                    met.dst_offset_resolutions += 1
                local_key = self.clock.strip_local_key(row["test_ts_local"])
                payload = {
                    "test_id": row["test_id"].strip(),
                    "bank_id": row["bank_id"].strip(),
                    "module_id": row["module_id"].strip(),
                    "nominal_rating_raw": nom_raw,
                    "verified_reading_raw": ver_raw,
                    "nominal_mw": nom_raw,
                    "verified_mw": ver_raw,
                    "reading_unit": row["reading_unit"].strip(),
                    "pmu_audit_mw": pmu_val,
                    "ambient_temp_c": amb_c,
                    "operator_name": row["operator_name"].strip(),
                }
                frames.append(
                    RawFrame(
                        stream_name="commissioning",
                        row_num=row_num,
                        raw_key=f"{payload['test_id']}|{local_key}",
                        logical_key=f"{payload['test_id']}|{local_key}",
                        local_ts_raw=row["test_ts_local"].strip(),
                        ts_utc=ts_utc,
                        hour_index=self.clock.utc_to_hour_index(ts_utc),
                        gateway_seq=seq,
                        unwrapped_seq=seq,
                        batch_rank=self.ranker.parse(batch_lbl),
                        export_batch=batch_lbl,
                        status_token=st,
                        payload=payload,
                        offset_shifted=shifted,
                    )
                )
        return frames

    def _parse_aeso_clearing_rows(self, path: str, met: StreamStageMetrics) -> List[RawFrame]:
        frames: List[RawFrame] = []
        with open(path, "r", encoding="utf-8", newline="") as fh:
            for row_num, row in enumerate(csv.DictReader(fh), start=2):
                met.raw_rows_read += 1
                st = (row.get("feed_status") or "").strip().upper()
                batch_lbl = (row.get("export_batch") or "").strip()
                if st in EXCLUDED_STATUS_TOKENS:
                    met.quarantined_aborts += 1
                    self.quarantine.record("aeso_clearing", row_num, "EXCLUDED_STATUS", row.get("settlement_id", ""), st, -1, batch_lbl)
                    continue
                if st not in VALID_STATUS_TOKENS:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("aeso_clearing", row_num, "UNKNOWN_STATUS", row.get("settlement_id", ""), st, -1, batch_lbl)
                    continue
                try:
                    ts_utc, shifted = self.clock.parse_to_utc(row["local_ts"])
                    hr_raw = SafeNumericParser.parse_int(row["hour_index"])
                    load_z = SafeNumericParser.parse_float(row["load_index_z"])
                    s_comp = SafeNumericParser.parse_float(row["competing_ffr_supply_mw"])
                    p_ffr = SafeNumericParser.parse_float(row["ffr_clearing_cad_mwh"])
                    seq = SafeNumericParser.parse_int(row["gateway_seq"])
                except ValueError:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("aeso_clearing", row_num, "PARSE_ERROR", row.get("settlement_id", ""), st, -1, batch_lbl)
                    continue

                if shifted:
                    met.dst_offset_resolutions += 1
                local_key = self.clock.strip_local_key(row["local_ts"])
                payload = {
                    "settlement_id": row["settlement_id"].strip(),
                    "wind_tranche": row["wind_tranche"].strip(),
                    "load_index_z": load_z,
                    "competing_ffr_supply_mw": s_comp,
                    "ffr_clearing_cad_mwh": p_ffr,
                }
                frames.append(
                    RawFrame(
                        stream_name="aeso_clearing",
                        row_num=row_num,
                        raw_key=f"LOC:{local_key}",
                        logical_key=f"LOC:{local_key}",
                        local_ts_raw=row["local_ts"].strip(),
                        ts_utc=ts_utc,
                        hour_index=hr_raw,
                        gateway_seq=seq,
                        unwrapped_seq=seq,
                        batch_rank=self.ranker.parse(batch_lbl),
                        export_batch=batch_lbl,
                        status_token=st,
                        payload=payload,
                        offset_shifted=shifted,
                    )
                )
        return frames

    def _parse_dcs_trips_rows(self, path: str, met: StreamStageMetrics) -> List[RawFrame]:
        frames: List[RawFrame] = []
        with open(path, "r", encoding="utf-8", newline="") as fh:
            for row_num, row in enumerate(csv.DictReader(fh), start=2):
                met.raw_rows_read += 1
                st = (row.get("dcs_status") or "").strip().upper()
                batch_lbl = (row.get("export_batch") or "").strip()
                if st in EXCLUDED_STATUS_TOKENS:
                    met.quarantined_aborts += 1
                    self.quarantine.record("dcs_trips", row_num, "EXCLUDED_STATUS", row.get("event_id", ""), st, -1, batch_lbl)
                    continue
                if st not in VALID_STATUS_TOKENS:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("dcs_trips", row_num, "UNKNOWN_STATUS", row.get("event_id", ""), st, -1, batch_lbl)
                    continue
                try:
                    ts_utc, shifted = self.clock.parse_to_utc(row["event_ts_local"])
                    bank_id = row["bank_id"].strip()
                    if bank_id not in VALID_BANKS:
                        raise ValueError(f"Unknown bank_id: {bank_id}")
                    curt = SafeNumericParser.parse_float(row["curtailment_mwh"])
                    dur = SafeNumericParser.parse_float(row["duration_min"])
                    thd = SafeNumericParser.parse_float(row["grid_thd_pct"])
                    amb = SafeNumericParser.parse_float(row["ambient_temp_c"])
                    seq = SafeNumericParser.parse_int(row["gateway_seq"])
                except ValueError:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("dcs_trips", row_num, "PARSE_ERROR", row.get("event_id", ""), st, -1, batch_lbl)
                    continue

                if shifted:
                    met.dst_offset_resolutions += 1
                local_key = self.clock.strip_local_key(row["event_ts_local"])
                mst_hour = self.clock.wall_clock_mst_hour_index(local_key)
                payload = {
                    "event_id": row["event_id"].strip(),
                    "bank_id": bank_id,
                    "alarm_code": row["alarm_code"].strip(),
                    "curtailment_mwh": curt,
                    "duration_min": dur,
                    "grid_thd_pct": thd,
                    "ambient_temp_c": amb,
                }
                frames.append(
                    RawFrame(
                        stream_name="dcs_trips",
                        row_num=row_num,
                        raw_key=f"{payload['event_id']}|{bank_id}|{local_key}",
                        logical_key=f"{payload['event_id']}|{bank_id}|{local_key}",
                        local_ts_raw=row["event_ts_local"].strip(),
                        ts_utc=ts_utc,
                        hour_index=mst_hour,
                        gateway_seq=seq,
                        unwrapped_seq=seq,
                        batch_rank=self.ranker.parse(batch_lbl),
                        export_batch=batch_lbl,
                        status_token=st,
                        payload=payload,
                        offset_shifted=shifted,
                    )
                )
        return frames

    def _parse_bank_dispatch_rows(self, path: str, met: StreamStageMetrics) -> List[RawFrame]:
        frames: List[RawFrame] = []
        with open(path, "r", encoding="utf-8", newline="") as fh:
            for row_num, row in enumerate(csv.DictReader(fh), start=2):
                met.raw_rows_read += 1
                st = (row.get("tag_quality") or "").strip().upper()
                batch_lbl = (row.get("export_batch") or "").strip()
                if st in EXCLUDED_STATUS_TOKENS:
                    met.quarantined_aborts += 1
                    self.quarantine.record("bank_dispatch", row_num, "EXCLUDED_STATUS", row.get("telemetry_id", ""), st, -1, batch_lbl)
                    continue
                if st not in VALID_STATUS_TOKENS:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("bank_dispatch", row_num, "UNKNOWN_STATUS", row.get("telemetry_id", ""), st, -1, batch_lbl)
                    continue
                try:
                    ts_utc, shifted = self.clock.parse_to_utc(row["local_ts"])
                    hr_raw = SafeNumericParser.parse_int(row["hour_index"])
                    bank_id = row["bank_id"].strip()
                    if bank_id not in VALID_BANKS:
                        raise ValueError(f"Unknown bank_id: {bank_id}")
                    load_mw = SafeNumericParser.parse_float(row["bank_load_mw"])
                    thd = SafeNumericParser.parse_float(row["grid_thd_pct"])
                    amb = SafeNumericParser.parse_float(row["ambient_temp_c"])
                    seq = SafeNumericParser.parse_int(row["gateway_seq"])
                except ValueError:
                    met.malformed_rows_dropped += 1
                    self.quarantine.record("bank_dispatch", row_num, "PARSE_ERROR", row.get("telemetry_id", ""), st, -1, batch_lbl)
                    continue

                if shifted:
                    met.dst_offset_resolutions += 1
                local_key = self.clock.strip_local_key(row["local_ts"])
                payload = {
                    "telemetry_id": row["telemetry_id"].strip(),
                    "bank_id": bank_id,
                    "bank_load_mw": load_mw,
                    "grid_thd_pct": thd,
                    "ambient_temp_c": amb,
                }
                frames.append(
                    RawFrame(
                        stream_name="bank_dispatch",
                        row_num=row_num,
                        raw_key=f"LOC:{local_key}|{bank_id}",
                        logical_key=f"LOC:{local_key}|{bank_id}",
                        local_ts_raw=row["local_ts"].strip(),
                        ts_utc=ts_utc,
                        hour_index=hr_raw,
                        gateway_seq=seq,
                        unwrapped_seq=seq,
                        batch_rank=self.ranker.parse(batch_lbl),
                        export_batch=batch_lbl,
                        status_token=st,
                        payload=payload,
                        offset_shifted=shifted,
                    )
                )
        return frames

    def _deduplicate_and_filter_watermark(
        self,
        stream_name: str,
        frames: List[RawFrame],
        met: StreamStageMetrics,
    ) -> List[RawFrame]:
        """Keep the highest-precedence transmission per logical key and drop stale wrapped frames."""
        # Unwrap 16-bit gateway sequence rolls and align Alberta frame clocks before dedup
        frames = self.realigner.realign_stream_frames(stream_name, frames)

        best_by_key: Dict[str, RawFrame] = {}
        high_watermark = -1

        for fr in frames:
            if fr.unit_scaled:
                met.unit_conversions_applied += 1
            if fr.seq_unwrapped:
                met.seq_wrap_unwraps += 1

            if stream_name in ("aeso_clearing", "bank_dispatch"):
                if high_watermark > 60000 and fr.unwrapped_seq < (high_watermark - 45000):
                    met.stale_sequence_frames_ignored += 1
                    self.quarantine.record(
                        stream_name, fr.row_num, "STALE_SEQ_WATERMARK", fr.raw_key, fr.status_token, fr.gateway_seq, fr.export_batch
                    )
                    continue
                if fr.unwrapped_seq > high_watermark:
                    high_watermark = fr.unwrapped_seq

            key = fr.logical_key
            if key in best_by_key:
                prev = best_by_key[key]
                cand_rank = (fr.batch_rank, fr.unwrapped_seq, fr.row_num)
                prev_rank = (prev.batch_rank, prev.unwrapped_seq, prev.row_num)
                met.duplicate_frames_superseded += 1
                if cand_rank > prev_rank:
                    self.quarantine.record(
                        stream_name, prev.row_num, "SUPERSEDED_DUPLICATE", prev.raw_key, prev.status_token, prev.gateway_seq, prev.export_batch
                    )
                    best_by_key[key] = fr
                else:
                    self.quarantine.record(
                        stream_name, fr.row_num, "SUPERSEDED_DUPLICATE", fr.raw_key, fr.status_token, fr.gateway_seq, fr.export_batch
                    )
            else:
                best_by_key[key] = fr

        accepted = list(best_by_key.values())
        accepted.sort(
            key=lambda fr: (
                fr.hour_index if fr.hour_index is not None else -1,
                fr.ts_utc or HISTORICAL_START_UTC,
                fr.logical_key,
            )
        )
        return accepted

    def _write_staged_csv(self, stream_name: str, frames: List[RawFrame], met: StreamStageMetrics) -> str:
        os.makedirs(self.output_dir, exist_ok=True)
        out_path = self._staged_path(stream_name)
        cols = STAGED_COLUMNS[stream_name]

        with open(out_path, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(cols)
            for fr in frames:
                ts_iso = self.clock.format_utc_iso(fr.ts_utc) if fr.ts_utc is not None else ""
                p = fr.payload
                if stream_name == "commissioning":
                    pmu_str = "" if p["pmu_audit_mw"] is None else f"{p['pmu_audit_mw']:.4f}"
                    writer.writerow([
                        p["test_id"],
                        p["bank_id"],
                        p["module_id"],
                        ts_iso,
                        f"{p['nominal_mw']:.4f}",
                        f"{p['verified_mw']:.4f}",
                        pmu_str,
                        f"{p['ambient_temp_c']:.2f}",
                        p["operator_name"],
                        fr.gateway_seq,
                    ])
                elif stream_name == "aeso_clearing":
                    writer.writerow([
                        p["settlement_id"],
                        fr.hour_index,
                        ts_iso,
                        p["wind_tranche"],
                        f"{p['load_index_z']:.5f}",
                        f"{p['competing_ffr_supply_mw']:.3f}",
                        f"{p['ffr_clearing_cad_mwh']:.4f}",
                        fr.gateway_seq,
                    ])
                elif stream_name == "dcs_trips":
                    writer.writerow([
                        p["event_id"],
                        p["bank_id"],
                        fr.hour_index,
                        ts_iso,
                        p["alarm_code"],
                        f"{p['curtailment_mwh']:.4f}",
                        f"{p['duration_min']:.2f}",
                        f"{p['grid_thd_pct']:.3f}",
                        f"{p['ambient_temp_c']:.2f}",
                        fr.gateway_seq,
                    ])
                elif stream_name == "bank_dispatch":
                    writer.writerow([
                        p["telemetry_id"],
                        fr.hour_index,
                        p["bank_id"],
                        ts_iso,
                        f"{p['bank_load_mw']:.2f}",
                        f"{p['grid_thd_pct']:.3f}",
                        f"{p['ambient_temp_c']:.2f}",
                        fr.gateway_seq,
                    ])

        met.staged_rows_written = len(frames)
        if frames:
            ts_vals = [fr.ts_utc for fr in frames if fr.ts_utc is not None]
            if ts_vals:
                met.min_ts_utc = self.clock.format_utc_iso(min(ts_vals))
                met.max_ts_utc = self.clock.format_utc_iso(max(ts_vals))
        return out_path

    def run_all_streams(self) -> Dict[str, StreamStageMetrics]:
        """Conform all four raw historical CSV streams into clean row-level staging tables."""
        parsers: Dict[str, Callable[[str, StreamStageMetrics], List[RawFrame]]] = {
            "commissioning": self._parse_commissioning_rows,
            "aeso_clearing": self._parse_aeso_clearing_rows,
            "dcs_trips": self._parse_dcs_trips_rows,
            "bank_dispatch": self._parse_bank_dispatch_rows,
        }
        for stream_name, parse_fn in parsers.items():
            raw_path = self._raw_path(stream_name)
            if not os.path.isfile(raw_path):
                raise FileNotFoundError(f"Required historical extract not found: {raw_path}")
            met = StreamStageMetrics(stream_name=stream_name)
            frames = parse_fn(raw_path, met)
            clean_frames = self._deduplicate_and_filter_watermark(stream_name, frames, met)
            self._write_staged_csv(stream_name, clean_frames, met)
            self.metrics[stream_name] = met
        return self.metrics


class StreamContinuityAuditor:
    """Checks temporal continuity, unique keys, and UTC hour-index consistency within each stream."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = os.path.abspath(output_dir)

    def _load(self, stream_name: str) -> List[Dict[str, str]]:
        p = os.path.join(self.output_dir, STAGED_OUTPUT_FILES[stream_name])
        with open(p, "r", encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))

    def audit_continuity(self) -> Dict[str, Any]:
        aeso = self._load("aeso_clearing")
        disp = self._load("bank_dispatch")
        trips = self._load("dcs_trips")

        aeso_hrs = {int(r["hour_index"]) for r in aeso}
        disp_keys = {(int(r["hour_index"]), r["bank_id"]) for r in disp}
        expected_hrs = set(range(HOURS_IN_ARCHIVE))
        expected_disp = {(h, b) for h in range(HOURS_IN_ARCHIVE) for b in VALID_BANKS}

        dcs_clock_ok = 0
        for r in trips:
            hi = int(r["hour_index"])
            ts = dt.datetime.strptime(r["event_ts_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            if 0 <= hi < HOURS_IN_ARCHIVE and MountainClockParser.utc_to_hour_index(ts) == hi:
                dcs_clock_ok += 1

        return {
            "aeso_missing_hours": len(expected_hrs - aeso_hrs),
            "dispatch_missing_bank_hours": len(expected_disp - disp_keys),
            "aeso_duplicate_hours": len(aeso) - len(aeso_hrs),
            "dispatch_duplicate_bank_hours": len(disp) - len(disp_keys),
            "dcs_trip_rows": len(trips),
            "dcs_utc_hour_consistent": dcs_clock_ok,
        }


class StagingVerifier:
    """Performs post-conformation row-count, temporal continuity, and unit-scale checks."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = os.path.abspath(output_dir)
        self.continuity = StreamContinuityAuditor(output_dir)

    def _read_csv(self, stream_name: str) -> List[Dict[str, str]]:
        p = os.path.join(self.output_dir, STAGED_OUTPUT_FILES[stream_name])
        with open(p, "r", encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))

    def verify_all(self) -> List[VerificationFinding]:
        """Run continuity, uniqueness, unit-bounds, and UTC clock consistency checks."""
        findings: List[VerificationFinding] = []

        comm = self._read_csv("commissioning")
        cont = self.continuity.audit_continuity()

        comm_ids = [r["test_id"] for r in comm]
        findings.append(
            VerificationFinding(
                check_id="V01_COMM_UNIQUE_IDS",
                stream_name="commissioning",
                passed=len(comm_ids) == len(set(comm_ids)) and len(comm_ids) > 0,
                detail="Unique commissioning test IDs after replay deduplication",
                observed=len(set(comm_ids)),
                expected=len(comm_ids),
            )
        )

        max_ver_mw = max((float(r["verified_mw"]) for r in comm), default=0.0)
        findings.append(
            VerificationFinding(
                check_id="V02_COMM_UNIT_SCALE",
                stream_name="commissioning",
                passed=0.5 <= max_ver_mw <= 25.0,
                detail="All commissioning readings normalized to MW scale",
                observed=round(max_ver_mw, 4),
                expected="<= 25.0 MW",
            )
        )

        findings.append(
            VerificationFinding(
                check_id="V03_AESO_HOURLY_CONTINUITY",
                stream_name="aeso_clearing",
                passed=cont["aeso_missing_hours"] == 0 and cont["aeso_duplicate_hours"] == 0,
                detail="Continuous 26,280-hour UTC clearing spine without gaps or duplicates",
                observed=f"missing={cont['aeso_missing_hours']}, dup={cont['aeso_duplicate_hours']}",
                expected="missing=0, dup=0",
            )
        )

        findings.append(
            VerificationFinding(
                check_id="V04_DISPATCH_BANK_HOUR_CONTINUITY",
                stream_name="bank_dispatch",
                passed=cont["dispatch_missing_bank_hours"] == 0 and cont["dispatch_duplicate_bank_hours"] == 0,
                detail="Continuous 78,840 bank-hour UTC dispatch spine across all three banks",
                observed=f"missing={cont['dispatch_missing_bank_hours']}, dup={cont['dispatch_duplicate_bank_hours']}",
                expected="missing=0, dup=0",
            )
        )

        findings.append(
            VerificationFinding(
                check_id="V05_DCS_UTC_HOUR_CONSISTENCY",
                stream_name="dcs_trips",
                passed=cont["dcs_trip_rows"] > 0 and cont["dcs_utc_hour_consistent"] == cont["dcs_trip_rows"],
                detail="Every DCS curtailment event carries a UTC-consistent hour_index inside [0, 26279]",
                observed=f"{cont['dcs_utc_hour_consistent']}/{cont['dcs_trip_rows']}",
                expected=f"{cont['dcs_trip_rows']}/{cont['dcs_trip_rows']}",
            )
        )

        return findings


class PipelineHealthReporter:
    """Formats JSON and console summaries of schema audits, staging metrics, and checks."""

    @staticmethod
    def write_health_json(
        output_dir: str,
        audits: Dict[str, StreamAuditResult],
        metrics: Dict[str, StreamStageMetrics],
        verifications: List[VerificationFinding],
        manifest: Optional[Dict[str, Any]],
        quarantine_summary: Dict[str, Dict[str, int]],
        quality_profile: Optional[Dict[str, Any]] = None,
        partitions: Optional[Dict[str, Any]] = None,
    ) -> str:
        payload = {
            "pipeline_version": PIPELINE_VERSION,
            "facility": FACILITY_CODE,
            "timezone": DEFAULT_TIMEZONE,
            "schema_audits": {k: v.to_dict() for k, v in sorted(audits.items())},
            "stage_metrics": {k: v.to_dict() for k, v in sorted(metrics.items())},
            "quarantine_summary": quarantine_summary,
            "verifications": [v.to_dict() for v in verifications],
            "all_verifications_passed": all(v.passed for v in verifications) if verifications else None,
            "quality_profile": quality_profile,
            "partitions": partitions,
            "manifest": manifest,
        }
        out_path = os.path.join(output_dir, "staging_pipeline_health.json")
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(payload, fh, indent=2, sort_keys=True)
            fh.write("\n")
        return out_path

    @staticmethod
    def format_console_summary(
        audits: Dict[str, StreamAuditResult],
        metrics: Dict[str, StreamStageMetrics],
        verifications: List[VerificationFinding],
    ) -> str:
        lines = [
            f"=== {FACILITY_CODE} Telemetry Staging ETL v{PIPELINE_VERSION} ===",
        ]
        if audits:
            lines.append("Schema Audits:")
            for name, a in sorted(audits.items()):
                status = "CLEAN" if a.is_clean() else "ISSUES"
                lines.append(
                    f"  - {name:18s}: {status} | raw={a.raw_rows:6d} | aborts={a.quarantined_status_rows:3d} "
                    f"| replays={a.replay_tagged_rows:4d} | kw={a.kw_unit_rows:3d} | wraps={a.seq_wrap_events}"
                )
        if metrics:
            lines.append("Staged Outputs:")
            for name, m in sorted(metrics.items()):
                lines.append(
                    f"  - {name:18s}: staged={m.staged_rows_written:6d} (raw={m.raw_rows_read:6d}, "
                    f"aborts={m.quarantined_aborts:3d}, dedup={m.duplicate_frames_superseded:4d}, "
                    f"stale={m.stale_sequence_frames_ignored:4d}, units={m.unit_conversions_applied:3d}) "
                    f"[{m.min_ts_utc} .. {m.max_ts_utc}]"
                )
        if verifications:
            lines.append("Staging Verifications:")
            for v in verifications:
                tag = "PASS" if v.passed else "FAIL"
                lines.append(f"  - [{tag}] {v.check_id}: {v.detail} (observed={v.observed}, expected={v.expected})")
        return "\n".join(lines)


def summarize_stream_distributions(output_dir: str) -> Dict[str, Dict[str, float]]:
    """Compute lightweight descriptive row-count and bounds telemetry on staged files."""
    summary: Dict[str, Dict[str, float]] = {}

    comm_path = os.path.join(output_dir, STAGED_OUTPUT_FILES["commissioning"])
    if os.path.isfile(comm_path):
        with open(comm_path, "r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        ver_vals = [float(r["verified_mw"]) for r in rows]
        pmu_vals = [float(r["pmu_audit_mw"]) for r in rows if r["pmu_audit_mw"] != ""]
        summary["commissioning"] = {
            "rows": float(len(rows)),
            "pmu_rows": float(len(pmu_vals)),
            "min_verified_mw": min(ver_vals) if ver_vals else 0.0,
            "max_verified_mw": max(ver_vals) if ver_vals else 0.0,
        }

    aeso_path = os.path.join(output_dir, STAGED_OUTPUT_FILES["aeso_clearing"])
    if os.path.isfile(aeso_path):
        with open(aeso_path, "r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        p_vals = [float(r["ffr_clearing_cad_mwh"]) for r in rows]
        s_vals = [float(r["competing_ffr_supply_mw"]) for r in rows]
        summary["aeso_clearing"] = {
            "rows": float(len(rows)),
            "min_clearing_cad": min(p_vals) if p_vals else 0.0,
            "max_clearing_cad": max(p_vals) if p_vals else 0.0,
            "median_supply_mw": statistics.median(s_vals) if s_vals else 0.0,
        }

    trips_path = os.path.join(output_dir, STAGED_OUTPUT_FILES["dcs_trips"])
    if os.path.isfile(trips_path):
        with open(trips_path, "r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        curt_vals = [float(r["curtailment_mwh"]) for r in rows]
        summary["dcs_trips"] = {
            "rows": float(len(rows)),
            "min_curtailment_mwh": min(curt_vals) if curt_vals else 0.0,
            "max_curtailment_mwh": max(curt_vals) if curt_vals else 0.0,
        }

    disp_path = os.path.join(output_dir, STAGED_OUTPUT_FILES["bank_dispatch"])
    if os.path.isfile(disp_path):
        with open(disp_path, "r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        l_vals = [float(r["bank_load_mw"]) for r in rows]
        summary["bank_dispatch"] = {
            "rows": float(len(rows)),
            "min_bank_load_mw": min(l_vals) if l_vals else 0.0,
            "max_bank_load_mw": max(l_vals) if l_vals else 0.0,
        }

    return summary


class StreamDiffComparator:
    """Compares current staged CSV metrics and SHA-256 digests against a prior health JSON baseline."""

    def __init__(self, baseline_health_path: str) -> None:
        self.baseline_health_path = os.path.abspath(baseline_health_path)

    def compare(
        self,
        current_metrics: Dict[str, StreamStageMetrics],
        current_manifest: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        if not os.path.isfile(self.baseline_health_path):
            return {
                "baseline_found": False,
                "baseline_path": self.baseline_health_path,
                "streams": {},
            }

        with open(self.baseline_health_path, "r", encoding="utf-8") as fh:
            prior = json.load(fh)

        prior_metrics = prior.get("stage_metrics") or {}
        prior_outputs = (prior.get("manifest") or {}).get("outputs") or {}
        cur_outputs = (current_manifest or {}).get("outputs") or {}

        stream_diffs: Dict[str, Any] = {}
        exact_match = True
        for stream_name, fname in sorted(STAGED_OUTPUT_FILES.items()):
            cur_m = current_metrics.get(stream_name)
            prev_m = prior_metrics.get(stream_name) or {}
            cur_rows = cur_m.staged_rows_written if cur_m else 0
            prev_rows = int(prev_m.get("staged_rows_written", 0))
            cur_sha = (cur_outputs.get(fname) or {}).get("sha256", cur_m.output_sha256 if cur_m else "")
            prev_sha = (prior_outputs.get(fname) or {}).get("sha256", prev_m.get("output_sha256", ""))
            same_rows = cur_rows == prev_rows
            same_sha = bool(cur_sha and prev_sha and cur_sha == prev_sha)
            if not same_rows or (prev_sha and not same_sha):
                exact_match = False
            stream_diffs[stream_name] = {
                "current_rows": cur_rows,
                "baseline_rows": prev_rows,
                "row_delta": cur_rows - prev_rows,
                "sha256_match": same_sha,
            }

        return {
            "baseline_found": True,
            "baseline_path": self.baseline_health_path,
            "exact_idempotent_match": exact_match,
            "streams": stream_diffs,
        }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Bow Valley Hydrogen and Storage Corp. 2025-2027 SCADA and Market Staging ETL"
    )
    parser.add_argument(
        "--input-dir",
        default=".",
        help="Directory holding the four raw 2025-2027 historical CSV extracts.",
    )
    parser.add_argument(
        "--output-dir",
        default="./staged",
        help="Destination directory for clean row-level staged CSVs and health JSON.",
    )
    parser.add_argument(
        "--audit-schema",
        action="store_true",
        help="Audit raw CSV headers, types, bounds, and rollover counts without writing staged files.",
    )
    parser.add_argument(
        "--verify-staging",
        action="store_true",
        help="Run continuity, unit-scale, and UTC clock checks after writing staged CSVs.",
    )
    parser.add_argument(
        "--checksum-manifest",
        action="store_true",
        help="Include SHA-256 input/output checksums in staging_pipeline_health.json.",
    )
    parser.add_argument(
        "--profile-quality",
        action="store_true",
        help="Compute monthly coverage and sequence span profiles in staging_pipeline_health.json.",
    )
    parser.add_argument(
        "--write-quarantine",
        action="store_true",
        help="Write quarantine_audit_log.csv listing dropped aborts and superseded duplicate rows.",
    )
    parser.add_argument(
        "--partition-by-year",
        action="store_true",
        help="Write yearly CSV warehouse partitions under <output-dir>/by_year/.",
    )
    parser.add_argument(
        "--compare-baseline",
        default=None,
        help="Optional path to a prior staging_pipeline_health.json for idempotency comparison.",
    )
    parser.add_argument(
        "--print-report",
        action="store_true",
        help="Print a concise staging health summary to stdout.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    engine = TelemetryConformationEngine(args.input_dir, args.output_dir)

    audits: Dict[str, StreamAuditResult] = {}
    for stream_name, fname in sorted(RAW_STREAM_FILES.items()):
        audits[stream_name] = engine.schema_registry.audit_stream(
            stream_name, os.path.join(engine.input_dir, fname)
        )

    if args.audit_schema:
        report = PipelineHealthReporter.format_console_summary(audits, {}, [])
        print(report)
        return 0 if all(a.is_clean() for a in audits.values()) else 2

    metrics = engine.run_all_streams()

    if args.write_quarantine:
        engine.quarantine.write_csv(engine.output_dir)

    verifications: List[VerificationFinding] = []
    if args.verify_staging:
        verifier = StagingVerifier(engine.output_dir)
        verifications = verifier.verify_all()

    quality_profile = None
    if args.profile_quality:
        profiler = RollingWindowAnomalyProfiler()
        quality_profile = profiler.profile_staged_outputs(engine.output_dir)

    partitions = None
    if args.partition_by_year:
        exporter = PartitionExporter()
        partitions = exporter.export_yearly_partitions(engine.output_dir)

    manifest = None
    if args.checksum_manifest or args.compare_baseline:
        manifest = engine.manifest_writer.build_manifest(engine.input_dir, engine.output_dir, metrics)

    baseline_diff = None
    if args.compare_baseline:
        comparator = StreamDiffComparator(args.compare_baseline)
        baseline_diff = comparator.compare(metrics, manifest)

    health_path = PipelineHealthReporter.write_health_json(
        engine.output_dir,
        audits,
        metrics,
        verifications,
        manifest,
        engine.quarantine.summary_by_stream(),
        quality_profile=quality_profile,
        partitions=partitions,
    )

    if baseline_diff is not None:
        with open(health_path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
        doc["baseline_comparison"] = baseline_diff
        with open(health_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(doc, fh, indent=2, sort_keys=True)
            fh.write("\n")

    if args.print_report:
        print(PipelineHealthReporter.format_console_summary(audits, metrics, verifications))
        dists = summarize_stream_distributions(engine.output_dir)
        print("Staged Bounds:", json.dumps(dists, sort_keys=True))
        if baseline_diff is not None:
            print("Baseline Diff:", json.dumps(baseline_diff, sort_keys=True))

    if args.verify_staging and not all(v.passed for v in verifications):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def write_etl_script(target_dir: str) -> str:
    os.makedirs(target_dir, exist_ok=True)
    out_path = os.path.join(target_dir, "bow_valley_scada_historian_etl.py")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ETL_SCRIPT.lstrip("\n"))
    return out_path
