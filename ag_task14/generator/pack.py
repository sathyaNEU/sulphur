#!/usr/bin/env python3
"""Build the 16-file North Island Winter 2028/29 bulk-system operational input pack under target/.

All containers are scrubbed by construction:
  - PDF built strictly via writers/officepdf.py (LibreOffice Writer export).
  - All XLSX files normalized through writers/postprocess.py (sharedStrings, Excel dialect,
    distinct pre-as_of stamps, distinct NZ desk authors).
  - Distinct per-file mtimes set via postprocess.own_mtimes and packed with Pacific/Auckland clock.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import math
import os
import shutil
import sys
import xml.etree.ElementTree as ET

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
sys.path.insert(0, WRITERS)
sys.path.insert(0, HERE)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "North Island Security of Supply Council"

# Distinct pre-as_of (2026-12-15) timestamps and NZ desk authors for every file in target/
FILE_STAMPS = {
    "ni_winter2028_adequacy_tor.pdf":              ("Samuel Webb",        "2026-11-18T02:14:22Z", "2026-11-24T04:31:18Z"),
    "ni_system_reliability_plan_2028.json":        ("Nicholas Bradley",   "2026-11-25T01:08:40Z", "2026-11-25T01:08:40Z"),
    "noaa_nz_north_island_daily_1996_2026.csv":    ("Charlotte Campbell", "2026-12-01T03:22:10Z", "2026-12-01T03:22:10Z"),
    "gas_field_production_2019_2026.csv":          ("Phillip Spelman",    "2026-12-02T00:44:16Z", "2026-12-02T00:44:16Z"),
    "citygate_gas_deliveries_2021_2026.csv":       ("Phillip Spelman",    "2026-12-03T02:19:08Z", "2026-12-03T02:19:08Z"),
    "ugs_withdrawal_telemetry_2021_2026.tsv":      ("Christina Mann",     "2026-12-04T04:11:34Z", "2026-12-04T04:11:34Z"),
    "thermal_unit_register.xlsx":                  ("Phillip Spelman",    "2026-11-27T01:15:00Z", "2026-12-05T03:42:12Z"),
    "gxp_hourly_demand_and_prices_2021_2026.csv":  ("Charlotte Campbell", "2026-12-06T05:27:44Z", "2026-12-06T05:27:44Z"),
    "gxp_zone_daily_peak_2021_2026.csv":           ("Charlotte Campbell", "2026-12-07T02:05:30Z", "2026-12-07T02:05:30Z"),
    "hvdc_outages_and_transfers_2021_2026.csv":    ("Arlo Simmonds",      "2026-12-08T01:51:14Z", "2026-12-08T01:51:14Z"),
    "waikato_hourly_telemetry_2021_2026.csv":      ("Christina Mann",     "2026-12-09T03:38:52Z", "2026-12-09T03:38:52Z"),
    "waikato_station_specs.xlsx":                  ("Christina Mann",     "2026-11-29T00:30:00Z", "2026-12-10T02:16:48Z"),
    "waikato_consent_rules.xml":                   ("Arlo Simmonds",      "2026-12-10T05:09:20Z", "2026-12-10T05:09:20Z"),
    "retail_icp_tariff_switches_2025_2026.csv":    ("Samuel Webb",        "2026-12-11T01:42:06Z", "2026-12-11T01:42:06Z"),
    "commercial_ev_charger_sessions_2026.csv":     ("Nicholas Bradley",   "2026-12-12T04:03:28Z", "2026-12-12T04:03:28Z"),
    "residential_rooftop_pv_consents_2025.xlsx":   ("Arlo Simmonds",      "2026-11-21T02:50:00Z", "2026-12-13T01:18:36Z"),
}


def _iso_to_dt(s: str) -> dt.datetime:
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def _style_header(ws, n_cols: int):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="CCCCCC")
    bdr = Border(bottom=Side(style="medium", color="1B365D"), left=thin, right=thin, top=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.border = bdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"


def _autofit(ws):
    for col in ws.columns:
        max_len = 10
        col_letter = col[0].column_letter
        for cell in col:
            v = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, min(36, len(v) + 3))
        ws.column_dimensions[col_letter].width = max_len


def _write_tor_pdf(target_dir: str):
    """Write the 2-page Terms of Reference PDF via LibreOffice Writer (officepdf.build).
    Pins strictly the business WHAT-definitions, scope boundaries, and statutory compliance test,
    with zero method prescriptions and zero model-selection contests."""
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=13,
                        leading=16, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5,
                        leading=13, spaceBefore=7, spaceAfter=3, textColor=colors.HexColor("#1B365D"))
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=9.0,
                          leading=12.2, spaceAfter=4, textColor=colors.HexColor("#222222"))
    small = ParagraphStyle("Small", parent=body, fontSize=8.3, leading=10.8, textColor=colors.HexColor("#444444"))

    story = [
        Paragraph("NORTH ISLAND SECURITY OF SUPPLY COUNCIL (NISSC)", h1),
        Paragraph("<b>NISSC-2028 Winter Bulk-System Reliability Assessment: Terms of Reference</b>", body),
        Paragraph("Effective Date: 24 November 2026 | Planning Horizon: Winter 2028/29 (1 May to 30 September 2028) | Jurisdiction: New Zealand North Island Bulk Power System", small),
        Spacer(1, 4),

        Paragraph("1. Scope, Boundaries, and Excluded Feeds", h2),
        Paragraph(
            "This Terms of Reference governs the Winter 2028/29 North Island bulk electricity resource adequacy "
            "filing. Assessment scope covers: (a) wholesale gas-fired and on-site backup thermal generation "
            "serving the North Island grid and its upstream Taranaki gas-supply and underground storage balance; "
            "(b) North Island bulk Grid Exit Point (GXP) electricity demand, wholesale nodal pricing, and Cook "
            "Strait HVDC transfer records across the historical winter season (May through September); and "
            "(c) the eight-station Waikato River hydro cascade from Lake Taupo to Karapiro alongside filed "
            "non-gas firm baselines in ni_system_reliability_plan_2028.json.",
            body,
        ),
        Paragraph(
            "Retail consumer tariff switching registers, commercial public electric-vehicle charging ledgers, "
            "and residential rooftop solar inverter consent logs sit outside bulk transmission adequacy scope "
            "and must be excluded from all Winter 2028/29 capacity and demand balances. Operational telemetry "
            "records flagged for sensor freeze or SCADA maintenance checks must be excluded prior to estimation.",
            body,
        ),

        Paragraph("2. Statutory Physical Adequacy Definitions", h2),
        Paragraph(
            "<b>2.1 Deliverable Gas-Thermal Capacity (P_gas_deliv, MW).</b> Deliverable Winter 2028/29 thermal "
            "capacity is the maximum sustained peak-day electric output (MW) physically supportable across the "
            "active thermal fleet listed in thermal_unit_register.xlsx under a continuous 24-hour winter "
            "cold-snap commitment at the statutory P90 cold-snap benchmark (HDD16 = 9.50 degC-days) and P25 "
            "mid-winter Ahuroa underground storage starting inventory (7.40 PJ, evaluated over a 5-day cold "
            "sequence). Available power-sector pipeline gas equals projected July 2028 Taranaki wellhead peak-day "
            "deliverability (incorporating approved field infill tie-ins listed in thermal_unit_register.xlsx "
            "and excluding planned off-peak maintenance turnarounds) plus sustainable 5-day Ahuroa withdrawal "
            "deliverability, less Priority-1 firm non-power residential, commercial, and firm industrial "
            "citygate weekday gas demand at HDD16 = 9.50. Net available gas energy converts to electric MW at "
            "each unit's filed heat rate (GJ/MWh) in ascending heat-rate order, plus active units carrying "
            "verified on-site distillate tanks sufficient for the 5-day cold-snap peaking window (at least 15 "
            "peak hours).",
            body,
        ),
        Paragraph(
            "<b>2.2 Unsuppressed Native Winter 2028/29 Peak Demand (D_native, MW).</b> Native bulk demand is "
            "unsuppressed physical North Island evening-peak customer electricity demand at non-scarcity "
            "wholesale pricing (at or below NZD 150/MWh), reconstituting temporary industrial load reductions "
            "taken during elevated wholesale price episodes across the 2021-2026 historical winter record. "
            "Winter 2028/29 daily evening-peak demand is evaluated across all 31 historical May-to-September "
            "weather years (1996 through 2026, 153 days per winter) using the six North Island NOAA climate "
            "stations weighted by the regional load shares filed in ni_system_reliability_plan_2028.json "
            "(renormalizing across available stations on dates with missing station readings, and linearly "
            "interpolating any date where all six stations are absent).",
            body,
        ),
        Paragraph(
            "<b>2.3 Sustained Dry-Winter Waikato Cascade Capability (P_waikato_sust, MW).</b> Dry-winter "
            "Waikato hydro capability is the maximum uniform evening-peak power (17:00 to 21:00 NZST) "
            "sustainable across all five consecutive days of a dry-winter cold sequence starting from the "
            "statutory P10 Lake Taupo operating elevation (356.05 m) and P10 reach lateral inflows filed in "
            "waikato_station_specs.xlsx, while maintaining at least 85 percent of evening-peak output across "
            "the four-hour morning peak window (07:00 to 11:00 NZST). Dispatch must satisfy hourly river-reach "
            "mass conservation across all eight stations, non-depleting 5-day headpond volume balances within "
            "each station's live storage bounds, observed physical sluice discharge and hydraulic flow "
            "characteristics from the 2021-2026 river telemetry record, and the continuous 24/7 Karapiro "
            "minimum outflow consent (152.0 m3/s) filed in waikato_consent_rules.xml.",
            body,
        ),

        Paragraph("3. Compliance Standard, Uncertainty Interval, and Procurement Sizing", h2),
        Paragraph(
            "Winter 2028/29 bulk adequacy is measured by Loss-of-Load Expectation (LOLE, days/year) over the "
            "153-day May-to-September winter season. For each weather year y in 1996-2026 and each winter day d, "
            "daily Loss-of-Load Probability LOLP(y, d; X) equals the probability that stochastic net wind "
            "generation minus non-gas forced outages (modeled by the filed 12-state discrete distribution with "
            "continuous intra-state Gaussian residual sigma = 65.0 MW in ni_system_reliability_plan_2028.json) "
            "falls below D_native(y, d) minus committed firm supply (P_gas_deliv + P_waikato_sust + "
            "1,705 MW non-gas firm baseload + 760 MW dry-winter HVDC allocation + incremental firm peaking "
            "capacity X). Annual winter LOLE_y(X) is the sum of LOLP(y, d; X) across all 153 days.",
            body,
        ),
        Paragraph(
            "The statutory compliance bar is 0.10 days/year evaluated on the 90 percent two-sided upper "
            "confidence bound for expected Winter 2028/29 LOLE across the 31 weather years (LOLE_U90 = "
            "mean(LOLE_y) + t_{0.95, 30} * sd(LOLE_y) / sqrt(31), verified invariant under normal and "
            "bootstrap confidence bounds). The Council's budgeted 600 MW firm peaking program is certified "
            "compliant only if LOLE_U90(600 MW) <= 0.10 days/year. Where LOLE_U90(600 MW) exceeds 0.10 "
            "days/year, planners must report both the continuous incremental MW required for LOLE_U90 = 0.10 "
            "and the minimum firm procurement volume in standard 100 MW increments (ceil(CONT_REQ_MW / 100) "
            "* 100 MW, or 0 MW if CONT_REQ_MW <= 0) bringing LOLE_U90 to or below 0.10 days/year.",
            body,
        ),
    ]

    tbl_data = [
        ["Statutory Filing Parameter", "Filed Value", "Governing Reference"],
        ["Planning Season & Weather Basis", "May-Sep 2028 (31 NOAA winters, 1996-2026)", "TOR Sec. 2.2 / Plan JSON"],
        ["Statutory Reliability Ceiling", "LOLE_U90 <= 0.10 days/year (90% two-sided UCB)", "TOR Sec. 3"],
        ["Budgeted Peaking Tranche / Step Size", "600 MW budgeted; 100 MW firm peaking increments", "TOR Sec. 3 / Plan JSON"],
        ["Non-Gas Firm Baseload / Dry HVDC", "1,705 MW geo-biomass; 760 MW dry-winter HVDC", "Plan JSON"],
        ["Gas Cold-Snap / UGS / Taupo Benchmarks", "HDD16 9.50; UGS 7.40 PJ; Taupo 356.05 m; KPO 152 m3/s", "Plan JSON / Consent XML"],
        ["Required Filing Deliverables", "Repeatable Python ETL (.py), Excel Model (.xlsx), Brief (.pptx)", "Council Filing Mandate"],
    ]
    tbl = Table(tbl_data, colWidths=[165, 200, 125])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F6F9")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(Spacer(1, 4))
    story.append(tbl)

    creator, created, modified = FILE_STAMPS["ni_winter2028_adequacy_tor.pdf"]
    pdf_path = os.path.join(target_dir, "ni_winter2028_adequacy_tor.pdf")
    officepdf.build(
        path=pdf_path,
        story=story,
        title="NISSC-2028 Winter Bulk-System Reliability Assessment Terms of Reference",
        author=creator,
        subject="North Island Winter 2028/29 Resource Adequacy Terms of Reference",
        footer="North Island Security of Supply Council | NISSC-2028 Terms of Reference",
        created=_iso_to_dt(created),
        modified=_iso_to_dt(modified),
        margin_mm=15,
        top_mm=14,
        bottom_mm=14,
    )


def _write_plan_json(target_dir: str):
    plan = {
        "document_id": "NISSC-PLAN-2028-REV2",
        "organisation": ORG,
        "as_of_date": "2026-12-15",
        "planning_window": {"season": "Winter 2028/29", "start": "2028-05-01", "end": "2028-09-30", "days": 153},
        "statutory_standard": {
            "metric": "LOLE_U90",
            "ceiling_days_per_year": core.STATUTORY_LOLE_STD_DAYS,
            "confidence_level_two_sided": 0.90,
            "weather_years": [1996, 2026],
            "budgeted_peaking_tranche_mw": core.BUDGETED_TRANCHE_MW,
            "procurement_block_increment_mw": core.BLOCK_INCREMENT_MW,
        },
        "noaa_north_island_station_weights": [
            {"station_id": st, "station_name": core.STATION_META[st][0], "lat": core.STATION_META[st][1],
             "lon": core.STATION_META[st][2], "load_weight": w}
            for st, w in core.STATION_WEIGHTS.items()
        ],
        "hdd_base_celsius": 16.0,
        "non_scarcity_reference_price_nzd_mwh": 150.0,
        "gas_cold_snap_benchmarks": {
            "statutory_p90_cold_snap_hdd16": core.STATUTORY_COLD_SNAP_HDD16,
            "cold_snap_day_type": "weekday",
            "ahuroa_ugs_p25_start_working_gas_pj": core.STATUTORY_UGS_START_PJ,
            "cold_snap_duration_days": 5,
            "daily_thermal_commitment_hours": 24,
            "min_distillate_backup_peak_hours": 15,
        },
        "non_gas_committed_supply_2028_mw": {
            "geothermal_biomass_cogeneration_firm_mw": core.BASE_GEO_BIOMASS_FIRM_MW,
            "cook_strait_hvdc_dry_winter_firm_allocation_mw": core.BASE_HVDC_DRY_ALLOC_MW,
        },
        "stochastic_wind_minus_nongas_outage_distribution": {
            "intra_state_gaussian_residual_sigma_mw": 65.0,
            "states": [{"net_mw": mw, "probability": prob} for mw, prob in core.WIND_OUTAGE_DIST],
        },
    }
    p = os.path.join(target_dir, "ni_system_reliability_plan_2028.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(plan, f, indent=2)
        f.write("\n")


def _write_noaa_csv(target_dir: str, weather: dict):
    p = os.path.join(target_dir, "noaa_nz_north_island_daily_1996_2026.csv")
    rows = sorted(weather["raw_station_rows"], key=lambda r: (r["STATION"], r["DATE"]))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["STATION", "NAME", "DATE", "TAVG", "TMAX", "TMIN", "PRCP"])
        w.writeheader()
        w.writerows(rows)


def _write_gas_files(target_dir: str, gas_sys: dict):
    # 1. gas_field_production_2019_2026.csv
    p1 = os.path.join(target_dir, "gas_field_production_2019_2026.csv")
    with open(p1, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=[
            "field_id", "field_name", "year", "month", "planned_turnaround",
            "peak_day_capacity_tj_d", "monthly_avg_production_tj_d"
        ])
        w.writeheader()
        for r in gas_sys["field_rows"]:
            w.writerow({
                "field_id": r["field_id"],
                "field_name": r["field_name"],
                "year": r["year"],
                "month": r["month"],
                "planned_turnaround": "YES" if r["maint_turnaround"] else "NO",
                "peak_day_capacity_tj_d": f"{r['peak_day_cap_tj_d']:.3f}",
                "monthly_avg_production_tj_d": f"{r['avg_prod_tj_d']:.3f}",
            })

    # 2. citygate_gas_deliveries_2021_2026.csv
    p2 = os.path.join(target_dir, "citygate_gas_deliveries_2021_2026.csv")
    with open(p2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=[
            "gas_day", "year", "month", "day_type", "ni_hdd16_degc",
            "priority1_res_comm_tj_d", "priority1_firm_ind_tj_d", "priority1_total_tj_d"
        ])
        w.writeheader()
        for r in gas_sys["citygate_rows"]:
            w.writerow({
                "gas_day": r["date"],
                "year": r["year"],
                "month": r["month"],
                "day_type": "WEEKDAY" if r["weekday"] else "WEEKEND",
                "ni_hdd16_degc": f"{r['hdd16_ni']:.3f}",
                "priority1_res_comm_tj_d": f"{r['priority1_res_comm_tj_d']:.3f}",
                "priority1_firm_ind_tj_d": f"{r['priority1_firm_ind_tj_d']:.3f}",
                "priority1_total_tj_d": f"{r['priority1_total_tj_d']:.3f}",
            })

    # 3. ugs_withdrawal_telemetry_2021_2026.tsv (tab-separated, flows in GJ/day for authentic GJ-vs-TJ conversion)
    p3 = os.path.join(target_dir, "ugs_withdrawal_telemetry_2021_2026.tsv")
    with open(p3, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, delimiter="\t", fieldnames=[
            "gas_day", "year", "working_gas_pj", "cushion_pressure_bar",
            "test_regime", "max_deliverable_gj_d", "metered_net_withdrawal_gj_d"
        ])
        w.writeheader()
        for r in gas_sys["ugs_rows"]:
            w.writerow({
                "gas_day": r["date"],
                "year": r["year"],
                "working_gas_pj": f"{r['working_gas_pj']:.3f}",
                "cushion_pressure_bar": f"{r['cushion_pressure_bar']:.2f}",
                "test_regime": "TESTED" if r["deliverability_test_flag"] else "OPERATING",
                "max_deliverable_gj_d": "" if r["max_deliverable_gj_d"] == "" else f"{r['max_deliverable_gj_d']:.1f}",
                "metered_net_withdrawal_gj_d": f"{r['actual_net_withdrawal_gj_d']:.1f}",
            })

    # 4. thermal_unit_register.xlsx
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Active_Thermal_Units"
    ws1.append([
        "unit_id", "station_name", "technology", "primary_fuel_basis",
        "winter_rated_mw", "full_load_heat_rate_gj_mwh", "historical_eford",
        "verified_onsite_distillate_hours", "status_winter_2028"
    ])
    for u in core.THERMAL_UNITS:
        ws1.append([u[0], u[1], u[2], u[3], u[4], u[5], u[6], u[7], "ACTIVE"])
    _style_header(ws1, 9)
    _autofit(ws1)

    ws2 = wb.create_sheet("Gas_Field_TieIns")
    ws2.append([
        "project_id", "field_name", "status", "target_online_date",
        "incremental_peak_day_tj_d", "notes"
    ])
    ws2.append(["TIE-2027-KUP9", "Kupe South-9", "APPROVED_FID", "2027-10-15", core.APPROVED_TIEIN_TJ_D,
                "Approved offshore infill well connected to Kupe production station"])
    ws2.append(["TIE-2030-EXP2", "Taranaki Deep-2", "UNCONSENTED_EXPLORATION", "2030-06-01", 22.0,
                "Post-2028 unconsented prospect; outside Winter 2028/29 horizon"])
    ws2.append(["UGS-NAMEPLATE", "Ahuroa UGS Facility", "EXISTING_RATED", "2011-05-01", 65.0,
                "Facility maximum rated withdrawal at full 14.0 PJ working gas inventory (nameplate reference)"])
    _style_header(ws2, 6)
    _autofit(ws2)

    p4 = os.path.join(target_dir, "thermal_unit_register.xlsx")
    wb.save(p4)
    creator, created, modified = FILE_STAMPS["thermal_unit_register.xlsx"]
    postprocess.normalize_ooxml(p4, creator, creator, created, modified,
                                title="North Island Active Thermal Fleet and Approved Gas Tie-In Register",
                                excel=True, company=ORG)


def _write_gxp_hvdc_files(target_dir: str, mkt_sys: dict):
    rng = np.random.default_rng(20281511)
    # 1. gxp_hourly_demand_and_prices_2021_2026.csv (22,032 valid + 84 authentic SENSOR_FREEZE rows)
    p1 = os.path.join(target_dir, "gxp_hourly_demand_and_prices_2021_2026.csv")
    recs = mkt_sys["hourly_records"]
    freeze_indices = set(int(i) for i in rng.choice(len(recs) - 10, size=84, replace=False) + 5)
    with open(p1, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow([
            "timestamp_nzst", "winter_year", "month", "hour_nzst", "day_type",
            "ni_hdd16_degc", "north_island_load_mw", "wholesale_node_price_nzd_mwh",
            "thermal_forced_trip_mw", "meter_status"
        ])
        for idx, r in enumerate(recs):
            y, di, hr, ds, d_met, d_nat, p_spot, p_48, curt, trip, hdd, wk, mo, m_flag, m_der = r
            ts = f"{ds}T{hr:02d}:00:00+12:00"
            w.writerow([
                ts, y, mo, hr, "WEEKDAY" if wk else "WEEKEND",
                f"{hdd:.3f}", f"{d_met:.2f}", f"{p_spot:.2f}", f"{trip:.1f}", "OK"
            ])
            if idx in freeze_indices:
                # Authentic SCADA RTU sensor-freeze row tagged SENSOR_FREEZE (must be filtered by meter_status == OK)
                w.writerow([
                    f"{ds}T{hr:02d}:30:00+12:00", y, mo, hr, "WEEKDAY" if wk else "WEEKEND",
                    f"{hdd:.3f}", f"{d_met * 0.72:.2f}", f"{p_spot:.2f}", "0.0", "SENSOR_FREEZE"
                ])

    # 2. gxp_zone_daily_peak_2021_2026.csv (7,344 rows)
    p2 = os.path.join(target_dir, "gxp_zone_daily_peak_2021_2026.csv")
    with open(p2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=["date", "winter_year", "zone_id", "zone_name", "evening_peak_load_mw"])
        w.writeheader()
        for r in mkt_sys["zone_daily_rows"]:
            w.writerow({
                "date": r["date"],
                "winter_year": r["year"],
                "zone_id": r["zone_id"],
                "zone_name": r["zone_name"],
                "evening_peak_load_mw": f"{r['evening_peak_load_mw']:.2f}",
            })

    # 3. hvdc_outages_and_transfers_2021_2026.csv (918 rows)
    p3 = os.path.join(target_dir, "hvdc_outages_and_transfers_2021_2026.csv")
    with open(p3, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=[
            "date", "winter_year", "outage_type", "hvdc_north_limit_mw",
            "hvdc_planned_derate_mw", "hvdc_north_flow_mw", "si_hydro_scarcity_index"
        ])
        w.writeheader()
        for r in mkt_sys["hvdc_daily_rows"]:
            w.writerow({
                "date": r["date"],
                "winter_year": r["year"],
                "outage_type": r["outage_type"],
                "hvdc_north_limit_mw": f"{r['hvdc_north_limit_mw']:.1f}",
                "hvdc_planned_derate_mw": f"{r['hvdc_planned_derate_mw']:.1f}",
                "hvdc_north_flow_mw": f"{r['hvdc_actual_north_mw']:.1f}",
                "si_hydro_scarcity_index": f"{r['si_hydro_scarcity_index']:.3f}",
            })


def _write_waikato_files(target_dir: str, wk_sys: dict):
    rng = np.random.default_rng(20281512)
    # 1. waikato_hourly_telemetry_2021_2026.csv (43,824 valid + 96 SCADA_MAINT rows)
    p1 = os.path.join(target_dir, "waikato_hourly_telemetry_2021_2026.csv")
    n_h = wk_sys["n_h"]
    t0 = wk_sys["t0"]
    elev = wk_sys["elev"]
    gp = wk_sys["gate_pct"]
    qt = wk_sys["q_taupo"]
    Q_st = wk_sys["Q_st"]
    P_st = wk_sys["P_st"]
    H_tail = wk_sys["H_tail_st"]
    maint_indices = set(int(i) for i in rng.choice(n_h - 10, size=96, replace=False) + 5)

    st_codes = [s[0] for s in core.WAIKATO_STATIONS]
    header = ["timestamp_nzst", "telemetry_status", "taupo_elev_m", "taupo_gate_open_pct", "taupo_outflow_m3s"]
    for sc in st_codes:
        header.extend([f"{sc}_q_m3s", f"{sc}_tailwater_rise_m", f"{sc}_gen_mw"])

    with open(p1, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(header)
        for i in range(n_h):
            ts = (t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%d %H:%M:%S")
            row = [ts, "VALID", f"{elev[i]:.3f}", f"{gp[i]:.1f}", f"{qt[i]:.2f}"]
            for k in range(len(st_codes)):
                row.extend([f"{Q_st[k, i]:.2f}", f"{H_tail[k, i]:.3f}", f"{P_st[k, i]:.2f}"])
            w.writerow(row)
            if i in maint_indices:
                mrow = [ts.replace(":00:00", ":15:00"), "SCADA_MAINT", f"{elev[i]:.3f}", "0.0", "0.00"]
                for k in range(len(st_codes)):
                    mrow.extend(["0.00", "0.000", "0.00"])
                w.writerow(mrow)

    # 2. waikato_station_specs.xlsx
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Cascade_Stations"
    ws1.append([
        "river_order", "station_id", "station_name", "rated_capacity_mw",
        "max_turbine_discharge_m3s", "gross_design_head_m", "turbine_efficiency",
        "headpond_live_storage_mm3", "p10_lateral_inflow_m3s"
    ])
    for idx, st in enumerate(core.WAIKATO_STATIONS, start=1):
        ws1.append([idx, st[0], st[1], st[2], st[3], st[4], st[5], st[6], st[9]])
    _style_header(ws1, 9)
    _autofit(ws1)

    ws2 = wb.create_sheet("Dry_Year_Benchmark")
    ws2.append(["parameter", "value", "unit", "description"])
    ws2.append(["statutory_taupo_dry_elev_m", core.STATUTORY_TAUPO_DRY_ELEV_M, "m ASL", "P10 dry-winter starting Lake Taupo operating elevation"])
    ws2.append(["cold_snap_horizon_days", 5, "days", "Consecutive days of dry-winter cold-snap dispatch"])
    ws2.append(["evening_peak_hours_nzst", "17,18,19,20", "hour_of_day", "Uniform 4-hour evening peak window (17:00-21:00 NZST)"])
    ws2.append(["morning_peak_hours_nzst", "7,8,9,10", "hour_of_day", "4-hour morning peak window (07:00-11:00 NZST)"])
    ws2.append(["morning_min_fraction_of_evening", core.STATUTORY_MORNING_FRAC, "ratio", "Minimum morning peak dispatch relative to evening peak"])
    ws2.append(["headpond_end_of_horizon_rule", "NON_DEPLETING_PERIODIC", "rule", "Headpond storage returns to starting level across the 5-day sequence"])
    _style_header(ws2, 4)
    _autofit(ws2)

    p2 = os.path.join(target_dir, "waikato_station_specs.xlsx")
    wb.save(p2)
    creator, created, modified = FILE_STAMPS["waikato_station_specs.xlsx"]
    postprocess.normalize_ooxml(p2, creator, creator, created, modified,
                                title="Waikato River Eight-Station Hydro Cascade Engineering Specifications",
                                excel=True, company=ORG)

    # 3. waikato_consent_rules.xml
    root = ET.Element("WaikatoResourceConsents", attrib={"authority": "Waikato Regional Council", "effective": "2024-07-01"})
    taupo_el = ET.SubElement(root, "LakeTaupoControl")
    ET.SubElement(taupo_el, "MinOperatingElevationMeters").text = "355.85"
    ET.SubElement(taupo_el, "MaxOperatingElevationMeters").text = "357.25"
    ET.SubElement(taupo_el, "StatutoryDryYearBenchmarkMeters").text = f"{core.STATUTORY_TAUPO_DRY_ELEV_M:.2f}"
    kpo_el = ET.SubElement(root, "KarapiroMinimumFlow")
    ET.SubElement(kpo_el, "StationID").text = "KPO"
    ET.SubElement(kpo_el, "ContinuousMinOutflowM3s").text = f"{core.STATUTORY_KARAPIRO_MIN_M3S:.1f}"
    ET.SubElement(kpo_el, "EnforcementBasis").text = "24x7 hourly minimum total discharge (turbine plus spill)"
    ponds_el = ET.SubElement(root, "HeadpondOperatingBands")
    for st in core.WAIKATO_STATIONS:
        pe = ET.SubElement(ponds_el, "Station", attrib={"id": st[0], "name": st[1]})
        ET.SubElement(pe, "LiveStorageMm3").text = f"{st[6]:.2f}"
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    p3 = os.path.join(target_dir, "waikato_consent_rules.xml")
    tree.write(p3, encoding="utf-8", xml_declaration=True)


def _write_distractors(target_dir: str):
    """Three unlabelled authentic New Zealand energy distractors (excluded by TOR Section 1)."""
    rng = np.random.default_rng(20281599)

    # Distractor 1: retail_icp_tariff_switches_2025_2026.csv
    p1 = os.path.join(target_dir, "retail_icp_tariff_switches_2025_2026.csv")
    distributors = ["Vector", "Powerco", "Wellington Electricity", "WEL Networks", "Unison", "Northpower"]
    retailers = ["Genesis", "Mercury", "Contact", "Meridian", "Octopus NZ", "Flick"]
    with open(p1, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(["month", "distributor", "gaining_retailer", "losing_retailer", "icp_switches", "avg_annual_bill_nzd"])
        for y in (2025, 2026):
            for m in range(1, 13):
                if y == 2026 and m > 11:
                    continue
                for d in distributors:
                    for r in retailers:
                        lo = retailers[(retailers.index(r) + int(rng.integers(1, 5))) % len(retailers)]
                        sw = int(rng.integers(45, 620))
                        bill = round(float(rng.normal(2480.0, 210.0)), 2)
                        w.writerow([f"{y}-{m:02d}", d, r, lo, sw, f"{bill:.2f}"])

    # Distractor 2: commercial_ev_charger_sessions_2026.csv
    p2 = os.path.join(target_dir, "commercial_ev_charger_sessions_2026.csv")
    hubs = ["Bombay DC Hub", "Taupo Superhub", "Hamilton Base", "Palmerston North Hub", "Wellington Ferry", "Whangarei North"]
    with open(p2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(["session_id", "date", "hub_name", "connector_kw", "energy_kwh", "dwell_minutes", "tariff_nzd_kwh"])
        d0 = dt.date(2026, 5, 1)
        for i in range(1650):
            dd = d0 + dt.timedelta(days=int(rng.integers(0, 153)))
            hub = hubs[int(rng.integers(0, len(hubs)))]
            ckw = int(rng.choice([50, 120, 150, 300]))
            kwh = round(float(rng.gamma(3.8, 7.5)), 2)
            dwell = round(max(6.0, kwh / (ckw * 0.52) * 60.0 + float(rng.normal(0.0, 4.0))), 1)
            tariff = round(float(rng.choice([0.75, 0.80, 0.85, 0.90])), 2)
            w.writerow([f"EVS-2026-{i+1:05d}", dd.isoformat(), hub, ckw, f"{kwh:.2f}", f"{dwell:.1f}", f"{tariff:.2f}"])

    # Distractor 3: residential_rooftop_pv_consents_2025.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Rooftop_PV_Consents"
    ws.append(["council_region", "quarter", "approved_installations", "avg_inverter_kw", "battery_paired_pct", "total_consent_kw"])
    councils = ["Auckland", "Waikato", "Bay of Plenty", "Taranaki", "Manawatu-Whanganui", "Hawkes Bay", "Wellington", "Northland"]
    for c in councils:
        for q in ("2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4"):
            n_inst = int(rng.integers(120, 980))
            avg_kw = round(float(rng.uniform(5.2, 7.4)), 2)
            bpct = round(float(rng.uniform(22.0, 46.0)), 1)
            ws.append([c, q, n_inst, avg_kw, bpct, round(n_inst * avg_kw, 1)])
    _style_header(ws, 6)
    _autofit(ws)
    p3 = os.path.join(target_dir, "residential_rooftop_pv_consents_2025.xlsx")
    wb.save(p3)
    creator, created, modified = FILE_STAMPS["residential_rooftop_pv_consents_2025.xlsx"]
    postprocess.normalize_ooxml(p3, creator, creator, created, modified,
                                title="North Island Residential Rooftop Solar Consent Summary 2025",
                                excel=True, company=ORG)


def build_pack(res: dict | None = None):
    """Generate the complete target/ directory and deterministic target.zip."""
    if res is None:
        res = core.build_and_prove()
    target_dir = os.path.join(TASK_DIR, "target")
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)

    _write_tor_pdf(target_dir)
    _write_plan_json(target_dir)
    _write_noaa_csv(target_dir, res["weather"])
    _write_gas_files(target_dir, res["gas_sys"])
    _write_gxp_hvdc_files(target_dir, res["mkt_sys"])
    _write_waikato_files(target_dir, res["wk_sys"])
    _write_distractors(target_dir)

    # Apply distinct pre-as_of mtimes to every file and build deterministic target.zip
    fallback_mtimes = {fn: _iso_to_dt(mod) for fn, (_, _, mod) in FILE_STAMPS.items()}
    postprocess.own_mtimes(target_dir, fallback_mtimes)
    target_zip = os.path.join(TASK_DIR, "target.zip")
    postprocess.zip_folder(target_dir, target_zip, zone="Pacific/Auckland")
    return target_dir, target_zip


if __name__ == "__main__":
    td, tz = build_pack()
    print(f"Built pack under {td} ({len(os.listdir(td))} files) -> {tz} ({os.path.getsize(tz):,} bytes)")
