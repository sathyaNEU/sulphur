#!/usr/bin/env python3
"""
task22/generator/pack.py
========================
Serializes world.py tables into task22/target/ with realistic Layer 1 mess
(exact batch-retry duplicates ~1%, TEST/CANCELLED diagnostic rows ~0.6%, mixed
Portuguese DD/MM/YYYY and ISO YYYY-MM-DD date strings, mixed MW/kW busbar power
units, district casing/whitespace variants) while preserving 100% clean-data
neutrality once conformed.
"""
import csv
import datetime as dt
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world  # noqa: E402


def _fmt_date_pt(iso_str, use_pt):
    if not use_pt:
        return iso_str
    if " " in iso_str:
        dpart, tpart = iso_str.split(" ", 1)
        y, m, d = dpart.split("-")
        return f"{d}/{m}/{y} {tpart}"
    y, m, d = iso_str.split("-")
    return f"{d}/{m}/{y}"


def _mess_district(d, rng):
    u = float(rng.random())
    if u < 0.015:
        return d.upper()
    if u < 0.030:
        return f" {d} "
    if u < 0.040:
        return d.lower()
    return d


def _inject_dups_and_diag(rows, id_col, dist_col, status_col, date_col, rng, dup_rate=0.011, diag_rate=0.006, pt_districts=("Evora", "Setubal")):
    """Apply neutral Layer 1 mess: mixed dates, district casing, exact duplicates, TEST/CANCELLED diagnostics."""
    out = []
    for r in rows:
        nr = dict(r)
        orig_d = nr[dist_col]
        use_pt = orig_d in pt_districts
        if date_col and date_col in nr:
            nr[date_col] = _fmt_date_pt(str(nr[date_col]), use_pt)
        nr[dist_col] = _mess_district(orig_d, rng)
        out.append(nr)
        if float(rng.random()) < dup_rate:
            # Exact retransmission duplicate (same record_id and values)
            out.append(dict(nr))
        if status_col and float(rng.random()) < diag_rate:
            dr = dict(nr)
            dr[id_col] = f"TST_{nr[id_col]}"
            dr[status_col] = "TEST" if float(rng.random()) < 0.55 else "CANCELLED"
            out.append(dr)
    return out


def _write_csv(path, rows, fieldnames):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def write_pack(target_dir, seed=core.SEED):
    os.makedirs(target_dir, exist_ok=True)
    w = world.generate_world(seed)
    rng = np.random.default_rng(seed + 777)

    # 1. operating_plan_2028.csv (clean filed plan)
    _write_csv(
        os.path.join(target_dir, "operating_plan_2028.csv"),
        w["operating_plan_2028"],
        ["district", "scale_60kv", "scale_mv", "scale_dist", "served_pods_2028",
         "line_km_60kv", "substations_60_15", "mv_feeders_active", "dist_circuits_total"],
    )

    # 2. bay_thermal_register.csv (clean asset register)
    _write_csv(
        os.path.join(target_dir, "bay_thermal_register.csv"),
        w["bay_thermal_register"],
        ["bay_id", "substation_id", "district", "thermal_rating_mw", "expected_2028_n1_events", "commissioning_year"],
    )

    # 3. bay_occupant_bookings_2022_2026.csv (~57k rows messy)
    bk_mess = _inject_dups_and_diag(
        w["bay_occupant_bookings_2022_2026"], "booking_id", "district", "record_status", "period_date",
        rng, dup_rate=0.011, diag_rate=0.005, pt_districts=("Evora", "Setubal"),
    )
    _write_csv(
        os.path.join(target_dir, "bay_occupant_bookings_2022_2026.csv"),
        bk_mess,
        ["booking_id", "bay_id", "substation_id", "district", "period_date", "occupant_id", "booked_mw", "record_status"],
    )

    # 4. substation_busbar_metering_2022_2026.csv (mixed MW and kW + duplicates/TEST + mixed dates)
    bm_raw = []
    for r in w["substation_busbar_metering_2022_2026"]:
        nr = dict(r)
        use_kw = (nr["district"] in ("Braga", "Evora") and float(rng.random()) < 0.45) or (float(rng.random()) < 0.12)
        if use_kw:
            nr["metered_busbar_value"] = round(nr["metered_busbar_mw"] * 1000.0, 1)
            nr["power_unit"] = "kW"
        else:
            nr["metered_busbar_value"] = nr["metered_busbar_mw"]
            nr["power_unit"] = "MW"
        del nr["metered_busbar_mw"]
        bm_raw.append(nr)
    bm_mess = _inject_dups_and_diag(
        bm_raw, "meter_id", "district", "record_status", "period_date",
        rng, dup_rate=0.012, diag_rate=0.007, pt_districts=("Evora", "Setubal"),
    )
    _write_csv(
        os.path.join(target_dir, "substation_busbar_metering_2022_2026.csv"),
        bm_mess,
        ["meter_id", "substation_id", "district", "period_date", "outdoor_temp_c",
         "industrial_activity_idx", "metered_busbar_value", "power_unit", "record_status"],
    )

    # 5. tie_contingency_events_2022_2026.csv
    ce_mess = _inject_dups_and_diag(
        w["tie_contingency_events_2022_2026"], "event_id", "district", "record_status", "period_date",
        rng, dup_rate=0.014, diag_rate=0.008, pt_districts=("Evora", "Setubal"),
    )
    _write_csv(
        os.path.join(target_dir, "tie_contingency_events_2022_2026.csv"),
        ce_mess,
        ["event_id", "bay_id", "substation_id", "district", "period_date",
         "surge_mw", "duration_hr", "unserved_mwh", "record_status"],
    )

    # 6. planned_bay_bookings_2028.csv
    _write_csv(
        os.path.join(target_dir, "planned_bay_bookings_2028.csv"),
        w["planned_bay_bookings_2028"],
        ["plan_row_id", "bay_id", "substation_id", "district", "plan_month", "occupant_id", "planned_booked_mw"],
    )

    # 7. subtransmission_corridors.csv
    _write_csv(
        os.path.join(target_dir, "subtransmission_corridors.csv"),
        w["subtransmission_corridors"],
        ["corridor_id", "upstream_district", "downstream_district", "voltage_kv", "line_length_km", "tie_mva"],
    )

    # 8. subtransmission_outage_log_2024_2026.csv
    o60_mess = _inject_dups_and_diag(
        w["subtransmission_outage_log_2024_2026"], "disturbance_id", "recorded_district", "record_status", "event_hour_ts",
        rng, dup_rate=0.015, diag_rate=0.009, pt_districts=("Evora", "Setubal"),
    )
    _write_csv(
        os.path.join(target_dir, "subtransmission_outage_log_2024_2026.csv"),
        o60_mess,
        ["disturbance_id", "event_hour_ts", "recorded_district", "customer_mwh_lost",
         "relay_trip_code", "restoration_hr", "trip_category", "record_status"],
    )

    # 9. grid_bus_voltage_hourly_2024_2026.csv (~159,500 rows, fast direct streaming!)
    V_mat = w["voltage_matrix"]
    t0_dt = w["voltage_t0"]
    n_dist, n_hours = V_mat.shape
    v_path = os.path.join(target_dir, "grid_bus_voltage_hourly_2024_2026.csv")
    # Precompute timestamps strings once (26,280 ISO and PT strings)
    iso_ts = [(t0_dt + dt.timedelta(hours=h)).strftime("%Y-%m-%d %H:00:00") for h in range(n_hours)]
    pt_ts = [(t0_dt + dt.timedelta(hours=h)).strftime("%d/%m/%Y %H:00:00") for h in range(n_hours)]
    rng_v = np.random.default_rng(seed + 778)
    # Pre-draw mess masks vectorized for blazing speed
    dup_flags = rng_v.random((n_dist, n_hours)) < 0.008
    diag_flags = rng_v.random((n_dist, n_hours)) < 0.004
    case_draws = rng_v.random((n_dist, n_hours))
    step_draws = rng_v.integers(1, 5, size=(n_dist, n_hours))
    seq_v = 100003
    with open(v_path, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["telemetry_id", "district", "hour_ts", "bus_voltage_dev_pct", "record_status"])
        for h in range(n_hours):
            ts_iso = iso_ts[h]
            ts_pt = pt_ts[h]
            for di, d in enumerate(core.DISTRICTS):
                seq_v += int(step_draws[di, h])
                tid = f"VT{seq_v:08d}"
                ts_s = ts_pt if d in ("Evora", "Setubal") else ts_iso
                cd = case_draws[di, h]
                dm = d.upper() if cd < 0.012 else (f" {d} " if cd < 0.024 else d)
                val = f"{V_mat[di, h]:.4f}"
                row = [tid, dm, ts_s, val, "ACTIVE"]
                wr.writerow(row)
                if dup_flags[di, h]:
                    wr.writerow(row)
                if diag_flags[di, h]:
                    wr.writerow([f"TST_{tid}", dm, ts_s, f"{V_mat[di, h] + 4.5:.4f}", "TEST"])

    # 10. mv_feeder_outage_reclose_2022_2026.csv (~18.3k rows)
    mv_mess = _inject_dups_and_diag(
        w["mv_feeder_outage_reclose_2022_2026"], "outage_id", "district", "record_status", "outage_start_ts",
        rng, dup_rate=0.011, diag_rate=0.006, pt_districts=("Evora", "Setubal"),
    )
    _write_csv(
        os.path.join(target_dir, "mv_feeder_outage_reclose_2022_2026.csv"),
        mv_mess,
        ["outage_id", "district", "feeder_id", "outage_start_ts", "duration_hr",
         "outdoor_temp_c", "ghi_kwm2", "pre_trip_net_mw", "reclose_2min_mw", "scada_net_mwh", "record_status"],
    )

    # 11. grid_export_dg_registry_2022_2026.csv
    _write_csv(
        os.path.join(target_dir, "grid_export_dg_registry_2022_2026.csv"),
        w["grid_export_dg_registry_2022_2026"],
        ["district", "year", "registered_export_mw_per_kwm2", "registered_export_installations", "nominal_export_nameplate_mw"],
    )

    # 12. circuit_automation_panel_2022_2026.csv (~6.1k rows)
    cp_mess = _inject_dups_and_diag(
        w["circuit_automation_panel_2022_2026"], "panel_id", "district", "record_status", None,
        rng, dup_rate=0.012, diag_rate=0.006,
    )
    _write_csv(
        os.path.join(target_dir, "circuit_automation_panel_2022_2026.csv"),
        cp_mess,
        ["panel_id", "circuit_id", "district", "year", "rollout_cohort",
         "circuit_load_mw", "circuit_outage_mwh", "sectionalizer_active", "record_status"],
    )

    # 13. segment_outage_panel_2022_2026.csv (~48.8k rows)
    sp_mess = _inject_dups_and_diag(
        w["segment_outage_panel_2022_2026"], "seg_row_id", "district", "record_status", None,
        rng, dup_rate=0.010, diag_rate=0.005,
    )
    _write_csv(
        os.path.join(target_dir, "segment_outage_panel_2022_2026.csv"),
        sp_mess,
        ["seg_row_id", "segment_id", "circuit_id", "district", "year", "rollout_cohort",
         "segment_load_mw", "segment_outage_hours", "segment_outage_mwh", "sectionalizer_active", "record_status"],
    )

    # 14 & 15. Unlabelled distractors
    _write_csv(
        os.path.join(target_dir, "substation_vegetation_contracts_2026.csv"),
        w["substation_vegetation_contracts_2026"],
        ["contract_ref", "district", "contractor_name", "completion_date",
         "corridor_hectares", "invoice_eur", "compliance_status"],
    )
    _write_csv(
        os.path.join(target_dir, "regional_fleet_fuel_log_2026.csv"),
        w["regional_fleet_fuel_log_2026"],
        ["log_id", "district", "depot_name", "billing_month",
         "diesel_liters", "distance_km", "fuel_spend_eur"],
    )


if __name__ == "__main__":
    tdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    write_pack(tdir)
    print("Pack CSVs written to", tdir)
