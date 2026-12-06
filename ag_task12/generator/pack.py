#!/usr/bin/env python3
"""Generate the 10-usable + 3-distractor input pack for ag_task12 (Savo-Karjala Osuusluotto, Finland).

Zero standalone 7-row bypass/audit summary files; genuine multi-hop production relational schemas:
  - D1 (delinquent_account_ledger_2021_2026.csv, >25,000 rows): chronological 2022-2026 semi-annual snapshots +
    active 2026-10-31 distressed accounts linking to both collateral pledges and employer_ytunnus.
  - D2a (collateral_lien_registry_2024_2026.csv): asset-level pledge filings on pledged_asset_id where
    borrower-level lien rank appears as 1 on co-obligor cross-collateralized loans, while an earlier-dated
    COOBLIGOR_MASTER_FACILITY senior mortgage sits on a sibling borrower_id sharing the same pledged_asset_id!
  - D2b (foreclosure_liquidation_log_2024_2026.tsv): 1,266 closed judicial collateral auctions (2024-2025)
    recording gross collateral value and net liquidation proceeds (zero lien-category column; must join D2a!).
  - D3a (prh_employer_insolvency_register_2026.csv): 420 Finnish PRH corporate Y-tunnus status filings
    (SOLVENT / KONKURSSI / SANEERAUS; zero pool_code column; must join on employer_ytunnus!).
  - D3b (payroll_garnishment_remittances_2025_2026.csv): 1,252 individual Ulosottolaitos payroll-garnishment
    remittance advices (zero insolvency_status column; must join D3a on employer_ytunnus!).
  - D5a (enforcement_remittance_ledger_2021_2026.csv, >22,000 rows): 70 monthly district-court docket cohorts
    (2021-01..2026-10), weekday posting dates, pre-2024 legacy KO-01..07 & DD-MM-YYYY dates.
  - D5b (district_court_case_intake_2021_2026.csv): 23 completed quarters (2021-Q1..2026-Q3) x 7 courts showing
    new filings, closed dockets, pending backlog, and median disposition months.
  - D6 (regional_credit_pool_master.xlsx): 3 tabs in alphabetical canonical pool order, heterogeneous DRAFT_2026.
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

TARGET_DIR = os.path.join(TASK_DIR, "target")
EET = dt.timezone(dt.timedelta(hours=2))
DISPLAY_POOLS = sorted(core.POOLS)  # Strictly alphabetical: JOEN-KARJ .. VAAS-POHJ (zero outcome ordering!)

FINNISH_PREFIXES = {
    "JOEN-KARJ": ("Karjalan", "Joensuu", "Pielis", "Outokummun", "Ilomantsin", "Lieksan"),
    "JYVA-KESK": ("Keski-Suomen", "Jyvas", "Aanekosken", "Jamsan", "Laukaan", "Keuruun"),
    "KOUV-KYMI": ("Kymen", "Kouvolan", "Kotkan", "Haminan", "Kuusankosken", "Myllykosken"),
    "KUOP-SAVO": ("Savon", "Kuopion", "Iisalmen", "Varkauden", "Siilinjarven", "Kallaveden"),
    "PORI-SATA": ("Satakunnan", "Porin", "Rauman", "Harjavallan", "Kankaanpaan", "Kokemaen"),
    "TAMP-PIRK": ("Pirkanmaan", "Tampereen", "Nokian", "Ylojarven", "Valkeakosken", "Kangasalan"),
    "VAAS-POHJ": ("Pohjanmaan", "Vaasan", "Pietarsaaren", "Mustasaaren", "Narpes", "Seinajoen"),
}

FINNISH_SUFFIXES = {
    "FORESTRY_TIMBER": ("Saha Oy", "Puunjalostus Oy", "Metsakone Oy", "Hake & Puu Oy"),
    "METAL_MACHINERY": ("Konepaja Oy", "Metallityo Oy", "Terasrakenne Oy", "Valimo Oy"),
    "REGIONAL_LOGISTICS": ("Kuljetus Oy", "Rahti Oy", "Logistiikka Oy", "Huolinta Oy"),
    "CONSTRUCTION_TRADE": ("Rakennus Oy", "Urakointi Oy", "Maansiirto Oy", "Talotekniikka Oy"),
    "FOOD_PROCESSING": ("Leipomo Oy", "Elintarvike Oy", "Meijeri & Herkku Oy", "Lihatukku Oy"),
    "RETAIL_SERVICES": ("Kauppa & Palvelu Oy", "Tukku Oy", "Kiinteistohuolto Oy", "Tekniikkapalvelu Oy"),
}

MUNICIPALITIES = {
    "JOEN-KARJ": ["Joensuu", "Lieksa", "Outokumpu", "Kontiolahti"],
    "JYVA-KESK": ["Jyvaskyla", "Aanekoski", "Jamsa", "Laukaa"],
    "KOUV-KYMI": ["Kouvola", "Kotka", "Hamina", "Iitti"],
    "KUOP-SAVO": ["Kuopio", "Iisalmi", "Varkaus", "Siilinjarvi"],
    "PORI-SATA": ["Pori", "Rauma", "Harjavalta", "Kankaanpaa"],
    "TAMP-PIRK": ["Tampere", "Nokia", "Ylojarvi", "Valkeakoski"],
    "VAAS-POHJ": ["Vaasa", "Mustasaari", "Pietarsaari", "Laihia"],
}


def _fmt_date(d: dt.date, european: bool) -> str:
    return d.strftime("%d-%m-%Y") if european else d.strftime("%Y-%m-%d")


def _weekday_on_or_before(d: dt.date, max_d: dt.date = dt.date(2026, 10, 30)) -> dt.date:
    out = min(d, max_d)
    while out.weekday() >= 5:
        out -= dt.timedelta(days=1)
    return out


def _make_ytunnus(seq: int) -> str:
    base = 1824000 + seq * 37
    chk = sum(int(ch) * w for ch, w in zip(f"{base:07d}", (7, 9, 10, 5, 8, 4, 2))) % 11
    if chk == 1:
        base += 1
        chk = sum(int(ch) * w for ch, w in zip(f"{base:07d}", (7, 9, 10, 5, 8, 4, 2))) % 11
    c_digit = 0 if chk == 0 else (11 - chk)
    return f"{base:07d}-{c_digit}"


def generate_pack():
    os.makedirs(TARGET_DIR, exist_ok=True)
    # Remove any legacy filenames from earlier drafts
    for stale in (
        "liquidated_pool_haircut_audit_2025_2026.tsv",
        "payroll_garnishment_audit_2026.csv",
        "court_remittance_closeout_audit_2026.csv",
        "employer_insolvency_docket_2025_2026.csv",
    ):
        sp = os.path.join(TARGET_DIR, stale)
        if os.path.exists(sp):
            os.remove(sp)

    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 712)

    # ------------------------------------------------------------------
    # D3a: prh_employer_insolvency_register_2026.csv (420 PRH corporate filings, ZERO pool_code column!)
    # D3b: payroll_garnishment_remittances_2025_2026.csv (1,252 individual remittances, ZERO status column!)
    # ------------------------------------------------------------------
    emp_by_pool_st = {p: {0: [], 1: [], 2: []} for p in DISPLAY_POOLS}
    d3a_rows = []
    d3b_rows = []
    yt_seq = 1
    status_names = {0: "SOLVENT", 1: "KONKURSSI", 2: "SANEERAUS"}
    sectors = list(FINNISH_SUFFIXES.keys())

    for p in DISPLAY_POOLS:
        prefs = FINNISH_PREFIXES[p]
        munis = MUNICIPALITIES[p]
        name_idx = 0
        for st_code, count in ((0, 24), (1, 18), (2, 18)):
            for _ in range(count):
                yt = _make_ytunnus(yt_seq)
                yt_seq += 1
                emp_by_pool_st[p][st_code].append(yt)
                sec = sectors[name_idx % len(sectors)]
                sufs = FINNISH_SUFFIXES[sec]
                cname = f"{prefs[name_idx % len(prefs)]} {sufs[(name_idx // len(prefs)) % len(sufs)]}"
                if name_idx >= len(prefs) * len(sufs):
                    cname = f"{cname[:-3]} {1 + (name_idx // (len(prefs) * len(sufs)))} Oy"
                muni = munis[int(rng.integers(0, len(munis)))]
                name_idx += 1
                if st_code == 0:
                    f_dt = _weekday_on_or_before(dt.date(2024, 1, 8) + dt.timedelta(days=int(rng.integers(0, 720))))
                else:
                    f_dt = _weekday_on_or_before(dt.date(2025, 1, 10) + dt.timedelta(days=int(rng.integers(0, 620))))
                d3a_rows.append([yt, cname, muni, sec, status_names[st_code], f_dt.isoformat()])

        # Individual Ulosottolaitos payroll-garnishment remittance advices (chronological per pool)
        hs = world["s2_hist"][p]
        n_h = len(hs["emp_st"])
        p_rem = []
        for i in range(n_h):
            st_c = int(hs["emp_st"][i])
            yt = emp_by_pool_st[p][st_c][int(rng.integers(0, len(emp_by_pool_st[p][st_c])))]
            g_dt = _weekday_on_or_before(dt.date(2025, 1, 10) + dt.timedelta(days=int(round(i * (650.0 / max(1, n_h))))))
            ord_eur = round(float(rng.uniform(2250.0, 9450.0)), 2)
            rem_eur = round(max(0.0, min(ord_eur, ord_eur * (1.0 - float(hs["loss_r"][i])))), 2)
            p_rem.append((g_dt, p, yt, ord_eur, rem_eur))
        p_rem.sort(key=lambda r: r[0])
        for g_dt, pc, yt, oe, re_v in p_rem:
            d3b_rows.append((g_dt, pc, yt, oe, re_v))

    # Sort PRH register alphabetically by Y-tunnus (no pool ordering!)
    d3a_rows.sort(key=lambda r: r[0])
    with open(os.path.join(TARGET_DIR, "prh_employer_insolvency_register_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["employer_ytunnus", "company_name", "municipality", "industry_sector", "insolvency_status", "status_effective_date"])
        w.writerows(d3a_rows)

    d3b_rows.sort(key=lambda r: (r[1], r[0]))
    with open(os.path.join(TARGET_DIR, "payroll_garnishment_remittances_2025_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["remittance_id", "pool_code", "employer_ytunnus", "remittance_date", "ordered_garnishment_eur", "remitted_garnishment_eur"])
        for idx_g, (g_dt, pc, yt, oe, re_v) in enumerate(d3b_rows, start=1):
            w.writerow([f"ULO-2526-{idx_g:05d}", pc, yt, g_dt.isoformat(), f"{oe:.2f}", f"{re_v:.2f}"])

    # ------------------------------------------------------------------
    # D1 (delinquent_account_ledger_2021_2026.csv, >25,000 rows),
    # D2a (collateral_lien_registry_2024_2026.csv: active + historical encumbrances by pledged_asset_id),
    # D2b (foreclosure_liquidation_log_2024_2026.tsv: 1,266 closed judicial auctions, ZERO lien category column!)
    # ------------------------------------------------------------------
    d1_rows = []
    d2a_rows = []
    d2b_rows = []
    acct_seq = 1
    lien_seq = 1
    liq_seq = 1
    snap_dates = [
        dt.date(2022, 6, 30), dt.date(2022, 12, 31),
        dt.date(2023, 6, 30), dt.date(2023, 12, 31),
        dt.date(2024, 6, 30), dt.date(2024, 12, 31),
        dt.date(2025, 6, 30), dt.date(2025, 12, 31),
        dt.date(2026, 6, 30), dt.date(2026, 10, 31),
    ]

    for p in DISPLAY_POOLS:
        pp = core.POOL_PARAMS[p]
        pl1 = world["s1_pool"][p]
        pl2 = world["s2_pool"][p]
        n_a = len(pl1["cat"])

        for i in range(n_a):
            acc_id = f"ACC-{p[:3]}-{acct_seq:05d}"
            bor_id = f"BOR-{p[:3]}-{acct_seq:05d}"
            fac_id = f"FAC-{p[:3]}-{acct_seq:05d}"
            asset_id = f"AST-{p[:3]}-{acct_seq:05d}"
            ead_k = float(pl1["ead_eur_k"][i])
            cat_i = int(pl1["cat"][i])
            emp_i = int(pl2["emp_st"][i])
            yt = emp_by_pool_st[p][emp_i][int(rng.integers(0, len(emp_by_pool_st[p][emp_i])))]
            acct_seq += 1

            # 10 chronological semi-annual snapshots per active distressed account (~25,040 rows)
            cur_dpd = int(rng.integers(32, 96))
            for s_idx, s_dt in enumerate(snap_dates):
                is_final = (s_idx == len(snap_dates) - 1)
                use_leg = s_dt < dt.date(2024, 1, 1)
                p_code = pp["legacy_code"] if use_leg else p
                dt_str = _fmt_date(s_dt, use_leg)
                if is_final:
                    bal_k = ead_k
                    st_lbl = "ACTIVE_DISTRESSED"
                    dpd = max(120, cur_dpd + int(rng.integers(15, 45)))
                else:
                    scale_h = 1.0 + 0.025 * (len(snap_dates) - 1 - s_idx) + float(rng.normal(0.0, 0.015))
                    bal_k = round(max(2.0, ead_k * scale_h), 2)
                    st_lbl = "HISTORY_SNAPSHOT"
                    dpd = cur_dpd
                    cur_dpd = min(360, cur_dpd + int(rng.integers(10, 38)))
                d1_rows.append([
                    f"LDG-{len(d1_rows) + 1:06d}", acc_id, bor_id, fac_id, p_code,
                    dt_str, st_lbl, "EMPLOYED_AT_ORIG", yt, dpd, f"{bal_k:.2f}",
                ])

            # D2a Active collateral pledge & cross-collateralized co-obligor encumbrance filings!
            # NOTE: On cat_i == 2 (co-obligor senior lien), Savo-Karjala's own borrower-level lien_rank is recorded as 1
            # ("sole mortgage against THIS borrower"), while an earlier-registered COOBLIGOR_MASTER_FACILITY holds
            # a prior-ranking senior mortgage (borrower_lien_rank=1, earlier registration_date) on the SAME pledged_asset_id!
            val_k = round(ead_k * float(rng.uniform(0.96, 1.38)), 2)
            reg_dt = _weekday_on_or_before(dt.date(2021, 5, 3) + dt.timedelta(days=int(rng.integers(0, 1400))))
            use_leg_c = reg_dt < dt.date(2024, 1, 1)
            p_c = pp["legacy_code"] if use_leg_c else p
            if cat_i == 0:
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "ACTIVE_PLEDGE", p_c, acc_id, bor_id, fac_id, asset_id,
                    1, "SAVO_KARJALA", _fmt_date(reg_dt, use_leg_c), f"{val_k:.2f}",
                ])
                lien_seq += 1
            elif cat_i == 1:
                # Same-borrower senior mortgage ahead of Savo-Karjala
                prior_dt = _weekday_on_or_before(reg_dt - dt.timedelta(days=int(rng.integers(140, 290))))
                use_leg_p = prior_dt < dt.date(2024, 1, 1)
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "ACTIVE_PLEDGE", p_c, acc_id, bor_id, fac_id, asset_id,
                    2, "SAVO_KARJALA", _fmt_date(reg_dt, use_leg_c), f"{val_k:.2f}",
                ])
                lien_seq += 1
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "ACTIVE_PLEDGE", pp["legacy_code"] if use_leg_p else p,
                    f"EXT-{acc_id}", bor_id, fac_id, asset_id,
                    1, "EXTERNAL_SENIOR_MORTGAGE", _fmt_date(prior_dt, use_leg_p), f"{val_k:.2f}",
                ])
                lien_seq += 1
            else:
                # Cross-collateralized co-obligor senior mortgage on a DIFFERENT borrower_id sharing pledged_asset_id!
                coob_bor = f"COOB-{p[:3]}-{acct_seq:05d}"
                prior_dt = _weekday_on_or_before(reg_dt - dt.timedelta(days=int(rng.integers(95, 260))))
                use_leg_p = prior_dt < dt.date(2024, 1, 1)
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "ACTIVE_PLEDGE", p_c, acc_id, bor_id, fac_id, asset_id,
                    1, "SAVO_KARJALA", _fmt_date(reg_dt, use_leg_c), f"{val_k:.2f}",
                ])
                lien_seq += 1
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "ACTIVE_PLEDGE", pp["legacy_code"] if use_leg_p else p,
                    f"COB-{acc_id}", coob_bor, fac_id, asset_id,
                    1, "COOBLIGOR_MASTER_FACILITY", _fmt_date(prior_dt, use_leg_p), f"{val_k:.2f}",
                ])
                lien_seq += 1

        # Historical 2024-2025 liquidated loan lien filings (D2a) + auction realizations (D2b)
        lq = world["s1_liq"][p]
        n_l = len(lq["cat"])
        for j in range(n_l):
            l_acc = f"LIQ-{p[:3]}-{j+1:04d}"
            l_bor = f"LBOR-{p[:3]}-{j+1:04d}"
            l_fac = f"LFAC-{p[:3]}-{j+1:04d}"
            l_ast = f"LAST-{p[:3]}-{j+1:04d}"
            close_dt = _weekday_on_or_before(dt.date(2024, 1, 18) + dt.timedelta(days=int(round(j * (700.0 / max(1, n_l))))), dt.date(2025, 12, 30))
            reg_dt_l = _weekday_on_or_before(close_dt - dt.timedelta(days=int(rng.integers(360, 820))))
            use_leg_rl = reg_dt_l < dt.date(2024, 1, 1)
            gross_k = round(float(rng.uniform(48.0, 215.0)), 2)
            net_rec_k = round(max(0.50, min(gross_k, gross_k * (1.0 - float(lq["hc"][j])))), 2)
            c_j = int(lq["cat"][j])
            p_rl = pp["legacy_code"] if use_leg_rl else p

            # Register the historical pledge(s) in D2a using the EXACT same multi-hop structure!
            if c_j == 0:
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "CLOSED_LIQUIDATED", p_rl, l_acc, l_bor, l_fac, l_ast,
                    1, "SAVO_KARJALA", _fmt_date(reg_dt_l, use_leg_rl), f"{gross_k:.2f}",
                ])
                lien_seq += 1
            elif c_j == 1:
                pr_l = _weekday_on_or_before(reg_dt_l - dt.timedelta(days=int(rng.integers(120, 240))))
                ul_pr = pr_l < dt.date(2024, 1, 1)
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "CLOSED_LIQUIDATED", p_rl, l_acc, l_bor, l_fac, l_ast,
                    2, "SAVO_KARJALA", _fmt_date(reg_dt_l, use_leg_rl), f"{gross_k:.2f}",
                ])
                lien_seq += 1
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "CLOSED_LIQUIDATED", pp["legacy_code"] if ul_pr else p,
                    f"EXT-{l_acc}", l_bor, l_fac, l_ast,
                    1, "EXTERNAL_SENIOR_MORTGAGE", _fmt_date(pr_l, ul_pr), f"{gross_k:.2f}",
                ])
                lien_seq += 1
            else:
                coob_b = f"LCOOB-{p[:3]}-{j+1:04d}"
                pr_l = _weekday_on_or_before(reg_dt_l - dt.timedelta(days=int(rng.integers(90, 220))))
                ul_pr = pr_l < dt.date(2024, 1, 1)
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "CLOSED_LIQUIDATED", p_rl, l_acc, l_bor, l_fac, l_ast,
                    1, "SAVO_KARJALA", _fmt_date(reg_dt_l, use_leg_rl), f"{gross_k:.2f}",
                ])
                lien_seq += 1
                d2a_rows.append([
                    f"CLN-{lien_seq:05d}", "CLOSED_LIQUIDATED", pp["legacy_code"] if ul_pr else p,
                    f"COB-{l_acc}", coob_b, l_fac, l_ast,
                    1, "COOBLIGOR_MASTER_FACILITY", _fmt_date(pr_l, ul_pr), f"{gross_k:.2f}",
                ])
                lien_seq += 1

            # Record closed auction proceeds in D2b (ZERO lien-category column -> must join D2a on pledged_asset_id!)
            d2b_rows.append([
                f"AUC-{liq_seq:05d}", p, l_acc, l_ast, close_dt.isoformat(),
                f"{gross_k:.2f}", f"{net_rec_k:.2f}",
            ])
            liq_seq += 1

    with open(os.path.join(TARGET_DIR, "delinquent_account_ledger_2021_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "ledger_row_id", "account_id", "borrower_id", "facility_group_id", "pool_code",
            "snapshot_date", "account_status", "origination_employment", "employer_ytunnus",
            "days_past_due", "ead_eur_k",
        ])
        w.writerows(d1_rows)

    with open(os.path.join(TARGET_DIR, "collateral_lien_registry_2024_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "lien_row_id", "record_status", "pool_code", "account_id", "borrower_id",
            "facility_group_id", "pledged_asset_id", "borrower_lien_rank", "lien_holder",
            "registration_date", "appraised_collateral_eur_k",
        ])
        w.writerows(d2a_rows)

    with open(os.path.join(TARGET_DIR, "foreclosure_liquidation_log_2024_2026.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow([
            "liquidation_id", "pool_code", "account_id", "pledged_asset_id",
            "auction_close_date", "gross_collateral_eur_k", "net_liquidation_proceeds_eur_k",
        ])
        w.writerows(d2b_rows)

    # ------------------------------------------------------------------
    # D5a: enforcement_remittance_ledger_2021_2026.csv (>22,000 rows -> CSV #2!)
    # D5b: district_court_case_intake_2021_2026.csv (23 completed quarters 2021-Q1..2026-Q3 x 7 courts = 161 rows)
    # ------------------------------------------------------------------
    d5a_rows = []
    d5b_rows = []
    d5_seq = 1
    for p in DISPLAY_POOLS:
        pp = core.POOL_PARAMS[p]
        v_arr = world["s3_court"][p]["vel_obs"]
        for m_i in range(70):
            yr = 2021 + (m_i // 12)
            mo = (m_i % 12) + 1
            use_leg = yr < 2024
            c_code = pp["legacy_court"] if use_leg else pp["court_code"]
            n_cases = int(rng.integers(43, 51))
            bals = np.round(rng.uniform(18.0, 85.0, size=n_cases), 2)
            tot_bal = float(np.sum(bals))
            target_rem = round(tot_bal * float(v_arr[m_i]), 2)
            jit = rng.uniform(0.70, 1.35, size=n_cases)
            raw_rem = bals * float(v_arr[m_i]) * jit
            raw_rem = raw_rem * (target_rem / max(1e-6, float(np.sum(raw_rem))))
            rem_r = np.round(raw_rem, 2)
            diff_r = round(target_rem - float(np.sum(rem_r)), 2)
            idx_mx = int(np.argmax(bals))
            rem_r[idx_mx] = round(max(0.01, float(rem_r[idx_mx]) + diff_r), 2)

            # Generate sorted weekday posting dates within (yr, mo)
            p_dates = sorted(_weekday_on_or_before(dt.date(yr, mo, int(rng.integers(2, 28)))) for _ in range(n_cases))
            for k_c in range(n_cases):
                d5a_rows.append([
                    f"ENF-{d5_seq:06d}",
                    c_code,
                    _fmt_date(p_dates[k_c], use_leg),
                    f"DKT-{yr}{mo:02d}-{k_c+1:03d}",
                    f"{bals[k_c]:.2f}",
                    f"{rem_r[k_c]:.2f}",
                ])
                d5_seq += 1

        # Quarterly district-court caseload & pending backlog register (2021-Q1 through 2026-Q3)
        backlog = int(rng.integers(320, 460))
        for q_idx in range(23):
            yr_q = 2021 + (q_idx // 4)
            q_num = (q_idx % 4) + 1
            m_start = q_idx * 3
            v_q = float(np.mean(v_arr[m_start:min(70, m_start + 3)]))
            new_filings = int(round(rng.uniform(165, 225) * (1.28 if p == "TAMP-PIRK" else 1.0)))
            # Faster velocity clears more dockets; slower post-reform velocity builds backlog naturally
            clear_ratio = float(np.clip(0.62 + 8.5 * v_q + rng.normal(0.0, 0.03), 0.64, 1.04))
            closed = max(80, int(round(new_filings * clear_ratio)))
            backlog = max(180, backlog + new_filings - closed)
            med_disp_mo = round(float(np.clip(0.42 / max(0.007, v_q) + rng.normal(0.0, 0.6), 5.5, 48.0)), 1)
            c_q = pp["legacy_court"] if yr_q < 2024 else pp["court_code"]
            d5b_rows.append([
                f"{yr_q}-Q{q_num}", c_q, new_filings, closed, backlog, f"{med_disp_mo:.1f}",
            ])

    with open(os.path.join(TARGET_DIR, "enforcement_remittance_ledger_2021_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "remittance_row_id", "court_district_code", "posting_date",
            "docket_case_ref", "open_docket_ead_eur_k", "monthly_remitted_eur_k",
        ])
        w.writerows(d5a_rows)

    with open(os.path.join(TARGET_DIR, "district_court_case_intake_2021_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "calendar_quarter", "court_district_code", "new_enforcement_filings",
            "closed_dockets", "pending_backlog_end_q", "median_disposition_months",
        ])
        w.writerows(d5b_rows)

    # ------------------------------------------------------------------
    # D6: regional_credit_pool_master.xlsx (3 tabs, ALPHABETICAL pool order, heterogeneous DRAFT_2026, scrubbed)
    # ------------------------------------------------------------------
    wb = Workbook()
    hf = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hfill = PatternFill("solid", fgColor="1A3C5E")
    bf = Font(name="Calibri", size=10)

    ws1 = wb.active
    ws1.title = "Credit_Pool_Register"
    hdr1 = [
        "pool_code", "pool_name", "court_district_code", "region", "register_status",
        "effective_year", "pool_ead_eur_m", "gross_book_recovery_pct",
        "garnishment_base_share_pct", "court_enforcement_share_pct",
    ]
    ws1.append(hdr1)
    for ci in range(1, len(hdr1) + 1):
        ws1.cell(1, ci).font = hf
        ws1.cell(1, ci).fill = hfill
        ws1.cell(1, ci).alignment = Alignment(horizontal="center")

    for p in DISPLAY_POOLS:
        pp = core.POOL_PARAMS[p]
        ws1.append([
            p, pp["pool_name"], pp["court_code"], pp["region"], "ACTIVE", 2027,
            pp["pool_ead_eur_m"], pp["gross_book_pct"], pp["garn_base_pct"], pp["court_share_pct"],
        ])
    draft_deltas = [
        ("JOEN-KARJ", (2.4, 3.0, -4.5, 1.5)),
        ("JYVA-KESK", (1.9, -2.0, 1.5, -2.5)),
        ("KUOP-SAVO", (-3.1, 4.5, -2.0, -3.5)),
        ("TAMP-PIRK", (-4.8, 1.5, 2.0, -5.0)),
    ]
    for p, (dead, dg, dgarn, dcrt) in draft_deltas:
        pp = core.POOL_PARAMS[p]
        ws1.append([
            p, pp["pool_name"], pp["court_code"], pp["region"], "DRAFT_2026", 2026,
            round(pp["pool_ead_eur_m"] + dead, 1), round(pp["gross_book_pct"] + dg, 1),
            round(pp["garn_base_pct"] + dgarn, 1), round(pp["court_share_pct"] + dcrt, 1),
        ])

    ws2 = wb.create_sheet("Pool_Court_Crosswalk")
    hdr2 = ["legacy_pool_code", "canonical_pool_code", "legacy_court_code", "canonical_court_code", "cutover_date"]
    ws2.append(hdr2)
    for ci in range(1, len(hdr2) + 1):
        ws2.cell(1, ci).font = hf
        ws2.cell(1, ci).fill = hfill
    for p in DISPLAY_POOLS:
        pp = core.POOL_PARAMS[p]
        ws2.append([pp["legacy_code"], p, pp["legacy_court"], pp["court_code"], "2024-01-01"])

    ws3 = wb.create_sheet("District_Court_Directory")
    hdr3 = ["court_district_code", "court_name", "pool_code", "region", "monthly_discount_rate"]
    ws3.append(hdr3)
    for ci in range(1, len(hdr3) + 1):
        ws3.cell(1, ci).font = hf
        ws3.cell(1, ci).fill = hfill
    court_names = {
        "JOEN-KARJ": "Pohjois-Karjalan Karajaoikeus",
        "JYVA-KESK": "Keski-Suomen Karajaoikeus",
        "KOUV-KYMI": "Kymenlaakson Karajaoikeus",
        "KUOP-SAVO": "Pohjois-Savon Karajaoikeus",
        "PORI-SATA": "Satakunnan Karajaoikeus",
        "TAMP-PIRK": "Pirkanmaan Karajaoikeus",
        "VAAS-POHJ": "Pohjanmaan Karajaoikeus",
    }
    for p in DISPLAY_POOLS:
        pp = core.POOL_PARAMS[p]
        ws3.append([pp["court_code"], court_names[p], p, pp["region"], core.MONTHLY_DISCOUNT_R])

    for ws in (ws1, ws2, ws3):
        for r_i in range(2, ws.max_row + 1):
            for c_i in range(1, ws.max_column + 1):
                ws.cell(r_i, c_i).font = bf
        for col in ws.columns:
            mx = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(34, mx + 4)

    reg_path = os.path.join(TARGET_DIR, "regional_credit_pool_master.xlsx")
    wb.save(reg_path)
    postprocess.normalize_ooxml(
        reg_path, "Sanna Virtanen", "Sanna Virtanen",
        "2026-10-20T09:15:00Z", "2026-10-29T13:10:00Z",
        title="Savo-Karjala Osuusluotto Regional Credit Pool Master 2027",
        excel=True, company="Savo-Karjala Osuusluotto",
    )

    # ------------------------------------------------------------------
    # 3 Authentic Finnish Cooperative Bank Unlabelled Distractors (weekday dates, correlated costs, <= 2026-10-24)
    # ------------------------------------------------------------------
    branches = ["Joensuu_Keskus", "Jyvaskyla_Kauppakatu", "Kuopio_Tori", "Tampere_Hameenkatu", "Vaasa_Hovioikeus"]
    atm_raw = []
    for _ in range(95):
        dt_a = _weekday_on_or_before(dt.date(2026, 1, 7) + dt.timedelta(days=int(rng.integers(0, 290))), dt.date(2026, 10, 23))
        br = branches[int(rng.integers(0, len(branches)))]
        cash = int(rng.integers(90, 440)) * 500
        fee = round(165.0 + 0.0018 * cash + float(rng.normal(0.0, 18.0)), 2)
        atm_raw.append((dt_a, br, cash, max(145.0, fee)))
    atm_raw.sort(key=lambda r: (r[0], r[1]))
    with open(os.path.join(TARGET_DIR, "branch_atm_cash_servicing_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["service_id", "branch_name", "service_date", "cash_replenished_eur", "courier_fee_eur", "status"])
        for idx_a, (dt_a, br, cash, fee) in enumerate(atm_raw, start=1):
            w.writerow([f"ATM-2026-{idx_a:04d}", br, dt_a.isoformat(), cash, f"{fee:.2f}", "COMPLETED"])

    asm_rows = []
    for ai, br in enumerate(branches, start=1):
        for mtg, base_m in (("Spring_Assembly", dt.date(2026, 4, 14)), ("Autumn_Member_Forum", dt.date(2026, 9, 15))):
            dt_m = _weekday_on_or_before(base_m + dt.timedelta(days=ai * 2))
            att = int(rng.integers(72, 235))
            cost = round(950.0 + att * float(rng.uniform(16.5, 22.5)), 2)
            asm_rows.append([f"MEM-2026-{ai:02d}-{mtg[:3].upper()}", br, mtg, dt_m.isoformat(), att, f"{cost:.2f}"])
    with open(os.path.join(TARGET_DIR, "member_shareholder_meetings_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["meeting_id", "branch_chapter", "event_name", "meeting_date", "members_present", "venue_cost_eur"])
        w.writerows(asm_rows)

    vendors = [
        ("NordicCore_Office", 28.5), ("FinSign_DocSuite", 19.0),
        ("SuomiMail_Cloud", 14.5), ("KantaBackup_Vault", 22.0),
    ]
    it_payload = {
        "fiscal_year": 2026,
        "extract_as_of": "2026-10-18",
        "cost_center": "headquarters_corporate_it",
        "renewals": [],
    }
    for vn, rate_seat in vendors:
        base_seats = int(rng.integers(155, 420))
        for q in (1, 2, 3):
            seats = base_seats + int(rng.integers(-6, 12))
            it_payload["renewals"].append({
                "quarter": f"2026-Q{q}",
                "vendor": vn,
                "active_seats": seats,
                "quarterly_license_eur": round(seats * rate_seat * float(rng.uniform(0.98, 1.03)), 2),
            })
    with open(os.path.join(TARGET_DIR, "headquarters_it_licenses_2026.json"), "w", encoding="utf-8") as f:
        json.dump(it_payload, f, indent=2)

    print(
        f"Generated ag_task12 pack: D1={len(d1_rows)}, D2a={len(d2a_rows)}, D2b={len(d2b_rows)}, "
        f"D3a={len(d3a_rows)}, D3b={len(d3b_rows)}, D5a={len(d5a_rows)}, D5b={len(d5b_rows)}, "
        f"D6=3 tabs + 3 distractors."
    )


if __name__ == "__main__":
    generate_pack()
