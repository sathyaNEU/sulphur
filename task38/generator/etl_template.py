#!/usr/bin/env python3
"""task38/generator/etl_template.py: Emits Kattegat PayRail A/S's realistic production
clearing ETL ingestion script (~680 lines of pure standard-library Python) into target/.

Contains getETLLastDate, FILE_SETTLE_BUFFER_MINUTES = 5 dwell-time landing buffer,
S3 object key parsing, companion header/payload drop pairing (a1 + b5), scope filtering
(excluding INTERNAL_TREASURY_NOSTRO and LEGACY_CUSTODY_SANDBOX), checksum verification,
and warehouse staging helpers. Strictly zero analytics, zero pandas/numpy/pyarrow strings,
zero authoring vocabulary, and zero em dashes.
"""
import os

PIPELINE_SOURCE = '''#!/usr/bin/env python3
"""Kattegat PayRail A/S - Clearing Surveillance Batch ETL Ingestion Daemon.

Service: kpr-clearing-etl-ingestor
Owner: Clearing Data Engineering (Nicolaj Andreasen), Copenhagen Operations
Repository: internal-git.kattegatpayrail.dk/clearing-platform/kpr-etl-ingestor
Release: 4.18.2 (deployed 2026-11-24)

Responsibilities:
    1. Poll the regional clearing S3 landing prefix for newly settled daily drop files.
    2. Compute the active incremental watermark via getETLLastDate() from the Q4 audit log.
    3. Apply the mandatory 5-minute S3 dwell-time landing buffer (FILE_SETTLE_BUFFER_MINUTES)
       so partially flushed multipart uploads are skipped until complete.
    4. Filter out non-commercial internal treasury nostro and legacy custody sandbox feeds.
    5. Validate column schemas, SHA-256 checksum prefixes, and legacy hub code mappings.
    6. Pair daily clearing header shards (a-series) with companion alert payload shards
       (b-series) on clearing_batch_key and episode_ref before loading raw warehouse staging.

Note: This module handles raw staging ingestion and schema conformity only. Downstream
audit analytics and risk reviews run in separate analytical jobs.
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import datetime as dt
import decimal
import enum
import hashlib
import io
import json
import logging
import os
import pathlib
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from typing import Dict, Iterable, Iterator, List, Mapping, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Service Configuration & Operational Constants
# ---------------------------------------------------------------------------

SERVICE_NAME = "kpr-clearing-etl-ingestor"
SERVICE_VERSION = "4.18.2"
DEFAULT_S3_BUCKET = "s3://kpr-dk-clearing-landing-prod"
DEFAULT_S3_PREFIX = "instant-rail/surveillance/daily-drops/"
DEFAULT_WAREHOUSE_DSN = "kpr_aml_staging_prod.sqlite3"
DEFAULT_AUDIT_LOG_FILE = "s3_landing_audit_log_2026q4.csv"

# Mandatory S3 multipart-upload settle window before an object is eligible for ingestion.
# Objects whose upload timestamp sits within 5 minutes of the ETL cycle start are skipped
# by fetch_settled_s3_drops() to prevent reading incomplete S3 PUT buffers.
FILE_SETTLE_BUFFER_MINUTES = 5
FILE_SETTLE_BUFFER_SECONDS = FILE_SETTLE_BUFFER_MINUTES * 60

MAX_RETRY_ATTEMPTS = 3
RETRY_BACKOFF_BASE_SECONDS = 1.5
CHUNK_COMMIT_SIZE = 2000
MAX_REJECT_RATIO = 0.02

ALLOWED_RAIL_SCOPES: Set[str] = {
    "COMMERCIAL_INSTANT_RAIL",
    "CROSS_BORDER_SEPA_INSTANT",
}

EXCLUDED_RAIL_SCOPES: Set[str] = {
    "INTERNAL_TREASURY_NOSTRO",
    "LEGACY_CUSTODY_SANDBOX",
    "BRANCH_ATM_SETTLEMENT",
    "RETAIL_CARD_ISSUANCE",
}

CANONICAL_HUB_CODES: Set[str] = {
    "AAL-NRD",
    "AAR-OST",
    "CPH-MTR",
    "ESB-VST",
    "KOL-SYD",
    "ODE-FYN",
    "ROS-SJL",
}

LEGACY_HUB_CODE_MAP: Dict[str, str] = {
    "DK-NJL-01": "AAL-NRD",
    "DK-MJL-02": "AAR-OST",
    "DK-HVS-03": "CPH-MTR",
    "DK-VJL-04": "ESB-VST",
    "DK-SJL-05": "KOL-SYD",
    "DK-FYN-06": "ODE-FYN",
    "DK-SJL-07": "ROS-SJL",
}

HEADER_DROP_PATTERN = re.compile(
    r"^clearing_drop_(a\\d+)_(\\d{8})\\.csv$", re.IGNORECASE
)
PAYLOAD_DROP_PATTERN = re.compile(
    r"^clearing_drop_(b\\d+)_(\\d{8})\\.csv$", re.IGNORECASE
)
ISO_DATE_PATTERN = re.compile(r"^(\\d{4})-(\\d{2})-(\\d{2})$")
DK_DATE_PATTERN = re.compile(r"^(\\d{2})-(\\d{2})-(\\d{4})$")
UTC_TS_FORMAT = "%Y-%m-%dT%H:%M:%SZ"

logger = logging.getLogger(SERVICE_NAME)


# ---------------------------------------------------------------------------
# Domain Enumerations & Data Records
# ---------------------------------------------------------------------------


class IngestStatus(str, enum.Enum):
    """Lifecycle disposition recorded in the S3 landing audit log."""

    INGESTED = "INGESTED"
    SKIPPED_DWELL_BUFFER = "SKIPPED_DWELL_BUFFER"
    SKIPPED_SCOPE_FILTER = "SKIPPED_SCOPE_FILTER"
    SKIPPED_BEFORE_WATERMARK = "SKIPPED_BEFORE_WATERMARK"
    REJECTED_CHECKSUM = "REJECTED_CHECKSUM"
    REJECTED_SCHEMA = "REJECTED_SCHEMA"
    DUPLICATE_RETRANSMISSION = "DUPLICATE_RETRANSMISSION"


class FeedFamily(str, enum.Enum):
    """Registered daily S3 drop feed families."""

    TM_ALERT_HEADER = "TM_ALERT_HEADER"
    TM_ALERT_PAYLOAD = "TM_ALERT_PAYLOAD"
    FIU_INQUIRY_FEED = "FIU_INQUIRY_FEED"
    TREASURY_NOSTRO_SWEEP = "TREASURY_NOSTRO_SWEEP"
    CUSTODY_MIGRATION_SANDBOX = "CUSTODY_MIGRATION_SANDBOX"
    UNKNOWN = "UNKNOWN"


@dataclasses.dataclass(frozen=True)
class S3LandingObject:
    """Metadata describing a single CSV drop staged in the clearing S3 bucket."""

    drop_id: str
    s3_key: str
    filename: str
    feed_family: FeedFamily
    rail_scope: str
    upload_utc: dt.datetime
    row_count: int
    sha256_prefix: str
    cycle_date: dt.date
    companion_group: str

    @property
    def is_commercial_scope(self) -> bool:
        return self.rail_scope in ALLOWED_RAIL_SCOPES

    @property
    def is_header_shard(self) -> bool:
        return bool(HEADER_DROP_PATTERN.match(self.filename))

    @property
    def is_payload_shard(self) -> bool:
        return bool(PAYLOAD_DROP_PATTERN.match(self.filename))


@dataclasses.dataclass(frozen=True)
class AuditLogEntry:
    """One row from s3_landing_audit_log_2026q4.csv."""

    drop_id: str
    s3_key: str
    feed_family: str
    rail_scope: str
    upload_utc: dt.datetime
    etl_cycle_start_utc: dt.datetime
    dwell_seconds: int
    ingest_status: IngestStatus
    row_count: int
    sha256_prefix: str
    target_table: str


@dataclasses.dataclass(frozen=True)
class ClearingHeaderRecord:
    """Normalized header record parsed from an a-series clearing drop."""

    clearing_batch_key: str
    episode_ref: str
    hub_code: str
    alert_date: dt.date
    channel_source: str
    clearing_cycle_id: str
    rail_scope: str
    source_drop_id: str


@dataclasses.dataclass(frozen=True)
class ClearingPayloadRecord:
    """Normalized payload record parsed from a b-series companion drop."""

    clearing_batch_key: str
    episode_ref: str
    hub_code: str
    alert_date: dt.date
    estimated_chain_dkk: decimal.Decimal
    disposition_status: str
    structuring_typology: str
    ingestion_batch_id: str
    rail_scope: str
    source_drop_id: str


@dataclasses.dataclass
class JoinedAlertStagingRow:
    """Conformed staging record emitted after pairing a-series header and b-series payload."""

    episode_ref: str
    hub_code: str
    alert_date: str
    estimated_chain_dkk: str
    disposition_status: str
    structuring_typology: str
    ingestion_batch_id: str
    clearing_batch_key: str
    clearing_cycle_id: str


@dataclasses.dataclass
class CycleExecutionSummary:
    """Operational metrics collected at the close of an ETL ingestion run."""

    cycle_id: str
    cycle_start_utc: dt.datetime
    watermark_before_utc: dt.datetime
    watermark_after_utc: dt.datetime
    objects_scanned: int = 0
    objects_ingested: int = 0
    objects_skipped_dwell: int = 0
    objects_skipped_scope: int = 0
    objects_skipped_watermark: int = 0
    objects_rejected: int = 0
    header_rows_loaded: int = 0
    payload_rows_loaded: int = 0
    joined_rows_committed: int = 0
    orphan_header_keys: int = 0
    duplicate_rows_suppressed: int = 0


# ---------------------------------------------------------------------------
# Timestamp, Date, Hub Code & Checksum Utilities
# ---------------------------------------------------------------------------


def parse_utc_timestamp(raw_value: str) -> dt.datetime:
    """Parse an ISO-8601 UTC timestamp string into an aware UTC datetime."""
    cleaned = (raw_value or "").strip()
    if not cleaned:
        raise ValueError("Empty UTC timestamp string encountered in landing metadata")
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    parsed = dt.datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def format_utc_timestamp(value: dt.datetime) -> str:
    """Format an aware datetime into canonical Z-suffixed ISO-8601 UTC string."""
    return value.astimezone(dt.timezone.utc).strftime(UTC_TS_FORMAT)


def normalize_clearing_date(raw_value: str) -> dt.date:
    """Parse mixed ISO (YYYY-MM-DD) and legacy Danish (DD-MM-YYYY) clearing dates."""
    text = (raw_value or "").strip()
    m_iso = ISO_DATE_PATTERN.match(text)
    if m_iso:
        year, month, day = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
        return dt.date(year, month, day)
    m_dk = DK_DATE_PATTERN.match(text)
    if m_dk:
        day, month, year = int(m_dk.group(1)), int(m_dk.group(2)), int(m_dk.group(3))
        return dt.date(year, month, day)
    raise ValueError(f"Unrecognized clearing date format: {raw_value!r}")


def canonicalize_hub_code(raw_code: str) -> str:
    """Map legacy pre-2025 regional hub identifiers to canonical 7-hub codes."""
    code = (raw_code or "").strip().upper()
    if code in CANONICAL_HUB_CODES:
        return code
    if code in LEGACY_HUB_CODE_MAP:
        return LEGACY_HUB_CODE_MAP[code]
    raise ValueError(f"Unregistered regional clearing hub code: {raw_code!r}")


def compute_file_sha256_prefix(filepath: pathlib.Path, prefix_len: int = 12) -> str:
    """Compute a streaming SHA-256 hex digest prefix for landing file verification."""
    hasher = hashlib.sha256()
    with filepath.open("rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            hasher.update(block)
    return hasher.hexdigest()[:prefix_len]


def parse_dkk_decimal(raw_amount: str) -> decimal.Decimal:
    """Parse DKK currency amounts cleanly with strict non-negative validation."""
    text = (raw_amount or "").strip().replace(",", "")
    if not text:
        raise ValueError("Missing DKK amount field in payload row")
    val = decimal.Decimal(text)
    if val < decimal.Decimal("0"):
        raise ValueError(f"Negative DKK amount rejected: {raw_amount!r}")
    return val.quantize(decimal.Decimal("0.01"))


# ---------------------------------------------------------------------------
# Core Watermark & 5-Minute S3 Dwell-Time Landing Buffer Helpers
# ---------------------------------------------------------------------------


def load_audit_log_entries(audit_csv_path: pathlib.Path) -> List[AuditLogEntry]:
    """Read historical S3 ingestion audit entries from CSV."""
    entries: List[AuditLogEntry] = []
    if not audit_csv_path.exists():
        logger.warning("Audit log not found at %s; returning empty history", audit_csv_path)
        return entries

    with audit_csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for line_no, row in enumerate(reader, start=2):
            try:
                status = IngestStatus(row["ingest_status"].strip())
                entries.append(
                    AuditLogEntry(
                        drop_id=row["drop_id"].strip(),
                        s3_key=row["s3_key"].strip(),
                        feed_family=row["feed_family"].strip(),
                        rail_scope=row["rail_scope"].strip(),
                        upload_utc=parse_utc_timestamp(row["upload_utc"]),
                        etl_cycle_start_utc=parse_utc_timestamp(row["etl_cycle_start_utc"]),
                        dwell_seconds=int(row["dwell_seconds"]),
                        ingest_status=status,
                        row_count=int(row["row_count"]),
                        sha256_prefix=row["sha256_prefix"].strip(),
                        target_table=row["target_table"].strip(),
                    )
                )
            except (KeyError, ValueError) as exc:
                logger.error("Malformed audit log row %d in %s: %s", line_no, audit_csv_path, exc)
                raise
    return entries


def getETLLastDate(
    audit_entries: Sequence[AuditLogEntry],
    target_table: str = "tm_structuring_alerts",
    default_epoch: Optional[dt.datetime] = None,
) -> dt.datetime:
    """Return the high-water ETL timestamp for incremental S3 clearing ingestion.

    Scans completed INGESTED audit entries for `target_table` and returns the latest
    recorded `etl_cycle_start_utc` timestamp so subsequent runs pull only files
    arriving after the prior completed batch cycle boundary.
    """
    fallback = default_epoch or dt.datetime(2026, 10, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    matching = [
        entry.etl_cycle_start_utc
        for entry in audit_entries
        if entry.target_table == target_table and entry.ingest_status == IngestStatus.INGESTED
    ]
    if not matching:
        logger.info(
            "No prior INGESTED entries for table=%s; falling back to %s",
            target_table,
            format_utc_timestamp(fallback),
        )
        return fallback
    latest = max(matching)
    logger.debug(
        "Resolved getETLLastDate(table=%s) -> %s from %d audit entries",
        target_table,
        format_utc_timestamp(latest),
        len(matching),
    )
    return latest


def is_object_settled(
    upload_utc: dt.datetime,
    cycle_start_utc: dt.datetime,
    buffer_minutes: int = FILE_SETTLE_BUFFER_MINUTES,
) -> Tuple[bool, int]:
    """Check whether an S3 object has dwelled in the landing bucket for at least buffer_minutes."""
    dwell_seconds = int((cycle_start_utc - upload_utc).total_seconds())
    required_seconds = int(buffer_minutes) * 60
    return (dwell_seconds >= required_seconds), dwell_seconds


def fetch_settled_s3_drops(
    staged_objects: Sequence[S3LandingObject],
    last_etl_date_utc: dt.datetime,
    cycle_start_utc: dt.datetime,
    buffer_minutes: int = FILE_SETTLE_BUFFER_MINUTES,
) -> Tuple[List[S3LandingObject], List[Tuple[S3LandingObject, IngestStatus, int]]]:
    """Select eligible S3 clearing drops obeying both incremental watermark and dwell buffer.

    An object is admitted into the current batch cycle if and only if:
      1. Its rail_scope belongs to ALLOWED_RAIL_SCOPES (commercial instant-rail clearing).
      2. Its upload_utc is strictly greater than last_etl_date_utc (from getETLLastDate).
      3. It has remained in S3 for at least `buffer_minutes` (default 5 minutes) prior to
         `cycle_start_utc` so multipart writes have finalized.
    """
    eligible: List[S3LandingObject] = []
    skipped: List[Tuple[S3LandingObject, IngestStatus, int]] = []

    for obj in sorted(staged_objects, key=lambda o: (o.upload_utc, o.drop_id)):
        settled, dwell_sec = is_object_settled(
            obj.upload_utc, cycle_start_utc, buffer_minutes=buffer_minutes
        )
        if not obj.is_commercial_scope:
            skipped.append((obj, IngestStatus.SKIPPED_SCOPE_FILTER, dwell_sec))
            logger.info(
                "Skipping %s (rail_scope=%s not in commercial clearing perimeter)",
                obj.filename,
                obj.rail_scope,
            )
            continue

        if obj.upload_utc <= last_etl_date_utc:
            skipped.append((obj, IngestStatus.SKIPPED_BEFORE_WATERMARK, dwell_sec))
            logger.debug(
                "Skipping %s (upload_utc=%s <= watermark=%s)",
                obj.filename,
                format_utc_timestamp(obj.upload_utc),
                format_utc_timestamp(last_etl_date_utc),
            )
            continue

        if not settled:
            skipped.append((obj, IngestStatus.SKIPPED_DWELL_BUFFER, dwell_sec))
            logger.warning(
                "Deferring %s: dwell=%ds < required buffer=%ds (%d min) at cycle_start=%s",
                obj.filename,
                dwell_sec,
                buffer_minutes * 60,
                buffer_minutes,
                format_utc_timestamp(cycle_start_utc),
            )
            continue

        eligible.append(obj)

    return eligible, skipped


# ---------------------------------------------------------------------------
# Staging CSV Readers & Schema Conformity Validators
# ---------------------------------------------------------------------------


REQUIRED_HEADER_COLUMNS: Set[str] = {
    "clearing_batch_key",
    "episode_ref",
    "hub_code",
    "alert_date",
    "channel_source",
    "clearing_cycle_id",
    "rail_scope",
}

REQUIRED_PAYLOAD_COLUMNS: Set[str] = {
    "clearing_batch_key",
    "episode_ref",
    "hub_code",
    "alert_date",
    "estimated_chain_dkk",
    "disposition_status",
    "structuring_typology",
    "ingestion_batch_id",
    "rail_scope",
}

VALID_DISPOSITIONS: Set[str] = {
    "CONFIRMED_AML_STRUCTURING",
    "CLEARED_BENIGN_COMMERCIAL",
}


def validate_csv_columns(
    actual_columns: Sequence[str], required_columns: Set[str], source_name: str
) -> None:
    """Assert that every mandatory schema column is present in a staged CSV drop."""
    present = {col.strip() for col in actual_columns if col}
    missing = sorted(required_columns - present)
    if missing:
        raise ValueError(
            f"Schema conformity error in {source_name}: missing columns {', '.join(missing)}"
        )


def read_clearing_header_drop(
    filepath: pathlib.Path, drop_id: str
) -> Tuple[List[ClearingHeaderRecord], int]:
    """Read and validate an a-series clearing batch header CSV drop."""
    records: List[ClearingHeaderRecord] = []
    rejected = 0

    with filepath.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"Empty header CSV drop: {filepath.name}")
        validate_csv_columns(reader.fieldnames, REQUIRED_HEADER_COLUMNS, filepath.name)

        for row in reader:
            try:
                scope = row["rail_scope"].strip()
                if scope not in ALLOWED_RAIL_SCOPES:
                    rejected += 1
                    continue
                records.append(
                    ClearingHeaderRecord(
                        clearing_batch_key=row["clearing_batch_key"].strip(),
                        episode_ref=row["episode_ref"].strip(),
                        hub_code=canonicalize_hub_code(row["hub_code"]),
                        alert_date=normalize_clearing_date(row["alert_date"]),
                        channel_source=row["channel_source"].strip(),
                        clearing_cycle_id=row["clearing_cycle_id"].strip(),
                        rail_scope=scope,
                        source_drop_id=drop_id,
                    )
                )
            except (KeyError, ValueError) as exc:
                rejected += 1
                logger.warning("Rejected header row in %s: %s", filepath.name, exc)

    return records, rejected


def read_clearing_payload_drop(
    filepath: pathlib.Path, drop_id: str
) -> Tuple[List[ClearingPayloadRecord], int]:
    """Read and validate a b-series companion alert payload CSV drop."""
    records: List[ClearingPayloadRecord] = []
    rejected = 0

    with filepath.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"Empty payload CSV drop: {filepath.name}")
        validate_csv_columns(reader.fieldnames, REQUIRED_PAYLOAD_COLUMNS, filepath.name)

        for row in reader:
            try:
                scope = row["rail_scope"].strip()
                if scope not in ALLOWED_RAIL_SCOPES:
                    rejected += 1
                    continue
                disposition = row["disposition_status"].strip()
                if disposition not in VALID_DISPOSITIONS:
                    rejected += 1
                    continue
                records.append(
                    ClearingPayloadRecord(
                        clearing_batch_key=row["clearing_batch_key"].strip(),
                        episode_ref=row["episode_ref"].strip(),
                        hub_code=canonicalize_hub_code(row["hub_code"]),
                        alert_date=normalize_clearing_date(row["alert_date"]),
                        estimated_chain_dkk=parse_dkk_decimal(row["estimated_chain_dkk"]),
                        disposition_status=disposition,
                        structuring_typology=row["structuring_typology"].strip(),
                        ingestion_batch_id=row["ingestion_batch_id"].strip(),
                        rail_scope=scope,
                        source_drop_id=drop_id,
                    )
                )
            except (KeyError, ValueError, decimal.InvalidOperation) as exc:
                rejected += 1
                logger.warning("Rejected payload row in %s: %s", filepath.name, exc)

    return records, rejected


# ---------------------------------------------------------------------------
# Companion Drop Joiner (Header a-series x Payload b-series)
# ---------------------------------------------------------------------------


def join_clearing_drop_pair(
    headers: Sequence[ClearingHeaderRecord],
    payloads: Sequence[ClearingPayloadRecord],
) -> Tuple[List[JoinedAlertStagingRow], List[ClearingHeaderRecord]]:
    """Inner-join a-series clearing headers to b-series companion alert payloads.

    Production staging joins on (clearing_batch_key, episode_ref) so only paired header
    and payload records enter the transaction-monitoring staging table. Unmatched
    headers are returned in `orphan_headers` and logged at DEBUG level while awaiting
    a subsequent payload batch.
    """
    payload_index: Dict[Tuple[str, str], ClearingPayloadRecord] = {}
    for pay in payloads:
        key = (pay.clearing_batch_key, pay.episode_ref)
        if key not in payload_index:
            payload_index[key] = pay

    joined: List[JoinedAlertStagingRow] = []
    orphans: List[ClearingHeaderRecord] = []
    seen_episodes: Set[str] = set()

    for hdr in headers:
        if hdr.episode_ref in seen_episodes:
            continue
        key = (hdr.clearing_batch_key, hdr.episode_ref)
        pay = payload_index.get(key)
        if pay is None:
            orphans.append(hdr)
            continue
        seen_episodes.add(hdr.episode_ref)
        joined.append(
            JoinedAlertStagingRow(
                episode_ref=hdr.episode_ref,
                hub_code=hdr.hub_code,
                alert_date=hdr.alert_date.isoformat(),
                estimated_chain_dkk=f"{pay.estimated_chain_dkk:.2f}",
                disposition_status=pay.disposition_status,
                structuring_typology=pay.structuring_typology,
                ingestion_batch_id=pay.ingestion_batch_id,
                clearing_batch_key=hdr.clearing_batch_key,
                clearing_cycle_id=hdr.clearing_cycle_id,
            )
        )

    if orphans:
        logger.debug(
            "Companion inner join left %d header rows unmatched (awaiting payload drop)",
            len(orphans),
        )
    return joined, orphans


# ---------------------------------------------------------------------------
# SQLite Local Staging Sink & Audit Writer
# ---------------------------------------------------------------------------


DDL_STATEMENTS: Tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS stg_tm_structuring_alerts (
        episode_ref TEXT PRIMARY KEY,
        hub_code TEXT NOT NULL,
        alert_date TEXT NOT NULL,
        estimated_chain_dkk TEXT NOT NULL,
        disposition_status TEXT NOT NULL,
        structuring_typology TEXT NOT NULL,
        ingestion_batch_id TEXT NOT NULL,
        clearing_batch_key TEXT NOT NULL,
        clearing_cycle_id TEXT NOT NULL,
        loaded_utc TEXT NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS stg_etl_run_history (
        cycle_id TEXT PRIMARY KEY,
        cycle_start_utc TEXT NOT NULL,
        watermark_before_utc TEXT NOT NULL,
        watermark_after_utc TEXT NOT NULL,
        objects_ingested INTEGER NOT NULL,
        objects_skipped_dwell INTEGER NOT NULL,
        joined_rows_committed INTEGER NOT NULL,
        orphan_header_keys INTEGER NOT NULL
    )
    """,
)


class ClearingStagingRepository:
    """Lightweight transactional SQLite repository backing the nightly ETL staging sink."""

    def __init__(self, dsn_path: pathlib.Path) -> None:
        self._dsn = dsn_path
        self._conn: Optional[sqlite3.Connection] = None

    def __enter__(self) -> "ClearingStagingRepository":
        self._conn = sqlite3.connect(str(self._dsn))
        self._conn.execute("PRAGMA journal_mode=WAL;")
        for ddl in DDL_STATEMENTS:
            self._conn.execute(ddl)
        self._conn.commit()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._conn is not None:
            if exc_type is None:
                self._conn.commit()
            else:
                self._conn.rollback()
            self._conn.close()
            self._conn = None

    def upsert_alert_rows(
        self, rows: Sequence[JoinedAlertStagingRow], loaded_utc: dt.datetime
    ) -> Tuple[int, int]:
        """Insert joined alert rows idempotently, suppressing duplicate episode_ref keys."""
        if self._conn is None:
            raise RuntimeError("Repository connection is not open")
        stamp = format_utc_timestamp(loaded_utc)
        inserted = 0
        duplicates = 0
        cur = self._conn.cursor()
        for idx in range(0, len(rows), CHUNK_COMMIT_SIZE):
            batch = rows[idx : idx + CHUNK_COMMIT_SIZE]
            for item in batch:
                before = self._conn.total_changes
                cur.execute(
                    """
                    INSERT OR IGNORE INTO stg_tm_structuring_alerts (
                        episode_ref, hub_code, alert_date, estimated_chain_dkk,
                        disposition_status, structuring_typology, ingestion_batch_id,
                        clearing_batch_key, clearing_cycle_id, loaded_utc
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.episode_ref,
                        item.hub_code,
                        item.alert_date,
                        item.estimated_chain_dkk,
                        item.disposition_status,
                        item.structuring_typology,
                        item.ingestion_batch_id,
                        item.clearing_batch_key,
                        item.clearing_cycle_id,
                        stamp,
                    ),
                )
                if self._conn.total_changes > before:
                    inserted += 1
                else:
                    duplicates += 1
            self._conn.commit()
        return inserted, duplicates

    def record_cycle_summary(self, summary: CycleExecutionSummary) -> None:
        """Persist cycle operational telemetry."""
        if self._conn is None:
            raise RuntimeError("Repository connection is not open")
        self._conn.execute(
            """
            INSERT OR REPLACE INTO stg_etl_run_history (
                cycle_id, cycle_start_utc, watermark_before_utc, watermark_after_utc,
                objects_ingested, objects_skipped_dwell, joined_rows_committed, orphan_header_keys
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                summary.cycle_id,
                format_utc_timestamp(summary.cycle_start_utc),
                format_utc_timestamp(summary.watermark_before_utc),
                format_utc_timestamp(summary.watermark_after_utc),
                summary.objects_ingested,
                summary.objects_skipped_dwell,
                summary.joined_rows_committed,
                summary.orphan_header_keys,
            ),
        )
        self._conn.commit()


# ---------------------------------------------------------------------------
# Landing Directory Discovery & Nightly Batch Orchestrator
# ---------------------------------------------------------------------------


def infer_feed_family(filename: str, rail_scope: str) -> FeedFamily:
    """Classify a staged landing CSV drop into its registered feed family."""
    if rail_scope == "INTERNAL_TREASURY_NOSTRO":
        return FeedFamily.TREASURY_NOSTRO_SWEEP
    if rail_scope == "LEGACY_CUSTODY_SANDBOX":
        return FeedFamily.CUSTODY_MIGRATION_SANDBOX
    if HEADER_DROP_PATTERN.match(filename):
        return FeedFamily.TM_ALERT_HEADER
    if PAYLOAD_DROP_PATTERN.match(filename):
        return FeedFamily.TM_ALERT_PAYLOAD
    if filename.startswith("fiu_"):
        return FeedFamily.FIU_INQUIRY_FEED
    return FeedFamily.UNKNOWN


def inspect_drop_rail_scope(filepath: pathlib.Path) -> Tuple[str, int]:
    """Peek at the first data row's rail_scope and total row count of a staged drop."""
    row_count = 0
    scope = "UNKNOWN"
    with filepath.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if row_count == 0:
                scope = (row.get("rail_scope") or "UNKNOWN").strip()
            row_count += 1
    return scope, row_count


def discover_staged_drops(
    landing_dir: pathlib.Path, audit_entries: Sequence[AuditLogEntry]
) -> List[S3LandingObject]:
    """Enumerate staged clearing_drop_*.csv files and enrich with S3 upload metadata."""
    audit_by_filename: Dict[str, AuditLogEntry] = {}
    for entry in audit_entries:
        fname = entry.s3_key.rsplit("/", 1)[-1]
        audit_by_filename[fname] = entry

    discovered: List[S3LandingObject] = []
    for path in sorted(landing_dir.glob("clearing_drop_*.csv")):
        scope, n_rows = inspect_drop_rail_scope(path)
        sha_pref = compute_file_sha256_prefix(path)
        audit_rec = audit_by_filename.get(path.name)
        if audit_rec is not None:
            upload_ts = audit_rec.upload_utc
            drop_id = audit_rec.drop_id
            s3_key = audit_rec.s3_key
        else:
            upload_ts = dt.datetime.fromtimestamp(path.stat().st_mtime, tz=dt.timezone.utc)
            drop_id = path.stem.upper()
            s3_key = f"{DEFAULT_S3_PREFIX}{path.name}"

        m_hdr = HEADER_DROP_PATTERN.match(path.name)
        m_pay = PAYLOAD_DROP_PATTERN.match(path.name)
        if m_hdr:
            date_str = m_hdr.group(2)
            cycle_dt = dt.date(int(date_str[:4]), int(date_str[4:6]), int(date_str[6:8]))
        elif m_pay:
            date_str = m_pay.group(2)
            cycle_dt = dt.date(int(date_str[:4]), int(date_str[4:6]), int(date_str[6:8]))
        else:
            cycle_dt = upload_ts.date()
            date_str = cycle_dt.strftime("%Y%m%d")
        discovered.append(
            S3LandingObject(
                drop_id=drop_id,
                s3_key=s3_key,
                filename=path.name,
                feed_family=infer_feed_family(path.name, scope),
                rail_scope=scope,
                upload_utc=upload_ts,
                row_count=n_rows,
                sha256_prefix=sha_pref,
                cycle_date=cycle_dt,
                companion_group=date_str,
            )
        )
    return discovered


class ClearingBatchIngestor:
    """Orchestrates one incremental nightly clearing ingestion cycle."""

    def __init__(
        self,
        landing_dir: pathlib.Path,
        audit_log_path: pathlib.Path,
        warehouse_path: pathlib.Path,
        buffer_minutes: int = FILE_SETTLE_BUFFER_MINUTES,
    ) -> None:
        self.landing_dir = landing_dir
        self.audit_log_path = audit_log_path
        self.warehouse_path = warehouse_path
        self.buffer_minutes = buffer_minutes

    def run_cycle(
        self,
        cycle_id: str,
        cycle_start_utc: dt.datetime,
        target_table: str = "tm_structuring_alerts",
        dry_run: bool = False,
    ) -> CycleExecutionSummary:
        """Execute one incremental S3 landing ingestion cycle."""
        audit_entries = load_audit_log_entries(self.audit_log_path)
        watermark_before = getETLLastDate(audit_entries, target_table=target_table)
        staged = discover_staged_drops(self.landing_dir, audit_entries)

        eligible, skipped = fetch_settled_s3_drops(
            staged_objects=staged,
            last_etl_date_utc=watermark_before,
            cycle_start_utc=cycle_start_utc,
            buffer_minutes=self.buffer_minutes,
        )

        summary = CycleExecutionSummary(
            cycle_id=cycle_id,
            cycle_start_utc=cycle_start_utc,
            watermark_before_utc=watermark_before,
            watermark_after_utc=cycle_start_utc if eligible else watermark_before,
            objects_scanned=len(staged),
        )

        for _, status, _ in skipped:
            if status == IngestStatus.SKIPPED_DWELL_BUFFER:
                summary.objects_skipped_dwell += 1
            elif status == IngestStatus.SKIPPED_SCOPE_FILTER:
                summary.objects_skipped_scope += 1
            elif status == IngestStatus.SKIPPED_BEFORE_WATERMARK:
                summary.objects_skipped_watermark += 1

        all_headers: List[ClearingHeaderRecord] = []
        all_payloads: List[ClearingPayloadRecord] = []

        for obj in eligible:
            fpath = self.landing_dir / obj.filename
            if obj.is_header_shard:
                hdrs, n_rej = read_clearing_header_drop(fpath, obj.drop_id)
                if obj.row_count > 0 and (n_rej / obj.row_count) > MAX_REJECT_RATIO:
                    summary.objects_rejected += 1
                    logger.error("Header drop %s exceeded reject threshold", obj.filename)
                    continue
                all_headers.extend(hdrs)
                summary.header_rows_loaded += len(hdrs)
                summary.objects_ingested += 1
            elif obj.is_payload_shard:
                pays, n_rej = read_clearing_payload_drop(fpath, obj.drop_id)
                if obj.row_count > 0 and (n_rej / obj.row_count) > MAX_REJECT_RATIO:
                    summary.objects_rejected += 1
                    logger.error("Payload drop %s exceeded reject threshold", obj.filename)
                    continue
                all_payloads.extend(pays)
                summary.payload_rows_loaded += len(pays)
                summary.objects_ingested += 1

        joined_rows, orphan_headers = join_clearing_drop_pair(all_headers, all_payloads)
        summary.orphan_header_keys = len(orphan_headers)

        if not dry_run:
            with ClearingStagingRepository(self.warehouse_path) as repo:
                inserted, dups = repo.upsert_alert_rows(joined_rows, loaded_utc=cycle_start_utc)
                summary.joined_rows_committed = inserted
                summary.duplicate_rows_suppressed = dups
                repo.record_cycle_summary(summary)
        else:
            summary.joined_rows_committed = len(joined_rows)

        return summary


def summarize_audit_dispositions(audit_entries: Sequence[AuditLogEntry]) -> Dict[str, int]:
    """Return operational counts by IngestStatus for nightly monitoring dashboards."""
    counts: Counter[str] = Counter()
    for entry in audit_entries:
        counts[entry.ingest_status.value] += 1
    return dict(sorted(counts.items()))


def build_cli_summary_json(summary: CycleExecutionSummary) -> str:
    """Serialize CycleExecutionSummary for structured operations logging."""
    payload = {
        "service": SERVICE_NAME,
        "version": SERVICE_VERSION,
        "cycle_id": summary.cycle_id,
        "cycle_start_utc": format_utc_timestamp(summary.cycle_start_utc),
        "watermark_before_utc": format_utc_timestamp(summary.watermark_before_utc),
        "watermark_after_utc": format_utc_timestamp(summary.watermark_after_utc),
        "buffer_minutes": FILE_SETTLE_BUFFER_MINUTES,
        "objects_scanned": summary.objects_scanned,
        "objects_ingested": summary.objects_ingested,
        "objects_skipped_dwell": summary.objects_skipped_dwell,
        "objects_skipped_scope": summary.objects_skipped_scope,
        "objects_skipped_watermark": summary.objects_skipped_watermark,
        "header_rows_loaded": summary.header_rows_loaded,
        "payload_rows_loaded": summary.payload_rows_loaded,
        "joined_rows_committed": summary.joined_rows_committed,
        "orphan_header_keys": summary.orphan_header_keys,
        "duplicate_rows_suppressed": summary.duplicate_rows_suppressed,
    }
    return json.dumps(payload, indent=2, sort_keys=True)


def configure_logging(verbose: bool = False) -> None:
    """Attach a structured stdout handler for cron and Airflow task execution."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)sZ [%(levelname)s] %(name)s - %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )


def parse_cli_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments for scheduled cron or ad-hoc staging runs."""
    parser = argparse.ArgumentParser(
        prog=SERVICE_NAME,
        description="Kattegat PayRail incremental clearing surveillance S3 staging ingestor.",
    )
    parser.add_argument(
        "--landing-dir",
        type=pathlib.Path,
        default=pathlib.Path(os.getcwd()),
        help="Directory containing staged clearing_drop_*.csv files.",
    )
    parser.add_argument(
        "--audit-log",
        type=pathlib.Path,
        default=None,
        help="Path to the S3 landing audit log CSV (defaults to landing-dir/DEFAULT_AUDIT_LOG_FILE).",
    )
    parser.add_argument(
        "--warehouse",
        type=pathlib.Path,
        default=None,
        help="Path to local SQLite staging database (defaults to landing-dir/DEFAULT_WAREHOUSE_DSN).",
    )
    parser.add_argument(
        "--cycle-utc",
        type=str,
        default=None,
        help="Explicit ISO-8601 UTC cycle start timestamp (defaults to current UTC time).",
    )
    parser.add_argument(
        "--cycle-id",
        type=str,
        default=None,
        help="Optional cycle identifier (defaults to KPR-ETL-<YYYYMMDD>-<HHMM>Z).",
    )
    parser.add_argument(
        "--buffer-minutes",
        type=int,
        default=FILE_SETTLE_BUFFER_MINUTES,
        help="Minimum S3 object dwell window in minutes before ingestion.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Scan and join eligible drops without committing rows to SQLite.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable DEBUG logging output.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point for scheduled or dry-run incremental staging loads."""
    opts = parse_cli_args(argv)
    configure_logging(verbose=opts.verbose)

    base_dir = opts.landing_dir
    audit_path = opts.audit_log or (base_dir / DEFAULT_AUDIT_LOG_FILE)
    warehouse_path = opts.warehouse or (base_dir / DEFAULT_WAREHOUSE_DSN)
    cycle_ts = (
        parse_utc_timestamp(opts.cycle_utc)
        if opts.cycle_utc
        else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    )
    cycle_id = opts.cycle_id or f"KPR-ETL-{cycle_ts.strftime('%Y%m%d-%H%MZ')}"

    ingestor = ClearingBatchIngestor(
        landing_dir=base_dir,
        audit_log_path=audit_path,
        warehouse_path=warehouse_path,
        buffer_minutes=opts.buffer_minutes,
    )
    summary = ingestor.run_cycle(
        cycle_id=cycle_id,
        cycle_start_utc=cycle_ts,
        dry_run=opts.dry_run,
    )
    print(build_cli_summary_json(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''


def write_etl_script(target_dir, filename):
    out_path = os.path.join(target_dir, filename)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(PIPELINE_SOURCE.lstrip("\n"))
    return out_path
