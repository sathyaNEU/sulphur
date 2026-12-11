#!/usr/bin/env python3
"""task6/generator/pack.py (Architecture 12): Write all 10 tabular/Excel input files
under task6/target/ strictly from frozen core.py (SEED = 61201):
  1. ring_code_crosswalk.csv
  2. backbone_schedule_2027.xlsx (APPROVED_2027 + DRAFT_2026)
  3. ring_traffic_and_sla_penalties_2024_2026.csv (~23,190 rows; exact dups + Q1-2024 legacy)
  4. noc_transponder_availability_2024_2026.csv (7,672 daily rows; Q1-2024 legacy)
  5. amplifier_thermal_load_and_ber_2024_2026.csv (~7,730 rows; exact dups + Q1-2024 legacy)
  6. access_node_otdr_checks_2024_2026.csv (~515,200 rows; exact per-node yearly + odd/even split)
  7. node_emergency_repairs_2024_2026.csv (26,880 canonical node-year rows; annual node_age_yr +1/yr)
  8. alpine_transit_power_tariffs_2024_2026.csv (unlabelled distractor 1)
  9. cantonal_duct_lease_index_2024_2026.csv (unlabelled distractor 2; alpine vs lowland geography)
 10. spare_optics_warehouse_freight_2024_2026.xlsx (unlabelled distractor 3)

Zero latent columns, zero sweep-8 column names, non-constant ID steps (H37), all dates <= 2026-12-31,
no Swiss public-holiday OTDR checks (01-01, 12-25, 12-26).
"""
import csv
import io
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core        # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
RINGS = WD.RINGS
RM = WD.RING_META

Q1_2024_END_DAY = 91
DAYS_2024 = 366
DAYS_2025 = 365
DAYS_2026 = 365


def _ring_out(g, is_q1_2024):
    return RM[g]["legacy"] if is_q1_2024 else g


def _jittered_ids(rng, prefix, n, start=100000):
    steps = rng.integers(1, 5, size=n)
    vals = start + np.cumsum(steps)
    return [f"{prefix}-{v:07d}" for v in vals]


def write_crosswalk(target_dir):
    path = os.path.join(target_dir, F["crosswalk"])
    cols = [
        "legacy_q1_2024_code", "ring_code", "ring_name", "canton",
        "noc_hub", "depot_bay_group", "route_km",
    ]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for g in RINGS:
            m = RM[g]
            w.writerow([
                m["legacy"], g, m["name"], m["canton"],
                m["noc_hub"], m["depot_bay_group"], m["route_km"],
            ])


def _style_xlsx_sheet(ws, headers, widths):
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor="1E2D3B")
    data_font = Font(name="Calibri", size=10, color="1A2433")
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.font = hdr_font
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.font = data_font
    for ci, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"


def write_schedule_xlsx(target_dir):
    wb = Workbook()
    ws_app = wb.active
    ws_app.title = "APPROVED_2027"
    ws_drf = wb.create_sheet("DRAFT_2026")

    headers = [
        "ring_code", "ring_name", "canton", "route_km",
        "protection_alloc_2027_tbps", "sustained_drive_power_2027_dbm",
        "target_splice_alert_rate_2027", "sla_tariff_chf_per_min",
        "fec_tariff_chf_per_event", "statutory_weeks_per_yr",
        "statutory_nodes_per_100km", "schedule_status",
    ]
    widths = [12, 14, 9, 11, 24, 26, 24, 18, 20, 18, 20, 16]

    for ws, is_app in ((ws_app, True), (ws_drf, False)):
        ws.append(headers)
        for g in RINGS:
            m = RM[g]
            if is_app:
                x27 = core.S1_PARAMS[g]["x_2027"]
                p27 = core.S2_PARAMS[g]["p_2027"]
                p3 = core.S3_PARAMS[g]["p_2027"]
                status = "APPROVED_2027"
            else:
                x27 = m["draft_x_2027"]
                p27 = m["draft_p_2027"]
                p3 = m["draft_p3_2027"]
                status = "SUPERSEDED_DRAFT"
            ws.append([
                g, m["name"], m["canton"], m["route_km"],
                x27, p27, p3, WD.SLA_CHF_PER_MIN, WD.FEC_CHF_PER_EVENT,
                WD.STATUTORY_WEEKS, WD.NODES_PER_100KM, status,
            ])
        _style_xlsx_sheet(ws, headers, widths)
        for row_i in range(2, 2 + len(RINGS)):
            ws.cell(row=row_i, column=4).number_format = "#,##0"
            ws.cell(row=row_i, column=5).number_format = "0.0"
            ws.cell(row=row_i, column=6).number_format = "0.0"
            ws.cell(row=row_i, column=7).number_format = "0.00"
            ws.cell(row=row_i, column=8).number_format = "0.00"
            ws.cell(row=row_i, column=9).number_format = "0.00"

    wb.save(os.path.join(target_dir, F["schedule_xlsx"]))


def write_step1_files(target_dir, s1_data):
    rng_s = np.random.default_rng(WD.SEED + 11)
    rng_d = np.random.default_rng(WD.SEED + 12)
    day_isos = [WD.day_to_iso(d) for d in range(core.S1_DAYS)]

    # 1. Shift-level SLA log (23,016 canonical + 174 exact duplicates = 23,190)
    n_canon = len(RINGS) * core.S1_N_SHIFT
    shift_ids = _jittered_ids(rng_s, "SHF", n_canon, start=210000)
    rows = []
    idx = 0
    for g in RINGS:
        d = s1_data[g]
        day_idx = d["day_idx"]
        sc = d["shift_code"]
        yr = d["year"]
        X = d["X"]
        Y = d["Y"]
        tload = WD.TRAFFIC_BASE_GBPS + WD.TRAFFIC_SCALE_GBPS * d["w1"]
        w2 = d["w2"]
        assert float(np.min(X)) > 0.0 and float(np.min(Y)) > 0.0 and float(np.min(tload)) > 0.0
        for t in range(core.S1_N_SHIFT):
            di = int(day_idx[t])
            rc = _ring_out(g, di < Q1_2024_END_DAY)
            rows.append([
                shift_ids[idx], rc, day_isos[di], int(yr[t]), WD.SHIFT_LABELS[int(sc[t])],
                f"{X[t]:.5f}", f"{Y[t]:.5f}", f"{tload[t]:.5f}", f"{w2[t]:.5f}",
            ])
            idx += 1

    dup_idx = sorted(rng_s.choice(n_canon, size=174, replace=False).tolist())
    dup_map = {i: list(rows[i]) for i in dup_idx}
    out_rows = []
    for i, r in enumerate(rows):
        out_rows.append(r)
        if i in dup_map:
            out_rows.append(dup_map[i])

    cols_s = [
        "shift_record_id", "ring_code", "shift_date", "year", "shift_code",
        "protection_capacity_tbps", "outage_min_per_100km", "traffic_load_gbps",
        "alpine_weather_idx",
    ]
    with open(os.path.join(target_dir, F["sla_shifts"]), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols_s)
        w.writerows(out_rows)

    # 2. Daily NOC depot optical capacity & rack readiness roster (7,672 canonical daily rows)
    n_dep = len(RINGS) * core.S1_DAYS
    dep_ids = _jittered_ids(rng_d, "DEP", n_dep, start=410000)
    fw_cycles = ("FW-24.1", "FW-24.2", "FW-25.1", "FW-25.2", "FW-26.1", "FW-26.2")
    dep_rows = []
    idx = 0
    for g in RINGS:
        d = s1_data[g]
        z1d = WD.DEPOT_CAP_BASE_TBPS + d["z1_day"]
        z2d = WD.RACK_READY_BASE_PCT + WD.RACK_READY_SCALE_PCT * d["z2_day"]
        assert float(np.min(z1d)) > 1.0
        assert float(np.min(z2d)) > 50.0 and float(np.max(z2d)) < 99.9
        for di in range(core.S1_DAYS):
            yr_i = 2024 if di < DAYS_2024 else (2025 if di < DAYS_2024 + DAYS_2025 else 2026)
            rc = _ring_out(g, di < Q1_2024_END_DAY)
            fw = fw_cycles[min(di // 183, len(fw_cycles) - 1)]
            dep_rows.append([
                dep_ids[idx], rc, day_isos[di], yr_i,
                f"{z1d[di]:.5f}", f"{z2d[di]:.5f}", fw,
            ])
            idx += 1

    cols_d = [
        "depot_day_id", "ring_code", "schedule_date", "year",
        "depot_optics_capacity_tbps", "scheduled_rack_readiness_pct",
        "planned_firmware_cycle",
    ]
    with open(os.path.join(target_dir, F["depot_avail"]), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols_d)
        w.writerows(dep_rows)


def write_step2_file(target_dir, s2_data):
    rng = np.random.default_rng(WD.SEED + 13)
    day_isos = [WD.day_to_iso(d) for d in range(core.S2_DAYS)]

    n_canon = len(RINGS) * core.S2_DAYS
    amp_ids = _jittered_ids(rng, "AMP", n_canon, start=530000)
    rows = []
    idx = 0
    for g in RINGS:
        d = s2_data[g]
        P, Y, w1, yr = d["P"], d["Y"], d["w1"], d["year"]
        util_pct = WD.DWDM_UTIL_BASE_PCT + WD.DWDM_UTIL_SCALE_PCT * d["w2"]
        assert float(np.min(P)) > 0.0 and float(np.min(Y)) > 0.0
        assert float(np.min(util_pct)) > 20.0 and float(np.max(util_pct)) < 99.0
        for di in range(core.S2_DAYS):
            rc = _ring_out(g, di < Q1_2024_END_DAY)
            rows.append([
                amp_ids[idx], rc, day_isos[di], int(yr[di]),
                f"{P[di]:.5f}", f"{Y[di]:.5f}", f"{w1[di]:.5f}", f"{util_pct[di]:.5f}",
            ])
            idx += 1

    dup_idx = sorted(rng.choice(n_canon, size=58, replace=False).tolist())
    dup_map = {i: list(rows[i]) for i in dup_idx}
    out_rows = []
    for i, r in enumerate(rows):
        out_rows.append(r)
        if i in dup_map:
            out_rows.append(dup_map[i])

    cols = [
        "amp_day_id", "ring_code", "obs_date", "year",
        "drive_power_dbm", "fec_events_wk_per_100km",
        "vault_thermal_anom_c", "dwdm_spectrum_util_pct",
    ]
    with open(os.path.join(target_dir, F["amp_ber"]), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        w.writerows(out_rows)


def _split_k_odd_by_year(n24, n25, n26, k24, k25, k26, k_odd_target):
    o24 = (n24 + 1) // 2
    e24 = n24 - o24
    o25 = (n24 + n25 + 1) // 2 - o24
    e25 = n25 - o25
    o26 = (n24 + n25 + n26 + 1) // 2 - o24 - o25
    e26 = n26 - o26

    lo24, hi24 = max(0, k24 - e24), min(k24, o24)
    lo25, hi25 = max(0, k25 - e25), min(k25, o25)
    lo26, hi26 = max(0, k26 - e26), min(k26, o26)

    lo_tot = lo24 + lo25 + lo26
    hi_tot = hi24 + hi25 + hi26
    target = min(max(k_odd_target, lo_tot), hi_tot)

    ko24, ko25, ko26 = lo24, lo25, lo26
    rem = target - lo_tot
    if rem > 0:
        cap24, cap25, cap26 = hi24 - lo24, hi25 - lo25, hi26 - lo26
        add24 = min(cap24, int(round(rem * cap24 / max(cap24 + cap25 + cap26, 1))))
        ko24 += add24
        rem -= add24
        if rem > 0:
            add25 = min(cap25, int(round(rem * cap25 / max(cap25 + cap26, 1))))
            ko25 += add25
            rem -= add25
        if rem > 0:
            add26 = min(cap26, rem)
            ko26 += add26
            rem -= add26
        if rem > 0:
            a24 = min(hi24 - ko24, rem)
            ko24 += a24
            rem -= a24
        if rem > 0:
            a25 = min(hi25 - ko25, rem)
            ko25 += a25
            rem -= a25
    return (o24, e24, ko24, k24 - ko24), (o25, e25, ko25, k25 - ko25), (o26, e26, ko26, k26 - ko26)


def write_step3_files(target_dir, s3_data):
    rng_o = np.random.default_rng(WD.SEED + 14)
    rng_r = np.random.default_rng(WD.SEED + 15)

    day_isos = [WD.day_to_iso(d) for d in range(core.S1_DAYS)]
    # Exclude major Swiss field-crew public holidays (01-01, 12-25, 12-26) for routine OTDR checks
    holiday_shift = {}
    for d_i, iso in enumerate(day_isos):
        mmdd = iso[5:]
        if mmdd == "01-01":
            holiday_shift[d_i] = d_i + 1
        elif mmdd == "12-25":
            holiday_shift[d_i] = d_i - 2
        elif mmdd == "12-26":
            holiday_shift[d_i] = d_i + 1

    yr_bounds = [
        (2024, 0, DAYS_2024),
        (2025, DAYS_2024, DAYS_2024 + DAYS_2025),
        (2026, DAYS_2024 + DAYS_2025, core.S1_DAYS),
    ]

    # 1. Annual node emergency repair cost ledger (26,880 canonical rows; node_age_yr increments +1.0/yr)
    n_rep = len(RINGS) * core.S3_N_NODES * core.S3_YEARS
    rep_ids = _jittered_ids(rng_r, "REP", n_rep, start=710000)
    rep_buf = io.StringIO()
    rw = csv.writer(rep_buf)
    rw.writerow([
        "repair_ledger_id", "node_id", "ring_code", "district_id", "year",
        "node_age_yr", "cabinet_class", "emergency_repair_cost_chf_k",
    ])
    r_idx = 0
    for g in RINGS:
        d = s3_data[g]
        dist_id = d["dist_id"]
        age_2025 = WD.NODE_AGE_BASE_YR + WD.NODE_AGE_SCALE_YR * d["age"]
        bur = d["buried"]
        assert float(np.min(age_2025 - 1.0)) > 1.0
        for i in range(core.S3_N_NODES):
            nid = f"{g}-N{i + 1:04d}"
            did = f"{g}-D{int(dist_id[i]) + 1:02d}"
            cab = WD.CABINET_LABELS[int(bur[i])]
            a25 = float(age_2025[i])
            for y_i, age_off, c_arr in ((2024, -1.0, d["c24"]), (2025, 0.0, d["c25"]), (2026, 1.0, d["c26"])):
                c_val = float(c_arr[i])
                assert c_val > 0.0
                rw.writerow([rep_ids[r_idx], nid, g, did, y_i, f"{a25 + age_off:.5f}", cab, f"{c_val:.5f}"])
                r_idx += 1
    with open(os.path.join(target_dir, F["node_repairs"]), "w", encoding="utf-8", newline="") as fh:
        fh.write(rep_buf.getvalue())

    # 2. Individual OTDR splice-closure check log (514,025 canonical + 1,175 exact duplicates = 515,200)
    tot_canon = sum(int(np.sum(s3_data[g]["n_tot"])) for g in RINGS)
    steps = rng_o.integers(1, 4, size=tot_canon)
    id_nums = 1000000 + np.cumsum(steps)
    dup_positions = set(rng_o.choice(tot_canon, size=1175, replace=False).tolist())

    out_path = os.path.join(target_dir, F["otdr_checks"])
    lines = ["otdr_check_id,node_id,ring_code,district_id,check_date,year,check_seq,splice_status\n"]
    c_idx = 0

    for g in RINGS:
        d = s3_data[g]
        leg = RM[g]["legacy"]
        dist_id = d["dist_id"]
        n24_a, n25_a, n26_a = d["n24"], d["n25"], d["n26"]
        k24_a, k25_a, k26_a = d["k24"], d["k25"], d["k26"]
        k_odd_a = d["k_odd"]

        for i in range(core.S3_N_NODES):
            nid = f"{g}-N{i + 1:04d}"
            did = f"{g}-D{int(dist_id[i]) + 1:02d}"
            n24, n25, n26 = int(n24_a[i]), int(n25_a[i]), int(n26_a[i])
            k24, k25, k26 = int(k24_a[i]), int(k25_a[i]), int(k26_a[i])
            sp = _split_k_odd_by_year(n24, n25, n26, k24, k25, k26, int(k_odd_a[i]))

            seq_cur = 1
            for (yr_i, d_lo, d_hi), n_y, (o_y, e_y, ko_y, ke_y) in zip(yr_bounds, (n24, n25, n26), sp):
                span = d_hi - d_lo
                base_days = d_lo + np.floor((np.arange(n_y) + 0.5) * (span / n_y)).astype(int)
                jitter = rng_o.integers(-2, 3, size=n_y)
                raw_days = np.clip(base_days + jitter, d_lo, d_hi - 1)
                c_days = np.sort(np.array([holiday_shift.get(int(dv), int(dv)) for dv in raw_days], dtype=int))

                seqs = np.arange(seq_cur, seq_cur + n_y)
                odd_pos = np.where((seqs & 1) == 1)[0]
                even_pos = np.where((seqs & 1) == 0)[0]
                alerts = np.zeros(n_y, dtype=np.int8)
                if ko_y > 0:
                    alerts[rng_o.choice(odd_pos, size=ko_y, replace=False)] = 1
                if ke_y > 0:
                    alerts[rng_o.choice(even_pos, size=ke_y, replace=False)] = 1

                for j in range(n_y):
                    di = int(c_days[j])
                    rc = leg if di < Q1_2024_END_DAY else g
                    st = "MICROBEND_ALERT" if alerts[j] else "OK"
                    ln = f"OTD-{id_nums[c_idx]:07d},{nid},{rc},{did},{day_isos[di]},{yr_i},{int(seqs[j])},{st}\n"
                    lines.append(ln)
                    if c_idx in dup_positions:
                        lines.append(ln)
                    c_idx += 1
                seq_cur += n_y

    assert c_idx == tot_canon
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.writelines(lines)


def write_distractors(target_dir):
    rng1 = np.random.default_rng(WD.SEED + 21)
    rng2 = np.random.default_rng(WD.SEED + 22)
    rng3 = np.random.default_rng(WD.SEED + 23)

    # Distractor 1: alpine_transit_power_tariffs_2024_2026.csv (4,536 rows)
    n1 = len(RINGS) * 18 * 36
    t_ids = _jittered_ids(rng1, "PWR", n1, start=310000)
    rows1 = []
    idx = 0
    for g in RINGS:
        m = RM[g]
        base_pk = 148.0 + rng1.uniform(-14.0, 22.0)
        for hut in range(1, 19):
            hut_off = rng1.normal(0.0, 6.5)
            for yr in (2024, 2025, 2026):
                yr_shift = (yr - 2024) * 5.8
                for mo in range(1, 13):
                    seas = 18.5 * np.cos(2.0 * np.pi * (mo - 1) / 12.0)
                    pk = max(72.0, base_pk + hut_off + yr_shift + seas + rng1.normal(0.0, 4.2))
                    opk = max(48.0, 0.68 * pk + rng1.normal(0.0, 2.8))
                    surg = max(6.0, 14.2 + 0.04 * pk + rng1.normal(0.0, 1.1))
                    rows1.append([
                        t_ids[idx], m["canton"], g, f"{yr}-{mo:02d}", yr,
                        f"HUT-{g[:3]}-{hut:02d}", f"{pk:.2f}", f"{opk:.2f}",
                        f"{surg:.2f}", m["utility"],
                    ])
                    idx += 1
    with open(os.path.join(target_dir, F["dist_power"]), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "tariff_record_id", "canton", "ring_code", "billing_month", "year",
            "repeater_hut_id", "peak_chf_per_mwh", "offpeak_chf_per_mwh",
            "grid_surcharge_chf_per_mwh", "utility_supplier",
        ])
        w.writerows(rows1)

    # Distractor 2: cantonal_duct_lease_index_2024_2026.csv (3,192 rows; geographically authentic Swiss duct classes)
    n2 = len(RINGS) * 38 * 12
    l_ids = _jittered_ids(rng2, "DCT", n2, start=620000)
    alpine_classes = ("ALPINE_TUNNEL_CONDUIT", "RAIL_CORRIDOR_TRENCH", "METRO_SUBDUCT")
    lowland_classes = ("RIVER_CROSSING_DUCT", "RAIL_CORRIDOR_TRENCH", "METRO_SUBDUCT")
    rows2 = []
    idx = 0
    for g in RINGS:
        m = RM[g]
        d_choices = alpine_classes if m["alpine"] else lowland_classes
        for cor in range(1, 39):
            dcls = d_choices[int(rng2.integers(0, 3))]
            base_lease = (
                640.0 if dcls == "ALPINE_TUNNEL_CONDUIT"
                else (540.0 if dcls == "RIVER_CROSSING_DUCT"
                      else (480.0 if dcls == "RAIL_CORRIDOR_TRENCH" else 390.0))
            )
            cor_off = rng2.normal(0.0, 34.0)
            for yr in (2024, 2025, 2026):
                for q in range(1, 5):
                    trend = ((yr - 2024) * 4 + (q - 1)) * 3.1
                    lease = max(210.0, base_lease + cor_off + trend + rng2.normal(0.0, 11.5))
                    row_idx = 100.0 + 0.08 * (lease - 450.0) + rng2.normal(0.0, 1.4)
                    rows2.append([
                        l_ids[idx], m["canton"], g, f"{yr}-Q{q}", yr,
                        f"COR-{m['canton']}-{cor:03d}", dcls, f"{lease:.2f}", f"{row_idx:.2f}",
                    ])
                    idx += 1
    with open(os.path.join(target_dir, F["dist_duct"]), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "lease_quote_id", "canton", "ring_code", "quarter_label", "year",
            "corridor_id", "duct_class", "lease_chf_per_km_qtr", "right_of_way_index",
        ])
        w.writerows(rows2)

    # Distractor 3: spare_optics_warehouse_freight_2024_2026.xlsx (252 rows)
    wb = Workbook()
    ws = wb.active
    ws.title = "Freight_Rates_2024_2026"
    headers = [
        "lane_code", "origin_depot", "dest_ring", "carrier_mode",
        "year", "unit_freight_chf", "priority_handling_chf", "transit_hours",
    ]
    ws.append(headers)
    depots = ("DEP-ZRH-CENTRAL", "DEP-OLT-MIDLAND")
    modes = ("SBB_CARGO_EXPRESS", "SWISS_POST_COURIER", "DEDICATED_VAN")
    lane_n = 101
    for dep in depots:
        for g in RINGS:
            for mode in modes:
                base_f = 165.0 if mode == "DEDICATED_VAN" else (88.0 if mode == "SBB_CARGO_EXPRESS" else 54.0)
                base_h = 3.2 if mode == "DEDICATED_VAN" else (7.5 if mode == "SBB_CARGO_EXPRESS" else 14.0)
                for yr in (2024, 2025, 2026):
                    for half in (1, 2):
                        fr = round(float(base_f + (yr - 2024) * 4.5 + rng3.normal(0.0, 6.2)), 2)
                        ph = round(float(max(18.0, 29.0 + 0.12 * fr + rng3.normal(0.0, 2.5))), 2)
                        th = round(float(max(1.5, base_h + rng3.normal(0.0, 0.8))), 1)
                        ws.append([f"LN-{lane_n:04d}-H{half}", dep, g, mode, yr, fr, ph, th])
                        lane_n += int(rng3.integers(1, 4))
    _style_xlsx_sheet(ws, headers, [15, 19, 12, 22, 8, 17, 21, 14])
    for r_i in range(2, ws.max_row + 1):
        ws.cell(row=r_i, column=6).number_format = "#,##0.00"
        ws.cell(row=r_i, column=7).number_format = "#,##0.00"
        ws.cell(row=r_i, column=8).number_format = "0.0"
    wb.save(os.path.join(target_dir, F["dist_freight"]))


def write_all(target_dir):
    s1_data = core.simulate_step1(WD.SEED + 1)
    s2_data = core.simulate_step2(WD.SEED + 2)
    s3_data = core.simulate_step3(WD.SEED + 3)

    write_crosswalk(target_dir)
    write_schedule_xlsx(target_dir)
    write_step1_files(target_dir, s1_data)
    write_step2_file(target_dir, s2_data)
    write_step3_files(target_dir, s3_data)
    write_distractors(target_dir)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out, exist_ok=True)
    write_all(out)
    print("pack written to", out)
