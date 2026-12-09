"""Generate all 13 structured and spreadsheet input files under target/ from frozen core.simulate_world(SEED)."""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

import core
import postprocess
import world

HDR_FILL = PatternFill("solid", fgColor="1B365D")
HDR_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10, color="111111")


def _style_sheet(ws, col_widths=None):
    for cell in ws[1]:
        cell.fill = HDR_FILL
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = BODY_FONT
    if col_widths:
        for col_letter, width in col_widths.items():
            ws.column_dimensions[col_letter].width = width
    ws.freeze_panes = "A2"


def _save_xlsx(wb, out_dir, fname, title):
    path = os.path.join(out_dir, fname)
    wb.save(path)
    author, created, modified = world.FILE_STAMPS[fname]
    postprocess.normalize_ooxml(
        path,
        creator=author,
        last_by=author,
        created=created.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=modified.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        title=title,
        excel=True,
        company=world.ORG,
    )


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    w = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 700)

    s1 = w["s1"]
    s2 = w["s2"]
    s3 = w["s3"]

    # 1. erp_loop_code_crosswalk.csv
    xwalk_rows = []
    for name in core.LOOPS:
        meta = core.LOOP_META[name]
        xwalk_rows.append([
            world.LEGACY_LOOP[name],
            name,
            world.BASIN_NAMES[meta["basin"]],
            f"OLD-{world.LEGACY_LOOP[name]}",
            f"{world.LOOP_PREFIX[name]}-TR",
            "2023-01-01",
        ])
    _write_csv(
        os.path.join(out_dir, "erp_loop_code_crosswalk.csv"),
        ["legacy_loop_code", "canonical_loop_name", "river_basin", "legacy_branch_prefix", "canonical_branch_prefix", "erp_cutover_date"],
        xwalk_rows,
    )

    # 2. chmi_moravia_hydro_1997_2026.csv (3 basins x 1,560 weeks = 4,680 rows)
    hydro_rows = []
    for b in range(3):
        bname = world.BASIN_NAMES[b]
        for w_idx in range(s1["n_weeks_30"]):
            y = int(s1["yr_idx"][w_idx])
            wk = int(s1["wk_of_yr"][w_idx])
            d = world.week_to_date(y, wk, base_year=1997)
            hydro_rows.append([
                bname,
                1997 + y,
                wk + 1,
                d.isoformat(),
                f"{s1['t_air'][b, w_idx]:.4f}",
                f"{s1['t_soil'][b, w_idx]:.4f}",
                f"{s1['precip'][b, w_idx]:.4f}",
                f"{s1['pet'][b, w_idx]:.4f}",
            ])
    _write_csv(
        os.path.join(out_dir, "chmi_moravia_hydro_1997_2026.csv"),
        ["river_basin", "calendar_year", "week_of_year", "week_start_date", "air_temp_c", "soil_temp_c", "precip_mm", "pet_mm"],
        hydro_rows,
    )

    # 3. loop_asset_and_branch_register.xlsx (64 active trunk branches)
    wb_br = openpyxl.Workbook()
    ws_br = wb_br.active
    ws_br.title = "Trunk_Branches"
    ws_br.append([
        "branch_id", "legacy_branch_id", "loop_name", "river_basin",
        "soil_burial_class", "branch_length_km", "install_decade", "pipe_nominal_dn",
    ])
    decades = ["1980s", "1990s", "2000s", "2010s"]
    dns = [250, 300, 350, 400]
    for k in range(len(s1["br_loop"])):
        l_i = int(s1["br_loop"][k])
        local_j = k % 8
        lname = core.LOOPS[l_i]
        bname = world.BASIN_NAMES[int(s1["br_basin"][k])]
        sclass = core.SOIL_CLASSES[int(s1["br_soil"][k])]
        blen = float(s1["br_len"][k])
        ws_br.append([
            world.branch_canon_id(lname, local_j),
            world.branch_legacy_id(lname, local_j),
            lname,
            bname,
            sclass,
            round(blen, 6),
            decades[int(rng.integers(0, len(decades)))],
            int(dns[int(rng.integers(0, len(dns)))]),
        ])
    _style_sheet(ws_br, {"A": 14, "B": 18, "C": 14, "D": 16, "E": 18, "F": 18, "G": 15, "H": 16})
    _save_xlsx(wb_br, out_dir, "loop_asset_and_branch_register.xlsx", "MTS Secondary Loop Asset and Trunk Branch Register")

    # 4. trunk_branch_thermal_telemetry_2019_2026.csv (~26,950 rows: 26,624 clean + 184 exact duplicates + 142 TEST_FLUSH)
    obs_start = s1["obs_start_w"]
    br_clean_rows = []
    # Also accumulate annual clean conductive totals (2021-2026) for historical_operating_summary_2021_2026.xlsx
    hist_cond = {(lname, yr): 0.0 for lname in core.LOOPS for yr in range(2021, 2027)}

    rec_seq = 100001
    for w_rel in range(s1["n_weeks_obs"]):
        w_abs = obs_start + w_rel
        y_abs = int(s1["yr_idx"][w_abs])
        cal_yr = 1997 + y_abs
        wk = int(s1["wk_of_yr"][w_abs])
        d_iso = world.week_to_date(y_abs, wk, base_year=1997).isoformat()
        pre23 = cal_yr < 2023
        for k in range(len(s1["br_loop"])):
            l_i = int(s1["br_loop"][k])
            local_j = k % 8
            lname = core.LOOPS[l_i]
            q_val = float(s1["q_obs"][k, w_rel])
            t_avg = float(s1["t_avg_30"][l_i, w_abs])
            if 2021 <= cal_yr <= 2026:
                hist_cond[(lname, cal_yr)] += q_val
            lcode = world.LEGACY_LOOP[lname] if pre23 else lname
            bid = world.branch_legacy_id(lname, local_j) if pre23 else world.branch_canon_id(lname, local_j)
            br_clean_rows.append([
                f"THM-{rec_seq:06d}",
                lcode,
                bid,
                cal_yr,
                wk + 1,
                d_iso,
                f"{t_avg:.4f}",
                f"{q_val:.6f}",
                "VALID",
            ])
            rec_seq += 1

    # Add 142 flagged TEST_FLUSH rows interleaved chronologically before assigning record IDs
    br_tests = []
    for _ in range(142):
        base = list(br_clean_rows[int(rng.integers(0, len(br_clean_rows)))])
        base[7] = f"{float(base[7]) * rng.uniform(0.18, 0.55):.6f}"
        base[8] = "TEST_FLUSH"
        br_tests.append(base)

    br_unique = br_clean_rows + br_tests
    br_unique.sort(key=lambda r: (r[5], r[2], r[8]))
    for idx_u, row in enumerate(br_unique):
        row[0] = f"THM-{100001 + idx_u:06d}"

    # Add 184 exact duplicate historian retries drawn from VALID rows
    valid_indices = [idx_u for idx_u, r in enumerate(br_unique) if r[8] == "VALID"]
    dup_pick = rng.choice(valid_indices, size=184, replace=False)
    br_dups = [list(br_unique[idx_u]) for idx_u in dup_pick]

    br_all = br_unique + br_dups
    br_all.sort(key=lambda r: (r[5], r[0]))
    _write_csv(
        os.path.join(out_dir, "trunk_branch_thermal_telemetry_2019_2026.csv"),
        ["record_id", "loop_code", "branch_id", "calendar_year", "week_of_year", "week_start_date", "mean_water_temp_c", "conductive_loss_gj", "record_status"],
        br_all,
    )

    # 5. scada_hydraulic_halfday_2021_2026.csv (~35,450 rows: 35,040 clean + 242 duplicates + 168 CAL_CHECK)
    scada_clean = []
    hist_pump = {(lname, yr): 0.0 for lname in core.LOOPS for yr in range(2021, 2027)}
    hist_heat_gwh = {(lname, yr): 0.0 for lname in core.LOOPS for yr in range(2021, 2027)}
    n_hd = s2["t_out"].shape[1]
    for t in range(n_hd):
        yr_off = t // 730
        cal_yr = 2021 + yr_off
        hd_of_yr = t % 730
        doy = hd_of_yr // 2
        hd_lbl = "AM" if (hd_of_yr % 2) == 0 else "PM"
        d_obj = world.halfday_to_date(yr_off, doy, base_year=2021)
        pre23 = cal_yr < 2023
        d_str = d_obj.strftime("%d.%m.%Y") if pre23 else d_obj.isoformat()
        for i, lname in enumerate(core.LOOPS):
            ep = float(s2["epump"][i, t])
            hist_pump[(lname, cal_yr)] += ep
            hist_heat_gwh[(lname, cal_yr)] += float(s2["q_mw"][i, t]) * 12.0 / 1000.0
            lcode = world.LEGACY_LOOP[lname] if pre23 else lname
            scada_clean.append([
                "",
                lcode,
                d_str,
                hd_lbl,
                f"{s2['t_out'][i, t]:.4f}",
                f"{s2['q_mw'][i, t]:.5f}",
                f"{s2['t_sup'][i, t]:.4f}",
                f"{s2['t_ret'][i, t]:.4f}",
                f"{s2['mdot'][i, t]:.4f}",
                f"{ep:.6f}",
                "Y" if bool(s2["derate"][i, t]) else "N",
                "OK",
            ])

    sc_cals = []
    for _ in range(168):
        base = list(scada_clean[int(rng.integers(0, len(scada_clean)))])
        base[9] = f"{float(base[9]) * rng.uniform(1.35, 2.20):.6f}"
        base[11] = "CAL_CHECK"
        sc_cals.append(base)

    def _sc_iso(ds):
        if "." in ds:
            dd, mm, yy = ds.split(".")
            return f"{yy}-{mm}-{dd}"
        return ds

    sc_unique = scada_clean + sc_cals
    sc_unique.sort(key=lambda r: (_sc_iso(r[2]), r[3], r[1], r[11]))
    for idx_u, row in enumerate(sc_unique):
        row[0] = f"SCD-{500001 + idx_u:06d}"

    ok_indices = [idx_u for idx_u, r in enumerate(sc_unique) if r[11] == "OK"]
    sc_dup_idx = rng.choice(ok_indices, size=242, replace=False)
    sc_dups = [list(sc_unique[idx_u]) for idx_u in sc_dup_idx]

    sc_all = sc_unique + sc_dups
    sc_all.sort(key=lambda r: (_sc_iso(r[2]), r[3], r[0]))

    _write_csv(
        os.path.join(out_dir, "scada_hydraulic_halfday_2021_2026.csv"),
        [
            "interval_id", "loop_code", "obs_date", "half_day", "outdoor_temp_c",
            "heat_delivered_mw", "supply_temp_c", "return_temp_c", "mass_flow_tph",
            "pumping_elec_mwh", "plant_derate_flag", "telemetry_flag",
        ],
        sc_all,
    )

    # 6. supply_temp_schedule_2027.xlsx (8 loops x 730 half-days = 5,840 rows; day_of_year + half_day, zero ISO 2027 dates)
    wb_27 = openpyxl.Workbook()
    ws_27 = wb_27.active
    ws_27.title = "Schedule_2027_HalfDays"
    ws_27.append([
        "loop_name", "day_of_year", "half_day", "forecast_outdoor_temp_c",
        "forecast_heat_load_mw", "filed_supply_temp_c",
    ])
    for i, lname in enumerate(core.LOOPS):
        for t in range(730):
            ws_27.append([
                lname,
                (t // 2) + 1,
                "AM" if (t % 2) == 0 else "PM",
                round(float(s2["t_out_27"][i, t]), 4),
                round(float(s2["q_mw_27"][i, t]), 5),
                round(float(s2["t_sup_27"][i, t]), 4),
            ])
    _style_sheet(ws_27, {"A": 14, "B": 14, "C": 12, "D": 24, "E": 22, "F": 20})
    _save_xlsx(wb_27, out_dir, "supply_temp_schedule_2027.xlsx", "MTS Filed 2027 Low-Temperature Supply Schedule")

    # 7. substation_valve_visits_2021_2026.csv (exact core.py visits + 138 duplicates + 94 CANCELLED)
    tech_lbl = {1: "GEN1_BRASS", 2: "GEN2_CERAMIC"}
    vis_clean = []
    hist_vis = {(lname, yr): [0, 0] for lname in core.LOOPS for yr in range(2021, 2027)}
    for (l_i, sub_id, t_next, dt_yr, tech_b, state_found, tech_a, _in_win) in s3["visits"]:
        lname = core.LOOPS[l_i]
        local_s = sub_id - l_i * 300
        ts_vis = world.s3_t_to_dt(t_next)
        ts_prev = world.s3_t_to_dt(t_next - dt_yr)
        cal_yr = ts_vis.year
        if 2021 <= cal_yr <= 2026:
            hist_vis[(lname, cal_yr)][0] += 1
            hist_vis[(lname, cal_yr)][1] += int(state_found)
        lcode = world.LEGACY_LOOP[lname] if cal_yr < 2023 else lname
        vis_clean.append([
            "",
            world.substation_id_str(lname, local_s),
            lcode,
            ts_vis.strftime("%Y-%m-%d %H:%M:%S"),
            ts_prev.strftime("%Y-%m-%d %H:%M:%S"),
            tech_lbl[tech_b],
            "Y" if state_found == 1 else "N",
            tech_lbl[tech_a],
            "COMPLETED",
        ])

    v_canc = []
    for _ in range(94):
        base = list(vis_clean[int(rng.integers(0, len(vis_clean)))])
        ts_orig = dt.datetime.strptime(base[3], "%Y-%m-%d %H:%M:%S")
        shift_sec = int(rng.choice([-1, 1])) * int(rng.integers(7200, 64800))
        ts_c = ts_orig + dt.timedelta(seconds=shift_sec)
        ts_c = max(dt.datetime(2021, 1, 2, 8, 0, 0), min(dt.datetime(2026, 12, 30, 16, 0, 0), ts_c))
        base[3] = ts_c.strftime("%Y-%m-%d %H:%M:%S")
        base[6] = "N"
        base[7] = base[5]
        base[8] = "CANCELLED"
        v_canc.append(base)

    vis_unique = vis_clean + v_canc
    vis_unique.sort(key=lambda r: (r[3], r[1], r[8]))
    for idx_u, row in enumerate(vis_unique):
        row[0] = f"VLV-{800001 + idx_u:06d}"

    comp_indices = [idx_u for idx_u, r in enumerate(vis_unique) if r[8] == "COMPLETED"]
    v_dup_idx = rng.choice(comp_indices, size=138, replace=False)
    v_dups = [list(vis_unique[idx_u]) for idx_u in v_dup_idx]

    vis_all = vis_unique + v_dups
    vis_all.sort(key=lambda r: (r[3], r[0]))
    _write_csv(
        os.path.join(out_dir, "substation_valve_visits_2021_2026.csv"),
        [
            "visit_id", "substation_id", "loop_code", "visit_timestamp", "prev_visit_timestamp",
            "valve_series_before", "found_bypassing", "valve_series_after", "visit_status",
        ],
        vis_all,
    )

    # 8. substation_valve_register_2026.csv (2,400 ACTIVE substations + 114 DECOMMISSIONED)
    reg_rows = []
    for (l_i, sub_id, dt_open, tech_end, mw_val) in s3["open_spells"]:
        lname = core.LOOPS[l_i]
        local_s = sub_id - l_i * 300
        ts_last = world.s3_t_to_dt(s3["t_end_hist"] - dt_open)
        inst_yr = int(rng.integers(1996, 2019))
        reg_rows.append([
            world.substation_id_str(lname, local_s),
            lname,
            f"{mw_val:.6f}",
            tech_lbl[tech_end],
            ts_last.strftime("%Y-%m-%d %H:%M:%S"),
            inst_yr,
            "ACTIVE",
        ])
    # 114 DECOMMISSIONED legacy substations (archived, excluded by Schedule DH-7 active scope)
    for k in range(114):
        l_i = k % len(core.LOOPS)
        lname = core.LOOPS[l_i]
        d_day = dt.date(int(rng.integers(2016, 2022)), int(rng.integers(1, 13)), int(rng.integers(1, 28)))
        while d_day.weekday() >= 5:
            d_day -= dt.timedelta(days=1)
        ts_dec = dt.datetime(
            d_day.year, d_day.month, d_day.day,
            int(rng.integers(8, 17)), int(rng.integers(0, 60)), int(rng.integers(0, 60)),
        )
        reg_rows.append([
            f"SUB-{world.LOOP_PREFIX[lname]}-{901 + (k // len(core.LOOPS)):03d}",
            lname,
            f"{rng.uniform(0.08, 0.24):.6f}",
            "GEN1_BRASS",
            ts_dec.strftime("%Y-%m-%d %H:%M:%S"),
            int(rng.integers(1984, 2005)),
            "DECOMMISSIONED",
        ])
    reg_rows.sort(key=lambda r: r[0])
    _write_csv(
        os.path.join(out_dir, "substation_valve_register_2026.csv"),
        [
            "substation_id", "loop_name", "connected_mw", "valve_series_2026_end",
            "last_visit_timestamp", "installed_year", "substation_status",
        ],
        reg_rows,
    )

    # 9. schedule_dh7_tariffs_2027.xlsx (Sheet 1: Loop_Tariffs_2027, Sheet 2: Seasonal_Schedule)
    wb_tar = openpyxl.Workbook()
    ws_t1 = wb_tar.active
    ws_t1.title = "Loop_Tariffs_2027"
    ws_t1.append([
        "loop_name", "river_basin", "route_km", "heat_tariff_czk_gj", "elec_tariff_czk_mwh",
        "connected_mw", "legacy_radiator_share", "bypass_intensity_gj_mw_day", "dh7_screen_kczk_km_yr",
    ])
    for lname in core.LOOPS:
        meta = core.LOOP_META[lname]
        ws_t1.append([
            lname,
            world.BASIN_NAMES[meta["basin"]],
            float(meta["route_km"]),
            float(meta["p_heat"]),
            float(meta["p_elec"]),
            float(meta["conn_mw"]),
            float(meta["f_leg"]),
            round(float(meta["q_byp_unit"] * core.BYP_GJ_SCALE), 6),
            float(core.SCREEN_LINE),
        ])
    _style_sheet(ws_t1, {"A": 14, "B": 16, "C": 12, "D": 20, "E": 20, "F": 15, "G": 22, "H": 26, "I": 22})

    ws_t2 = wb_tar.create_sheet("Seasonal_Schedule")
    ws_t2.append(["day_of_year", "seasonal_thermal_factor"])
    for d_i, mult in enumerate(s3["seas_byp_mult"], 1):
        ws_t2.append([d_i, round(float(mult), 8)])
    _style_sheet(ws_t2, {"A": 15, "B": 25})
    _save_xlsx(wb_tar, out_dir, "schedule_dh7_tariffs_2027.xlsx", "Schedule DH-7 2027 Loop Tariffs and Seasonal Schedule")

    # 10. historical_operating_summary_2021_2026.xlsx (Financial Control annual operating summary; ZERO 2027 forecasts)
    wb_his = openpyxl.Workbook()
    ws_his = wb_his.active
    ws_his.title = "Annual_Operating_Controls"
    ws_his.append([
        "calendar_year", "loop_name", "delivered_heat_gwh", "billed_heat_revenue_kczk",
        "makeup_water_m3", "trunk_conductive_loss_gj", "scada_pumping_elec_mwh",
        "completed_valve_visits", "bypassing_valve_visits",
    ])
    for yr in range(2021, 2027):
        yr_tar_scale = 0.78 + 0.042 * (yr - 2021)
        for lname in core.LOOPS:
            deliv_gwh = hist_heat_gwh[(lname, yr)]
            rev_kczk = deliv_gwh * 3600.0 * (core.LOOP_META[lname]["p_heat"] * yr_tar_scale) / 1000.0
            makeup = round(float(core.LOOP_META[lname]["route_km"] * rng.uniform(118.0, 168.0)), 1)
            ws_his.append([
                yr,
                lname,
                round(deliv_gwh, 2),
                round(rev_kczk, 1),
                makeup,
                round(hist_cond[(lname, yr)], 2),
                round(hist_pump[(lname, yr)], 3),
                int(hist_vis[(lname, yr)][0]),
                int(hist_vis[(lname, yr)][1]),
            ])
    _style_sheet(ws_his, {"A": 15, "B": 14, "C": 20, "D": 24, "E": 18, "F": 25, "G": 24, "H": 23, "I": 23})
    _save_xlsx(wb_his, out_dir, "historical_operating_summary_2021_2026.xlsx", "MTS Historical Loop Operating and Financial Control Summary 2021-2026")

    # 11. Distractor 1: chp_coal_biomass_fuel_mix_2021_2026.csv (72 monthly CHP plant generation fuel rows)
    chp_rows = []
    for yr in range(2021, 2027):
        for mo in range(1, 13):
            winter = 1.0 + 0.55 * np.cos(2.0 * np.pi * (mo - 1) / 12.0)
            coal = max(1200.0, 4200.0 * winter * (1.0 - 0.04 * (yr - 2021)) + rng.normal(0, 260))
            bio = max(600.0, 1850.0 * winter * (1.0 + 0.07 * (yr - 2021)) + rng.normal(0, 150))
            gas = max(300.0, 1400.0 * winter + rng.normal(0, 190))
            ets_eur = 62.0 + 4.5 * (yr - 2021) + rng.normal(0, 5.2)
            chp_rows.append([
                f"{yr}-{mo:02d}",
                "Brno-South CHP",
                f"{coal:.1f}",
                f"{bio:.1f}",
                f"{gas:.1f}",
                f"{ets_eur:.2f}",
            ])
    _write_csv(
        os.path.join(out_dir, "chp_coal_biomass_fuel_mix_2021_2026.csv"),
        ["reporting_month", "chp_station", "lignite_input_tj", "woodchip_biomass_tj", "natural_gas_tj", "eu_ets_price_eur_t"],
        chp_rows,
    )

    # 12. Distractor 2: customer_billing_arrears_summary_2026.xlsx (retail billing arrears by loop, unrelated to losses)
    wb_arr = openpyxl.Workbook()
    ws_arr = wb_arr.active
    ws_arr.title = "Billing_Arrears_2026"
    ws_arr.append([
        "loop_name", "active_billing_accounts", "billed_revenue_mczk",
        "arrears_30_59d_kczk", "arrears_60_89d_kczk", "arrears_90plus_kczk", "collection_days_avg",
    ])
    for lname in core.LOOPS:
        accts = int(rng.integers(240, 390))
        rev = round(float(rng.uniform(145.0, 265.0)), 2)
        a30 = round(float(rng.uniform(420.0, 1380.0)), 1)
        a60 = round(float(rng.uniform(140.0, 620.0)), 1)
        a90 = round(float(rng.uniform(85.0, 480.0)), 1)
        dso = round(float(rng.uniform(21.4, 34.8)), 1)
        ws_arr.append([lname, accts, rev, a30, a60, a90, dso])
    _style_sheet(ws_arr, {"A": 14, "B": 23, "C": 20, "D": 20, "E": 20, "F": 21, "G": 20})
    _save_xlsx(wb_arr, out_dir, "customer_billing_arrears_summary_2026.xlsx", "MTS Retail Customer Billing Arrears Summary 2026")

    # 13. Distractor 3: fleet_service_van_mileage_2026.csv (42 service vans x 4 quarters = 168 rows)
    van_rows = []
    depots = ["Brno-Sever", "Olomouc", "Zlin", "Jihlava", "Breclav"]
    van_depots = list(rng.choice(depots, size=42, replace=True))
    for v in range(1, 43):
        depot = str(van_depots[v - 1])
        odo = int(rng.integers(38000, 145000))
        for q in range(1, 5):
            km = int(rng.integers(3200, 7400))
            odo += km
            diesel = round(km * rng.uniform(0.078, 0.104), 1)
            van_rows.append([f"VAN-JM-{v:02d}", depot, f"2026-Q{q}", km, odo, diesel])
    _write_csv(
        os.path.join(out_dir, "fleet_service_van_mileage_2026.csv"),
        ["vehicle_id", "service_depot", "quarter", "quarterly_km", "closing_odometer_km", "diesel_liters"],
        van_rows,
    )
