#!/usr/bin/env python3
"""Shared domain fixtures, timestamps, Scottish entity rosters, and exact core.py bridge for task22 v8."""

import datetime as dt
import os
import sys
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

SEED = core.SEED
ORG = "Caledonian Grid Transmission Ltd"
AS_OF = "2027-05-10"
VOLL_GBP_PER_MWH = 17000
VOLL_M_PER_MWH = core.VOLL_M_PER_MWH
CALLOFF_FEE_M = core.CALLOFF_FEE_M

PERIODS = list(core.PERIODS)
PERIOD_W0 = list(core.PERIOD_W0)
HIST_FYS = list(core.HIST_FYS)
TARGET_FY = core.TARGET_FY
REGION_BANDS = list(core.S2_BANDS)
RELAY_CLASSES = ["G59_LEGACY", "G99_FAST", "G99_RIDE_THROUGH"]

# Registered personas from fingerprint card (zero unplanned names anywhere in the pack)
PEOPLE = [
    "Trevor Carter",
    "Rhys Brown",
    "Kevin Fraser",
    "Jill Kelly",
    "Carolyn Edwards",
]

FILES = {
    "brief": "caledonian_winter28_adequacy_brief.pdf",
    "corridor_reg": "hv_corridor_register.csv",
    "scada": "hv_bus_scada_weekly_fy24_fy27.csv",
    "corridor_out": "corridor_outages_fy24_fy27.csv",
    "corridor_plan": "winter28_corridor_transfer_outlook.csv",
    "noncorr_out": "noncorridor_outages_weekly_fy24_fy27.csv",
    "op_cal": "operating_calendar_fy24_fy28.csv",
    "met_daily": "scotland_met_daily_1997_2027.csv",
    "bsp_reg": "bsp_register.csv",
    "bsp_pilot": "bsp_soft_transfer_pilot_2024_2025.csv",
    "bsp_live": "bsp_live_winter_faults_fy24_fy27.csv",
    "cogen_reg": "dno_embedded_cogen_register.csv",
    "cogen_log": "dno_embedded_cogen_fault_log_fy24_fy27.csv",
    "bsp_plan": "winter28_bsp_operating_outlook.csv",
    "oil_inv": "substation_ester_oil_inventory.xlsx",
    "heli_log": "helicopter_line_patrol_log_fy26_fy27.csv",
}

DISTRACTORS = [
    FILES["oil_inv"],
    FILES["heli_log"],
]

GOLDEN_FILES = {
    "csv": "caledonian_winter28_conformed_eue.csv",
    "xlsx": "caledonian_winter28_reliability_pack.xlsx",
}


def _utc(y, m, d, H, M, S=0):
    return dt.datetime(y, m, d, H, M, S, tzinfo=dt.timezone.utc)


def iso_z(t):
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Distinct realistic per-file stamps strictly on or before as-of 2027-05-10 (non-uniform spacing, zero collisions)
TARGET_STAMPS = {
    FILES["bsp_pilot"]:     (_utc(2025, 5, 14, 10, 17, 22), _utc(2025, 5, 19, 14, 42, 11)),
    FILES["op_cal"]:        (_utc(2027, 3, 18, 9, 11, 45),  _utc(2027, 3, 18, 15, 29, 3)),
    FILES["corridor_reg"]:  (_utc(2027, 4, 8, 8, 34, 19),   _utc(2027, 4, 12, 11, 5, 48)),
    FILES["bsp_reg"]:       (_utc(2027, 4, 9, 13, 21, 7),   _utc(2027, 4, 14, 16, 48, 33)),
    FILES["cogen_reg"]:     (_utc(2027, 4, 15, 9, 52, 41),  _utc(2027, 4, 16, 14, 13, 29)),
    FILES["met_daily"]:     (_utc(2027, 4, 19, 7, 45, 12),  _utc(2027, 4, 19, 12, 37, 54)),
    FILES["noncorr_out"]:   (_utc(2027, 4, 21, 11, 8, 39),  _utc(2027, 4, 22, 16, 22, 17)),
    FILES["corridor_out"]:  (_utc(2027, 4, 23, 10, 19, 5),  _utc(2027, 4, 24, 9, 44, 51)),
    FILES["scada"]:         (_utc(2027, 4, 26, 6, 53, 28),  _utc(2027, 4, 26, 17, 11, 40)),
    FILES["bsp_live"]:      (_utc(2027, 4, 27, 14, 26, 14), _utc(2027, 4, 28, 10, 58, 9)),
    FILES["cogen_log"]:     (_utc(2027, 4, 28, 15, 41, 37), _utc(2027, 4, 29, 11, 16, 23)),
    FILES["heli_log"]:      (_utc(2027, 4, 30, 8, 12, 49),  _utc(2027, 4, 30, 16, 35, 18)),
    FILES["oil_inv"]:       (_utc(2027, 5, 3, 9, 28, 0),    _utc(2027, 5, 4, 15, 47, 0)),
    FILES["corridor_plan"]: (_utc(2027, 5, 5, 11, 4, 31),   _utc(2027, 5, 6, 13, 52, 14)),
    FILES["bsp_plan"]:      (_utc(2027, 5, 6, 14, 39, 44),  _utc(2027, 5, 7, 10, 18, 27)),
    FILES["brief"]:         (_utc(2027, 5, 10, 9, 14, 22),  _utc(2027, 5, 10, 14, 38, 16)),
}

# Distinct realistic golden deliverable stamps strictly after as-of 2027-05-10
GOLDEN_STAMPS = {
    GOLDEN_FILES["csv"]:  (_utc(2027, 5, 11, 14, 23, 18), _utc(2027, 5, 11, 16, 48, 35)),
    GOLDEN_FILES["xlsx"]: (_utc(2027, 5, 11, 15, 12, 0),  _utc(2027, 5, 12, 10, 41, 0)),
}

# Scottish geographic hubs by region_band (for authentic corridor, BSP, and site naming in varied shapes)
SCOT_TOWNS = {
    "Highland_West": [
        "Beauly", "Fort Augustus", "Invergarry", "Oban", "Dalmally", "Lochaber", "Tain",
        "Dingwall", "Ullapool", "Lairg", "Thurso", "Wick", "Brora", "Dornoch", "Skye Broadford",
        "Mallaig", "Taynuilt", "Inveraray", "Tarbert", "Campbeltown", "Ardrishaig", "Kinlochleven",
    ],
    "Clyde_Forth": [
        "Strathaven", "Wishaw", "Coatbridge", "Paisley", "Neilston", "Kilmarnock", "Irvine",
        "Hunterston", "Cumbernauld", "Falkirk", "Grangemouth", "Stirling", "Alloa", "Dunfermline",
        "Bathgate", "Livingston", "Portobello", "Cockenzie", "Dalkeith", "Penicuik", "Linlithgow", "Airdrie",
    ],
    "Grampian_North": [
        "Kintore", "Peterhead", "Persley", "Fetteresso", "Stonehaven", "Elgin", "Keith",
        "Huntly", "Turriff", "Fraserburgh", "Banff", "Buckie", "Inverurie", "Ellon",
        "Banchory", "Alford", "Montrose", "Brechin", "Forfar", "Arbroath", "Tealing", "Alyth",
    ],
    "Borders_South": [
        "Eccles", "Galashiels", "Hawick", "Peebles", "Kelso", "Selkirk", "Moffat",
        "Dumfries", "Annan", "Lockerbie", "Thornhill", "Newton Stewart", "Stranraer", "Girvan",
        "Ayr", "Cumnock", "New Cumnock", "Sanquhar", "Dunbar", "Haddington", "Duns", "Coldstream",
    ],
}

BSP_NAMES = [
    ("Beauly 132kV Grid", "Highland_West"),
    ("Strathaven North BSP", "Clyde_Forth"),
    ("Kintore Bulk Supply", "Grampian_North"),
    ("Portobello East 132", "Clyde_Forth"),
    ("Eccles Border Grid Point", "Borders_South"),
    ("Hunterston West BSP", "Clyde_Forth"),
    ("Peterhead South Grid", "Grampian_North"),
    ("Dundee Tealing BSP", "Grampian_North"),
    ("Inveraray West 132kV", "Highland_West"),
    ("Dumfries South Bulk Supply", "Borders_South"),
    ("Grangemouth Industrial Grid", "Clyde_Forth"),
    ("Elgin Moray BSP", "Grampian_North"),
    ("Neilston South 132", "Clyde_Forth"),
    ("Fort Augustus Grid Point", "Highland_West"),
    ("Galashiels Tweed BSP", "Borders_South"),
    ("Kilmarnock Central Grid", "Clyde_Forth"),
    ("Fetteresso Kincardine BSP", "Grampian_North"),
    ("Oban Argyll 132kV", "Highland_West"),
    ("Dunfermline Fife Bulk Supply", "Clyde_Forth"),
    ("Ayr Coastal Grid", "Borders_South"),
    ("Tain Ross BSP", "Highland_West"),
    ("Stirling Forth 132", "Clyde_Forth"),
    ("Keith Banffshire Grid Point", "Grampian_North"),
    ("Thurso Caithness BSP", "Highland_West"),
    ("Wishaw Lanark Bulk Supply", "Clyde_Forth"),
    ("Hawick Teviot Grid", "Borders_South"),
    ("Montrose Angus 132kV", "Grampian_North"),
    ("Stranraer Galloway BSP", "Borders_South"),
]

# Invented industrial CHP / biomass host prefixes and business suffixes (zero real-company collisions)
COGEN_PREFIXES = [
    "Braemore", "Lochside", "Strathcairn", "Glenfarg", "Cairnbank", "Tulloch", "Kilmory",
    "Drumglass", "Craigellachie", "Rannoch", "Balgownie", "Auchencairn", "Benmore", "Firthview",
    "Tayside", "Solway", "Galloway", "Pentland", "Ochils", "Cromarty", "Morayfield", "Kintyre",
    "Trossachs", "Lomond", "Ettrick", "Yarrow", "Deeside", "Speymouth",
]

COGEN_SECTORS = [
    ("Distilling", ["Maltings CHP", "Distillery Energy Centre", "Grain Spirit Steam Plant"]),
    ("Timber_Biomass", ["Sawmill Biomass Plant", "Timber Kiln CHP", "Woodfibre CoGen"]),
    ("Paper_Packaging", ["Board Mill CHP", "Packaging Steam Unit", "Fibre Mill Energy"]),
    ("Food_Coldstore", ["Cold Store Gas CHP", "Foodworks Heat & Power", "Dairy Process CHP"]),
    ("District_Heat", ["Civic Heat Network", "Campus Energy Centre", "Harbour District CHP"]),
    ("Chemicals_Materials", ["Process Steam CoGen", "Works Utilities CHP", "Quarry Dryer Unit"]),
]


def fy_label(fy_start_year):
    return f"FY{fy_start_year}/{str(fy_start_year + 1)[-2:]}"


def build_corridor_metadata(w1, seed=SEED):
    """Build realistic non-alphabetical Scottish HV corridor names and regional tags."""
    rng = np.random.default_rng([seed, 101])
    n_c = w1["n_c"]
    # Realistic Scottish spatial mix (non-uniform counts, never round-robin)
    reg_probs = [0.31, 0.29, 0.23, 0.17]
    regions = rng.choice(REGION_BANDS, size=n_c, p=reg_probs)
    names = []
    used = set()
    ref_d = dt.date(2027, 4, 4)
    comm_dates = [ref_d - dt.timedelta(days=int(round(a * 365.25))) for a in w1["age_yr"]]

    for i in range(n_c):
        reg = regions[i]
        towns = SCOT_TOWNS[reg]
        v = int(w1["volt_kv"][i])
        shape = int(rng.integers(0, 4))
        for attempt in range(40):
            a, b = rng.choice(towns, size=2, replace=False)
            ckt = int(rng.integers(1, 5))
            if shape == 0:
                nm = f"{a} to {b} {v}kV Circuit {ckt}"
            elif shape == 1:
                nm = f"{a}/{b} Overhead Line {ckt}"
            elif shape == 2:
                nm = f"{a} North to {b} Grid Link {ckt}"
            else:
                nm = f"{a} {v}kV Feeder {b} {ckt}"
            if nm not in used:
                used.add(nm)
                names.append(nm)
                break
        else:
            nm = f"{towns[0]} to {towns[1]} Circuit {i + 1}"
            used.add(nm)
            names.append(nm)

    return {
        "circuit_ids": [f"CGT_C{i + 1:03d}" for i in range(n_c)],
        "corridor_names": names,
        "region_bands": list(regions),
        "commissioned_dates": comm_dates,
    }


def reconstruct_scada_arrays(w1, seed=SEED):
    """Reproduce core.py's exact 420x80 weekly sending-bus SCADA arrays without altering core.py."""
    rng = np.random.default_rng([seed, 1])
    n_c = core.S1_N_CORR
    _len = rng.uniform(16.0, 94.0, size=n_c)
    _age = rng.uniform(4.0, 40.0, size=n_c)
    _volt = rng.choice([132, 275, 400], size=n_c, p=[0.30, 0.45, 0.25])
    r132 = rng.uniform(80.0, 145.0, n_c)
    r275 = rng.uniform(220.0, 360.0, n_c)
    r400 = rng.uniform(480.0, 740.0, n_c)
    rating_mw = np.where(_volt == 132, r132, np.where(_volt == 275, r275, r400))

    sign_c = np.concatenate([np.ones(n_c // 2), -np.ones(n_c // 2)])
    rng.shuffle(sign_c)
    mag_c = rng.uniform(0.32, 0.74, size=n_c)
    r_true = sign_c * mag_c

    base_mid = rating_mw * rng.uniform(0.55, 0.85, size=n_c)
    bus_load_base = np.maximum(base_mid + 0.5 * r_true * rating_mw, 0.15 * rating_mw)
    bus_gen_base = np.maximum(bus_load_base - r_true * rating_mw, 0.05 * rating_mw)

    scada_load = bus_load_base[:, None] + rng.normal(0.0, 0.022 * rating_mw[:, None], size=(n_c, 80))
    scada_gen = bus_gen_base[:, None] + rng.normal(0.0, 0.022 * rating_mw[:, None], size=(n_c, 80))
    r_check = np.mean((scada_load - scada_gen) / rating_mw[:, None], axis=1)
    assert np.array_equal(r_check, w1["r_scada"]), "SCADA reconstruction drifted from core.py!"
    return scada_load, scada_gen


def build_met_30yr(w2, seed=SEED):
    """Build 30-year daily calendar-dated Met Office series (1997-04-04..2027-04-04, 10,958 days x 4 zones = 43,832 rows).
    Guarantees:
      1. Exact 4-zone unweighted mean on FY2023/24-FY2026/27 matches w2['frost_obs'] and w2['gust_obs'].
      2. Exact 30-year empirical (month, day) mean across 1997-2027 matches core._s2_normal_met(d).
      3. Natural regional dispersion across Highland_West, Clyde_Forth, Grampian_North, Borders_South.
    """
    d_start = dt.date(1997, 4, 4)
    d_end = dt.date(2027, 4, 4)
    n_days = (d_end - d_start).days + 1
    assert n_days == 10958, f"Expected 10,958 days (43,832 zone-days), got {n_days}"
    dates = [d_start + dt.timedelta(days=i) for i in range(n_days)]
    arch_start = w2["hist_weeks"][0]["dates"][0]  # 2023-04-03

    rng = np.random.default_rng([seed, 22, 2])
    fn = np.array([core._s2_normal_met(d)[0] for d in dates])
    gn = np.array([core._s2_normal_met(d)[1] for d in dates])
    ef = np.zeros(n_days)
    eg = np.zeros(n_days)
    for i in range(1, n_days):
        ef[i] = 0.65 * ef[i - 1] + rng.normal(0.0, 1.75)
        eg[i] = 0.55 * eg[i - 1] + rng.normal(0.0, 4.80)
    f_sys = np.clip(fn + ef, 0.0, 18.0)
    g_sys = np.clip(gn + eg, 8.0, 65.0)

    is_arch = np.array([d >= arch_start for d in dates])
    for d, idx_w2 in w2["d_idx"].items():
        if d <= d_end:
            pos = (d - d_start).days
            f_sys[pos] = w2["frost_obs"][idx_w2]
            g_sys[pos] = w2["gust_obs"][idx_w2]

    md_idx = defaultdict(list)
    for i, d in enumerate(dates):
        md_idx[(d.month, d.day)].append(i)

    for md, idxs in md_idx.items():
        idxs_a = np.array(idxs)
        pre = idxs_a[~is_arch[idxs_a]]
        d_ref = dates[idxs_a[0]]
        tgt_f, tgt_g = core._s2_normal_met(d_ref)
        for _ in range(8):
            diff_f = (tgt_f - float(np.mean(f_sys[idxs_a]))) * len(idxs_a) / len(pre)
            f_sys[pre] = np.clip(f_sys[pre] + diff_f, 0.0, 18.0)
            diff_g = (tgt_g - float(np.mean(g_sys[idxs_a]))) * len(idxs_a) / len(pre)
            g_sys[pre] = np.clip(g_sys[pre] + diff_g, 8.0, 65.0)

    z_f_off = np.array([+0.55, -0.15, +0.25, -0.65])
    z_g_off = np.array([+3.8, -1.2, +1.6, -4.2])
    zf = np.zeros((n_days, 4))
    zg = np.zeros((n_days, 4))
    for z in range(4):
        zf[:, z] = f_sys + z_f_off[z] * np.minimum(1.0, f_sys / 2.0) + rng.normal(0.0, 0.25, size=n_days) * np.minimum(1.0, f_sys / 1.5)
        zg[:, z] = g_sys + z_g_off[z] + rng.normal(0.0, 1.1, size=n_days)
    zf = np.clip(zf, 0.0, 22.0)
    zg = np.clip(zg, 5.0, 75.0)
    for _ in range(4):
        zf = np.clip(zf + (f_sys - zf.mean(axis=1))[:, None], 0.0, 22.0)
        zg = np.clip(zg + (g_sys - zg.mean(axis=1))[:, None], 5.0, 75.0)

    return dates, np.round(zf, 2), np.round(zg, 2)


def build_cogen_metadata(w3, seed=SEED):
    """Build realistic Scottish industrial CHP / biomass site names and sectors for 196 co-generators."""
    rng = np.random.default_rng([seed, 303])
    n_g = len(w3["g_bsp"])
    ids = [f"DNO_CG{i + 1:03d}" for i in range(n_g)]
    sectors = []
    site_names = []
    used = set()
    for i in range(n_g):
        bi = int(w3["g_bsp"][i])
        bsp_nm, reg = BSP_NAMES[bi]
        towns = SCOT_TOWNS[reg]
        sec_idx = int(rng.integers(0, len(COGEN_SECTORS)))
        sec_name, templates = COGEN_SECTORS[sec_idx]
        sectors.append(sec_name)
        for attempt in range(50):
            pref = COGEN_PREFIXES[int(rng.integers(0, len(COGEN_PREFIXES)))]
            town = towns[int(rng.integers(0, len(towns)))]
            tmpl = templates[int(rng.integers(0, len(templates)))]
            shape = int(rng.integers(0, 3))
            if shape == 0:
                nm = f"{pref} {tmpl} ({town})"
            elif shape == 1:
                nm = f"{town} {tmpl}"
            else:
                nm = f"{pref} {town} {tmpl.split()[0]} Unit {int(rng.integers(1, 5))}"
            if nm not in used:
                used.add(nm)
                site_names.append(nm)
                break
        else:
            nm = f"{COGEN_PREFIXES[bi]} Unit {i + 1}"
            used.add(nm)
            site_names.append(nm)
    return {
        "cogen_ids": ids,
        "site_names": site_names,
        "sectors": sectors,
    }


def build_worlds(seed=SEED):
    w1 = core.s1_world(seed=seed)
    w2 = core.s2_world(seed=seed)
    w3 = core.s3_world(seed=seed)
    scada_load, scada_gen = reconstruct_scada_arrays(w1, seed=seed)
    corr_meta = build_corridor_metadata(w1, seed=seed)
    met_dates, met_frost, met_gust = build_met_30yr(w2, seed=seed)
    cogen_meta = build_cogen_metadata(w3, seed=seed)
    return {
        "w1": w1,
        "w2": w2,
        "w3": w3,
        "scada_load": scada_load,
        "scada_gen": scada_gen,
        "corr_meta": corr_meta,
        "met_dates": met_dates,
        "met_frost": met_frost,
        "met_gust": met_gust,
        "cogen_meta": cogen_meta,
    }
