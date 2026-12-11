#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 10): Materialize all 10 tabular/spreadsheet input files
in task6/target/ directly from frozen core.simulate_step1/2/3(SEED+1/+2/+3) with authentic Layer-1
operational mess that cleans back identically to core.py's canonical arrays, plus 3 unlabelled
domain distractors.

Zero Never-Filed columns (no d_latent, z_state, streak_clean, pi_t, t_r, t_l, t_w, csp1).
Zero numeric 0/1 columns (uses POSITIVE/NEGATIVE, PASS/REJECT, STANDARD_PEN/DEEP_OCEAN_PEN).
Zero em dashes. Deterministic byte-identical rebuilds.
"""
import csv
import datetime as dt
import math
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ZONES = WD.ZONES
START = WD.START_DATE
YEAR_DAYS = {
    2024: (dt.date(2024, 1, 1), 366),
    2025: (dt.date(2025, 1, 1), 365),
    2026: (dt.date(2026, 1, 1), 365),
}


def _fmt_zone(zone_code, date_iso):
    if date_iso <= "2024-03-31":
        return WD.ZONE_META[zone_code]["legacy"]
    return zone_code


def _nonconst_ids(prefix, n, rng, start=100000, width=7):
    """Generate unique integer IDs with irregular non-constant step (passes H37)."""
    steps = rng.integers(1, 7, size=n)
    nums = start + np.cumsum(steps)
    fmt = f"{{prefix}}{{v:0{width}d}}"
    return [fmt.format(prefix=prefix, v=int(v)) for v in nums]


def _draw_dates_for_years(years_arr, rng):
    """Draw realistic YYYY-MM-DD dates strictly inside each row's calendar year (<= 2026-12-31)."""
    out = [None] * len(years_arr)
    for yr, (d0, ndays) in YEAR_DAYS.items():
        idx = np.flatnonzero(years_arr == yr)
        if len(idx) == 0:
            continue
        offs = rng.integers(0, ndays, size=len(idx))
        day_lut = [(d0 + dt.timedelta(days=k)).isoformat() for k in range(ndays)]
        for pos, o in zip(idx, offs):
            out[int(pos)] = day_lut[int(o)]
    return out


def _style_header(ws, n_cols):
    fill = PatternFill("solid", fgColor="0F4C5C")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_crosswalk(target_dir):
    header = ["legacy_q1_2024_code", "zone_code", "zone_name", "region", "site_type", "fjord_basin"]
    rows = []
    # North-to-south geographical Patagonian fjord ordering (non-alphabetical)
    for g in ZONES:
        m = WD.ZONE_META[g]
        rows.append([m["legacy"], g, m["name"], m["region"], "COMMERCIAL_PRODUCTION", m["basin"]])
    for st in ("SENT-NOR", "SENT-CEN", "SENT-SUR"):
        m = WD.SENTINEL_META[st]
        rows.append([m["legacy"], st, m["name"], m["region"], "SENTINEL_REFERENCE", m["basin"]])
    _write_csv(os.path.join(target_dir, F["crosswalk"]), header, rows)


def write_step1_files(target_dir, s1_sim):
    rng_p = np.random.default_rng(WD.SEED + 101)

    # 1. sentinel_pcr_reference_2024_2026.csv (10,800 rows)
    sent = s1_sim["sent"]
    st_names = [s["id"] for s in core.S1_SENTINELS]
    n_sent = len(sent["year"])
    s_dates = _draw_dates_for_years(sent["year"], rng_p)
    order_s = sorted(range(n_sent), key=lambda i: (s_dates[i], int(sent["station"][i]), i))
    spec_ids = _nonconst_ids("VPCR-", n_sent, rng_p, start=14000, width=6)

    sent_rows = []
    for pos, i in enumerate(order_s):
        st_id = st_names[int(sent["station"][i])]
        reg = WD.S1_REGIMES[int(sent["c"][i])]
        zv = sent["z"][i]
        pcr_lbl = "POSITIVE" if int(sent["d"][i]) == 1 else "NEGATIVE"
        sent_rows.append([
            spec_ids[pos],
            st_id,
            s_dates[i],
            reg,
            f"{float(zv[0]):.5f}",
            f"{float(zv[1]):.5f}",
            f"{float(zv[2]):.5f}",
            pcr_lbl,
        ])
    _write_csv(
        os.path.join(target_dir, F["sentinel_pcr"]),
        [
            "specimen_id", "station_id", "sample_date", "hydrographic_regime",
            "mucus_reflectance_z1", "swim_dispersion_z2", "edna_fluor_z3", "pcr_status",
        ],
        sent_rows,
    )

    # 2. cage_bioscreening_2024_2026.csv (147,000 canonical + zone-varying ~520 exact duplicates + Q1 legacy codes)
    comm = s1_sim["comm"]
    dup_rates = {
        "CAL-01": 0.0029, "ANC-02": 0.0041, "QUE-03": 0.0033, "CHA-04": 0.0046,
        "MEL-05": 0.0026, "CIS-06": 0.0038, "AYS-07": 0.0035,
    }
    raw_records = []
    for g in ZONES:
        cg = comm[g]
        n_g = len(cg["year"])
        dates_g = _draw_dates_for_years(cg["year"], rng_p)
        z_arr = cg["z"]
        c_arr = cg["c"]
        for i in range(n_g):
            raw_records.append((dates_g[i], g, int(c_arr[i]), float(z_arr[i, 0]), float(z_arr[i, 1]), float(z_arr[i, 2])))

    raw_records.sort(key=lambda r: (r[0], r[1]))
    n_comm = len(raw_records)
    scr_ids = _nonconst_ids("BSR-", n_comm, rng_p, start=310000, width=7)

    clean_rows = []
    zone_row_idx = {g: [] for g in ZONES}
    for pos, rec in enumerate(raw_records):
        d_iso, g, c_i, z1, z2, z3 = rec
        zone_row_idx[g].append(pos)
        clean_rows.append([
            scr_ids[pos],
            _fmt_zone(g, d_iso),
            d_iso,
            WD.S1_REGIMES[c_i],
            f"{z1:.5f}",
            f"{z2:.5f}",
            f"{z3:.5f}",
        ])

    all_rows = list(clean_rows)
    for g in ZONES:
        idxs = zone_row_idx[g]
        n_dup = int(round(dup_rates[g] * len(idxs)))
        picks = rng_p.choice(idxs, size=n_dup, replace=False)
        for p in picks:
            all_rows.append(list(clean_rows[int(p)]))
    all_rows.sort(key=lambda r: (r[2], r[0]))

    _write_csv(
        os.path.join(target_dir, F["bioscreen"]),
        [
            "screening_id", "zone_code", "screen_date", "hydrographic_regime",
            "mucus_reflectance_z1", "swim_dispersion_z2", "edna_fluor_z3",
        ],
        all_rows,
    )


def write_step2_files(target_dir, s2_sim):
    rng_p = np.random.default_rng(WD.SEED + 202)
    zones_d = s2_sim["zones"]
    day_lut = [WD.day_to_iso(d) for d in range(core.S2_DAYS)]

    roster_dup_rates = {
        "CAL-01": 0.0024, "ANC-02": 0.0037, "QUE-03": 0.0029, "CHA-04": 0.0042,
        "MEL-05": 0.0031, "CIS-06": 0.0022, "AYS-07": 0.0039,
    }
    audit_dup_rates = {
        "CAL-01": 0.0038, "ANC-02": 0.0047, "QUE-03": 0.0034, "CHA-04": 0.0052,
        "MEL-05": 0.0041, "CIS-06": 0.0031, "AYS-07": 0.0049,
    }

    roster_clean = []
    roster_by_zone = {g: [] for g in ZONES}
    audit_raw = []

    for g in ZONES:
        d = zones_d[g]
        N = len(d["day"])
        b_ids = _nonconst_ids(f"HB-{g[:3]}-", N, rng_p, start=10500, width=6)
        day_arr = d["day"]
        st_arr = d["strain"]
        insp_arr = d["insp"]
        y_arr = d["y_obs"]
        teams = WD.ZONE_META[g]["teams"]
        next_day_draw = rng_p.random(N)
        team_draw = rng_p.integers(0, len(teams), size=N)

        for t in range(N):
            d_idx = int(day_arr[t])
            d_iso = day_lut[d_idx]
            z_disp = _fmt_zone(g, d_iso)
            st_lbl = WD.STRAINS[int(st_arr[t])]
            bid = b_ids[t]
            r_pos = len(roster_clean)
            roster_by_zone[g].append(r_pos)
            roster_clean.append([bid, z_disp, d_iso, str(t + 1), st_lbl])

            if int(insp_arr[t]) == 1:
                ad_idx = min(core.S2_DAYS - 1, d_idx + (1 if next_day_draw[t] < 0.16 else 0))
                ad_iso = day_lut[ad_idx]
                out_lbl = "REJECT" if int(y_arr[t]) == 1 else "PASS"
                audit_raw.append((ad_iso, g, bid, _fmt_zone(g, ad_iso), out_lbl, teams[int(team_draw[t])]))

    # Add exact duplicate rows to harvest batch roster
    roster_all = list(roster_clean)
    for g in ZONES:
        idxs = roster_by_zone[g]
        n_dup = int(round(roster_dup_rates[g] * len(idxs)))
        for p in rng_p.choice(idxs, size=n_dup, replace=False):
            roster_all.append(list(roster_clean[int(p)]))
    roster_all.sort(key=lambda r: (r[2], r[1], int(r[3]), r[0]))
    _write_csv(
        os.path.join(target_dir, F["roster"]),
        ["batch_id", "zone_code", "production_date", "lot_seq", "stock_strain"],
        roster_all,
    )

    # Build visual bio-audit log with non-constant IDs + exact duplicates
    audit_raw.sort(key=lambda r: (r[0], r[2]))
    a_ids = _nonconst_ids("AUD-", len(audit_raw), rng_p, start=52000, width=6)
    audit_clean = []
    audit_by_zone = {g: [] for g in ZONES}
    for pos, rec in enumerate(audit_raw):
        ad_iso, g, bid, z_disp, out_lbl, team = rec
        audit_by_zone[g].append(pos)
        audit_clean.append([a_ids[pos], bid, z_disp, ad_iso, out_lbl, team])

    audit_all = list(audit_clean)
    for g in ZONES:
        idxs = audit_by_zone[g]
        n_dup = int(round(audit_dup_rates[g] * len(idxs)))
        for p in rng_p.choice(idxs, size=n_dup, replace=False):
            audit_all.append(list(audit_clean[int(p)]))
    audit_all.sort(key=lambda r: (r[3], r[0]))
    _write_csv(
        os.path.join(target_dir, F["bioaudit"]),
        ["audit_id", "batch_id", "zone_code", "audit_date", "audit_outcome", "inspector_team"],
        audit_all,
    )


def write_step3_files(target_dir, s3_sim):
    rng_p = np.random.default_rng(WD.SEED + 303)
    zones_d = s3_sim["zones"]

    hold_rates = {
        "CAL-01": 0.068, "ANC-02": 0.084, "QUE-03": 0.073, "CHA-04": 0.092,
        "MEL-05": 0.061, "CIS-06": 0.079, "AYS-07": 0.088,
    }
    ledger_events = []

    for g in ZONES:
        d = zones_d[g]
        n = len(d["year"])
        ep_ids = _nonconst_ids(f"STR-{g[:3]}-", n, rng_p, start=20400, width=6)
        res_dates = _draw_dates_for_years(d["year"], rng_p)
        t_cont = d["t_cont"]
        ex = d["exit"]
        bio = d["biomass"]
        dep = d["depth"]
        cls = d["cage_cls"]
        hold_u = rng_p.random(n)
        hold_frac = rng_p.uniform(0.25, 0.72, size=n)

        for i in range(n):
            ep_id = ep_ids[i]
            res_iso = res_dates[i]
            res_dt = dt.date.fromisoformat(res_iso)
            dur = float(t_cont[i])
            onset_dt = res_dt - dt.timedelta(days=int(round(dur)))
            onset_iso = onset_dt.isoformat()
            bio_s = f"{float(bio[i]):.2f}"
            dep_s = f"{float(dep[i]):.2f}"
            cls_s = WD.CAGE_CLASSES[int(cls[i])]
            out_s = WD.EXIT_OUTCOMES[int(ex[i])]

            # Terminal resolution record (status_date year == d["year"][i])
            ledger_events.append((
                res_iso, ep_id, _fmt_zone(g, res_iso), onset_iso, res_iso,
                f"{dur:.1f}", bio_s, dep_s, cls_s, "TERMINAL_EXIT", out_s,
            ))

            # Realistic interim MONITORING_HOLD log update ahead of terminal resolution
            if dur >= 4.0 and hold_u[i] < hold_rates[g]:
                h_dur = round(max(1.0, min(dur - 1.0, dur * float(hold_frac[i]))), 1)
                h_dt = onset_dt + dt.timedelta(days=int(round(h_dur)))
                if h_dt >= res_dt:
                    h_dt = res_dt - dt.timedelta(days=1)
                if h_dt <= dt.date(2026, 12, 31):
                    h_iso = h_dt.isoformat()
                    ledger_events.append((
                        h_iso, ep_id, _fmt_zone(g, h_iso), onset_iso, h_iso,
                        f"{h_dur:.1f}", bio_s, dep_s, cls_s, "MONITORING_HOLD", "IN_PROGRESS",
                    ))

    ledger_events.sort(key=lambda r: (r[0], r[1], 0 if r[9] == "MONITORING_HOLD" else 1))
    rec_ids = _nonconst_ids("EVT-", len(ledger_events), rng_p, start=71000, width=6)
    rows = [
        [rec_ids[i], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10]]
        for i, r in enumerate(ledger_events)
    ]
    _write_csv(
        os.path.join(target_dir, F["stress_ledger"]),
        [
            "record_id", "episode_id", "zone_code", "onset_date", "status_date",
            "duration_days", "biomass_tonnes", "water_depth_m", "cage_class",
            "record_status", "exit_outcome",
        ],
        rows,
    )


def write_deployment_plan_xlsx(target_dir):
    wb = openpyxl.Workbook()
    headers = [
        "zone_code", "zone_name", "region", "plan_status", "planned_stocked_cages",
        "share_estuarine_low_sal", "share_mixed_shelf", "share_oceanic_high_sal",
        "share_atlantic_std", "share_coho_high_sens", "statutory_alert_exposure_per_cage",
    ]

    # Sheet 1: APPROVED_2027
    ws_app = wb.active
    ws_app.title = "APPROVED_2027"
    ws_app.append(headers)
    _style_header(ws_app, len(headers))
    for g in ZONES:
        m = WD.ZONE_META[g]
        pc = core.S1_ZONES[g]["plan_c"]
        w27 = float(core.S2_ZONES[g]["w_2027"])
        ws_app.append([
            g, m["name"], m["region"], "APPROVED_2027", int(m["cages_2027"]),
            round(float(pc[0]), 4), round(float(pc[1]), 4), round(float(pc[2]), 4),
            round(1.0 - w27, 4), round(w27, 4), 0.10,
        ])

    # Sheet 2: DRAFT_2026 (superseded preliminary Oct 2026 working plan)
    ws_dr = wb.create_sheet("DRAFT_2026")
    ws_dr.append(headers)
    _style_header(ws_dr, len(headers))
    draft_c_shifts = {
        "CAL-01": [0.18, 0.22, 0.60],
        "ANC-02": [0.36, 0.34, 0.30],
        "QUE-03": [0.42, 0.33, 0.25],
        "CHA-04": [0.64, 0.20, 0.16],
        "MEL-05": [0.20, 0.25, 0.55],
        "CIS-06": [0.22, 0.24, 0.54],
        "AYS-07": [0.60, 0.22, 0.18],
    }
    draft_w_shifts = {
        "CAL-01": 0.36, "ANC-02": 0.45, "QUE-03": 0.40, "CHA-04": 0.46,
        "MEL-05": 0.48, "CIS-06": 0.33, "AYS-07": 0.50,
    }
    for g in ZONES:
        m = WD.ZONE_META[g]
        pc = draft_c_shifts[g]
        wd = draft_w_shifts[g]
        ws_dr.append([
            g, m["name"], m["region"], "DRAFT_2026", int(m["cages_draft"]),
            round(float(pc[0]), 4), round(float(pc[1]), 4), round(float(pc[2]), 4),
            round(1.0 - wd, 4), round(wd, 4), 0.10,
        ])

    widths = [13, 14, 13, 17, 22, 23, 18, 24, 19, 21, 31]
    for ws in (ws_app, ws_dr):
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in ws.iter_rows(min_row=2, max_row=8):
            row[4].number_format = "#,##0"
            for ci in range(5, 11):
                row[ci].number_format = "0.00"
    wb.save(os.path.join(target_dir, F["plan_xlsx"]))


def write_distractors(target_dir):
    rng_d = np.random.default_rng(WD.SEED + 707)

    # 1. feed_conversion_and_pellet_prices_2024_2026.csv (3,024 rows)
    vendors = ["PatagoniaFeed SpA", "AustralNutra Ltda", "BioMarino Sur S.A."]
    diets = ["GROWER_4MM", "GROWER_6MM", "FINISHER_9MM", "WINTER_HIGH_OIL"]
    base_price = {"GROWER_4MM": 1685.0, "GROWER_6MM": 1620.0, "FINISHER_9MM": 1575.0, "WINTER_HIGH_OIL": 1790.0}
    base_fcr = {"GROWER_4MM": 1.14, "GROWER_6MM": 1.21, "FINISHER_9MM": 1.29, "WINTER_HIGH_OIL": 1.24}
    zone_freight = {"CAL-01": 0.0, "ANC-02": 18.0, "QUE-03": 34.0, "CHA-04": 52.0, "MEL-05": 69.0, "CIS-06": 78.0, "AYS-07": 91.0}

    feed_rows = []
    for yr in (2024, 2025, 2026):
        yr_infl = (yr - 2024) * 44.0
        for mo in range(1, 13):
            ym = f"{yr:04d}-{mo:02d}"
            season = 26.0 * math.sin(2.0 * math.pi * (mo - 2) / 12.0)
            for g in ZONES:
                for v_i, vend in enumerate(vendors):
                    v_prem = [-21.0, 7.5, 19.0][v_i]
                    for diet in diets:
                        px = base_price[diet] + yr_infl + season + zone_freight[g] + v_prem + float(rng_d.normal(0.0, 28.0))
                        fcr = base_fcr[diet] + float(rng_d.normal(0.0, 0.055))
                        lipid = (34.5 if "HIGH_OIL" in diet else 29.2) + float(rng_d.normal(0.0, 1.1))
                        tonnes = float(rng_d.lognormal(math.log(145.0), 0.34))
                        feed_rows.append([
                            ym, g, vend, diet,
                            f"{px:.2f}", f"{max(0.95, fcr):.3f}", f"{lipid:.1f}", f"{tonnes:.1f}",
                        ])
    _write_csv(
        os.path.join(target_dir, F["dist_feed"]),
        [
            "year_month", "zone_code", "feed_supplier", "pellet_grade",
            "delivered_usd_per_tonne", "biological_fcr", "crude_lipid_pct", "tonnes_delivered",
        ],
        feed_rows,
    )

    # 2. fjord_surface_weather_buoys_2024_2026.csv (7,672 rows = 7 buoys x 1,096 days)
    buoy_rows = []
    lat_wind = {"CAL-01": 6.4, "ANC-02": 8.1, "QUE-03": 8.8, "CHA-04": 7.9, "MEL-05": 10.2, "CIS-06": 7.5, "AYS-07": 8.4}
    for d_idx in range(core.S2_DAYS):
        d_iso = WD.day_to_iso(d_idx)
        doy = d_idx % 365
        winter = math.cos(2.0 * math.pi * (doy - 180) / 365.0)
        synoptic_w = float(rng_d.normal(0.0, 1.8))
        synoptic_p = float(rng_d.normal(0.0, 6.5))
        for g in ZONES:
            b_id = WD.ZONE_META[g]["buoy_id"]
            wind = max(0.8, lat_wind[g] + 2.4 * winter + synoptic_w + float(rng_d.normal(0.0, 1.3)))
            wave = max(0.15, 0.14 * wind + 0.18 * max(winter, 0.0) + float(rng_d.normal(0.0, 0.18)))
            rain = max(0.0, (9.5 + 7.2 * winter) * float(rng_d.exponential(1.0)) if rng_d.random() < (0.58 + 0.18 * winter) else 0.0)
            pres = 1013.4 - 4.8 * winter + synoptic_p + float(rng_d.normal(0.0, 1.9))
            buoy_rows.append([
                d_iso, b_id, g,
                f"{wind:.2f}", f"{wave:.2f}", f"{rain:.1f}", f"{pres:.1f}",
            ])
    _write_csv(
        os.path.join(target_dir, F["dist_buoys"]),
        [
            "obs_date", "buoy_id", "zone_code",
            "mean_wind_ms", "sig_wave_height_m", "daily_precip_mm", "sea_level_pressure_hpa",
        ],
        buoy_rows,
    )

    # 3. wellboat_charter_tariff_schedule_2024_2026.xlsx (distractor workbook)
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Vessel_Day_Rates"
    h1 = ["tariff_year", "vessel_class", "well_capacity_m3", "base_day_rate_usd", "standby_rate_usd", "fuel_index_usd_mt"]
    ws1.append(h1)
    _style_header(ws1, len(h1))
    classes = [
        ("Coastal Live-Haul 1800", 1800, 16400, 9200),
        ("Fjord Mid-Class 2600", 2600, 21800, 12100),
        ("Deep-Channel Carrier 3400", 3400, 28900, 15600),
    ]
    for yr, infl, fuel in ((2024, 1.00, 742.0), (2025, 1.045, 768.0), (2026, 1.092, 795.0)):
        for cname, cap, dr, sr in classes:
            ws1.append([yr, cname, cap, round(dr * infl, 2), round(sr * infl, 2), fuel])
    for i, w in enumerate([13, 28, 18, 20, 18, 18], 1):
        ws1.column_dimensions[get_column_letter(i)].width = w

    ws2 = wb.create_sheet("Port_Surcharges")
    h2 = ["port_name", "region", "berthing_fee_usd", "pilotage_fee_usd", "disinfection_turnaround_hrs"]
    ws2.append(h2)
    _style_header(ws2, len(h2))
    ports = [
        ("Puerto Montt", "Los Lagos", 1480.0, 920.0, 6.5),
        ("Castro", "Los Lagos", 1290.0, 840.0, 7.0),
        ("Quellon", "Los Lagos", 1340.0, 875.0, 7.5),
        ("Puerto Chacabuco", "Aysen", 1620.0, 1140.0, 8.0),
        ("Puerto Cisnes", "Aysen", 1510.0, 1085.0, 8.5),
    ]
    for row in ports:
        ws2.append(list(row))
    for i, w in enumerate([20, 14, 18, 18, 26], 1):
        ws2.column_dimensions[get_column_letter(i)].width = w

    wb.save(os.path.join(target_dir, F["dist_tariffs"]))


def write_all(target_dir):
    s1_sim = core.simulate_step1(WD.SEED + 1)
    s2_sim = core.simulate_step2(WD.SEED + 2)
    s3_sim = core.simulate_step3(WD.SEED + 3)

    write_crosswalk(target_dir)
    write_step1_files(target_dir, s1_sim)
    write_step2_files(target_dir, s2_sim)
    write_step3_files(target_dir, s3_sim)
    write_deployment_plan_xlsx(target_dir)
    write_distractors(target_dir)
