#!/usr/bin/env python3
"""ag_task4 (Architecture v5) generator/pack.py -- Builds all 12 input pack files under target/ and target.zip.

Imports frozen arrays directly from core.py so every file reflects the exact proved DGP without drift.
All PDFs go through officepdf.build (LibreOffice Writer) and all workbooks through postprocess.normalize_ooxml.
Every file receives its own distinct calendar timestamp strictly before as_of (2025-12-31).
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import core
import officepdf
import postprocess

ORG = "Vltava-Labe Metropolitan Water and Urban Resilience Authority"
AS_OF = "2025-12-31"

# (district_code, district_name, is_historic_core, mean_elevation_m)
DISTRICTS = [
    ("PRG-01", "Praha 1 Stare Mesto", True, 194.0),
    ("PRG-02", "Praha 2 Vinohrady", True, 232.0),
    ("PRG-03", "Praha 3 Zizkov", True, 258.0),
    ("PRG-04", "Praha 4 Nusle", False, 246.0),
    ("PRG-05", "Praha 5 Smichov", True, 212.0),
    ("PRG-06", "Praha 6 Dejvice", False, 265.0),
    ("PRG-07", "Praha 7 Holesovice", True, 192.0),
    ("PRG-08", "Praha 8 Karlin", True, 198.0),
    ("PRG-09", "Praha 9 Vysocany", False, 241.0),
    ("PRG-10", "Praha 10 Vrsovice", False, 236.0),
    ("STC-BE", "Beroun Basin", False, 234.0),
    ("STC-KL", "Kladno Plateau", False, 382.0),
    ("STC-KO", "Kolin Elbe Corridor", False, 208.0),
    ("STC-ME", "Melnik Confluence", False, 168.0),
    ("STC-MB", "Mlada Boleslav", False, 244.0),
    ("STC-NY", "Nymburk Lowlands", False, 191.0),
    ("STC-PB", "Pribram Uplands", False, 488.0),
    ("STC-RK", "Rakovnik Valley", False, 326.0),
]

SUPPLY_NODES = [
    ("VLT-01", "Zelivka Upper Intake", "Sazava-Zelivka", 381.4, 21.8),
    ("VLT-02", "Karanice Alluvial Field", "Jizera-Labe", 174.2, 16.4),
    ("VLT-03", "Podoli Central Treatment", "Lower Vltava", 193.6, 14.9),
    ("VLT-04", "Slapy Cascade Reach", "Middle Vltava", 271.1, 13.7),
    ("VLT-05", "Orlik Storage Head", "Upper Vltava", 347.8, 12.6),
    ("VLT-06", "Berounka Lower Weir", "Berounka", 214.5, 9.8),
    ("VLT-07", "Sazava East Collector", "Sazava", 268.3, 8.9),
    ("VLT-08", "Klicava Reservoir Node", "Rakovnik-Berounka", 294.7, 7.6),
    ("VLT-09", "Jizera North Transfer", "Jizera", 229.0, 11.2),
    ("VLT-10", "Nymburk Elbe Abstraction", "Middle Labe", 188.4, 10.5),
    ("VLT-11", "Kolin Basin Headworks", "Upper-Mid Labe", 201.9, 9.4),
    ("VLT-12", "Melnik Junction Station", "Vltava-Labe", 159.3, 12.1),
    ("VLT-13", "Brandys Gallery Wellfield", "Lower Jizera", 179.8, 8.7),
    ("VLT-14", "Mseno Chalk Aquifer", "Kokorin-Labe", 262.4, 6.8),
    ("VLT-15", "Benesov Uplands Feeder", "Sazava South", 358.1, 7.2),
    ("VLT-16", "Pribram Brdy Catchments", "Litavka", 491.2, 6.4),
    ("VLT-17", "Dobris Southern Transfer", "Kocaba", 369.5, 5.9),
    ("VLT-18", "Kladno West Booster", "Klicava-West", 384.0, 8.3),
    ("VLT-19", "Slany Terrace Wellfield", "Bakovsko", 278.6, 6.1),
    ("VLT-20", "Rakovnik Headwater Link", "Rakovnicky", 322.9, 5.4),
    ("VLT-21", "Ceskobrodsko East Grid", "Vyrovka", 219.7, 6.9),
    ("VLT-22", "Kutna Hora Ridge Main", "Vrchlice", 254.2, 6.2),
    ("VLT-23", "Podebrady Mineral Margin", "Middle Labe", 189.1, 7.5),
    ("VLT-24", "Kralupy Industrial Reach", "Lower Vltava", 171.6, 9.1),
]

# Distinct weekday post-year-end 2025 close timestamps (Fri 2026-01-02 .. Fri 2026-01-09, all <= 2026-01-12)
FILE_STAMPS = {
    "vlmura_operations_context_log.pdf":           ("2026-01-02T08:31:04Z", "2026-01-02T11:47:36Z"),
    "legacy_pipe_utility_archive.tsv":             ("2026-01-02T16:53:14Z", "2026-01-02T16:53:14Z"),
    "vlmura_water_security_surcharge_charter.pdf": ("2026-01-05T09:14:12Z", "2026-01-05T14:22:48Z"),
    "vlmura_tariff_engineering_parameters.json":   ("2026-01-05T15:05:32Z", "2026-01-05T15:05:32Z"),
    "central_bohemia_river_ferry_ridership.json":  ("2026-01-06T12:17:06Z", "2026-01-06T12:17:06Z"),
    "vltava_municipal_park_tree_inventory.tsv":    ("2026-01-06T14:03:54Z", "2026-01-06T14:03:54Z"),
    "vltava_service_block_directory.json":         ("2026-01-07T15:41:10Z", "2026-01-07T15:41:10Z"),
    "vltava_service_block_billing_panel.csv":      ("2026-01-08T13:08:26Z", "2026-01-08T13:08:26Z"),
    "parcel_stormwater_retrofits.csv":             ("2026-01-08T16:19:52Z", "2026-01-08T16:19:52Z"),
    "dry_weather_subsidence_log.sqlite":           ("2026-01-09T09:37:28Z", "2026-01-09T09:37:28Z"),
    "bulk_water_market_monthly.xlsx":              ("2026-01-08T07:45:18Z", "2026-01-09T14:12:44Z"),
    "basin_hydrology_components_monthly.tsv":      ("2026-01-09T15:26:40Z", "2026-01-09T15:26:40Z"),
}


def _parse_utc(iso_str):
    return dt.datetime.strptime(iso_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def _fmt_cz(val, dec=6):
    return f"{val:.{dec}f}".replace(".", ",")


def _make_nonsequential_ids(n, prefix, seed):
    rng = np.random.default_rng(seed)
    steps = rng.integers(2, 11, size=n)
    nums = 10400 + np.cumsum(steps)
    perm = rng.permutation(n)
    return [f"{prefix}-{int(nums[i]):06d}" for i in perm]


def write_step1_files(target_dir, s1):
    arr = s1["arrays"]
    is_comm, X, Y, W = arr["is_comm"], arr["X"], arr["Y"], arr["W"]
    N, T = X.shape
    years = [2021, 2022, 2023, 2024, 2025]
    rng = np.random.default_rng(40511)

    block_ids = _make_nonsequential_ids(N, "VLB", 40512)
    dist_idx = rng.integers(0, len(DISTRICTS), size=N)

    # Exact registered connection counts summing to 700,000 residential and 300,000 commercial
    res_mask = (is_comm == 0)
    comm_mask = (is_comm == 1)
    n_res = int(res_mask.sum())
    n_comm = int(comm_mask.sum())

    def alloc_counts(n_grp, total, lo, hi):
        raw = rng.integers(lo, hi, size=n_grp)
        scaled = np.round(raw * (total / raw.sum())).astype(int)
        diff = int(total - scaled.sum())
        for k in range(abs(diff)):
            scaled[k % n_grp] += (1 if diff > 0 else -1)
        assert int(scaled.sum()) == total
        return scaled

    conns = np.zeros(N, dtype=int)
    conns[res_mask] = alloc_counts(n_res, 700000, 140, 340)
    conns[comm_mask] = alloc_counts(n_comm, 300000, 95, 245)

    # Directory JSON (sorted by block_id so residential and commercial blocks interleave naturally)
    dir_rows = []
    for i in range(N):
        dcode, dname, _, base_elev = DISTRICTS[dist_idx[i]]
        dir_rows.append({
            "block_id": block_ids[i],
            "district_code": dcode,
            "district_name": dname,
            "customer_class": "COMMERCIAL" if is_comm[i] == 1 else "RESIDENTIAL",
            "registered_connections": int(conns[i]),
            "pressure_zone_elevation_m": round(float(base_elev + rng.normal(0.0, 5.5)), 1),
        })
    dir_rows.sort(key=lambda r: r["block_id"])
    with open(os.path.join(target_dir, "vltava_service_block_directory.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({
            "authority": ORG,
            "as_of": AS_OF,
            "register_version": "VLMURA-BLK-2025-Q4",
            "blocks": dir_rows,
        }, fh, indent=2)

    # Large messy CSV #1: 24,000 rows, semicolon delimiter, Czech comma decimal, 2021 legacy CZK/1000m3 unit!
    notes_pool = [
        "", "", "", "", "", "", "", "",
        "telemetry read verified",
        "meter seal audited Q4",
        "seasonal flushing logged",
        "manual register reconciliation",
        "sub-zone valve balance check",
    ]
    row_order = rng.permutation(N * T)
    csv_path = os.path.join(target_dir, "vltava_service_block_billing_panel.csv")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow([
            "block_id", "fiscal_year", "tariff_unit", "surcharge_reported",
            "annual_draw_m3_per_conn", "cooling_degree_idx", "billing_officer_note",
        ])
        for flat_idx in row_order:
            i = int(flat_idx // T)
            t = int(flat_idx % T)
            fy = years[t]
            if fy == 2021:
                unit = "CZK/1000m3"
                surch = X[i, t] * 1000.0
                surch_str = _fmt_cz(surch, 3)
            else:
                unit = "CZK/m3"
                surch_str = _fmt_cz(X[i, t], 6)
            note = notes_pool[int(rng.integers(0, len(notes_pool)))]
            w.writerow([
                block_ids[i],
                fy,
                unit,
                surch_str,
                _fmt_cz(Y[i, t], 6),
                _fmt_cz(W[i, t], 6),
                note,
            ])


def write_step2_files(target_dir, s2):
    arr = s2["arrays"]
    X, is_core, A, Y, Z1, Z2, W1, W2 = (
        arr["X"], arr["is_core"], arr["A"], arr["Y"],
        arr["Z1"], arr["Z2"], arr["W1"], arr["W2"],
    )
    N = len(Y)
    rng = np.random.default_rng(40521)

    core_d = [d[0] for d in DISTRICTS if d[2]]
    outer_d = [d[0] for d in DISTRICTS if not d[2]]
    canon_ids = _make_nonsequential_ids(N, "CZ-PRG", 40522)

    # Large messy CSV #2: 22,000 rows with realistic leading/trailing whitespace & lowercase cz- prefix quirks (~8%)
    csv_order = rng.permutation(N)
    csv_path = os.path.join(target_dir, "parcel_stormwater_retrofits.csv")
    with open(csv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow([
            "cadastral_parcel_id", "district_code", "is_historic_core",
            "retrofit_spend_kczk_ha", "storm_flood_loss_2025_kczk_ha",
            "impervious_idx", "slope_idx", "elevation_idx", "building_age_idx", "density_idx",
        ])
        for idx_i in csv_order:
            i = int(idx_i)
            ic = int(is_core[i])
            dcode = core_d[int(rng.integers(0, len(core_d)))] if ic == 1 else outer_d[int(rng.integers(0, len(outer_d)))]
            pid = canon_ids[i]
            u_mess = rng.random()
            if u_mess < 0.04:
                pid_out = " " + pid + " "
            elif u_mess < 0.075:
                pid_out = pid.lower()
            elif u_mess < 0.095:
                pid_out = " " + pid.lower()
            else:
                pid_out = pid
            w.writerow([
                pid_out, dcode, ic,
                f"{A[i]:.6f}", f"{Y[i]:.6f}",
                f"{X[i, 0]:.6f}", f"{X[i, 1]:.6f}", f"{X[i, 2]:.6f}", f"{X[i, 3]:.6f}", f"{X[i, 4]:.6f}",
            ])

    # TSV: 1985-2010 legacy municipal utility maintenance archive
    tsv_order = rng.permutation(N)
    decades = ["1985-1992", "1993-2001", "2002-2010"]
    tsv_path = os.path.join(target_dir, "legacy_pipe_utility_archive.tsv")
    with open(tsv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow([
            "cadastral_parcel_id", "clay_main_break_index",
            "street_excavation_permit_index", "pipe_vintage_decade",
        ])
        for idx_i in tsv_order:
            i = int(idx_i)
            w.writerow([
                canon_ids[i],
                f"{Z1[i]:.6f}",
                f"{Z2[i]:.6f}",
                decades[int(rng.integers(0, len(decades)))],
            ])

    # SQLite: Dry-season (zero-precipitation) pavement subsidence and cellar dampness log (100% deterministic bytes)
    db_path = os.path.join(target_dir, "dry_weather_subsidence_log.sqlite")
    if os.path.exists(db_path):
        os.remove(db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=DELETE;")
    cur.execute("PRAGMA page_size=4096;")
    cur.execute("""
        CREATE TABLE cadastral_districts (
            district_code TEXT PRIMARY KEY,
            district_name TEXT NOT NULL,
            historic_core_flag INTEGER NOT NULL
        );
    """)
    cur.executemany(
        "INSERT INTO cadastral_districts VALUES (?, ?, ?);",
        [(d[0], d[1], 1 if d[2] else 0) for d in DISTRICTS],
    )
    cur.execute("""
        CREATE TABLE dry_season_parcel_incidents (
            cadastral_parcel_id TEXT PRIMARY KEY,
            dry_season_surface_settling_index REAL NOT NULL,
            dry_season_cellar_dampness_index REAL NOT NULL,
            inspection_season TEXT NOT NULL
        );
    """)
    seasons = ["2024-DRY-SUM", "2024-DRY-AUT", "2025-DRY-SPR", "2025-DRY-SUM"]
    s_choices = rng.choice(seasons, size=N, p=[0.31, 0.23, 0.19, 0.27])
    rows_sql = sorted(
        (canon_ids[i], round(float(W1[i]), 6), round(float(W2[i]), 6), str(s_choices[i]))
        for i in range(N)
    )
    cur.executemany("INSERT INTO dry_season_parcel_incidents VALUES (?, ?, ?, ?);", rows_sql)
    conn.commit()
    conn.close()


def write_step3_files(target_dir, s3):
    arr = s3["arrays"]
    P, W, V, S = arr["P"], arr["W"], arr["V"], arr["S"]
    R_nodes, T = P.shape

    # Exact 6-decimal-place quantized components so W+V+S == Q identically in shipped files
    Wr = np.round(W, 6)
    Vr = np.round(V, 6)
    Sr = np.round(S, 6)
    Qr = np.round(Wr + Vr + Sr, 6)
    Pr = np.round(P, 6)

    # Monthly labels 2006-01 to 2025-12 (240 months)
    ym_labels = [f"{2006 + t // 12:04d}-{1 + t % 12:02d}" for t in range(T)]

    # 1. TSV: basin_hydrology_components_monthly.tsv (5,760 rows)
    tsv_path = os.path.join(target_dir, "basin_hydrology_components_monthly.tsv")
    with open(tsv_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow([
            "node_id", "year_month",
            "surface_runoff_anomaly_mm3", "interbasin_transfer_anomaly_mm3", "aquifer_yield_anomaly_mm3",
        ])
        for r in range(R_nodes):
            nid = SUPPLY_NODES[r][0]
            for t in range(T):
                w.writerow([nid, ym_labels[t], f"{Wr[r, t]:.6f}", f"{Vr[r, t]:.6f}", f"{Sr[r, t]:.6f}"])

    # 2. Multi-sheet agency Excel workbook: bulk_water_market_monthly.xlsx
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Wholesale_Clearing_Prices"
    ws2 = wb.create_sheet("Supply_Node_Registry")

    title_font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    sub_font = Font(name="Calibri", size=9.5, italic=True, color="4A5568")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    thin = Side(style="thin", color="CBD5E0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # 4-row agency metadata banner
    ws1["A1"] = "VLTAVA-LABE METROPOLITAN WATER AND URBAN RESILIENCE AUTHORITY"
    ws1["A1"].font = title_font
    ws1["A2"] = "Wholesale Bulk-Water Clearing Ledger (24 Regional Supply Nodes, 2006-01 through 2025-12)"
    ws1["A2"].font = sub_font
    ws1["A3"] = "Currency: CZK 2025 constant per cubic meter | Supply anomaly unit: million cubic meters per month (Mm3/mo)"
    ws1["A3"].font = sub_font
    ws1["A4"] = "Published by Bulk Supply Clearing Desk (Jan Stejskal) | Cut-off: 2025-12-31 | Series ID: VLM-BW-2025-12"
    ws1["A4"].font = sub_font

    headers1 = ["node_id", "year_month", "clearing_price_czk_m3", "net_bulk_supply_anomaly_mm3"]
    for col_i, h in enumerate(headers1, 1):
        c = ws1.cell(row=6, column=col_i, value=h)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center")
        c.border = border

    row_i = 7
    for r in range(R_nodes):
        nid = SUPPLY_NODES[r][0]
        for t in range(T):
            ws1.cell(row=row_i, column=1, value=nid)
            ws1.cell(row=row_i, column=2, value=ym_labels[t])
            c3 = ws1.cell(row=row_i, column=3, value=float(Pr[r, t]))
            c3.number_format = "0.0000"
            c4 = ws1.cell(row=row_i, column=4, value=float(Qr[r, t]))
            c4.number_format = "0.0000"
            row_i += 1

    for col_let, w_col in [("A", 14), ("B", 14), ("C", 24), ("D", 28)]:
        ws1.column_dimensions[col_let].width = w_col
    ws1.freeze_panes = "A7"

    ws2["A1"] = "VLMURA Regional Wholesale Bulk-Water Supply Node Registry"
    ws2["A1"].font = title_font
    ws2["A2"] = "Reference elevations and long-term normal monthly basin yields (as of 2025-12-31)"
    ws2["A2"].font = sub_font
    headers2 = ["node_id", "station_name", "hydrologic_basin", "intake_elevation_m", "baseline_yield_mm3_mo"]
    for col_i, h in enumerate(headers2, 1):
        c = ws2.cell(row=4, column=col_i, value=h)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center")
        c.border = border
    for idx_n, nd in enumerate(SUPPLY_NODES, 5):
        for col_i, val in enumerate(nd, 1):
            c = ws2.cell(row=idx_n, column=col_i, value=val)
            c.border = border
            if col_i in (4, 5):
                c.number_format = "0.0"
    for col_let, w_col in [("A", 12), ("B", 28), ("C", 20), ("D", 20), ("E", 24)]:
        ws2.column_dimensions[col_let].width = w_col
    ws2.freeze_panes = "A5"

    xlsx_path = os.path.join(target_dir, "bulk_water_market_monthly.xlsx")
    wb.save(xlsx_path)
    cr, mod = FILE_STAMPS["bulk_water_market_monthly.xlsx"]
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Jan Stejskal",
        last_by="Jan Stejskal",
        created=cr,
        modified=mod,
        title="Wholesale Bulk-Water Clearing Ledger 2006-2025",
        excel=True,
        company=ORG,
    )


def write_params_and_distractors(target_dir):
    # 1. Engineering parameters JSON
    params = {
        "authority": ORG,
        "charter_reference": "VLMURA-TAR-2026-01",
        "effective_period": "2027-2031",
        "as_of": AS_OF,
        "currency": "CZK (2025 constant)",
        "statutory_surcharge_tiers_czk_m3": [int(t) for t in core.TARIFF_TIERS],
        "baseline_metropolitan_draw_mm3_yr": core.Q0_MM3_YR,
        "ring_fenced_stormwater_retrofit_share": core.ALPHA_RET,
        "convex_retrofit_deployment_friction_czk_m_inv": core.KAPPA_DEPLOY,
        "metropolitan_connection_weights": {
            "residential_share": core.RES_SHARE,
            "commercial_share": core.COMM_SHARE,
            "total_registered_connections": 1000000,
        },
        "stormwater_program_parcel_weights": {
            "outer_metropolitan_share": core.OUTER_SHARE,
            "historic_core_share": core.CORE_SHARE,
        },
        "tie_break_rule": "Select the lower statutory surcharge tier on any exact net metropolitan welfare tie.",
    }
    with open(os.path.join(target_dir, "vlmura_tariff_engineering_parameters.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(params, fh, indent=2)

    # 2. Unlabelled non-CSV distractor #1: Central Bohemia River Ferry Ridership JSON
    rng_f = np.random.default_rng(40591)
    landings = [
        "P1 Sedlec-Zamky", "P2 V Podbabe-Podhori", "P3 Lihovar-Dvorce",
        "P4 Cisarska Louka-Vyton", "P5 Cisarska Louka-Kotevni", "P6 Lahovicky-Modrany",
        "P7 Prazska Trznice-Stvanice", "R1 Davle-Sazava", "R2 Melnik-Horin", "R3 Podebrady-Zamek",
    ]
    ferry_rows = []
    for yr in (2023, 2024, 2025):
        for mo in range(1, 13):
            seas = 1.0 + 0.68 * np.sin(2.0 * np.pi * (mo - 3) / 12.0)
            op_days = 30 if mo in (4, 6, 9, 11) else ((29 if yr % 4 == 0 else 28) if mo == 2 else 31)
            for idx_l, ld in enumerate(landings):
                base = 3400 + 820 * (idx_l % 5)
                boardings = int(max(180, round(base * seas * rng_f.uniform(0.86, 1.16))))
                ferry_rows.append({
                    "year_month": f"{yr:04d}-{mo:02d}",
                    "ferry_landing": ld,
                    "monthly_boardings": boardings,
                    "operating_days": op_days,
                })
    with open(os.path.join(target_dir, "central_bohemia_river_ferry_ridership.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({
            "source": "Central Bohemia River Navigation Statistics",
            "as_of": AS_OF,
            "records": ferry_rows,
        }, fh, indent=2)

    # 3. Unlabelled non-CSV distractor #2: Municipal Park Tree Inventory TSV (biologically smooth year-to-year growth)
    rng_t = np.random.default_rng(40592)
    species = [
        "Tilia cordata", "Acer platanoides", "Quercus robur", "Platanus acerifolia",
        "Fraxinus excelsior", "Betula pendula", "Carpinus betulus", "Aesculus hippocastanum",
    ]
    base_stems = {}
    base_dbh = {}
    for dcode, _, _, _ in DISTRICTS:
        for sp in species:
            base_stems[(dcode, sp)] = int(rng_t.integers(240, 1780))
            base_dbh[(dcode, sp)] = float(rng_t.uniform(21.0, 49.5))

    tree_path = os.path.join(target_dir, "vltava_municipal_park_tree_inventory.tsv")
    with open(tree_path, "w", encoding="utf-8", newline="\n") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["district_code", "botanical_species", "survey_year", "canopy_stem_count", "mean_dbh_cm"])
        for dcode, _, _, _ in DISTRICTS:
            for sp in species:
                cnt = base_stems[(dcode, sp)]
                dbh = base_dbh[(dcode, sp)]
                for yr in (2023, 2024, 2025):
                    w.writerow([dcode, sp, yr, cnt, f"{dbh:.1f}"])
                    cnt = max(50, int(round(cnt * rng_t.uniform(0.985, 1.028))))
                    dbh = round(dbh + float(rng_t.uniform(0.2, 0.5)), 1)


def write_pdfs(target_dir):
    h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=12.2, spaceBefore=0, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=9.8, spaceBefore=6, spaceAfter=2, textColor=colors.HexColor("#1B365D"))
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=8.7, spaceBefore=0, spaceAfter=3.2)
    meta = ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.3, spaceBefore=0, spaceAfter=4, textColor=colors.HexColor("#4A5568"))

    # 1. Governing Charter PDF (strictly WHAT definitions and factual institutional scope; ZERO method words!)
    charter_story = [
        Paragraph("Vltava-Labe Metropolitan Water and Urban Resilience Authority", h1),
        Paragraph("Statutory Surcharge Appraisal Charter (Ref. VLMURA-TAR-2026-01) | Approved 5 January 2026 | Data Cutoff 31 December 2025", meta),
        Paragraph("1. Statutory Tariff Decision and Welfare Criterion", h2),
        Paragraph(
            "1.1 Scope and Statutory Tiers. For the 2027-2031 regulatory tariff cycle, the Metropolitan Water Tariff Committee "
            "shall adopt exactly one discrete volumetric water-security surcharge tau from the eight statutory tiers: "
            "CZK 5, 10, 15, 20, 25, 30, 35, or 40 per cubic meter (2025 constant CZK). The Committee selects the tier that "
            "maximizes expected annual Net Metropolitan Welfare W(tau). On any exact welfare tie, the lower surcharge tier "
            "governs. This statutory appraisal governs volumetric municipal water tariffs, metropolitan stormwater "
            "infrastructure valuation, and regional bulk-water clearing.",
            body,
        ),
        Paragraph(
            "1.2 Net Annual Metropolitan Welfare Formula. Baseline annual metropolitan metered water consumption at zero "
            "surcharge is Q0 = 180.0 million cubic meters per year (Mm3/yr) across 1,000,000 registered connections. Under "
            "a permanent surcharge tau (CZK/m3) with permanent metropolitan demand curtailment b1 (Mm3/yr per CZK/m3), remaining "
            "metered volume is Q(tau) = max(Q0 - b1 * tau, 0) and annual gross receipts are R(tau) = tau * Q(tau) (CZK million/yr). "
            "A statutory share alpha_ret = 0.30 (30.0%) of receipts is ring-fenced into the metropolitan permeable green-stormwater "
            "retrofit fund, A_ret(tau) = alpha_ret * R(tau), subject to convex engineering deployment friction kappa = 0.00190 "
            "(CZK million)^-1. Expected annual Net Metropolitan Welfare (CZK million/yr) is defined as: "
            "W(tau) = b3 * (b1 * tau / 12) * Q(tau) + (b2 - 1) * A_ret(tau) - 0.5 * kappa * A_ret(tau)^2 - 0.5 * b1 * tau^2, "
            "where b2 is causal avoided storm-flood damage per CZK of green-infrastructure retrofit spend (CZK/CZK) and "
            "b3 is the equilibrium wholesale bulk-water scarcity-price reduction per Mm3/mo of permanent supply relief (CZK/m3 per Mm3/mo).",
            body,
        ),
        KeepTogether([
            Paragraph("Table 1. Statutory Parameter Schedule (2027-2031 Tariff Cycle)", h2),
            Table(
                [
                    ["Parameter", "Statutory Value", "Unit / Basis"],
                    ["Candidate surcharge tiers (tau)", "5, 10, 15, 20, 25, 30, 35, 40", "CZK per m3 (2025 constant)"],
                    ["Baseline annual metered draw (Q0)", "180.0", "Mm3/yr across 1,000,000 connections"],
                    ["Stormwater retrofit ring-fence (alpha_ret)", "0.30 (30.0%)", "Share of annual surcharge receipts"],
                    ["Deployment cost friction (kappa)", "0.00190", "Per CZK million ((CZK million)^-1)"],
                    ["Connection class weights (Res / Comm)", "0.70 / 0.30", "700,000 Residential / 300,000 Commercial"],
                    ["Retrofit parcel deployment weights (Outer / Core)", "0.65 / 0.35", "Outer districts / Historic urban core"],
                ],
                colWidths=[195, 130, 165],
            ),
        ]),
        Spacer(1, 3),
        Paragraph("2. Municipal Volumetric Water Demand Response (Parameter b1)", h2),
        Paragraph(
            "2.1 Operational Definition. Parameter b1 is the positive magnitude of the permanent causal reduction in annual "
            "metered metropolitan water consumption per CZK/m3 volumetric surcharge, reported in Mm3/yr per CZK/m3 (equivalently "
            "m3/connection/yr weighted 70.0% residential and 30.0% commercial/industrial across 1,000,000 connections), holding "
            "annual cooling-degree weather conditions and common calendar-year shifts constant. The Committee also requires the "
            "separate commercial/industrial block curtailment magnitude (m3/connection/yr per CZK/m3).",
            body,
        ),
        Paragraph(
            "2.2 Billing Unit Standardization and Rate-Setting Calendar. The 2021-2025 service-block billing panel records "
            "fiscal-year consumption per connection alongside municipal conservation surcharges ratified ahead of each fiscal "
            "year. Legacy 2021 billing extracts record tariffs in CZK per thousand cubic meters (CZK/1000m3, equal to 1,000 "
            "times the CZK/m3 rate).",
            body,
        ),
        Paragraph("3. Green-Stormwater Retrofit Valuation (Parameter b2)", h2),
        Paragraph(
            "3.1 Operational Definition. Parameter b2 is the positive magnitude of causal avoided 2025 insured and municipal "
            "storm-flood damage per CZK of permeable pavement and bioswale retrofit expenditure (CZK avoided loss per CZK "
            "retrofit, holding physical parcel characteristics fixed), weighted 65.0% outer metropolitan districts and 35.0% "
            "historic urban core. The Committee also requires the historic-core causal avoided storm-flood loss rate (CZK/CZK).",
            body,
        ),
        Paragraph(
            "3.2 Municipal Registry Scope and Parcel Linkage. Cadastral parcel identifiers link the 2025 stormwater retrofit "
            "extract, the 1985-2010 municipal water-main maintenance archive, and the dry-season road-surface inspection log "
            "1-to-1 after standardizing parcel identifier whitespace and case. The 1985-2010 archive records historical "
            "cast-iron and vitrified-clay distribution main repairs and street opening permits closed prior to the 2021-2025 "
            "stormwater programme. The dry-season inspection register logs zero-precipitation dry-weather road-surface "
            "settling and basement dampness calls recorded outside storm events.",
            body,
        ),
        Paragraph("4. Regional Bulk-Water Scarcity Pricing (Parameter b3)", h2),
        Paragraph(
            "4.1 Operational Definition and Physical Fungibility. Parameter b3 is the positive magnitude of the equilibrium "
            "reduction in monthly wholesale bulk-water clearing price (CZK/m3) per 1.00 Mm3/mo of sustained permanent supply "
            "expansion across the 24 regional supply nodes, holding permanent node baselines and regular 12-month calendar "
            "seasonality constant. In parallel, the Committee requires the immediate clearing-price reduction (CZK/m3 per "
            "Mm3/mo) of a one-month unannounced emergency spot supply release. Surface runoff, inter-basin pipeline transfers, "
            "and aquifer base yields all discharge into the same interconnected municipal bulk-water storage pool: one cubic "
            "meter of potable-grade bulk water is physically identical regardless of hydrologic origin.",
            body,
        ),
        Paragraph(
            "4.2 Deliverable Requirements. The billing schedule CSV shall report all eight statutory tiers (CZK 5 to 40/m3) "
            "with curtailed volume, remaining metered volume, ring-fenced retrofit funding, scarcity savings, net retrofit "
            "benefit, consumer surplus loss, net annual metropolitan welfare W(tau), and the recommended tier indicator. "
            "The appraisal workbook shall present the tariff recommendation, all six underlying empirical estimates, and full "
            "tier-by-tier welfare calculations in 2025 constant CZK.",
            body,
        ),
    ]
    cr1, mod1 = FILE_STAMPS["vlmura_water_security_surcharge_charter.pdf"]
    officepdf.build(
        os.path.join(target_dir, "vlmura_water_security_surcharge_charter.pdf"),
        charter_story,
        title="Statutory Surcharge Appraisal Charter VLMURA-TAR-2026-01",
        author="Iveta Jandová",
        subject="2027-2031 Metropolitan Water-Security Surcharge Framework",
        footer="VLMURA-TAR-2026-01 | Statutory Charter | Approved 5 January 2026",
        created=_parse_utc(cr1),
        modified=_parse_utc(mod1),
        page_of=True,
    )

    # 2. Authentic Annual Water Operations & Capital Bulletin PDF (genuine utility operations; ZERO schema roadmap or row counts!)
    ops_story = [
        Paragraph("Vltava-Labe Metropolitan Water Operations Directorate", h1),
        Paragraph("Annual Water Infrastructure Operations Bulletin (Ref. VLM-OPS-2026-01) | Issued 2 January 2026", meta),
        Paragraph("1. Trunk Main Rehabilitation and Pumping Electrification", h2),
        Paragraph(
            "During calendar year 2025, VLMURA field crews completed 34.6 km of ductile-iron trunk main relining across "
            "the Zelivka feeder tunnel corridor and Prague northern pressure zones, cutting non-revenue distribution leakage "
            "from 14.8% to 13.9%. Variable-frequency drive retrofits at the Podoli and Karanice booster stations reduced "
            "specific pumping energy intensity by 6.4% ahead of winter peak demand.",
            body,
        ),
        Paragraph("2. Flood-Gate Readiness and Permeable Surface Maintenance", h2),
        Paragraph(
            "Joint flood-barrier deployment drills with the Prague Municipal Crisis Staff were conducted along the Smichov, "
            "Karlin, and Holesovice embankments in October 2025, achieving full mobile-barrier closure within 7.5 hours. "
            "Routine vacuum sweeping and sediment-basin clearing were completed across municipal bioswale catchments prior to "
            "first frost to preserve infiltration capacity for spring snowmelt.",
            body,
        ),
        Paragraph("3. Drinking-Water Compliance and Winter Reservoir Readiness", h2),
        Paragraph(
            "Across 11,420 routine microbiological and chemical laboratory assays audited by the Central Bohemia Public "
            "Health Station in 2025, potable water compliance stood at 99.84% against Czech Decree 252/2004 Coll. limits. "
            "Heading into January 2026, active multi-purpose storage across the Orlik, Slapy, and Zelivka cascades stood "
            "at 81.2% of conservation pool capacity, supporting scheduled Q1 maintenance outages without supply curtailment.",
            body,
        ),
    ]
    cr2, mod2 = FILE_STAMPS["vlmura_operations_context_log.pdf"]
    officepdf.build(
        os.path.join(target_dir, "vlmura_operations_context_log.pdf"),
        ops_story,
        title="Annual Water Infrastructure Operations Bulletin VLM-OPS-2026-01",
        author="Blahoslav Novák",
        subject="2025 Vltava-Labe Water Network Operations, Compliance, and Reservoir Readiness",
        footer="VLM-OPS-2026-01 | Operations Directorate Bulletin | 2 January 2026",
        created=_parse_utc(cr2),
        modified=_parse_utc(mod2),
        page_of=False,
    )


def build_pack(target_dir, zip_path=None):
    os.makedirs(target_dir, exist_ok=True)
    s1 = core.build_step1()
    s2 = core.build_step2()
    s3 = core.build_step3()

    write_step1_files(target_dir, s1)
    write_step2_files(target_dir, s2)
    write_step3_files(target_dir, s3)
    write_params_and_distractors(target_dir)
    write_pdfs(target_dir)

    fallback = {fn: _parse_utc(stamps[1]) for fn, stamps in FILE_STAMPS.items()}
    postprocess.own_mtimes(target_dir, fallback)
    if zip_path:
        postprocess.zip_folder(target_dir, zip_path, prefix="")
    return {"s1": s1, "s2": s2, "s3": s3}


if __name__ == "__main__":
    task_root = os.path.abspath(os.path.join(HERE, ".."))
    build_pack(os.path.join(task_root, "target"), os.path.join(task_root, "target.zip"))
    print("Built target/ (12 files) and target.zip cleanly.")
