#!/usr/bin/env python3
"""Build the ag_task14 v14 input pack under <out_dir>/target/ and <out_dir>/target.zip.

Packages the 12 lossless official U.S. federal agency datasets (EIA-860M, EIA-860,
EIA-923, EIA-930 Balance & Subregion, EIA-861, NOAA GHCN-Daily, EPA eGRID2023)
plus the 2-page governance PDF (ercot_summer2028_adequacy_terms_of_reference.pdf)
compiled via LibreOffice Writer (officepdf.build). Every .xlsx file is normalized
into native Excel 16 OOXML dialect with shared strings via postprocess.normalize_ooxml,
stamped with distinct historical timestamps strictly prior to as_of (2026-12-15),
and zipped deterministically via postprocess.zip_folder.
"""
import datetime as dt
import os
import shutil
import sys
import zipfile
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO = TASK_DIR.parent
WRITERS = REPO / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"
sys.path.insert(0, str(WRITERS))
import officepdf  # noqa: E402
import postprocess  # noqa: E402

AS_OF = "2026-12-15"
ORG = "Texas Bulk Reliability Planning Council"
EIA_ORG = "U.S. Energy Information Administration"

# Exact metadata and distinct timestamps (all strictly <= 2026-12-14, before as_of 2026-12-15)
XLSX_META = {
    "eia860_2024_proposed_generators_vintage.xlsx": {
        "creator": "EIA Electricity Supply Desk",
        "last_by": "EIA Electricity Supply Desk",
        "created": "2025-10-22T15:14:00Z",
        "modified": "2026-10-28T16:41:00Z",
        "title": "EIA-860 2024 Annual Proposed Generators Texas Region Extract",
        "company": EIA_ORG,
    },
    "eia860_2025_schedule34_energy_storage.xlsx": {
        "creator": "EIA Storage Reporting Unit",
        "last_by": "EIA Storage Reporting Unit",
        "created": "2026-09-18T13:07:00Z",
        "modified": "2026-11-04T15:26:00Z",
        "title": "EIA-860 2025 Schedule 3.4 Energy Storage Texas Region Extract",
        "company": EIA_ORG,
    },
    "eia923_2025_schedule7_source_disposition.xlsx": {
        "creator": "EIA Generation Operations Desk",
        "last_by": "EIA Generation Operations Desk",
        "created": "2026-10-06T11:32:00Z",
        "modified": "2026-11-12T17:19:00Z",
        "title": "EIA-923 2025 Schedule 7 Source and Disposition South-Central Extract",
        "company": EIA_ORG,
    },
    "eia923_2025_energy_storage_operations.xlsx": {
        "creator": "EIA Storage Operations Desk",
        "last_by": "EIA Storage Operations Desk",
        "created": "2026-10-08T14:48:00Z",
        "modified": "2026-11-14T16:03:00Z",
        "title": "EIA-923 2025 Page 1 Energy Storage Operations Extract",
        "company": EIA_ORG,
    },
    "eia861_2025_texas_distribution_reliability.xlsx": {
        "creator": "EIA Electric Power Survey Desk",
        "last_by": "EIA Electric Power Survey Desk",
        "created": "2026-10-19T12:15:00Z",
        "modified": "2026-11-19T14:52:00Z",
        "title": "EIA-861 2025 Texas Utility Distribution Reliability Metrics",
        "company": EIA_ORG,
    },
    "eia861_2025_texas_retail_bills_pricing.xlsx": {
        "creator": "EIA Retail Markets Desk",
        "last_by": "EIA Retail Markets Desk",
        "created": "2026-10-21T16:29:00Z",
        "modified": "2026-11-21T13:44:00Z",
        "title": "EIA-861 2025 Texas Average Retail Bills and Dynamic Pricing",
        "company": EIA_ORG,
    },
    "eia860m_oct2026_texas_region_generators.xlsx": {
        "creator": "EIA Monthly Inventory Desk",
        "last_by": "EIA Monthly Inventory Desk",
        "created": "2026-11-24T15:08:00Z",
        "modified": "2026-11-25T18:17:00Z",
        "title": "EIA-860M October 2026 Preliminary Monthly Electric Generator Inventory Texas Extract",
        "company": EIA_ORG,
    },
}

FLAT_STAMPS = {
    "epa_egrid2023_ercot_emissions_summary.csv": dt.datetime(2026, 10, 14, 14, 22, 18, tzinfo=dt.timezone.utc),
    "eia930_balance_jul_sep_2023_2026.csv": dt.datetime(2026, 12, 3, 15, 11, 42, tzinfo=dt.timezone.utc),
    "eia930_subregion_jul_sep_2019_2026.csv": dt.datetime(2026, 12, 4, 16, 37, 19, tzinfo=dt.timezone.utc),
    "noaa_ghcn_texas_daily_1996_2026.csv": dt.datetime(2026, 12, 7, 14, 9, 54, tzinfo=dt.timezone.utc),
    "ercot_weather_zone_station_mapping.json": dt.datetime(2026, 12, 8, 17, 45, 11, tzinfo=dt.timezone.utc),
}

PUBLIC_FILES = sorted(list(XLSX_META.keys()) + list(FLAT_STAMPS.keys()))
PDF_NAME = "ercot_summer2028_adequacy_terms_of_reference.pdf"


def _resolve_source_dir() -> Path:
    pub = HERE / "public_sources"
    if pub.is_dir() and all((pub / f).is_file() for f in PUBLIC_FILES):
        return pub
    tgt = TASK_DIR / "target"
    if tgt.is_dir() and all((tgt / f).is_file() for f in PUBLIC_FILES):
        return tgt
    raise FileNotFoundError(
        f"Public source files not found in {pub} or {tgt}. Run extract_public_sources.py first."
    )


def _build_terms_pdf(pdf_path: Path):
    """Build clean 2-page governance Terms of Reference PDF (pure business WHAT, zero method hints)."""
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    dark = colors.HexColor("#1A202C")

    s_kicker = ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=slate, spaceAfter=2)
    s_title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14, leading=17, textColor=navy, spaceAfter=4)
    s_sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=9, leading=12, textColor=slate, spaceAfter=8)
    s_h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=navy, spaceBefore=8, spaceAfter=3)
    s_body = ParagraphStyle("body", fontName="Helvetica", fontSize=9, leading=12.5, textColor=dark, spaceAfter=4)
    s_small = ParagraphStyle("small", fontName="Helvetica", fontSize=8, leading=10.5, textColor=slate, spaceAfter=3)

    meta_rows = [
        ["Document Reference", "TBRPC-RA-2028-TOR", "Issue Date", "December 11, 2026"],
        ["Issuing Body", ORG, "Assessment As-Of Date", "December 15, 2026"],
        ["Planning Chair", "Colton Herrera", "Review Panel", "David Scott, Christine Davis, Maria Taylor, Christopher Smith"],
        ["Target Reliability Window", "Summer 2028 (July - September 2028)", "Covered Footprint", "ERCOT (ERCO) Balancing Authority"],
    ]
    t_meta = Table(meta_rows, colWidths=[110, 140, 105, 140])

    prm_rows = [
        ["Adequacy Posture Code", "Summer 2028 90/10 Planning Reserve Margin (PRM)", "Governance Interpretation"],
        ["CRITICAL_EMERGENCY", "PRM < 0.0%", "Expected load-shed risk before operating reserves; emergency action required"],
        ["SEVERE_DEFICIT", "0.0% <= PRM < 7.5%", "Severe breach of NERC Reference Margin Level; immediate firm capacity deficit"],
        ["MODERATE_DEFICIT", "7.5% <= PRM < 13.75%", "Below 13.75% NERC Reference Margin Level; targeted procurement needed"],
        ["ADEQUATE", "PRM >= 13.75%", "Satisfies 13.75% NERC Reference Margin Level under 1-in-10 summer peak"],
    ]
    t_prm = Table(prm_rows, colWidths=[125, 165, 205])

    proc_rows = [
        ["Procurement Action Tier", "Firm Capacity Shortfall vs 13.75% RML (GW)", "Authorized Committee Mandate"],
        ["NO_PROCUREMENT", "Shortfall <= 0.0 GW", "No supplemental firm peaking acquisition required"],
        ["TARGETED_RFP", "0.0 GW < Shortfall < 6.0 GW", "Issue targeted bilateral firm capacity RFP for Summer 2028"],
        ["EMERGENCY_PROCUREMENT", "6.0 GW <= Shortfall < 14.0 GW", "Authorize emergency firm peaking and dispatchable bridge procurement"],
        ["SYSTEM_EMERGENCY_INTERVENTION", "Shortfall >= 14.0 GW", "Invoke emergency reliability backstop and mandatory retirement deferrals"],
    ]
    t_proc = Table(proc_rows, colWidths=[145, 150, 200])

    deliv_rows = [
        ["Filing Artifact", "Required File Name", "Required Scope"],
        ["Python ETL Script", "ercot_summer2028_adequacy_etl.py", "Repeatable CLI (--input-dir, --out-dir) rebuilding CSV and XLSX from archive"],
        ["Adequacy CSV Schedule", "ercot_summer2028_adequacy_schedule.csv", "Machine-readable posture, weather distribution, fleet supply, and peak contributions"],
        ["Appraisal Workbook", "ercot_summer2028_adequacy_appraisal.xlsx", "Multi-tab engineering workpaper with live formulas tying supply, demand, and posture"],
    ]
    t_deliv = Table(deliv_rows, colWidths=[110, 175, 210])

    story = [
        Paragraph("TEXAS BULK RELIABILITY PLANNING COUNCIL  |  RESOURCE ADEQUACY TERMS OF REFERENCE", s_kicker),
        Paragraph("Summer 2028 ERCOT Bulk-System Resource Adequacy Assessment", s_title),
        Paragraph("Governance scope, planning basis, NERC Reference Margin Level classification schedule, and filing deliverables for the Summer 2028 planning cycle.", s_sub),
        t_meta,
        Spacer(1, 6),

        Paragraph("1. Purpose, Footprint, and Scope Exclusions", s_h2),
        Paragraph(
            "This Terms of Reference establishes the business scope and classification criteria for the Summer 2028 "
            "bulk-system resource adequacy appraisal of the Electric Reliability Council of Texas (<b>ERCO</b>) Balancing "
            "Authority. The Council evaluates whether projected Summer 2028 grid-deliverable supply satisfies the "
            "13.75% North American Electric Reliability Corporation (NERC) Reference Margin Level under a 1-in-10 "
            "summer peak demand year, and determines the corresponding firm peaking capacity shortfall or surplus "
            "required to restore compliance.",
            s_body,
        ),
        Paragraph(
            "<b>Scope Boundary:</b> Only bulk generation, storage, and hourly transmission-level load attributable to the "
            "<b>ERCO</b> Balancing Authority fall within this assessment. Generators operating in non-ERCOT Texas balancing "
            "authorities (such as SWPP or EPE), retail distribution reliability indices (SAIDI/SAIFI), retail customer "
            "tariffs and average bill schedules, and environmental emissions inventories sit outside the Summer 2028 "
            "bulk adequacy balance.",
            s_body,
        ),

        Paragraph("2. Planning Horizon and Capacity Accounting Basis", s_h2),
        Paragraph(
            "<b>Target Window and Commercial Operation Cutoff:</b> Summer 2028 covers the July through September 2028 "
            "summer peak season. Existing capacity includes active operating (<b>OP</b>) units net of announced retirements "
            "effective on or before June 30, 2028; units classified as out-of-service standby (<b>SB</b>) are excluded from "
            "firm available capacity. Expected new additions are restricted to planned projects scheduled for commercial "
            "operation on or before June 30, 2028. Bulk supply accounting must reflect net grid-deliverable capacity "
            "available to serve ERCOT system load rather than generation dedicated to non-grid behind-the-fence self-use.",
            s_body,
        ),
        Paragraph(
            "<b>Resource Contribution and Peak Demand Basis:</b> Dispatchable thermal, nuclear, and hydroelectric capacity "
            "enters at grid-deliverable net summer capability (using nameplate where net summer rating is unreported). "
            "Solar, wind, and utility-scale battery storage resources must be valued at their effective contribution "
            "during bulk-system peak adequacy risk hours. Summer 2028 peak load shall be evaluated on a coincident "
            "ERCOT system basis at the 1-in-10 (<b>90/10</b>, 90th percentile) weather probability level, accompanied by "
            "the normal-weather <b>50/50</b> median projection and the <b>P10 to P90</b> historical weather uncertainty "
            "range across the Texas meteorological record.",
            s_body,
        ),

        Paragraph("3. Reference Margin Level and Classification Schedule", s_h2),
        Paragraph(
            "The governing NERC Reference Margin Level (<b>RML</b>) for ERCOT is <b>13.75%</b> of projected 90/10 "
            "Summer 2028 coincident peak demand. Let Effective_Supply_MW denote total Summer 2028 effective grid-deliverable "
            "supply (MW) and Peak_90_10_MW denote projected Summer 2028 90/10 coincident peak load (MW). The two planning "
            "metrics are defined identically across all filings:",
            s_body,
        ),
        Paragraph(
            "<b>Planning Reserve Margin (%):</b> PRM_2028 = (Effective_Supply_MW - Peak_90_10_MW) / Peak_90_10_MW * 100.0<br/>"
            "<b>Firm Capacity Shortfall vs 13.75% RML (GW):</b> Shortfall_GW = (1.1375 * Peak_90_10_MW - Effective_Supply_MW) / 1,000.0",
            s_body,
        ),
        KeepTogether([
            Paragraph("<b>Table 1. Summer 2028 Adequacy Posture Bands (Half-Open Intervals)</b>", s_small),
            t_prm,
        ]),
        Spacer(1, 5),
        KeepTogether([
            Paragraph("<b>Table 2. Summer 2028 Firm Capacity Procurement Action Tiers (Half-Open Intervals)</b>", s_small),
            t_proc,
        ]),
        Spacer(1, 5),

        Paragraph("4. Required Filing Deliverables and Reproducibility", s_h2),
        Paragraph(
            "Filings to the Planning Committee consist of three synchronized artifacts generated from the federal "
            "archive with consistent full-precision calculations across all files. The appraisal workbook displays the "
            "executive adequacy call on its opening sheet with active formulas tying supply, peak-hour contributions, "
            "weather-replay demand, and reserve margin balances.",
            s_body,
        ),
        KeepTogether([t_deliv]),
        Spacer(1, 6),
        Paragraph(
            "Approved for issuance by Colton Herrera, Planning Chair, Texas Bulk Reliability Planning Council, on December 11, 2026.",
            s_small,
        ),
    ]

    created = dt.datetime(2026, 12, 11, 16, 12, 0, tzinfo=dt.timezone.utc)
    officepdf.build(
        str(pdf_path),
        story,
        title="Summer 2028 ERCOT Bulk-System Resource Adequacy Terms of Reference",
        author="Colton Herrera",
        subject="ERCOT Summer 2028 Resource Adequacy Planning Terms of Reference (TBRPC-RA-2028-TOR)",
        footer="Texas Bulk Reliability Planning Council  |  TBRPC-RA-2028-TOR",
        created=created,
        modified=created,
        margin_mm=16,
        top_mm=15,
        bottom_mm=15,
        body_pt=9,
        header="TBRPC-RA-2028-TOR  |  Summer 2028 ERCOT Resource Adequacy Terms of Reference",
        producer="LibreOffice 25.8",
    )


def _prune_plant_lookup(xlsx_path: Path, data_sheets: list[str]):
    """Restrict the Plant lookup tab strictly to Plant Codes referenced in the workbook's data sheets."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    keep_pids = set()
    for sh in data_sheets:
        rows = list(wb[sh].iter_rows(values_only=True))
        ci = rows[1].index("Plant Code")
        keep_pids |= {r[ci] for r in rows[2:] if r[ci] is not None}
    all_sheets = {nm: list(wb[nm].iter_rows(values_only=True)) for nm in wb.sheetnames}
    wb.close()

    p_rows = all_sheets["Plant"]
    p_ci = p_rows[1].index("Plant Code")
    all_sheets["Plant"] = p_rows[:2] + [r for r in p_rows[2:] if r[p_ci] in keep_pids]

    out_wb = openpyxl.Workbook()
    out_wb.remove(out_wb.active)
    for nm, rows in all_sheets.items():
        ws = out_wb.create_sheet(nm)
        for r in rows:
            ws.append(list(r))
    out_wb.save(xlsx_path)


def build_pack(out_dir: Path, cut_zip: bool = True) -> Path:
    out_dir = Path(out_dir).resolve()
    target_dir = out_dir / "target"
    src_dir = _resolve_source_dir()

    # Copy sources into a clean staging dir if src_dir == target_dir, else rebuild target_dir cleanly
    same_dir = src_dir.resolve() == target_dir.resolve()
    if not same_dir:
        if target_dir.exists():
            shutil.rmtree(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        for fname in PUBLIC_FILES:
            shutil.copy2(src_dir / fname, target_dir / fname)

    # Restrict EIA-860 Plant lookup tabs strictly to plants referenced in each workbook's own regional sheets
    _prune_plant_lookup(target_dir / "eia860_2024_proposed_generators_vintage.xlsx", ["Proposed"])
    _prune_plant_lookup(target_dir / "eia860_2025_schedule34_energy_storage.xlsx", ["Operable", "Proposed"])

    # Normalize every .xlsx file into clean Excel 16 OOXML dialect with shared strings and distinct stamps
    for fname, meta in XLSX_META.items():
        fpath = target_dir / fname
        postprocess.normalize_ooxml(
            str(fpath),
            creator=meta["creator"],
            last_by=meta["last_by"],
            created=meta["created"],
            modified=meta["modified"],
            title=meta["title"],
            excel=True,
            company=meta["company"],
        )

    # Compile 2-page LibreOffice PDF Terms of Reference
    _build_terms_pdf(target_dir / PDF_NAME)

    # Set distinct per-file modification times (all strictly < as_of 2026-12-15)
    postprocess.own_mtimes(str(target_dir), FLAT_STAMPS)

    if cut_zip:
        zip_path = out_dir / "target.zip"
        postprocess.zip_folder(str(target_dir), str(zip_path), prefix="", zone="America/Chicago")

    return target_dir


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else TASK_DIR
    tdir = build_pack(out, cut_zip=True)
    files = sorted(p.name for p in tdir.iterdir() if p.is_file())
    print(f"PACK BUILT: {tdir} ({len(files)} files) + {out / 'target.zip'}")
    for f in files:
        print(f"  - {f:52s} {(tdir / f).stat().st_size:>10,d} bytes")
