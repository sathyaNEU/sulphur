"""Read and conform task22 v5 raw files exclusively from target/ into the exact structures core.py's estimators expect."""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl

import core
import world


def _parse_date(ds):
    ds = ds.strip()
    if "." in ds:
        dd, mm, yy = ds.split(".")
        return dt.date(int(yy), int(mm), int(dd))
    return dt.date.fromisoformat(ds[:10])


def _parse_ts(ts):
    return dt.datetime.strptime(ts.strip(), "%Y-%m-%d %H:%M:%S")


def load_pack(target_dir, keep_dups=False, drop_pre23=False, keep_tests=False, keep_decomm=False):
    """Parse target/ files into conformed world arrays + cleaning and control-total diagnostics."""
    # 1. Crosswalk
    legacy_to_loop = {}
    basin_of_loop = {}
    with open(os.path.join(target_dir, "erp_loop_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            legacy_to_loop[r["legacy_loop_code"]] = r["canonical_loop_name"]
            basin_of_loop[r["canonical_loop_name"]] = world.BASIN_IDX[r["river_basin"]]

    def map_loop(code):
        return legacy_to_loop.get(code, code)

    # 2. Schedule DH-7 tariffs & seasonal schedule
    wb_tar = openpyxl.load_workbook(os.path.join(target_dir, "schedule_dh7_tariffs_2027.xlsx"), data_only=True)
    ws_t1 = wb_tar["Loop_Tariffs_2027"]
    hdr_t1 = [c.value for c in ws_t1[1]]
    tariffs = {}
    for row in ws_t1.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_t1, row))
        tariffs[rec["loop_name"]] = dict(
            basin=world.BASIN_IDX[rec["river_basin"]],
            route_km=float(rec["route_km"]),
            p_heat=float(rec["heat_tariff_czk_gj"]),
            p_elec=float(rec["elec_tariff_czk_mwh"]),
            conn_mw=float(rec["connected_mw"]),
            f_leg=float(rec["legacy_radiator_share"]),
            byp_intensity=float(rec["bypass_intensity_gj_mw_day"]),
            screen=float(rec["dh7_screen_kczk_km_yr"]),
        )
    ws_t2 = wb_tar["Seasonal_Schedule"]
    seas_rows = sorted(
        [(int(r[0]), float(r[1])) for r in ws_t2.iter_rows(min_row=2, values_only=True) if r[0] is not None]
    )
    seas_byp_mult = np.array([v for _, v in seas_rows], dtype=float)
    wb_tar.close()

    # 3. Historical operating controls (2021-2026)
    wb_his = openpyxl.load_workbook(os.path.join(target_dir, "historical_operating_summary_2021_2026.xlsx"), data_only=True)
    ws_his = wb_his["Annual_Operating_Controls"]
    hdr_his = [c.value for c in ws_his[1]]
    controls = {}
    for row in ws_his.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        rec = dict(zip(hdr_his, row))
        controls[(rec["loop_name"], int(rec["calendar_year"]))] = dict(
            cond_gj=float(rec["trunk_conductive_loss_gj"]),
            pump_mwh=float(rec["scada_pumping_elec_mwh"]),
            visits=int(rec["completed_valve_visits"]),
            byp_visits=int(rec["bypassing_valve_visits"]),
        )
    wb_his.close()

    # 4. Branch register
    wb_br = openpyxl.load_workbook(os.path.join(target_dir, "loop_asset_and_branch_register.xlsx"), data_only=True)
    ws_br = wb_br["Trunk_Branches"]
    hdr_br = [c.value for c in ws_br[1]]
    br_meta = []
    bid_to_idx = {}
    soil_to_idx = {s: idx for idx, s in enumerate(core.SOIL_CLASSES)}
    for row in ws_br.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        rec = dict(zip(hdr_br, row))
        idx = len(br_meta)
        br_meta.append(rec)
        bid_to_idx[rec["branch_id"]] = idx
        bid_to_idx[rec["legacy_branch_id"]] = idx
    wb_br.close()
    n_branches = len(br_meta)
    br_loop = np.array([core.LOOP_IDX[r["loop_name"]] for r in br_meta], dtype=int)
    br_basin = np.array([world.BASIN_IDX[r["river_basin"]] for r in br_meta], dtype=int)
    br_soil = np.array([soil_to_idx[r["soil_burial_class"]] for r in br_meta], dtype=int)
    br_len = np.array([float(r["branch_length_km"]) for r in br_meta], dtype=float)

    # 5. CHMI 30-year hydrology (1997-2026)
    n_years_hist = 30
    n_weeks_30 = n_years_hist * 52
    obs_start_w = 22 * 52
    n_weeks_obs = n_weeks_30 - obs_start_w
    t_air = np.zeros((3, n_weeks_30))
    t_soil = np.zeros((3, n_weeks_30))
    precip = np.zeros((3, n_weeks_30))
    pet = np.zeros((3, n_weeks_30))
    with open(os.path.join(target_dir, "chmi_moravia_hydro_1997_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            b = world.BASIN_IDX[r["river_basin"]]
            w_idx = (int(r["calendar_year"]) - 1997) * 52 + (int(r["week_of_year"]) - 1)
            t_air[b, w_idx] = float(r["air_temp_c"])
            t_soil[b, w_idx] = float(r["soil_temp_c"])
            precip[b, w_idx] = float(r["precip_mm"])
            pet[b, w_idx] = float(r["pet_mm"])

    # 6. Trunk branch telemetry (2019-2026)
    q_obs = np.zeros((n_branches, n_weeks_obs))
    q_cnt = np.zeros((n_branches, n_weeks_obs))
    obs_air_tw = []
    seen_thm = set()
    thm_stats = dict(raw_rows=0, dups_dropped=0, test_dropped=0, legacy_mapped=0, clean_rows=0)
    with open(os.path.join(target_dir, "trunk_branch_thermal_telemetry_2019_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            thm_stats["raw_rows"] += 1
            rid = r["record_id"]
            if not keep_dups and rid in seen_thm:
                thm_stats["dups_dropped"] += 1
                continue
            seen_thm.add(rid)
            if not keep_tests and r["record_status"] != "VALID":
                thm_stats["test_dropped"] += 1
                continue
            yr = int(r["calendar_year"])
            if drop_pre23 and yr < 2023:
                continue
            if r["loop_code"] in legacy_to_loop:
                thm_stats["legacy_mapped"] += 1
            k = bid_to_idx[r["branch_id"]]
            w_rel = (yr - 2019) * 52 + (int(r["week_of_year"]) - 1)
            q_obs[k, w_rel] += float(r["conductive_loss_gj"])
            q_cnt[k, w_rel] += 1.0
            if r["record_status"] == "VALID":
                obs_air_tw.append((t_air[br_basin[k], obs_start_w + w_rel], float(r["mean_water_temp_c"])))
            thm_stats["clean_rows"] += 1

    # Verify mean_water_temp_c consistency and handle any averaged test/dup overwrite if keep_tests/keep_dups
    if keep_tests or keep_dups:
        q_obs = np.where(q_cnt > 0, q_obs / np.maximum(q_cnt, 1.0), q_obs)

    # Fit exact outdoor-reset curve T_avg(T_air) directly from observed 2019-2026 telemetry (zero hardcoded constants)
    uniq_tw = sorted(set(obs_air_tw))
    xs_tw = np.array([p[0] for p in uniq_tw], dtype=float)
    ys_tw = np.array([p[1] for p in uniq_tw], dtype=float)
    t_summer = float(np.median(ys_tw[xs_tw > 16.0]))
    m_lin = ys_tw > (t_summer + 0.05)
    slope_tw, int_tw = np.polyfit(xs_tw[m_lin], ys_tw[m_lin], 1)
    t_kink = (t_summer - int_tw) / slope_tw
    t_avg_30 = np.zeros((core.N_LOOPS, n_weeks_30))
    for i, lname in enumerate(core.LOOPS):
        b = tariffs[lname]["basin"]
        t_avg_30[i] = t_summer + (-slope_tw) * np.maximum(0.0, t_kink - t_air[b])

    s1_dict = dict(
        n_years_hist=n_years_hist,
        n_weeks_30=n_weeks_30,
        obs_start_w=obs_start_w,
        n_weeks_obs=n_weeks_obs,
        wk_of_yr=np.arange(n_weeks_30) % 52,
        yr_idx=np.arange(n_weeks_30) // 52,
        t_air=t_air,
        t_soil=t_soil,
        precip=precip,
        pet=pet,
        t_avg_30=t_avg_30,
        br_loop=br_loop,
        br_basin=br_basin,
        br_soil=br_soil,
        br_len=br_len,
        q_obs=q_obs,
        truth={n: 0.0 for n in core.LOOPS},
    )

    # 7. SCADA hydraulic half-days (2021-2026)
    n_hd_hist = 6 * 730
    t_out_s2 = np.zeros((core.N_LOOPS, n_hd_hist))
    q_mw_s2 = np.zeros((core.N_LOOPS, n_hd_hist))
    t_sup_s2 = np.zeros((core.N_LOOPS, n_hd_hist))
    t_ret_s2 = np.zeros((core.N_LOOPS, n_hd_hist))
    mdot_s2 = np.zeros((core.N_LOOPS, n_hd_hist))
    epump_s2 = np.zeros((core.N_LOOPS, n_hd_hist))
    derate_s2 = np.zeros((core.N_LOOPS, n_hd_hist), dtype=bool)
    sc_cnt = np.zeros((core.N_LOOPS, n_hd_hist))

    seen_sc = set()
    sc_stats = dict(raw_rows=0, dups_dropped=0, test_dropped=0, legacy_mapped=0, czech_dates=0, clean_rows=0)
    with open(os.path.join(target_dir, "scada_hydraulic_halfday_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sc_stats["raw_rows"] += 1
            iid = r["interval_id"]
            if not keep_dups and iid in seen_sc:
                sc_stats["dups_dropped"] += 1
                continue
            seen_sc.add(iid)
            if not keep_tests and r["telemetry_flag"] != "OK":
                sc_stats["test_dropped"] += 1
                continue
            if "." in r["obs_date"]:
                sc_stats["czech_dates"] += 1
            d_obj = _parse_date(r["obs_date"])
            if drop_pre23 and d_obj.year < 2023:
                continue
            if r["loop_code"] in legacy_to_loop:
                sc_stats["legacy_mapped"] += 1
            lname = map_loop(r["loop_code"])
            i = core.LOOP_IDX[lname]
            yr_off = d_obj.year - 2021
            doy = (d_obj - dt.date(d_obj.year, 1, 1)).days
            t_idx = yr_off * 730 + doy * 2 + (0 if r["half_day"] == "AM" else 1)
            t_out_s2[i, t_idx] += float(r["outdoor_temp_c"])
            q_mw_s2[i, t_idx] += float(r["heat_delivered_mw"])
            t_sup_s2[i, t_idx] += float(r["supply_temp_c"])
            t_ret_s2[i, t_idx] += float(r["return_temp_c"])
            mdot_s2[i, t_idx] += float(r["mass_flow_tph"])
            epump_s2[i, t_idx] += float(r["pumping_elec_mwh"])
            derate_s2[i, t_idx] = derate_s2[i, t_idx] or (r["plant_derate_flag"] == "Y")
            sc_cnt[i, t_idx] += 1.0
            sc_stats["clean_rows"] += 1

    if keep_tests or keep_dups:
        div = np.maximum(sc_cnt, 1.0)
        t_out_s2 /= div
        q_mw_s2 /= div
        t_sup_s2 /= div
        t_ret_s2 /= div
        mdot_s2 /= div
        epump_s2 /= div

    # 8. Filed 2027 supply temperature schedule
    t_out_27 = np.zeros((core.N_LOOPS, 730))
    q_mw_27 = np.zeros((core.N_LOOPS, 730))
    t_sup_27 = np.zeros((core.N_LOOPS, 730))
    wb_27 = openpyxl.load_workbook(os.path.join(target_dir, "supply_temp_schedule_2027.xlsx"), data_only=True)
    ws_27 = wb_27["Schedule_2027_HalfDays"]
    for row in ws_27.iter_rows(min_row=2, values_only=True):
        if not row[0]:
            continue
        i = core.LOOP_IDX[row[0]]
        doy = int(row[1]) - 1
        t_idx = doy * 2 + (0 if row[2] == "AM" else 1)
        t_out_27[i, t_idx] = float(row[3])
        q_mw_27[i, t_idx] = float(row[4])
        t_sup_27[i, t_idx] = float(row[5])
    wb_27.close()

    s2_dict = dict(
        yr_s2=np.arange(n_hd_hist) // 730,
        t_out=t_out_s2,
        q_mw=q_mw_s2,
        t_sup=t_sup_s2,
        t_ret=t_ret_s2,
        mdot=mdot_s2,
        epump=epump_s2,
        derate=derate_s2,
        t_out_27=t_out_27,
        q_mw_27=q_mw_27,
        t_sup_27=t_sup_27,
        truth={n: 0.0 for n in core.LOOPS},
    )

    # 9. Substation valve register (2026-end active snapshot)
    tech_code = {"GEN1_BRASS": 1, "GEN2_CERAMIC": 2}
    sub_id_map = {}
    open_spells = []
    sub_meta = {}
    reg_stats = dict(raw_rows=0, active=0, decomm_dropped=0)
    with open(os.path.join(target_dir, "substation_valve_register_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            reg_stats["raw_rows"] += 1
            if not keep_decomm and r["substation_status"] != "ACTIVE":
                reg_stats["decomm_dropped"] += 1
                continue
            reg_stats["active"] += 1
            lname = r["loop_name"]
            l_i = core.LOOP_IDX[lname]
            sid_str = r["substation_id"]
            local_num = int(sid_str.split("-")[-1]) - 1
            sid_int = l_i * 300 + local_num
            sub_id_map[sid_str] = (l_i, sid_int)
            mw = float(r["connected_mw"])
            tech_end = tech_code[r["valve_series_2026_end"]]
            t_last = world.s3_dt_to_t(_parse_ts(r["last_visit_timestamp"]))
            dt_open = max(1e-6, 6.0 - t_last)
            open_spells.append((l_i, sid_int, dt_open, tech_end, mw))
            sub_meta[sid_str] = (l_i, sid_int, mw, tech_end, t_last)

    # 10. Substation valve visits (2021-2026)
    visits = []
    seen_v = set()
    vlv_stats = dict(raw_rows=0, dups_dropped=0, canc_dropped=0, legacy_mapped=0, clean_rows=0)
    vis_by_sub = {}
    with open(os.path.join(target_dir, "substation_valve_visits_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            vlv_stats["raw_rows"] += 1
            vid = r["visit_id"]
            if not keep_dups and vid in seen_v:
                vlv_stats["dups_dropped"] += 1
                continue
            seen_v.add(vid)
            if not keep_tests and r["visit_status"] != "COMPLETED":
                vlv_stats["canc_dropped"] += 1
                continue
            ts_v = _parse_ts(r["visit_timestamp"])
            if drop_pre23 and ts_v.year < 2023:
                continue
            if r["loop_code"] in legacy_to_loop:
                vlv_stats["legacy_mapped"] += 1
            sid_str = r["substation_id"]
            if sid_str not in sub_id_map:
                continue
            l_i, sid_int = sub_id_map[sid_str]
            ts_p = _parse_ts(r["prev_visit_timestamp"])
            t_next = world.s3_dt_to_t(ts_v)
            t_prev = world.s3_dt_to_t(ts_p)
            dt_yr = max(1e-6, t_next - t_prev)
            tb = tech_code[r["valve_series_before"]]
            ta = tech_code[r["valve_series_after"]]
            sf = 1 if r["found_bypassing"] == "Y" else 0
            rec = (l_i, sid_int, t_next, dt_yr, tb, sf, ta, t_prev >= 0.0)
            visits.append(rec)
            vis_by_sub.setdefault(sid_str, []).append((t_next, t_prev, tb, ta))
            vlv_stats["clean_rows"] += 1

    # Reconstruct open_spells_2025 (snapshot at t = 5.0 -> 2025-12-31 00:00) strictly from target/ files!
    open_spells_2025 = []
    for sid_str, (l_i, sid_int, mw, tech_end, t_last_26) in sub_meta.items():
        vlist = sorted(vis_by_sub.get(sid_str, []), key=lambda x: x[0])
        v26 = [x for x in vlist if x[0] > 5.0]
        if v26:
            # First visit after t=5.0 carries exact (t_prev, tech_before) of the open spell spanning t=5.0!
            first_26 = v26[0]
            dt_open_25 = max(1e-6, 5.0 - first_26[1])
            tech_25 = first_26[2]
        else:
            # No visit in 2026: same open spell at 2026-end was already open at t=5.0!
            dt_open_25 = max(1e-6, 5.0 - t_last_26)
            tech_25 = tech_end
        open_spells_2025.append((l_i, sid_int, dt_open_25, tech_25, mw))

    s3_dict = dict(
        t_end_hist=6.0,
        t_cut_pol=4.5,
        seas_byp_mult=seas_byp_mult,
        visits=visits,
        open_spells=open_spells,
        open_spells_2025=open_spells_2025,
        truth={n: 0.0 for n in core.LOOPS},
    )

    return dict(
        s1=s1_dict,
        s2=s2_dict,
        s3=s3_dict,
        tariffs=tariffs,
        controls=controls,
        cleaning=dict(trunk=thm_stats, scada=sc_stats, visits=vlv_stats, register=reg_stats),
    )
