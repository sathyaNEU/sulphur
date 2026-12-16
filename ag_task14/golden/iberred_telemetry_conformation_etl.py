#!/usr/bin/env python3
"""
IberRed Grid Storage and Balancing S.A. -- Telemetry Conformation & Staging ETL
Release: 2.4.0 (Meseta Norte Balancing Hub, Spain / MIBEL / REE)
Maintainer: Magdalena Jover (Telemetry Architecture Lead)
Operating Basis: Schedule IR-BAL-2028, Section 1.2 Conformation Standards

Purpose
-------
Ingests raw archived operational feeds for IberRed's Meseta Norte balancing portfolio
and emits conformed UTC/MW/EUR/kW/kWh staging tables alongside legacy v2.4 staging views:

  1. 15-minute wind-farm SCADA packets (JSONL)       -> conformed_wind_scada_15min.csv
  2. 15-minute MIBEL imbalance settlement (CSV)      -> conformed_mibel_price_15min.csv
  3. 10-minute REE Area Control Error archive (CSV)  -> conformed_ree_ace_10min.csv
  4. DSO substation DR activation ledger (CSV)       -> conformed_dso_dr_events.csv
  5. OEM VPP battery fleet registry (nested JSON)    -> conformed_vpp_oem_registry.csv
  6. Legacy v2.4 staging summaries                   -> legacy_15min_aligned_wind_price.csv,
                                                        legacy_ace_static_flagged.csv,
                                                        legacy_vpp_joined_panel.csv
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
import re
import sqlite3
import statistics
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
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
    "wind_scada_15min_telemetry_2027.jsonl",
    "mibel_imbalance_15min_settlement_2027.csv",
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
    valid_corridors: Dict[str, Dict[str, Any]] = field(default_factory=dict)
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
    """Loads operating corridors, substation master metadata, and batch seals."""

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
            for r in cur.execute("SELECT * FROM operating_corridors ORDER BY corridor_id"):
                ctx.valid_corridors[r["corridor_code"]] = dict(r)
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
# STREAM 1 CONFORMER: 15-MINUTE WIND SCADA JSONL TELEMETRY
# =============================================================================

class WindScada15MinConformer:
    """
    Conforms nested JSONL 15-minute wind-farm SCADA packets into a continuous
    35,040-interval calendar-2027 UTC spine. Applies export-batch revision
    precedence, diagnostic/retracted quarantine, kW->MW scaling, and Madrid
    CET/CEST October autumn DST fold alignment.
    """

    def __init__(self, clock: MadridClockNormalizer) -> None:
        self.clock = clock

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "wind_scada_15min_telemetry_2027.jsonl"
        m = StreamMetrics("wind_scada_15min", src.name)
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

                try:
                    raw_ts = payload.get("interval_ts") or header.get("interval_ts")
                    fold_hint = payload.get("dst_fold", header.get("dst_fold", 0))
                    d_utc, epoch_s = self.clock.parse_to_utc(
                        str(raw_ts), fold_hint=fold_hint, metrics=m, fold_armed=ctx.hierarchy_fold_armed
                    )
                    raw_w = float(payload["wind_output_val"])
                    unit = str(payload.get("power_unit", "MW"))
                    w_mw = UnitScaleConformer.to_mw(raw_w, unit, armed=ctx.unit_scaling_armed, metrics=m)
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                utc_key = self.clock.format_utc(d_utc, subsecond=False)
                batch_id = str(header.get("export_batch_rev", "EXP-2027Q1-R1")).strip()
                seq_num = header.get("gateway_seq", line_no)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)
                corr = str(header.get("corridor_code", "MESETA_NORTE_400KV")).strip()

                rec = {
                    "interval_utc": utc_key,
                    "epoch_sec": int(round(epoch_s)),
                    "wind_mw": round(w_mw, 6),
                    "corridor_code": corr,
                    "export_batch_rev": batch_id,
                    "record_status": status,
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

        out_path = ctx.output_dir / "conformed_wind_scada_15min.csv"
        cols = [
            "tick_idx", "interval_utc", "epoch_sec", "wind_mw",
            "corridor_code", "export_batch_rev", "record_status",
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
            m.control_sum = sum(r["wind_mw"] for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# STREAM 2 CONFORMER: 15-MINUTE MIBEL IMBALANCE SETTLEMENT CSV
# =============================================================================

class MibelPrice15MinConformer:
    """
    Conforms raw 15-minute MIBEL ES_MIBEL imbalance clearing price records
    into a continuous 35,040-interval calendar-2027 UTC spine. Resolves
    cEUR/MWh to EUR/MWh scaling, export-batch revisions, retracted tombstones,
    and Europe/Madrid CET/CEST timestamps.
    """

    def __init__(self, clock: MadridClockNormalizer) -> None:
        self.clock = clock

    def run(self, ctx: ConformationContext) -> List[Dict[str, Any]]:
        src = ctx.input_dir / "mibel_imbalance_15min_settlement_2027.csv"
        m = StreamMetrics("mibel_imbalance_15min", src.name)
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

                status = str(row.get("settlement_status", "SETTLED")).strip().upper()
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

                utc_key = self.clock.format_utc(d_utc, subsecond=False)
                batch_id = str(row.get("export_batch_rev", "EXP-2027Q1-R1")).strip()
                seq_num = row.get("feed_seq", row_no)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "interval_utc": utc_key,
                    "epoch_sec": int(round(epoch_s)),
                    "price_eur_mwh": round(p_eur, 6),
                    "export_batch_rev": batch_id,
                    "settlement_status": status,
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

        out_path = ctx.output_dir / "conformed_mibel_price_15min.csv"
        cols = [
            "tick_idx", "interval_utc", "epoch_sec", "price_eur_mwh",
            "export_batch_rev", "settlement_status",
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
# STREAM 4 CONFORMER: DSO SUBSTATION PEAK-SHAVING ACTIVATIONS CSV
# =============================================================================

class DsoDrEventsConformer:
    """
    Conforms DSO substation peak-shaving dispatch activations across the 48
    Meseta Norte substations (480 active DER units x 10 events = 4,800 rows).
    Deduplicates amended billing/telemetry exports, quarantines retracted and
    diagnostic rows, aligns timestamps to UTC, and converts W->kW cleanly.
    """

    def __init__(self, clock: MadridClockNormalizer) -> None:
        self.clock = clock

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
                    d_utc, _ = self.clock.parse_to_utc(
                        row["event_ts"],
                        fold_hint=row.get("dst_fold", 0),
                        metrics=m,
                        fold_armed=ctx.hierarchy_fold_armed,
                    )
                    y_kw = UnitScaleConformer.to_kw(
                        float(row["peak_shave_response_val"]),
                        row.get("response_unit", "KW"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                    soc_frac = float(row["pre_event_soc_frac"])
                    load_ratio = float(row["feeder_load_ratio"])
                    temp_c = float(row["transformer_temp_c"])
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                event_id = str(row["event_id"]).strip()
                unit_id = str(row["unit_id"]).strip()
                batch_id = str(row.get("export_batch_rev", "EXP-2027Q4-R1")).strip()
                seq_num = row.get("ledger_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)
                sub_meta = ctx.valid_substations[sub_code]

                rec = {
                    "event_id": event_id,
                    "unit_id": unit_id,
                    "substation_id": int(sub_meta["substation_id"]),
                    "substation_code": sub_code,
                    "corridor_code": str(sub_meta["corridor_code"]),
                    "event_utc": self.clock.format_utc(d_utc, subsecond=False),
                    "peak_shave_kw": round(y_kw, 6),
                    "pre_event_soc_frac": round(soc_frac, 6),
                    "feeder_load_ratio": round(load_ratio, 6),
                    "transformer_temp_c": round(temp_c, 4),
                    "export_batch_rev": batch_id,
                    "audit_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(event_id)
                    if prev is None:
                        by_key[event_id] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[event_id] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["substation_id"], r["unit_id"], r["event_id"]))

        out_path = ctx.output_dir / "conformed_dso_dr_events.csv"
        cols = [
            "event_id", "unit_id", "substation_id", "substation_code", "corridor_code",
            "event_utc", "peak_shave_kw", "pre_event_soc_frac",
            "feeder_load_ratio", "transformer_temp_c", "export_batch_rev", "audit_status",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

        m.conformed_records = len(rows)
        m.output_file = out_path.name
        m.output_sha256 = sha256_file(out_path)
        if rows:
            m.min_utc = min(r["event_utc"] for r in rows)
            m.max_utc = max(r["event_utc"] for r in rows)
            m.control_sum = sum(r["peak_shave_kw"] for r in rows)
        ctx.metrics[m.stream_name] = m
        return rows


# =============================================================================
# STREAM 5 CONFORMER: NESTED OEM VPP BATTERY REGISTRY JSON
# =============================================================================

class VppOemRegistryConformer:
    """
    Flattens nested JSON OEM residential/C&I battery registry exports across
    the 48 Meseta Norte substations. Prunes `PORTFOLIO_ROLLUP` and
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
            sub_meta = ctx.valid_substations[sub_code]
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
                fw = node.get("inverter_profile", {})
                try:
                    cap_kwh = UnitScaleConformer.to_kwh(
                        float(spec["installed_capacity_val"]),
                        spec.get("capacity_unit", "KWH"),
                        armed=ctx.unit_scaling_armed,
                        metrics=m,
                    )
                    rated_kw = float(fw.get("rated_inverter_kw", round(cap_kwh * 0.55, 3)))
                except (KeyError, TypeError, ValueError):
                    m.malformed_dropped += 1
                    continue

                unit_id = str(node["unit_id"]).strip()
                batch_id = str(node.get("export_batch_rev", "EXP-2027Q4-R1")).strip()
                seq_num = node.get("registry_seq", 0)
                rank = ExportBatchRanker.parse_rank(batch_id, seq_num)

                rec = {
                    "unit_id": unit_id,
                    "substation_id": int(sub_meta["substation_id"]),
                    "substation_code": sub_code,
                    "corridor_code": str(sub_meta["corridor_code"]),
                    "battery_kwh": round(cap_kwh, 6),
                    "rated_inverter_kw": round(rated_kw, 4),
                    "chemistry": str(spec.get("chemistry", "LFP")),
                    "export_batch_rev": batch_id,
                    "asset_status": status,
                }

                if ctx.revision_dedup_armed:
                    prev = by_key.get(unit_id)
                    if prev is None:
                        by_key[unit_id] = (rank, rec)
                    else:
                        m.superseded_duplicates += 1
                        if rank > prev[0]:
                            by_key[unit_id] = (rank, rec)
                else:
                    unkeyed_rows.append(rec)

        rows = [item[1] for item in by_key.values()] if ctx.revision_dedup_armed else unkeyed_rows
        rows.sort(key=lambda r: (r["substation_id"], r["unit_id"]))

        out_path = ctx.output_dir / "conformed_vpp_oem_registry.csv"
        cols = [
            "unit_id", "substation_id", "substation_code", "corridor_code",
            "battery_kwh", "rated_inverter_kw", "chemistry",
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

class LegacyWindPriceOlsStager:
    """
    Legacy v2.4 Stage-A staging module: joins conformed 15-minute wind-SCADA
    and MIBEL imbalance settlement series on their UTC interval timestamp,
    computes contemporaneous OLS and 15-minute first-difference price slopes,
    and writes legacy_15min_aligned_wind_price.csv.
    """

    DT_HR = 0.25

    def run(
        self,
        ctx: ConformationContext,
        wind_rows: List[Dict[str, Any]],
        price_rows: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        p_map = {r["interval_utc"]: r["price_eur_mwh"] for r in price_rows}
        aligned: List[Tuple[str, float, float]] = []
        for r in wind_rows:
            ts = r["interval_utc"]
            if ts in p_map:
                aligned.append((ts, r["wind_mw"], p_map[ts]))

        ws: List[float] = [x[1] for x in aligned]
        ps: List[float] = [x[2] for x in aligned]
        dws: List[float] = []
        dps: List[float] = []
        preview: List[Dict[str, Any]] = []
        for i in range(1, len(aligned)):
            dw = aligned[i][1] - aligned[i - 1][1]
            dp = aligned[i][2] - aligned[i - 1][2]
            dws.append(dw)
            dps.append(dp)
            if i <= 384:
                preview.append({
                    "interval_utc": aligned[i][0],
                    "wind_mw": round(aligned[i][1], 6),
                    "price_eur_mwh": round(aligned[i][2], 6),
                    "d_wind_mw": round(dw, 6),
                    "d_price_eur_mwh": round(dp, 6),
                })

        n_lvl = len(ws)
        if n_lvl > 1:
            mw_l = sum(ws) / n_lvl
            mp_l = sum(ps) / n_lvl
            cov_lvl = sum((a - mw_l) * (b - mp_l) for a, b in zip(ws, ps))
            var_lvl = sum((a - mw_l) ** 2 for a in ws)
            ols_slope = cov_lvl / max(var_lvl, 1e-9)
            ols_int = mp_l - ols_slope * mw_l
            ols_res = [b - (ols_int + ols_slope * a) for a, b in zip(ws, ps)]
            ols_resid_sd = math.sqrt(sum(e * e for e in ols_res) / max(n_lvl - 1, 1))
        else:
            ols_slope = 0.0
            ols_resid_sd = 0.0

        n_d = len(dws)
        if n_d > 1:
            mw_d = sum(dws) / n_d
            mp_d = sum(dps) / n_d
            cov_d = sum((a - mw_d) * (b - mp_d) for a, b in zip(dws, dps))
            var_d = sum((a - mw_d) ** 2 for a in dws)
            diff15_slope = cov_d / max(var_d, 1e-9)
            diff15_res = [(b - mp_d) - diff15_slope * (a - mw_d) for a, b in zip(dws, dps)]
            diff15_resid_sd = math.sqrt(sum(e * e for e in diff15_res) / max(n_d - 1, 1))
        else:
            diff15_slope = 0.0
            diff15_resid_sd = 0.0

        out_path = ctx.output_dir / "legacy_15min_aligned_wind_price.csv"
        cols = ["interval_utc", "wind_mw", "price_eur_mwh", "d_wind_mw", "d_price_eur_mwh"]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(preview)

        summary = {
            "grid_step_hr": self.DT_HR,
            "method": "contemporaneous_ols_and_15min_diff",
            "aligned_intervals": len(aligned),
            "ols_price_slope_eur_per_mw": round(ols_slope, 6),
            "ols_resid_sd_eur_mwh": round(ols_resid_sd, 6),
            "diff15_slope_eur_per_mw": round(diff15_slope, 6),
            "diff15_resid_sd_eur_mwh": round(diff15_resid_sd, 6),
            "preview_file": out_path.name,
        }
        ctx.legacy_summaries["wind_price_ols_v24"] = summary
        return summary


class LegacyAceStaticTagger:
    """
    Legacy v2.4 Stage-B staging module: flags candidate discrete ACE excursions
    using a global static 3.5 * SD alarm threshold and emits
    legacy_ace_static_flagged.csv.
    """

    SD_MULTIPLIER = 3.5

    def run(self, ctx: ConformationContext, ace_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
        vals = [r["ace_delta_mw"] for r in ace_rows]
        n = len(vals)
        mu = sum(vals) / max(n, 1)
        sd_glob = math.sqrt(sum((v - mu) ** 2 for v in vals) / max(n, 1)) if n > 0 else 1.0
        thresh_mw = self.SD_MULTIPLIER * sd_glob

        flagged_count = 0
        flagged_sq_sum = 0.0
        total_sq_sum = 0.0
        flagged_rows: List[Dict[str, Any]] = []

        for r in ace_rows:
            v = r["ace_delta_mw"]
            total_sq_sum += v * v
            if abs(v) > thresh_mw:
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
            "method": "static_global_sd_threshold",
            "sd_multiplier": self.SD_MULTIPLIER,
            "global_sd_mw": round(sd_glob, 6),
            "static_alarm_threshold_mw": round(thresh_mw, 6),
            "flagged_intervals": flagged_count,
            "flagged_variance_per_hr": round(flagged_sq_sum / t_hrs, 6),
            "total_ace_variance_per_hr": round(total_sq_sum / t_hrs, 6),
            "flagged_file": out_path.name,
        }
        ctx.legacy_summaries["ace_static_tagger_v24"] = summary
        return summary


class LegacyVppOlsJoiner:
    """
    Legacy v2.4 Stage-C staging module: joins conformed DSO peak-shaving
    activations to conformed OEM battery capacities by unit_id, computes
    pooled univariate OLS slope peak_shave_kw ~ battery_kwh, and emits
    legacy_vpp_joined_panel.csv.
    """

    def run(
        self,
        ctx: ConformationContext,
        dso_rows: List[Dict[str, Any]],
        oem_rows: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        oem_map = {r["unit_id"]: r for r in oem_rows}
        joined: List[Dict[str, Any]] = []
        xs: List[float] = []
        ys: List[float] = []

        for d_rec in dso_rows:
            o_rec = oem_map.get(d_rec["unit_id"])
            if o_rec is None:
                continue
            xk = o_rec["battery_kwh"]
            yk = d_rec["peak_shave_kw"]
            xs.append(xk)
            ys.append(yk)
            joined.append({
                "event_id": d_rec["event_id"],
                "unit_id": d_rec["unit_id"],
                "substation_code": d_rec["substation_code"],
                "corridor_code": d_rec["corridor_code"],
                "battery_kwh": xk,
                "peak_shave_kw": yk,
                "pre_event_soc_frac": d_rec["pre_event_soc_frac"],
                "feeder_load_ratio": d_rec["feeder_load_ratio"],
                "transformer_temp_c": d_rec["transformer_temp_c"],
            })

        n = len(xs)
        if n > 1:
            mx = sum(xs) / n
            my = sum(ys) / n
            num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
            den = sum((x - mx) ** 2 for x in xs)
            slope = num / max(den, 1e-9)
        else:
            slope = 0.0

        out_path = ctx.output_dir / "legacy_vpp_joined_panel.csv"
        cols = [
            "event_id", "unit_id", "substation_code", "corridor_code",
            "battery_kwh", "peak_shave_kw", "pre_event_soc_frac",
            "feeder_load_ratio", "transformer_temp_c",
        ]
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(joined)

        summary = {
            "method": "pooled_univariate_ols_join",
            "events_joined": n,
            "unique_units_joined": len({r["unit_id"] for r in joined}),
            "univariate_ols_slope_kw_per_kwh": round(slope, 6),
            "joined_file": out_path.name,
        }
        ctx.legacy_summaries["vpp_ols_joiner_v24"] = summary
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

        # V01: Full-year 15-min wind & MIBEL chronological coverage
        w_mono = all(
            wind_rows[i]["epoch_sec"] <= wind_rows[i + 1]["epoch_sec"]
            for i in range(max(len(wind_rows) - 1, 0))
        )
        p_mono = all(
            price_rows[i]["epoch_sec"] <= price_rows[i + 1]["epoch_sec"]
            for i in range(max(len(price_rows) - 1, 0))
        )
        checks.append(CheckResult(
            check_id="V01",
            title="Full-year 15-minute wind-SCADA and MIBEL timeline monotonicity",
            passed=(w_mono and p_mono and len(wind_rows) >= 35040 and len(price_rows) >= 35040),
            observed=f"wind={len(wind_rows)} (mono={w_mono}), price={len(price_rows)} (mono={p_mono})",
            expected=">=35040 monotonic rows each",
        ))

        # V02: Finite numeric conformity on wind MW and MIBEL prices
        bad_wp = sum(
            1 for r in wind_rows if not math.isfinite(r["wind_mw"])
        ) + sum(
            1 for r in price_rows if not math.isfinite(r["price_eur_mwh"])
        )
        checks.append(CheckResult(
            check_id="V02",
            title="Finite numeric conformity on 15-minute wind and MIBEL streams",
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

        # V04: Substation coverage parity between DSO ledger and OEM registry
        dso_subs = {r["substation_code"] for r in dso_rows}
        oem_subs = {r["substation_code"] for r in oem_rows}
        checks.append(CheckResult(
            check_id="V04",
            title="Substation presence parity across DSO activations and OEM registry",
            passed=(len(dso_subs) == 48 and dso_subs == oem_subs),
            observed=f"dso_subs={len(dso_subs)}, oem_subs={len(oem_subs)}",
            expected="48 matched substations",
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
            passed=(len(ctx.calendar_dates) == 365 and len(ctx.valid_substations) == 48),
            observed=f"cal_days={len(ctx.calendar_dates)}, substations={len(ctx.valid_substations)}",
            expected="365 days, 48 substations",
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
        self.wind_conf = WindScada15MinConformer(self.clock)
        self.price_conf = MibelPrice15MinConformer(self.clock)
        self.ace_conf = ReeAceTelemetryConformer(self.clock)
        self.dso_conf = DsoDrEventsConformer(self.clock)
        self.oem_conf = VppOemRegistryConformer()
        self.legacy_wp_ols = LegacyWindPriceOlsStager()
        self.legacy_ace = LegacyAceStaticTagger()
        self.legacy_vpp = LegacyVppOlsJoiner()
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
        if not ctx.valid_corridors or not ctx.valid_substations:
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

        self.legacy_wp_ols.run(ctx, wind_rows, price_rows)
        self.legacy_ace.run(ctx, ace_rows)
        self.legacy_vpp.run(ctx, dso_rows, oem_rows)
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
            "dst_audit": DstTransitionVerifier.inspect_transitions(ace_rows, wind_rows, price_rows),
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
        "-" * 78,
    ]
    for sname, s in manifest["streams"].items():
        lines.append(
            f"  {sname:22s} | raw={s['raw_records']:6d} -> conformed={s['conformed_records']:6d} "
            f"| dup={s['superseded_duplicates']:4d} quar={s['quarantined_status']:4d} "
            f"unit={s['unit_conversions']:5d} fold={s['dst_fold_alignments']:3d} "
            f"pruned={s['parent_rollups_pruned']:3d}"
        )
    lines.append("-" * 78)
    ls = manifest["legacy_v24_staging_summaries"]
    lines.append(
        f"  Legacy v2.4 Wind OLS   : ols_slope={ls['wind_price_ols_v24']['ols_price_slope_eur_per_mw']:.6f}, "
        f"diff15_slope={ls['wind_price_ols_v24']['diff15_slope_eur_per_mw']:.6f} EUR/MWh per MW"
    )
    lines.append(
        f"  Legacy v2.4 Static 3.5SD: thresh={ls['ace_static_tagger_v24']['static_alarm_threshold_mw']:.2f} MW, "
        f"flagged={ls['ace_static_tagger_v24']['flagged_intervals']}, "
        f"flagged_var_hr={ls['ace_static_tagger_v24']['flagged_variance_per_hr']:.2f}"
    )
    lines.append(
        f"  Legacy v2.4 Pooled OLS : events={ls['vpp_ols_joiner_v24']['events_joined']}, "
        f"slope={ls['vpp_ols_joiner_v24']['univariate_ols_slope_kw_per_kwh']:.6f} kW/kWh"
    )
    return "\n".join(lines)


# =============================================================================
# PRODUCTION PROTOCOL SCHEMA REGISTRY & TELEMETRY AUDIT EXTENSIONS
# =============================================================================

STREAM_SCHEMA_CONTRACTS: Dict[str, Dict[str, Any]] = {
    "wind_scada_15min": {
        "file": "wind_scada_15min_telemetry_2027.jsonl",
        "format": "jsonl",
        "primary_key": "interval_utc",
        "canonical_units": {"wind_mw": "MW"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "Europe/Madrid CET/CEST fold -> UTC (15-min spine)",
        "revision_policy": "max(export_batch_rev, gateway_seq)",
    },
    "mibel_imbalance_15min": {
        "file": "mibel_imbalance_15min_settlement_2027.csv",
        "format": "csv",
        "primary_key": "interval_utc",
        "canonical_units": {"price_eur_mwh": "EUR/MWh"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "Europe/Madrid CET/CEST fold -> UTC (15-min spine)",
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
        "primary_key": "event_id",
        "canonical_units": {"peak_shave_kw": "kW", "transformer_temp_c": "degC"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "timezone_policy": "Europe/Madrid -> UTC",
        "revision_policy": "max(export_batch_rev, ledger_seq)",
    },
    "vpp_oem_registry": {
        "file": "vpp_oem_battery_registry_2027.json",
        "format": "json",
        "primary_key": "unit_id",
        "canonical_units": {"battery_kwh": "kWh", "rated_inverter_kw": "kW"},
        "allowed_statuses": sorted(ACTIVE_STATUSES),
        "quarantine_statuses": sorted(QUARANTINE_STATUSES),
        "hierarchy_policy": "prune PORTFOLIO_ROLLUP/SUBSTATION_SUMMARY, retain DER_UNIT_LEAF",
        "revision_policy": "max(export_batch_rev, registry_seq)",
    },
}


@dataclass
class MonthlyWindPriceProfile:
    """Monthly 15-minute wind and MIBEL imbalance price summary for SCADA QA."""
    year_month: str
    intervals: int
    wind_mean_mw: float
    wind_std_mw: float
    price_mean_eur: float
    price_std_eur: float
    wind_min_mw: float
    wind_max_mw: float
    price_min_eur: float
    price_max_eur: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "year_month": self.year_month,
            "intervals": self.intervals,
            "wind_mean_mw": round(self.wind_mean_mw, 4),
            "wind_std_mw": round(self.wind_std_mw, 4),
            "price_mean_eur": round(self.price_mean_eur, 4),
            "price_std_eur": round(self.price_std_eur, 4),
            "wind_min_mw": round(self.wind_min_mw, 3),
            "wind_max_mw": round(self.wind_max_mw, 3),
            "price_min_eur": round(self.price_min_eur, 3),
            "price_max_eur": round(self.price_max_eur, 3),
        }


@dataclass
class SubstationActivityProfile:
    """Per-substation DER asset count and peak-shaving event summary."""
    substation_id: int
    substation_code: str
    corridor_code: str
    oem_units: int
    dso_events: int
    mean_peak_shave_kw: float
    mean_battery_kwh: float
    mean_feeder_load_ratio: float
    mean_temp_c: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "substation_id": self.substation_id,
            "substation_code": self.substation_code,
            "corridor_code": self.corridor_code,
            "oem_units": self.oem_units,
            "dso_events": self.dso_events,
            "mean_peak_shave_kw": round(self.mean_peak_shave_kw, 4),
            "mean_battery_kwh": round(self.mean_battery_kwh, 4),
            "mean_feeder_load_ratio": round(self.mean_feeder_load_ratio, 4),
            "mean_temp_c": round(self.mean_temp_c, 3),
        }


class TelemetryDiagnosticsBuilder:
    """
    Produces granular operational QA tables (monthly wind/price moments,
    monthly ACE descriptive moments, and substation event/fleet parity ledgers)
    for IberRed telemetry engineering review.
    """

    @staticmethod
    def build_monthly_wind_price(
        wind_rows: Sequence[Dict[str, Any]],
        price_rows: Sequence[Dict[str, Any]],
    ) -> List[MonthlyWindPriceProfile]:
        p_map = {str(r["interval_utc"]): float(r["price_eur_mwh"]) for r in price_rows}
        buckets: Dict[str, List[Tuple[float, float]]] = {}
        for r in wind_rows:
            ts = str(r["interval_utc"])
            if ts in p_map:
                buckets.setdefault(ts[:7], []).append((float(r["wind_mw"]), p_map[ts]))

        out: List[MonthlyWindPriceProfile] = []
        for ym in sorted(buckets.keys()):
            pairs = buckets[ym]
            ws = [a for a, _ in pairs]
            ps = [b for _, b in pairs]
            n = len(pairs)
            mw = sum(ws) / max(n, 1)
            mp = sum(ps) / max(n, 1)
            sw = math.sqrt(sum((x - mw) ** 2 for x in ws) / max(n, 1))
            sp = math.sqrt(sum((x - mp) ** 2 for x in ps) / max(n, 1))
            out.append(MonthlyWindPriceProfile(
                year_month=ym,
                intervals=n,
                wind_mean_mw=mw,
                wind_std_mw=sw,
                price_mean_eur=mp,
                price_std_eur=sp,
                wind_min_mw=min(ws),
                wind_max_mw=max(ws),
                price_min_eur=min(ps),
                price_max_eur=max(ps),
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
    def build_substation_profiles(
        dso_rows: Sequence[Dict[str, Any]],
        oem_rows: Sequence[Dict[str, Any]],
    ) -> List[SubstationActivityProfile]:
        d_grp: Dict[int, List[Dict[str, Any]]] = {}
        o_grp: Dict[int, List[Dict[str, Any]]] = {}
        for r in dso_rows:
            d_grp.setdefault(int(r["substation_id"]), []).append(r)
        for r in oem_rows:
            o_grp.setdefault(int(r["substation_id"]), []).append(r)
        profiles: List[SubstationActivityProfile] = []
        for sid in sorted(set(d_grp.keys()) | set(o_grp.keys())):
            dr = d_grp.get(sid, [])
            orr = o_grp.get(sid, [])
            sub = str(dr[0]["substation_code"]) if dr else (str(orr[0]["substation_code"]) if orr else "")
            corr = str(dr[0]["corridor_code"]) if dr else (str(orr[0]["corridor_code"]) if orr else "")
            d_mean = sum(float(x["peak_shave_kw"]) for x in dr) / max(len(dr), 1)
            o_mean = sum(float(x["battery_kwh"]) for x in orr) / max(len(orr), 1)
            l_mean = sum(float(x["feeder_load_ratio"]) for x in dr) / max(len(dr), 1)
            t_mean = sum(float(x["transformer_temp_c"]) for x in dr) / max(len(dr), 1)
            profiles.append(SubstationActivityProfile(
                substation_id=sid,
                substation_code=sub,
                corridor_code=corr,
                oem_units=len(orr),
                dso_events=len(dr),
                mean_peak_shave_kw=d_mean,
                mean_battery_kwh=o_mean,
                mean_feeder_load_ratio=l_mean,
                mean_temp_c=t_mean,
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
        wp_prof = cls.build_monthly_wind_price(wind_rows, price_rows)
        ace_mon = cls.build_monthly_ace_stats(ace_rows)
        sub_prof = cls.build_substation_profiles(dso_rows, oem_rows)

        wp_path = output_dir / "qa_monthly_wind_price_profile.csv"
        with wp_path.open("w", encoding="utf-8", newline="") as fh:
            cols = list(wp_prof[0].to_dict().keys()) if wp_prof else ["year_month"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for sp in wp_prof:
                w.writerow(sp.to_dict())

        ace_path = output_dir / "qa_monthly_ace_profile.csv"
        with ace_path.open("w", encoding="utf-8", newline="") as fh:
            cols = list(ace_mon[0].keys()) if ace_mon else ["year_month"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(ace_mon)

        sub_path = output_dir / "qa_substation_fleet_parity.csv"
        with sub_path.open("w", encoding="utf-8", newline="") as fh:
            cols = list(sub_prof[0].to_dict().keys()) if sub_prof else ["substation_id"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for bp in sub_prof:
                w.writerow(bp.to_dict())

        return {
            "monthly_wind_price_buckets": len(wp_prof),
            "monthly_ace_buckets": len(ace_mon),
            "substations_audited": len(sub_prof),
            "qa_files": [wp_path.name, ace_path.name, sub_path.name],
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
            "conformed_wind_scada_15min.csv": [
                "tick_idx", "interval_utc", "epoch_sec", "wind_mw",
                "corridor_code", "export_batch_rev", "record_status",
            ],
            "conformed_mibel_price_15min.csv": [
                "tick_idx", "interval_utc", "epoch_sec", "price_eur_mwh",
                "export_batch_rev", "settlement_status",
            ],
            "conformed_ree_ace_10min.csv": [
                "tick_idx", "interval_utc", "epoch_sec", "ace_delta_mw",
                "freq_dev_mhz", "corridor_wind_mw", "export_batch_rev", "packet_status",
            ],
            "conformed_dso_dr_events.csv": [
                "event_id", "unit_id", "substation_id", "substation_code", "corridor_code",
                "event_utc", "peak_shave_kw", "pre_event_soc_frac",
                "feeder_load_ratio", "transformer_temp_c", "export_batch_rev", "audit_status",
            ],
            "conformed_vpp_oem_registry.csv": [
                "unit_id", "substation_id", "substation_code", "corridor_code",
                "battery_kwh", "rated_inverter_kw", "chemistry",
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
    autumn-back (2027-10-31) intervals across both the 10-minute ACE spine
    and the 15-minute wind/MIBEL timelines.
    """

    SPRING_DATE = "2027-03-28"
    AUTUMN_DATE = "2027-10-31"

    @classmethod
    def inspect_transitions(
        cls,
        ace_rows: Sequence[Dict[str, Any]],
        wind_rows: Optional[Sequence[Dict[str, Any]]] = None,
        price_rows: Optional[Sequence[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        spring_rows = [r for r in ace_rows if str(r["interval_utc"]).startswith(cls.SPRING_DATE)]
        autumn_rows = [r for r in ace_rows if str(r["interval_utc"]).startswith(cls.AUTUMN_DATE)]
        gaps_ace = 0
        for i in range(max(len(ace_rows) - 1, 0)):
            if int(ace_rows[i + 1]["epoch_sec"]) - int(ace_rows[i]["epoch_sec"]) != 600:
                gaps_ace += 1
        gaps_wind = 0
        if wind_rows is not None:
            for i in range(max(len(wind_rows) - 1, 0)):
                if int(wind_rows[i + 1]["epoch_sec"]) - int(wind_rows[i]["epoch_sec"]) != 900:
                    gaps_wind += 1
        gaps_price = 0
        if price_rows is not None:
            for i in range(max(len(price_rows) - 1, 0)):
                if int(price_rows[i + 1]["epoch_sec"]) - int(price_rows[i]["epoch_sec"]) != 900:
                    gaps_price += 1
        return {
            "spring_utc_day_intervals": len(spring_rows),
            "autumn_utc_day_intervals": len(autumn_rows),
            "non_600s_ace_transitions": gaps_ace,
            "non_900s_wind_transitions": gaps_wind,
            "non_900s_price_transitions": gaps_price,
            "continuous_utc_spine": (
                gaps_ace == 0 and len(ace_rows) == 52560
                and (wind_rows is None or (gaps_wind == 0 and len(wind_rows) == 35040))
                and (price_rows is None or (gaps_price == 0 and len(price_rows) == 35040))
            ),
        }


class ConformationSchemaValidator:
    """
    Production schema & domain-range validation utilities invoked during
    quarterly Meseta Norte release audits to verify column types, status
    domains, unit flags, and UTC bounds on staged operational tables.
    """

    @staticmethod
    def validate_utc_range(rows: Sequence[Dict[str, Any]], ts_field: str) -> Dict[str, Any]:
        if not rows:
            return {"valid": False, "count": 0, "min_ts": "", "max_ts": ""}
        ts_vals = [str(r.get(ts_field, "")) for r in rows]
        lo, hi = min(ts_vals), max(ts_vals)
        in_2027 = lo.startswith("2027-01-01") and hi.startswith("2027-12-31")
        return {"valid": in_2027, "count": len(rows), "min_ts": lo, "max_ts": hi}

    @staticmethod
    def summarize_numeric_bounds(rows: Sequence[Dict[str, Any]], num_field: str) -> Dict[str, float]:
        vals = [float(r[num_field]) for r in rows if num_field in r]
        if not vals:
            return {"count": 0.0, "min": 0.0, "median": 0.0, "max": 0.0, "mean": 0.0}
        return {
            "count": float(len(vals)),
            "min": round(min(vals), 6),
            "median": round(statistics.median(vals), 6),
            "max": round(max(vals), 6),
            "mean": round(sum(vals) / len(vals), 6),
        }

    @staticmethod
    def verify_unit_join_coverage(
        dso_rows: Sequence[Dict[str, Any]],
        oem_rows: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        oem_ids = {str(r["unit_id"]) for r in oem_rows}
        dso_ids = {str(r["unit_id"]) for r in dso_rows}
        orphan_events = sum(1 for r in dso_rows if str(r["unit_id"]) not in oem_ids)
        return {
            "oem_units": len(oem_ids),
            "dso_unique_units": len(dso_ids),
            "orphan_dso_events": orphan_events,
            "full_join_coverage": (orphan_events == 0 and len(oem_ids) == len(dso_ids) and len(oem_ids) > 0),
        }


def run_extended_conformation(input_path: Path, output_dir: Path, quiet: bool = False) -> Dict[str, Any]:
    """
    Programmatic entry point returning the complete conformation manifest plus
    monthly wind/price, ACE, and substation parity QA diagnostics.
    """
    input_root, tmp_ctx = resolve_input_root(input_path)
    try:
        verify_required_inputs(input_root)
        orch = TelemetryConformationOrchestrator(input_dir=input_root, output_dir=output_dir)
        manifest = orch.run()

        def _read_csv(name: str) -> List[Dict[str, Any]]:
            with (output_dir / name).open("r", encoding="utf-8", newline="") as fh:
                return list(csv.DictReader(fh))

        w_rows = _read_csv("conformed_wind_scada_15min.csv")
        p_rows = _read_csv("conformed_mibel_price_15min.csv")
        a_rows = _read_csv("conformed_ree_ace_10min.csv")
        d_rows = _read_csv("conformed_dso_dr_events.csv")
        o_rows = _read_csv("conformed_vpp_oem_registry.csv")
        for r in w_rows:
            r["epoch_sec"] = int(r["epoch_sec"])
            r["wind_mw"] = float(r["wind_mw"])
        for r in p_rows:
            r["epoch_sec"] = int(r["epoch_sec"])
            r["price_eur_mwh"] = float(r["price_eur_mwh"])
        for r in a_rows:
            r["epoch_sec"] = int(r["epoch_sec"])
            r["ace_delta_mw"] = float(r["ace_delta_mw"])
        for r in d_rows:
            r["substation_id"] = int(r["substation_id"])
            r["peak_shave_kw"] = float(r["peak_shave_kw"])
            r["feeder_load_ratio"] = float(r["feeder_load_ratio"])
            r["transformer_temp_c"] = float(r["transformer_temp_c"])
        for r in o_rows:
            r["substation_id"] = int(r["substation_id"])
            r["battery_kwh"] = float(r["battery_kwh"])

        manifest["qa_diagnostics"] = TelemetryDiagnosticsBuilder.write_diagnostics_bundle(
            output_dir, w_rows, p_rows, a_rows, d_rows, o_rows
        )
        manifest["join_audit"] = ConformationSchemaValidator.verify_unit_join_coverage(d_rows, o_rows)
        manifest["dst_audit"] = DstTransitionVerifier.inspect_transitions(a_rows, w_rows, p_rows)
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
    "rho": -0.917340,
    "sig_c": 0.776607,
    "c_opp": 194.151820,
    "jv_hr": 1865.664142,
    "iv_hr": 3213.364541,
    "sig_jump_mw": 29.722335,
    "beta_dr": 0.305474,
    "r_vpp_mw": 32.074801,
    "feeder_bind_rate": 0.651798,
    "continuous_r_star_mw": 49.523914,
    "min_annual_cost_eur_m": 13.319630,
    "cost_margin_eur_m": 0.794151,
}


class CorrelatedUcUrOppCostConformer:
    """Upgraded v3.0.0 Step 1 module: Joint Correlated UC-UR-X Predictive MLE + BIC & Ljung-Box(24) whiteness audit."""

    OPP_MULT = 250.0

    @staticmethod
    def _uc_to_ma2(p1: float, p2: float, s_eta: float, s_eps: float, rho: float):
        import numpy as np

        ve, vc, cov = s_eta ** 2, s_eps ** 2, rho * s_eta * s_eps
        g0 = (1.0 + p1 ** 2 + p2 ** 2) * ve + 2.0 * vc + 2.0 * (1.0 + p1) * cov
        g1 = -p1 * (1.0 - p2) * ve - vc + (-1.0 - p1 + p2) * cov
        g2 = -p2 * (ve + cov)
        om = np.linspace(0.0, math.pi, 129)
        if float(np.min(g0 + 2.0 * g1 * np.cos(om) + 2.0 * g2 * np.cos(2.0 * om))) <= 1e-12:
            return None
        roots = np.roots(np.array([g2, g1, g0, g1, g2], dtype=float))
        out_r = [r for r in roots if abs(r) > 1.0 + 1e-9]
        if len(out_r) != 2:
            return None
        inv1, inv2 = 1.0 / out_r[0], 1.0 / out_r[1]
        q1 = float((-(inv1 + inv2)).real)
        q2 = float((inv1 * inv2).real)
        sa2 = g2 / q2 if abs(q2) > 1e-10 else g0 / (1.0 + q1 ** 2 + q2 ** 2)
        return (q1, q2, math.sqrt(sa2)) if sa2 > 0 else None

    @staticmethod
    def _ljung_box(e: "np.ndarray", lags: int = 24) -> Tuple[float, float]:
        import numpy as np
        from scipy import stats

        n = len(e)
        ec = e - float(np.mean(e))
        v = float(np.dot(ec, ec))
        q = sum((float(np.dot(ec[k:], ec[:-k])) / max(v, 1e-18)) ** 2 / (n - k) for k in range(1, lags + 1)) * n * (n + 2.0)
        return float(q), float(stats.chi2.sf(q, lags))

    def _fit_uc(self, W: "np.ndarray", P: "np.ndarray", corr_free: bool = True) -> Dict[str, Any]:
        import numpy as np
        from scipy import optimize, signal

        dW, dP = np.diff(W), np.diff(P)
        bw0 = float(np.cov(dW, dP, ddof=1)[0, 1] / np.var(dW, ddof=1))

        def unpack(th: "np.ndarray"):
            bw = float(th[0])
            r1, r2 = 0.98 * math.tanh(float(th[1])), 0.98 * math.tanh(float(th[2]))
            p2, p1 = r2, r1 * (1.0 - r2)
            se = math.exp(float(np.clip(th[3], -6.0, 4.0)))
            sc = math.exp(float(np.clip(th[4], -6.0, 4.0)))
            rh = 0.985 * math.tanh(float(th[5])) if corr_free else 0.0
            return bw, p1, p2, se, sc, rh

        def nll(th: "np.ndarray") -> float:
            bw, p1, p2, se, sc, rh = unpack(th)
            ma = self._uc_to_ma2(p1, p2, se, sc, rh)
            if ma is None:
                return 1e12
            q1, q2, sa = ma
            dy = dP - bw * dW
            e = signal.lfilter([1.0], [1.0, q1, q2], signal.lfilter([1.0, -p1, -p2], [1.0], dy))[2:]
            return 0.5 * len(e) * (math.log(2.0 * math.pi) + 2.0 * math.log(sa)) + 0.5 * float(np.sum(e ** 2)) / (sa ** 2)

        starts = (
            [[bw0, 1.05, -0.42, math.log(0.30), math.log(0.42), -1.45],
             [bw0, 0.75, -0.30, math.log(0.26), math.log(0.38), -0.85]]
            if corr_free
            else [[bw0, 1.65, -0.60, math.log(0.28), math.log(0.35)],
                  [bw0, 1.10, -0.35, math.log(0.25), math.log(0.50)]]
        )
        best = None
        for st in starts:
            res = optimize.minimize(nll, np.array(st, dtype=float), method="BFGS", options={"gtol": 1e-6})
            if best is None or res.fun < best.fun:
                best = res
        bw, p1, p2, se, sc, rh = unpack(best.x)
        q1, q2, sa = self._uc_to_ma2(p1, p2, se, sc, rh)
        e = signal.lfilter([1.0], [1.0, q1, q2], signal.lfilter([1.0, -p1, -p2], [1.0], dP - bw * dW))[2:]
        lb_q, lb_p = self._ljung_box(e, 24)
        var_c = (1.0 - p2) * (sc ** 2) / ((1.0 + p2) * ((1.0 - p2) ** 2 - p1 ** 2))
        k_par = 6 if corr_free else 5
        ll = -float(best.fun)
        bic = k_par * math.log(len(e)) - 2.0 * ll
        return {
            "beta_w": bw, "phi1": p1, "phi2": p2, "sig_eta": se, "sig_eps": sc,
            "rho": rh, "sig_c": math.sqrt(var_c), "ll": ll, "bic": bic, "lb24_q": lb_q, "lb24_p": lb_p,
        }

    def estimate(self, wind_rows: Sequence[Dict[str, Any]], price_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np

        p_map = {str(r["interval_utc"]): float(r["price_eur_mwh"]) for r in price_rows}
        w_sorted = sorted(wind_rows, key=lambda r: int(r["epoch_sec"]))
        W = np.array([float(r["wind_mw"]) for r in w_sorted], dtype=float)
        P = np.array([p_map[str(r["interval_utc"])] for r in w_sorted], dtype=float)

        ur = self._fit_uc(W, P, corr_free=True)
        u0 = self._fit_uc(W, P, corr_free=False)
        c_opp = self.OPP_MULT * ur["sig_c"]
        opp_band = "LOW" if c_opp < 155.0 else ("HIGH" if c_opp >= 245.0 else "MID")
        return {
            "beta_w": ur["beta_w"],
            "phi1": ur["phi1"],
            "phi2": ur["phi2"],
            "sig_eta": ur["sig_eta"],
            "sig_eps": ur["sig_eps"],
            "rho": ur["rho"],
            "sig_c": ur["sig_c"],
            "c_opp": c_opp,
            "merchant_opp_band": opp_band,
            "bic": ur["bic"],
            "dbic_vs_uc0": u0["bic"] - ur["bic"],
            "lb24_q": ur["lb24_q"],
            "lb24_p": ur["lb24_p"],
            "sec21_passed": bool(ur["lb24_p"] >= 0.05 and (u0["bic"] - ur["bic"]) > 100.0),
            "intervals": int(len(W)),
        }


class KitagawaHmmSvjAceDeconvolver:
    """Upgraded v3.0.0 Step 2 module: Kitagawa (1987) cell-integrated HMM-SVJ (K=21, hourly blocks, exact RV-IV) + <=15% sparsity + causal Q4 PIT audit."""

    JUMP_DIVISOR = 18500.0
    MAX_JUMP_RATE = 0.15
    TICKS_PER_HR = 6.0
    Q4_START = 39420

    def estimate(self, ace_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import ndimage, stats

        ace_sorted = sorted(ace_rows, key=lambda r: int(r["epoch_sec"]))
        r = np.array([float(x["ace_delta_mw"]) for x in ace_sorted], dtype=float)
        K, B, n_iter = 21, 6, 16
        abs_r = np.abs(r)
        mad109 = np.maximum(ndimage.median_filter(abs_r, size=109, mode="nearest") / 0.67448975, 1.0)
        lo = math.log(max(float(np.quantile(mad109, 0.001)) * 0.72, 1.5))
        hi = math.log(float(np.quantile(mad109, 0.999)) * 1.35)
        grid = np.linspace(lo, hi, K)
        dh = float(grid[1] - grid[0])
        edges = np.concatenate([[-np.inf], grid[:-1] + 0.5 * dh, [np.inf]])
        sigs = np.exp(grid)
        log_sig = np.log(sigs)[None, :]
        mu_g = float(np.mean(grid))

        def _make_P(phi: float, tau: float, mu_h: float) -> "np.ndarray":
            mu_n = grid[:, None] * phi + mu_h * (1.0 - phi)
            cdf = stats.norm.cdf((edges[None, :] - mu_n) / max(tau, 1e-3))
            P_mat = np.maximum(np.diff(cdf, axis=1), 1e-15)
            P_mat /= P_mat.sum(axis=1, keepdims=True)
            return P_mat

        def _run_em(r_sub: "np.ndarray", iters: int) -> Dict[str, Any]:
            n_s = len(r_sub)
            nb = n_s // B
            p, mj, vj = 0.11, 2.40, 0.04
            phi, tau, mu_h = 0.985, 0.10, mu_g
            pi = np.ones(K, dtype=float) / K
            u = r_sub[:, None] / sigs[None, :]
            u2 = u ** 2
            for _ in range(iters):
                P_mat = _make_P(phi, tau, mu_h)
                v1 = 1.0 + vj
                l0 = math.log(max(1.0 - p, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * u2
                lp = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((u - mj) ** 2) / v1
                lm = math.log(max(0.5 * p, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((u + mj) ** 2) / v1
                mx = np.maximum(l0, np.maximum(lp, lm))
                e0, ep, em = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
                tot = e0 + ep + em
                log_B = (mx + np.log(tot)).reshape(nb, B, K).sum(axis=1)
                B_sc = np.exp(log_B - np.max(log_B, axis=1, keepdims=True))

                alpha = np.empty((nb, K), dtype=float)
                a = pi * B_sc[0]
                alpha[0] = a / max(float(a.sum()), 1e-300)
                for b in range(1, nb):
                    a = (alpha[b - 1] @ P_mat) * B_sc[b]
                    alpha[b] = a / max(float(a.sum()), 1e-300)

                beta = np.ones((nb, K), dtype=float)
                for b in range(nb - 2, -1, -1):
                    bv = P_mat @ (B_sc[b + 1] * beta[b + 1])
                    beta[b] = bv / max(float(bv.sum()), 1e-300)

                gam_b = alpha * beta
                gam_b /= np.maximum(gam_b.sum(axis=1, keepdims=True), 1e-300)

                bb = B_sc[1:] * beta[1:]
                aP = alpha[:-1] @ P_mat
                norm_b = np.sum(aP * bb, axis=1, keepdims=True)
                xi_sum = P_mat * (alpha[:-1].T @ (bb / np.maximum(norm_b, 1e-300)))
                xi_sum /= max(float(xi_sum.sum()), 1e-12)

                p_i = xi_sum.sum(axis=1)
                mu_h = float(p_i @ grid)
                gi = grid - mu_h
                phi = float(np.clip((gi @ xi_sum @ gi) / max(float(p_i @ (gi ** 2)), 1e-6), 0.85, 0.996))
                resid_mat = (grid[None, :] - (mu_h + phi * (grid[:, None] - mu_h))) ** 2
                tau_sq = float(np.sum(xi_sum * resid_mat)) + (dh ** 2) / 12.0
                tau = float(np.clip(math.sqrt(max(tau_sq, 1e-5)), 0.05, 0.25))

                gam = np.repeat(gam_b, B, axis=0)
                wp = gam * (ep / tot)
                wm = gam * (em / tot)
                sj = float((wp + wm).sum())
                p = float(np.clip(sj / n_s, 0.005, 0.40))
                mj = float(np.clip(np.sum(wp * u - wm * u) / max(sj, 1e-8), 1.3, 4.5))
                v1n = float(np.sum(wp * ((u - mj) ** 2) + wm * ((u + mj) ** 2)) / max(sj, 1e-8))
                vj = float(np.clip(v1n - 1.0, 0.005, 0.40))
                pi = gam_b[0]
            return {"p": p, "mj": mj, "vj": vj, "gam": gam, "gam_b": gam_b, "wp": wp, "wm": wm, "P": P_mat}

        full = _run_em(r, n_iter)
        sig2 = sigs[None, :] ** 2
        iv_ann = float(np.sum(full["gam"] * sig2))
        rv_ann = float(np.sum(r ** 2))
        jv_ann = max(rv_ann - iv_ann, 1.0)
        p_jump = float(full["p"])

        tr = _run_em(r[: self.Q4_START], max(n_iter - 2, 12))
        P_tr, p_tr, mj_tr, vj_tr = tr["P"], tr["p"], tr["mj"], tr["vj"]
        v1 = 1.0 + vj_tr
        rq4 = r[self.Q4_START :]
        nb4 = len(rq4) // B
        uq4 = rq4[:, None] / sigs[None, :]
        l0 = math.log(max(1.0 - p_tr, 1e-8)) - 0.5 * math.log(2.0 * math.pi) - log_sig - 0.5 * (uq4 ** 2)
        lp = math.log(max(0.5 * p_tr, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((uq4 - mj_tr) ** 2) / v1
        lm = math.log(max(0.5 * p_tr, 1e-8)) - 0.5 * math.log(2.0 * math.pi * v1) - log_sig - 0.5 * ((uq4 + mj_tr) ** 2) / v1
        mx = np.maximum(l0, np.maximum(lp, lm))
        e0, ep, em = np.exp(l0 - mx), np.exp(lp - mx), np.exp(lm - mx)
        tot = e0 + ep + em
        log_Bt = mx + np.log(tot)
        log_B = log_Bt.reshape(nb4, B, K).sum(axis=1)
        B_sc = np.exp(log_B - np.max(log_B, axis=1, keepdims=True))

        a_prev = tr["gam_b"][-1]
        z_pit = np.empty(len(rq4), dtype=float)
        g0_pred = np.empty(len(rq4), dtype=float)
        for b in range(nb4):
            pred = a_prev @ P_tr
            sl = slice(b * B, (b + 1) * B)
            cdfs = stats.norm.cdf(rq4[sl, None] / sigs[None, :]) @ pred
            z_pit[sl] = stats.norm.ppf(np.clip(cdfs, 1e-12, 1.0 - 1e-12))
            bt = np.exp(log_Bt[sl] - np.max(log_Bt[sl], axis=1, keepdims=True))
            w0_t = (bt * (e0[sl] / tot[sl])) @ pred
            wt_t = bt @ pred
            g0_pred[sl] = w0_t / np.maximum(wt_t, 1e-300)
            an = pred * B_sc[b]
            a_prev = an / max(float(an.sum()), 1e-300)

        n_eff = float(np.sum(g0_pred))
        wn = g0_pred / max(n_eff, 1e-12)
        mu = float(np.sum(wn * z_pit))
        var = float(np.sum(wn * ((z_pit - mu) ** 2)))
        sd = math.sqrt(max(var, 1e-12))
        skew = float(np.sum(wn * (((z_pit - mu) / sd) ** 3)))
        kurt = float(np.sum(wn * (((z_pit - mu) / sd) ** 4)) - 3.0)
        jb = (n_eff / 6.0) * (skew ** 2 + 0.25 * (kurt ** 2))
        jb_p = float(stats.chi2.sf(jb, 2))
        zdr = float(np.sum(wn * (np.abs(z_pit) < 0.25)) / 0.25)
        tail3 = float(np.sum(wn * (np.abs(z_pit) > 3.0)))
        q4_pass = bool((p_jump <= self.MAX_JUMP_RATE + 1e-9) and (jb_p >= 0.05) and (abs(kurt) <= 0.15) and (0.94 <= var <= 1.06) and (tail3 >= 0.0015))

        t_hrs = len(r) / self.TICKS_PER_HR
        return {
            "rv_ann": rv_ann,
            "jv_ann": jv_ann,
            "iv_ann": iv_ann,
            "jv_hr": jv_ann / t_hrs,
            "iv_hr": iv_ann / t_hrs,
            "p_jump": p_jump,
            "sig_jump_mw": math.sqrt(jv_ann / self.JUMP_DIVISOR),
            "q4_var": var,
            "q4_kurt": kurt,
            "q4_jb_p": jb_p,
            "q4_zdr": zdr,
            "q4_passed": q4_pass,
        }


class MaddalaNelsonVppConformer:
    """Upgraded v3.0.0 Step 3 module: exact Maddala-Nelson short-side disequilibrium MLE for Y = min(Y_VPP, Y_grid)."""

    Q_VPP_MWH = 105.0

    def estimate(self, dso_rows: Sequence[Dict[str, Any]], oem_rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        import numpy as np
        from scipy import optimize, stats

        oem_map = {str(r["unit_id"]): float(r["battery_kwh"]) for r in oem_rows}
        d_sorted = sorted(dso_rows, key=lambda r: str(r["event_id"]))
        X = np.array([oem_map[str(r["unit_id"])] for r in d_sorted], dtype=float)
        Z = np.array([float(r["pre_event_soc_frac"]) for r in d_sorted], dtype=float)
        W1 = np.array([float(r["feeder_load_ratio"]) for r in d_sorted], dtype=float)
        W2 = np.array([float(r["transformer_temp_c"]) for r in d_sorted], dtype=float)
        Y = np.array([float(r["peak_shave_kw"]) for r in d_sorted], dtype=float)

        def nll(p: "np.ndarray") -> float:
            aS, bX, bZ, lsS, aD, g1, g2, lsD = p
            sS, sD = math.exp(lsS), math.exp(lsD)
            zS = (Y - (aS + bX * X + bZ * Z)) / sS
            zD = (Y - (aD + g1 * W1 + g2 * W2)) / sD
            lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
            lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
            m = np.maximum(lt1, lt2)
            val = float(-np.sum(m + np.log(np.exp(lt1 - m) + np.exp(lt2 - m))))
            return val if math.isfinite(val) else 1e12

        p0 = np.array([15.0, 0.25, 10.0, math.log(4.5), 52.0, -10.0, -0.15, math.log(4.8)], dtype=float)
        res = optimize.minimize(nll, p0, method="BFGS", options={"gtol": 1e-6})
        aS, bX, bZ, lsS, aD, g1, g2, lsD = res.x
        sS, sD = math.exp(lsS), math.exp(lsD)
        mS = aS + bX * X + bZ * Z
        mD = aD + g1 * W1 + g2 * W2
        zS = (Y - mS) / sS
        zD = (Y - mD) / sD
        lt1 = stats.norm.logpdf(zS) - lsS + stats.norm.logsf(zD)
        lt2 = stats.norm.logpdf(zD) - lsD + stats.norm.logsf(zS)
        feeder_bind_rate = float(np.mean(1.0 / (1.0 + np.exp(np.clip(lt1 - lt2, -40.0, 40.0)))))
        th = math.hypot(sS, sD)
        alp = (mS - mD) / th
        Ey = mS * stats.norm.cdf(-alp) + mD * stats.norm.cdf(alp) - th * stats.norm.pdf(alp)
        rm = Y - Ey
        cr = np.abs(mS - mD) <= 3.0
        cross_t = float(np.mean(rm[cr])) / (float(np.std(rm[cr], ddof=1)) / math.sqrt(int(np.sum(cr))))

        beta_dr = float(bX)
        r_vpp = self.Q_VPP_MWH * beta_dr
        if r_vpp < 15.0:
            vpp_tier_mw = 10
        elif r_vpp < 25.0:
            vpp_tier_mw = 20
        elif r_vpp < 35.0:
            vpp_tier_mw = 30
        elif r_vpp < 45.0:
            vpp_tier_mw = 40
        else:
            vpp_tier_mw = 50
        return {
            "beta_dr": beta_dr,
            "r_vpp_mw": r_vpp,
            "vpp_tier_code": f"VPP_{vpp_tier_mw}MW",
            "feeder_bind_rate": feeder_bind_rate,
            "loglik_mn": float(-res.fun),
            "cross_t_stat": cross_t,
            "sec23_passed": bool(abs(cross_t) < 2.0),
            "events": int(len(Y)),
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
    if not s1["sec21_passed"] or not s2["q4_passed"] or not s3["sec23_passed"]:
        print("CHECK FAIL: Schedule Sec. 2.1 / 2.2 / 2.3 business acceptance gate failed.")
        return False
    checks = [
        ("call", dec["call"], CERTIFIED_TARGETS["call"]),
        ("rho", s1["rho"], CERTIFIED_TARGETS["rho"]),
        ("sig_c", s1["sig_c"], CERTIFIED_TARGETS["sig_c"]),
        ("c_opp", s1["c_opp"], CERTIFIED_TARGETS["c_opp"]),
        ("jv_hr", s2["jv_hr"], CERTIFIED_TARGETS["jv_hr"]),
        ("iv_hr", s2["iv_hr"], CERTIFIED_TARGETS["iv_hr"]),
        ("sig_jump_mw", s2["sig_jump_mw"], CERTIFIED_TARGETS["sig_jump_mw"]),
        ("beta_dr", s3["beta_dr"], CERTIFIED_TARGETS["beta_dr"]),
        ("r_vpp_mw", s3["r_vpp_mw"], CERTIFIED_TARGETS["r_vpp_mw"]),
        ("feeder_bind_rate", s3["feeder_bind_rate"], CERTIFIED_TARGETS["feeder_bind_rate"]),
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
            if rel > 1e-4:
                print(f"CHECK FAIL {k}: observed={obs:.6f} expected={exp:.6f} rel={rel:.2e}")
                return False
    return True


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="IberRed Meseta Norte Certified Telemetry Conformation and Reserve-Dial ETL (v3.0.0)"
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

        wind_rows = _load_staged("conformed_wind_scada_15min.csv")
        price_rows = _load_staged("conformed_mibel_price_15min.csv")
        ace_rows = _load_staged("conformed_ree_ace_10min.csv")
        dso_rows = _load_staged("conformed_dso_dr_events.csv")
        oem_rows = _load_staged("conformed_vpp_oem_registry.csv")

        s1 = CorrelatedUcUrOppCostConformer().estimate(wind_rows, price_rows)
        s2 = KitagawaHmmSvjAceDeconvolver().estimate(ace_rows)
        s3 = MaddalaNelsonVppConformer().estimate(dso_rows, oem_rows)
        dec = ReserveDialOptimizer.solve(s1, s2, s3)

        certified = {
            "pipeline_version": PIPELINE_VERSION,
            "hub_code": HUB_CODE,
            "decision": dec,
            "step1_correlated_uc_ur": s1,
            "step2_kitagawa_hmm_svj": s2,
            "step3_maddala_nelson": s3,
            "conformation_manifest_digest": manifest["manifest_digest_sha256"],
        }
        (args.out / "certified_reserve_dial_v3.json").write_text(json.dumps(certified, indent=2) + "\n", encoding="utf-8")

        if not args.quiet:
            print(format_console_report(manifest))
            print("=" * 76)
            print(f"CERTIFIED DECISION : {dec['call']}")
            print(f"  Step 1 (UC-UR)   : rho={s1['rho']:.4f}, sigma_c={s1['sig_c']:.4f}, c_opp={s1['c_opp']:.4f} EUR k/MW-yr ({s1['merchant_opp_band']}, LB24 p={s1['lb24_p']:.4f})")
            print(f"  Step 2 (HMM-SVJ) : JV_hr={s2['jv_hr']:.4f}, IV_hr={s2['iv_hr']:.4f}, sigma_jump={s2['sig_jump_mw']:.4f} MW (Q4 JB p={s2['q4_jb_p']:.4f})")
            print(f"  Step 3 (MN-MLE)  : beta_DR={s3['beta_dr']:.6f} kW/kWh, R_vpp={s3['r_vpp_mw']:.4f} MW ({s3['vpp_tier_code']}), bind={s3['feeder_bind_rate']:.4f} (cross_t={s3['cross_t_stat']:+.2f})")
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
