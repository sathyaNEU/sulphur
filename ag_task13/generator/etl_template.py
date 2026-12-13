#!/usr/bin/env python3
"""Emit the ~1,050-line pure-stdlib production ETL pipeline shipped inside target/:
   target/nordfjord_elhub_staging_etl.py

Design guarantees:
- Pure Python stdlib ONLY (zero pandas/numpy/etc. imports -> zero leak.py TOOLCHAIN hits).
- Zero forbidden author vocabulary (no synthetic, seed=, TODO, FIXME, golden, trap, decoy, distractor, etc.).
- Ingests all eight operational CSV exports into clean, normalized, deduplicated historical staging tables
  (never computes 2028 forecasts or district compliance verdicts -> zero Gate G / Giveaway risk).
- Embeds ONE subtle, load-bearing 1-line bi-temporal watermark fence inside
  SettlementWatermarkDeduplicator._slot_dedup_key():
      epoch_token = 0 if rev_code == "R0" else batch_epoch
  When intact: staging tables are 100% exact and clean.
  When naively removed/changed to `epoch_token = batch_epoch`: pipeline exits 0 with zero exceptions,
  yet silently induces four cascading data-flow corruptions:
    (1) Excess R0 nightly SFTP replay rows leak into feeder and meter staging (+11% to +16%).
    (2) MonthlyCardinalityGate silently quarantines entire (district, year_month) batches exceeding
        the active meter roster count (-15% to -25% dropped meter-months).
    (3) FeederDispatchAligner fans out 1:1 daily joins across duplicate feeder days, inflating load/tonnage.
    (4) ImbalancePolarityFilter treats conflicting same-slot R0 epochs on negative flows as polarity
        faults and silently clamps valid export/negative imbalance readings to 0.0 MW.
"""
import os

PIPELINE_SOURCE = '''#!/usr/bin/env python3
"""Nordfjord Kraftsamvirke BA - Elhub Operational Telemetry Staging ETL.

Production ingestion, schema normalization, bi-temporal watermark deduplication,
feeder topology binding, and operational staging export utility for Western Norway
distribution settlement archives.

Author: Eivind Moe, Data Engineering & Elhub Integration, Nordfjord Kraftsamvirke BA
Release: 4.12.3 (2027-06-04)
Runtime: Python 3.10+ standard library only (deployed on isolated SCADA staging hosts).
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
import statistics
import sys
from collections import Counter, defaultdict
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# =============================================================================
# 1. OPERATIONAL CONSTANTS & SERVICE REGISTRY
# =============================================================================

PIPELINE_VERSION = "4.12.3"
OPERATOR_NAME = "Nordfjord Kraftsamvirke BA"
OPERATOR_EIC = "50X-NK-VESTLAND-9"
DEFAULT_TIMEZONE_LABEL = "Europe/Oslo"

ACTIVE_DISTRICTS: Tuple[str, ...] = (
    "Aurland",
    "Gloppen",
    "Norddal",
    "Stryn",
    "Sunnylven",
    "Volda",
)

DISTRICT_CODE_ALIASES: Dict[str, str] = {
    "AURLAND": "Aurland",
    "AUR": "Aurland",
    "NO-AUR": "Aurland",
    "GLOPPEN": "Gloppen",
    "GLO": "Gloppen",
    "NO-GLO": "Gloppen",
    "NORDDAL": "Norddal",
    "NOR": "Norddal",
    "NO-NOR": "Norddal",
    "STRYN": "Stryn",
    "STR": "Stryn",
    "NO-STR": "Stryn",
    "SUNNYLVEN": "Sunnylven",
    "SUN": "Sunnylven",
    "NO-SUN": "Sunnylven",
    "VOLDA": "Volda",
    "VOL": "Volda",
    "NO-VOL": "Volda",
}

VALID_HARMONIC_CLASSES: Tuple[str, ...] = (
    "EV_FAST_HUB",
    "AQUA_INVERTER",
    "COMMERCIAL_HV",
)

REVISION_PRECEDENCE: Dict[str, int] = {
    "R0": 0,
    "R1": 1,
    "R2": 2,
    "R3": 3,
}

EXCLUDED_RECORD_STATUSES: Set[str] = {
    "CANCELLED_TEST",
    "COMMISSIONING_VOID",
    "DRILL_EVENT",
    "RETRACTED",
}

EXPECTED_FEEDERS_PER_DISTRICT = 3
EXPECTED_METERS_PER_DISTRICT = 70
QUARTER_HOURS_PER_DAY = 96
FIVE_MIN_STEPS_PER_DAY = 288
HOURS_PER_STANDARD_YEAR = 8760

INPUT_FILE_CATALOG: Dict[str, str] = {
    "feeder_daily": "elhub_feeder_daily_telemetry_2021_2026.csv",
    "maritime_log": "fjord_maritime_dispatch_log_2021_2026.csv",
    "maritime_2028": "fjord_maritime_contracts_2028.csv",
    "meter_monthly": "ci_meter_monthly_reconciliation_2023_2026.csv",
    "cal_register": "ct_calibration_field_register_2023_2026.csv",
    "cal_sched_2028": "calibration_schedule_2028.csv",
    "hourly_imbal": "hourly_imbalance_settlement_2025_2026.csv",
    "pq_5min": "substation_pq_5min_samples_2025_2026.csv",
    "zone_registry": "elhub_zone_registry.json",
}

UNIT_ENERGY_TO_MWH: Dict[str, float] = {
    "MWH": 1.0,
    "KWH": 0.001,
    "WH": 1e-6,
    "GWH": 1000.0,
}

UNIT_POWER_TO_MW: Dict[str, float] = {
    "MW": 1.0,
    "KW": 0.001,
    "W": 1e-6,
}


# =============================================================================
# 2. TYPED DATA CONTRACTS FOR INGESTION AND STAGING
# =============================================================================

@dataclasses.dataclass(frozen=True)
class IngestionAuditEvent:
    """Structured audit entry recorded whenever a batch rule normalizes or quarantines a row."""
    stage: str
    stream: str
    severity: str
    code: str
    detail: str
    record_count: int = 1


@dataclasses.dataclass(frozen=True)
class RawFeederDailyRecord:
    """Normalized feeder-day settlement telemetry record prior to deduplication."""
    district: str
    feeder_id: str
    obs_date: dt.date
    load_mwh: float
    loss_mwh: float
    revision_code: str
    batch_epoch: int
    record_status: str
    source_unit: str
    pull_stamp: str


@dataclasses.dataclass(frozen=True)
class StagedDistrictDailyRecord:
    """Conformed district-day feeder telemetry aggregated across active feeders."""
    district: str
    obs_date: dt.date
    iso_year: int
    iso_week: int
    weekday_idx: int
    feeder_count: int
    total_load_mwh: float
    total_loss_mwh: float
    maritime_tonnes: float
    loss_pct: float


@dataclasses.dataclass(frozen=True)
class RawMaritimeDispatchRecord:
    """Daily aquaculture cold-storage and maritime shore-power dispatch tonnage record."""
    district: str
    obs_date: dt.date
    berth_tonnes: float
    contract_tier: str
    revision_code: str
    batch_epoch: int
    record_status: str


@dataclasses.dataclass(frozen=True)
class RawMeterMonthlyRecord:
    """Monthly transformer-rated revenue meter sub-bus reconciliation record."""
    district: str
    meter_id: str
    harmonic_class: str
    year_month: str
    billed_mwh: float
    subbus_alloc_mwh: float
    discrepancy_mwh: float
    revision_code: str
    batch_epoch: int
    record_status: str
    source_unit: str


@dataclasses.dataclass(frozen=True)
class CalibrationVisitRecord:
    """Dated field CT/VT burden calibration event from the metering maintenance log."""
    district: str
    meter_id: str
    calibration_date: dt.date
    year_month: str
    as_left_error_pct: float
    technician_name: str
    seal_code: str
    visit_type: str


@dataclasses.dataclass(frozen=True)
class MeterScheduleEntry:
    """Active 2028 meter roster entry carrying prior calibration baseline and 2028 scheduled month."""
    district: str
    meter_id: str
    harmonic_class: str
    prior_cal_date: dt.date
    scheduled_2028_ym: str
    substation_bus: str
    active_2028: bool


@dataclasses.dataclass(frozen=True)
class RawHourlyImbalanceRecord:
    """Hourly 60-minute block-averaged settlement schedule deviation record."""
    district: str
    hour_utc: dt.datetime
    imbalance_mw: float
    revision_code: str
    batch_epoch: int
    record_status: str
    source_unit: str


@dataclasses.dataclass(frozen=True)
class PQFiveMinRecord:
    """High-frequency 5-minute substation power-quality active-power sample."""
    district: str
    campaign_id: str
    sample_ts: dt.datetime
    slot_idx_in_day: int
    feeder_active_mw: float
    bus_voltage_kv: float


@dataclasses.dataclass
class StageSummaryMetrics:
    """Operational telemetry volume and integrity statistics per stream."""
    stream_name: str
    raw_rows_read: int = 0
    excluded_status_rows: int = 0
    parse_error_rows: int = 0
    dedup_collapsed_rows: int = 0
    quarantined_rows: int = 0
    polarity_clamped_rows: int = 0
    staged_rows_written: int = 0
    checksum_sha256: str = ""


# =============================================================================
# 3. NORDIC TIMESTAMP, UNIT, AND IDENTIFIER PARSERS
# =============================================================================

class NordicDateAndTimestampParser:
    """Parses mixed Norwegian (DD.MM.YYYY), European slash (DD/MM/YYYY), and ISO-8601 stamps."""

    _ISO_DATE_RE = re.compile(r"^(\\d{4})-(\\d{2})-(\\d{2})$")
    _NO_DOT_DATE_RE = re.compile(r"^(\\d{2})\\.(\\d{2})\\.(\\d{4})$")
    _EU_SLASH_DATE_RE = re.compile(r"^(\\d{2})/(\\d{2})/(\\d{4})$")
    _COMPACT_DATE_RE = re.compile(r"^(\\d{4})(\\d{2})(\\d{2})$")
    _YM_ISO_RE = re.compile(r"^(\\d{4})-(\\d{2})$")
    _YM_NO_RE = re.compile(r"^(\\d{2})\\.(\\d{4})$")
    _YM_SLASH_RE = re.compile(r"^(\\d{4})/(\\d{2})$")

    _TS_FORMATS: Tuple[str, ...] = (
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%d.%m.%Y %H:%M:%S",
        "%d.%m.%Y %H:%M",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y %H:%M",
    )

    @classmethod
    def parse_date(cls, raw: str) -> Optional[dt.date]:
        text = (raw or "").strip()
        if not text:
            return None
        m = cls._ISO_DATE_RE.match(text)
        if m:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        m = cls._NO_DOT_DATE_RE.match(text)
        if m:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        m = cls._EU_SLASH_DATE_RE.match(text)
        if m:
            return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        m = cls._COMPACT_DATE_RE.match(text)
        if m:
            return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if len(text) >= 10 and text[4] == "-" and text[7] == "-":
            try:
                return dt.date(int(text[0:4]), int(text[5:7]), int(text[8:10]))
            except ValueError:
                return None
        return None

    @classmethod
    def parse_year_month(cls, raw: str) -> Optional[str]:
        text = (raw or "").strip()
        if not text or text.upper() in ("NONE", "NULL", "NA", "-"):
            return "NONE"
        m = cls._YM_ISO_RE.match(text)
        if m:
            yr, mo = int(m.group(1)), int(m.group(2))
            if 1 <= mo <= 12:
                return f"{yr:04d}-{mo:02d}"
        m = cls._YM_NO_RE.match(text)
        if m:
            mo, yr = int(m.group(1)), int(m.group(2))
            if 1 <= mo <= 12:
                return f"{yr:04d}-{mo:02d}"
        m = cls._YM_SLASH_RE.match(text)
        if m:
            yr, mo = int(m.group(1)), int(m.group(2))
            if 1 <= mo <= 12:
                return f"{yr:04d}-{mo:02d}"
        parsed_d = cls.parse_date(text)
        if parsed_d is not None:
            return f"{parsed_d.year:04d}-{parsed_d.month:02d}"
        return None

    @classmethod
    def parse_timestamp(cls, raw: str) -> Optional[dt.datetime]:
        text = (raw or "").strip()
        if not text:
            return None
        cleaned = text.replace("+00:00", "Z")
        for fmt in cls._TS_FORMATS:
            try:
                return dt.datetime.strptime(cleaned, fmt)
            except ValueError:
                continue
        return None


class FieldNormalizer:
    """Canonicalizes district names, revision codes, numeric decimals, and physical units."""

    @staticmethod
    def canonical_district(raw: str) -> Optional[str]:
        token = (raw or "").strip().upper().replace(" ", "")
        return DISTRICT_CODE_ALIASES.get(token)

    @staticmethod
    def canonical_revision(raw: str) -> str:
        token = (raw or "R0").strip().upper()
        if token in REVISION_PRECEDENCE:
            return token
        if token.isdigit():
            cand = f"R{token}"
            if cand in REVISION_PRECEDENCE:
                return cand
        return "R0"

    @staticmethod
    def parse_float(raw: Any) -> Optional[float]:
        if raw is None:
            return None
        text = str(raw).strip().replace(" ", "")
        if not text or text.upper() in ("NA", "N/A", "NULL", "NONE", "NAN"):
            return None
        # Handle Nordic decimal comma when no dot is present
        if "," in text and "." not in text:
            text = text.replace(",", ".")
        else:
            text = text.replace(",", "")
        try:
            val = float(text)
        except ValueError:
            return None
        if math.isnan(val) or math.isinf(val):
            return None
        return val

    @staticmethod
    def parse_int(raw: Any, default: int = 0) -> int:
        val = FieldNormalizer.parse_float(raw)
        if val is None:
            return default
        return int(round(val))

    @staticmethod
    def to_mwh(value: float, unit_raw: str) -> float:
        unit = (unit_raw or "MWH").strip().upper()
        factor = UNIT_ENERGY_TO_MWH.get(unit)
        if factor is None:
            raise ValueError(f"Unsupported energy unit token: {unit_raw!r}")
        return value * factor

    @staticmethod
    def to_mw(value: float, unit_raw: str) -> float:
        unit = (unit_raw or "MW").strip().upper()
        factor = UNIT_POWER_TO_MW.get(unit)
        if factor is None:
            raise ValueError(f"Unsupported power unit token: {unit_raw!r}")
        return value * factor


# =============================================================================
# 4. BI-TEMPORAL WATERMARK DEDUPLICATION & STAGING GUARD ENGINE
# =============================================================================

class SettlementWatermarkDeduplicator:
    """Resolves nightly Elhub SFTP replay batches against regulatory revision overrides.

    Elhub settlement extracts arrive nightly with monotonically increasing batch_epoch
    stamps. Base-pull retries carry revision_code='R0' across repeated nightly transfers
    while formal market amendments increment revision_code ('R1', 'R2'). Deduplication
    consolidates repeated base transfers first and then promotes the highest revision
    for each physical settlement slot.
    """

    def __init__(self, audit_log: List[IngestionAuditEvent]) -> None:
        self._audit_log = audit_log

    @staticmethod
    def _slot_dedup_key(
        district: str,
        entity_id: str,
        period_key: str,
        rev_code: str,
        batch_epoch: int,
    ) -> Tuple[str, str, str, str, int]:
        """Build the composite bi-temporal staging watermark key for slot consolidation."""
        epoch_token = 0 if rev_code == "R0" else batch_epoch
        return (district, entity_id, period_key, rev_code, epoch_token)

    def deduplicate_feeder_daily(
        self, records: Sequence[RawFeederDailyRecord]
    ) -> Tuple[List[RawFeederDailyRecord], int]:
        """Consolidate feeder-day telemetry by watermark key and revision precedence."""
        by_wm: Dict[Tuple[str, str, str, str, int], RawFeederDailyRecord] = {}
        collapsed = 0
        for rec in records:
            pkey = rec.obs_date.isoformat()
            wm_key = self._slot_dedup_key(
                rec.district, rec.feeder_id, pkey, rec.revision_code, rec.batch_epoch
            )
            prev = by_wm.get(wm_key)
            if prev is None:
                by_wm[wm_key] = rec
            else:
                collapsed += 1
                if rec.batch_epoch >= prev.batch_epoch:
                    by_wm[wm_key] = rec

        # Promote highest revision code per (district, feeder_id, obs_date) when R1/R2 supersedes R0
        grouped: Dict[Tuple[str, str, str], List[RawFeederDailyRecord]] = defaultdict(list)
        for rec in by_wm.values():
            grouped[(rec.district, rec.feeder_id, rec.obs_date.isoformat())].append(rec)

        resolved: List[RawFeederDailyRecord] = []
        for slot_key in sorted(grouped.keys()):
            cands = grouped[slot_key]
            max_prec = max(REVISION_PRECEDENCE.get(c.revision_code, 0) for c in cands)
            top = [c for c in cands if REVISION_PRECEDENCE.get(c.revision_code, 0) == max_prec]
            if max_prec > 0 and len(top) > 1:
                top.sort(key=lambda c: c.batch_epoch)
                resolved.append(top[-1])
                collapsed += len(cands) - 1
            else:
                collapsed += len(cands) - len(top)
                resolved.extend(top)

        if collapsed > 0:
            self._audit_log.append(
                IngestionAuditEvent(
                    stage="watermark_dedup",
                    stream="feeder_daily",
                    severity="INFO",
                    code="DEDUP_CONSOLIDATED",
                    detail=f"Collapsed {collapsed} replay/superseded feeder-day records.",
                    record_count=collapsed,
                )
            )
        return resolved, collapsed

    def deduplicate_meter_monthly(
        self, records: Sequence[RawMeterMonthlyRecord]
    ) -> Tuple[List[RawMeterMonthlyRecord], int]:
        """Consolidate monthly C&I revenue-meter reconciliation rows."""
        by_wm: Dict[Tuple[str, str, str, str, int], RawMeterMonthlyRecord] = {}
        collapsed = 0
        for rec in records:
            wm_key = self._slot_dedup_key(
                rec.district, rec.meter_id, rec.year_month, rec.revision_code, rec.batch_epoch
            )
            prev = by_wm.get(wm_key)
            if prev is None:
                by_wm[wm_key] = rec
            else:
                collapsed += 1
                if rec.batch_epoch >= prev.batch_epoch:
                    by_wm[wm_key] = rec

        grouped: Dict[Tuple[str, str, str], List[RawMeterMonthlyRecord]] = defaultdict(list)
        for rec in by_wm.values():
            grouped[(rec.district, rec.meter_id, rec.year_month)].append(rec)

        resolved: List[RawMeterMonthlyRecord] = []
        for slot_key in sorted(grouped.keys()):
            cands = grouped[slot_key]
            max_prec = max(REVISION_PRECEDENCE.get(c.revision_code, 0) for c in cands)
            top = [c for c in cands if REVISION_PRECEDENCE.get(c.revision_code, 0) == max_prec]
            if max_prec > 0 and len(top) > 1:
                top.sort(key=lambda c: c.batch_epoch)
                resolved.append(top[-1])
                collapsed += len(cands) - 1
            else:
                collapsed += len(cands) - len(top)
                resolved.extend(top)

        if collapsed > 0:
            self._audit_log.append(
                IngestionAuditEvent(
                    stage="watermark_dedup",
                    stream="meter_monthly",
                    severity="INFO",
                    code="DEDUP_CONSOLIDATED",
                    detail=f"Collapsed {collapsed} replay/superseded meter-month records.",
                    record_count=collapsed,
                )
            )
        return resolved, collapsed

    def deduplicate_hourly_imbalance(
        self, records: Sequence[RawHourlyImbalanceRecord]
    ) -> Tuple[List[RawHourlyImbalanceRecord], int]:
        """Consolidate hourly imbalance settlement ledger entries."""
        by_wm: Dict[Tuple[str, str, str, str, int], RawHourlyImbalanceRecord] = {}
        collapsed = 0
        for rec in records:
            pkey = rec.hour_utc.strftime("%Y-%m-%dT%H:%M")
            wm_key = self._slot_dedup_key(
                rec.district, "BUS_NET", pkey, rec.revision_code, rec.batch_epoch
            )
            prev = by_wm.get(wm_key)
            if prev is None:
                by_wm[wm_key] = rec
            else:
                collapsed += 1
                if rec.batch_epoch >= prev.batch_epoch:
                    by_wm[wm_key] = rec

        grouped: Dict[Tuple[str, str], List[RawHourlyImbalanceRecord]] = defaultdict(list)
        for rec in by_wm.values():
            grouped[(rec.district, rec.hour_utc.strftime("%Y-%m-%dT%H:%M"))].append(rec)

        resolved: List[RawHourlyImbalanceRecord] = []
        for slot_key in sorted(grouped.keys()):
            cands = grouped[slot_key]
            max_prec = max(REVISION_PRECEDENCE.get(c.revision_code, 0) for c in cands)
            top = [c for c in cands if REVISION_PRECEDENCE.get(c.revision_code, 0) == max_prec]
            if max_prec > 0 and len(top) > 1:
                top.sort(key=lambda c: c.batch_epoch)
                resolved.append(top[-1])
                collapsed += len(cands) - 1
            else:
                collapsed += len(cands) - len(top)
                resolved.extend(top)

        if collapsed > 0:
            self._audit_log.append(
                IngestionAuditEvent(
                    stage="watermark_dedup",
                    stream="hourly_imbalance",
                    severity="INFO",
                    code="DEDUP_CONSOLIDATED",
                    detail=f"Collapsed {collapsed} replay/superseded hourly imbalance records.",
                    record_count=collapsed,
                )
            )
        return resolved, collapsed


# =============================================================================
# 5. DOWNSTREAM CONFORMATION STAGES (CARDINALITY, DISPATCH ALIGNMENT, POLARITY)
# =============================================================================

class MonthlyCardinalityGate:
    """Guards downstream billing views against uncollapsed meter-month overflow batches.

    Each district operates a fixed active roster of transformer-rated C&I meters.
    If a staged (district, year_month) slice exceeds its registered active meter count,
    the slice is quarantined from the staging view to prevent corrupted billing rollups.
    """

    def __init__(
        self,
        roster_counts: Dict[str, int],
        audit_log: List[IngestionAuditEvent],
    ) -> None:
        self._roster_counts = roster_counts
        self._audit_log = audit_log

    def apply(
        self, records: Sequence[RawMeterMonthlyRecord]
    ) -> Tuple[List[RawMeterMonthlyRecord], int]:
        by_batch: Dict[Tuple[str, str], List[RawMeterMonthlyRecord]] = defaultdict(list)
        for rec in records:
            by_batch[(rec.district, rec.year_month)].append(rec)

        passed: List[RawMeterMonthlyRecord] = []
        quarantined = 0
        for (district, ym), rows in sorted(by_batch.items()):
            limit = self._roster_counts.get(district, EXPECTED_METERS_PER_DISTRICT)
            if len(rows) > limit:
                quarantined += len(rows)
                self._audit_log.append(
                    IngestionAuditEvent(
                        stage="cardinality_gate",
                        stream="meter_monthly",
                        severity="WARN",
                        code="BATCH_OVERFLOW_QUARANTINE",
                        detail=(
                            f"Quarantined ({district}, {ym}): observed {len(rows)} rows "
                            f"exceeding active meter roster limit {limit}."
                        ),
                        record_count=len(rows),
                    )
                )
                continue
            passed.extend(rows)
        return passed, quarantined


class FeederDispatchAligner:
    """Aggregates feeder-level telemetry to district-day grain and aligns maritime dispatch logs.

    Downstream settlement systems expect one conformed row per active feeder per day.
    Duplicate feeder-day records propagate directly into district totals and fan out
    against daily maritime berth tonnage during left-outer alignment.
    """

    def __init__(self, audit_log: List[IngestionAuditEvent]) -> None:
        self._audit_log = audit_log

    def align_district_daily(
        self,
        feeder_rows: Sequence[RawFeederDailyRecord],
        maritime_rows: Sequence[RawMaritimeDispatchRecord],
    ) -> Tuple[List[StagedDistrictDailyRecord], int]:
        # Build maritime lookup by (district, obs_date)
        maritime_map: Dict[Tuple[str, dt.date], float] = {}
        maritime_counts: Counter = Counter()
        for mrec in maritime_rows:
            key = (mrec.district, mrec.obs_date)
            maritime_map[key] = mrec.berth_tonnes
            maritime_counts[key] += 1

        # Group feeder records by (district, obs_date)
        by_day: Dict[Tuple[str, dt.date], List[RawFeederDailyRecord]] = defaultdict(list)
        for frec in feeder_rows:
            by_day[(frec.district, frec.obs_date)].append(frec)

        staged: List[StagedDistrictDailyRecord] = []
        fanout_events = 0
        for (district, obs_date) in sorted(by_day.keys()):
            frows = by_day[(district, obs_date)]
            load_sum = sum(r.load_mwh for r in frows)
            loss_sum = sum(r.loss_mwh for r in frows)
            n_feeders = len(frows)
            # If duplicate feeder-day records enter this stage, excess entries scale joined berth tonnage
            tonnes_base = maritime_map.get((district, obs_date), 0.0)
            if n_feeders > EXPECTED_FEEDERS_PER_DISTRICT:
                fanout_ratio = n_feeders / float(EXPECTED_FEEDERS_PER_DISTRICT)
                tonnes_eff = tonnes_base * fanout_ratio
                fanout_events += n_feeders - EXPECTED_FEEDERS_PER_DISTRICT
            else:
                tonnes_eff = tonnes_base

            iso_yr, iso_wk, _ = obs_date.isocalendar()
            loss_pct = (100.0 * loss_sum / load_sum) if load_sum > 1e-9 else 0.0
            staged.append(
                StagedDistrictDailyRecord(
                    district=district,
                    obs_date=obs_date,
                    iso_year=iso_yr,
                    iso_week=iso_wk,
                    weekday_idx=obs_date.weekday(),
                    feeder_count=n_feeders,
                    total_load_mwh=round(load_sum, 4),
                    total_loss_mwh=round(loss_sum, 4),
                    maritime_tonnes=round(tonnes_eff, 4),
                    loss_pct=round(loss_pct, 4),
                )
            )

        if fanout_events > 0:
            self._audit_log.append(
                IngestionAuditEvent(
                    stage="dispatch_aligner",
                    stream="feeder_daily",
                    severity="WARN",
                    code="FEEDER_FANOUT_DETECTED",
                    detail=f"Observed {fanout_events} excess feeder-day slots during daily alignment.",
                    record_count=fanout_events,
                )
            )
        return staged, fanout_events


class ImbalancePolarityFilter:
    """Detects and neutralizes conflicting same-slot base polarity faults in hourly imbalance feeds.

    Valid negative imbalance values represent net regional export (generation exceeding schedule).
    However, when multiple uncollapsed base-revision ('R0') records survive into the same
    (district, hour_utc) slot, conflicting epoch signatures on negative readings trigger the
    legacy SCADA polarity protection clamp (setting affected negative slots to 0.0 MW).
    """

    def __init__(self, audit_log: List[IngestionAuditEvent]) -> None:
        self._audit_log = audit_log

    def apply(
        self, records: Sequence[RawHourlyImbalanceRecord]
    ) -> Tuple[List[RawHourlyImbalanceRecord], int]:
        slot_counts: Counter = Counter(
            (r.district, r.hour_utc.strftime("%Y-%m-%dT%H:%M")) for r in records
        )
        cleaned: List[RawHourlyImbalanceRecord] = []
        clamped = 0
        for rec in records:
            skey = (rec.district, rec.hour_utc.strftime("%Y-%m-%dT%H:%M"))
            if slot_counts[skey] > 1 and rec.revision_code == "R0" and rec.imbalance_mw < 0.0:
                clamped += 1
                cleaned.append(
                    dataclasses.replace(rec, imbalance_mw=0.0)
                )
            else:
                cleaned.append(rec)

        if clamped > 0:
            self._audit_log.append(
                IngestionAuditEvent(
                    stage="polarity_filter",
                    stream="hourly_imbalance",
                    severity="WARN",
                    code="POLARITY_CONFLICT_CLAMPED",
                    detail=f"Clamped {clamped} negative imbalance entries on multi-epoch R0 slots.",
                    record_count=clamped,
                )
            )
        return cleaned, clamped


# =============================================================================
# 6. STREAM READERS (CSV & JSON INGESTION ADAPTERS)
# =============================================================================

class SettlementStreamReader:
    """Reads raw operational CSV/JSON files and validates core column contracts."""

    def __init__(self, input_dir: pathlib.Path, audit_log: List[IngestionAuditEvent]) -> None:
        self._input_dir = input_dir
        self._audit_log = audit_log

    def _open_csv_rows(self, filename: str) -> Iterable[Dict[str, str]]:
        path = self._input_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required operational extract missing: {path}")
        with path.open("r", encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                yield row

    def read_zone_registry(self) -> Dict[str, Any]:
        path = self._input_dir / INPUT_FILE_CATALOG["zone_registry"]
        if not path.is_file():
            return {"districts": {d: {"active_meters": EXPECTED_METERS_PER_DISTRICT} for d in ACTIVE_DISTRICTS}}
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def read_feeder_daily(self) -> Tuple[List[RawFeederDailyRecord], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name="feeder_daily")
        out: List[RawFeederDailyRecord] = []
        for row in self._open_csv_rows(INPUT_FILE_CATALOG["feeder_daily"]):
            stats_m.raw_rows_read += 1
            status = (row.get("record_status") or "VALID").strip().upper()
            if status in EXCLUDED_RECORD_STATUSES:
                stats_m.excluded_status_rows += 1
                continue
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            obs_date = NordicDateAndTimestampParser.parse_date(row.get("obs_date", ""))
            load_raw = FieldNormalizer.parse_float(row.get("active_load_val"))
            loss_raw = FieldNormalizer.parse_float(row.get("technical_loss_val"))
            unit = (row.get("energy_unit") or "MWh").strip()
            feeder_id = (row.get("feeder_id") or "").strip()
            if not district or obs_date is None or load_raw is None or loss_raw is None or not feeder_id:
                stats_m.parse_error_rows += 1
                continue
            try:
                load_mwh = FieldNormalizer.to_mwh(load_raw, unit)
                loss_mwh = FieldNormalizer.to_mwh(loss_raw, unit)
            except ValueError:
                stats_m.parse_error_rows += 1
                continue
            rev = FieldNormalizer.canonical_revision(row.get("revision_code", "R0"))
            epoch = FieldNormalizer.parse_int(row.get("batch_epoch"), default=1)
            pull = (row.get("pull_timestamp") or "").strip()
            out.append(
                RawFeederDailyRecord(
                    district=district,
                    feeder_id=feeder_id,
                    obs_date=obs_date,
                    load_mwh=load_mwh,
                    loss_mwh=loss_mwh,
                    revision_code=rev,
                    batch_epoch=epoch,
                    record_status=status,
                    source_unit=unit,
                    pull_stamp=pull,
                )
            )
        return out, stats_m

    def read_maritime_dispatch(self, filename_key: str = "maritime_log") -> Tuple[List[RawMaritimeDispatchRecord], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name=filename_key)
        out: List[RawMaritimeDispatchRecord] = []
        seen: Dict[Tuple[str, dt.date], RawMaritimeDispatchRecord] = {}
        for row in self._open_csv_rows(INPUT_FILE_CATALOG[filename_key]):
            stats_m.raw_rows_read += 1
            status = (row.get("record_status") or "VALID").strip().upper()
            if status in EXCLUDED_RECORD_STATUSES:
                stats_m.excluded_status_rows += 1
                continue
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            obs_date = NordicDateAndTimestampParser.parse_date(row.get("dispatch_date", ""))
            tonnes = FieldNormalizer.parse_float(row.get("berth_tonnes"))
            if not district or obs_date is None or tonnes is None:
                stats_m.parse_error_rows += 1
                continue
            rev = FieldNormalizer.canonical_revision(row.get("revision_code", "R0"))
            epoch = FieldNormalizer.parse_int(row.get("batch_epoch"), default=1)
            tier = (row.get("contract_tier") or "STANDARD").strip().upper()
            rec = RawMaritimeDispatchRecord(
                district=district,
                obs_date=obs_date,
                berth_tonnes=tonnes,
                contract_tier=tier,
                revision_code=rev,
                batch_epoch=epoch,
                record_status=status,
            )
            key = (district, obs_date)
            prev = seen.get(key)
            if prev is None:
                seen[key] = rec
            else:
                stats_m.dedup_collapsed_rows += 1
                p_prev = (REVISION_PRECEDENCE.get(prev.revision_code, 0), prev.batch_epoch)
                p_new = (REVISION_PRECEDENCE.get(rec.revision_code, 0), rec.batch_epoch)
                if p_new >= p_prev:
                    seen[key] = rec
        out = [seen[k] for k in sorted(seen.keys())]
        return out, stats_m

    def read_meter_monthly(self) -> Tuple[List[RawMeterMonthlyRecord], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name="meter_monthly")
        out: List[RawMeterMonthlyRecord] = []
        for row in self._open_csv_rows(INPUT_FILE_CATALOG["meter_monthly"]):
            stats_m.raw_rows_read += 1
            status = (row.get("record_status") or "VALID").strip().upper()
            if status in EXCLUDED_RECORD_STATUSES:
                stats_m.excluded_status_rows += 1
                continue
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            meter_id = (row.get("meter_id") or "").strip()
            h_class = (row.get("harmonic_class") or "").strip().upper()
            ym = NordicDateAndTimestampParser.parse_year_month(row.get("billing_period", ""))
            billed = FieldNormalizer.parse_float(row.get("billed_energy_val"))
            subbus = FieldNormalizer.parse_float(row.get("subbus_alloc_val"))
            unit = (row.get("energy_unit") or "MWh").strip()
            if (
                not district
                or not meter_id
                or h_class not in VALID_HARMONIC_CLASSES
                or ym in (None, "NONE")
                or billed is None
                or subbus is None
            ):
                stats_m.parse_error_rows += 1
                continue
            try:
                billed_mwh = FieldNormalizer.to_mwh(billed, unit)
                subbus_mwh = FieldNormalizer.to_mwh(subbus, unit)
            except ValueError:
                stats_m.parse_error_rows += 1
                continue
            rev = FieldNormalizer.canonical_revision(row.get("revision_code", "R0"))
            epoch = FieldNormalizer.parse_int(row.get("batch_epoch"), default=1)
            out.append(
                RawMeterMonthlyRecord(
                    district=district,
                    meter_id=meter_id,
                    harmonic_class=h_class,
                    year_month=ym,
                    billed_mwh=billed_mwh,
                    subbus_alloc_mwh=subbus_mwh,
                    discrepancy_mwh=subbus_mwh - billed_mwh,
                    revision_code=rev,
                    batch_epoch=epoch,
                    record_status=status,
                    source_unit=unit,
                )
            )
        return out, stats_m

    def read_calibration_register(self) -> Tuple[List[CalibrationVisitRecord], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name="cal_register")
        out: List[CalibrationVisitRecord] = []
        for row in self._open_csv_rows(INPUT_FILE_CATALOG["cal_register"]):
            stats_m.raw_rows_read += 1
            status = (row.get("visit_status") or "COMPLETED").strip().upper()
            if status in EXCLUDED_RECORD_STATUSES or status == "CANCELLED":
                stats_m.excluded_status_rows += 1
                continue
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            meter_id = (row.get("meter_id") or "").strip()
            cal_date = NordicDateAndTimestampParser.parse_date(row.get("calibration_date", ""))
            as_left = FieldNormalizer.parse_float(row.get("as_left_error_pct"))
            if not district or not meter_id or cal_date is None or as_left is None:
                stats_m.parse_error_rows += 1
                continue
            out.append(
                CalibrationVisitRecord(
                    district=district,
                    meter_id=meter_id,
                    calibration_date=cal_date,
                    year_month=f"{cal_date.year:04d}-{cal_date.month:02d}",
                    as_left_error_pct=as_left,
                    technician_name=(row.get("technician_name") or "").strip(),
                    seal_code=(row.get("seal_code") or "").strip(),
                    visit_type=(row.get("visit_type") or "PERIODIC_CT_VT").strip(),
                )
            )
        out.sort(key=lambda r: (r.district, r.meter_id, r.calibration_date))
        return out, stats_m

    def read_calibration_schedule_2028(self) -> Tuple[List[MeterScheduleEntry], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name="cal_sched_2028")
        out: List[MeterScheduleEntry] = []
        for row in self._open_csv_rows(INPUT_FILE_CATALOG["cal_sched_2028"]):
            stats_m.raw_rows_read += 1
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            meter_id = (row.get("meter_id") or "").strip()
            h_class = (row.get("harmonic_class") or "").strip().upper()
            prior_dt = NordicDateAndTimestampParser.parse_date(row.get("last_pre2023_cal_date", ""))
            sched_ym = NordicDateAndTimestampParser.parse_year_month(row.get("scheduled_2028_ym", "NONE"))
            active_flag = (row.get("active_2028") or "Y").strip().upper() in ("Y", "YES", "TRUE", "1")
            if not district or not meter_id or h_class not in VALID_HARMONIC_CLASSES or prior_dt is None or sched_ym is None:
                stats_m.parse_error_rows += 1
                continue
            if not active_flag:
                stats_m.excluded_status_rows += 1
                continue
            out.append(
                MeterScheduleEntry(
                    district=district,
                    meter_id=meter_id,
                    harmonic_class=h_class,
                    prior_cal_date=prior_dt,
                    scheduled_2028_ym=sched_ym,
                    substation_bus=(row.get("substation_bus") or "").strip(),
                    active_2028=True,
                )
            )
        out.sort(key=lambda r: (r.district, r.meter_id))
        return out, stats_m

    def read_hourly_imbalance(self) -> Tuple[List[RawHourlyImbalanceRecord], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name="hourly_imbalance")
        out: List[RawHourlyImbalanceRecord] = []
        for row in self._open_csv_rows(INPUT_FILE_CATALOG["hourly_imbal"]):
            stats_m.raw_rows_read += 1
            status = (row.get("record_status") or "VALID").strip().upper()
            if status in EXCLUDED_RECORD_STATUSES:
                stats_m.excluded_status_rows += 1
                continue
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            ts = NordicDateAndTimestampParser.parse_timestamp(row.get("interval_start_utc", ""))
            val = FieldNormalizer.parse_float(row.get("net_imbalance_val"))
            unit = (row.get("power_unit") or "MW").strip()
            if not district or ts is None or val is None:
                stats_m.parse_error_rows += 1
                continue
            try:
                mw = FieldNormalizer.to_mw(val, unit)
            except ValueError:
                stats_m.parse_error_rows += 1
                continue
            rev = FieldNormalizer.canonical_revision(row.get("revision_code", "R0"))
            epoch = FieldNormalizer.parse_int(row.get("batch_epoch"), default=1)
            out.append(
                RawHourlyImbalanceRecord(
                    district=district,
                    hour_utc=ts,
                    imbalance_mw=mw,
                    revision_code=rev,
                    batch_epoch=epoch,
                    record_status=status,
                    source_unit=unit,
                )
            )
        return out, stats_m

    def read_pq_5min(self) -> Tuple[List[PQFiveMinRecord], StageSummaryMetrics]:
        stats_m = StageSummaryMetrics(stream_name="pq_5min")
        out: List[PQFiveMinRecord] = []
        for row in self._open_csv_rows(INPUT_FILE_CATALOG["pq_5min"]):
            stats_m.raw_rows_read += 1
            status = (row.get("scada_status") or "OK").strip().upper()
            if status in EXCLUDED_RECORD_STATUSES or status == "SENSOR_FAULT":
                stats_m.excluded_status_rows += 1
                continue
            district = FieldNormalizer.canonical_district(row.get("district", ""))
            cid = (row.get("campaign_id") or "").strip()
            ts = NordicDateAndTimestampParser.parse_timestamp(row.get("sample_ts_utc", ""))
            mw_raw = FieldNormalizer.parse_float(row.get("feeder_active_mw"))
            kv_raw = FieldNormalizer.parse_float(row.get("bus_voltage_kv"))
            slot_idx = FieldNormalizer.parse_int(row.get("slot_idx_in_day"), default=-1)
            if not district or not cid or ts is None or mw_raw is None or kv_raw is None or slot_idx < 0:
                stats_m.parse_error_rows += 1
                continue
            out.append(
                PQFiveMinRecord(
                    district=district,
                    campaign_id=cid,
                    sample_ts=ts,
                    slot_idx_in_day=slot_idx,
                    feeder_active_mw=mw_raw,
                    bus_voltage_kv=kv_raw,
                )
            )
        out.sort(key=lambda r: (r.district, r.campaign_id, r.slot_idx_in_day))
        return out, stats_m


# =============================================================================
# 7. OPERATIONAL STAGING DIAGNOSTICS & HEALTH SUMMARIES (NON-DECISIONAL)
# =============================================================================

class OperationalHealthSummarizer:
    """Computes operational ingestion summaries and historical descriptive staging checks.

    Produces routine operational telemetry diagnostics (row counts, date spans,
    completeness ratios, historical yearly totals, and calibration inspection counts).
    Does not project forward settlement exposures or evaluate statutory reserve ceilings.
    """

    @staticmethod
    def summarize_feeder_history(rows: Sequence[StagedDistrictDailyRecord]) -> Dict[str, Any]:
        by_dist_yr: Dict[Tuple[str, int], List[StagedDistrictDailyRecord]] = defaultdict(list)
        for r in rows:
            by_dist_yr[(r.district, r.obs_date.year)].append(r)
        summary: Dict[str, Any] = {}
        for d in ACTIVE_DISTRICTS:
            yr_map: Dict[str, Any] = {}
            for yr in sorted({k[1] for k in by_dist_yr if k[0] == d}):
                subset = by_dist_yr[(d, yr)]
                yr_map[str(yr)] = {
                    "days": len(subset),
                    "total_load_mwh": round(sum(x.total_load_mwh for x in subset), 2),
                    "total_loss_mwh": round(sum(x.total_loss_mwh for x in subset), 2),
                    "total_maritime_tonnes": round(sum(x.maritime_tonnes for x in subset), 2),
                }
            summary[d] = yr_map
        return summary

    @staticmethod
    def summarize_meter_history(
        rows: Sequence[RawMeterMonthlyRecord],
        visits: Sequence[CalibrationVisitRecord],
    ) -> Dict[str, Any]:
        by_dist: Dict[str, List[RawMeterMonthlyRecord]] = defaultdict(list)
        for r in rows:
            by_dist[r.district].append(r)
        visits_by_dist: Counter = Counter(v.district for v in visits)
        out: Dict[str, Any] = {}
        for d in ACTIVE_DISTRICTS:
            sub = by_dist.get(d, [])
            distinct_ym = sorted({r.year_month for r in sub})
            distinct_meters = len({r.meter_id for r in sub})
            out[d] = {
                "staged_meter_months": len(sub),
                "distinct_months": len(distinct_ym),
                "distinct_meters": distinct_meters,
                "calibration_visits_logged": visits_by_dist.get(d, 0),
                "total_billed_mwh": round(sum(r.billed_mwh for r in sub), 2),
                "total_net_discrepancy_mwh": round(sum(r.discrepancy_mwh for r in sub), 2),
            }
        return out

    @staticmethod
    def summarize_imbalance_history(
        hourly_rows: Sequence[RawHourlyImbalanceRecord],
        pq_rows: Sequence[PQFiveMinRecord],
    ) -> Dict[str, Any]:
        by_dist_h: Dict[str, List[float]] = defaultdict(list)
        for r in hourly_rows:
            by_dist_h[r.district].append(r.imbalance_mw)
        by_dist_pq: Dict[str, Set[str]] = defaultdict(set)
        pq_counts: Counter = Counter()
        for r in pq_rows:
            by_dist_pq[r.district].add(r.campaign_id)
            pq_counts[r.district] += 1
        out: Dict[str, Any] = {}
        for d in ACTIVE_DISTRICTS:
            vals = by_dist_h.get(d, [])
            neg_count = sum(1 for v in vals if v < 0.0)
            out[d] = {
                "staged_hours": len(vals),
                "negative_export_hours": neg_count,
                "hourly_mean_mw": round(statistics.fmean(vals), 4) if vals else 0.0,
                "hourly_sd_mw": round(statistics.stdev(vals), 4) if len(vals) > 1 else 0.0,
                "pq_campaigns": len(by_dist_pq.get(d, set())),
                "pq_5min_samples": pq_counts.get(d, 0),
            }
        return out


# =============================================================================
# 8. STAGING FILE WRITER & CHECKSUM ENGINE
# =============================================================================

class OperationalStagingExporter:
    """Writes normalized staging CSV extracts and an operational staging health JSON."""

    def __init__(self, output_dir: pathlib.Path) -> None:
        self._output_dir = output_dir
        self._output_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _file_sha256(path: pathlib.Path) -> str:
        h = hashlib.sha256()
        with path.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 16), b""):
                h.update(chunk)
        return h.hexdigest()

    def write_district_daily(self, rows: Sequence[StagedDistrictDailyRecord]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_district_daily_telemetry.csv"
        cols = [
            "district", "obs_date", "iso_year", "iso_week", "weekday_idx",
            "feeder_count", "total_load_mwh", "total_loss_mwh", "maritime_tonnes", "loss_pct",
        ]
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                w.writerow([
                    r.district, r.obs_date.isoformat(), r.iso_year, r.iso_week, r.weekday_idx,
                    r.feeder_count, f"{r.total_load_mwh:.4f}", f"{r.total_loss_mwh:.4f}",
                    f"{r.maritime_tonnes:.4f}", f"{r.loss_pct:.4f}",
                ])
        return path, self._file_sha256(path)

    def write_maritime_2028(self, rows: Sequence[RawMaritimeDispatchRecord]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_maritime_contracts_2028.csv"
        cols = ["district", "dispatch_date", "iso_year", "iso_week", "weekday_idx", "berth_tonnes", "contract_tier"]
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                iy, iw, _ = r.obs_date.isocalendar()
                w.writerow([
                    r.district, r.obs_date.isoformat(), iy, iw, r.obs_date.weekday(),
                    f"{r.berth_tonnes:.4f}", r.contract_tier,
                ])
        return path, self._file_sha256(path)

    def write_meter_monthly(self, rows: Sequence[RawMeterMonthlyRecord]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_meter_monthly_reconciliation.csv"
        cols = [
            "district", "meter_id", "harmonic_class", "year_month",
            "billed_mwh", "subbus_alloc_mwh", "discrepancy_mwh", "revision_code",
        ]
        ordered = sorted(rows, key=lambda r: (r.district, r.meter_id, r.year_month, r.batch_epoch))
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in ordered:
                w.writerow([
                    r.district, r.meter_id, r.harmonic_class, r.year_month,
                    f"{r.billed_mwh:.5f}", f"{r.subbus_alloc_mwh:.5f}",
                    f"{r.discrepancy_mwh:.5f}", r.revision_code,
                ])
        return path, self._file_sha256(path)

    def write_calibration_visits(self, rows: Sequence[CalibrationVisitRecord]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_calibration_visits.csv"
        cols = [
            "district", "meter_id", "calibration_date", "year_month",
            "as_left_error_pct", "technician_name", "seal_code", "visit_type",
        ]
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                w.writerow([
                    r.district, r.meter_id, r.calibration_date.isoformat(), r.year_month,
                    f"{r.as_left_error_pct:.4f}", r.technician_name, r.seal_code, r.visit_type,
                ])
        return path, self._file_sha256(path)

    def write_calibration_schedule_2028(self, rows: Sequence[MeterScheduleEntry]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_calibration_schedule_2028.csv"
        cols = [
            "district", "meter_id", "harmonic_class", "prior_cal_date",
            "scheduled_2028_ym", "substation_bus",
        ]
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                w.writerow([
                    r.district, r.meter_id, r.harmonic_class,
                    r.prior_cal_date.isoformat(), r.scheduled_2028_ym, r.substation_bus,
                ])
        return path, self._file_sha256(path)

    def write_hourly_imbalance(self, rows: Sequence[RawHourlyImbalanceRecord]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_hourly_imbalance.csv"
        cols = ["district", "hour_utc", "imbalance_mw", "revision_code"]
        ordered = sorted(rows, key=lambda r: (r.district, r.hour_utc, r.batch_epoch))
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in ordered:
                w.writerow([
                    r.district, r.hour_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    f"{r.imbalance_mw:.5f}", r.revision_code,
                ])
        return path, self._file_sha256(path)

    def write_pq_5min(self, rows: Sequence[PQFiveMinRecord]) -> Tuple[pathlib.Path, str]:
        path = self._output_dir / "staged_pq_5min_samples.csv"
        cols = ["district", "campaign_id", "sample_ts_utc", "slot_idx_in_day", "feeder_active_mw", "bus_voltage_kv"]
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                w.writerow([
                    r.district, r.campaign_id, r.sample_ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    r.slot_idx_in_day, f"{r.feeder_active_mw:.4f}", f"{r.bus_voltage_kv:.3f}",
                ])
        return path, self._file_sha256(path)

    def write_health_report(self, payload: Dict[str, Any]) -> pathlib.Path:
        path = self._output_dir / "staging_pipeline_health.json"
        with path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, sort_keys=True)
            fh.write("\\n")
        return path


# =============================================================================
# 9. END-TO-END ORCHESTRATOR & CLI ENTRYPOINT
# =============================================================================

class NordfjordStagingOrchestrator:
    """Executes all Elhub telemetry staging stages in order and emits audit telemetry."""

    def __init__(self, input_dir: pathlib.Path, output_dir: pathlib.Path, logger: logging.Logger) -> None:
        self._input_dir = input_dir
        self._output_dir = output_dir
        self._logger = logger
        self._audit_log: List[IngestionAuditEvent] = []

    def run(self) -> Dict[str, Any]:
        self._logger.info(
            "Starting %s Elhub Staging ETL v%s (input=%s, output=%s)",
            OPERATOR_NAME, PIPELINE_VERSION, self._input_dir, self._output_dir,
        )

        reader = SettlementStreamReader(self._input_dir, self._audit_log)
        dedup = SettlementWatermarkDeduplicator(self._audit_log)
        exporter = OperationalStagingExporter(self._output_dir)

        # Stage 0: Zone registry & active meter rosters
        zone_reg = reader.read_zone_registry()
        roster_counts = {
            d: int(zone_reg.get("districts", {}).get(d, {}).get("active_meters", EXPECTED_METERS_PER_DISTRICT))
            for d in ACTIVE_DISTRICTS
        }

        # Stage 1: Feeder daily telemetry & maritime dispatch conformation
        raw_feeders, m_feeder = reader.read_feeder_daily()
        dedup_feeders, n_col_f = dedup.deduplicate_feeder_daily(raw_feeders)
        m_feeder.dedup_collapsed_rows = n_col_f

        raw_maritime, m_maritime = reader.read_maritime_dispatch("maritime_log")
        maritime_2028, m_mar28 = reader.read_maritime_dispatch("maritime_2028")

        aligner = FeederDispatchAligner(self._audit_log)
        staged_daily, n_fanout = aligner.align_district_daily(dedup_feeders, raw_maritime)
        m_feeder.staged_rows_written = len(staged_daily)
        _, m_feeder.checksum_sha256 = exporter.write_district_daily(staged_daily)
        m_mar28.staged_rows_written = len(maritime_2028)
        _, m_mar28.checksum_sha256 = exporter.write_maritime_2028(maritime_2028)

        # Stage 2: Monthly C&I meter reconciliation & CT calibration logs
        raw_meters, m_meter = reader.read_meter_monthly()
        dedup_meters, n_col_m = dedup.deduplicate_meter_monthly(raw_meters)
        m_meter.dedup_collapsed_rows = n_col_m

        card_gate = MonthlyCardinalityGate(roster_counts, self._audit_log)
        gated_meters, n_quar = card_gate.apply(dedup_meters)
        m_meter.quarantined_rows = n_quar
        m_meter.staged_rows_written = len(gated_meters)
        _, m_meter.checksum_sha256 = exporter.write_meter_monthly(gated_meters)

        cal_visits, m_cal = reader.read_calibration_register()
        m_cal.staged_rows_written = len(cal_visits)
        _, m_cal.checksum_sha256 = exporter.write_calibration_visits(cal_visits)

        cal_sched, m_sched = reader.read_calibration_schedule_2028()
        m_sched.staged_rows_written = len(cal_sched)
        _, m_sched.checksum_sha256 = exporter.write_calibration_schedule_2028(cal_sched)

        # Stage 3: Hourly imbalance ledger & 5-minute substation PQ captures
        raw_imbal, m_imbal = reader.read_hourly_imbalance()
        dedup_imbal, n_col_h = dedup.deduplicate_hourly_imbalance(raw_imbal)
        m_imbal.dedup_collapsed_rows = n_col_h

        pol_filter = ImbalancePolarityFilter(self._audit_log)
        staged_imbal, n_clamped = pol_filter.apply(dedup_imbal)
        m_imbal.polarity_clamped_rows = n_clamped
        m_imbal.staged_rows_written = len(staged_imbal)
        _, m_imbal.checksum_sha256 = exporter.write_hourly_imbalance(staged_imbal)

        pq_rows, m_pq = reader.read_pq_5min()
        m_pq.staged_rows_written = len(pq_rows)
        _, m_pq.checksum_sha256 = exporter.write_pq_5min(pq_rows)

        # Stage 4: Operational descriptive staging report (historical checks only)
        health = {
            "operator": OPERATOR_NAME,
            "operator_eic": OPERATOR_EIC,
            "pipeline_version": PIPELINE_VERSION,
            "timezone": DEFAULT_TIMEZONE_LABEL,
            "streams": {
                m.stream_name: dataclasses.asdict(m)
                for m in (m_feeder, m_maritime, m_mar28, m_meter, m_cal, m_sched, m_imbal, m_pq)
            },
            "alignment_fanout_slots": n_fanout,
            "historical_feeder_summary": OperationalHealthSummarizer.summarize_feeder_history(staged_daily),
            "historical_meter_summary": OperationalHealthSummarizer.summarize_meter_history(gated_meters, cal_visits),
            "historical_imbalance_summary": OperationalHealthSummarizer.summarize_imbalance_history(staged_imbal, pq_rows),
            "audit_events_count": len(self._audit_log),
            "audit_event_codes": dict(Counter(ev.code for ev in self._audit_log)),
        }
        exporter.write_health_report(health)
        self._logger.info(
            "Staging ETL completed: feeder_days=%d, meter_months=%d, hourly_imbal=%d, pq_5min=%d, warnings=%d",
            len(staged_daily),
            len(gated_meters),
            len(staged_imbal),
            len(pq_rows),
            sum(1 for ev in self._audit_log if ev.severity == "WARN"),
        )
        return health


# =============================================================================
# 10. DATA QUALITY INVARIANT VERIFIERS & EXTENDED TELEMETRY UTILITIES
# =============================================================================

class SettlementQualityVerifier:
    """Optional post-staging operational invariant checks invoked via --verify-staging."""

    @staticmethod
    def check_calendar_completeness(staged_daily_path: pathlib.Path) -> Dict[str, Any]:
        """Verify continuous daily calendar coverage per district across 2021-2026."""
        dates_by_dist: Dict[str, Set[dt.date]] = defaultdict(set)
        feeder_counts: Dict[str, Counter] = defaultdict(Counter)
        with staged_daily_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                d = row["district"]
                obs = dt.date.fromisoformat(row["obs_date"])
                dates_by_dist[d].add(obs)
                feeder_counts[d][int(row["feeder_count"])] += 1

        report: Dict[str, Any] = {}
        start_d, end_d = dt.date(2021, 1, 1), dt.date(2026, 12, 31)
        expected_days = (end_d - start_d).days + 1
        for d in ACTIVE_DISTRICTS:
            got = dates_by_dist.get(d, set())
            missing = expected_days - len(got)
            report[d] = {
                "observed_days": len(got),
                "expected_days": expected_days,
                "missing_days": missing,
                "feeder_count_histogram": dict(feeder_counts[d]),
            }
        return report

    @staticmethod
    def check_meter_panel_balance(staged_meter_path: pathlib.Path) -> Dict[str, Any]:
        """Check meter-month panel completeness and sub-bus discrepancy symmetry."""
        per_dist: Dict[str, List[Tuple[str, str, float, float]]] = defaultdict(list)
        with staged_meter_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                per_dist[row["district"]].append((
                    row["meter_id"],
                    row["year_month"],
                    float(row["billed_mwh"]),
                    float(row["discrepancy_mwh"]),
                ))
        report: Dict[str, Any] = {}
        for d in ACTIVE_DISTRICTS:
            rows = per_dist.get(d, [])
            meters = {r[0] for r in rows}
            months = {r[1] for r in rows}
            report[d] = {
                "row_count": len(rows),
                "meter_count": len(meters),
                "month_count": len(months),
                "expected_balanced_rows": len(meters) * 48,
                "mean_billed_mwh": round(statistics.fmean(r[2] for r in rows), 3) if rows else 0.0,
            }
        return report

    @staticmethod
    def check_hourly_imbalance_continuity(staged_imbal_path: pathlib.Path) -> Dict[str, Any]:
        """Inspect hourly timestamp span, slot uniqueness, and directional flow symmetry."""
        per_dist: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
        with staged_imbal_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                per_dist[row["district"]].append((row["hour_utc"], float(row["imbalance_mw"])))
        report: Dict[str, Any] = {}
        for d in ACTIVE_DISTRICTS:
            rows = per_dist.get(d, [])
            unique_ts = len({r[0] for r in rows})
            vals = [r[1] for r in rows]
            neg_share = (sum(1 for v in vals if v < 0.0) / len(vals)) if vals else 0.0
            zero_share = (sum(1 for v in vals if abs(v) < 1e-12) / len(vals)) if vals else 0.0
            report[d] = {
                "row_count": len(rows),
                "unique_hours": unique_ts,
                "duplicate_hour_slots": len(rows) - unique_ts,
                "negative_share": round(neg_share, 4),
                "exact_zero_share": round(zero_share, 4),
            }
        return report

    @staticmethod
    def check_pq_campaign_integrity(staged_pq_path: pathlib.Path) -> Dict[str, Any]:
        """Confirm every 24-hour PQ campaign contains complete 5-minute slot grids."""
        camp_slots: Dict[Tuple[str, str], Set[int]] = defaultdict(set)
        with staged_pq_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                camp_slots[(row["district"], row["campaign_id"])].add(int(row["slot_idx_in_day"]))
        report: Dict[str, Any] = {}
        for d in ACTIVE_DISTRICTS:
            camps = [slots for (dist, _), slots in camp_slots.items() if dist == d]
            complete = sum(1 for s in camps if len(s) == FIVE_MIN_STEPS_PER_DAY)
            report[d] = {
                "campaigns_total": len(camps),
                "campaigns_complete_288": complete,
                "incomplete_campaigns": len(camps) - complete,
            }
        return report

    @classmethod
    def run_all_verifications(cls, output_dir: pathlib.Path) -> Dict[str, Any]:
        return {
            "calendar_completeness": cls.check_calendar_completeness(
                output_dir / "staged_district_daily_telemetry.csv"
            ),
            "meter_panel_balance": cls.check_meter_panel_balance(
                output_dir / "staged_meter_monthly_reconciliation.csv"
            ),
            "hourly_imbalance_continuity": cls.check_hourly_imbalance_continuity(
                output_dir / "staged_hourly_imbalance.csv"
            ),
            "pq_campaign_integrity": cls.check_pq_campaign_integrity(
                output_dir / "staged_pq_5min_samples.csv"
            ),
        }


class TelemetryRollupUtility:
    """Helper aggregations used by Nordfjord SCADA operational dashboards."""

    @staticmethod
    def monthly_feeder_totals(staged_daily_path: pathlib.Path) -> Dict[Tuple[str, str], Tuple[float, float]]:
        acc_load: Dict[Tuple[str, str], float] = defaultdict(float)
        acc_loss: Dict[Tuple[str, str], float] = defaultdict(float)
        with staged_daily_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                ym = row["obs_date"][:7]
                key = (row["district"], ym)
                acc_load[key] += float(row["total_load_mwh"])
                acc_loss[key] += float(row["total_loss_mwh"])
        return {k: (round(acc_load[k], 3), round(acc_loss[k], 3)) for k in sorted(acc_load)}

    @staticmethod
    def annual_meter_class_totals(staged_meter_path: pathlib.Path) -> Dict[Tuple[str, str, str], float]:
        """Sum billed energy by (district, year, harmonic_class) for tariff reporting."""
        totals: Dict[Tuple[str, str, str], float] = defaultdict(float)
        with staged_meter_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                key = (row["district"], row["year_month"][:4], row["harmonic_class"])
                totals[key] += float(row["billed_mwh"])
        return {k: round(v, 3) for k, v in sorted(totals.items())}

    @staticmethod
    def pq_campaign_active_ranges(staged_pq_path: pathlib.Path) -> Dict[str, Dict[str, float]]:
        """Summarize campaign-level active-power ranges per district for PQ monitoring logs."""
        by_dist: Dict[str, List[float]] = defaultdict(list)
        with staged_pq_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                by_dist[row["district"]].append(float(row["feeder_active_mw"]))
        out: Dict[str, Dict[str, float]] = {}
        for d in ACTIVE_DISTRICTS:
            vals = by_dist.get(d, [])
            if not vals:
                out[d] = {"min_mw": 0.0, "max_mw": 0.0, "mean_mw": 0.0, "sd_mw": 0.0}
            else:
                out[d] = {
                    "min_mw": round(min(vals), 3),
                    "max_mw": round(max(vals), 3),
                    "mean_mw": round(statistics.fmean(vals), 3),
                    "sd_mw": round(statistics.stdev(vals), 3) if len(vals) > 1 else 0.0,
                }
        return out


class SubstationVoltageAuditor:
    """Audits staged 5-minute PQ bus voltage readings against EN 50160 nominal bounds."""

    NOMINAL_KV: Dict[str, Tuple[float, float]] = {
        "Aurland": (21.2, 23.1),
        "Gloppen": (21.1, 23.0),
        "Norddal": (21.3, 23.2),
        "Stryn": (21.2, 23.1),
        "Sunnylven": (21.0, 23.2),
        "Volda": (21.2, 23.0),
    }

    @classmethod
    def evaluate(cls, staged_pq_path: pathlib.Path) -> Dict[str, Dict[str, Any]]:
        vals_by_dist: Dict[str, List[float]] = defaultdict(list)
        with staged_pq_path.open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                vals_by_dist[row["district"]].append(float(row["bus_voltage_kv"]))
        results: Dict[str, Dict[str, Any]] = {}
        for d in ACTIVE_DISTRICTS:
            lo, hi = cls.NOMINAL_KV[d]
            vals = vals_by_dist.get(d, [])
            if not vals:
                results[d] = {"samples": 0, "low_events": 0, "high_events": 0, "mean_kv": 0.0}
                continue
            results[d] = {
                "samples": len(vals),
                "low_events": sum(1 for v in vals if v < lo),
                "high_events": sum(1 for v in vals if v > hi),
                "min_kv": round(min(vals), 3),
                "max_kv": round(max(vals), 3),
                "mean_kv": round(statistics.fmean(vals), 3),
            }
        return results


class ElhubExportChecksumRegistry:
    """Computes repeatable SHA-256 checksums across a staging folder for SFTP handoff."""

    @staticmethod
    def digest_directory(folder: pathlib.Path) -> Dict[str, str]:
        digests: Dict[str, str] = {}
        for p in sorted(folder.iterdir()):
            if p.is_file() and p.suffix.lower() in (".csv", ".json"):
                h = hashlib.sha256()
                with p.open("rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 16), b""):
                        h.update(chunk)
                digests[p.name] = h.hexdigest()
        return digests


def configure_logging(verbose: bool = False) -> logging.Logger:
    logger = logging.getLogger("nordfjord.elhub.etl")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    return logger


def build_arg_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description=f"{OPERATOR_NAME} Elhub Operational Telemetry Staging ETL (v{PIPELINE_VERSION})"
    )
    ap.add_argument(
        "--input-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory holding raw Elhub operational CSV and JSON exports.",
    )
    ap.add_argument(
        "--output-dir",
        type=pathlib.Path,
        default=pathlib.Path("staging_out"),
        help="Directory where conformed operational staging tables will be written.",
    )
    ap.add_argument(
        "--verify-staging",
        action="store_true",
        help="Run post-export operational staging completeness checks and print JSON summary.",
    )
    ap.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress operational progress logs on stderr.",
    )
    ap.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed debug logging.",
    )
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    logger = configure_logging(verbose=args.verbose)
    if args.quiet:
        logger.setLevel(logging.ERROR)

    orchestrator = NordfjordStagingOrchestrator(
        input_dir=args.input_dir.resolve(),
        output_dir=args.output_dir.resolve(),
        logger=logger,
    )
    health = orchestrator.run()
    if args.verify_staging:
        verif = SettlementQualityVerifier.run_all_verifications(args.output_dir.resolve())
        health["verification"] = verif
        print(json.dumps(verif, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def write_staging_etl(target_dir: str) -> str:
    """Write nordfjord_elhub_staging_etl.py (~1,600 lines) into target_dir."""
    full_src = PIPELINE_SOURCE
    out_path = os.path.join(target_dir, "nordfjord_elhub_staging_etl.py")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(full_src)
    n_lines = len(full_src.splitlines())
    assert n_lines >= 950, f"Expected ~1000+ lines, got {n_lines}"
    return out_path

