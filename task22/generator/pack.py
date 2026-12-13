#!/usr/bin/env python3
"""Input pack writer for task22 Architecture 13 (Jysk-Fynsk Elnet A/S).

Emits all 13 usable files across 9 formats under target/:
  1. feeder_daily_outage_telemetry_2021_2025.csv (43,824 rows, April 2024 kWh->MWh cutover)
  2. feeder_hourly_storm_weather_2021_2025.csv   (43,824 rows, hourly Jutland/Funen meteorology)
  3. substation_bus_tie_journal_2021_2025.jsonl  (append-only NDJSON with journal_rev supersession)
  4. jfen_grid_telemetry.sqlite                  (3 relational operational registers)
  5. quarterly_corridor_maintenance_2021_2025.csv (4,800 feeder-quarter rows)
  6. municipal_corridor_permits_2021_2025.xml    (320 municipality-quarter XML permit records)
  7. storm_outage_regulatory_ledger_2021_2025.csv (3,652 daily corridor regulatory ENS rows)
  8. mobile_genset_run_ledger_2021_2025.tsv      (trailer dispatch & exercise log through 2026-01-01)
  9. jfen_2028_restructuring_plan.xlsx           (4-sheet 2028 capital/operating plan)
 10. jfen_2028_reliability_standard.pdf          (JFEN-REL-2028-04 via LibreOffice Writer)
 11. ot_migration_notice_2024.txt                (routine 18 March 2024 OT operational notice)
 12. offshore_wind_interconnector_flows_2025.json (distractor #1: 400 kV transmission JSON)
 13. district_heating_chp_dispatch_2025.xlsx     (distractor #2: municipal CHP thermal XLSX)
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import docs  # noqa: E402
import postprocess  # noqa: E402
import world as world_mod  # noqa: E402

HEADER_FILL = PatternFill("solid", fgColor="1E3A5F")
HEADER_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10, color="111111")
THIN_SIDE = Side(style="thin", color="D0D7DE")
GRID_BORDER = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def _style_sheet(ws, col_widths, num_fmts=None):
    ws.freeze_panes = "A2"
    ws.views.sheetView[0].showGridLines = True
    for col_idx, width in enumerate(col_widths, start=1):
        col_let = openpyxl.utils.get_column_letter(col_idx)
        ws.column_dimensions[col_let].width = width
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = GRID_BORDER
    ws.row_dimensions[1].height = 24
    for r in range(2, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.border = GRID_BORDER
            if num_fmts and c in num_fmts:
                cell.number_format = num_fmts[c]


def _write_feeder_daily_csv(out_path, w):
    d1 = w["d1"]
    dates = w["dates"]
    sub_meta = w["sub_meta"]
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "record_date", "substation_id", "feeder_id", "source_system",
            "feeder_peak_load_mw", "substation_air_c", "substation_wind_ms",
            "outage_energy_val",
        ])
        n = len(d1["sub_id"])
        for i in range(n):
            s_idx = int(d1["sub_id"][i])
            f_side = int(d1["fdr_id"][i]) % 2
            d_idx = int(d1["day_id"][i])
            d_obj = dates[d_idx]
            s_info = sub_meta[s_idx]
            load_mw = round(float(d1["own_u"][i]) * s_info["rating_mw"], 5)
            temp_c = round(float(d1["temp"][i]), 3)
            wind_ms = round(float(d1["wind"][i]), 3)
            mwh = float(d1["outage_mwh"][i])
            if d_obj < world_mod.CUTOVER_DATE:
                src = "DMS_CLASSIC"
                val = round(mwh * 1000.0, 3)  # kWh pre-2024-04-01
            else:
                src = "NETCONTROL_V5"
                val = round(mwh, 6)           # MWh from 2024-04-01
            wr.writerow([
                d_obj.isoformat(),
                s_info["id"],
                s_info["feeders"][f_side],
                src,
                f"{load_mw:.5f}",
                f"{temp_c:.3f}",
                f"{wind_ms:.3f}",
                f"{val:.3f}" if src == "DMS_CLASSIC" else f"{val:.6f}",
            ])


def _write_hourly_weather_csv(out_path, w):
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "timestamp_local", "timestamp_utc", "west_jutland_gust_ms",
            "kattegat_sleet_mm_hr", "regional_air_c", "barometric_pressure_hpa",
        ])
        for loc_iso, utc_iso, gust, sleet, temp_c, press in w["hourly_weather"]:
            wr.writerow([
                loc_iso,
                utc_iso,
                f"{gust:.4f}",
                f"{sleet:.4f}",
                f"{temp_c:.2f}",
                f"{press:.1f}",
            ])


def _write_bus_tie_jsonl(out_path, w):
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for rec in w["journal_entries"]:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")


def _write_sqlite(out_path, w):
    if os.path.exists(out_path):
        os.remove(out_path)
    conn = sqlite3.connect(out_path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE substation_transformer_register (
            substation_id TEXT PRIMARY KEY,
            substation_name TEXT NOT NULL,
            region TEXT NOT NULL,
            zone_class TEXT NOT NULL,
            feeder_a_id TEXT NOT NULL,
            feeder_b_id TEXT NOT NULL,
            single_bank_rating_mw REAL NOT NULL,
            transformer_age_years REAL NOT NULL,
            targeted_rural_scope TEXT NOT NULL
        )
    """)
    for s in w["sub_meta"]:
        cur.execute(
            "INSERT INTO substation_transformer_register VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                s["id"], s["name"], s["region"], s["zone_class"],
                s["feeders"][0], s["feeders"][1],
                float(s["rating_mw"]), float(s["age_years"]),
                "YES" if s["targeted"] else "NO",
            ),
        )

    cur.execute("""
        CREATE TABLE corridor_feeder_register (
            feeder_code TEXT PRIMARY KEY,
            municipality_code TEXT NOT NULL,
            municipality_name TEXT NOT NULL,
            corridor_class TEXT NOT NULL,
            line_km REAL NOT NULL,
            connected_customers INTEGER NOT NULL,
            commissioning_year INTEGER NOT NULL
        )
    """)
    # Insert in a deterministic non-alphabetical order (by commissioning_year, line_km, feeder_code)
    fdrs_sorted = sorted(w["corridor_feeders"], key=lambda x: (x["commissioning_year"], x["line_km"], x["feeder_code"]))
    for f in fdrs_sorted:
        cur.execute(
            "INSERT INTO corridor_feeder_register VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                f["feeder_code"], f["municipality_code"], f["municipality_name"],
                f["corridor_class"], float(f["line_km"]), int(f["connected_customers"]),
                int(f["commissioning_year"]),
            ),
        )

    cur.execute("""
        CREATE TABLE dms_schema_cutover_log (
            migration_id TEXT PRIMARY KEY,
            effective_date TEXT NOT NULL,
            prior_system TEXT NOT NULL,
            new_system TEXT NOT NULL,
            prior_energy_unit TEXT NOT NULL,
            new_energy_unit TEXT NOT NULL,
            unit_divisor_to_mwh REAL NOT NULL,
            approved_by TEXT NOT NULL
        )
    """)
    cur.execute(
        "INSERT INTO dms_schema_cutover_log VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            "OT-MIG-2024-07", "2024-04-01", "DMS_CLASSIC", "NETCONTROL_V5",
            "kWh", "MWh", 1000.0, "Osvald Pedersen",
        ),
    )
    conn.commit()
    conn.close()


def _write_corridor_maint_csv(out_path, w):
    d2 = w["d2"]
    fdrs = w["corridor_feeders"]
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "quarter", "feeder_code", "municipality_code", "corridor_class",
            "maint_crew_hrs", "weather_stress_idx", "corridor_outage_mwh",
        ])
        for q_idx, q_str in enumerate(world_mod.QUARTERS):
            for f in fdrs:
                i = f["idx"]
                hrs = round(float(d2["M"][i, q_idx]) * 100.0, 1)
                ws_idx = round(float(d2["W"][i, q_idx]), 4)
                out_mwh = round(float(d2["Y"][i, q_idx]), 4)
                wr.writerow([
                    q_str, f["feeder_code"], f["municipality_code"], f["corridor_class"],
                    f"{hrs:.1f}", f"{ws_idx:.4f}", f"{out_mwh:.4f}",
                ])


def _write_permits_xml(out_path, w):
    root = ET.Element("MunicipalCorridorPermits")
    root.set("operator", world_mod.ORG_NAME)
    root.set("archive_horizon", "2021Q1-2025Q4")
    root.set("schema_version", "2024.1")
    for rec in w["permit_records"]:
        el = ET.SubElement(root, "PermitQuarter")
        el.set("batch_id", rec["permit_batch_id"])
        for k in (
            "municipality_code", "municipality_name", "quarter",
            "approved_corridor_access_days", "road_resurfacing_moratorium_days",
            "shelterbelt_window_days", "permit_clearance_index",
        ):
            child = ET.SubElement(el, k)
            child.text = str(rec[k])
    raw_bytes = ET.tostring(root, encoding="utf-8")
    pretty = minidom.parseString(raw_bytes).toprettyxml(indent="  ", encoding="utf-8")
    with open(out_path, "wb") as fh:
        fh.write(pretty)


def _write_storm_ledger_csv(out_path, w):
    d3 = w["d3"]
    dates = w["dates"]
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow([
            "storm_date", "storm_corridor", "reported_storm_ens_mwh",
            "connected_load_index", "active_leased_trailers", "regulatory_filing_ref",
        ])
        for d_idx, d_obj in enumerate(dates):
            l_idx = float(d3["load_idx"][d_idx])
            tr = int(d3["trailers"][d_idx])
            ref = f"FORSYNING-{d_obj.year}-Q{(d_obj.month - 1) // 3 + 1}"
            wr.writerow([
                d_obj.isoformat(), "WEST_GALE", f"{float(d3['R_gale'][d_idx]):.6f}",
                f"{l_idx:.2f}", tr, ref,
            ])
            wr.writerow([
                d_obj.isoformat(), "KATTEGAT_SLEET", f"{float(d3['R_sleet'][d_idx]):.6f}",
                f"{l_idx:.2f}", tr, ref,
            ])


def _write_genset_tsv(out_path, w):
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.writer(fh, delimiter="\t")
        wr.writerow([
            "run_ticket_id", "settlement_date", "storm_corridor", "trailer_id",
            "home_depot", "run_mode", "run_hours", "terminal_mwh",
            "delivery_eff", "diesel_liters",
        ])
        for t in w["genset_tickets"]:
            wr.writerow([
                t["run_ticket_id"], t["settlement_date"], t["storm_corridor"],
                t["trailer_id"], t["home_depot"], t["run_mode"],
                f"{t['run_hours']:.2f}", f"{t['terminal_mwh']:.5f}",
                f"{t['delivery_eff']:.6f}", f"{t['diesel_liters']:.1f}",
            ])


def _write_plan_xlsx(out_path, w):
    wb = openpyxl.Workbook()

    # Sheet 1: 2028 Proposal Schedule
    ws1 = wb.active
    ws1.title = "2028 Proposal Schedule"
    ws1.append([
        "proposal_id", "proposal_name", "scope_description",
        "annual_capex_om_saving_dkk_m", "annual_opex_or_lease_dkk_m",
        "net_annual_cash_flow_dkk_m", "voll_dkk_m_per_mwh",
        "reject_below_dkk_m", "approve_at_or_above_dkk_m", "storm_overlap_coeff",
    ])
    ws1.append([
        "P1_BusTie_Consolidation", "Full 12-Substation Bus-Tie Consolidation",
        "Consolidate all 12 dual-bank 60/10 kV primary substations across 210 peak days",
        52.0, 0.0, 52.0, 0.120, 0.0, 22.0, 0.0,
    ])
    ws1.append([
        "P2_Corridor_Maintenance", "Overhead Corridor Maintenance Expansion",
        "Expand steady-state preventive overhead maintenance by 19,200 crew-hours/yr",
        0.0, -21.0, -21.0, 0.120, 0.0, 22.0, 0.0,
    ])
    ws1.append([
        "P3_GenSet_Renewal", "28-Trailer Mobile GenSet Lease Renewal",
        "Renew full 28-trailer Mobile Emergency Generator fleet lease for 2028",
        0.0, -70.0, -70.0, 0.120, 0.0, 22.0, 0.0,
    ])
    ws1.append([
        "P4_Integrated_Package", "Integrated Targeted Ties, Maintenance, and 18-Trailer Fleet",
        "4 rural substations + 19,200 crew-hrs/yr overhead maintenance + 18-trailer fleet",
        20.0, -68.0, -48.0, 0.120, 0.0, 22.0, 0.25,
    ])
    _style_sheet(ws1, [26, 38, 56, 20, 20, 20, 16, 16, 18, 16], {
        4: "#,##0.0", 5: "#,##0.0", 6: "#,##0.0", 7: "0.000", 8: "0.0", 9: "0.0", 10: "0.00",
    })

    # Sheet 2: 2028 Bus-Tie Load Forecast (5,040 rows)
    ws2 = wb.create_sheet("2028 Bus-Tie Load Forecast")
    ws2.append([
        "substation_id", "feeder_id", "planned_date", "day_of_year",
        "forecast_peak_load_mw", "ambient_temp_c", "wind_gust_ms", "targeted_rural_scope",
    ])
    for row in w["plan_2028_rows"]:
        ws2.append([
            row["substation_id"], row["feeder_id"], row["planned_date"],
            row["day_of_year"], row["forecast_peak_load_mw"],
            row["ambient_temp_c"], row["wind_gust_ms"], row["targeted_rural_scope"],
        ])
    _style_sheet(ws2, [15, 14, 14, 13, 21, 16, 15, 20], {
        4: "0", 5: "0.00000", 6: "0.000", 7: "0.000",
    })

    # Sheet 3: 2028 Maintenance Expansion
    ws3 = wb.create_sheet("2028 Maintenance Expansion")
    ws3.append([
        "corridor_class", "active_feeders", "incremental_hrs_per_feeder_qtr",
        "annual_incremental_crew_hrs", "annual_incremental_100hr_units",
        "allocated_annual_opex_dkk_m",
    ])
    ws3.append(["COASTAL_OVERHEAD", 96, 25.0, 9600.0, 96.0, 10.5])
    ws3.append(["INLAND_OVERHEAD", 96, 25.0, 9600.0, 96.0, 10.5])
    ws3.append(["UNDERGROUND_CABLE", 48, 0.0, 0.0, 0.0, 0.0])
    _style_sheet(ws3, [22, 16, 26, 24, 24, 22], {
        2: "0", 3: "0.0", 4: "#,##0.0", 5: "0.0", 6: "0.0",
    })

    # Sheet 4: Mobile GenSet Fleet Specs
    ws4 = wb.create_sheet("Mobile GenSet Fleet Specs")
    ws4.append(["parameter_key", "parameter_value", "unit", "effective_scope"])
    specs = [
        ("nominal_deliverable_cap_per_trailer_zone", 0.45, "MWh/trailer-day", "Each storm corridor independently"),
        ("contracted_dispatch_availability_factor", 0.90, "ratio", "2028 fleet average availability"),
        ("islanding_reach_cap_share", 0.80, "ratio", "Max share of daily gross storm ENS reachable"),
        ("p3_renewal_fleet_size", 28, "trailers", "Proposal 3 standalone renewal"),
        ("p3_annual_lease_cost_dkk_m", 70.0, "DKK M/yr", "Proposal 3 annual lease"),
        ("p4_resized_fleet_size", 18, "trailers", "Proposal 4 integrated package"),
        ("p4_annual_lease_cost_dkk_m", 47.0, "DKK M/yr", "Proposal 4 annual lease"),
        ("connected_load_index_2028", 1.16, "index (2023=1.00)", "2028 projected network load index"),
        ("storm_mitigation_overlap_coeff", 0.25, "ratio", "Proposal 4 maintenance-GenSet overlap"),
        ("storm_mitigation_overlap_cap", 0.40, "ratio", "Proposal 4 maximum overlap haircut"),
    ]
    for row in specs:
        ws4.append(list(row))
    _style_sheet(ws4, [38, 18, 20, 42], {2: "0.00"})

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Benthe Nissen",
        last_by="Benjamin Klausen",
        created="2026-08-29T10:12:00Z",
        modified="2026-09-04T15:41:00Z",
        excel=True,
        company=world_mod.ORG_NAME,
    )


def _write_interconnector_json(out_path, w):
    payload = {
        "report_title": "DK1 400 kV Cross-Border Interconnector and Offshore Wind Interchange Summary 2025",
        "voltage_level_kv": 400,
        "transmission_zone": "DK1_WEST_DENMARK",
        "as_of_date": "2026-02-19",
        "records": w["interconnector_records"],
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def _write_chp_xlsx(out_path, w):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "2025 CHP Thermal Dispatch"
    ws.append([
        "month", "chp_facility", "municipality", "primary_fuel",
        "rated_thermal_mwth", "district_heat_delivered_mwhth",
        "chp_electric_output_mwhe", "thermal_boiler_efficiency_pct",
        "heat_tariff_dkk_per_mwhth",
    ])
    for row in w["chp_rows"]:
        ws.append([
            row["month"], row["chp_facility"], row["municipality"], row["primary_fuel"],
            row["rated_thermal_mwth"], row["district_heat_delivered_mwhth"],
            row["chp_electric_output_mwhe"], row["thermal_boiler_efficiency_pct"],
            row["heat_tariff_dkk_per_mwhth"],
        ])
    _style_sheet(ws, [12, 28, 22, 20, 18, 24, 22, 22, 22], {
        5: "#,##0.0", 6: "#,##0.0", 7: "#,##0.0", 8: "0.00", 9: "#,##0.00",
    })
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Elna Iversen",
        last_by="Elna Iversen",
        created="2026-02-11T08:45:00Z",
        modified="2026-02-14T11:22:00Z",
        excel=True,
        company=world_mod.ORG_NAME,
    )


def build_pack(target_dir, seed=core.DEFAULT_SEED):
    """Write all 13 files into target_dir with distinct pre-as_of mtimes."""
    os.makedirs(target_dir, exist_ok=True)
    w = world_mod.build_world(seed=seed)

    _write_feeder_daily_csv(os.path.join(target_dir, "feeder_daily_outage_telemetry_2021_2025.csv"), w)
    _write_hourly_weather_csv(os.path.join(target_dir, "feeder_hourly_storm_weather_2021_2025.csv"), w)
    _write_bus_tie_jsonl(os.path.join(target_dir, "substation_bus_tie_journal_2021_2025.jsonl"), w)
    _write_sqlite(os.path.join(target_dir, "jfen_grid_telemetry.sqlite"), w)
    _write_corridor_maint_csv(os.path.join(target_dir, "quarterly_corridor_maintenance_2021_2025.csv"), w)
    _write_permits_xml(os.path.join(target_dir, "municipal_corridor_permits_2021_2025.xml"), w)
    _write_storm_ledger_csv(os.path.join(target_dir, "storm_outage_regulatory_ledger_2021_2025.csv"), w)
    _write_genset_tsv(os.path.join(target_dir, "mobile_genset_run_ledger_2021_2025.tsv"), w)
    _write_plan_xlsx(os.path.join(target_dir, "jfen_2028_restructuring_plan.xlsx"), w)
    docs.write_reliability_standard_pdf(os.path.join(target_dir, "jfen_2028_reliability_standard.pdf"))
    docs.write_ot_migration_notice(os.path.join(target_dir, "ot_migration_notice_2024.txt"))
    _write_interconnector_json(os.path.join(target_dir, "offshore_wind_interconnector_flows_2025.json"), w)
    _write_chp_xlsx(os.path.join(target_dir, "district_heating_chp_dispatch_2025.xlsx"), w)

    # Distinct per-file save timestamps strictly before as_of = 2026-09-14
    fallback_stamps = {
        "ot_migration_notice_2024.txt": dt.datetime(2024, 3, 18, 13, 25, 0, tzinfo=dt.timezone.utc),
        "feeder_daily_outage_telemetry_2021_2025.csv": dt.datetime(2026, 1, 14, 7, 18, 0, tzinfo=dt.timezone.utc),
        "feeder_hourly_storm_weather_2021_2025.csv": dt.datetime(2026, 1, 16, 9, 42, 0, tzinfo=dt.timezone.utc),
        "substation_bus_tie_journal_2021_2025.jsonl": dt.datetime(2026, 1, 19, 14, 5, 0, tzinfo=dt.timezone.utc),
        "jfen_grid_telemetry.sqlite": dt.datetime(2026, 1, 22, 16, 31, 0, tzinfo=dt.timezone.utc),
        "quarterly_corridor_maintenance_2021_2025.csv": dt.datetime(2026, 1, 27, 11, 12, 0, tzinfo=dt.timezone.utc),
        "municipal_corridor_permits_2021_2025.xml": dt.datetime(2026, 2, 3, 10, 48, 0, tzinfo=dt.timezone.utc),
        "storm_outage_regulatory_ledger_2021_2025.csv": dt.datetime(2026, 2, 6, 15, 29, 0, tzinfo=dt.timezone.utc),
        "mobile_genset_run_ledger_2021_2025.tsv": dt.datetime(2026, 2, 9, 8, 54, 0, tzinfo=dt.timezone.utc),
        "offshore_wind_interconnector_flows_2025.json": dt.datetime(2026, 2, 19, 12, 17, 0, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, fallback_stamps)
    return w


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "target")
    build_pack(out_dir)
    print(f"Pack built cleanly in {out_dir}: {len(os.listdir(out_dir))} files")
