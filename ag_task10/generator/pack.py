#!/usr/bin/env python3
"""Generate 15 raw operational CSV/XLSX files + 2 CSV/XLSX Polish distractors for ag_task10 v4.

All stochastic realizations derive directly from core.simulate_world(core.SEED) so raw ledgers
reconcile 1:1 across tables while containing zero precomputed analytical columns or hints.
"""
import csv
import datetime as dt
import os
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

# Authentic Polish national public holidays (2019-2026) so operational dates reflect real Polish calendars
PL_HOLIDAYS = {
    # Fixed holidays every year: Jan 1, Jan 6, May 1, May 3, Aug 15, Nov 1, Nov 11, Dec 25, Dec 26
    *{
        dt.date(y, m, d)
        for y in range(2019, 2027)
        for (m, d) in ((1, 1), (1, 6), (5, 1), (5, 3), (8, 15), (11, 1), (11, 11), (12, 25), (12, 26))
    },
    # Easter Monday & Corpus Christi (2019-2026)
    dt.date(2019, 4, 22), dt.date(2019, 6, 20),
    dt.date(2020, 4, 13), dt.date(2020, 6, 11),
    dt.date(2021, 4, 5),  dt.date(2021, 6, 3),
    dt.date(2022, 4, 18), dt.date(2022, 6, 16),
    dt.date(2023, 4, 10), dt.date(2023, 6, 8),
    dt.date(2024, 4, 1),  dt.date(2024, 5, 30),
    dt.date(2025, 4, 21), dt.date(2025, 6, 19),
    dt.date(2026, 4, 6),  dt.date(2026, 6, 4),
}

VOIVODESHIPS = {
    "SLAS-HAUL": ("Slaskie", "Katowice", "ul. Chorzowska 108"),
    "POMO-PORT": ("Pomorskie", "Gdansk", "ul. Grunwaldzka 472"),
    "WIEL-AGRI": ("Wielkopolskie", "Poznan", "ul. Andersa 7"),
    "MALO-COLD": ("Malopolskie", "Krakow", "ul. Pawia 18"),
    "MAZO-DIST": ("Mazowieckie", "Warsaw", "ul. Prosta 51"),
    "DOLN-CONS": ("Dolnoslaskie", "Wroclaw", "ul. Powstancow Slaskich 12"),
    "LODZ-TRAN": ("Lodzkie", "Lodz", "ul. Pilsudskiego 22"),
}

VEHICLE_CLASSES = [
    ("TRACTOR_40T", "Articulated Tractor-Trailer 40t", 40.0, "EURO_6", "E_TOLL_HEAVY"),
    ("RIGID_18T", "Rigid Distribution Truck 18t", 18.0, "EURO_6", "E_TOLL_MED"),
    ("TIPPER_26T", "Construction Tipper 26t", 26.0, "EURO_6", "E_TOLL_HEAVY"),
    ("REEFER_24T", "Temperature-Controlled Reefer 24t", 24.0, "EURO_6", "E_TOLL_HEAVY"),
    ("INTERMODAL_CHASSIS", "Port Intermodal Container Chassis 36t", 36.0, "EURO_6", "E_TOLL_HEAVY"),
    ("EXPRESS_VAN_3_5T", "Commercial Express Van 3.5t", 3.5, "EURO_6D", "LIGHT_COMM"),
]

BOOK_VEH_WEIGHTS = {
    "SLAS-HAUL": [0.68, 0.14, 0.05, 0.05, 0.05, 0.03],
    "POMO-PORT": [0.22, 0.10, 0.04, 0.08, 0.52, 0.04],
    "WIEL-AGRI": [0.46, 0.30, 0.08, 0.10, 0.02, 0.04],
    "MALO-COLD": [0.16, 0.14, 0.02, 0.62, 0.02, 0.04],
    "MAZO-DIST": [0.10, 0.34, 0.04, 0.06, 0.02, 0.44],
    "DOLN-CONS": [0.18, 0.12, 0.64, 0.02, 0.02, 0.02],
    "LODZ-TRAN": [0.54, 0.24, 0.04, 0.06, 0.06, 0.06],
}


def _biz_days(year):
    d = dt.date(year, 1, 1)
    end = dt.date(year, 12, 31)
    out = []
    while d <= end:
        if d.weekday() < 5 and d not in PL_HOLIDAYS:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


BIZ_DAYS = {y: _biz_days(y) for y in range(2019, 2027)}


def _nearest_biz_day(d, max_d=dt.date(2026, 12, 31)):
    d = min(d, max_d)
    while d.weekday() >= 5 or d in PL_HOLIDAYS:
        d -= dt.timedelta(days=1)
    return d


def _code_on_date(book_code, d):
    """Apply Q1-2024 legacy regional book codes WTI-R1..WTI-R7 before 2024-04-01 cutover."""
    if dt.date(2024, 1, 1) <= d <= dt.date(2024, 3, 31):
        return core.BOOK_META[book_code]["legacy_code"]
    return book_code


def _fmt_money(x):
    if abs(x) < 0.005:
        return "0.00"
    return f"{x:.2f}"


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def _style_sheet(ws, col_widths):
    hdr_fill = PatternFill("solid", fgColor="1F3864")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111111")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c_idx, width in enumerate(col_widths, 1):
        col_letter = openpyxl.utils.get_column_letter(c_idx)
        ws.column_dimensions[col_letter].width = width
    for r_idx, row in enumerate(ws.iter_rows(), 1):
        for cell in row:
            cell.border = border
            if r_idx == 1:
                cell.fill = hdr_fill
                cell.font = hdr_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = body_font
                if isinstance(cell.value, (int, float)):
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.freeze_panes = "A2"


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 99)
    rng_cosmetic = np.random.default_rng(core.SEED + 999)

    # -------------------------------------------------------------------------
    # 1. regional_book_crosswalk.csv
    # -------------------------------------------------------------------------
    cw_rows = []
    for b in core.BOOKS:
        m = core.BOOK_META[b]
        voiv, city, addr = VOIVODESHIPS[b]
        cw_rows.append([
            m["legacy_code"], b, m["name"], voiv, city, addr, "2024-04-01",
        ])
    _write_csv(
        os.path.join(out_dir, "regional_book_crosswalk.csv"),
        ["legacy_book_code", "book_code", "book_name", "voivodeship", "claims_office_city", "office_address", "cutover_date"],
        cw_rows,
    )

    # -------------------------------------------------------------------------
    # 2. fleet_vehicle_class_specs.csv
    # -------------------------------------------------------------------------
    _write_csv(
        os.path.join(out_dir, "fleet_vehicle_class_specs.csv"),
        ["vehicle_class", "description", "gvw_tonnes", "emission_standard", "toll_category"],
        VEHICLE_CLASSES,
    )

    # -------------------------------------------------------------------------
    # 3. broker_agency_directory_2026.csv (35 realistic Polish commercial motor brokers)
    # -------------------------------------------------------------------------
    regional_brokers = {
        "SLAS-HAUL": [
            "Silesia PolBrok Brokerzy Ubezpieczeniowi Sp. z o.o.",
            "Katowice Cargo Risk Kancelaria Brokerska S.A.",
            "Gliwice Flota Brokerzy Komunikacyjni Sp. z o.o.",
            "Slaski Dom Brokerski Ubezpieczenia Transportu Sp. j.",
            "Beskid Heavy Risk Doradztwo Ubezpieczeniowe Sp. z o.o.",
        ],
        "POMO-PORT": [
            "Baltyk Marine & Fleet Brokerzy Sp. z o.o.",
            "Gdansk Port Risk Kancelaria Brokerska S.A.",
            "Gdynia Intermodal Ubezpieczenia Flotowe Sp. z o.o.",
            "Pomerania PolBrok Brokerzy Transportowi Sp. j.",
            "NordicPol Maritime & Road Brokers Sp. z o.o.",
        ],
        "WIEL-AGRI": [
            "Wielkopolska AgroFleet Brokerzy Sp. z o.o.",
            "Poznan WartaLine Kancelaria Brokerska S.A.",
            "Kujawy-Poznan Ubezpieczenia Drogowe Sp. z o.o.",
            "PolZachod Risk Partners Brokerzy Sp. j.",
            "Sarmatia Fleet Advisory Sp. z o.o.",
        ],
        "MALO-COLD": [
            "Krakow Tatra ColdRisk Brokerzy Sp. z o.o.",
            "Malopolska Kancelaria Brokerska S.A.",
            "KrakTrans Ubezpieczenia Chlodnicze Sp. z o.o.",
            "Vistula Poludnie Doradztwo Flotowe Sp. j.",
            "Nowy Sacz Cargo Brokers Sp. z o.o.",
        ],
        "MAZO-DIST": [
            "Mazovia MetroFleet Brokerzy Ubezpieczeniowi Sp. z o.o.",
            "Warsaw Centrum Kancelaria Brokerska S.A.",
            "Narew & Wisla Ubezpieczenia Flotowe Sp. z o.o.",
            "Radom-Warszawa PolBrok Sp. j.",
            "Stolica Commercial Motor Brokers S.A.",
        ],
        "DOLN-CONS": [
            "Wroclaw Odra HeavyRisk Brokerzy Sp. z o.o.",
            "Dolny Slask Kancelaria Brokerska S.A.",
            "Opole-Wroclaw Flota Budowlana Sp. z o.o.",
            "Sudety Transport Risk Partners Sp. j.",
            "Legnica Commercial Brokers Sp. z o.o.",
        ],
        "LODZ-TRAN": [
            "Lodz Central Poland Brokerzy Ubezpieczeniowi Sp. z o.o.",
            "Piotrkow-Lodz Kancelaria Brokerska S.A.",
            "Karo Transit Ubezpieczenia Flotowe Sp. z o.o.",
            "Centrum Polska Doradztwo Transportowe Sp. j.",
            "Zgierz Cargo Risk Brokers Sp. z o.o.",
        ],
    }
    knf_nums = sorted(int(x) for x in rng_cosmetic.choice(np.arange(1410, 3980), size=35, replace=False))
    brokers_by_book = {b: [] for b in core.BOOKS}
    broker_rows = []
    b_seq = 1
    for b in core.BOOKS:
        _, city, _ = VOIVODESHIPS[b]
        for j in range(5):
            bid = f"BRK-{b_seq:03d}"
            bname = regional_brokers[b][j]
            knf_lic = f"KNF-{knf_nums[b_seq - 1]}/B"
            brokers_by_book[b].append(bid)
            broker_rows.append([bid, bname, b, city, knf_lic, f"{core.BOOK_META[b]['comm_pct']*100:.1f}"])
            b_seq += 1
    _write_csv(
        os.path.join(out_dir, "broker_agency_directory_2026.csv"),
        ["broker_id", "broker_name", "primary_book_code", "city", "knf_license_no", "standard_commission_pct"],
        broker_rows,
    )

    # -------------------------------------------------------------------------
    # 4. claim_lifecycle_transactions_2019_2026.csv (~90k raw rows, Large CSV #1)
    #    Reconstructs core.py s1_cells[(b, ay, dev)] EXACTLY on cum_paid, case_res, n_ult, n_closed!
    # -------------------------------------------------------------------------
    s1_cells = world["s1_cells"]
    claim_rows = []
    qtr_paid = {}    # (b, yr, qtr) -> paid sum
    qtr_inc = {}     # (b, yr, qtr) -> paid + res delta sum
    open_eoy = {}    # (b, yr) -> open claims count at Dec 31 of yr
    closed_yr = {}   # (b, yr) -> claims closed during yr
    clm_seq = 1
    txn_seq = 1
    veh_codes = [v[0] for v in VEHICLE_CLASSES]

    for b in core.BOOKS:
        v_probs = BOOK_VEH_WEIGHTS[b]
        for ay in range(2019, 2027):
            max_dev = min(4, 2027 - ay)
            n_ult = s1_cells[(b, ay, 1)]["n_ult"]
            # Build cumulative closed counts at dev = 1..max_dev
            n_cl_cum = [s1_cells[(b, ay, d)]["n_closed"] for d in range(1, max_dev + 1)]
            # Incremental closed per dev year
            inc_cl = [n_cl_cum[0]] + [n_cl_cum[d] - n_cl_cum[d - 1] for d in range(1, max_dev)]
            # Assign each claim a closing dev (1..max_dev) or 99 if still open as of 2026-12-31
            close_dev = np.full(n_ult, 99, dtype=int)
            pos = 0
            for d_idx, cnt in enumerate(inc_cl, 1):
                close_dev[pos:pos + cnt] = d_idx
                pos += cnt
            rng.shuffle(close_dev)

            # Sample individual claim relative severities (smaller claims tend to close earlier -> matches G(c) = c^1.85!)
            # Assign weights by closing dev so closed-early claims have realistic lower average severity than late-closing claims
            base_w = rng.gamma(2.8, 1.0 / 2.8, size=n_ult)
            dev_mult = np.where(close_dev == 1, 0.52, np.where(close_dev == 2, 1.08, np.where(close_dev == 3, 1.75, 2.45)))
            clm_w = base_w * dev_mult
            v_cls = rng.choice(veh_codes, size=n_ult, p=v_probs)

            # Loss dates spread uniformly across Polish business days in accident year `ay`
            ay_days = BIZ_DAYS[ay]
            loss_idx = rng.integers(0, len(ay_days), size=n_ult)
            loss_dates = [ay_days[i] for i in loss_idx]

            # Track each claim's open reserve at each dev year-end so final closure clears reserve to 0.00 exactly
            cur_res = np.zeros(n_ult, dtype=float)
            prev_paid_tot = 0.0

            # Pre-generate claim IDs
            cids = [f"CLM-{ay}-{clm_seq + i:06d}" for i in range(n_ult)]
            clm_seq += n_ult

            for dev in range(1, max_dev + 1):
                cal_yr = ay + dev - 1
                yr_days = BIZ_DAYS[cal_yr]
                rec = s1_cells[(b, ay, dev)]
                target_inc_paid = rec["cum_paid"] - prev_paid_tot
                target_res_eoy = rec["case_res"]
                prev_paid_tot = rec["cum_paid"]

                closing_now = np.where(close_dev == dev)[0]
                open_after = np.where(close_dev > dev)[0]

                closed_yr[(b, cal_yr)] = closed_yr.get((b, cal_yr), 0) + len(closing_now)
                open_eoy[(b, cal_yr)] = open_eoy.get((b, cal_yr), 0) + len(open_after)

                # Allocate target_inc_paid across closing_now (92% share) and a subset of open_after partial payments (8% share if open_after non-empty)
                partial_idx = np.array([], dtype=int)
                if len(open_after) > 0 and len(closing_now) > 0:
                    n_part = max(1, min(len(open_after), int(round(0.14 * len(open_after)))))
                    partial_idx = rng.choice(open_after, size=n_part, replace=False)
                    pay_close_tot = target_inc_paid * 0.91
                    pay_part_tot = target_inc_paid - pay_close_tot
                elif len(closing_now) > 0:
                    pay_close_tot = target_inc_paid
                    pay_part_tot = 0.0
                else:
                    pay_close_tot = 0.0
                    pay_part_tot = target_inc_paid
                    partial_idx = open_after

                # Exact paid allocation (rounded to cents, residual absorbed on largest claim so sum matches to 0.00!)
                if len(closing_now) > 0:
                    wc = clm_w[closing_now]
                    pc = np.round(pay_close_tot * (wc / np.sum(wc)), 2)
                    pc[np.argmax(pc)] += round(pay_close_tot - float(np.sum(pc)), 2)
                    pay_close_map = dict(zip(closing_now.tolist(), pc.tolist()))
                else:
                    pay_close_map = {}

                if len(partial_idx) > 0 and pay_part_tot > 0.0:
                    wp = clm_w[partial_idx]
                    pp = np.round(pay_part_tot * (wp / np.sum(wp)), 2)
                    pp[np.argmax(pp)] += round(pay_part_tot - float(np.sum(pp)), 2)
                    pay_part_map = dict(zip(partial_idx.tolist(), pp.tolist()))
                else:
                    pay_part_map = {}

                # Exact ending reserve allocation across open_after claims (rounded to cents, exact sum == target_res_eoy!)
                if len(open_after) > 0 and target_res_eoy > 0.0:
                    wo = clm_w[open_after]
                    ro = np.round(target_res_eoy * (wo / np.sum(wo)), 2)
                    ro[np.argmax(ro)] += round(target_res_eoy - float(np.sum(ro)), 2)
                    target_res_map = dict(zip(open_after.tolist(), ro.tolist()))
                else:
                    target_res_map = {}

                # Emit transactions for dev == 1 (FNOL_OPEN for every claim in ay)
                if dev == 1:
                    for i in range(n_ult):
                        ld = loss_dates[i]
                        # FNOL opens 0-3 business days after loss_date within cal_yr
                        fnol_d = _nearest_biz_day(min(ld + dt.timedelta(days=int(rng.integers(0, 4))), dt.date(cal_yr, 12, 30)))
                        if fnol_d < ld:
                            fnol_d = ld
                        if i in target_res_map:
                            init_r = target_res_map[i]
                        else:
                            # Claim also closes in dev==1 -> open with realistic initial reserve close to its payment
                            init_r = round(max(pay_close_map.get(i, 1000.0) * float(rng.uniform(0.85, 1.15)), 500.0), 2)
                        cur_res[i] = init_r
                        q = (fnol_d.month - 1) // 3 + 1
                        qtr_inc[(b, cal_yr, q)] = qtr_inc.get((b, cal_yr, q), 0.0) + init_r
                        claim_rows.append([
                            f"TXN-{txn_seq:07d}", cids[i], _code_on_date(b, fnol_d), ay,
                            ld.isoformat(), fnol_d.isoformat(), "FNOL_OPEN",
                            "0.00", _fmt_money(init_r), v_cls[i],
                        ])
                        txn_seq += 1

                        # If closing in dev==1, emit FINAL_CLOSE after fnol_d within cal_yr
                        if i in pay_close_map:
                            max_gap = max((dt.date(cal_yr, 12, 31) - fnol_d).days, 0)
                            close_d = _nearest_biz_day(fnol_d + dt.timedelta(days=int(rng.integers(0, max_gap + 1)))) if max_gap > 0 else fnol_d
                            if close_d < fnol_d:
                                close_d = fnol_d
                            p_amt = pay_close_map[i]
                            r_rel = -cur_res[i]
                            cur_res[i] = 0.0
                            qc = (close_d.month - 1) // 3 + 1
                            qtr_paid[(b, cal_yr, qc)] = qtr_paid.get((b, cal_yr, qc), 0.0) + p_amt
                            qtr_inc[(b, cal_yr, qc)] = qtr_inc.get((b, cal_yr, qc), 0.0) + p_amt + r_rel
                            claim_rows.append([
                                f"TXN-{txn_seq:07d}", cids[i], _code_on_date(b, close_d), ay,
                                ld.isoformat(), close_d.isoformat(), "FINAL_CLOSE",
                                _fmt_money(p_amt), _fmt_money(r_rel), v_cls[i],
                            ])
                            txn_seq += 1
                        elif i in pay_part_map:
                            max_gap = max((dt.date(cal_yr, 12, 31) - fnol_d).days, 0)
                            part_d = _nearest_biz_day(fnol_d + dt.timedelta(days=int(rng.integers(0, max_gap + 1)))) if max_gap > 0 else fnol_d
                            if part_d < fnol_d:
                                part_d = fnol_d
                            p_amt = pay_part_map[i]
                            qp = (part_d.month - 1) // 3 + 1
                            qtr_paid[(b, cal_yr, qp)] = qtr_paid.get((b, cal_yr, qp), 0.0) + p_amt
                            qtr_inc[(b, cal_yr, qp)] = qtr_inc.get((b, cal_yr, qp), 0.0) + p_amt
                            claim_rows.append([
                                f"TXN-{txn_seq:07d}", cids[i], _code_on_date(b, part_d), ay,
                                ld.isoformat(), part_d.isoformat(), "PARTIAL_PAY",
                                _fmt_money(p_amt), "0.00", v_cls[i],
                            ])
                            txn_seq += 1
                else:
                    # dev >= 2: closing_now gets FINAL_CLOSE; open_after gets RESERVE_REV (and optional PARTIAL_PAY)
                    for i in closing_now:
                        cd = yr_days[int(rng.integers(0, len(yr_days)))]
                        p_amt = pay_close_map[i]
                        r_rel = -cur_res[i]
                        cur_res[i] = 0.0
                        qc = (cd.month - 1) // 3 + 1
                        qtr_paid[(b, cal_yr, qc)] = qtr_paid.get((b, cal_yr, qc), 0.0) + p_amt
                        qtr_inc[(b, cal_yr, qc)] = qtr_inc.get((b, cal_yr, qc), 0.0) + p_amt + r_rel
                        claim_rows.append([
                            f"TXN-{txn_seq:07d}", cids[i], _code_on_date(b, cd), ay,
                            loss_dates[i].isoformat(), cd.isoformat(), "FINAL_CLOSE",
                            _fmt_money(p_amt), _fmt_money(r_rel), v_cls[i],
                        ])
                        txn_seq += 1

                    for i in open_after:
                        new_r = target_res_map.get(i, 0.0)
                        r_chg = round(new_r - cur_res[i], 2)
                        p_amt = pay_part_map.get(i, 0.0)
                        if abs(r_chg) >= 0.01 or p_amt >= 0.01:
                            td = yr_days[int(rng.integers(0, len(yr_days)))]
                            cur_res[i] = round(cur_res[i] + r_chg, 2)
                            ttype = "PARTIAL_PAY" if p_amt >= 0.01 else "RESERVE_REV"
                            qt = (td.month - 1) // 3 + 1
                            qtr_paid[(b, cal_yr, qt)] = qtr_paid.get((b, cal_yr, qt), 0.0) + p_amt
                            qtr_inc[(b, cal_yr, qt)] = qtr_inc.get((b, cal_yr, qt), 0.0) + p_amt + r_chg
                            claim_rows.append([
                                f"TXN-{txn_seq:07d}", cids[i], _code_on_date(b, td), ay,
                                loss_dates[i].isoformat(), td.isoformat(), ttype,
                                _fmt_money(p_amt), _fmt_money(r_chg), v_cls[i],
                            ])
                            txn_seq += 1

    # Inject 190 exact mid-batch duplicate replay rows into claim_lifecycle_transactions_2019_2026.csv
    dup_clm_idx = rng.choice(len(claim_rows), size=190, replace=False)
    for idx in dup_clm_idx:
        claim_rows.append(list(claim_rows[int(idx)]))
    # Sort deterministically by txn_date, txn_id
    claim_rows.sort(key=lambda r: (r[5], r[0]))
    _write_csv(
        os.path.join(out_dir, "claim_lifecycle_transactions_2019_2026.csv"),
        ["txn_id", "claim_id", "book_code", "accident_year", "loss_date", "txn_date", "txn_type",
         "paid_delta_pln", "reserve_delta_pln", "vehicle_class"],
        claim_rows,
    )

    # -------------------------------------------------------------------------
    # 5. claims_office_staffing_2019_2026.csv (corroborates disposal speed shifts cleanly)
    # -------------------------------------------------------------------------
    office_fte = {
        "SLAS-HAUL": [18, 18, 19, 19, 19, 29, 31, 31],
        "POMO-PORT": [16, 16, 17, 17, 17, 18, 18, 18],
        "WIEL-AGRI": [21, 21, 22, 22, 22, 22, 23, 23],
        "MALO-COLD": [17, 18, 18, 18, 18, 19, 19, 19],
        "MAZO-DIST": [24, 24, 25, 25, 25, 14, 13, 13],
        "DOLN-CONS": [22, 22, 23, 23, 23, 24, 24, 24],
        "LODZ-TRAN": [19, 19, 19, 20, 20, 20, 20, 21],
    }
    staff_rows = []
    for b in core.BOOKS:
        for yr_idx, yr in enumerate(range(2019, 2027)):
            adj = office_fte[b][yr_idx]
            cl_cnt = closed_yr.get((b, yr), 0)
            op_cnt = open_eoy.get((b, yr), 0)
            staff_rows.append([
                b, yr, adj, cl_cnt, op_cnt, f"{cl_cnt / float(adj):.1f}",
            ])
    _write_csv(
        os.path.join(out_dir, "claims_office_staffing_2019_2026.csv"),
        ["book_code", "calendar_year", "adjuster_fte", "claims_closed_in_year", "open_claims_year_end",
         "closures_per_fte"],
        staff_rows,
    )

    # -------------------------------------------------------------------------
    # 6. policy_renewal_panel_2021_2026.csv & midterm_endorsement_ledger_2021_2026.csv (Large CSV #2)
    # -------------------------------------------------------------------------
    s2_panel = world["s2_panel"]
    ren_rows = []
    end_rows = []
    end_seq = 1
    pol_seq = 1

    for (b, yr, u_exp, dr, ren, evy_ratio) in s2_panel:
        u_int = int(round(u_exp))
        pid = f"POL-{yr}-{pol_seq:06d}"
        pol_seq += 1
        incept = dt.date(yr, 1, 1)
        expiry = dt.date(yr, 12, 31)
        term_days = (expiry - incept).days + 1  # 365 (366 in leap year 2024)
        seg = "SINGLE_UNIT" if u_int == 1 else ("SMALL_FLEET_2_4" if u_int <= 4 else "LARGE_FLEET_5_PLUS")
        bid = brokers_by_book[b][int(rng.integers(0, len(brokers_by_book[b])))]
        # Q1-2024 legacy code applies to 2024 policies (incepted 2024-01-01)
        b_code_incept = _code_on_date(b, incept)
        ren_rows.append([
            pid, b_code_incept, yr, incept.isoformat(), expiry.isoformat(),
            u_int, f"{dr * 100.0:.2f}", "RENEWED" if ren == 1 else "LAPSED", bid, seg,
        ])

        if ren == 1 and u_int > 1:
            # Target net earned vehicle-year delta = u_int * (evy_ratio - 1.0)
            target_d = float(u_int) * (evy_ratio - 1.0)
            v_probs = BOOK_VEH_WEIGHTS[b]

            # Build realistic integer mid-term ADD_VEHICLE / REMOVE_VEHICLE events whose exact pro-rata EVY
            # sum(delta * ((expiry - eff_date).days + 1) / term_days) == target_d to within 1/365!
            # Always add a small realistic churn pair (+1/-1) on ~40% of multi-unit policies so raw ledger is rich (~28k+ rows)
            evts = []
            cur_u = u_int
            rem_d = target_d

            if rng.random() < 0.45:
                # Realistic mid-year fleet turnover swap: add 1 vehicle early, remove 1 vehicle ~1-3 weeks later
                d1_rem = int(rng.integers(60, term_days - 30))
                d2_rem = max(d1_rem - int(rng.integers(5, 25)), 15)
                evts.append((d1_rem, +1))
                evts.append((d2_rem, -1))
                rem_d -= (d1_rem - d2_rem) / float(term_days)

            # Fulfill remaining rem_d with 1..N single-unit or multi-unit events while keeping fleet >= 1
            if rem_d > 0.002:
                # Net additions
                n_add = max(1, int(np.ceil(rem_d / 0.72)))
                per_rem = (rem_d * term_days) / float(n_add)
                # Spread across up to 3 dated transactions
                k_tx = min(n_add, 3)
                sizes = [n_add // k_tx] * k_tx
                for j in range(n_add % k_tx):
                    sizes[j] += 1
                rem_days_budget = rem_d * term_days
                for j, sz in enumerate(sizes):
                    if j < len(sizes) - 1:
                        r_day = int(np.clip(round(per_rem + rng.normal(0.0, 18.0)), 20, term_days - 10))
                        rem_days_budget -= sz * r_day
                    else:
                        r_day = int(np.clip(round(rem_days_budget / float(sz)), 1, term_days - 1))
                    evts.append((r_day, +sz))
            elif rem_d < -0.002:
                # Net removals (cap total removed units <= u_int - 1 so active fleet >= 1!)
                max_rem_u = max(u_int - 1, 1)
                n_rem = min(max_rem_u, max(1, int(np.ceil(abs(rem_d) / 0.72))))
                # Ensure n_rem * (term_days - 1) >= abs(rem_d) * term_days
                while n_rem < max_rem_u and n_rem * (term_days - 10) < abs(rem_d) * term_days:
                    n_rem += 1
                k_tx = min(n_rem, 3)
                sizes = [n_rem // k_tx] * k_tx
                for j in range(n_rem % k_tx):
                    sizes[j] += 1
                rem_days_budget = abs(rem_d) * term_days
                per_rem = rem_days_budget / float(n_rem)
                for j, sz in enumerate(sizes):
                    if j < len(sizes) - 1:
                        r_day = int(np.clip(round(per_rem + rng.normal(0.0, 18.0)), 20, term_days - 10))
                        rem_days_budget -= sz * r_day
                    else:
                        r_day = int(np.clip(round(rem_days_budget / float(sz)), 1, term_days - 1))
                    evts.append((r_day, -sz))

            # Convert remaining_days -> effective_date = expiry - (r_day - 1) days (exact pro-rata identity!)
            for r_day, delta in evts:
                eff_d = expiry - dt.timedelta(days=r_day - 1)
                eff_d = max(eff_d, incept)
                etype = "ADD_VEHICLE" if delta > 0 else "REMOVE_VEHICLE"
                vc = str(rng.choice(veh_codes, p=v_probs))
                end_rows.append([
                    f"END-{end_seq:07d}", pid, _code_on_date(b, eff_d), yr,
                    eff_d.isoformat(), etype, delta, vc,
                ])
                end_seq += 1

    # Inject 165 exact mid-batch duplicate replay rows into midterm_endorsement_ledger_2021_2026.csv
    dup_end_idx = rng.choice(len(end_rows), size=165, replace=False)
    for idx in dup_end_idx:
        end_rows.append(list(end_rows[int(idx)]))
    end_rows.sort(key=lambda r: (r[4], r[0]))

    _write_csv(
        os.path.join(out_dir, "policy_renewal_panel_2021_2026.csv"),
        ["policy_id", "book_code", "renewal_year", "inception_date", "expiry_date",
         "expiring_units", "offered_rate_change_pct", "renewal_outcome", "broker_id", "fleet_segment"],
        ren_rows,
    )
    _write_csv(
        os.path.join(out_dir, "midterm_endorsement_ledger_2021_2026.csv"),
        ["endorsement_id", "policy_id", "book_code", "renewal_year", "effective_date",
         "endorsement_type", "vehicle_delta", "vehicle_class"],
        end_rows,
    )

    # -------------------------------------------------------------------------
    # 7. expiring_fleet_roster_2026.csv (reconciles 1:1 to exp_units_2026 = 44,700)
    # -------------------------------------------------------------------------
    exp_rows = []
    acc_seq = 1
    pol_surnames = [
        "Kowalski", "Nowak", "Wisniewski", "Wojcik", "Kowalczyk", "Kaminski", "Lewandowski",
        "Zielinski", "Szymanski", "Wozniak", "Dabrowski", "Kozlowski", "Jankowski", "Mazur",
        "Kwiatkowski", "Krawczyk", "Kaczmarek", "Piotrowski", "Grabowski", "Pawlowski",
        "Michalski", "Krol", "Wieczorek", "Jablonski", "Wrobel", "Nowakowski", "Majewski",
        "Olszewski", "Stepien", "Malinowski", "Jaworski", "Adamczyk", "Dudek", "Gorski",
        "Sikora", "Walczak", "Rutkowski", "Baran", "Szewczyk", "Ostrowski", "Tomaszewski",
        "Pietrzak", "Marciniak", "Wroblewski", "Zalewski", "Jakubowski", "Jasinski", "Zawadzki",
        "Sadowski", "Bak", "Chmielewski", "Wlodarczyk", "Borkowski", "Czarnecki", "Sawicki",
        "Sokolowski", "Urbanski", "Kubiak", "Maciejewski", "Szczepanski", "Kucharski", "Wilk",
        "Kalinowski", "Lis", "Mazurek", "Wysocki", "Adamski", "Kazmierczak", "Wasilewski",
        "Sobczak", "Czerwinski", "Andrzejewski", "Cieslak", "Glowacki", "Zakrzewski", "Kolodziej",
    ]
    book_descriptors = {
        "SLAS-HAUL": ["Trans", "EuroFracht", "HeavyHaul", "CargoLine", "Spedycja", "TIR-Trans", "Logistyka"],
        "POMO-PORT": ["PortTrans", "Intermodal", "Kontener", "BaltykCargo", "Spedycja", "Logistyka", "MarineRoad"],
        "WIEL-AGRI": ["AgroTrans", "RolSped", "ZbozeLog", "WartaTrans", "Fracht", "Logistyka", "Cargo"],
        "MALO-COLD": ["FrigoTrans", "Chlodnia", "TermoLog", "KrakFrigo", "PharmaTrans", "ColdLine", "Spedycja"],
        "MAZO-DIST": ["MetroDist", "Kurier", "CityTrans", "ExpressLog", "Dystrybucja", "Spedycja", "Vans"],
        "DOLN-CONS": ["BudTrans", "Kruszywa", "Wywrotki", "OdraBud", "KopTrans", "HeavyBud", "Logistyka"],
        "LODZ-TRAN": ["CentrumTrans", "Czarter", "Trasa", "Logistyka", "Spedycja", "Cargo", "PolTrans"],
    }
    book_towns = {
        "SLAS-HAUL": ["Katowice", "Gliwice", "Tychy", "Zabrze", "Bielsko", "Sosnowiec", "Rybnik", "Bytom"],
        "POMO-PORT": ["Gdansk", "Gdynia", "Tczew", "Pruszcz", "Rumia", "Wejherowo", "Starogard", "Slupsk"],
        "WIEL-AGRI": ["Poznan", "Leszno", "Kalisz", "Konin", "Gniezno", "Pila", "Ostrow", "Swarzedz"],
        "MALO-COLD": ["Krakow", "Tarnow", "Nowy Sacz", "Bochnia", "Skawina", "Wieliczka", "Olkusz", "Chrzanow"],
        "MAZO-DIST": ["Warszawa", "Piaseczno", "Pruszkow", "Marki", "Radom", "Plock", "Siedlce", "Blonie"],
        "DOLN-CONS": ["Wroclaw", "Legnica", "Walbrzych", "Lubin", "Swidnica", "Olawa", "Jelenia Gora", "Glogow"],
        "LODZ-TRAN": ["Lodz", "Piotrkow", "Zgierz", "Pabianice", "Strykow", "Kutno", "Tomaszow", "Sieradz"],
    }
    legal_forms = ["Sp. z o.o.", "Sp. j.", "S.C.", "P.H.U.", "S.A."]
    legal_probs = [0.54, 0.18, 0.14, 0.10, 0.04]
    for b in core.BOOKS:
        u_arr = world["s2_exp26"][b]
        r26 = core.BOOK_META[b]["rate_2026"]
        descs = book_descriptors[b]
        towns = book_towns[b]
        for u_val in u_arr:
            u_int = int(round(u_val))
            seg = "SINGLE_UNIT" if u_int == 1 else ("SMALL_FLEET_2_4" if u_int <= 4 else "LARGE_FLEET_5_PLUS")
            bid = brokers_by_book[b][int(rng.integers(0, len(brokers_by_book[b])))]
            sn = pol_surnames[int(rng_cosmetic.integers(0, len(pol_surnames)))]
            desc = descs[int(rng_cosmetic.integers(0, len(descs)))]
            town = towns[int(rng_cosmetic.integers(0, len(towns)))]
            lf = str(rng_cosmetic.choice(legal_forms, p=legal_probs))
            style = int(rng_cosmetic.integers(0, 3))
            if u_int == 1:
                aname = f"F.H.U. {sn} {desc} {town}"
            elif style == 0:
                aname = f"{sn}-{desc} {town} {lf}"
            elif style == 1:
                aname = f"{town} {desc} {sn} {lf}"
            else:
                aname = f"{desc} {sn} & Wspolnicy {lf}"
            exp_rows.append([
                f"EXP26-{acc_seq:06d}", b, aname, u_int, seg, bid, f"{r26:.2f}",
            ])
            acc_seq += 1
    _write_csv(
        os.path.join(out_dir, "expiring_fleet_roster_2026.csv"),
        ["policy_id", "book_code", "account_name", "expiring_units", "fleet_segment", "broker_id", "annual_rate_2026_pln"],
        exp_rows,
    )

    # -------------------------------------------------------------------------
    # 8. subrogation_recovery_cases_2021_2026.csv (exact match to core.py s3_cases & exact face/EVY!)
    # -------------------------------------------------------------------------
    # Compute 2024-2026 EVY per book from s1_cells so sum(claimed_pln 2024-2026) / sum(evy 2024-2026) == s3_face_per_evy!
    evy_by_byr = {}
    for b in core.BOOKS:
        for yr in range(2019, 2027):
            evy_by_byr[(b, yr)] = s1_cells[(b, yr, 1)]["evy"]

    s3_cases = world["s3_cases"]
    # Group cases by (book, yr) so each year's claimed_pln scales cleanly to s3_face_per_evy * evy(b, yr)
    cases_by_byr = {}
    for idx, r in enumerate(s3_cases):
        cases_by_byr.setdefault((r[0], r[1]), []).append((idx, r))

    status_map = {0: "OPEN", 1: "RECOVERED", 2: "ABANDONED_INSOLVENT", 3: "TIME_BARRED_CLOSED"}
    cp_segs = ["DOMESTIC_HAULIER", "CROSS_BORDER_CARRIER", "REGIONAL_DISTRIBUTOR", "CONTRACT_TIPPER"]
    sub_rows = []
    sub_claimed_by_byr = {}
    abn_by_byr = {}
    case_seq = 1
    t0_date = dt.date(2021, 1, 1)

    for b in core.BOOKS:
        face_evy = core.BOOK_META[b]["s3_face_per_evy"]
        for yr in range(2021, 2027):
            grp = cases_by_byr[(b, yr)]
            target_face_yr = face_evy * evy_by_byr[(b, yr)]
            f_mults = np.array([r[5] for _, r in grp], dtype=float)
            claimed_arr = np.round(target_face_yr * (f_mults / np.sum(f_mults)), 2)
            claimed_arr[np.argmax(claimed_arr)] += round(target_face_yr - float(np.sum(claimed_arr)), 2)
            sub_claimed_by_byr[(b, yr)] = float(np.sum(claimed_arr))

            for k_i, (_, r) in enumerate(grp):
                _, _, open_m, dur_m, st_code, _, pay_r = r
                open_days = int(round(open_m * 30.4375))
                open_d = min(t0_date + dt.timedelta(days=open_days), dt.date(2026, 12, 30))
                if open_d.year != yr:
                    open_d = dt.date(yr, 1, 1) if open_d.year < yr else dt.date(yr, 12, 30)
                st_str = status_map[st_code]
                if st_code == 0:
                    res_d_str = ""
                    settled_str = ""
                else:
                    res_days = max(1, int(round(dur_m * 30.4375)))
                    res_d = min(open_d + dt.timedelta(days=res_days), dt.date(2026, 12, 31))
                    if res_d <= open_d:
                        res_d = min(open_d + dt.timedelta(days=1), dt.date(2026, 12, 31))
                    res_d_str = res_d.isoformat()
                    if st_code == 1:
                        settled_str = _fmt_money(round(claimed_arr[k_i] * pay_r, 2))
                    else:
                        settled_str = "0.00"
                    if st_code == 2:
                        abn_by_byr[(b, res_d.year)] = abn_by_byr.get((b, res_d.year), 0) + 1
                cp_seg = cp_segs[int(rng.integers(0, len(cp_segs)))]
                sub_rows.append([
                    f"SUB-{yr}-{case_seq:06d}", _code_on_date(b, open_d), yr,
                    open_d.isoformat(), res_d_str, st_str,
                    _fmt_money(claimed_arr[k_i]), settled_str, cp_seg,
                ])
                case_seq += 1

    sub_rows.sort(key=lambda r: (r[3], r[0]))
    _write_csv(
        os.path.join(out_dir, "subrogation_recovery_cases_2021_2026.csv"),
        ["case_id", "book_code", "open_year", "open_date", "resolution_date", "case_status",
         "claimed_pln", "settled_pln", "counterparty_segment"],
        sub_rows,
    )

    # -------------------------------------------------------------------------
    # 9. counterparty_insolvency_notices_2021_2026.csv (Polish KRZ court notices corroborating Lodz wave)
    # -------------------------------------------------------------------------
    ins_rows = []
    not_seq = 1
    courts = {
        "SLAS-HAUL": ("Sad Rejonowy Katowice-Wschod (KRZ)", "X"),
        "POMO-PORT": ("Sad Rejonowy Gdansk-Polnoc (KRZ)", "VI"),
        "WIEL-AGRI": ("Sad Rejonowy Poznan-Stare Miasto (KRZ)", "XI"),
        "MALO-COLD": ("Sad Rejonowy dla Krakowa-Srodmiescia (KRZ)", "VIII"),
        "MAZO-DIST": ("Sad Rejonowy dla m.st. Warszawy (KRZ)", "XVIII"),
        "DOLN-CONS": ("Sad Rejonowy dla Wroclawia-Fabrycznej (KRZ)", "VIII"),
        "LODZ-TRAN": ("Sad Rejonowy dla Lodzi-Srodmiescia (KRZ)", "XIV"),
    }
    for b in core.BOOKS:
        court_name, roman_div = courts[b]
        for yr in range(2021, 2027):
            n_abn = abn_by_byr.get((b, yr), 10)
            n_filings = max(3, int(round(n_abn * 0.42)))
            yr_days = BIZ_DAYS[yr]
            for _ in range(n_filings):
                fd = yr_days[int(rng.integers(0, len(yr_days)))]
                proc = "LIQUIDATION_BANKRUPTCY" if rng.random() < 0.65 else "SANATION_RESTRUCTURING"
                d_seg = cp_segs[int(rng.integers(0, len(cp_segs)))]
                krs_no = f"KRS-{int(rng_cosmetic.integers(100000, 999999)):010d}"
                docket_code = "GUp" if proc == "LIQUIDATION_BANKRUPTCY" else "GRs"
                docket_ref = f"{roman_div} {docket_code} {int(rng_cosmetic.integers(12, 890))}/{str(yr)[2:]}"
                ins_rows.append([
                    f"KRZ-{yr}-{not_seq:05d}", b, fd.isoformat(), court_name,
                    docket_ref, krs_no, proc, d_seg,
                ])
                not_seq += 1
    ins_rows.sort(key=lambda r: (r[2], r[0]))
    _write_csv(
        os.path.join(out_dir, "counterparty_insolvency_notices_2021_2026.csv"),
        ["notice_id", "region_book_code", "filing_date", "district_court",
         "court_docket_ref", "debtor_krs_no", "proceeding_type", "debtor_segment"],
        ins_rows,
    )

    # -------------------------------------------------------------------------
    # 10. historical_earned_exposure_2019_2026.csv (exact 1:1 EVY & subrogation face reconciliation!)
    # -------------------------------------------------------------------------
    exp_hist_rows = []
    for b in core.BOOKS:
        m = core.BOOK_META[b]
        for yr in range(2019, 2027):
            evy = evy_by_byr[(b, yr)]
            # Average rate gently trended up ~3%/yr into 2026
            avg_r = round(m["rate_2026"] * ((1.0 / 1.028) ** (2026 - yr)), 2)
            w_prem = round(evy * avg_r, 2)
            n_pol_est = int(round(evy / (1.45 if b == "MALO-COLD" else (8.8 if b in ("WIEL-AGRI", "DOLN-CONS") else 4.6))))
            sub_face = sub_claimed_by_byr.get((b, yr), round(evy * m["s3_face_per_evy"], 2))
            exp_hist_rows.append([
                b, yr, f"{evy:.2f}", n_pol_est, f"{avg_r:.2f}", _fmt_money(w_prem), _fmt_money(sub_face),
            ])
    _write_csv(
        os.path.join(out_dir, "historical_earned_exposure_2019_2026.csv"),
        ["book_code", "underwriting_year", "earned_vehicle_years", "active_policies",
         "avg_annual_rate_pln", "earned_premium_pln", "subrogation_claimed_pln"],
        exp_hist_rows,
    )

    # -------------------------------------------------------------------------
    # 11. tariff_and_capital_plan_2027.xlsx (7 APPROVED_2027 + 3 superseded DRAFT_2026 rows)
    # -------------------------------------------------------------------------
    wb_plan = openpyxl.Workbook()
    ws_p = wb_plan.active
    ws_p.title = "Approved_2027_Filings"
    ws_p.append([
        "filing_id", "book_code", "book_name", "filing_status", "filing_date",
        "expiring_units_2026", "avg_rate_2026_pln", "filed_rate_change_2027_pct",
        "commission_pct", "fixed_overhead_2027_pln_m", "required_economic_capital_2027_pln_m",
    ])
    for idx, b in enumerate(core.BOOKS, 1):
        m = core.BOOK_META[b]
        ws_p.append([
            f"FIL-2027-0{idx}", b, m["name"], "APPROVED_2027", "2026-12-14",
            m["exp_units_2026"], m["rate_2026"], round(m["rate_chg_2027"] * 100.0, 2),
            round(m["comm_pct"] * 100.0, 2), m["fixed_oh_m"], m["req_cap_m"],
        ])
    # 3 superseded DRAFT_2026 preliminary filings (excluded by Standard Sec 1.1)
    drafts = [
        ("FIL-2026-D1", "SLAS-HAUL", core.BOOK_META["SLAS-HAUL"]["name"], "DRAFT_2026", "2026-10-19", 6400, 5750.0, 6.0, 13.0, 11.40, 20.8),
        ("FIL-2026-D2", "WIEL-AGRI", core.BOOK_META["WIEL-AGRI"]["name"], "DRAFT_2026", "2026-10-19", 6500, 6200.0, 4.0, 12.5, 11.90, 20.5),
        ("FIL-2026-D3", "LODZ-TRAN", core.BOOK_META["LODZ-TRAN"]["name"], "DRAFT_2026", "2026-10-19", 6200, 5650.0, 8.0, 13.0, 5.10, 18.2),
    ]
    for dr_row in drafts:
        ws_p.append(list(dr_row))
    _style_sheet(ws_p, [14, 13, 42, 16, 13, 18, 17, 22, 15, 22, 26])

    ws_hist = wb_plan.create_sheet("Historical_Rate_Filings")
    ws_hist.append(["book_code", "underwriting_year", "avg_filed_rate_change_pct", "knf_filing_ref"])
    for b in core.BOOKS:
        for yr in range(2021, 2027):
            avg_chg = float(np.mean([r[3] for r in s2_panel if r[0] == b and r[1] == yr])) * 100.0
            ws_hist.append([b, yr, round(avg_chg, 2), f"WTI-TAR-{yr}-{b[:4]}"])
    _style_sheet(ws_hist, [14, 18, 24, 22])

    plan_path = os.path.join(out_dir, "tariff_and_capital_plan_2027.xlsx")
    wb_plan.save(plan_path)
    t_plan = "2026-12-16T15:18:22Z"
    postprocess.normalize_ooxml(
        plan_path, "Blanka Suchenek", "Blanka Suchenek", t_plan, t_plan,
        title="Wisla Transport Indemnity 2027 Tariff and Solvency II Capital Plan",
        excel=True, company="Wisla Transport Indemnity S.A.",
    )

    # -------------------------------------------------------------------------
    # 12. quarterly_underwriting_summary_2019_2026.xlsx (reconciles 1:1 to claim ledger!)
    # -------------------------------------------------------------------------
    wb_q = openpyxl.Workbook()
    ws_q = wb_q.active
    ws_q.title = "Quarterly_Underwriting"
    ws_q.append(["book_code", "calendar_year", "quarter", "earned_vehicle_years", "calendar_paid_claims_pln", "calendar_incurred_claims_pln"])
    for b in core.BOOKS:
        for yr in range(2019, 2027):
            evy_q = evy_by_byr[(b, yr)] / 4.0
            for q in (1, 2, 3, 4):
                ws_q.append([
                    b, yr, f"Q{q}", round(evy_q, 2),
                    round(qtr_paid.get((b, yr, q), 0.0), 2),
                    round(qtr_inc.get((b, yr, q), 0.0), 2),
                ])
    _style_sheet(ws_q, [14, 14, 10, 20, 24, 26])
    q_path = os.path.join(out_dir, "quarterly_underwriting_summary_2019_2026.xlsx")
    wb_q.save(q_path)
    t_q = "2026-12-30T14:40:12Z"
    postprocess.normalize_ooxml(
        q_path, "Leon Betka", "Leon Betka", t_q, t_q,
        title="Wisla Transport Indemnity Quarterly Underwriting Summary 2019-2026",
        excel=True, company="Wisla Transport Indemnity S.A.",
    )

    # -------------------------------------------------------------------------
    # 13. DISTRACTOR #1: warsaw_hq_utility_meters_2026.csv
    # -------------------------------------------------------------------------
    util_rows = []
    season_elec = [46200, 44100, 42800, 39600, 38400, 41200, 44800, 45300, 40100, 41900, 44600, 47100]
    season_heat = [192.4, 178.6, 142.0, 74.5, 18.2, 0.0, 0.0, 0.0, 24.8, 96.4, 152.3, 188.9]
    season_water = [268, 254, 272, 265, 278, 286, 294, 289, 274, 269, 261, 258]
    for m_i in range(1, 13):
        util_rows.append([
            f"2026-{m_i:02d}", "WARSAW-HQ-PROSTA-51", season_elec[m_i - 1],
            f"{season_heat[m_i - 1]:.1f}", season_water[m_i - 1],
            f"{season_elec[m_i - 1] * 0.92 + season_heat[m_i - 1] * 138.0 + season_water[m_i - 1] * 14.5:.2f}",
        ])
    _write_csv(
        os.path.join(out_dir, "warsaw_hq_utility_meters_2026.csv"),
        ["billing_month", "facility_code", "electricity_kwh", "district_heating_gj", "water_m3", "utility_invoice_pln"],
        util_rows,
    )

    # -------------------------------------------------------------------------
    # 14. DISTRACTOR #2: company_pool_car_mileage_2026.xlsx
    # -------------------------------------------------------------------------
    wb_car = openpyxl.Workbook()
    ws_c = wb_car.active
    ws_c.title = "Pool_Car_Logs_2026"
    ws_c.append(["vehicle_plate", "office_location", "model", "fuel_type", "annual_km_2026", "fuel_spend_pln", "lease_cost_pln"])
    pool_cars = [
        ("WA-4821K", "Warsaw HQ", "Skoda Octavia Combi", "Hybrid", 24180, 12840.50, 31200.00),
        ("WA-4822K", "Warsaw HQ", "Skoda Octavia Combi", "Hybrid", 21940, 11650.20, 31200.00),
        ("WA-5190M", "Warsaw HQ", "Toyota Corolla Touring", "Hybrid", 26420, 13410.80, 29800.00),
        ("SK-7712P", "Katowice Office", "Volkswagen Passat", "Diesel", 31250, 16920.40, 34500.00),
        ("GD-3318R", "Gdansk Office", "Toyota Corolla Touring", "Hybrid", 22890, 11880.10, 29800.00),
        ("PO-6044T", "Poznan Office", "Skoda Superb", "Hybrid", 28110, 15120.60, 36400.00),
        ("KR-2291L", "Krakow Office", "Kia Ceed SW", "Petrol", 19640, 11240.30, 26900.00),
        ("DW-8810V", "Wroclaw Office", "Skoda Octavia Combi", "Diesel", 27320, 14680.90, 31200.00),
        ("EL-1145N", "Lodz Office", "Toyota Corolla Touring", "Hybrid", 20480, 10610.00, 29800.00),
    ]
    for row in pool_cars:
        ws_c.append(list(row))
    _style_sheet(ws_c, [14, 18, 24, 12, 16, 16, 16])
    car_path = os.path.join(out_dir, "company_pool_car_mileage_2026.xlsx")
    wb_car.save(car_path)
    t_car = "2026-12-31T09:42:18Z"
    postprocess.normalize_ooxml(
        car_path, "Dorota Siudek", "Dorota Siudek", t_car, t_car,
        title="Wisla Transport Indemnity 2026 Staff Pool Car Mileage Log",
        excel=True, company="Wisla Transport Indemnity S.A.",
    )

    print(
        f"Generated pack tables in {out_dir}: "
        f"claims={len(claim_rows)} rows, endorsements={len(end_rows)} rows, "
        f"renewals={len(ren_rows)} rows, expiring={len(exp_rows)} rows, subrog={len(sub_rows)} rows."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(os.path.dirname(HERE), "target"))
