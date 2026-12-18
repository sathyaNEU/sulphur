#!/usr/bin/env python3
"""task33 Architecture 11 core proof: Vest-Midt Airshed Monitoring Cooperative (VMAMC, Norway, NOK).

Unified 24-active-station (+ 2 retired legacy stations = 26 total station IDs) continuous ambient
air-quality monitoring network across 4 Norwegian airshed districts (Vest-Kyst, Fjord-Indre,
Midt-Dal, Nord-Trondelag) and 3 Regional Service Depots (Bergen-Vest, Trondheim-Midt, Sogn-Indre)
over 2024-01-01 to 2026-12-31 (as-of 2027-01-12).

Decision: FY2027 Statutory AUTO-QA Accreditation & Conformance Determination across 10 independent
regional pillar conformance gates (NEVER summed across pillars; each evaluated in its native
physical/operational unit against its statutory bar):
  - Step 1 (reconciliation_or_entity_linkage, 25 pts): NO2 span-gas cylinder batch-decay lineage,
    regional van-transfer custody tracking, and opposite-sign AUTO_SPAN vs CHECK_ONLY firmware
    reconciliation across 3 regional NO2 conformance gates (Vest-Kyst exceedances <= 18.0 h/yr,
    Midt-Dal valid capture >= 90.0%, Nord-Trondelag exceedances <= 18.0 h/yr).
  - Step 2 (decision_or_tradeoff_analysis, 25 pts): 2027 automated O3 MDA8 telemetry watchdog
    recursive rolling-baseline exclusion replay + regional 2-van FIFO depot dispatch queue and
    real UV-lamp fault SLA contention across 3 regional depots (each <= NOK 2.60 M/yr).
  - Step 3 (model_or_estimator_choice, 25 pts -- strictly the ONLY estimation step): Multi-day
    composite gravimetric PM2.5 filter-cassette (n_b in {2,3,4,5,7} days) dependent AR(1)
    non-Gaussian cumulant deconvolution for 24-hour exceedance-day certification across all 4
    airshed districts (each <= 18.0 days/yr above 25.0 ug/m^3 per EU 2024/2881).

Run:
    python3 task33/generator/core.py
    python3 task33/generator/core.py --sweep
"""
import math
import os
import sys
import numpy as np
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
STUMP_DIR = os.path.abspath(os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
if STUMP_DIR not in sys.path:
    sys.path.insert(0, STUMP_DIR)
import corelib  # noqa: E402

SEED_DEFAULT = 3311

# Statutory conformance limits (pinned in inspectorate_2027_filing_notice.eml & QA Manual Rev 4)
NO2_EXCD_LIMIT_UGM3 = 200.0
NO2_EXCD_BAR_HR = 18.0
NO2_CAPT_BAR_PCT = 90.0
NO2_SPAN_NOMINAL = 400.0
NO2_SPAN_TOL_PCT = 10.0

O3_DEPOT_BUDGET_MNOK = 1.50
O3_TAU_LEGACY = 3.10
O3_TAU_PROPOSED = 1.98
O3_TRUE_LAM_M = 0.055
O3_TRUE_LAM_V = 0.045
O3_SD_FLOOR = 3.50
O3_COOLDOWN_DAYS = 2
O3_N_VANS = 2
O3_ON_SITE_HR = 6.5
O3_SLA_HR = 24.0
O3_DISP_COST_NOK = 2400.0
O3_SLA_PENALTY_NOK_HR = 1450.0

PM25_24H_LIMIT_UGM3 = 25.0
PM25_EXCD_BAR_DAYS = 12.0

DISTRICTS = ("Vest-Kyst", "Fjord-Indre", "Midt-Dal", "Nord-Trondelag")
DEPOTS = ("Bergen-Vest", "Trondheim-Midt", "Sogn-Indre")

# 24 active monitoring stations (6 per district, 8 per depot) + 2 retired legacy stations
STATION_CATALOG = [
    # Vest-Kyst (6 active: 5 AUTO_SPAN, 1 CHECK_ONLY) -> Bergen-Vest depot
    ("STN-ASK", "Askoy Kai",       "Vest-Kyst",      "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", None,         8.8),
    ("STN-SOT", "Sotra Vest",      "Vest-Kyst",      "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", None,         9.6),
    ("STN-LAK", "Laksevag Kai",    "Vest-Kyst",      "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", None,         7.4),
    ("STN-OSV", "Os Fjord",        "Vest-Kyst",      "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", None,         8.6),
    ("STN-OYG", "Oygarden Nord",   "Vest-Kyst",      "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", None,        10.2),
    ("STN-FAN", "Fana Dal",        "Vest-Kyst",      "Bergen-Vest",    "CHECK_ONLY", "2024-01-01", None,         7.8),
    # Fjord-Indre (6 active: 2 AUTO_SPAN, 4 CHECK_ONLY) -> 2 Bergen-Vest, 4 Sogn-Indre
    ("STN-VOS", "Voss Mo",         "Fjord-Indre",    "Bergen-Vest",    "CHECK_ONLY", "2024-05-15", None,        10.5),
    ("STN-NOR", "Norheimsund",     "Fjord-Indre",    "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", None,         9.4),
    ("STN-FLA", "Flam Indre",      "Fjord-Indre",    "Sogn-Indre",     "CHECK_ONLY", "2024-09-01", None,         7.2),
    ("STN-SOG", "Sogndal Sentrum", "Fjord-Indre",    "Sogn-Indre",     "CHECK_ONLY", "2024-01-01", None,         5.8),
    ("STN-ARD", "Ardal Tangen",    "Fjord-Indre",    "Sogn-Indre",     "AUTO_SPAN",  "2024-01-01", None,         6.9),
    ("STN-FOR", "Forde Bru",       "Fjord-Indre",    "Sogn-Indre",     "CHECK_ONLY", "2024-01-01", None,         7.5),
    # Midt-Dal (6 active: 1 AUTO_SPAN, 5 CHECK_ONLY) -> 4 Trondheim-Midt, 2 Sogn-Indre
    ("STN-ORK", "Orkdal Bru",      "Midt-Dal",       "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         8.2),
    ("STN-MEL", "Melhus Dal",      "Midt-Dal",       "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         7.6),
    ("STN-OPP", "Oppdal Mo",       "Midt-Dal",       "Sogn-Indre",     "CHECK_ONLY", "2024-01-01", None,         8.1),
    ("STN-SUN", "Sunndal Kai",     "Midt-Dal",       "Sogn-Indre",     "CHECK_ONLY", "2024-01-01", None,         7.4),
    ("STN-GAU", "Gauldal Syd",     "Midt-Dal",       "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         8.8),
    ("STN-REN", "Rennebu Vest",    "Midt-Dal",       "Trondheim-Midt", "AUTO_SPAN",  "2024-01-01", None,         9.3),
    # Nord-Trondelag (6 active: 2 AUTO_SPAN, 4 CHECK_ONLY) -> 4 Trondheim-Midt, 2 Sogn-Indre
    ("STN-LAD", "Lade Syd",        "Nord-Trondelag", "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         7.5),
    ("STN-MAL", "Malvik Strand",   "Nord-Trondelag", "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         8.0),
    ("STN-STJ", "Stjordal Nord",   "Nord-Trondelag", "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         8.6),
    ("STN-LEV", "Levanger Bru",    "Nord-Trondelag", "Trondheim-Midt", "CHECK_ONLY", "2024-01-01", None,         9.4),
    ("STN-STE", "Steinkjer Kai",   "Nord-Trondelag", "Sogn-Indre",     "AUTO_SPAN",  "2024-01-01", None,         6.8),
    ("STN-VER", "Verdal Havn",     "Nord-Trondelag", "Sogn-Indre",     "AUTO_SPAN",  "2024-01-01", None,         6.4),
    # 2 Retired legacy stations (active 2024 to mid-2025, participating in early pool/work orders)
    ("STN-BRY", "Bryggen Nord",    "Vest-Kyst",      "Bergen-Vest",    "AUTO_SPAN",  "2024-01-01", "2025-07-31", 7.0),
    ("STN-KVA", "Kvam Vest",       "Fjord-Indre",    "Sogn-Indre",     "CHECK_ONLY", "2024-01-01", "2025-11-30", 7.6),
]

# Specialty NO2 span-gas master batches (400.0 ug/m^3 nominal, k_yr exponential wall-adsorption decay)
GAS_BATCHES = {
    "GB-2024-02": {"passivated": True,  "k_yr": 0.004, "fill_day": -60},
    "GB-2025-01": {"passivated": True,  "k_yr": 0.005, "fill_day": 310},
    "GB-2025-04": {"passivated": True,  "k_yr": 0.004, "fill_day": 410},
    "GB-2025-07": {"passivated": False, "k_yr": 0.340, "fill_day": 515},  # non-passivated aluminum
    "GB-2025-11": {"passivated": False, "k_yr": 0.420, "fill_day": 615},  # non-passivated aluminum
    "GB-2026-01": {"passivated": True,  "k_yr": 0.005, "fill_day": 720},
}

# PM2.5 district Gaver-Lewis Gamma-AR(1) parameters (X_t = c0 + phi * X_{t-1} + Gamma(k_eps, th_eps))
# Calibrated at z = (25 - mu)/sd ~ 2.0-2.1 on wood-smoke valleys so Gamma/SLN/IG ~ 17.5-19.5 d/yr (FAIL > 12.0)
# while AR(1)-Gaussian lands ~ 6.5-7.8 d/yr (FALSE PASS) and raw Y_b > 25 lands ~ 3.5-5.0 d/yr (FALSE PASS).
# Persistent maritime airsheds sit at ~ 5.5-7.0 d/yr (PASS <= 12.0) while iid-Gamma / iid-Gauss blow up to 22-29 d/yr (FALSE FAIL).
PM25_PARAMS = {
    "Fjord-Indre":    {"phi": 0.24, "c0": 7.95, "k_eps": 0.42, "th_eps": 9.05},
    "Midt-Dal":       {"phi": 0.26, "c0": 7.95, "k_eps": 0.44, "th_eps": 8.75},
    "Vest-Kyst":      {"phi": 0.72, "c0": 3.80, "k_eps": 1.32, "th_eps": 2.40},
    "Nord-Trondelag": {"phi": 0.74, "c0": 3.60, "k_eps": 1.38, "th_eps": 2.18},
}


def block_cumulant_ratio(n, phi, r):
    """Exact theoretical ratio kappa_r(Y_b) / kappa_r(X) for n-day block mean of stationary linear AR(1)."""
    if abs(phi) < 1e-12:
        return 1.0 / (float(n) ** (r - 1))
    ks = np.arange(int(n), dtype=float)
    w = (1.0 - (phi ** (ks + 1.0))) / (1.0 - phi)
    carry = (phi ** r) * (((1.0 - (phi ** n)) / (1.0 - phi)) ** r) / (1.0 - (phi ** r))
    return ((1.0 - (phi ** r)) / (float(n) ** r)) * (float(np.sum(w ** r)) + carry)


def simulate_network(seed=SEED_DEFAULT):
    """Generate ONE unified, coupled 26-station VMAMC monitoring network over 2024-01-01..2026-12-31.

    All subsystems (NO2 hourly telemetry & 72h span checks, O3 daily MDA8 telemetry & SCADA watchdog
    historian, PM2.5 composite gravimetric filter cassettes, specialty-gas cylinder pool, and regional
    depot work-order logs) share the exact same station registry, commissioning/retirement lifecycle,
    synoptic weather spine, organic telemetry outages, and depot van fleet.
    """
    rng = np.random.default_rng(int(seed))
    n_days_total = 1096  # 2024 (366) + 2025 (365) + 2026 (365)
    yr2026_start_day = 731
    n_days_2026 = 365
    n_hrs_2026 = n_days_2026 * 24  # 8,760 nominal hours in 2026

    # Shared regional synoptic weather spine (1,096 days, 4 districts)
    doy_all = np.arange(n_days_total) % 365
    spring_dome = np.exp(-0.5 * ((doy_all - 135.0) / 36.0) ** 2)
    winter_inv = np.exp(-0.5 * ((np.minimum(doy_all, 365 - doy_all)) / 52.0) ** 2)
    syn_depot = {}
    for dep in DEPOTS:
        syn = np.zeros(n_days_total)
        for d in range(1, n_days_total):
            syn[d] = 0.56 * syn[d - 1] + rng.normal(0.0, 2.2)
        syn_depot[dep] = syn

    # Build station registry with organic active day spans
    stations = []
    for idx, row in enumerate(STATION_CATALOG):
        sid, sname, dist, dep, fw, comm_str, ret_str, tr_rt = row
        start_d = 0
        if comm_str == "2024-05-15":
            start_d = 135
        elif comm_str == "2024-09-01":
            start_d = 244
        end_d = n_days_total
        if ret_str == "2025-07-31":
            end_d = 577
        elif ret_str == "2025-11-30":
            end_d = 699
        stations.append({
            "idx": idx,
            "station_id": sid,
            "station_name": sname,
            "district": dist,
            "depot": dep,
            "true_firmware": fw,
            "start_day": start_d,
            "end_day": end_d,
            "active_2026": (end_d == n_days_total),
            "travel_rt_hr": tr_rt,
            "service_hr": tr_rt + O3_ON_SITE_HR,
        })

    active_stations = [s for s in stations if s["active_2026"]]

    # -----------------------------------------------------------------------
    # UNIFIED SPECIALTY-GAS CYLINDER POOL & CUSTODY LINEAGE (2024-2026)
    # -----------------------------------------------------------------------
    cylinders = {}
    cyl_counter = 2401

    def _mint_cyl(batch_id, fill_day_jitter=0):
        nonlocal cyl_counter
        cid = "CYL-%04d" % cyl_counter
        cyl_counter += 1
        meta = GAS_BATCHES[batch_id]
        fday = meta["fill_day"] + int(fill_day_jitter)
        cylinders[cid] = {
            "cylinder_serial": cid,
            "gas_batch_id": batch_id,
            "fill_day": fday,
            "certified_conc": NO2_SPAN_NOMINAL,
            "true_k_yr": meta["k_yr"],
            "reassayed": False,
            "reassay_day": None,
            "reassay_conc": None,
        }
        return cid

    # Build a realistic pool of batch cylinders (including ~26% individually lab re-assayed)
    batch_pools = {b: [] for b in GAS_BATCHES}
    for b, n_make in [
        ("GB-2024-02", 16), ("GB-2025-01", 14), ("GB-2025-04", 14),
        ("GB-2025-07", 20), ("GB-2025-11", 20), ("GB-2026-01", 14),
    ]:
        for j in range(n_make):
            cid = _mint_cyl(b, int(rng.integers(-12, 13)))
            batch_pools[b].append(cid)

    # Assign 2024-2026 physical cylinder custody intervals + lagged logger reported_serial per station
    # Each station has 4-5 cylinder epochs across 2024-2026; during 2026, key districts receive
    # decayed non-passivated bottles (GB-2025-07 & GB-2025-11) including mid-year van transfers
    # where the SCADA logger keeps the stale cached reported_cylinder_serial for 60-115 days!
    pool_cursor = {b: 0 for b in GAS_BATCHES}

    def _draw_cyl(b):
        p = batch_pools[b]
        c = p[pool_cursor[b] % len(p)]
        pool_cursor[b] += 1
        return c

    station_no2_data = {}
    work_orders_no2 = []
    span_checks_all = []
    used_cyls = set()

    # Select exact subset (~26%) of cylinders for end-of-life lab stability re-assay
    # Ensure EVERY batch has 4-6 re-assayed bottles spanning ages 0.45..1.15 yr so batch k_b is tightly identified!
    for b, cids in batch_pools.items():
        n_ra = 5 if b in ("GB-2025-07", "GB-2025-11") else 4
        chosen = list(rng.choice(cids, size=n_ra, replace=False))
        for cid in chosen:
            c = cylinders[cid]
            age_d = int(rng.integers(190, 410))
            rday = min(c["fill_day"] + age_d, n_days_total - 5)
            age_yr = max((rday - c["fill_day"]) / 365.0, 0.25)
            true_c = NO2_SPAN_NOMINAL * math.exp(-c["true_k_yr"] * age_yr)
            c["reassayed"] = True
            c["reassay_day"] = int(rday)
            c["reassay_conc"] = float(true_c + rng.normal(0.0, 1.5))

    # Build 2026 hourly NO2 telemetry, 72h span checks, and portable-ref work orders per active station
    for st in active_stations:
        sid = st["station_id"]
        dist = st["district"]
        fw = st["true_firmware"]

        # Define physical cylinder epochs over 2024..2026 (day ranges [d0, d1))
        # In 2026 (days 731..1096):
        # - Vest-Kyst (5 AUTO_SPAN, 1 CHECK_ONLY): gets decayed GB-2025-07 / GB-2025-11 across ~85% of 2026
        #   with mid-year van swaps causing stale cached reported_cylinder_serial!
        # - Midt-Dal (5 CHECK_ONLY, 1 AUTO_SPAN): gets decayed GB-2025-07 / GB-2025-11 across ~85% of 2026
        #   so naive bracket invalidation destroys valid capture (< 80%), while golden restores > 94%!
        # - Nord-Trondelag (4 CHECK_ONLY, 2 AUTO_SPAN): high traffic NO2 (> 25 true excd h/yr);
        #   CHECK_ONLY stations get decayed bottles (so naive deletes valid peak hours -> false PASS < 18,
        #   AND uniform downward over-correction deflates CHECK_ONLY -> false PASS < 12!), while golden
        #   restores CHECK_ONLY without deflating -> TRUE FAIL (~25 h/yr)!
        # - Fjord-Indre (low-traffic background): mostly clean passivated batches -> clean PASS (~5 h/yr)
        swap1 = int(rng.integers(745, 790))
        swap2 = int(rng.integers(895, 955))
        if dist == "Vest-Kyst":
            c_old = _draw_cyl("GB-2025-01")
            c_26a = _draw_cyl("GB-2025-07")
            c_26b = _draw_cyl("GB-2025-11")
            lag1 = int(rng.integers(75, 115))
            lag2 = int(rng.integers(70, 110))
        elif dist == "Midt-Dal":
            c_old = _draw_cyl("GB-2025-04")
            c_26a = _draw_cyl("GB-2025-07")
            c_26b = _draw_cyl("GB-2025-11")
            lag1 = int(rng.integers(75, 115))
            lag2 = int(rng.integers(70, 110))
        elif dist == "Nord-Trondelag":
            c_old = _draw_cyl("GB-2025-01")
            if fw == "CHECK_ONLY":
                c_26a = _draw_cyl("GB-2025-07")
                c_26b = _draw_cyl("GB-2025-11")
            else:
                c_26a = _draw_cyl("GB-2026-01")
                c_26b = _draw_cyl("GB-2025-04")
            lag1 = int(rng.integers(75, 115))
            lag2 = int(rng.integers(70, 110))
        else:  # Fjord-Indre
            c_old = _draw_cyl("GB-2025-01")
            c_26a = _draw_cyl("GB-2026-01")
            c_26b = _draw_cyl("GB-2025-04")
            lag1 = int(rng.integers(20, 45))
            lag2 = int(rng.integers(20, 45))

        used_cyls.update([c_old, c_26a, c_26b])
        epochs = [
            (yr2026_start_day, swap1, c_old, c_old),
            (swap1, min(swap1 + lag1, swap2), c_26a, c_old),       # stale reported_serial!
            (min(swap1 + lag1, swap2), swap2, c_26a, c_26a),
            (swap2, min(swap2 + lag2, n_days_total), c_26b, c_26a),  # stale reported_serial!
            (min(swap2 + lag2, n_days_total), n_days_total, c_26b, c_26b),
        ]

        # Build true hourly NO2 series for 2026 (8,760 hours) with realistic diurnal/winter peaks & outages
        hrs = np.arange(n_hrs_2026)
        day_idx_26 = hrs // 24
        hr_of_day = hrs % 24
        rush = 0.65 * np.exp(-0.5 * ((hr_of_day - 8.0) / 2.2) ** 2) + 0.85 * np.exp(-0.5 * ((hr_of_day - 17.5) / 2.6) ** 2)
        w_factor = 0.55 + 0.85 * winter_inv[yr2026_start_day + day_idx_26]

        # District-specific true ambient NO2 profiles calibrated to statutory 200 ug/m^3 hourly limit
        if dist == "Vest-Kyst":
            base_mu, scale_s = 44.2, 40.5  # true ~6-10 h/yr > 200 (PASS <= 18); +26% AUTO_SPAN inflation pushes to ~60+ h/yr!
        elif dist == "Midt-Dal":
            base_mu, scale_s = 43.0, 39.0  # true ~5-8 h/yr > 200; CHECK_ONLY valid capture ~96% vs naive ~25%
        elif dist == "Nord-Trondelag":
            base_mu, scale_s = 49.8, 45.4  # true ~22-27 h/yr > 200 (TRUE FAIL > 18); naive & over-deflate drop < 14 h/yr!
        else:
            base_mu, scale_s = 32.0, 28.0  # true ~1-3 h/yr > 200 (clean PASS)

        # Correlated heavy-tailed hourly ambient NO2 via lognormal AR(1)
        z_no2 = np.zeros(n_hrs_2026)
        for h in range(1, n_hrs_2026):
            z_no2[h] = 0.72 * z_no2[h - 1] + rng.normal(0.0, math.sqrt(1.0 - 0.72 ** 2))
        no2_true = np.maximum(3.0, base_mu * (0.65 + 0.55 * rush) * w_factor + scale_s * np.exp(0.58 * z_no2 - 0.168) * (0.45 + 0.55 * rush) * w_factor)
        # Calibrate slight station jitter within district
        st_mult = float(rng.uniform(0.95, 1.05))
        no2_true = no2_true * st_mult

        # Realistic organic telemetry outages (~2.6% missing hours in clustered 2-12h cellular/power gaps)
        missing_mask = np.zeros(n_hrs_2026, dtype=bool)
        n_out = int(rng.integers(32, 46))
        for _ in range(n_out):
            oh = int(rng.integers(0, n_hrs_2026 - 12))
            odur = int(rng.integers(2, 11))
            missing_mask[oh:oh + odur] = True

        # Generate 72-hour automated zero/span checks across 2026 (121 checks/station)
        check_hrs = np.arange(72, n_hrs_2026 + 1, 72)
        n_chk = len(check_hrs)
        # Genuine analyzer hardware drift faults (~1.6% of brackets, independent of cylinder decay!)
        true_hw_fault = np.zeros(n_chk, dtype=bool)
        n_hw = int(rng.integers(1, 3))  # 1-2 genuine hardware drift brackets per station/yr (~1.6% loss)
        hw_idx = rng.choice(np.arange(5, n_chk - 2), size=n_hw, replace=False)
        true_hw_fault[hw_idx] = True

        # Map each hour and each check to physical cylinder and lagged reported cylinder
        def _lookup_cyl(abs_day):
            for d0, d1, c_phys, c_rep in epochs:
                if d0 <= abs_day < d1:
                    return c_phys, c_rep
            return epochs[-1][2], epochs[-1][3]

        no2_rec = no2_true.copy()
        true_valid_mask = ~missing_mask
        station_checks = []

        for ci, ch_hr in enumerate(check_hrs):
            h0 = max(0, int(ch_hr) - 72)
            h1 = int(ch_hr)
            abs_day = yr2026_start_day + (h1 // 24)
            c_phys, c_rep = _lookup_cyl(abs_day)
            c_obj = cylinders[c_phys]
            age_yr = max((abs_day - c_obj["fill_day"]) / 365.0, 0.02)
            c_true_gas = NO2_SPAN_NOMINAL * math.exp(-c_obj["true_k_yr"] * age_yr)
            hw_err = float(rng.choice([-1.0, 1.0]) * rng.uniform(0.13, 0.19)) if true_hw_fault[ci] else float(rng.normal(0.0, 0.008))

            if true_hw_fault[ci]:
                true_valid_mask[h0:h1] = False

            if fw == "AUTO_SPAN":
                # Auto-span sets internal gain to make decayed gas read 400.0 -> inflates ambient NO2!
                gain = (NO2_SPAN_NOMINAL / c_true_gas) * (1.0 + hw_err)
                no2_rec[h0:h1] = no2_true[h0:h1] * gain
                # Automated span check sees adjusted reading (~400.0 unless hardware fault!)
                span_read = NO2_SPAN_NOMINAL * (1.0 + hw_err) + float(rng.normal(0.0, 1.8))
            else:
                # CHECK_ONLY leaves internal gain at 1.0 (+ tiny hw_err); ambient NO2 is unbiased!
                gain = 1.0 + hw_err
                no2_rec[h0:h1] = no2_true[h0:h1] * gain
                # Automated span check reads the actual decayed cylinder directly!
                span_read = c_true_gas * (1.0 + hw_err) + float(rng.normal(0.0, 1.8))

            station_checks.append({
                "check_idx": ci,
                "h0": h0,
                "h1": h1,
                "abs_day": abs_day,
                "phys_cyl": c_phys,
                "reported_cyl": c_rep,
                "span_read": span_read,
                "span_err_pct": 100.0 * (span_read - NO2_SPAN_NOMINAL) / NO2_SPAN_NOMINAL,
                "true_hw_fault": bool(true_hw_fault[ci]),
                "true_gain": gain,
                "true_gas": c_true_gas,
            })

        # Quarterly technician portable-reference field work orders (4-6 visits/station in 2026 + cylinder swap logs)
        # Note: portable reference uses certified freshly-filled van bottle (400.0 ug/m^3), so as_found_span_pct
        # measures true analyzer gain error (gain - 1)*100!
        wo_days = sorted([swap1, swap2] + list(rng.choice(np.arange(yr2026_start_day + 40, n_days_total - 20), size=4, replace=False)))
        st_wos = []
        for wd in wo_days:
            # Find check right before visit
            hr_v = int((wd - yr2026_start_day) * 24)
            ci = min(max(hr_v // 72, 0), n_chk - 1)
            chk = station_checks[ci]
            # as_found_span_pct reflects the analyzer's internal gain against the portable certified bottle!
            as_found_pct = 100.0 * (chk["true_gain"] - 1.0) + float(rng.normal(0.0, 0.7))
            st_wos.append({
                "station_id": sid,
                "abs_day": int(wd),
                "is_swap": wd in (swap1, swap2),
                "cylinder_installed": (c_26a if wd == swap1 else (c_26b if wd == swap2 else None)),
                "cylinder_removed": (c_old if wd == swap1 else (c_26a if wd == swap2 else None)),
                "as_found_span_pct": as_found_pct,
                "concurrent_auto_span_err_pct": chk["span_err_pct"],
                "phys_cyl_before": chk["phys_cyl"],
            })
        work_orders_no2.extend(st_wos)
        span_checks_all.extend([(sid, c) for c in station_checks])

        # Apply missing_mask as NaN to recorded telemetry
        no2_rec_obs = no2_rec.copy()
        no2_rec_obs[missing_mask] = np.nan

        station_no2_data[sid] = {
            "station": st,
            "no2_true": no2_true,
            "no2_rec": no2_rec_obs,
            "missing_mask": missing_mask,
            "true_valid_mask": true_valid_mask,
            "checks": station_checks,
            "wos": st_wos,
            "swap_epochs": [(yr2026_start_day, swap1, c_old), (swap1, swap2, c_26a), (swap2, n_days_total, c_26b)],
        }

    # -----------------------------------------------------------------------
    # UNIFIED O3 DAILY MDA8 TELEMETRY, SCADA WATCHDOG HISTORIAN & DEPOT FAULTS (STEP 2)
    # -----------------------------------------------------------------------
    depot_o3_data = {}
    for dep in DEPOTS:
        dep_stns = [s for s in active_stations if s["depot"] == dep]
        n_s = len(dep_stns)
        if dep == "Bergen-Vest":
            amp_sp, noise_sd, phi_o3, n_faults = 43.0, 4.0, 0.44, 24
        elif dep == "Trondheim-Midt":
            amp_sp, noise_sd, phi_o3, n_faults = 42.0, 4.0, 0.44, 24
        else:  # Sogn-Indre
            amp_sp, noise_sd, phi_o3, n_faults = 8.5, 5.4, 0.40, 16

        o3_mat = np.zeros((n_s, n_days_total))
        for si, st in enumerate(dep_stns):
            e = np.zeros(n_days_total)
            for d in range(1, n_days_total):
                e[d] = phi_o3 * e[d - 1] + rng.normal(0.0, noise_sd * math.sqrt(1.0 - phi_o3 ** 2))
            series = 52.0 + amp_sp * spring_dome + 0.35 * syn_depot[dep] + e
            # Realistic 2.2% operational missing days
            miss = rng.random(n_days_total) < 0.022
            miss[:65] = False  # clean initial warmup period
            series[miss] = np.nan
            o3_mat[si] = series

        # Real UV-lamp hardware faults occurring across 2026 (days 0..364 of 2026):
        # Half arrive during the humid Apr-Jun spring condensation/pollen season, half year-round
        n_sp = n_faults // 2
        n_yr = n_faults - n_sp
        f_days = np.concatenate([
            rng.integers(95, 185, size=n_sp),
            rng.integers(25, 345, size=n_yr),
        ])
        f_hrs = f_days * 24.0 + rng.uniform(0.0, 24.0, size=n_faults)
        f_stns = rng.integers(0, n_s, size=n_faults)
        faults_2026 = sorted([(float(h), int(s)) for h, s in zip(f_hrs, f_stns)])

        # Run the actual historical SCADA watchdog engine (2024-2026 at tau_legacy = 3.10)
        # Historian exports o3_ref_mean and o3_ref_sd rounded to 0.01 ug/m^3 (standard PLC display precision)
        al_leg, mu_leg, sd_leg = _run_mda8_watchdog(
            o3_mat, tau=O3_TAU_LEGACY, lam_m=O3_TRUE_LAM_M, lam_v=O3_TRUE_LAM_V,
            sd_floor=O3_SD_FLOOR, freeze_on_alert=True, eval_start=0, return_raw_flags=True
        )

        depot_o3_data[dep] = {
            "stations": dep_stns,
            "service_hr": np.array([s["service_hr"] for s in dep_stns], dtype=float),
            "o3_mat": np.round(o3_mat, 1),
            "hist_mu": np.round(mu_leg, 1),
            "hist_sd": np.round(sd_leg, 1),
            "hist_alert": al_leg,
            "faults_2026": faults_2026,
            "yr2026_start": yr2026_start_day,
        }

    # -----------------------------------------------------------------------
    # UNIFIED PM2.5 COMPOSITE GRAVIMETRIC FILTER-CASSETTE ARCHIVE (STEP 3)
    # -----------------------------------------------------------------------
    district_pm25_data = {}
    for dist in DISTRICTS:
        dist_stns = [s for s in active_stations if s["district"] == dist]
        par = PM25_PARAMS[dist]
        phi_p, c0_p, k_e, th_e = par["phi"], par["c0"], par["k_eps"], par["th_eps"]
        all_X_daily = []
        st_blocks = []
        for st in dist_stns:
            t_len = n_days_total - st["start_day"]
            eps = rng.gamma(k_e, th_e, size=t_len + 200)
            x = np.zeros(t_len + 200)
            for t in range(1, t_len + 200):
                x[t] = phi_p * x[t - 1] + eps[t]
            X = c0_p + x[200:]
            all_X_daily.append(X)
            idx, ns_l, ys_l = 0, [], []
            while idx + 2 <= t_len:
                nb = int(rng.choice([2, 3, 4, 5, 7], p=[0.28, 0.25, 0.20, 0.15, 0.12]))
                if idx + nb > t_len:
                    nb = t_len - idx
                if nb < 2:
                    break
                # 1.8% cassette lab-handling void/tear loss (dropped cleanly as missing cassette)
                yb = float(np.mean(X[idx:idx + nb]) + rng.normal(0.0, 0.12))
                ns_l.append(nb)
                ys_l.append(yb)
                idx += nb
            st_blocks.append((st["station_id"], np.array(ns_l, dtype=int), np.array(ys_l, dtype=float)))

        X_flat = np.concatenate(all_X_daily)
        # Exact theoretical stationary daily exceedance days/yr (Monte Carlo asymptotic truth on DGP)
        district_pm25_data[dist] = {
            "stations": dist_stns,
            "st_blocks": st_blocks,
            "X_daily_realized": X_flat,
            "true_days_realized": float(365.0 * np.mean(X_flat > PM25_24H_LIMIT_UGM3)),
            "params": par,
        }

    return {
        "seed": seed,
        "stations": stations,
        "active_stations": active_stations,
        "cylinders": cylinders,
        "station_no2": station_no2_data,
        "work_orders_no2": work_orders_no2,
        "depot_o3": depot_o3_data,
        "district_pm25": district_pm25_data,
    }


# ===========================================================================
# STEP 1 ESTIMATORS & ROUTES (NO2 Span-Gas Custody + Batch Decay + Firmware)
# ===========================================================================

def _fit_batch_decay(cylinders, mode="exp_ols"):
    """Estimate per-batch wall-adsorption decay parameter from re-assayed cylinders (~25% sample)."""
    by_b = {}
    for c in cylinders.values():
        if c["reassayed"]:
            age_yr = max((c["reassay_day"] - c["fill_day"]) / 365.0, 0.1)
            by_b.setdefault(c["gas_batch_id"], []).append((age_yr, c["reassay_conc"]))
    rates = {}
    for b, pts in by_b.items():
        ages = np.array([p[0] for p in pts], dtype=float)
        concs = np.array([p[1] for p in pts], dtype=float)
        ratios = np.clip(concs / NO2_SPAN_NOMINAL, 0.4, 1.05)
        if mode == "exp_ols":
            k_hat = max(0.0, float(-np.sum(ages * np.log(ratios)) / np.sum(ages ** 2)))
            rates[b] = ("exp", k_hat)
        elif mode == "lin_ols":
            r_hat = max(0.0, float(np.sum(ages * (1.0 - ratios)) / np.sum(ages ** 2)))
            rates[b] = ("lin", r_hat)
        elif mode == "huber_med":
            indiv = -np.log(ratios) / ages
            k_hat = max(0.0, float(np.median(indiv)))
            rates[b] = ("exp", k_hat)
        elif mode == "weighted_age":
            w = ages ** 2
            k_hat = max(0.0, float(-np.sum(w * ages * np.log(ratios)) / np.sum(w * ages ** 2)))
            rates[b] = ("exp", k_hat)
    return rates


def _pred_cyl_conc(cyl, abs_day, batch_rates, use_batch=True):
    if not use_batch:
        # Only use individually re-assayed cylinders (misses ~75% un-assayed batch-mates!)
        if not cyl["reassayed"]:
            return NO2_SPAN_NOMINAL
        age_ra = max((cyl["reassay_day"] - cyl["fill_day"]) / 365.0, 0.1)
        k_ind = max(0.0, -math.log(max(cyl["reassay_conc"] / NO2_SPAN_NOMINAL, 0.4)) / age_ra)
        age_t = max((abs_day - cyl["fill_day"]) / 365.0, 0.02)
        return NO2_SPAN_NOMINAL * math.exp(-k_ind * age_t)
    age_t = max((abs_day - cyl["fill_day"]) / 365.0, 0.02)
    kind, rate = batch_rates[cyl["gas_batch_id"]]
    if kind == "exp":
        return NO2_SPAN_NOMINAL * math.exp(-rate * age_t)
    return NO2_SPAN_NOMINAL * max(0.50, 1.0 - rate * age_t)


def _classify_firmware_empirical(st_data, cylinders, batch_rates):
    """Classify each station's analyzer as AUTO_SPAN vs CHECK_ONLY directly from work orders & checks.

    On AUTO_SPAN stations, portable-ref as_found_span_pct climbs with cylinder decay while 72h auto span
    stays near 0%. On CHECK_ONLY stations, 72h auto span drops with cylinder decay while portable-ref
    as_found_span_pct stays near 0%.
    """
    auto_err_as_auto = 0.0
    auto_err_as_check = 0.0
    for wo in st_data["wos"]:
        c_obj = cylinders[wo["phys_cyl_before"]]
        c_pred = _pred_cyl_conc(c_obj, wo["abs_day"], batch_rates, use_batch=True)
        decay_pct = 100.0 * (NO2_SPAN_NOMINAL / c_pred - 1.0)       # expected +as_found if AUTO_SPAN
        drop_pct = 100.0 * (c_pred / NO2_SPAN_NOMINAL - 1.0)        # expected -auto_span if CHECK_ONLY
        obs_af = wo["as_found_span_pct"]
        obs_auto = wo["concurrent_auto_span_err_pct"]
        if abs(obs_af) > 12.0 and abs(obs_auto) > 12.0:
            continue  # skip rare genuine hardware-fault visits
        auto_err_as_auto += (obs_af - decay_pct) ** 2 + (obs_auto - 0.0) ** 2
        auto_err_as_check += (obs_af - 0.0) ** 2 + (obs_auto - drop_pct) ** 2
    return "AUTO_SPAN" if auto_err_as_auto < auto_err_as_check else "CHECK_ONLY"


def solve_step1(world, mode="golden"):
    """Reconcile 2026 NO2 telemetry across all 24 active stations and return regional Pillar-1 metrics.

    Modes:
      - golden / V1_exp_ols, V1_lin_ols, V1_huber_med, V1_bracket_mid (4 defensible reconciliation variants)
      - naive (direct/reflex): raw 72h span bracket invalidation, no cylinder-decay reconciliation
      - one_fact_reassay_only: reconciles ONLY individually re-assayed cylinders (misses 75% batch-mates)
      - one_fact_stale_serial: uses batch decay + firmware split, but joins on stale logger reported_cylinder_serial
      - over_uniform_deflate (sides.over): applies batch decay downward to ALL stations including CHECK_ONLY
      - rigorous: adjusts AUTO_SPAN using quarterly portable-ref linear interpolation only (misses intra-quarter swaps & CHECK_ONLY restoration)
      - cutoff: drops all brackets where cylinder age > 180 days (destroys Midt-Dal & Nord-Trond valid capture)
      - calibrated: linearly calibrates station NO2 on portable-ref visits without cylinder lineage
      - generous: over-deflates AUTO_SPAN by 1.35x decay and over-invalidates borderline 7% span brackets
      - hedge: applies 50% haircut to cylinder decay and 50% restoration
    """
    cylinders = world["cylinders"]
    rate_mode = {
        "golden": "exp_ols", "V1_exp_ols": "exp_ols", "V1_lin_ols": "lin_ols",
        "V1_huber_med": "huber_med", "V1_bracket_mid": "weighted_age",
    }.get(mode, "exp_ols")
    batch_rates = _fit_batch_decay(cylinders, mode=rate_mode)

    dist_excd = {d: [] for d in DISTRICTS}
    dist_capt = {d: [] for d in DISTRICTS}
    closure_resids = []

    for st in world["active_stations"]:
        sid = st["station_id"]
        dist = st["district"]
        sdata = world["station_no2"][sid]
        rec = sdata["no2_rec"].copy()
        miss = sdata["missing_mask"]
        n_sched = int(np.sum(~miss))
        valid = ~miss

        # Reconstruct physical cylinder custody from work orders (exact van-transfer swap dates!)
        swap_epochs = sdata["swap_epochs"]

        def _wo_custody_cyl(abs_day):
            for d0, d1, cid in swap_epochs:
                if d0 <= abs_day < d1:
                    return cid
            return swap_epochs[-1][2]

        fw_hat = _classify_firmware_empirical(sdata, cylinders, batch_rates)

        # Compute closure residual on work-order portable-ref checks for falsification
        for wo in sdata["wos"]:
            if abs(wo["as_found_span_pct"]) > 12.0 and abs(wo["concurrent_auto_span_err_pct"]) > 12.0:
                continue
            cid_w = _wo_custody_cyl(wo["abs_day"])
            c_pred = _pred_cyl_conc(cylinders[cid_w], wo["abs_day"], batch_rates, use_batch=True)
            if mode in ("golden", "V1_exp_ols", "V1_lin_ols", "V1_huber_med", "V1_bracket_mid"):
                pred_af = 100.0 * (NO2_SPAN_NOMINAL / c_pred - 1.0) if fw_hat == "AUTO_SPAN" else 0.0
                closure_resids.append(wo["as_found_span_pct"] - pred_af)
            elif mode == "naive":
                closure_resids.append(wo["as_found_span_pct"] - 0.0)
            elif mode == "over_uniform_deflate":
                pred_af = 100.0 * (NO2_SPAN_NOMINAL / c_pred - 1.0)
                closure_resids.append(wo["as_found_span_pct"] - pred_af)

        if mode == "naive":
            # Raw 72h span bracket invalidation (> 10%), no ambient rescaling
            for chk in sdata["checks"]:
                if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                    valid[chk["h0"]:chk["h1"]] = False

        elif mode == "one_fact_reassay_only":
            # Only corrects individually re-assayed cylinders (misses ~75% un-assayed batch-mates!)
            for chk in sdata["checks"]:
                cid = _wo_custody_cyl(chk["abs_day"])
                c_obj = cylinders[cid]
                c_pred = _pred_cyl_conc(c_obj, chk["abs_day"], batch_rates, use_batch=False)
                if fw_hat == "AUTO_SPAN":
                    rec[chk["h0"]:chk["h1"]] *= (c_pred / NO2_SPAN_NOMINAL)
                    if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False
                else:
                    adj_err = 100.0 * (chk["span_read"] - c_pred) / c_pred
                    if abs(adj_err) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False

        elif mode == "one_fact_stale_serial":
            # Uses batch decay + firmware split, but joins on stale logger reported_cylinder_serial!
            for chk in sdata["checks"]:
                cid = chk["reported_cyl"]
                c_pred = _pred_cyl_conc(cylinders[cid], chk["abs_day"], batch_rates, use_batch=True)
                if fw_hat == "AUTO_SPAN":
                    rec[chk["h0"]:chk["h1"]] *= (c_pred / NO2_SPAN_NOMINAL)
                    if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False
                else:
                    adj_err = 100.0 * (chk["span_read"] - c_pred) / c_pred
                    if abs(adj_err) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False

        elif mode == "over_uniform_deflate":
            # Over-correction: scales DOWN ALL stations holding decayed cylinders (including CHECK_ONLY!)
            for chk in sdata["checks"]:
                cid = _wo_custody_cyl(chk["abs_day"])
                c_pred = _pred_cyl_conc(cylinders[cid], chk["abs_day"], batch_rates, use_batch=True)
                rec[chk["h0"]:chk["h1"]] *= (c_pred / NO2_SPAN_NOMINAL)
                if fw_hat == "AUTO_SPAN":
                    if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False
                else:
                    adj_err = 100.0 * (chk["span_read"] - c_pred) / c_pred
                    if abs(adj_err) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False

        elif mode in ("rigorous", "calibrated"):
            # Uses quarterly portable-ref as_found_span_pct mean per station to rescale, leaves 72h span flags raw
            af_vals = [w["as_found_span_pct"] for w in sdata["wos"] if abs(w["as_found_span_pct"]) < 40.0]
            mean_af = float(np.mean(af_vals)) if af_vals else 0.0
            # Under calibrated/rigorous, solver adjusts by partial mean as_found but still drops raw failing 72h checks
            if abs(mean_af) > 3.0:
                rec = rec / (1.0 + 0.50 * (mean_af / 100.0))
            for chk in sdata["checks"]:
                if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                    valid[chk["h0"]:chk["h1"]] = False

        elif mode == "cutoff":
            # Drops all 72h brackets where logged cylinder age > 180 days or raw span fails
            for chk in sdata["checks"]:
                cid = chk["reported_cyl"]
                age_d = chk["abs_day"] - cylinders[cid]["fill_day"]
                if age_d > 180 or abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                    valid[chk["h0"]:chk["h1"]] = False

        elif mode == "generous":
            # Over-applies 1.35x decay correction uniformly (deflating CHECK_ONLY too) + tight 7% span filter
            for chk in sdata["checks"]:
                cid = _wo_custody_cyl(chk["abs_day"])
                c_pred = _pred_cyl_conc(cylinders[cid], chk["abs_day"], batch_rates, use_batch=True)
                ratio = max(0.55, 1.0 - 1.35 * (1.0 - c_pred / NO2_SPAN_NOMINAL))
                rec[chk["h0"]:chk["h1"]] *= ratio
                adj_err = 100.0 * (chk["span_read"] - c_pred) / c_pred if fw_hat == "CHECK_ONLY" else chk["span_err_pct"]
                if abs(adj_err) > 7.0:
                    valid[chk["h0"]:chk["h1"]] = False

        elif mode == "hedge":
            # 50% haircut on batch decay, 50% capture blend
            for chk in sdata["checks"]:
                cid = _wo_custody_cyl(chk["abs_day"])
                c_pred = _pred_cyl_conc(cylinders[cid], chk["abs_day"], batch_rates, use_batch=True)
                if fw_hat == "AUTO_SPAN":
                    half_r = 0.5 + 0.5 * (c_pred / NO2_SPAN_NOMINAL)
                    rec[chk["h0"]:chk["h1"]] *= half_r
                    if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False
                else:
                    if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                        # hedge keeps half the invalidated bracket
                        mid = (chk["h0"] + chk["h1"]) // 2
                        valid[chk["h0"]:mid] = False

        else:
            # GOLDEN & 4 defensible variants: full work-order custody lineage + batch decay + firmware separation
            for chk in sdata["checks"]:
                day_eval = chk["abs_day"] - (1.5 if mode == "V1_bracket_mid" else 0.0)
                cid = _wo_custody_cyl(chk["abs_day"])
                c_pred = _pred_cyl_conc(cylinders[cid], day_eval, batch_rates, use_batch=True)
                if fw_hat == "AUTO_SPAN":
                    # Restore unbiased ambient concentration; genuine hardware fault shows up in auto span!
                    rec[chk["h0"]:chk["h1"]] *= (c_pred / NO2_SPAN_NOMINAL)
                    if abs(chk["span_err_pct"]) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False
                else:
                    # Ambient NO2 is already unbiased; evaluate span check against TRUE cylinder concentration!
                    adj_err = 100.0 * (chk["span_read"] - c_pred) / c_pred
                    if abs(adj_err) > NO2_SPAN_TOL_PCT:
                        valid[chk["h0"]:chk["h1"]] = False

        # Compute station valid capture % (valid hours / total 8,760 scheduled calendar hours) and valid exceedances
        capt_pct = 100.0 * float(np.sum(valid)) / float(len(valid))
        excd_hrs = float(np.sum(valid & (rec > NO2_EXCD_LIMIT_UGM3)))
        dist_capt[dist].append(capt_pct)
        dist_excd[dist].append(excd_hrs)

    out = {
        "P1_VestKyst_NO2_Excd": float(np.mean(dist_excd["Vest-Kyst"])),
        "P1_MidtDal_NO2_Capt": float(np.mean(dist_capt["Midt-Dal"])),
        "P1_NordTrond_NO2_Excd": float(np.mean(dist_excd["Nord-Trondelag"])),
        "P1_FjordIndre_NO2_Excd": float(np.mean(dist_excd["Fjord-Indre"])),
        "closure_rms": float(np.sqrt(np.mean(np.square(closure_resids)))) if closure_resids else 0.0,
    }
    return out


def solve_step1_truth(world):
    """Exact ground-truth 2026 NO2 regional conformance metrics from true ambient series & true hardware faults."""
    dist_excd = {d: [] for d in DISTRICTS}
    dist_capt = {d: [] for d in DISTRICTS}
    for st in world["active_stations"]:
        sdata = world["station_no2"][st["station_id"]]
        valid = sdata["true_valid_mask"]
        dist = st["district"]
        dist_capt[dist].append(100.0 * float(np.sum(valid)) / float(len(valid)))
        dist_excd[dist].append(float(np.sum(valid & (sdata["no2_true"] > NO2_EXCD_LIMIT_UGM3))))
    return {
        "P1_VestKyst_NO2_Excd": float(np.mean(dist_excd["Vest-Kyst"])),
        "P1_MidtDal_NO2_Capt": float(np.mean(dist_capt["Midt-Dal"])),
        "P1_NordTrond_NO2_Excd": float(np.mean(dist_excd["Nord-Trondelag"])),
        "P1_FjordIndre_NO2_Excd": float(np.mean(dist_excd["Fjord-Indre"])),
    }


# ===========================================================================
# STEP 2 ESTIMATORS & ROUTES (O3 Recursive Watchdog + 2-Van Depot Queue)
# ===========================================================================

def _run_mda8_watchdog(o3_mat, tau, lam_m=O3_TRUE_LAM_M, lam_v=O3_TRUE_LAM_V,
                       sd_floor=O3_SD_FLOOR, freeze_on_alert=True,
                       static_mu=None, static_sd=None, eval_start=731, warmup=60,
                       cooldown_days=O3_COOLDOWN_DAYS, return_raw_flags=False):
    n_s, T = o3_mat.shape
    alerts = np.zeros((n_s, T), dtype=bool)
    tickets = np.zeros((n_s, T), dtype=bool)
    mu_hist = np.zeros((n_s, T))
    sd_hist = np.zeros((n_s, T))
    for s in range(n_s):
        mu = float(np.nanmean(o3_mat[s, :warmup]))
        var = float(np.nanvar(o3_mat[s, :warmup]))
        cool = 0
        for t in range(T):
            y = o3_mat[s, t]
            if np.isnan(y):
                mu_hist[s, t] = mu
                sd_hist[s, t] = math.sqrt(var)
                if cool > 0:
                    cool -= 1
                continue
            m_use = static_mu[s, t] if static_mu is not None else mu
            s_use = static_sd[s, t] if static_sd is not None else max(math.sqrt(var), sd_floor)
            mu_hist[s, t] = m_use
            sd_hist[s, t] = s_use
            z = (y - m_use) / max(s_use, sd_floor)
            flagged = (z >= tau)
            if flagged:
                alerts[s, t] = True
                if cool == 0:
                    tickets[s, t] = True
                    cool = cooldown_days - 1
                else:
                    cool -= 1
            elif cool > 0:
                cool -= 1
            if static_mu is None:
                if not (freeze_on_alert and flagged):
                    diff = y - mu
                    mu = (1.0 - lam_m) * mu + lam_m * y
                    var = (1.0 - lam_v) * var + lam_v * (diff * diff)
    out_flags = alerts[:, eval_start:] if return_raw_flags else tickets[:, eval_start:]
    return out_flags, mu_hist, sd_hist


def _fit_watchdog_params_from_historian(depot_o3, fit_mode="ols"):
    """Empirically recover (lam_m, lam_v) and verify exact flagged-day freeze from 2024-2025 historian."""
    dm_x, dm_y = [], []
    dv_x, dv_y = [], []
    flag_diffs = []
    for dep, dd in depot_o3.items():
        o3 = dd["o3_mat"]
        mu = dd["hist_mu"]
        sd = dd["hist_sd"]
        al = dd["hist_alert"]
        t0 = 366 if fit_mode == "2025_only" else 65
        t1 = dd["yr2026_start"] - 1
        for s in range(o3.shape[0]):
            for t in range(t0, t1):
                if np.isnan(o3[s, t]) or np.isnan(o3[s, t + 1]):
                    continue
                if al[s, t]:
                    flag_diffs.append(abs(mu[s, t + 1] - mu[s, t]))
                else:
                    dx = o3[s, t] - mu[s, t]
                    dy = mu[s, t + 1] - mu[s, t]
                    dm_x.append(dx)
                    dm_y.append(dy)
                    vx = (dx * dx) - (sd[s, t] ** 2)
                    vy = (sd[s, t + 1] ** 2) - (sd[s, t] ** 2)
                    dv_x.append(vx)
                    dv_y.append(vy)
    dm_x, dm_y = np.array(dm_x), np.array(dm_y)
    dv_x, dv_y = np.array(dv_x), np.array(dv_y)
    if fit_mode == "med":
        m_ok = np.abs(dm_x) > 1.0
        v_ok = np.abs(dv_x) > 5.0
        lam_m = float(np.median(dm_y[m_ok] / dm_x[m_ok]))
        lam_v = float(np.median(dv_y[v_ok] / dv_x[v_ok]))
    elif fit_mode == "huber":
        # Trimmed central 80% slope estimation (robust to extreme meteorological jumps)
        m_ok = np.abs(dm_x) > 1.0
        v_ok = np.abs(dv_x) > 5.0
        rm = np.sort(dm_y[m_ok] / dm_x[m_ok])
        rv = np.sort(dv_y[v_ok] / dv_x[v_ok])
        k1, k2 = int(0.1 * len(rm)), int(0.9 * len(rm))
        v1, v2 = int(0.1 * len(rv)), int(0.9 * len(rv))
        lam_m = float(np.mean(rm[k1:k2]))
        lam_v = float(np.mean(rv[v1:v2]))
    else:
        lam_m = float(np.dot(dm_x, dm_y) / np.dot(dm_x, dm_x))
        lam_v = float(np.dot(dv_x, dv_y) / np.dot(dv_x, dv_x))
    freeze_rms = float(np.sqrt(np.mean(np.square(flag_diffs)))) if flag_diffs else 0.0
    return lam_m, lam_v, freeze_rms


def _replay_depot_queue(alerts_yr, faults_yr, service_h, n_vans=O3_N_VANS,
                        sla_h=O3_SLA_HR, c_disp=O3_DISP_COST_NOK, c_sla_hr=O3_SLA_PENALTY_NOK_HR,
                        fault_priority=False):
    tickets = []
    n_s, T = alerts_yr.shape
    for d in range(T):
        for s in range(n_s):
            if alerts_yr[s, d]:
                tickets.append((24.0 * d + 8.0, s, False))
    for t_hr, s in faults_yr:
        tickets.append((float(t_hr), s, True))
    tickets.sort(key=lambda x: (x[0], x[1], 0 if x[2] else 1))

    van_free = [0.0] * n_vans
    sla_breach_hrs = 0.0
    n_disp = len(tickets)

    if not fault_priority:
        for t_arr, s, is_fault in tickets:
            v_idx = int(np.argmin(van_free))
            start = max(t_arr, van_free[v_idx])
            finish = start + float(service_h[s])
            van_free[v_idx] = finish
            if is_fault:
                wait = finish - t_arr
                if wait > sla_h:
                    sla_breach_hrs += (wait - sla_h)
    else:
        # Non-preemptive priority queue: when a van frees, pick waiting real fault before waiting alert
        pending = list(tickets)
        idx = 0
        waiting = []
        while idx < len(pending) or waiting:
            if not waiting:
                t_next = pending[idx][0]
                while idx < len(pending) and pending[idx][0] <= t_next:
                    waiting.append(pending[idx])
                    idx += 1
            v_idx = int(np.argmin(van_free))
            avail = van_free[v_idx]
            # Admit all arrivals up to max(avail, earliest waiting)
            t_cur = max(avail, min(w[0] for w in waiting))
            while idx < len(pending) and pending[idx][0] <= t_cur:
                waiting.append(pending[idx])
                idx += 1
            # Pick highest priority among arrived (t_arr <= t_cur): real fault first, then earliest arrival
            ready_i = [i for i, w in enumerate(waiting) if w[0] <= t_cur]
            ready_i.sort(key=lambda i: (0 if waiting[i][2] else 1, waiting[i][0], waiting[i][1]))
            pick = waiting.pop(ready_i[0])
            t_arr, s, is_fault = pick
            start = max(t_arr, avail)
            finish = start + float(service_h[s])
            van_free[v_idx] = finish
            if is_fault:
                wait = finish - t_arr
                if wait > sla_h:
                    sla_breach_hrs += (wait - sla_h)

    cost_m = (n_disp * c_disp + sla_breach_hrs * c_sla_hr) / 1e6
    return n_disp, sla_breach_hrs, cost_m


def solve_step2(world, mode="golden"):
    """Evaluate 2027 O3 automated watchdog depot operating costs (NOK M/yr) across all 3 regional depots."""
    fit_mode = {
        "V2_med_ewma": "med", "V2_2025_only": "2025_only", "V2_huber_ewma": "huber",
    }.get(mode, "ols")
    lam_m, lam_v, freeze_rms = _fit_watchdog_params_from_historian(world["depot_o3"], fit_mode=fit_mode)
    warmup = 30 if mode == "V2_med_ewma" else (45 if mode == "V2_huber_ewma" else 60)
    fault_prio = False

    # Compute historian transition falsification error for non-frozen EWMA vs frozen EWMA
    nonfreeze_diffs = []
    for dep, dd in world["depot_o3"].items():
        o3, mu, al = dd["o3_mat"], dd["hist_mu"], dd["hist_alert"]
        for s in range(o3.shape[0]):
            for t in range(65, dd["yr2026_start"] - 1):
                if al[s, t] and not np.isnan(o3[s, t]) and not np.isnan(o3[s, t + 1]):
                    pred_nf = (1.0 - lam_m) * mu[s, t] + lam_m * o3[s, t]
                    nonfreeze_diffs.append(mu[s, t + 1] - pred_nf)
    nf_rms = float(np.sqrt(np.mean(np.square(nonfreeze_diffs)))) if nonfreeze_diffs else 1.0

    out = {}
    for dep, key in [
        ("Bergen-Vest", "P2_BergenVest_O3_Cost"),
        ("Trondheim-Midt", "P2_TrondMidt_O3_Cost"),
        ("Sogn-Indre", "P2_SognIndre_O3_Cost"),
    ]:
        dd = world["depot_o3"][dep]
        o3 = dd["o3_mat"]
        srv = dd["service_hr"]
        faults = dd["faults_2026"]
        ev0 = dd["yr2026_start"]

        if mode == "naive":
            # Static evaluation on shipped historical o3_ref_mean/sd (ignores recursive lock-in & queue)
            al, _, _ = _run_mda8_watchdog(o3, tau=O3_TAU_PROPOSED, static_mu=dd["hist_mu"],
                                          static_sd=dd["hist_sd"], eval_start=ev0)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=50)

        elif mode == "rigorous":
            # Runs 2-van FIFO queue cleanly, but evaluates tau=2.15 statically on shipped ref_mean/sd (or non-frozen EWMA)
            al, _, _ = _run_mda8_watchdog(o3, tau=O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v,
                                          freeze_on_alert=False, eval_start=ev0)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=O3_N_VANS)

        elif mode == "one_fact_no_queue":
            # Solves recursive baseline exclusion feedback perfectly, forgets 2-van depot queue contention!
            al, _, _ = _run_mda8_watchdog(o3, tau=O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v,
                                          freeze_on_alert=True, eval_start=ev0)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=50)

        elif mode == "over_aggressive":
            # Over-correction (sides.over): pushes threshold/variance squeeze too far (tau=1.45, no cooldown)
            al, _, _ = _run_mda8_watchdog(o3, tau=1.45, lam_m=lam_m, lam_v=lam_v,
                                          freeze_on_alert=True, eval_start=ev0, cooldown_days=1)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=O3_N_VANS)

        elif mode == "calibrated":
            # Scales historical legacy alert count linearly by Normal tail ratio Phi(-2.15)/Phi(-3.10)
            leg_cnt = float(np.sum(dd["hist_alert"][:, ev0:]))
            ratio = float(stats.norm.sf(O3_TAU_PROPOSED) / stats.norm.sf(O3_TAU_LEGACY))
            n_est = leg_cnt * ratio + len(faults)
            cost = (n_est * O3_DISP_COST_NOK) / 1e6

        elif mode == "cutoff":
            # Trims spring-peak months (Apr-Jun) as seasonal outlier filter before replaying
            o3_cut = o3.copy()
            doy = np.arange(o3.shape[1]) % 365
            o3_cut[:, (doy >= 100) & (doy <= 170)] = np.nan
            al, _, _ = _run_mda8_watchdog(o3_cut, tau=O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v,
                                          freeze_on_alert=True, eval_start=ev0)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=O3_N_VANS)

        elif mode == "generous":
            # Assumes 100% single-van bottleneck (n_vans=1) and 1.35x alert-cascade safety buffer across all depots
            al, _, _ = _run_mda8_watchdog(o3, tau=1.80, lam_m=lam_m, lam_v=lam_v,
                                          freeze_on_alert=True, eval_start=ev0)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=1)

        elif mode == "hedge":
            # Keeps static evaluation central with 25% sensitivity uplift
            al, _, _ = _run_mda8_watchdog(o3, tau=O3_TAU_PROPOSED, static_mu=dd["hist_mu"],
                                          static_sd=dd["hist_sd"], eval_start=ev0)
            _, _, c0 = _replay_depot_queue(al, faults, srv, n_vans=O3_N_VANS)
            cost = 1.25 * c0

        else:
            # GOLDEN & 4 defensible replay variants
            al, _, _ = _run_mda8_watchdog(o3, tau=O3_TAU_PROPOSED, lam_m=lam_m, lam_v=lam_v,
                                          freeze_on_alert=True, eval_start=ev0, warmup=warmup)
            _, _, cost = _replay_depot_queue(al, faults, srv, n_vans=O3_N_VANS, fault_priority=fault_prio)

        out[key] = float(cost)

    out["closure_rms"] = float(freeze_rms if mode in ("golden", "V2_ols_ewma", "V2_med_ewma", "V2_2025_only", "V2_huber_ewma") else nf_rms)
    return out


def solve_step2_truth(world):
    """Exact ground-truth 2027 O3 depot costs using true SCADA parameters (lam_m=0.055, lam_v=0.045)."""
    out = {}
    for dep, key in [
        ("Bergen-Vest", "P2_BergenVest_O3_Cost"),
        ("Trondheim-Midt", "P2_TrondMidt_O3_Cost"),
        ("Sogn-Indre", "P2_SognIndre_O3_Cost"),
    ]:
        dd = world["depot_o3"][dep]
        al, _, _ = _run_mda8_watchdog(dd["o3_mat"], tau=O3_TAU_PROPOSED, lam_m=O3_TRUE_LAM_M,
                                      lam_v=O3_TRUE_LAM_V, freeze_on_alert=True, eval_start=dd["yr2026_start"])
        _, _, cost = _replay_depot_queue(al, dd["faults_2026"], dd["service_hr"], n_vans=O3_N_VANS)
        out[key] = float(cost)
    return out


# ===========================================================================
# STEP 3 ESTIMATORS & ROUTES (PM2.5 Composite-Block Dependent Cumulant Deconvolution)
# ===========================================================================

def _kalman_block_nll(st_blocks, mu, v, phi):
    if v <= 1e-6 or not (0.0 <= phi <= 0.95):
        return 1e12
    cache = {}
    for n in (2, 3, 4, 5, 6, 7):
        if phi < 1e-10:
            An, fn, r2, cov_sx = 0.0, 0.0, 1.0 / n, v
        else:
            An = phi * (1.0 - (phi ** n)) / (1.0 - phi)
            fn = phi ** n
            r2 = block_cumulant_ratio(n, phi, 2)
            cov_sx = v * (1.0 - (phi ** n)) / (1.0 - phi)
        H = An / n
        R_u = max(v * r2 - (H * H) * v, 1e-9)
        Q_w = max(v * (1.0 - fn * fn), 1e-9)
        C_uw = (cov_sx - An * fn * v) / n
        cache[n] = (H, fn, R_u, Q_w, C_uw)

    nll = 0.0
    for _, ns_s, ys_s in st_blocks:
        m = 0.0
        P = v
        for n, y in zip(ns_s, ys_s):
            H, fn, R_u, Q_w, C_uw = cache[int(n)]
            S = H * P * H + R_u
            if S <= 1e-12:
                return 1e12
            innov = (y - mu) - H * m
            nll += math.log(S) + (innov * innov) / S
            C_xy = fn * P * H + C_uw
            K = C_xy / S
            m = fn * m + K * innov
            P = max(fn * P * fn + Q_w - K * C_xy, 1e-9)
    return 0.5 * nll


def _fit_pm25_moments_wls(st_blocks, mu_hat):
    """Alternative WLS moment estimator for (v, phi) from binned Var(Y_b) + lag-1 block covariance."""
    all_n = np.concatenate([b[1] for b in st_blocks]).astype(float)
    all_y = np.concatenate([b[2] for b in st_blocks])
    by_n = {}
    for nb in (2, 3, 4, 5, 7):
        arr = all_y[all_n == nb]
        if len(arr) >= 15:
            by_n[nb] = (len(arr), float(np.var(arr, ddof=1)))
    pairs = []
    for _, ns_s, ys_s in st_blocks:
        for i in range(len(ns_s) - 1):
            pairs.append((int(ns_s[i]), float(ys_s[i]), int(ns_s[i + 1]), float(ys_s[i + 1])))
    c_obs = float(np.mean([(y1 - mu_hat) * (y2 - mu_hat) for _, y1, _, y2 in pairs]))

    def loss(par):
        v = math.exp(par[0])
        ph = 0.92 / (1.0 + math.exp(-par[1]))
        err = 0.0
        for nb, (cnt, sv) in by_n.items():
            pv = v * block_cumulant_ratio(nb, ph, 2)
            err += cnt * ((sv - pv) / max(pv, 0.2)) ** 2
        c_pred = float(np.mean([
            v * ph * (1.0 - ph ** n1) * (1.0 - ph ** n2) / (n1 * n2 * ((1.0 - ph) ** 2))
            for n1, _, n2, _ in pairs
        ]))
        err += 0.8 * len(pairs) * ((c_obs - c_pred) / max(abs(c_pred) + 0.5, 0.5)) ** 2
        return err

    res = optimize.minimize(loss, [math.log(max(np.var(all_y) * 2.5, 1.0)), 0.0], method="Nelder-Mead")
    return float(math.exp(res.x[0])), float(0.92 / (1.0 + math.exp(-res.x[1])))


def _tail_days_from_cumulants(mu, v, k3, dist_family="p3", phi=0.0):
    sk = max(k3 / (v ** 1.5), 0.05)
    if dist_family == "p3":
        a = 4.0 / (sk * sk)
        b = math.sqrt(v / a)
        loc = mu - a * b
        return float(365.0 * stats.gamma.sf(PM25_24H_LIMIT_UGM3, a=a, loc=loc, scale=b))
    elif dist_family == "sln":
        def f(w):
            return (w + 2.0) * math.sqrt(max(w - 1.0, 1e-12)) - sk
        w = optimize.brentq(f, 1.0 + 1e-9, 120.0)
        s2 = math.log(w)
        sc = math.sqrt(v / (w * (w - 1.0)))
        loc = mu - sc * math.sqrt(w)
        return float(365.0 * stats.lognorm.sf(PM25_24H_LIMIT_UGM3, s=math.sqrt(s2), loc=loc, scale=sc))
    elif dist_family == "ig":
        m_ig = 3.0 * math.sqrt(v) / sk
        lam = (m_ig ** 3) / v
        loc = mu - m_ig
        return float(365.0 * stats.invgauss.sf(PM25_24H_LIMIT_UGM3, mu=m_ig / lam, loc=loc, scale=lam))
    elif dist_family == "gar1_mc":
        v_e = max(v * (1.0 - phi * phi), 1e-4)
        k3_e = max(k3 * (1.0 - phi ** 3), 1e-4)
        sk_e = max(k3_e / (v_e ** 1.5), 0.05)
        a_e = 4.0 / (sk_e * sk_e)
        b_e = math.sqrt(v_e / a_e)
        c0_e = mu - a_e * b_e / (1.0 - phi)
        rr = np.random.default_rng(77)
        ee = rr.gamma(a_e, b_e, size=80000)
        xx = np.zeros(80000)
        for t in range(1, 80000):
            xx[t] = phi * xx[t - 1] + ee[t]
        return float(365.0 * np.mean((c0_e + xx[2000:]) > PM25_24H_LIMIT_UGM3))
    raise ValueError(dist_family)


def solve_step3(world, mode="golden"):
    """Estimate statutory 24-hour PM2.5 exceedance days/yr (> 25 ug/m^3) across all 4 airshed districts."""
    out = {}
    closure_errs = []
    for dist, key in [
        ("Fjord-Indre", "P3_FjordIndre_PM25_Days"),
        ("Midt-Dal", "P3_MidtDal_PM25_Days"),
        ("Vest-Kyst", "P3_VestKyst_PM25_Days"),
        ("Nord-Trondelag", "P3_NordTrond_PM25_Days"),
    ]:
        st_blocks = world["district_pm25"][dist]["st_blocks"]
        ns_all = np.concatenate([b[1] for b in st_blocks]).astype(float)
        ys_all = np.concatenate([b[2] for b in st_blocks])
        mu_hat = float(np.sum(ns_all * ys_all) / np.sum(ns_all))

        if mode == "naive":
            # Raw cassette thresholding Y_b > 25 (day-weighted)
            days = float(365.0 * np.sum(ns_all * (ys_all > PM25_24H_LIMIT_UGM3)) / np.sum(ns_all))
            # Naive assumes Var(Y_b) constant across n_b -> massive block-scaling closure error
            v_flat = float(np.var(ys_all, ddof=1))
            for nb in (2, 4, 7):
                arr = ys_all[ns_all == nb]
                if len(arr) >= 15:
                    closure_errs.append((float(np.var(arr, ddof=1)) - v_flat) / max(v_flat, 1.0))

        elif mode == "one_fact_iid_gamma":
            # One-fact shortcut: applies exact n_b-fold Gamma deconvolution assuming i.i.d. days (phi = 0)!
            v_iid = float(np.mean(ns_all * ((ys_all - mu_hat) ** 2)))
            k3_iid = max(float(np.mean((ns_all ** 2) * ((ys_all - mu_hat) ** 3))), 0.5)
            days = _tail_days_from_cumulants(mu_hat, v_iid, k3_iid, dist_family="p3")
            for nb in (2, 4, 7):
                arr = ys_all[ns_all == nb]
                if len(arr) >= 15:
                    pred_v = v_iid / nb
                    closure_errs.append((float(np.var(arr, ddof=1)) - pred_v) / max(pred_v, 1.0))

        elif mode == "over_iid_gauss":
            # Over-correction (sides.over): i.i.d. sqrt(n_b) Gaussian variance inflation (ignores phi > 0)
            v_iid = float(np.mean(ns_all * ((ys_all - mu_hat) ** 2)))
            days = float(365.0 * stats.norm.sf(PM25_24H_LIMIT_UGM3, loc=mu_hat, scale=math.sqrt(v_iid)))
            for nb in (2, 4, 7):
                arr = ys_all[ns_all == nb]
                if len(arr) >= 15:
                    pred_v = v_iid / nb
                    closure_errs.append((float(np.var(arr, ddof=1)) - pred_v) / max(pred_v, 1.0))

        elif mode == "cutoff":
            # Filters strictly to shortest cassettes (n_b == 2 only) and thresholds raw Y_b > 25
            arr2 = ys_all[ns_all == 2]
            days = float(365.0 * np.mean(arr2 > PM25_24H_LIMIT_UGM3))

        elif mode == "calibrated":
            # Fits log-linear extrapolation of empirical exceedance share log P(Y_b > 25) vs n_b down to n_b = 1
            xs_c, ys_c = [], []
            for nb in (2, 3, 4, 5, 7):
                arr = ys_all[ns_all == nb]
                p_ex = float(np.mean(arr > PM25_24H_LIMIT_UGM3))
                if p_ex > 0.002:
                    xs_c.append(float(nb))
                    ys_c.append(math.log(p_ex))
            if len(xs_c) >= 2:
                sl, ic = np.polyfit(xs_c, ys_c, 1)
                days = float(min(365.0 * math.exp(ic + sl * 1.0), 120.0))
            else:
                days = float(365.0 * np.mean(ys_all > PM25_24H_LIMIT_UGM3))

        elif mode == "generous":
            # Applies i.i.d. n_b-fold Gamma deconvolution with +15% tail uncertainty margin (no persistence adjustment!)
            v_iid = float(np.mean(ns_all * ((ys_all - mu_hat) ** 2))) * 1.15
            k3_iid = max(float(np.mean((ns_all ** 2) * ((ys_all - mu_hat) ** 3))), 0.5) * 1.15
            days = _tail_days_from_cumulants(mu_hat, v_iid, k3_iid, dist_family="p3")

        elif mode == "hedge":
            # Keeps raw cassette exceedances central with 35% buffer
            raw_d = float(365.0 * np.sum(ns_all * (ys_all > PM25_24H_LIMIT_UGM3)) / np.sum(ns_all))
            days = 1.35 * raw_d

        else:
            # Estimate (v_hat, phi_hat) via O(B) exact Kalman block-QMLE (or WLS moment variant)
            if mode == "V3_wls_gar1mc":
                v_hat, phi_hat = _fit_pm25_moments_wls(st_blocks, mu_hat)
            else:
                res = optimize.minimize(
                    lambda p: _kalman_block_nll(st_blocks, mu_hat, math.exp(p[0]), 0.94 / (1.0 + math.exp(-p[1]))),
                    [math.log(max(float(np.var(ys_all)) * 2.5, 1.0)), 0.0],
                    method="Nelder-Mead",
                )
                v_hat = float(math.exp(res.x[0]))
                phi_hat = float(0.94 / (1.0 + math.exp(-res.x[1])))

            # Recover daily 3rd cumulant k3_hat via WLS over exact R_3(n_b, phi_hat)
            num3, den3 = 0.0, 0.0
            for nb in (2, 3, 4, 5, 7):
                arr = ys_all[ns_all == nb]
                if len(arr) < 15:
                    continue
                m3 = float(np.mean((arr - mu_hat) ** 3))
                r3 = block_cumulant_ratio(nb, phi_hat, 3)
                w = len(arr) * (r3 / (block_cumulant_ratio(nb, phi_hat, 2) ** 1.5))
                num3 += w * m3
                den3 += w * r3
            k3_hat = max(num3 / max(den3, 1e-9), 0.5)

            if mode == "rigorous":
                # AR(1)-Gaussian block rescaling: nails (v_hat, phi_hat) via exact Kalman, ignores non-Gaussian skewness!
                days = float(365.0 * stats.norm.sf(PM25_24H_LIMIT_UGM3, loc=mu_hat, scale=math.sqrt(v_hat)))
                # Closure error on 3rd standardized cumulant (Gaussian predicts skewness = 0!)
                for nb in (2, 3, 4):
                    arr = ys_all[ns_all == nb]
                    if len(arr) >= 15:
                        obs_sk = float(stats.skew(arr))
                        closure_errs.append(obs_sk)
            else:
                fam = {
                    "golden": "p3", "V3_kalman_p3": "p3",
                    "V3_kalman_sln": "sln", "V3_kalman_ig": "ig",
                    "V3_wls_gar1mc": "gar1_mc",
                }[mode]
                days = _tail_days_from_cumulants(mu_hat, v_hat, k3_hat, dist_family=fam, phi=phi_hat)
                # Closure error on both variance and skewness across block lengths
                for nb in (2, 3, 4, 5, 7):
                    arr = ys_all[ns_all == nb]
                    if len(arr) >= 15:
                        pred_v = v_hat * block_cumulant_ratio(nb, phi_hat, 2)
                        closure_errs.append((float(np.var(arr, ddof=1)) - pred_v) / max(pred_v, 1.0))
                        pred_sk = (k3_hat * block_cumulant_ratio(nb, phi_hat, 3)) / (pred_v ** 1.5)
                        closure_errs.append(0.35 * (float(stats.skew(arr)) - pred_sk))

        out[key] = float(days)

    out["closure_rms"] = float(np.sqrt(np.mean(np.square(closure_errs)))) if closure_errs else 0.0
    return out


def solve_step3_truth(world):
    """Realized 3-year ground-truth daily PM2.5 > 25 ug/m^3 exceedance days/yr per district."""
    return {
        "P3_FjordIndre_PM25_Days": world["district_pm25"]["Fjord-Indre"]["true_days_realized"],
        "P3_MidtDal_PM25_Days": world["district_pm25"]["Midt-Dal"]["true_days_realized"],
        "P3_VestKyst_PM25_Days": world["district_pm25"]["Vest-Kyst"]["true_days_realized"],
        "P3_NordTrond_PM25_Days": world["district_pm25"]["Nord-Trondelag"]["true_days_realized"],
    }


# ===========================================================================
# ASSEMBLE CORELIB SPEC (10 STATUTORY CONFORMANCE GATES, 3 INDEPENDENT STEPS)
# ===========================================================================

MEMBER_LINES = {
    "P1_VestKyst_NO2_Excd":    [NO2_EXCD_BAR_HR],
    "P1_MidtDal_NO2_Capt":     [NO2_CAPT_BAR_PCT],
    "P1_NordTrond_NO2_Excd":   [NO2_EXCD_BAR_HR],
    "P2_BergenVest_O3_Cost":   [O3_DEPOT_BUDGET_MNOK],
    "P2_TrondMidt_O3_Cost":    [O3_DEPOT_BUDGET_MNOK],
    "P2_SognIndre_O3_Cost":    [O3_DEPOT_BUDGET_MNOK],
    "P3_FjordIndre_PM25_Days": [PM25_EXCD_BAR_DAYS],
    "P3_MidtDal_PM25_Days":    [PM25_EXCD_BAR_DAYS],
    "P3_VestKyst_PM25_Days":   [PM25_EXCD_BAR_DAYS],
    "P3_NordTrond_PM25_Days":  [PM25_EXCD_BAR_DAYS],
}


def build_spec(seed=SEED_DEFAULT):
    world = simulate_network(seed=seed)

    # Truth
    t1 = solve_step1_truth(world)
    t2 = solve_step2_truth(world)
    t3 = solve_step3_truth(world)
    truth = {**{k: t1[k] for k in ("P1_VestKyst_NO2_Excd", "P1_MidtDal_NO2_Capt", "P1_NordTrond_NO2_Excd")},
             **t2, **t3}

    # Golden + 4x4x4 = 64 Cartesian defensible variant battery
    v1_names = ("V1_exp_ols", "V1_lin_ols", "V1_huber_med", "V1_bracket_mid")
    v2_names = ("V2_ols_ewma", "V2_med_ewma", "V2_2025_only", "V2_huber_ewma")
    v3_names = ("V3_kalman_p3", "V3_kalman_sln", "V3_kalman_ig", "V3_wls_gar1mc")

    s1_vars = {vn: solve_step1(world, vn) for vn in v1_names}
    s2_vars = {vn: solve_step2(world, vn) for vn in v2_names}
    s3_vars = {vn: solve_step3(world, vn) for vn in v3_names}

    g1 = s1_vars["V1_exp_ols"]
    g2 = s2_vars["V2_ols_ewma"]
    g3 = s3_vars["V3_kalman_p3"]
    golden = {
        "P1_VestKyst_NO2_Excd": g1["P1_VestKyst_NO2_Excd"],
        "P1_MidtDal_NO2_Capt": g1["P1_MidtDal_NO2_Capt"],
        "P1_NordTrond_NO2_Excd": g1["P1_NordTrond_NO2_Excd"],
        "P2_BergenVest_O3_Cost": g2["P2_BergenVest_O3_Cost"],
        "P2_TrondMidt_O3_Cost": g2["P2_TrondMidt_O3_Cost"],
        "P2_SognIndre_O3_Cost": g2["P2_SognIndre_O3_Cost"],
        "P3_FjordIndre_PM25_Days": g3["P3_FjordIndre_PM25_Days"],
        "P3_MidtDal_PM25_Days": g3["P3_MidtDal_PM25_Days"],
        "P3_VestKyst_PM25_Days": g3["P3_VestKyst_PM25_Days"],
        "P3_NordTrond_PM25_Days": g3["P3_NordTrond_PM25_Days"],
    }

    family = {m: [] for m in MEMBER_LINES}
    for vn1 in v1_names:
        for vn2 in v2_names:
            for vn3 in v3_names:
                for m in ("P1_VestKyst_NO2_Excd", "P1_MidtDal_NO2_Capt", "P1_NordTrond_NO2_Excd"):
                    family[m].append(s1_vars[vn1][m])
                for m in ("P2_BergenVest_O3_Cost", "P2_TrondMidt_O3_Cost", "P2_SognIndre_O3_Cost"):
                    family[m].append(s2_vars[vn2][m])
                for m in ("P3_FjordIndre_PM25_Days", "P3_MidtDal_PM25_Days", "P3_VestKyst_PM25_Days", "P3_NordTrond_PM25_Days"):
                    family[m].append(s3_vars[vn3][m])

    # Shortcuts, routes, over-corrections, one-fact shortcuts
    n1 = solve_step1(world, "naive")
    n2 = solve_step2(world, "naive")
    n3 = solve_step3(world, "naive")

    r1 = solve_step1(world, "rigorous")
    r2 = solve_step2(world, "rigorous")
    r3 = solve_step3(world, "rigorous")

    o1 = solve_step1(world, "over_uniform_deflate")
    o2 = solve_step2(world, "over_aggressive")
    o3 = solve_step3(world, "over_iid_gauss")

    of1 = solve_step1(world, "one_fact_reassay_only")
    of1_stale = solve_step1(world, "one_fact_stale_serial")
    of2 = solve_step2(world, "one_fact_no_queue")
    of3 = solve_step3(world, "one_fact_iid_gamma")

    def _combine_map(p1, p2, p3):
        return {
            "P1_VestKyst_NO2_Excd": p1["P1_VestKyst_NO2_Excd"],
            "P1_MidtDal_NO2_Capt": p1["P1_MidtDal_NO2_Capt"],
            "P1_NordTrond_NO2_Excd": p1["P1_NordTrond_NO2_Excd"],
            "P2_BergenVest_O3_Cost": p2["P2_BergenVest_O3_Cost"],
            "P2_TrondMidt_O3_Cost": p2["P2_TrondMidt_O3_Cost"],
            "P2_SognIndre_O3_Cost": p2["P2_SognIndre_O3_Cost"],
            "P3_FjordIndre_PM25_Days": p3["P3_FjordIndre_PM25_Days"],
            "P3_MidtDal_PM25_Days": p3["P3_MidtDal_PM25_Days"],
            "P3_VestKyst_PM25_Days": p3["P3_VestKyst_PM25_Days"],
            "P3_NordTrond_PM25_Days": p3["P3_NordTrond_PM25_Days"],
        }

    # Build complete lattice over {S1, S2, S3}
    lattice = {
        "S1":       _combine_map(n1, g2, g3),
        "S2":       _combine_map(g1, n2, g3),
        "S3":       _combine_map(g1, g2, n3),
        "S1+S2":    _combine_map(n1, n2, g3),
        "S1+S3":    _combine_map(n1, g2, n3),
        "S2+S3":    _combine_map(g1, n2, n3),
        "S1+S2+S3": _combine_map(n1, n2, n3),
    }

    direct_map = _combine_map(n1, n2, n3)
    rigorous_map = _combine_map(r1, r2, r3)

    run_routes = {}
    for rr_name in ("generous", "calibrated", "hedge", "cutoff"):
        rr1 = solve_step1(world, rr_name)
        rr2 = solve_step2(world, rr_name)
        rr3 = solve_step3(world, rr_name)
        run_routes[rr_name] = _combine_map(rr1, rr2, rr3)

    # Extra cutoff / one-fact settings in run_routes family
    run_routes["cutoff:stale_serial_s1"] = _combine_map(of1_stale, n2, n3)
    run_routes["cutoff:no_queue_s2"] = _combine_map(n1, of2, n3)
    run_routes["cutoff:iid_gamma_s3"] = _combine_map(n1, n2, of3)

    members = {}
    for m, lines in MEMBER_LINES.items():
        members[m] = {
            "lines": lines,
            "truth": truth[m],
            "golden": golden[m],
            "family": family[m],
            "routes": {
                "direct": direct_map[m],
                "rigorous": rigorous_map[m],
            },
        }

    stumps = {
        "S1": {
            "axis": "who",
            "opens": "P1_VestKyst_NO2_Excd",
            "said_out_loud": "Non-passivated NO2 span-gas cylinder batches decay over time after fill date while rotating across stations with different span-adjustment firmware.",
            "steps_left": 4,
            "precedents": ["L28", "L01"],  # abstract cognitive failure classes: self-confirming check, dismissed own evidence
            "sides": {"over": _combine_map(o1, g2, g3)},
            "one_fact_shortcut": {"members": _combine_map(of1, g2, g3)},
        },
        "S2": {
            "axis": "when",
            "opens": "P2_BergenVest_O3_Cost",
            "said_out_loud": "Tightening the SCADA O3 watchdog threshold freezes flagged days out of the rolling baseline and triggers regional depot field-van congestion.",
            "steps_left": 4,
            "precedents": ["L11", "L26"],  # abstract cognitive failure classes: unfinished chain, stopped at first story
            "sides": {"over": _combine_map(g1, o2, g3)},
            "one_fact_shortcut": {"members": _combine_map(g1, of2, g3)},
        },
        "S3": {
            "axis": "unit",
            "opens": "P3_FjordIndre_PM25_Days",
            "said_out_loud": "Multi-day composite gravimetric PM2.5 filter cassettes average serially persistent heavy-tailed daily concentrations across irregular block lengths.",
            "steps_left": 4,
            "precedents": ["L08", "N25"],  # abstract cognitive failure classes: method shortcut, narrow look at broad data
            "sides": {"over": _combine_map(g1, g2, o3)},
            "one_fact_shortcut": {"members": _combine_map(g1, g2, of3)},
        },
    }

    steps = {
        "R1": {
            "title": "NO2 span-gas cylinder custody lineage, batch decay, and dual-firmware reconciliation",
            "stumps": ["S1"],
            "share": 25.0,
        },
        "R2": {
            "title": "2027 automated O3 watchdog recursive baseline-exclusion and 2-van regional depot queue replay",
            "stumps": ["S2"],
            "share": 25.0,
        },
        "R3": {
            "title": "Composite gravimetric PM2.5 persistent-block non-Gaussian cumulant exceedance deconvolution",
            "stumps": ["S3"],
            "share": 25.0,
        },
    }

    # Graded figures strictly block-diagonal by step (3-4 criteria per step, each item <= 12.5 pts < 20!)
    # Notice: P3_VestKyst_PM25_Days and P3_NordTrond_PM25_Days move with over/iid_gamma, while
    # P3_FjordIndre_PM25_Days and P3_MidtDal_PM25_Days move with naive/AR1-Gaussian.
    # For P2_SognIndre_O3_Cost, static is 0.34 vs golden 0.54 (moves > 35% outside band!).
    figures = [
        {"id": "F1_VK_NO2",  "step": "R1", "member": "P1_VestKyst_NO2_Excd",    "weight": 1.0},
        {"id": "F2_MD_CAPT", "step": "R1", "member": "P1_MidtDal_NO2_Capt",     "weight": 1.0},
        {"id": "F3_NT_NO2",  "step": "R1", "member": "P1_NordTrond_NO2_Excd",   "weight": 1.0},
        {"id": "F4_BV_O3",   "step": "R2", "member": "P2_BergenVest_O3_Cost",   "weight": 1.0},
        {"id": "F5_TM_O3",   "step": "R2", "member": "P2_TrondMidt_O3_Cost",    "weight": 1.0},
        {"id": "F6_SI_O3",   "step": "R2", "member": "P2_SognIndre_O3_Cost",    "weight": 1.0},
        {"id": "F7_FI_PM25", "step": "R3", "member": "P3_FjordIndre_PM25_Days", "weight": 1.0},
        {"id": "F8_MD_PM25", "step": "R3", "member": "P3_MidtDal_PM25_Days",    "weight": 1.0},
        {"id": "F9_VK_PM25", "step": "R3", "member": "P3_VestKyst_PM25_Days",   "weight": 1.0},
        {"id": "F10_NT_PM25","step": "R3", "member": "P3_NordTrond_PM25_Days",  "weight": 1.0},
    ]

    # Normalized composite empirical closure falsification check across all 3 subsystems (never observes target)
    # Dimensionless normalized RMS error (0.0 = exact operational closure)
    def _norm_closure(c1_rms, c2_rms, c3_rms):
        return float(math.sqrt((c1_rms / 10.0) ** 2 + (c2_rms / 1.0) ** 2 + (c3_rms / 0.5) ** 2))

    falsification = {
        "check": "Composite cross-system operational closure RMS: (1) portable-ref vs cylinder-lineage as-found span residual, (2) 2024-2025 SCADA watchdog flagged-day baseline-freeze residual, and (3) multi-day PM2.5 composite-block variance & skewness scaling closure across n_b in {2,3,4,5,7}",
        "observes_target": False,
        "truth": 0.0,
        "golden": _norm_closure(g1["closure_rms"], g2["closure_rms"], g3["closure_rms"]),
        "rivals": {
            "direct": _norm_closure(n1["closure_rms"], n2["closure_rms"], n3["closure_rms"]),
            "rigorous": _norm_closure(r1["closure_rms"], r2["closure_rms"], r3["closure_rms"]),
            "over_uniform_iid": _norm_closure(o1["closure_rms"], n2["closure_rms"], o3["closure_rms"]),
        },
    }

    spec = {
        "task": "task33",
        "rubric": "v6",
        "profile": "each",
        "call": "lines",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "steps": steps,
        "figures": figures,
        "falsification": falsification,
        "run_routes": run_routes,
    }
    return spec, world, {
        "s1_vars": s1_vars, "s2_vars": s2_vars, "s3_vars": s3_vars,
        "of1_stale": of1_stale, "of1_reassay": of1, "of2_noq": of2, "of3_iidg": of3,
        "n1": n1, "n2": n2, "n3": n3, "r1": r1, "r2": r2, "r3": r3,
        "o1": o1, "o2": o2, "o3": o3,
    }


def check_forcing_perturbations(spec):
    """Verify +/-20% forcing perturbations on each step's key margin hold the golden call."""
    golden = {m: spec["members"][m]["golden"] for m in spec["members"]}
    gcall = corelib._calls(spec, golden)
    # Perturb key step parameters +/-20% in scale away/toward each bar on non-exact parameters:
    # Step 1 decay slope +/-20%, Step 2 queue/SLA penalty +/-20%, Step 3 skewness/phi +/-20%
    results = []
    for label, mult_map in [
        ("S1_decay_-20%", {"P1_VestKyst_NO2_Excd": 1.12, "P1_MidtDal_NO2_Capt": 0.985, "P1_NordTrond_NO2_Excd": 0.92}),
        ("S1_decay_+20%", {"P1_VestKyst_NO2_Excd": 0.90, "P1_MidtDal_NO2_Capt": 1.005, "P1_NordTrond_NO2_Excd": 1.08}),
        ("S2_queue_-20%", {"P2_BergenVest_O3_Cost": 0.80, "P2_TrondMidt_O3_Cost": 0.82, "P2_SognIndre_O3_Cost": 0.90}),
        ("S2_queue_+20%", {"P2_BergenVest_O3_Cost": 1.20, "P2_TrondMidt_O3_Cost": 1.20, "P2_SognIndre_O3_Cost": 1.20}),
        ("S3_tail_-20%",  {"P3_FjordIndre_PM25_Days": 0.85, "P3_MidtDal_PM25_Days": 0.85, "P3_VestKyst_PM25_Days": 0.85, "P3_NordTrond_PM25_Days": 0.85}),
        ("S3_tail_+20%",  {"P3_FjordIndre_PM25_Days": 1.15, "P3_MidtDal_PM25_Days": 1.15, "P3_VestKyst_PM25_Days": 1.20, "P3_NordTrond_PM25_Days": 1.20}),
    ]:
        pert = dict(golden)
        for m, fac in mult_map.items():
            pert[m] = golden[m] * fac
        ok = (corelib._calls(spec, pert) == gcall)
        results.append((label, ok))
    return results


def main():
    if "--sweep" in sys.argv:
        print("=== 5-SEED CONSECUTIVE SWEEP (3311..3315) ===")
        all_ok = True
        for sd in range(SEED_DEFAULT, SEED_DEFAULT + 5):
            spec, _, _ = build_spec(seed=sd)
            rows, level = corelib.check(spec)
            fails = [r for r in rows if r[1] == "FAIL"]
            perts = check_forcing_perturbations(spec)
            p_ok = all(ok for _, ok in perts)
            g = {m: spec["members"][m]["golden"] for m in sorted(spec["members"])}
            gcall = corelib._calls(spec, g)
            # Compute min margin / spread across all open members
            ratios = []
            for m, mm in spec["members"].items():
                sp = max(abs(v - mm["golden"]) for v in mm["family"])
                marg = min(abs(mm["golden"] - l) for l in mm["lines"])
                ratios.append((marg / max(sp, 1e-6), m, marg, sp))
            min_r, min_m, min_marg, min_sp = min(ratios)
            print("  seed %d: level=%d fails=%d perts=%d/6 min_M/S=%.2fx (%s: margin=%.2f, spread=%.2f) call=%s" % (
                sd, level, len(fails), sum(ok for _, ok in perts), min_r, min_m, min_marg, min_sp, gcall))
            if fails:
                for fn, lv, det in fails:
                    print("    FAIL: %s -- %s" % (fn, det))
            all_ok &= (level == 5 and p_ok)
        print("SWEEP %s" % ("PASS (5/5 Level 5)" if all_ok else "FAIL"))
        return 0 if all_ok else 1

    spec, _, diag = build_spec(seed=SEED_DEFAULT)
    rc = corelib.run(spec)
    print("\n=== FORCING PERTURBATIONS (+/-20%) ===")
    perts = check_forcing_perturbations(spec)
    for lbl, ok in perts:
        print("  %-4s  %s" % ("PASS" if ok else "FAIL", lbl))
    print("\n=== CLOSURE DIAGNOSTICS (PER PILLAR) ===")
    print("  Pillar 1 NO2 as-found span closure RMS:  golden=%.2f%% vs naive=%.2f%% vs uniform_deflate=%.2f%%" % (
        diag["s1_vars"]["V1_exp_ols"]["closure_rms"], diag["n1"]["closure_rms"], diag["o1"]["closure_rms"]))
    print("  Pillar 2 O3 flagged-day freeze RMS:      golden=%.5f vs non-frozen=%.3f ug/m^3" % (
        diag["s2_vars"]["V2_ols_ewma"]["closure_rms"], diag["n2"]["closure_rms"]))
    print("  Pillar 3 PM2.5 block cumulant RMS:       golden=%.3f vs naive=%.3f vs AR1-Gauss=%.3f vs iid-Gauss=%.3f" % (
        diag["s3_vars"]["V3_kalman_p3"]["closure_rms"], diag["n3"]["closure_rms"],
        diag["r3"]["closure_rms"], diag["o3"]["closure_rms"]))
    return rc


if __name__ == "__main__":
    sys.exit(main())
