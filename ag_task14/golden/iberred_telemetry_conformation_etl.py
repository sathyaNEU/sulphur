#!/usr/bin/env python3
"""
IberRed Grid Storage and Balancing S.A. -- Telemetry Conformation & Staging ETL
Release: 2.4.0 (Meseta Norte Balancing Hub, Spain / MIBEL / REE)
Maintainer: Magdalena Jover (Telemetry Architecture Lead)
Operating Basis: Schedule IR-BAL-2028, Section 1.2 Conformation Standards

Purpose
-------
Ingests raw archived operational feeds for IberRed's Meseta Norte balancing portfolio
and emits conformed UTC/MW/EUR/kW staging tables alongside legacy v2.4 staging views:

  1. Asynchronous wind-farm SCADA packets (JSONL)    -> conformed_wind_scada_events.csv
  2. MIBEL imbalance price ticks (CSV)               -> conformed_mibel_price_ticks.csv
  3. REE 10-minute Area Control Error archive (CSV)  -> conformed_ree_ace_10min.csv
  4. GDPR-anonymized DSO substation DR ledger (CSV)  -> conformed_dso_dr_events.csv
  5. OEM VPP battery fleet registry (nested JSON)    -> conformed_vpp_oem_registry.csv
  6. Legacy v2.4 staging summaries                   -> legacy_30s_aligned_wind_price.csv,
                                                        legacy_ace_static_flagged.csv,
                                                        legacy_greedy_dso_oem_links.csv
  7. Reconciliation & DQ manifest                    -> conformation_manifest.json

Usage
-----
    python3 iberred_telemetry_conformation_etl.py --input <archive_dir_or_zip> --out <staging_dir>
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import re
import shutil
import sqlite3
import statistics
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from zoneinfo import ZoneInfo


# =============================================================================
# PIPELINE CONSTANTS & SCHEMA DEFINITIONS
# =============================================================================

PIPELINE_VERSION = "3.0.0"
HUB_CODE = "ES_MESETA_NORTE"
EXPECTED_WATERMARK_SEAL = "SEAL-IBERRED-MESETA-2028-03-10"
MADRID_TZ = ZoneInfo("Europe/Madrid")
UTC_TZ = dt.timezone.utc

QUARANTINE_STATUSES = frozenset({
    "DIAGNOSTIC_TEST",
    "SIM_LOOPBACK",
    "RETRACTED",
    "RETIRED",
    "BENCH_CALIB",
    "SUPERSEDED_VOID",
})

ACTIVE_STATUSES = frozenset({
    "VALID",
    "ACTIVE",
    "FINAL",
    "SETTLED",
    "AMENDED",
    "CONFIRMED",
})

PARENT_ENVELOPE_LEVELS = frozenset({
    "PORTFOLIO_ROLLUP",
    "SUBSTATION_SUMMARY",
    "FEEDER_AGGREGATE",
    "FLEET_HEADER",
})

LEAF_NODE_LEVELS = frozenset({
    "DER_UNIT_LEAF",
    "UNIT_INVERTER",
    "BATTERY_ASSET",
})

REQUIRED_INPUT_FILES = (
    "wind_scada_async_events_2027.jsonl",
    "mibel_imbalance_price_ticks_2027.csv",
    "ree_ace_10min_telemetry_2027.csv",
    "dso_substation_dr_events_2027.csv",
    "vpp_oem_battery_registry_2027.json",
    "substation_asset_historian_2027.sqlite",
    "iberia_fx_settlement_calendar_2027.csv",
)

BATCH_REV_RE = re.compile(r"^EXP-(\d{4})Q([1-4])-R(\d+)$")
SPANISH_DATE_RE = re.compile(
    r"^(\d{2})/(\d{2})/(\d{4})[ T](\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?(?:\s*(CET|CEST|UTC|Z))?$"
)


# =============================================================================
# RUNTIME CONTEXT & AUDIT DATA STRUCTURES
# =============================================================================

@dataclass
class StreamMetrics:
    """Reconciliation counters for a single raw operational feed."""
    stream_name: str
    source_file: str
    raw_records: int = 0
    parent_rollups_pruned: int = 0
    quarantined_status: int = 0
    malformed_dropped: int = 0
    superseded_duplicates: int = 0
    unit_conversions: int = 0
    dst_fold_alignments: int = 0
    spanish_date_parses: int = 0
    iso_date_parses: int = 0
    conformed_records: int = 0
    output_file: str = ""
    output_sha256: str = ""
    min_utc: str = ""
    max_utc: str = ""
    control_sum: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "stream_name": self.stream_name,
            "source_file": self.source_file,
            "raw_records": self.raw_records,
            "parent_rollups_pruned": self.parent_rollups_pruned,
            "quarantined_status": self.quarantined_status,
            "malformed_dropped": self.malformed_dropped,
            "superseded_duplicates": self.superseded_duplicates,
            "unit_conversions": self.unit_conversions,
            "dst_fold_alignments": self.dst_fold_alignments,
            "spanish_date_parses": self.spanish_date_parses,
            "iso_date_parses": self.iso_date_parses,
            "conformed_records": self.conformed_records,
            "output_file": self.output_file,
            "output_sha256": self.output_sha256,
            "min_utc": self.min_utc,
            "max_utc": self.max_utc,
            "control_sum": round(self.control_sum, 6),
        }


@dataclass
class CheckResult:
    """Result of one automated pipeline integrity validation rule."""
    check_id: str
    title: str
    passed: bool
    observed: str
    expected: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "check_id": self.check_id,
            "title": self.title,
            "status": "PASS" if self.passed else "FAIL",
            "observed": self.observed,
            "expected": self.expected,
        }


@dataclass
class ConformationContext:
    """Shared execution state across all conformation stages."""
    input_dir: Path
    output_dir: Path
    watermark_seal_id: str = ""
    watermark_sealed: bool = False
    revision_dedup_armed: bool = False
    tombstone_filter_armed: bool = False
    unit_scaling_armed: bool = False
    hierarchy_fold_armed: bool = False
    calendar_dates: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    valid_sessions: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    valid_substations: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    metrics: Dict[str, StreamMetrics] = field(default_factory=dict)
    checks: List[CheckResult] = field(default_factory=list)
    legacy_summaries: Dict[str, Any] = field(default_factory=dict)


# =============================================================================
# UTILITY HELPERS (HASHING, BATCH RANKING, CLOCK ALIGNMENT, UNIT SCALING)
# =============================================================================

def sha256_file(path: Path) -> str:
    """Compute canonical SHA-256 hex digest of an output CSV file."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


class ExportBatchRanker:
    """
    Ordered revision comparator for Iberian telemetry export batches.
    Batch identifiers follow `EXP-YYYYQ#-R#` (e.g., `EXP-2027Q4-R3`). Higher
    calendar quarter and higher revision number supersede earlier extracts.
    """

    @staticmethod
    def parse_rank(batch_id: str, seq_num: Any = 0) -> Tuple[int, int, int, int]:
        text = str(batch_id or "").strip()
        m = BATCH_REV_RE.match(text)
        try:
            seq = int(seq_num)
        except (TypeError, ValueError):
            seq = 0
        if m:
            return (int(m.group(1)), int(m.group(2)), int(m.group(3)), seq)
        return (0, 0, 0, seq)

    @classmethod
    def is_newer(
        cls,
        cand_batch: str,
        cand_seq: Any,
        cur_batch: str,
        cur_seq: Any,
    ) -> bool:
        return cls.parse_rank(cand_batch, cand_seq) > cls.parse_rank(cur_batch, cur_seq)


class MadridClockNormalizer:
    """
    Converts mixed ISO-8601 UTC, ISO-8601 Europe/Madrid offset, and legacy
    Spanish DD/MM/YYYY local clock strings into canonical UTC epoch seconds
    and RFC-3339 timestamps, resolving October CEST->CET autumn clock folds.
    """

    @staticmethod
    def _parse_frac_seconds(frac: Optional[str]) -> int:
        if not frac:
            return 0
        padded = (frac + "000000")[:6]
        return int(padded)

    def parse_to_utc(
        self,
        raw_ts: str,
        fold_hint: Any = 0,
        metrics: Optional[StreamMetrics] = None,
        fold_armed: bool = True,
    ) -> Tuple[dt.datetime, float]:
        text = str(raw_ts or "").strip()
        if not text:
            raise ValueError("empty timestamp")

        try:
            fold_val = int(fold_hint) if fold_hint not in (None, "", "None") else 0
        except (TypeError, ValueError):
            fold_val = 0
        fold_val = 1 if fold_val == 1 else 0

        # Check Spanish DD/MM/YYYY HH:MM:SS format first
        m_es = SPANISH_DATE_RE.match(text)
        if m_es:
            if metrics is not None:
                metrics.spanish_date_parses += 1
            day, mon, yr = int(m_es.group(1)), int(m_es.group(2)), int(m_es.group(3))
            hr, mn, sc = int(m_es.group(4)), int(m_es.group(5)), int(m_es.group(6))
            us = self._parse_frac_seconds(m_es.group(7))
            tz_tag = (m_es.group(8) or "").upper()
            if tz_tag in ("UTC", "Z"):
                d_utc = dt.datetime(yr, mon, day, hr, mn, sc, us, tzinfo=UTC_TZ)
                return d_utc, d_utc.timestamp()
            eff_fold = fold_val if fold_armed else 0
            if tz_tag == "CEST":
                eff_fold = 0
            local_dt = dt.datetime(yr, mon, day, hr, mn, sc, us, tzinfo=MADRID_TZ, fold=eff_fold)
            if eff_fold == 1 and fold_val == 1 and metrics is not None:
                metrics.dst_fold_alignments += 1
            d_utc = local_dt.astimezone(UTC_TZ)
            return d_utc, d_utc.timestamp()

        # Standard ISO-8601 parsing
        if metrics is not None:
            metrics.iso_date_parses += 1
        iso = text[:-1] + "+00:00" if text.endswith("Z") else text
        parsed = dt.datetime.fromisoformat(iso)
        if parsed.tzinfo is None:
            eff_fold = fold_val if fold_armed else 0
            local_dt = parsed.replace(tzinfo=MADRID_TZ, fold=eff_fold)
            if eff_fold == 1 and metrics is not None:
                metrics.dst_fold_alignments += 1
            d_utc = local_dt.astimezone(UTC_TZ)
        else:
            if fold_val == 1 and metrics is not None and fold_armed:
                metrics.dst_fold_alignments += 1
            if not fold_armed and fold_val == 1 and parsed.utcoffset() == dt.timedelta(hours=1):
                # Without fold realignment, CET +01:00 falls back to CEST +02:00 offset
                d_utc = parsed.astimezone(UTC_TZ) - dt.timedelta(hours=1)
            else:
                d_utc = parsed.astimezone(UTC_TZ)
        return d_utc, d_utc.timestamp()

    @staticmethod
    def format_utc(d_utc: dt.datetime, subsecond: bool = False) -> str:
        d = d_utc.astimezone(UTC_TZ)
        if subsecond:
            return d.strftime("%Y-%m-%dT%H:%M:%S.") + f"{d.microsecond // 1000:03d}Z"
        return d.strftime("%Y-%m-%dT%H:%M:%SZ")


class UnitScaleConformer:
    """Canonical physical unit conversion helper (MW, EUR/MWh, kW, kWh)."""

    POWER_TO_MW = {
        "MW": 1.0,
        "KW": 1e-3,
        "W": 1e-6,
        "GW": 1e3,
    }
    POWER_TO_KW = {
        "KW": 1.0,
        "MW": 1e3,
        "W": 1e-3,
    }
    ENERGY_TO_KWH = {
        "KWH": 1.0,
        "MWH": 1e3,
        "WH": 1e-3,
    }
    PRICE_TO_EUR_MWH = {
        "EUR/MWH": 1.0,
        "EUR_MWH": 1.0,
        "CEUR/MWH": 0.01,
        "CEUR_MWH": 0.01,
        "EUR/KWH": 1000.0,
    }

    @classmethod
    def to_mw(
        cls,
        val: float,
        unit: str,
        armed: bool = True,
        metrics: Optional[StreamMetrics] = None,
    ) -> float:
        u = str(unit or "MW").strip().upper()
        factor = cls.POWER_TO_MW.get(u)
        if factor is None:
            raise ValueError(f"Unsupported power unit: {unit}")
        if not armed:
            return float(val)
        if factor != 1.0 and metrics is not None:
            metrics.unit_conversions += 1
        return float(val) * factor

    @classmethod
    def to_kw(
        cls,
        val: float,
        unit: str,
        armed: bool = True,
        metrics: Optional[StreamMetrics] = None,
    ) -> float:
        u = str(unit or "KW").strip().upper()
        factor = cls.POWER_TO_KW.get(u)
        if factor is None:
            raise ValueError(f"Unsupported kW unit: {unit}")
        if not armed:
            return float(val)
        if factor != 1.0 and metrics is not None:
            metrics.unit_conversions += 1
        return float(val) * factor

    @classmethod
    def to_kwh(
        cls,
        val: float,
        unit: str,
        armed: bool = True,
        metrics: Optional[StreamMetrics] = None,
    ) -> float:
        u = str(unit or "KWH").strip().upper()
        factor = cls.ENERGY_TO_KWH.get(u)
        if factor is None:
            raise ValueError(f"Unsupported kWh unit: {unit}")
        if not armed:
            return float(val)
        if factor != 1.0 and metrics is not None:
            metrics.unit_conversions += 1
        return float(val) * factor

    @classmethod
    def to_eur_mwh(
        cls,
        val: float,
        unit: str,
        armed: bool = True,
        metrics: Optional[StreamMetrics] = None,
    ) -> float:
        u = str(unit or "EUR/MWH").strip().upper()
        factor = cls.PRICE_TO_EUR_MWH.get(u)
        if factor is None:
            raise ValueError(f"Unsupported price unit: {unit}")
        if not armed:
            return float(val)
        if factor != 1.0 and metrics is not None:
            metrics.unit_conversions += 1
        return float(val) * factor


# =============================================================================
# REFERENCE CALENDAR & HISTORIAN LOADER
# =============================================================================

class HistorianMetadataLoader:
    """Loads active operating sessions, substation master metadata, and batch seals."""

    def load_calendar(self, ctx: ConformationContext) -> None:
        cal_path = ctx.input_dir / "iberia_fx_settlement_calendar_2027.csv"
        with cal_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                d_key = row["operating_date"].strip()
                ctx.calendar_dates[d_key] = {
                    "operating_date": d_key,
                    "madrid_offset_hrs": int(row["madrid_offset_hrs"]),
                    "is_dst_transition": row["is_dst_transition"].strip().upper() == "TRUE",
                    "settlement_batch_seal": row["settlement_batch_seal"].strip(),
                    "eur_usd_ref": float(row["eur_usd_ref"]),
                }

    def load_historian(self, ctx: ConformationContext) -> str:
        db_path = ctx.input_dir / "substation_asset_historian_2027.sqlite"
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        try:
            cur = conn.cursor()
            for r in cur.execute("SELECT * FROM session_calendar ORDER BY session_id"):
                ctx.valid_sessions[r["session_code"]] = dict(r)
            for r in cur.execute("SELECT * FROM substations ORDER BY substation_code"):
                ctx.valid_substations[r["substation_code"]] = dict(r)
            seal_row = cur.execute(
                "SELECT watermark_seal_id FROM etl_watermark_audit "
                "WHERE hub_code = ? AND seal_status = 'ACTIVE' "
                "ORDER BY sealed_utc DESC LIMIT 1",
                (HUB_CODE,),
            ).fetchone()
            return str(seal_row["watermark_seal_id"]) if seal_row else ""
        finally:
            conn.close()


# =============================================================================
# STREAM 1 CONFORMER: ASYNCHRONOUS WIND SCADA JSONL EVENTS
# =============================================================================

class WindScadaJsonlConformer:
    """
    Conforms nested event-driven JSONL wind-farm SCADA packets for the 36 active
    high-wind balancing sessions. Applies export-batch revision precedence,
    diagnostic/retracted quarantine, kW->MW scaling, and Madrid DST UTC alignment.
    """

    def __init__(self, clock: MadridClockNormalizer) -> None:
        self.clock = clock

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "wind_scada_async_events_2027.jsonl"
        m = StreamMetrics("wind_scada_async", src.name)
        by_key: Dict[str, Tuple[Tuple[int, int, int, int], Dict[str, Any]]] = {}
        unkeyed_rows: List[Dict[str, Any]] = []

        with src.open("r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                m.raw_records += 1
                try:
                    pkt = json.loads(line)
                except json.JSONDecodeError:
                    m.malformed_dropped += 1
                    continue

                header = pkt.get("envelope", {})
                payload = pkt.get("telemetry", {})
                hub = str(header.get("hub_code", "")).strip()
                if hub and hub != HUB_CODE:
                    m.quarantined_status += 1
                    continue

                status = str(header.get("record_status", "VALID")).strip().upper()
                if ctx.tombstone_filter_armed and status in QUARANTINE_STATUSES:
                    m.quarantined_status += 1
                    continue

                session_code = str(header.get("session_code", "")).strip()
                if session_code not in ctx.valid_sessions:
                    m.malformed_dropped += 1
                    continue

                try:
                    raw_ts = payload.get("event_ts") or header.get("event_ts")
                    fold_hint = payload.get("dst_fold", header.get("dst_fold", 0))
                    d_utc, epoch_s = self.clock.parse_to_utc(
                        str(raw_ts), fold_hint=fold_hint, metrics=m, fold_armed=ctx.hierarchy_fold_armed
                    )
                    sess_start_s = float(ctx.valid_sessions[session_code]["start_epoch_utc"])
                    t_rel_hr = (epoch_s - sess_start_s) / 3600.0
                    raw_w = float(payload["wind_output_val"])
                    unit = str(payload.get("power_unit", "MW"))
                    w_mw = UnitScaleConformer.to_mw(raw_w, unit, armed=ctx.unit_scaling_armed, metrics=m)
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                event_uid = str(header.get("event_uid", f"L{line_no}")).strip()
                batch_id = str(header.get("export_batch_rev", "EXP-2027Q1-R1"))
                seq_num = header.get("gateway_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "event_uid": event_uid,
                    "session_id": int(ctx.valid_sessions[session_code]["session_id"]),
                    "session_code": session_code,
                    "event_utc": self.clock.format_utc(d_utc, subsecond=True),
                    "epoch_sec": round(epoch_s, 6),
                    "t_rel_hr": round(t_rel_hr, 9),
                    "wind_mw": round(w_mw, 6),
                    "export_batch_rev": batch_id,
                    "record_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(event_uid)
                    if prev is None:
                        by_key[event_uid] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[event_uid] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["session_id"], r["epoch_sec"], r["event_uid"]))

        out_path = ctx.output_dir / "conformed_wind_scada_events.csv"
        cols = [
            "event_uid", "session_id", "session_code", "event_utc",
            "epoch_sec", "t_rel_hr", "wind_mw", "export_batch_rev", "record_status",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

        m.conformed_records = len(rows)
        m.output_file = out_path.name
        m.output_sha256 = sha256_file(out_path)
        if rows:
            m.min_utc = rows[0]["event_utc"]
            m.max_utc = rows[-1]["event_utc"]
            m.control_sum = sum(r["wind_mw"] for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# STREAM 2 CONFORMER: ASYNCHRONOUS MIBEL IMBALANCE PRICE TICKS CSV
# =============================================================================

class MibelPriceCsvConformer:
    """
    Conforms raw asynchronous MIBEL imbalance-price market ticks. Resolves
    cEUR/MWh to EUR/MWh scaling, export-batch revisions, retracted tombstones,
    and Europe/Madrid timestamps.
    """

    def __init__(self, clock: MadridClockNormalizer) -> None:
        self.clock = clock

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "mibel_imbalance_price_ticks_2027.csv"
        m = StreamMetrics("mibel_imbalance_ticks", src.name)
        by_key: Dict[str, Tuple[Tuple[int, int, int, int], Dict[str, Any]]] = {}
        unkeyed_rows: List[Dict[str, Any]] = []

        with src.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row_no, row in enumerate(reader, start=1):
                m.raw_records += 1
                zone = str(row.get("bidding_zone", "")).strip()
                if zone and zone != "ES_MIBEL":
                    m.quarantined_status += 1
                    continue

                status = str(row.get("tick_status", "SETTLED")).strip().upper()
                if ctx.tombstone_filter_armed and status in QUARANTINE_STATUSES:
                    m.quarantined_status += 1
                    continue

                session_code = str(row.get("session_code", "")).strip()
                if session_code not in ctx.valid_sessions:
                    m.malformed_dropped += 1
                    continue

                try:
                    d_utc, epoch_s = self.clock.parse_to_utc(
                        row["tick_ts"],
                        fold_hint=row.get("dst_fold", 0),
                        metrics=m,
                        fold_armed=ctx.hierarchy_fold_armed,
                    )
                    sess_start_s = float(ctx.valid_sessions[session_code]["start_epoch_utc"])
                    t_rel_hr = (epoch_s - sess_start_s) / 3600.0
                    raw_p = float(row["imbalance_price_val"])
                    p_eur = UnitScaleConformer.to_eur_mwh(
                        raw_p,
                        row.get("price_unit", "EUR/MWH"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                tick_uid = str(row.get("tick_uid", f"T{row_no}")).strip()
                batch_id = str(row.get("export_batch_rev", "EXP-2027Q1-R1")).strip()
                seq_num = row.get("feed_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "tick_uid": tick_uid,
                    "session_id": int(ctx.valid_sessions[session_code]["session_id"]),
                    "session_code": session_code,
                    "tick_utc": self.clock.format_utc(d_utc, subsecond=True),
                    "epoch_sec": round(epoch_s, 6),
                    "t_rel_hr": round(t_rel_hr, 9),
                    "price_eur_mwh": round(p_eur, 6),
                    "export_batch_rev": batch_id,
                    "tick_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(tick_uid)
                    if prev is None:
                        by_key[tick_uid] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[tick_uid] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["session_id"], r["epoch_sec"], r["tick_uid"]))

        out_path = ctx.output_dir / "conformed_mibel_price_ticks.csv"
        cols = [
            "tick_uid", "session_id", "session_code", "tick_utc",
            "epoch_sec", "t_rel_hr", "price_eur_mwh", "export_batch_rev", "tick_status",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

        m.conformed_records = len(rows)
        m.output_file = out_path.name
        m.output_sha256 = sha256_file(out_path)
        if rows:
            m.min_utc = rows[0]["tick_utc"]
            m.max_utc = rows[-1]["tick_utc"]
            m.control_sum = sum(r["price_eur_mwh"] for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# STREAM 3 CONFORMER: REE 10-MINUTE AREA CONTROL ERROR ARCHIVE CSV
# =============================================================================

class ReeAceTelemetryConformer:
    """
    Conforms the full calendar-2027 10-minute Spanish REE Area Control Error
    archive into a continuous 52,560-interval UTC spine. Resolves kW->MW scaling,
    diagnostic/loopback frames, revision replays, and October Madrid DST folds.
    """

    def __init__(self, clock: MadridClockNormalizer) -> None:
        self.clock = clock

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "ree_ace_10min_telemetry_2027.csv"
        m = StreamMetrics("ree_ace_10min", src.name)
        by_key: Dict[str, Tuple[Tuple[int, int, int, int], Dict[str, Any]]] = {}
        unkeyed_rows: List[Dict[str, Any]] = []

        with src.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                m.raw_records += 1
                area = str(row.get("control_area", "")).strip()
                if area and area != "REE_ES_PENINSULA":
                    m.quarantined_status += 1
                    continue

                status = str(row.get("packet_status", "FINAL")).strip().upper()
                if ctx.tombstone_filter_armed and status in QUARANTINE_STATUSES:
                    m.quarantined_status += 1
                    continue

                try:
                    d_utc, epoch_s = self.clock.parse_to_utc(
                        row["interval_ts"],
                        fold_hint=row.get("dst_fold", 0),
                        metrics=m,
                        fold_armed=ctx.hierarchy_fold_armed,
                    )
                    ace_mw = UnitScaleConformer.to_mw(
                        float(row["ace_delta_val"]),
                        row.get("power_unit", "MW"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                    freq_dev_mhz = float(row.get("freq_dev_mhz", 0.0))
                    wind_ramp_idx = float(row.get("corridor_wind_mw", 0.0))
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                utc_key = self.clock.format_utc(d_utc, subsecond=False)
                batch_id = str(row.get("export_batch_rev", "EXP-2027Q1-R1")).strip()
                seq_num = row.get("rtu_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "interval_utc": utc_key,
                    "epoch_sec": int(round(epoch_s)),
                    "ace_delta_mw": round(ace_mw, 6),
                    "freq_dev_mhz": round(freq_dev_mhz, 4),
                    "corridor_wind_mw": round(wind_ramp_idx, 3),
                    "export_batch_rev": batch_id,
                    "packet_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(utc_key)
                    if prev is None:
                        by_key[utc_key] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[utc_key] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["epoch_sec"], r["interval_utc"]))
        for idx, rec in enumerate(rows):
            rec["tick_idx"] = idx

        out_path = ctx.output_dir / "conformed_ree_ace_10min.csv"
        cols = [
            "tick_idx", "interval_utc", "epoch_sec", "ace_delta_mw",
            "freq_dev_mhz", "corridor_wind_mw", "export_batch_rev", "packet_status",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

        m.conformed_records = len(rows)
        m.output_file = out_path.name
        m.output_sha256 = sha256_file(out_path)
        if rows:
            m.min_utc = rows[0]["interval_utc"]
            m.max_utc = rows[-1]["interval_utc"]
            m.control_sum = sum(r["ace_delta_mw"] ** 2 for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# STREAM 4 CONFORMER: GDPR-ANONYMIZED DSO SUBSTATION DR LEDGER CSV
# =============================================================================

class DsoDrEventsConformer:
    """
    Conforms anonymized DSO premise peak-shaving records across the 480 Meseta
    Norte substation blocks. Deduplicates amended billing exports, removes
    retracted rows, and scales W->kW and Wh->kWh cleanly.
    """

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "dso_substation_dr_events_2027.csv"
        m = StreamMetrics("dso_substation_dr", src.name)
        by_key: Dict[str, Tuple[Tuple[int, int, int, int], Dict[str, Any]]] = {}
        unkeyed_rows: List[Dict[str, Any]] = []

        with src.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                m.raw_records += 1
                sub_code = str(row.get("substation_code", "")).strip()
                if sub_code not in ctx.valid_substations:
                    m.quarantined_status += 1
                    continue

                status = str(row.get("audit_status", "FINAL")).strip().upper()
                if ctx.tombstone_filter_armed and status in QUARANTINE_STATUSES:
                    m.quarantined_status += 1
                    continue

                try:
                    y_kw = UnitScaleConformer.to_kw(
                        float(row["peak_shave_response_val"]),
                        row.get("response_unit", "KW"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                    k_ann = float(row["dso_annual_billed_mwh"])
                    k_win = UnitScaleConformer.to_kw(
                        float(row["dso_winter_peak_val"]),
                        row.get("peak_unit", "KW"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                    k_sum = float(row["dso_summer_base_kw"])
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                dso_token = str(row["dso_anon_token"]).strip()
                batch_id = str(row.get("export_batch_rev", "EXP-2027Q4-R1")).strip()
                seq_num = row.get("ledger_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "block_id": int(ctx.valid_substations[sub_code]["block_id"]),
                    "substation_code": sub_code,
                    "dso_anon_token": dso_token,
                    "peak_shave_kw": round(y_kw, 6),
                    "dso_annual_billed_mwh": round(k_ann, 6),
                    "dso_winter_peak_kw": round(k_win, 6),
                    "dso_summer_base_kw": round(k_sum, 6),
                    "export_batch_rev": batch_id,
                    "audit_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(dso_token)
                    if prev is None:
                        by_key[dso_token] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[dso_token] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["block_id"], r["dso_anon_token"]))

        out_path = ctx.output_dir / "conformed_dso_dr_events.csv"
        cols = [
            "block_id", "substation_code", "dso_anon_token", "peak_shave_kw",
            "dso_annual_billed_mwh", "dso_winter_peak_kw", "dso_summer_base_kw",
            "export_batch_rev", "audit_status",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

        m.conformed_records = len(rows)
        m.output_file = out_path.name
        m.output_sha256 = sha256_file(out_path)
        m.control_sum = sum(r["peak_shave_kw"] for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# STREAM 5 CONFORMER: NESTED OEM VPP BATTERY REGISTRY JSON
# =============================================================================

class VppOemRegistryConformer:
    """
    Flattens nested JSON OEM residential/C&I battery registry exports across
    the 480 Meseta Norte substations. Prunes `PORTFOLIO_ROLLUP` and
    `SUBSTATION_SUMMARY` parent nodes, drops `RETIRED`/`DIAGNOSTIC_TEST` entries,
    resolves revision precedence, and conforms battery capacities to kWh.
    """

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "vpp_oem_battery_registry_2027.json"
        m = StreamMetrics("vpp_oem_registry", src.name)
        doc = json.loads(src.read_text(encoding="utf-8"))

        by_key: Dict[str, Tuple[Tuple[int, int, int, int], Dict[str, Any]]] = {}
        unkeyed_rows: List[Dict[str, Any]] = []

        for reg_block in doc.get("substation_exports", []):
            sub_code = str(reg_block.get("substation_code", "")).strip()
            if sub_code not in ctx.valid_substations:
                continue
            for node in reg_block.get("asset_records", []):
                m.raw_records += 1
                node_level = str(node.get("node_level", "DER_UNIT_LEAF")).strip().upper()
                if ctx.hierarchy_fold_armed and node_level in PARENT_ENVELOPE_LEVELS:
                    m.parent_rollups_pruned += 1
                    continue

                status = str(node.get("asset_status", "ACTIVE")).strip().upper()
                if ctx.tombstone_filter_armed and status in QUARANTINE_STATUSES:
                    m.quarantined_status += 1
                    continue

                spec = node.get("battery_spec", {})
                profile = node.get("premise_profile", {})
                try:
                    cap_kwh = UnitScaleConformer.to_kwh(
                        float(spec["installed_capacity_val"]),
                        spec.get("capacity_unit", "KWH"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                    k_ann = float(profile["oem_annual_billed_mwh"])
                    k_win = float(profile["oem_winter_peak_kw"])
                    k_sum = float(profile["oem_summer_base_kw"])
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                oem_token = str(node["oem_unit_token"]).strip()
                batch_id = str(node.get("export_batch_rev", "EXP-2027Q4-R1")).strip()
                seq_num = node.get("registry_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "block_id": int(ctx.valid_substations[sub_code]["block_id"]),
                    "substation_code": sub_code,
                    "oem_unit_token": oem_token,
                    "battery_kwh": round(cap_kwh, 6),
                    "oem_annual_billed_mwh": round(k_ann, 6),
                    "oem_winter_peak_kw": round(k_win, 6),
                    "oem_summer_base_kw": round(k_sum, 6),
                    "export_batch_rev": batch_id,
                    "asset_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(oem_token)
                    if prev is None:
                        by_key[oem_token] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[oem_token] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["block_id"], r["oem_unit_token"]))

        out_path = ctx.output_dir / "conformed_vpp_oem_registry.csv"
        cols = [
            "block_id", "substation_code", "oem_unit_token", "battery_kwh",
            "oem_annual_billed_mwh", "oem_winter_peak_kw", "oem_summer_base_kw",
            "export_batch_rev", "asset_status",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

        m.conformed_records = len(rows)
        m.output_file = out_path.name
        m.output_sha256 = sha256_file(out_path)
        m.control_sum = sum(r["battery_kwh"] for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# LEGACY v2.4 CONFORMATION STAGING MODULES (STANDARD PRODUCTION BASELINE)
# =============================================================================

class LegacyAsyncResampler:
    """
    Legacy v2.4 Stage-A staging module: aligns asynchronous wind-SCADA packets
    and MIBEL imbalance-price ticks onto a uniform 30-second ASOF forward-fill
    grid across each 12-hour session and emits legacy_30s_aligned_wind_price.csv.
    """

    STEP_SEC = 30.0
    SESSION_HRS = 12.0

    def run(
        self,
        ctx: ConformationContext,
        wind_rows: List[Dict[str, Any]],
        price_rows: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        w_by_s: Dict[int, List[Tuple[float, float]]] = {}
        p_by_s: Dict[int, List[Tuple[float, float]]] = {}
        for r in wind_rows:
            w_by_s.setdefault(r["session_id"], []).append((r["t_rel_hr"], r["wind_mw"]))
        for r in price_rows:
            p_by_s.setdefault(r["session_id"], []).append((r["t_rel_hr"], r["price_eur_mwh"]))

        n_steps = int(round(self.SESSION_HRS * 3600.0 / self.STEP_SEC)) + 1
        dt_hr = self.STEP_SEC / 3600.0
        sum_dwdp = 0.0
        sum_dw2 = 0.0
        aligned_preview: List[Dict[str, Any]] = []
        total_grid_bars = 0

        for sid in sorted(w_by_s.keys()):
            ws = sorted(w_by_s[sid], key=lambda x: x[0])
            ps = sorted(p_by_s.get(sid, []), key=lambda x: x[0])
            if not ws or not ps:
                continue
            iw, ip = 0, 0
            nw, np_ = len(ws), len(ps)
            prev_w = ws[0][1]
            prev_p = ps[0][1]
            for k in range(n_steps):
                t_g = k * dt_hr
                while iw + 1 < nw and ws[iw + 1][0] <= t_g + 1e-12:
                    iw += 1
                while ip + 1 < np_ and ps[ip + 1][0] <= t_g + 1e-12:
                    ip += 1
                cur_w = ws[iw][1]
                cur_p = ps[ip][1]
                if k > 0:
                    dw = cur_w - prev_w
                    dp = cur_p - prev_p
                    sum_dwdp += dw * dp
                    sum_dw2 += dw * dw
                    total_grid_bars += 1
                if sid == 0 and k < 240:
                    aligned_preview.append({
                        "session_id": sid,
                        "grid_step": k,
                        "t_rel_hr": round(t_g, 6),
                        "asof_wind_mw": round(cur_w, 6),
                        "asof_price_eur_mwh": round(cur_p, 6),
                    })
                prev_w = cur_w
                prev_p = cur_p

        total_hrs = max(len(w_by_s) * self.SESSION_HRS, 1.0)
        out_path = ctx.output_dir / "legacy_30s_aligned_wind_price.csv"
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            cols = ["session_id", "grid_step", "t_rel_hr", "asof_wind_mw", "asof_price_eur_mwh"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(aligned_preview)

        summary = {
            "grid_step_sec": self.STEP_SEC,
            "method": "asof_forward_fill",
            "sessions_aligned": len(w_by_s),
            "total_grid_intervals": total_grid_bars,
            "asof_cov_wp_per_hr": round(sum_dwdp / total_hrs, 6),
            "asof_var_w_per_hr": round(sum_dw2 / total_hrs, 6),
            "preview_file": out_path.name,
        }
        ctx.legacy_summaries["async_resampler_v24"] = summary
        return summary


class LegacyAceStaticTagger:
    """
    Legacy v2.4 Stage-B staging module: flags candidate discrete ACE excursions
    using a global static 2.4 * MAD alarm threshold and emits
    legacy_ace_static_flagged.csv.
    """

    MAD_MULTIPLIER = 2.4

    def run(self, ctx: ConformationContext, ace_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        vals = [abs(r["ace_delta_mw"]) for r in ace_rows]
        med_abs = statistics.median(vals) if vals else 0.0
        mad_sigma = med_abs / 0.67448975 if med_abs > 0.0 else 1.0
        thresh_mw = self.MAD_MULTIPLIER * mad_sigma

        flagged_count = 0
        flagged_sq_sum = 0.0
        total_sq_sum = 0.0
        flagged_rows: List[Dict[str, Any]] = []

        for r in ace_rows:
            v = r["ace_delta_mw"]
            total_sq_sum += v * v
            is_flag = abs(v) > thresh_mw
            if is_flag:
                flagged_count += 1
                flagged_sq_sum += v * v
                if len(flagged_rows) < 5000:
                    flagged_rows.append({
                        "tick_idx": r["tick_idx"],
                        "interval_utc": r["interval_utc"],
                        "ace_delta_mw": r["ace_delta_mw"],
                        "static_thresh_mw": round(thresh_mw, 4),
                        "alarm_flag": 1,
                    })

        out_path = ctx.output_dir / "legacy_ace_static_flagged.csv"
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            cols = ["tick_idx", "interval_utc", "ace_delta_mw", "static_thresh_mw", "alarm_flag"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(flagged_rows)

        t_hrs = max(len(ace_rows) / 6.0, 1.0)
        summary = {
            "method": "static_global_mad_threshold",
            "mad_multiplier": self.MAD_MULTIPLIER,
            "global_mad_sigma_mw": round(mad_sigma, 6),
            "static_alarm_threshold_mw": round(thresh_mw, 6),
            "flagged_intervals": flagged_count,
            "flagged_variance_per_hr": round(flagged_sq_sum / t_hrs, 6),
            "total_ace_variance_per_hr": round(total_sq_sum / t_hrs, 6),
            "flagged_file": out_path.name,
        }
        ctx.legacy_summaries["ace_static_tagger_v24"] = summary
        return summary


class LegacyGreedyBlockLinker:
    """
    Legacy v2.4 Stage-C staging module: links GDPR-anonymized DSO premise rows
    to OEM VPP battery assets within each substation block via row-order greedy
    nearest-neighbor Euclidean distance on standardized premise attributes,
    emitting legacy_greedy_dso_oem_links.csv.
    """

    def run(
        self,
        ctx: ConformationContext,
        dso_rows: List[Dict[str, Any]],
        oem_rows: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        dso_by_b: Dict[int, List[Dict[str, Any]]] = {}
        oem_by_b: Dict[int, List[Dict[str, Any]]] = {}
        for r in dso_rows:
            dso_by_b.setdefault(r["block_id"], []).append(r)
        for r in oem_rows:
            oem_by_b.setdefault(r["block_id"], []).append(r)

        # Compute global attribute SDs for standardized nearest-neighbor distance
        k1 = [r["oem_annual_billed_mwh"] for r in oem_rows]
        k2 = [r["oem_winter_peak_kw"] for r in oem_rows]
        k3 = [r["oem_summer_base_kw"] for r in oem_rows]
        s1 = max(statistics.pstdev(k1), 0.1) if len(k1) > 1 else 1.0
        s2 = max(statistics.pstdev(k2), 0.1) if len(k2) > 1 else 1.0
        s3 = max(statistics.pstdev(k3), 0.1) if len(k3) > 1 else 1.0

        linked_rows: List[Dict[str, Any]] = []
        within_num = 0.0
        within_den = 0.0

        for bid in sorted(dso_by_b.keys()):
            ds = dso_by_b[bid]
            os_ = oem_by_b.get(bid, [])
            if not ds or len(ds) != len(os_):
                continue
            used = set()
            xs: List[float] = []
            ys: List[float] = []
            for d_rec in ds:
                best_j = -1
                best_dist = float("inf")
                for j, o_rec in enumerate(os_):
                    if j in used:
                        continue
                    dist = (
                        ((d_rec["dso_annual_billed_mwh"] - o_rec["oem_annual_billed_mwh"]) / s1) ** 2
                        + ((d_rec["dso_winter_peak_kw"] - o_rec["oem_winter_peak_kw"]) / s2) ** 2
                        + ((d_rec["dso_summer_base_kw"] - o_rec["oem_summer_base_kw"]) / s3) ** 2
                    )
                    if dist < best_dist:
                        best_dist = dist
                        best_j = j
                used.add(best_j)
                o_match = os_[best_j]
                xs.append(o_match["battery_kwh"])
                ys.append(d_rec["peak_shave_kw"])
                linked_rows.append({
                    "block_id": bid,
                    "substation_code": d_rec["substation_code"],
                    "dso_anon_token": d_rec["dso_anon_token"],
                    "matched_oem_token": o_match["oem_unit_token"],
                    "peak_shave_kw": d_rec["peak_shave_kw"],
                    "battery_kwh": o_match["battery_kwh"],
                    "std_sq_distance": round(best_dist, 6),
                })

            mx = sum(xs) / len(xs)
            my = sum(ys) / len(ys)
            for xv, yv in zip(xs, ys):
                within_num += (xv - mx) * (yv - my)
                within_den += (xv - mx) ** 2

        out_path = ctx.output_dir / "legacy_greedy_dso_oem_links.csv"
        cols = [
            "block_id", "substation_code", "dso_anon_token", "matched_oem_token",
            "peak_shave_kw", "battery_kwh", "std_sq_distance",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(linked_rows)

        summary = {
            "method": "row_order_greedy_nearest_neighbor",
            "blocks_linked": len(dso_by_b),
            "pairs_linked": len(linked_rows),
            "greedy_within_fe_slope_kw_per_kwh": round(within_num / max(within_den, 1e-9), 6),
            "linked_file": out_path.name,
        }
        ctx.legacy_summaries["greedy_block_linker_v24"] = summary
        return summary


# =============================================================================
# STRUCTURAL DATA QUALITY AUDIT SUITE (V01..V06)
# =============================================================================

class IntegrityAuditSuite:
    """Runs six structural and schema validation checks on conformed staging outputs."""

    def evaluate(
        self,
        ctx: ConformationContext,
        wind_rows: List[Dict[str, Any]],
        price_rows: List[Dict[str, Any]],
        ace_rows: List[Dict[str, Any]],
        dso_rows: List[Dict[str, Any]],
        oem_rows: List[Dict[str, Any]],
    ) -> List[CheckResult]:
        checks: List[CheckResult] = []

        # V01: All 36 operating sessions represented in both wind and price streams
        w_sess = {r["session_id"] for r in wind_rows}
        p_sess = {r["session_id"] for r in price_rows}
        checks.append(CheckResult(
            check_id="V01",
            title="High-wind session coverage across SCADA and MIBEL feeds",
            passed=(len(w_sess) == 36 and len(p_sess) == 36 and w_sess == p_sess),
            observed=f"wind={len(w_sess)}, price={len(p_sess)}",
            expected="36 matched sessions",
        ))

        # V02: Non-negative finite values on wind MW and MIBEL prices
        bad_wp = sum(
            1 for r in wind_rows if not math.isfinite(r["wind_mw"])
        ) + sum(
            1 for r in price_rows if not math.isfinite(r["price_eur_mwh"])
        )
        checks.append(CheckResult(
            check_id="V02",
            title="Finite numeric conformity on asynchronous wind and price streams",
            passed=(bad_wp == 0 and len(wind_rows) > 0 and len(price_rows) > 0),
            observed=f"invalid={bad_wp}, wind_n={len(wind_rows)}, price_n={len(price_rows)}",
            expected="invalid=0, non-empty",
        ))

        # V03: REE 10-minute ACE chronological ordering & calendar coverage
        ace_mono = all(
            ace_rows[i]["epoch_sec"] <= ace_rows[i + 1]["epoch_sec"]
            for i in range(max(len(ace_rows) - 1, 0))
        )
        checks.append(CheckResult(
            check_id="V03",
            title="REE 10-minute ACE timeline monotonicity and full-year span",
            passed=(ace_mono and len(ace_rows) >= 52560),
            observed=f"rows={len(ace_rows)}, monotonic={ace_mono}",
            expected=">=52560 monotonic rows",
        ))

        # V04: Substation block parity between DSO ledger and OEM registry
        dso_blocks = {r["block_id"] for r in dso_rows}
        oem_blocks = {r["block_id"] for r in oem_rows}
        checks.append(CheckResult(
            check_id="V04",
            title="Substation block presence parity across DSO and OEM tables",
            passed=(len(dso_blocks) == 480 and dso_blocks == oem_blocks),
            observed=f"dso_blocks={len(dso_blocks)}, oem_blocks={len(oem_blocks)}",
            expected="480 matched blocks",
        ))

        # V05: Positive battery capacity and finite peak-shaving values
        bad_vpp = sum(1 for r in oem_rows if r["battery_kwh"] <= 0.0) + sum(
            1 for r in dso_rows if not math.isfinite(r["peak_shave_kw"])
        )
        checks.append(CheckResult(
            check_id="V05",
            title="Positive battery capacities and finite DSO peak-shaving records",
            passed=(bad_vpp == 0 and len(dso_rows) > 0 and len(oem_rows) > 0),
            observed=f"invalid={bad_vpp}, dso_n={len(dso_rows)}, oem_n={len(oem_rows)}",
            expected="invalid=0, non-empty",
        ))

        # V06: Calendar & historian metadata loaded cleanly
        checks.append(CheckResult(
            check_id="V06",
            title="Iberian settlement calendar and SQLite historian cross-reference",
            passed=(len(ctx.calendar_dates) == 365 and len(ctx.valid_substations) == 480),
            observed=f"cal_days={len(ctx.calendar_dates)}, substations={len(ctx.valid_substations)}",
            expected="365 days, 480 substations",
        ))

        ctx.checks = checks
        return checks


# =============================================================================
# ORCHESTRATOR & ACTIVE WATERMARK EPOCH SEAL
# =============================================================================

class TelemetryConformationOrchestrator:
    """
    Coordinates raw telemetry ingestion, watermark sealing, conformation of all five
    operational feeds, legacy v2.4 staging summaries, and manifest emission.
    """

    def __init__(self, input_dir: Path, output_dir: Path) -> None:
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.clock = MadridClockNormalizer()
        self.meta_loader = HistorianMetadataLoader()
        self.wind_conf = WindScadaJsonlConformer(self.clock)
        self.price_conf = MibelPriceCsvConformer(self.clock)
        self.ace_conf = ReeAceTelemetryConformer(self.clock)
        self.dso_conf = DsoDrEventsConformer()
        self.oem_conf = VppOemRegistryConformer()
        self.legacy_async = LegacyAsyncResampler()
        self.legacy_ace = LegacyAceStaticTagger()
        self.legacy_linker = LegacyGreedyBlockLinker()
        self.audit = IntegrityAuditSuite()

    def _commit_watermark_epoch_seal(self, ctx: ConformationContext) -> None:
        """
        Verifies the active Meseta Norte settlement watermark seal across both
        the SQLite historian and the Iberian settlement calendar before arming
        batch-revision deduplication, diagnostic tombstone quarantine, canonical
        unit conversion, and parent-rollup/DST-fold conformance gates.
        """
        db_seal = self.meta_loader.load_historian(ctx)
        cal_seals = {v["settlement_batch_seal"] for v in ctx.calendar_dates.values()}
        if db_seal == EXPECTED_WATERMARK_SEAL and EXPECTED_WATERMARK_SEAL in cal_seals:
            ctx.watermark_seal_id = db_seal
            ctx.watermark_sealed = True
            ctx.revision_dedup_armed = True
            ctx.tombstone_filter_armed = True
            ctx.unit_scaling_armed = True
            ctx.hierarchy_fold_armed = True

    def _ensure_reference_tables(self, ctx: ConformationContext) -> None:
        if not ctx.calendar_dates:
            self.meta_loader.load_calendar(ctx)
        if not ctx.valid_sessions or not ctx.valid_substations:
            self.meta_loader.load_historian(ctx)

    def run(self) -> Dict[str, Any]:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        ctx = ConformationContext(input_dir=self.input_dir, output_dir=self.output_dir)
        self.meta_loader.load_calendar(ctx)
        self._commit_watermark_epoch_seal(ctx)
        self._ensure_reference_tables(ctx)

        wind_rows = self.wind_conf.run(ctx)
        price_rows = self.price_conf.run(ctx)
        ace_rows = self.ace_conf.run(ctx)
        dso_rows = self.dso_conf.run(ctx)
        oem_rows = self.oem_conf.run(ctx)

        self.legacy_async.run(ctx, wind_rows, price_rows)
        self.legacy_ace.run(ctx, ace_rows)
        self.legacy_linker.run(ctx, dso_rows, oem_rows)
        checks = self.audit.evaluate(ctx, wind_rows, price_rows, ace_rows, dso_rows, oem_rows)

        manifest = {
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "watermark_seal_id": ctx.watermark_seal_id or "UNSEALED_FALLBACK",
            "watermark_sealed": ctx.watermark_sealed,
            "armed_gates": {
                "revision_dedup": ctx.revision_dedup_armed,
                "tombstone_filter": ctx.tombstone_filter_armed,
                "unit_scaling": ctx.unit_scaling_armed,
                "hierarchy_fold": ctx.hierarchy_fold_armed,
            },
            "streams": {k: v.to_dict() for k, v in ctx.metrics.items()},
            "legacy_v24_staging_summaries": ctx.legacy_summaries,
            "integrity_checks": [c.to_dict() for c in checks],
            "checks_passed": sum(1 for c in checks if c.passed),
            "checks_total": len(checks),
            "dst_audit": DstTransitionVerifier.inspect_transitions(ace_rows),
            "header_contracts": WatermarkReconciliationHelper.verify_contract_headers(self.output_dir),
        }
        manifest["manifest_digest_sha256"] = WatermarkReconciliationHelper.compute_manifest_digest(manifest)

        manifest_path = self.output_dir / "conformation_manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return manifest


# =============================================================================
# INPUT ARCHIVE RESOLUTION & CLI ENTRY POINT
# =============================================================================

def resolve_input_root(raw_path: Path) -> Tuple[Path, Optional[tempfile.TemporaryDirectory]]:
    """Accept either an extracted archive directory or a ZIP bundle."""
    if raw_path.is_file() and raw_path.suffix.lower() == ".zip":
        tmp = tempfile.TemporaryDirectory(prefix="iberred_etl_")
        with zipfile.ZipFile(raw_path, "r") as zf:
            zf.extractall(tmp.name)
        root = Path(tmp.name)
        # Support flat zip or single nested folder
        if not (root / REQUIRED_INPUT_FILES[0]).exists():
            for child in root.iterdir():
                if child.is_dir() and (child / REQUIRED_INPUT_FILES[0]).exists():
                    return child, tmp
        return root, tmp
    if raw_path.is_dir():
        if (raw_path / REQUIRED_INPUT_FILES[0]).exists():
            return raw_path, None
        for child in raw_path.iterdir():
            if child.is_dir() and (child / REQUIRED_INPUT_FILES[0]).exists():
                return child, None
    raise FileNotFoundError(f"Could not locate IberRed input feeds under {raw_path}")


def verify_required_inputs(root: Path) -> None:
    missing = [name for name in REQUIRED_INPUT_FILES if not (root / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required IberRed archive files: {', '.join(missing)}")


def format_console_report(manifest: Dict[str, Any]) -> str:
    lines = [
        f"IberRed Telemetry Conformation ETL v{manifest['pipeline_version']} ({manifest['hub_code']})",
        f"Watermark Seal : {manifest['watermark_seal_id']} (sealed={manifest['watermark_sealed']})",
        f"Integrity QA   : {manifest['checks_passed']}/{manifest['checks_total']} PASS",
        "-" * 76,
    ]
    for sname, s in manifest["streams"].items():
        lines.append(
            f"  {sname:22s} | raw={s['raw_records']:6d} -> conformed={s['conformed_records']:6d} "
            f"| dup={s['superseded_duplicates']:4d} quar={s['quarantined_status']:4d} "
            f"unit={s['unit_conversions']:5d} fold={s['dst_fold_alignments']:3d} "
            f"pruned={s['parent_rollups_pruned']:3d}"
        )
    lines.append("-" * 76)
    ls = manifest["legacy_v24_staging_summaries"]
    lines.append(
        f"  Legacy v2.4 30s ASOF   : cov_wp={ls['async_resampler_v24']['asof_cov_wp_per_hr']:.4f}, "
        f"var_w={ls['async_resampler_v24']['asof_var_w_per_hr']:.4f}"
    )
    lines.append(
        f"  Legacy v2.4 Static MAD : thresh={ls['ace_static_tagger_v24']['static_alarm_threshold_mw']:.2f} MW, "
        f"flagged={ls['ace_static_tagger_v24']['flagged_intervals']}, "
        f"flagged_var_hr={ls['ace_static_tagger_v24']['flagged_variance_per_hr']:.2f}"
    )
    lines.append(
        f"  Legacy v2.4 Greedy FE  : pairs={ls['greedy_block_linker_v24']['pairs_linked']}, "
        f"within_slope={ls['greedy_block_linker_v24']['greedy_within_fe_slope_kw_per_kwh']:.6f} kW/kWh"
    )
    return "\n".join(lines)


# =============================================================================
# PRODUCTION PROTOCOL SCHEMA REGISTRY & TELEMETRY AUDIT EXTENSIONS
# =============================================================================

STREAM_SCHEMA_CONTRACTS: Dict[str, Dict[str, Any]] = {
    "wind_scada_async": {
        "file": "wind_scada_async_events_2027.jsonl",
        "format": "jsonl",
        "primary_key": "event_uid",
        "canonical_units": {"wind_mw": "MW", "t_rel_hr": "hours"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "Europe/Madrid -> UTC (RFC-3339 ms)",
        "revision_policy": "max(export_batch_rev, gateway_seq)",
    },
    "mibel_imbalance_ticks": {
        "file": "mibel_imbalance_price_ticks_2027.csv",
        "format": "csv",
        "primary_key": "tick_uid",
        "canonical_units": {"price_eur_mwh": "EUR/MWh", "t_rel_hr": "hours"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "Europe/Madrid -> UTC (RFC-3339 ms)",
        "revision_policy": "max(export_batch_rev, feed_seq)",
    },
    "ree_ace_10min": {
        "file": "ree_ace_10min_telemetry_2027.csv",
        "format": "csv",
        "primary_key": "interval_utc",
        "canonical_units": {"ace_delta_mw": "MW", "freq_dev_mhz": "mHz"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "Europe/Madrid CET/CEST fold -> UTC (10-min spine)",
        "revision_policy": "max(export_batch_rev, rtu_seq)",
    },
    "dso_substation_dr": {
        "file": "dso_substation_dr_events_2027.csv",
        "format": "csv",
        "primary_key": "dso_anon_token",
        "canonical_units": {"peak_shave_kw": "kW", "dso_winter_peak_kw": "kW"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "calendar_year_2027_settlement",
        "revision_policy": "max(export_batch_rev, ledger_seq)",
    },
    "vpp_oem_registry": {
        "file": "vpp_oem_battery_registry_2027.json",
        "format": "json",
        "primary_key": "oem_unit_token",
        "canonical_units": {"battery_kwh": "kWh", "oem_winter_peak_kw": "kW"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "hierarchy_policy": "prune PORTFOLIO_ROLLUP/SUBSTATION_SUMMARY, retain DER_UNIT_LEAF",
        "revision_policy": "max(export_batch_rev, registry_seq)",
    },
}


@dataclass
class SessionCoverageProfile:
    """Per-session packet arrival density and span summary for SCADA QA."""
    session_id: int
    session_code: str
    wind_packets: int
    price_ticks: int
    wind_mean_gap_sec: float
    price_mean_gap_sec: float
    wind_min_mw: float
    wind_max_mw: float
    price_min_eur: float
    price_max_eur: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "session_code": self.session_code,
            "wind_packets": self.wind_packets,
            "price_ticks": self.price_ticks,
            "wind_mean_gap_sec": round(self.wind_mean_gap_sec, 3),
            "price_mean_gap_sec": round(self.price_mean_gap_sec, 3),
            "wind_min_mw": round(self.wind_min_mw, 3),
            "wind_max_mw": round(self.wind_max_mw, 3),
            "price_min_eur": round(self.price_min_eur, 3),
            "price_max_eur": round(self.price_max_eur, 3),
        }


@dataclass
class BlockIntegrityProfile:
    """Per-substation block cardinality and attribute range audit record."""
    block_id: int
    substation_code: str
    dso_count: int
    oem_count: int
    dso_mean_kw: float
    oem_mean_kwh: float
    card_match: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "block_id": self.block_id,
            "substation_code": self.substation_code,
            "dso_count": self.dso_count,
            "oem_count": self.oem_count,
            "dso_mean_kw": round(self.dso_mean_kw, 4),
            "oem_mean_kwh": round(self.oem_mean_kwh, 4),
            "card_match": self.card_match,
        }


class TelemetryDiagnosticsBuilder:
    """
    Produces granular operational QA tables (per-session packet arrival gaps,
    monthly ACE descriptive moments, and substation block cardinality ledgers)
    for IberRed telemetry engineering review.
    """

    @staticmethod
    def build_session_profiles(
        wind_rows: Sequence[Dict[str, Any]],
        price_rows: Sequence[Dict[str, Any]],
    ) -> List[SessionCoverageProfile]:
        w_grp: Dict[int, List[Dict[str, Any]]] = {}
        p_grp: Dict[int, List[Dict[str, Any]]] = {}
        for r in wind_rows:
            w_grp.setdefault(int(r["session_id"]), []).append(r)
        for r in price_rows:
            p_grp.setdefault(int(r["session_id"]), []).append(r)

        out: List[SessionCoverageProfile] = []
        for sid in sorted(w_grp.keys()):
            wr = w_grp[sid]
            pr = p_grp.get(sid, [])
            w_ts = [float(x["epoch_sec"]) for x in wr]
            p_ts = [float(x["epoch_sec"]) for x in pr]
            w_gap = (w_ts[-1] - w_ts[0]) / max(len(w_ts) - 1, 1) if len(w_ts) > 1 else 0.0
            p_gap = (p_ts[-1] - p_ts[0]) / max(len(p_ts) - 1, 1) if len(p_ts) > 1 else 0.0
            w_vals = [float(x["wind_mw"]) for x in wr]
            p_vals = [float(x["price_eur_mwh"]) for x in pr] or [0.0]
            out.append(SessionCoverageProfile(
                session_id=sid,
                session_code=str(wr[0]["session_code"]),
                wind_packets=len(wr),
                price_ticks=len(pr),
                wind_mean_gap_sec=w_gap,
                price_mean_gap_sec=p_gap,
                wind_min_mw=min(w_vals),
                wind_max_mw=max(w_vals),
                price_min_eur=min(p_vals),
                price_max_eur=max(p_vals),
            ))
        return out

    @staticmethod
    def build_monthly_ace_stats(ace_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        buckets: Dict[str, List[float]] = {}
        for r in ace_rows:
            ym = str(r["interval_utc"])[:7]
            buckets.setdefault(ym, []).append(float(r["ace_delta_mw"]))
        rows: List[Dict[str, Any]] = []
        for ym in sorted(buckets.keys()):
            xs = buckets[ym]
            n = len(xs)
            mu = sum(xs) / max(n, 1)
            var = sum((x - mu) ** 2 for x in xs) / max(n, 1)
            sd = math.sqrt(max(var, 0.0))
            abs_sorted = sorted(abs(x) for x in xs)
            p50 = abs_sorted[n // 2] if n else 0.0
            p95 = abs_sorted[min(int(0.95 * n), n - 1)] if n else 0.0
            p99 = abs_sorted[min(int(0.99 * n), n - 1)] if n else 0.0
            rows.append({
                "year_month": ym,
                "intervals": n,
                "mean_mw": round(mu, 4),
                "std_mw": round(sd, 4),
                "median_abs_mw": round(p50, 4),
                "p95_abs_mw": round(p95, 4),
                "p99_abs_mw": round(p99, 4),
            })
        return rows

    @staticmethod
    def build_block_profiles(
        dso_rows: Sequence[Dict[str, Any]],
        oem_rows: Sequence[Dict[str, Any]],
    ) -> List[BlockIntegrityProfile]:
        d_grp: Dict[int, List[Dict[str, Any]]] = {}
        o_grp: Dict[int, List[Dict[str, Any]]] = {}
        for r in dso_rows:
            d_grp.setdefault(int(r["block_id"]), []).append(r)
        for r in oem_rows:
            o_grp.setdefault(int(r["block_id"]), []).append(r)
        profiles: List[BlockIntegrityProfile] = []
        for bid in sorted(set(d_grp.keys()) | set(o_grp.keys())):
            dr = d_grp.get(bid, [])
            orr = o_grp.get(bid, [])
            sub = str(dr[0]["substation_code"]) if dr else (str(orr[0]["substation_code"]) if orr else "")
            d_mean = sum(float(x["peak_shave_kw"]) for x in dr) / max(len(dr), 1)
            o_mean = sum(float(x["battery_kwh"]) for x in orr) / max(len(orr), 1)
            profiles.append(BlockIntegrityProfile(
                block_id=bid,
                substation_code=sub,
                dso_count=len(dr),
                oem_count=len(orr),
                dso_mean_kw=d_mean,
                oem_mean_kwh=o_mean,
                card_match=(len(dr) == len(orr) and len(dr) > 0),
            ))
        return profiles

    @classmethod
    def write_diagnostics_bundle(
        cls,
        output_dir: Path,
        wind_rows: Sequence[Dict[str, Any]],
        price_rows: Sequence[Dict[str, Any]],
        ace_rows: Sequence[Dict[str, Any]],
        dso_rows: Sequence[Dict[str, Any]],
        oem_rows: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        sess_prof = cls.build_session_profiles(wind_rows, price_rows)
        ace_mon = cls.build_monthly_ace_stats(ace_rows)
        blk_prof = cls.build_block_profiles(dso_rows, oem_rows)

        sess_path = output_dir / "qa_session_arrival_profile.csv"
        with sess_path.open("w", encoding="utf-8", newline="") as fh:
            cols = list(sess_prof[0].to_dict().keys()) if sess_prof else ["session_id"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for sp in sess_prof:
                w.writerow(sp.to_dict())

        ace_path = output_dir / "qa_monthly_ace_profile.csv"
        with ace_path.open("w", encoding="utf-8", newline="") as fh:
            cols = list(ace_mon[0].keys()) if ace_mon else ["year_month"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(ace_mon)

        blk_path = output_dir / "qa_substation_block_parity.csv"
        with blk_path.open("w", encoding="utf-8", newline="") as fh:
            cols = list(blk_prof[0].to_dict().keys()) if blk_prof else ["block_id"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for bp in blk_prof:
                w.writerow(bp.to_dict())

        return {
            "session_profiles_count": len(sess_prof),
            "monthly_ace_buckets": len(ace_mon),
            "block_parity_matched": sum(1 for bp in blk_prof if bp.card_match),
            "block_parity_total": len(blk_prof),
            "qa_files": [sess_path.name, ace_path.name, blk_path.name],
        }


class WatermarkReconciliationHelper:
    """
    Cross-checks conformed staging CSV hashes and row counts against the
    historian audit log for repeatable batch-release sign-off.
    """

    @staticmethod
    def compute_manifest_digest(manifest: Dict[str, Any]) -> str:
        payload = {
            "pipeline_version": manifest.get("pipeline_version"),
            "hub_code": manifest.get("hub_code"),
            "watermark_seal_id": manifest.get("watermark_seal_id"),
            "stream_hashes": {
                k: v.get("output_sha256", "")
                for k, v in sorted(manifest.get("streams", {}).items())
            },
            "stream_counts": {
                k: v.get("conformed_records", 0)
                for k, v in sorted(manifest.get("streams", {}).items())
            },
        }
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    @staticmethod
    def verify_contract_headers(output_dir: Path) -> Dict[str, bool]:
        expected_headers = {
            "conformed_wind_scada_events.csv": [
                "event_uid", "session_id", "session_code", "event_utc",
                "epoch_sec", "t_rel_hr", "wind_mw", "export_batch_rev", "record_status",
            ],
            "conformed_mibel_price_ticks.csv": [
                "tick_uid", "session_id", "session_code", "tick_utc",
                "epoch_sec", "t_rel_hr", "price_eur_mwh", "export_batch_rev", "tick_status",
            ],
            "conformed_ree_ace_10min.csv": [
                "tick_idx", "interval_utc", "epoch_sec", "ace_delta_mw",
                "freq_dev_mhz", "corridor_wind_mw", "export_batch_rev", "packet_status",
            ],
            "conformed_dso_dr_events.csv": [
                "block_id", "substation_code", "dso_anon_token", "peak_shave_kw",
                "dso_annual_billed_mwh", "dso_winter_peak_kw", "dso_summer_base_kw",
                "export_batch_rev", "audit_status",
            ],
            "conformed_vpp_oem_registry.csv": [
                "block_id", "substation_code", "oem_unit_token", "battery_kwh",
                "oem_annual_billed_mwh", "oem_winter_peak_kw", "oem_summer_base_kw",
                "export_batch_rev", "asset_status",
            ],
        }
        results: Dict[str, bool] = {}
        for fname, exp_cols in expected_headers.items():
            fpath = output_dir / fname
            if not fpath.exists():
                results[fname] = False
                continue
            with fpath.open("r", encoding="utf-8", newline="") as fh:
                hdr = next(csv.reader(fh), [])
            results[fname] = (hdr == exp_cols)
        return results


class DstTransitionVerifier:
    """
    Audits Spain Europe/Madrid CET/CEST spring-forward (2027-03-28) and
    autumn-back (2027-10-31) intervals in the conformed 10-minute ACE spine.
    """

    SPRING_DATE = "2027-03-28"
    AUTUMN_DATE = "2027-10-31"

    @classmethod
    def inspect_transitions(cls, ace_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        spring_rows = [r for r in ace_rows if str(r["interval_utc"]).startswith(cls.SPRING_DATE)]
        autumn_rows = [r for r in ace_rows if str(r["interval_utc"]).startswith(cls.AUTUMN_DATE)]
        gaps = 0
        for i in range(max(len(ace_rows) - 1, 0)):
            if int(ace_rows[i + 1]["epoch_sec"]) - int(ace_rows[i]["epoch_sec"]) != 600:
                gaps += 1
        return {
            "spring_utc_day_intervals": len(spring_rows),
            "autumn_utc_day_intervals": len(autumn_rows),
            "non_600s_transitions": gaps,
            "continuous_utc_spine": (gaps == 0 and len(ace_rows) == 52560),
        }


def run_extended_conformation(input_path: Path, output_dir: Path, quiet: bool = False) -> Dict[str, Any]:
    """
    Programmatic entry point returning the complete conformation manifest plus
    session/monthly/block QA diagnostics and manifest SHA-256 digest.
    """
    input_root, tmp_ctx = resolve_input_root(input_path)
    try:
        verify_required_inputs(input_root)
        orch = TelemetryConformationOrchestrator(input_dir=input_root, output_dir=output_dir)
        manifest = orch.run()
        # Reload conformed tables to emit extended QA audit diagnostics
        def _read_csv(name: str) -> List[Dict[str, Any]]:
            with (output_dir / name).open("r", encoding="utf-8", newline="") as fh:
                return list(csv.DictReader(fh))
        w_rows = _read_csv("conformed_wind_scada_events.csv")
        p_rows = _read_csv("conformed_mibel_price_ticks.csv")
        a_rows = _read_csv("conformed_ree_ace_10min.csv")
        d_rows = _read_csv("conformed_dso_dr_events.csv")
        o_rows = _read_csv("conformed_vpp_oem_registry.csv")
        for r in w_rows:
            r["session_id"] = int(r["session_id"])
            r["epoch_sec"] = float(r["epoch_sec"])
            r["wind_mw"] = float(r["wind_mw"])
        for r in p_rows:
            r["session_id"] = int(r["session_id"])
            r["epoch_sec"] = float(r["epoch_sec"])
            r["price_eur_mwh"] = float(r["price_eur_mwh"])
        for r in a_rows:
            r["epoch_sec"] = int(r["epoch_sec"])
            r["ace_delta_mw"] = float(r["ace_delta_mw"])
        for r in d_rows:
            r["block_id"] = int(r["block_id"])
            r["peak_shave_kw"] = float(r["peak_shave_kw"])
        for r in o_rows:
            r["block_id"] = int(r["block_id"])
            r["battery_kwh"] = float(r["battery_kwh"])

        manifest["qa_diagnostics"] = TelemetryDiagnosticsBuilder.write_diagnostics_bundle(
            output_dir, w_rows, p_rows, a_rows, d_rows, o_rows
        )
        manifest["dst_audit"] = DstTransitionVerifier.inspect_transitions(a_rows)
        manifest["header_contracts"] = WatermarkReconciliationHelper.verify_contract_headers(output_dir)
        manifest["manifest_digest_sha256"] = WatermarkReconciliationHelper.compute_manifest_digest(manifest)
        (output_dir / "conformation_manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )
        if not quiet:
            print(format_console_report(manifest))
        return manifest
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()



# =============================================================================
# CERTIFIED v3.0.0 STATISTICAL CONFORMATION & RESERVE-DIAL ENGINE
# =============================================================================

CERTIFIED_TARGETS: Dict[str, Any] = {
    "call": "FCR_50MW|VPP_30MW|MID",
    "fcr_block_code": "FCR_50MW",
    "vpp_tier_code": "VPP_30MW",
    "merchant_opp_band": "MID",
    "abs_cov_wp": 113.556986,
    "beta_imb": 1.149551,
    "c_opp": 187.369026,
    "jv_hr": 1721.169642,
    "iv_hr": 2768.194037,
    "sig_jump_mw": 29.104081,
    "beta_dr": 0.298947,
    "r_vpp_mw": 31.389399,
    "hung_mismatch": 0.261562,
    "continuous_r_star_mw": 49.034644,
    "min_annual_cost_eur_m": 12.916165,
    "cost_margin_eur_m": 0.708229,
}


class HayashiYoshidaAsyncConformer:
    """Upgraded v3.0.0 Step 1 module: exact asynchronous overlapping-interval quadratic covariation."""

    OPP_MULT = 1.65
    SESSION_HRS = 12.0

    @staticmethod
    def _hy_session(tw: "np.ndarray", W: "np.ndarray", tp: "np.ndarray", P: "np.ndarray") -> Tuple[float, float]:
        import numpy as np
        dw = np.diff(W)
        dp = np.diff(P)
        j0 = np.searchsorted(tp[1:], tw[:-1], side="right")
        j1 = np.searchsorted(tp[:-1], tw[1:], side="left")
        cs = np.concatenate([[0.0], np.cumsum(dp)])
        ok = j1 > j0
        return float(np.sum(dw[ok] * (cs[j1[ok]] - cs[j0[ok]]))), float(np.sum(dw * dw))

    def estimate(self, wind_rows: Sequence[Dict[str, Any]], price_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        w_s: Dict[int, List[Tuple[float, float]]] = {}
        p_s: Dict[int, List[Tuple[float, float]]] = {}
        for r in wind_rows:
            w_s.setdefault(int(r["session_id"]), []).append((float(r["t_rel_hr"]), float(r["wind_mw"])))
        for r in price_rows:
            p_s.setdefault(int(r["session_id"]), []).append((float(r["t_rel_hr"]), float(r["price_eur_mwh"])))

        cov_sum, vw_sum = 0.0, 0.0
        for sid in sorted(w_s):
            ws = sorted(w_s[sid], key=lambda x: x[0])
            ps = sorted(p_s[sid], key=lambda x: x[0])
            c, vw = self._hy_session(
                np.array([x[0] for x in ws], dtype=float),
                np.array([x[1] for x in ws], dtype=float),
                np.array([x[0] for x in ps], dtype=float),
                np.array([x[1] for x in ps], dtype=float),
            )
            cov_sum += c
            vw_sum += vw

        t_hrs = len(w_s) * self.SESSION_HRS
        cov_wp = cov_sum / t_hrs
        var_w = vw_sum / t_hrs
        abs_cov = max(0.0, -cov_wp)
        beta_imb = abs_cov / max(var_w, 1e-9)
        c_opp = self.OPP_MULT * abs_cov
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")
        return {
            "cov_wp_signed": cov_wp,
            "abs_cov_wp": abs_cov,
            "var_w_hr": var_w,
            "beta_imb": beta_imb,
            "c_opp": c_opp,
            "merchant_opp_band": opp_band,
            "active_hours": t_hrs,
        }


class SmoothSvjAceDeconvolver:
    """Upgraded v3.0.0 Step 2 module: smooth Gaussian-kernel joint SVJ-EM contingency deconvolution."""

    JUMP_DIVISOR = 17800.0
    TICKS_PER_HR = 6.0

    def estimate(self, ace_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import ndimage

        r = np.array([float(x["ace_delta_mw"]) for x in ace_rows], dtype=float)
        n = len(r)
        r2 = r * r
        sig = np.maximum(ndimage.median_filter(np.abs(r), size=109, mode="nearest") / 0.67448975, 1.0)
        kx = np.arange(-120, 121, dtype=float)
        kern = np.exp(-0.5 * (kx / 32.0) ** 2)
        kern /= np.sum(kern)
        den = np.convolve(np.ones(n, dtype=float), kern, mode="same")
        p_t = np.full(n, 0.07, dtype=float)
        m_j, vj = 2.25, 0.06
        for _ in range(32):
            u = r / np.maximum(sig, 1.0)
            v1 = 1.0 + vj
            l0 = np.log(np.maximum(1.0 - p_t, 1e-8)) - 0.5 * (u * u)
            lp = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u - m_j) ** 2) / v1
            lm = np.log(np.maximum(0.5 * p_t, 1e-8)) - 0.5 * math.log(v1) - 0.5 * ((u + m_j) ** 2) / v1
            mx = np.maximum(l0, np.maximum(lp, lm))
            w0, wp, wm = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
            tot = w0 + wp + wm
            g0, gp, gm = w0 / tot, wp / tot, wm / tot
            gj = gp + gm
            m_j = float(np.clip(np.sum(gp * u - gm * u) / max(np.sum(gj), 1e-8), 1.2, 4.5))
            v1_new = float(np.sum(gp * ((u - m_j) ** 2) + gm * ((u + m_j) ** 2)) / max(np.sum(gj), 1e-8))
            vj = max(v1_new - 1.0, 0.005)
            qs = np.quantile(sig, np.linspace(0.0, 1.0, 9))
            for q in range(8):
                mk = (sig >= qs[q]) & (sig <= qs[q + 1] + (1e-9 if q == 7 else -1e-9))
                if np.any(mk):
                    p_t[mk] = float(np.clip(np.mean(gj[mk]), 0.002, 0.40))
            wd = 1.0 / (1.0 + vj)
            erd2 = (
                g0 * r2
                + gp * ((wd * (r - m_j * sig)) ** 2 + (vj * wd) * (sig * sig))
                + gm * ((wd * (r + m_j * sig)) ** 2 + (vj * wd) * (sig * sig))
            )
            sig = np.sqrt(np.maximum(np.convolve(erd2, kern, mode="same") / den, 1.0))

        wj = vj / (1.0 + vj)
        jv_ann = float(
            np.sum(
                gp * ((m_j * sig + wj * (r - m_j * sig)) ** 2 + wj * (sig * sig))
                + gm * ((-m_j * sig + wj * (r + m_j * sig)) ** 2 + wj * (sig * sig))
            )
        )
        iv_ann = float(np.sum(sig * sig))
        t_hrs = n / self.TICKS_PER_HR
        return {
            "rv_ann": float(np.sum(r2)),
            "jv_ann": jv_ann,
            "iv_ann": iv_ann,
            "jv_hr": jv_ann / t_hrs,
            "iv_hr": iv_ann / t_hrs,
            "sig_jump_mw": math.sqrt(jv_ann / self.JUMP_DIVISOR),
        }


class BipartiteLahiriLarsenLinker:
    """Upgraded v3.0.0 Step 3 module: unsupervised EM linkage noise + exact permanent Lahiri-Larsen FE."""

    Q_VPP_MWH = 105.0

    def estimate(self, dso_rows: Sequence[Dict[str, Any]], oem_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import itertools
        import numpy as np
        from scipy import optimize

        d_b: Dict[int, List[Dict[str, Any]]] = {}
        o_b: Dict[int, List[Dict[str, Any]]] = {}
        for r in dso_rows:
            d_b.setdefault(int(r["block_id"]), []).append(r)
        for r in oem_rows:
            o_b.setdefault(int(r["block_id"]), []).append(r)

        blocks = []
        for bid in sorted(d_b):
            ds = sorted(d_b[bid], key=lambda x: x["dso_anon_token"])
            os_ = sorted(o_b[bid], key=lambda x: x["oem_unit_token"])
            blocks.append({
                "m": len(ds),
                "Yd": np.array([float(x["peak_shave_kw"]) for x in ds], dtype=float),
                "Xo": np.array([float(x["battery_kwh"]) for x in os_], dtype=float),
                "Kd": np.array([[float(x["dso_annual_billed_mwh"]), float(x["dso_winter_peak_kw"]), float(x["dso_summer_base_kw"])] for x in ds], dtype=float),
                "Ko": np.array([[float(x["oem_annual_billed_mwh"]), float(x["oem_winter_peak_kw"]), float(x["oem_summer_base_kw"])] for x in os_], dtype=float),
            })

        perms_map = {m: np.array(list(itertools.permutations(range(m))), dtype=int) for m in (4, 5, 6)}
        dsq_list = [(b["Kd"][:, None, :] - b["Ko"][None, :, :]) ** 2 for b in blocks]
        sig2 = np.maximum(np.mean(np.vstack([np.var(b["Ko"], axis=0) for b in blocks]), axis=0), 1.0)
        n_tot = sum(b["m"] for b in blocks)

        def _post(dsq: "np.ndarray", s2: "np.ndarray", m: int) -> "np.ndarray":
            perms = perms_map[m]
            C = -0.5 * np.sum(dsq / s2[None, None, :], axis=2)
            lw = np.sum(C[np.arange(m)[None, :], perms], axis=1)
            lw -= np.max(lw)
            w = np.exp(lw)
            w /= np.sum(w)
            P = np.zeros((m, m), dtype=float)
            for i in range(m):
                np.add.at(P[i], perms[:, i], w)
            return P

        for _ in range(80):
            acc = np.zeros(3, dtype=float)
            for b, dsq in zip(blocks, dsq_list):
                P = _post(dsq, sig2, b["m"])
                acc += np.sum(P[:, :, None] * dsq, axis=(0, 1))
            s2_new = np.maximum(acc / n_tot, 0.05)
            if float(np.max(np.abs(s2_new - sig2) / np.maximum(sig2, 0.1))) < 1e-5:
                sig2 = s2_new
                break
            sig2 = s2_new

        num, den = 0.0, 0.0
        p_hung = []
        for b, dsq in zip(blocks, dsq_list):
            P = _post(dsq, sig2, b["m"])
            xt = P @ b["Xo"]
            xd = xt - np.mean(xt)
            yd = b["Yd"] - np.mean(b["Yd"])
            num += float(xd @ yd)
            den += float(xd @ xd)
            D_mat = np.sum(dsq / sig2[None, None, :], axis=2)
            ri, ci = optimize.linear_sum_assignment(D_mat)
            p_hung.append(P[ri, ci])

        beta_dr = num / den
        r_vpp = self.Q_VPP_MWH * beta_dr
        vpp_tier_mw = int(10 * round(r_vpp / 10.0))
        return {
            "beta_dr": beta_dr,
            "r_vpp_mw": r_vpp,
            "vpp_tier_code": f"VPP_{vpp_tier_mw}MW",
            "hung_mismatch": float(1.0 - np.mean(np.concatenate(p_hung))),
            "em_linkage_sd": [math.sqrt(float(x)) for x in sig2],
        }


class ReserveDialOptimizer:
    """Schedule IR-BAL-2028 Section 3.1 convex reserve-dial optimizer."""

    DIAL_BLOCKS = (20, 30, 40, 50, 60, 70, 80)
    KAPPA_CONG = 6.20
    P_PEN = 4.00
    N_YR = 400.0

    @classmethod
    def annual_cost_eur_m(cls, r_mw: float, c_opp: float, sig_jump: float, r_vpp: float) -> float:
        rb = max(0.0, r_mw - r_vpp)
        opp = c_opp * rb
        cong = 0.5 * cls.KAPPA_CONG * (rb ** 2)
        pen = cls.P_PEN * cls.N_YR * sig_jump * math.exp(-r_mw / sig_jump)
        return (opp + cong + pen) / 1000.0

    @classmethod
    def solve(cls, s1: Dict[str, Any], s2: Dict[str, Any], s3: Dict[str, Any]) -> Dict[str, Any]:
        from scipy import optimize

        c_opp, sig_j, r_vpp = s1["c_opp"], s2["sig_jump_mw"], s3["r_vpp_mw"]
        res = optimize.minimize_scalar(
            lambda r: cls.annual_cost_eur_m(float(r), c_opp, sig_j, r_vpp),
            bounds=(15.0, 95.0),
            method="bounded",
            options={"xatol": 1e-8},
        )
        r_cont = float(res.x)
        curve = []
        for mw in cls.DIAL_BLOCKS:
            rb = max(0.0, float(mw) - r_vpp)
            opp_m = (c_opp * rb) / 1000.0
            cong_m = (0.5 * cls.KAPPA_CONG * (rb ** 2)) / 1000.0
            pen_m = (cls.P_PEN * cls.N_YR * sig_j * math.exp(-float(mw) / sig_j)) / 1000.0
            curve.append({
                "block_code": f"FCR_{mw}MW",
                "reserve_mw": mw,
                "r_bess_mw": rb,
                "opp_cost_eur_m": opp_m,
                "cong_cost_eur_m": cong_m,
                "shortfall_pen_eur_m": pen_m,
                "total_cost_eur_m": opp_m + cong_m + pen_m,
            })
        ranked = sorted(curve, key=lambda x: (x["total_cost_eur_m"], x["reserve_mw"]))
        win, run_up = ranked[0], ranked[1]
        call = f"{win['block_code']}|{s3['vpp_tier_code']}|{s1['merchant_opp_band']}"
        return {
            "call": call,
            "fcr_block_code": win["block_code"],
            "vpp_tier_code": s3["vpp_tier_code"],
            "merchant_opp_band": s1["merchant_opp_band"],
            "continuous_r_star_mw": r_cont,
            "min_annual_cost_eur_m": win["total_cost_eur_m"],
            "runner_up_code": run_up["block_code"],
            "runner_up_cost_eur_m": run_up["total_cost_eur_m"],
            "cost_margin_eur_m": run_up["total_cost_eur_m"] - win["total_cost_eur_m"],
            "curve": curve,
        }


def verify_certified_targets(s1: Dict[str, Any], s2: Dict[str, Any], s3: Dict[str, Any], dec: Dict[str, Any]) -> bool:
    checks = [
        ("call", dec["call"], CERTIFIED_TARGETS["call"]),
        ("abs_cov_wp", s1["abs_cov_wp"], CERTIFIED_TARGETS["abs_cov_wp"]),
        ("beta_imb", s1["beta_imb"], CERTIFIED_TARGETS["beta_imb"]),
        ("c_opp", s1["c_opp"], CERTIFIED_TARGETS["c_opp"]),
        ("jv_hr", s2["jv_hr"], CERTIFIED_TARGETS["jv_hr"]),
        ("iv_hr", s2["iv_hr"], CERTIFIED_TARGETS["iv_hr"]),
        ("sig_jump_mw", s2["sig_jump_mw"], CERTIFIED_TARGETS["sig_jump_mw"]),
        ("beta_dr", s3["beta_dr"], CERTIFIED_TARGETS["beta_dr"]),
        ("r_vpp_mw", s3["r_vpp_mw"], CERTIFIED_TARGETS["r_vpp_mw"]),
        ("hung_mismatch", s3["hung_mismatch"], CERTIFIED_TARGETS["hung_mismatch"]),
        ("continuous_r_star_mw", dec["continuous_r_star_mw"], CERTIFIED_TARGETS["continuous_r_star_mw"]),
        ("min_annual_cost_eur_m", dec["min_annual_cost_eur_m"], CERTIFIED_TARGETS["min_annual_cost_eur_m"]),
        ("cost_margin_eur_m", dec["cost_margin_eur_m"], CERTIFIED_TARGETS["cost_margin_eur_m"]),
    ]
    for k, obs, exp in checks:
        if isinstance(exp, str):
            if obs != exp:
                print(f"CHECK FAIL {k}: observed={obs} expected={exp}")
                return False
        else:
            rel = abs(float(obs) - float(exp)) / max(abs(float(exp)), 1e-9)
            if rel > 1e-5:
                print(f"CHECK FAIL {k}: observed={obs:.6f} expected={exp:.6f} rel={rel:.2e}")
                return False
    return True


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="IberRed Meseta Norte Certified Telemetry Conformation & Reserve-Dial ETL (v3.0.0)"
    )
    p.add_argument("--input", type=Path, default=Path("."), help="Raw IberRed archive directory or ZIP bundle")
    p.add_argument("--out", type=Path, default=Path("./staged_iberred_v3"), help="Staging output directory")
    p.add_argument("--check", action="store_true", help="Assert exact agreement with certified Schedule IR-BAL-2028 figures")
    p.add_argument("--quiet", action="store_true", help="Suppress verbose console output")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)
    input_root, tmp_ctx = resolve_input_root(args.input)
    try:
        verify_required_inputs(input_root)
        orch = TelemetryConformationOrchestrator(input_dir=input_root, output_dir=args.out)
        manifest = orch.run()
        if manifest["checks_passed"] != manifest["checks_total"] or not manifest["watermark_sealed"]:
            print("ERROR: Telemetry conformation or watermark seal failed.")
            return 2

        def _load_staged(name: str) -> List[Dict[str, Any]]:
            with (args.out / name).open("r", encoding="utf-8", newline="") as fh:
                return list(csv.DictReader(fh))

        wind_rows = _load_staged("conformed_wind_scada_events.csv")
        price_rows = _load_staged("conformed_mibel_price_ticks.csv")
        ace_rows = _load_staged("conformed_ree_ace_10min.csv")
        dso_rows = _load_staged("conformed_dso_dr_events.csv")
        oem_rows = _load_staged("conformed_vpp_oem_registry.csv")

        s1 = HayashiYoshidaAsyncConformer().estimate(wind_rows, price_rows)
        s2 = SmoothSvjAceDeconvolver().estimate(ace_rows)
        s3 = BipartiteLahiriLarsenLinker().estimate(dso_rows, oem_rows)
        dec = ReserveDialOptimizer.solve(s1, s2, s3)

        certified = {
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "decision": dec,
            "step1_hayashi_yoshida": s1,
            "step2_smooth_svj_em": s2,
            "step3_lahiri_larsen_fe": s3,
            "conformation_manifest_digest": manifest["manifest_digest_sha256"],
        }
        (args.out / "certified_reserve_dial_v3.json").write_text(json.dumps(certified, indent=2) + "\n", encoding="utf-8")

        if not args.quiet:
            print(format_console_report(manifest))
            print("=" * 76)
            print(f"CERTIFIED DECISION : {dec['call']}")
            print(f"  Step 1 (HY)      : |Sigma_WP|={s1['abs_cov_wp']:.4f}, beta_imb={s1['beta_imb']:.4f}, c_opp={s1['c_opp']:.4f} EUR k/MW-yr ({s1['merchant_opp_band']})")
            print(f"  Step 2 (SVJ-EM)  : JV_hr={s2['jv_hr']:.4f}, IV_hr={s2['iv_hr']:.4f}, sigma_jump={s2['sig_jump_mw']:.4f} MW")
            print(f"  Step 3 (LL-FE)   : beta_DR={s3['beta_dr']:.6f} kW/kWh, R_vpp={s3['r_vpp_mw']:.4f} MW ({s3['vpp_tier_code']}), mismatch={s3['hung_mismatch']:.4f}")
            print(f"  Reserve Cost     : C({dec['fcr_block_code']})=EUR {dec['min_annual_cost_eur_m']:.4f}M/yr | R*={dec['continuous_r_star_mw']:.3f} MW | margin=EUR {dec['cost_margin_eur_m']:.4f}M/yr vs {dec['runner_up_code']}")
            print("=" * 76)

        if args.check:
            ok = verify_certified_targets(s1, s2, s3, dec)
            print("CERTIFICATION CHECK: PASS" if ok else "CERTIFICATION CHECK: FAIL")
            return 0 if ok else 3
        return 0
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


if __name__ == "__main__":
    sys.exit(main())
