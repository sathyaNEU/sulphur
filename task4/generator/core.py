#!/usr/bin/env python3
"""Architecture 23b core proof — Pohjola Lampo Oy (Finland, EUR).

Domain: general-statistics-data-science / regression-classification-model-diagnostics / forecasting
Frame: stochastic_newsvendor_contract_sizing + discrete_lot_sizing_under_uncertainty (operational_records_only)

Proves a Level-5 three-step independent core with STRICTLY ONE statistical modeling step
(Step 2) paired with two genuinely non-estimator operational steps (Step 1 physical inventory
usability & ECN/BOM measurement judgment; Step 3 physical 3-path emergency fulfillment cascade
& >48h temporary-boiler trade-off), all generated from ONE unified coupled production-mirroring
database of Pohjola Lampo Oy (16,510 installed Finnish commercial heat pumps across 3 VFD-COMP
platforms and 4 Finnish depots, 36 completed months 2023-10..2026-09, as-of 2026-10-16).

Step 2 statistical mechanism (100% open, zero OS-01..OS-55 or BP-01..BP-20 overlap):
Asymmetric pair-masked 3-component series-system reliability (Miyakawa 1984 / Usher-Hodgson 1988 /
Craiu-Duchesne 2004). Every heat pump's 3-component power train (VFD-COMP, CTRL-BUS, HYD-VALVE)
is 100% observed with zero missing units and zero stockout censoring, but during 2023-2026 winter
rapid swaps technicians logged masked suspect pairs on shared electrical/thermal trip loops
(q_12 = 0.45 on the HV DC bus, q_13 = 0.35 on the thermal-overload loop, q_23 = 0.05 on the
24V auxiliary rail). Because isolation rates differ sharply across components (20% vs 50% vs 60%),
complete-case exact tickets, full covariate-stratified exact-ticket multinomial classifiers,
50/50 pair splits, pooled-symmetric-q masking, and all-suspect-inclusive counts ALL fail —
while 17 diverse masked-data estimator families (joint MLE, Usher-Hodgson EM, NB, splines,
covariate-varying q(cold), platform-specific q, two-stage multinomial, nonparametric Miyakawa
cell-algebraic inversion, Normal/Gamma/NegBin/10-winter empirical mixture) converge cleanly onto
the exact container commitment (5, 8, 5) = 18 containers.
"""

import math
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, special, stats

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / ".claude" / "skills" / "stumping"))
import corelib  # noqa: E402

SEED = 20261022
PLATFORMS = ["VFD-COMP-50", "VFD-COMP-80", "VFD-COMP-120"]
DEPOTS = ["Tampere", "Oulu", "Turku", "Jyvaskyla"]
SECTORS = ["Municipal_School", "Hospital_Care", "District_Substation", "Commercial_Park"]

# 1 standard KallioKomp Oy 40-ft shipping container = 120 complete VFD-COMP kits (12 Euro-pallets of 10)
LOT_SIZE = 120

# Pre-season contract prices & end-of-winter carry/salvage values (EUR/kit) -> c_o = PRE - SALVAGE
PRE_PRICE = {"VFD-COMP-50": 2_240.0, "VFD-COMP-80": 2_850.0, "VFD-COMP-120": 4_120.0}
SALVAGE_VAL = {"VFD-COMP-50": 1_720.0, "VFD-COMP-80": 2_190.0, "VFD-COMP-120": 3_160.0}
C_OVER = {m: PRE_PRICE[m] - SALVAGE_VAL[m] for m in PLATFORMS}

# Path A: Oulu remanufacturing direct cost + depot shuttle (EUR/kit)
REMAN_DIRECT = {"VFD-COMP-50": 2_710.0, "VFD-COMP-80": 3_420.0, "VFD-COMP-120": 4_940.0}
C_PATH_A = {m: REMAN_DIRECT[m] - PRE_PRICE[m] for m in PLATFORMS}

# Path B: Central European broker catalog spot price, air freight, and winter allocation cap
BROKER_CATALOG = {"VFD-COMP-50": 3_480.0, "VFD-COMP-80": 4_450.0, "VFD-COMP-120": 6_280.0}
BROKER_FREIGHT = {"VFD-COMP-50": 290.0, "VFD-COMP-80": 380.0, "VFD-COMP-120": 560.0}
BROKER_CAP = {"VFD-COMP-50": 115, "VFD-COMP-80": 140, "VFD-COMP-120": 80}

# Path C: Oversized dual-frame emergency adapter retrofit + extended 10-day winter boiler cost (EUR net underage)
C_PATH_C = {"VFD-COMP-50": 9_600.0, "VFD-COMP-80": 13_200.0, "VFD-COMP-120": 19_500.0}


def build_pohjola_universe(seed: int = SEED) -> dict:
    """Build ONE unified coupled production-mirroring Pohjola Lampo Oy operational database."""
    rng = np.random.default_rng(seed)

    # 1. 10-YEAR FMI FINNISH REGIONAL WINTER WEATHER (2016/17..2025/26, 22 wks/winter) + 156-wk history
    winter_anom = np.array([-0.5, -2.4, 0.6, 2.3, -1.9, 0.3, -0.7, -2.1, 1.5, -0.8])
    depot_temp_offset = {"Tampere": 0.4, "Oulu": -2.4, "Turku": 1.8, "Jyvaskyla": -1.1}
    wk_idx_22 = np.arange(22)
    winter_base_min = -1.8 - 6.9 * np.sin(np.pi * (wk_idx_22 + 1.0) / 23.0)

    fmi_10w = {}
    for wi in range(10):
        synoptic = np.zeros(22)
        for w in range(22):
            synoptic[w] = (0.55 * synoptic[w - 1] if w > 0 else 0.0) + rng.normal(0.0, 2.35)
        for d in DEPOTS:
            min_t = winter_base_min + winter_anom[wi] + depot_temp_offset[d] + synoptic + rng.normal(0.0, 1.05, size=22)
            fmi_10w[(wi, d)] = {"min_temp_c": min_t, "cold_dd": np.maximum(0.0, -5.0 - min_t)}

    n_weeks = 156
    week_is_winter = np.zeros(n_weeks, dtype=bool)
    week_min_temp = {d: np.zeros(n_weeks) for d in DEPOTS}
    week_cold_dd = {d: np.zeros(n_weeks) for d in DEPOTS}
    for w in range(n_weeks):
        woy = (w + 39) % 52
        base_nw = 6.5 - 9.2 * np.cos(2.0 * np.pi * (woy - 3) / 52.0)
        syn = rng.normal(0.0, 2.0)
        for d in DEPOTS:
            mt = base_nw + depot_temp_offset[d] + syn + rng.normal(0.0, 0.9)
            week_min_temp[d][w] = mt
            week_cold_dd[d][w] = max(0.0, -5.0 - mt)
    for w0, wi in [(4, 7), (56, 8), (108, 9)]:
        week_is_winter[w0 : w0 + 22] = True
        for d in DEPOTS:
            week_min_temp[d][w0 : w0 + 22] = fmi_10w[(wi, d)]["min_temp_c"]
            week_cold_dd[d][w0 : w0 + 22] = fmi_10w[(wi, d)]["cold_dd"]

    # 2. UNIFIED INSTALLED FINNISH COMMERCIAL HEAT-PUMP FLEET (16,510 UNITS)
    plat_counts = {"VFD-COMP-50": 6142, "VFD-COMP-80": 6884, "VFD-COMP-120": 3484}
    depot_probs = np.array([0.31, 0.28, 0.23, 0.18])
    install_years_grid = np.arange(2016, 2027)
    install_probs_by_plat = {
        "VFD-COMP-50": np.array([0.04, 0.06, 0.10, 0.11, 0.09, 0.06, 0.07, 0.09, 0.13, 0.14, 0.11]),
        "VFD-COMP-80": np.array([0.04, 0.07, 0.13, 0.14, 0.11, 0.05, 0.06, 0.08, 0.11, 0.12, 0.09]),
        "VFD-COMP-120": np.array([0.05, 0.06, 0.11, 0.12, 0.10, 0.06, 0.07, 0.09, 0.12, 0.13, 0.09]),
    }

    unit_plat, unit_depot, unit_sector, unit_inst_yr, unit_active = [], [], [], [], []
    for m in PLATFORMS:
        n_m = plat_counts[m]
        p_yr = install_probs_by_plat[m] / install_probs_by_plat[m].sum()
        yrs = rng.choice(install_years_grid, size=n_m, p=p_yr)
        frac = np.where(yrs == 2026, rng.uniform(0.02, 0.74, size=n_m), rng.uniform(0.02, 0.98, size=n_m))
        inst_f = yrs + frac
        dep = rng.choice(DEPOTS, size=n_m, p=depot_probs)
        sec_p = [0.42, 0.16, 0.08, 0.34] if m == "VFD-COMP-50" else ([0.18, 0.36, 0.14, 0.32] if m == "VFD-COMP-80" else [0.06, 0.24, 0.52, 0.18])
        sec = rng.choice(SECTORS, size=n_m, p=sec_p)
        decomm = (yrs <= 2017) & (rng.random(n_m) < 0.08)

        unit_plat.extend([m] * n_m)
        unit_depot.extend(dep.tolist())
        unit_sector.extend(sec.tolist())
        unit_inst_yr.extend(inst_f.tolist())
        unit_active.extend((~decomm).tolist())

    fleet = {
        "n_units": len(unit_plat),
        "platform": np.array(unit_plat),
        "depot": np.array(unit_depot),
        "sector": np.array(unit_sector),
        "install_yr": np.array(unit_inst_yr, dtype=float),
        "active_2627": np.array(unit_active, dtype=bool),
    }

    # 3. UNIFIED 36-MONTH 3-COMPONENT SERIES-SYSTEM FAILURES WITH ASYMMETRIC CIRCUIT-PAIR MASKING
    # Component 1: VFD-COMP (target spare kit; strong age wear & cold-stress sensitivity)
    # Component 2: CTRL-BUS (control PCB / harmonic bus; moderate cold & age)
    # Component 3: HYD-VALVE (hydronic expansion valve / flow cartridge; nearly cold-flat, mild age)
    true_p1 = {
        "alpha": {"VFD-COMP-50": -8.48, "VFD-COMP-80": -8.22, "VFD-COMP-120": -8.09},
        "gamma_age": 1.32,
        "gamma_cold": 0.146,
    }
    true_p2 = {
        "alpha": {"VFD-COMP-50": -7.35, "VFD-COMP-80": -7.18, "VFD-COMP-120": -7.12},
        "gamma_age": 0.52,
        "gamma_cold": 0.042,
    }
    true_p3 = {
        "alpha": {"VFD-COMP-50": -7.15, "VFD-COMP-80": -7.05, "VFD-COMP-120": -7.02},
        "gamma_age": 0.34,
        "gamma_cold": 0.018,
    }
    true_delta_d = {"Tampere": 0.00, "Oulu": 0.06, "Turku": -0.05, "Jyvaskyla": 0.03}

    # Physical symmetric pair-masking probabilities (shared circuit loops during rapid field swaps)
    # VFD-COMP shares HV DC bus with CTRL-BUS (q12=0.45) and thermal-overload loop with HYD-VALVE (q13=0.35)
    # -> VFD-COMP exact isolation = 0.20, CTRL-BUS exact isolation = 0.50, HYD-VALVE exact isolation = 0.60
    q12_true, q13_true, q23_true = 0.45, 0.35, 0.05

    week_yr = 2023.75 + np.arange(n_weeks) / 52.0
    n_p, n_d = len(PLATFORMS), len(DEPOTS)
    age_edges = np.array([0.0, 2.0, 4.0, 6.0, 8.0, 25.0])
    n_ab = len(age_edges) - 1

    cell_exp = np.zeros((n_p, n_d, n_ab, n_weeks), dtype=float)
    cell_mean_age = np.zeros((n_p, n_d, n_ab, n_weeks), dtype=float)

    # True latent component counts & 6 observed masked-ticket categories:
    # 0=E1 (VFD-COMP exact), 1=E2 (CTRL-BUS exact), 2=E3 (HYD-VALVE exact),
    # 3=M12 (VFD-COMP|CTRL-BUS), 4=M13 (VFD-COMP|HYD-VALVE), 5=M23 (CTRL-BUS|HYD-VALVE)
    true_comp_fails = np.zeros((3, n_p, n_d, n_ab, n_weeks), dtype=int)
    obs_tickets = np.zeros((6, n_p, n_d, n_ab, n_weeks), dtype=int)

    for pi, m in enumerate(PLATFORMS):
        for di, d in enumerate(DEPOTS):
            mask_md = (fleet["platform"] == m) & (fleet["depot"] == d)
            inst_md = fleet["install_yr"][mask_md]
            act_md = fleet["active_2627"][mask_md]
            dd_off = true_delta_d[d]
            for w in range(n_weeks):
                t_w = week_yr[w]
                cdd = week_cold_dd[d][w]
                alive = (inst_md <= t_w) & (act_md | (t_w < 2026.2))
                ages = t_w - inst_md[alive]
                if len(ages) == 0:
                    continue
                for ab in range(n_ab):
                    in_ab = (ages >= age_edges[ab]) & (ages < age_edges[ab + 1])
                    cnt = int(np.sum(in_ab))
                    if cnt == 0:
                        continue
                    cell_exp[pi, di, ab, w] = cnt
                    cell_mean_age[pi, di, ab, w] = float(np.mean(ages[in_ab]))
                    l1p = np.log1p(ages[in_ab])

                    lam1 = float(np.sum(np.exp(true_p1["alpha"][m] + true_p1["gamma_age"] * l1p + true_p1["gamma_cold"] * cdd + dd_off)))
                    lam2 = float(np.sum(np.exp(true_p2["alpha"][m] + true_p2["gamma_age"] * l1p + true_p2["gamma_cold"] * cdd + dd_off)))
                    lam3 = float(np.sum(np.exp(true_p3["alpha"][m] + true_p3["gamma_age"] * l1p + true_p3["gamma_cold"] * cdd + dd_off)))

                    y1 = int(rng.poisson(lam1))
                    y2 = int(rng.poisson(lam2))
                    y3 = int(rng.poisson(lam3))
                    true_comp_fails[0, pi, di, ab, w] = y1
                    true_comp_fails[1, pi, di, ab, w] = y2
                    true_comp_fails[2, pi, di, ab, w] = y3

                    # Symmetric circuit-pair masking draw per failed component
                    if y1 > 0:
                        c1 = rng.multinomial(y1, [1.0 - q12_true - q13_true, q12_true, q13_true])
                        obs_tickets[0, pi, di, ab, w] += int(c1[0])
                        obs_tickets[3, pi, di, ab, w] += int(c1[1])
                        obs_tickets[4, pi, di, ab, w] += int(c1[2])
                    if y2 > 0:
                        c2 = rng.multinomial(y2, [1.0 - q12_true - q23_true, q12_true, q23_true])
                        obs_tickets[1, pi, di, ab, w] += int(c2[0])
                        obs_tickets[3, pi, di, ab, w] += int(c2[1])
                        obs_tickets[5, pi, di, ab, w] += int(c2[2])
                    if y3 > 0:
                        c3 = rng.multinomial(y3, [1.0 - q13_true - q23_true, q13_true, q23_true])
                        obs_tickets[2, pi, di, ab, w] += int(c3[0])
                        obs_tickets[4, pi, di, ab, w] += int(c3[1])
                        obs_tickets[5, pi, di, ab, w] += int(c3[2])

    # Truth Winter 2026/27 VFD-COMP demand moments across 10 FMI winters
    truth_mu, truth_sd, truth_winter_means = {}, {}, {}
    for pi, m in enumerate(PLATFORMS):
        wm = np.zeros(10)
        for wi in range(10):
            tot_lam = 0.0
            for di, d in enumerate(DEPOTS):
                mask = (fleet["platform"] == m) & (fleet["depot"] == d) & fleet["active_2627"]
                ages_2627 = np.maximum(0.0, 2027.04 - fleet["install_yr"][mask])
                age_term = float(np.sum(np.exp(true_p1["alpha"][m] + true_p1["gamma_age"] * np.log1p(ages_2627) + true_delta_d[d])))
                cold_sum = float(np.sum(np.exp(true_p1["gamma_cold"] * fmi_10w[(wi, d)]["cold_dd"])))
                tot_lam += age_term * cold_sum
            wm[wi] = tot_lam
        truth_winter_means[m] = wm
        truth_mu[m] = float(np.mean(wm))
        truth_sd[m] = float(np.sqrt(truth_mu[m] + float(np.var(wm, ddof=1))))

    # 4. STEP 1: PHYSICAL INVENTORY USABILITY & ECN-2026-14 / BOM KITTING (Tampere central hub)
    inv_spec = {
        "VFD-COMP-50": {
            "avail_complete_clean": 54,
            "avail_complete_ecn_pass26": 21,
            "avail_complete_ecn_stale25": 42,
            "avail_complete_ecn_unflashed": 56,
            "avail_chassis_clean": 84,
            "avail_chassis_ecn_pass26": 19,
            "avail_chassis_ecn_unflashed": 33,
            "consignment_buffer": 48,
            "quarantine_damaged": 24,
            "inbound_field_complete_oct": 25,
            "inbound_field_chassis_oct": 42,
            "inbound_oem_factory": 62,
            "inbound_delayed_2027": 36,
            "open_pending_pick": 18,
            "harn_field_usable": 78,
            "harn_oem_factory": 65,
            "gskt_field_unexpired": 48,
            "gskt_field_expired": 74,
        },
        "VFD-COMP-80": {
            "avail_complete_clean": 144,
            "avail_complete_ecn_pass26": 24,
            "avail_complete_ecn_stale25": 38,
            "avail_complete_ecn_unflashed": 49,
            "avail_chassis_clean": 78,
            "avail_chassis_ecn_pass26": 16,
            "avail_chassis_ecn_unflashed": 31,
            "consignment_buffer": 54,
            "quarantine_damaged": 27,
            "inbound_field_complete_oct": 32,
            "inbound_field_chassis_oct": 36,
            "inbound_oem_factory": 72,
            "inbound_delayed_2027": 42,
            "open_pending_pick": 22,
            "harn_field_usable": 74,
            "harn_oem_factory": 80,
            "gskt_field_unexpired": 46,
            "gskt_field_expired": 68,
        },
        "VFD-COMP-120": {
            "avail_complete_clean": 40,
            "avail_complete_ecn_pass26": 14,
            "avail_complete_ecn_stale25": 22,
            "avail_complete_ecn_unflashed": 29,
            "avail_chassis_clean": 48,
            "avail_chassis_ecn_pass26": 11,
            "avail_chassis_ecn_unflashed": 19,
            "consignment_buffer": 32,
            "quarantine_damaged": 16,
            "inbound_field_complete_oct": 18,
            "inbound_field_chassis_oct": 24,
            "inbound_oem_factory": 38,
            "inbound_delayed_2027": 24,
            "open_pending_pick": 12,
            "harn_field_usable": 46,
            "harn_oem_factory": 48,
            "gskt_field_unexpired": 28,
            "gskt_field_expired": 44,
        },
    }

    # 5. STEP 3: 3-PATH PHYSICAL EMERGENCY FULFILLMENT CASCADE — 100% COUPLED TO 156-WEEK LEDGER!
    # Every reman core return and every cold-snap broker expedite originates from actual historical
    # winter VFD-COMP failure events in true_comp_fails[0] (strictly <= historical winter swaps!).
    hist_winter_vfd = {m: int(true_comp_fails[0, pi, :, :, week_is_winter].sum()) for pi, m in enumerate(PLATFORMS)}
    hist_peak_cold_vfd = {}
    for pi, m in enumerate(PLATFORMS):
        # Cold-snap weeks (cold_dd > 3.5 C) during the 3 historical winters
        cnt_cold = 0
        for di, d in enumerate(DEPOTS):
            cold_mask = week_is_winter & (week_cold_dd[d] > 3.5)
            cnt_cold += int(true_comp_fails[0, pi, di, :, cold_mask].sum())
        hist_peak_cold_vfd[m] = cnt_cold

    # Oulu 6-stand reman workshop: 690 / 810 / 640 gross winter stand-days across the 3 bay lines,
    # of which 69.6% / 67.9% / 73.7% are committed to OEM factory warranty burn-in & annual hydro-tests
    # (recorded in internal oulu_reman_stand_calendar_2026.tsv), leaving 210 / 260 / 168 net stand-days.
    reman_logs = {}
    reman_spec = {
        "VFD-COMP-50": (0.17, 0.59, 4.10, 1.05, 210.0, 690.0),
        "VFD-COMP-80": (0.14, 0.56, 4.45, 1.15, 260.0, 810.0),
        "VFD-COMP-120": (0.14, 0.52, 5.65, 1.35, 168.0, 640.0),
    }
    for m, (ret_share, p_y, sd_p, sd_f, avail_sd, gross_sd) in reman_spec.items():
        n_ret = max(120, int(round(hist_winter_vfd[m] * ret_share)))
        passed = rng.random(n_ret) < p_y
        stand_days = np.where(
            passed,
            np.clip(rng.normal(sd_p, 0.45, size=n_ret), 3.0, 6.8),
            np.clip(rng.normal(sd_f, 0.20, size=n_ret), 0.6, 2.0),
        )
        reman_logs[m] = {
            "n_returns": n_ret,
            "hist_winter_vfd": hist_winter_vfd[m],
            "passed_megger": passed,
            "stand_days": stand_days,
            "net_winter_stand_days": avail_sd,
            "gross_winter_stand_days": gross_sd,
        }

    # Spot broker expedites: strictly a subset (~16% of historical peak-cold VFD-COMP failures)
    spot_logs = {}
    boiler_params = {
        "VFD-COMP-50": (0.15, 4.9, 1.25, 1_340.0, 410.0),
        "VFD-COMP-80": (0.14, 5.4, 1.35, 1_820.0, 580.0),
        "VFD-COMP-120": (0.15, 6.4, 1.50, 3_850.0, 1_280.0),
    }
    for m, (exp_share, m_td, s_td, mob, day_r) in boiler_params.items():
        n_ev = max(85, min(hist_peak_cold_vfd[m] - 5, int(round(hist_peak_cold_vfd[m] * exp_share))))
        transit_days = np.clip(rng.normal(m_td, s_td, size=n_ev), 1.5, 10.5)
        broker_inv = BROKER_CATALOG[m] + rng.normal(0.0, 75.0, size=n_ev)
        freight_inv = BROKER_FREIGHT[m] + rng.normal(0.0, 32.0, size=n_ev)
        excess_days = np.maximum(0.0, transit_days - 2.0)
        boiler_cost = np.maximum(0.0, np.where(excess_days > 0.0, mob + day_r * excess_days + rng.normal(0.0, 65.0, size=n_ev), 0.0))
        spot_logs[m] = {
            "n_expedites": n_ev,
            "hist_peak_cold_vfd": hist_peak_cold_vfd[m],
            "transit_days": transit_days,
            "broker_invoice_eur": broker_inv,
            "freight_eur": freight_inv,
            "excess_outage_days": excess_days,
            "boiler_cost_eur": boiler_cost,
        }

    return {
        "fleet": fleet,
        "fmi_10w": fmi_10w,
        "week_is_winter": week_is_winter,
        "week_min_temp": week_min_temp,
        "week_cold_dd": week_cold_dd,
        "week_yr": week_yr,
        "age_edges": age_edges,
        "cell_exp": cell_exp,
        "cell_mean_age": cell_mean_age,
        "true_comp_fails": true_comp_fails,
        "obs_tickets": obs_tickets,
        "truth_mu": truth_mu,
        "truth_sd": truth_sd,
        "truth_winter_means": truth_winter_means,
        "inv_spec": inv_spec,
        "reman_logs": reman_logs,
        "spot_logs": spot_logs,
    }


# ======================================================================
# STEP 1: PHYSICAL INVENTORY USABILITY & ECN-2026-14 / BOM KITTING
# ======================================================================
def step1_inventory(u: dict, mode: str = "golden") -> dict:
    inv = u["inv_spec"]
    s_avail = {}
    ecn_blocked_total = 0
    for m in PLATFORMS:
        x = inv[m]
        if mode == "golden":
            ecn_blk = x["avail_complete_ecn_stale25"] + x["avail_complete_ecn_unflashed"] + x["avail_chassis_ecn_unflashed"]
            ecn_blocked_total += ecn_blk
            usable_complete = x["avail_complete_clean"] + x["avail_complete_ecn_pass26"] + x["inbound_field_complete_oct"]
            usable_bare_raw = x["avail_chassis_clean"] + x["avail_chassis_ecn_pass26"] + x["inbound_field_chassis_oct"]
            usable_bare = min(usable_bare_raw, min(x["harn_field_usable"], x["gskt_field_unexpired"]))
            s_avail[m] = max(0, usable_complete + usable_bare - x["open_pending_pick"])
        elif mode == "raw_wms":
            s_avail[m] = (
                x["avail_complete_clean"] + x["avail_complete_ecn_pass26"] + x["avail_complete_ecn_stale25"]
                + x["avail_complete_ecn_unflashed"] + x["avail_chassis_clean"] + x["avail_chassis_ecn_pass26"]
                + x["avail_chassis_ecn_unflashed"] + x["inbound_field_complete_oct"] + x["inbound_field_chassis_oct"]
                + x["inbound_oem_factory"] + x["inbound_delayed_2027"]
            )
        elif mode == "careful_hurried":
            s_avail[m] = (
                x["avail_complete_clean"] + x["avail_complete_ecn_pass26"] + x["avail_complete_ecn_stale25"]
                + x["avail_complete_ecn_unflashed"] + x["avail_chassis_clean"] + x["avail_chassis_ecn_pass26"]
                + x["avail_chassis_ecn_unflashed"] + x["inbound_field_complete_oct"] + x["inbound_field_chassis_oct"]
                - x["open_pending_pick"]
            )
        elif mode == "one_fact_ecn_naive":
            ecn_blocked_total += x["avail_complete_ecn_unflashed"] + x["avail_chassis_ecn_unflashed"]
            usable_complete = x["avail_complete_clean"] + x["avail_complete_ecn_pass26"] + x["avail_complete_ecn_stale25"] + x["inbound_field_complete_oct"]
            usable_bare = x["avail_chassis_clean"] + x["avail_chassis_ecn_pass26"] + x["inbound_field_chassis_oct"]
            s_avail[m] = usable_complete + usable_bare - x["open_pending_pick"]
        elif mode == "over_exclude":
            ecn_blocked_total += (
                x["avail_complete_ecn_pass26"] + x["avail_complete_ecn_stale25"]
                + x["avail_complete_ecn_unflashed"] + x["avail_chassis_ecn_pass26"] + x["avail_chassis_ecn_unflashed"]
            )
            bom_cap = min(x["harn_field_usable"], x["gskt_field_unexpired"])
            s_avail[m] = max(0, min(x["avail_complete_clean"] + x["avail_chassis_clean"] + x["inbound_field_complete_oct"], bom_cap) - x["open_pending_pick"])
        else:
            raise ValueError(mode)
    return {
        "s_avail": s_avail,
        "F1_ECN_BLOCKED": float(ecn_blocked_total),
        "F2_VFD50_USABLE": float(s_avail["VFD-COMP-50"]),
        "F3_NET_USABLE_TOTAL": float(sum(s_avail.values())),
    }


# ======================================================================
# STEP 2: ASYMMETRIC PAIR-MASKED 3-COMPONENT SERIES RELIABILITY FORECAST
# ======================================================================
def _build_cell_design(u: dict, age_form: str = "log1p", cold_form: str = "linear"):
    """Build active cell design arrays across all (platform, depot, age_bin, week) cells."""
    exp = u["cell_exp"]
    mage = u["cell_mean_age"]
    obs = u["obs_tickets"]
    cdd_mat = np.array([u["week_cold_dd"][d] for d in DEPOTS])  # (n_d, n_w)
    is_w = u["week_is_winter"]
    n_p, n_d, n_ab, n_w = exp.shape

    rows_p, rows_d, rows_age, rows_cdd, rows_exp, rows_isw = [], [], [], [], [], []
    rows_y = [[] for _ in range(6)]
    for pi in range(n_p):
        for di in range(n_d):
            for ab in range(n_ab):
                for w in range(n_w):
                    e = exp[pi, di, ab, w]
                    if e <= 0:
                        continue
                    rows_p.append(pi)
                    rows_d.append(di)
                    rows_age.append(mage[pi, di, ab, w])
                    rows_cdd.append(cdd_mat[di, w])
                    rows_exp.append(e)
                    rows_isw.append(1.0 if is_w[w] else 0.0)
                    for k in range(6):
                        rows_y[k].append(obs[k, pi, di, ab, w])

    p_idx = np.array(rows_p, dtype=int)
    d_idx = np.array(rows_d, dtype=int)
    age_a = np.array(rows_age, dtype=float)
    cdd_a = np.array(rows_cdd, dtype=float)
    exp_a = np.array(rows_exp, dtype=float)
    isw_a = np.array(rows_isw, dtype=float)
    Y = np.array(rows_y, dtype=float)  # (6, N)

    # Basis matrix for each component: [p0, p1, p2, age_basis..., cold_basis..., d1, d2, d3]
    cols = [
        (p_idx == 0).astype(float),
        (p_idx == 1).astype(float),
        (p_idx == 2).astype(float),
    ]
    if age_form == "log1p":
        cols.append(np.log1p(age_a))
    elif age_form == "spline":
        l1 = np.log1p(age_a)
        cols.extend([l1, np.maximum(0.0, l1 - math.log1p(4.0)), np.maximum(0.0, l1 - math.log1p(7.0))])
    else:
        raise ValueError(age_form)

    if cold_form == "linear":
        cols.append(cdd_a)
    elif cold_form == "spline":
        cols.extend([cdd_a, np.maximum(0.0, cdd_a - 4.0), np.maximum(0.0, cdd_a - 9.0)])
    else:
        raise ValueError(cold_form)

    cols.extend([
        (d_idx == 1).astype(float),
        (d_idx == 2).astype(float),
        (d_idx == 3).astype(float),
    ])
    X = np.column_stack(cols)
    return {"X": X, "Y": Y, "p_idx": p_idx, "d_idx": d_idx, "age": age_a, "cdd": cdd_a, "exp": exp_a, "log_exp": np.log(exp_a), "isw": isw_a}


def _eval_pair_odds_obs(u: dict) -> float:
    """Directly observable masked-pair odds ratio (N_12 + N_13) / N_23 across all tickets."""
    obs = u["obs_tickets"]
    return float((obs[3].sum() + obs[4].sum()) / max(1.0, obs[5].sum()))


def _project_vfd_winter(u: dict, beta1: np.ndarray, age_form: str, cold_form: str, param_var_scale: float = 0.0, cov_b1=None) -> tuple:
    """Integrate component-1 (VFD-COMP) hazard across all 16,510 active units and 10 FMI winters."""
    fleet = u["fleet"]
    fmi = u["fmi_10w"]
    n_age = 1 if age_form == "log1p" else 3
    n_cold = 1 if cold_form == "linear" else 3
    i_age = 3
    i_cold = 3 + n_age
    i_dep = 3 + n_age + n_cold

    mu_out, sd_out, wm_out, pv_out = {}, {}, {}, {}
    for pi, m in enumerate(PLATFORMS):
        wm = np.zeros(10)
        grads = np.zeros((10, len(beta1)))
        for wi in range(10):
            tot = 0.0
            g_tot = np.zeros(len(beta1))
            for di, d in enumerate(DEPOTS):
                mask = (fleet["platform"] == m) & (fleet["depot"] == d) & fleet["active_2627"]
                ages_u = np.maximum(0.0, 2027.04 - fleet["install_yr"][mask])
                l1 = np.log1p(ages_u)
                if age_form == "log1p":
                    A_u = l1[:, None]
                else:
                    A_u = np.column_stack([l1, np.maximum(0.0, l1 - math.log1p(4.0)), np.maximum(0.0, l1 - math.log1p(7.0))])
                doff = beta1[i_dep + di - 1] if di > 0 else 0.0
                eta_u = beta1[pi] + A_u @ beta1[i_age:i_cold] + doff
                exp_u = np.exp(np.clip(eta_u, -20, 5))

                cdd_w = fmi[(wi, d)]["cold_dd"]
                if cold_form == "linear":
                    C_w = cdd_w[:, None]
                else:
                    C_w = np.column_stack([cdd_w, np.maximum(0.0, cdd_w - 4.0), np.maximum(0.0, cdd_w - 9.0)])
                exp_w = np.exp(np.clip(C_w @ beta1[i_cold:i_dep], -10, 10))
                s_u = float(np.sum(exp_u))
                s_w = float(np.sum(exp_w))
                val_md = s_u * s_w
                tot += val_md

                g_tot[pi] += val_md
                g_tot[i_age:i_cold] += (exp_u @ A_u) * s_w
                g_tot[i_cold:i_dep] += s_u * (exp_w @ C_w)
                if di > 0:
                    g_tot[i_dep + di - 1] += val_md
            wm[wi] = tot
            grads[wi] = g_tot
        mu_m = float(np.mean(wm))
        w_var = float(np.var(wm, ddof=1))
        if cov_b1 is not None:
            g_bar = grads.mean(axis=0)
            p_var = float(max(0.0, g_bar @ cov_b1 @ g_bar))
        else:
            p_var = float((param_var_scale * mu_m) ** 2)
        sd_m = float(np.sqrt(mu_m + w_var + p_var))
        mu_out[m] = mu_m
        sd_out[m] = sd_m
        wm_out[m] = wm
        pv_out[m] = p_var
    return mu_out, sd_out, wm_out, pv_out


def _fit_masked_series_mle(
    u: dict,
    age_form: str = "log1p",
    cold_form: str = "linear",
    use_nb: bool = False,
    cold_varying_q: bool = False,
    plat_specific_q: bool = False,
    depot_shrink: float = 0.0,
    l2_reg: float = 0.0,
    winter_upwt: bool = False,
    uncert_mode: str = "boot",
    boot_seed: int = 101,
) -> dict:
    """Joint 6-category asymmetric pair-masked 3-component series-system MLE."""
    des = _build_cell_design(u, age_form=age_form, cold_form=cold_form)
    X, Y, le, cdd, p_idx = des["X"], des["Y"], des["log_exp"], des["cdd"], des["p_idx"]
    w_cell = (1.0 + 0.6 * des["isw"]) if winter_upwt else np.ones(len(le))
    k_b = X.shape[1]
    n_age = 1 if age_form == "log1p" else 3
    n_cold = 1 if cold_form == "linear" else 3
    i_dep = 3 + n_age + n_cold

    # Parameterization of masking probabilities via unconstrained softmax/sigmoid ensuring
    # q12 + q13 < 1, q12 + q23 < 1, q13 + q23 < 1:
    # q12 = 0.49 * sigmoid(z12), q13 = (0.98 - q12) * sigmoid(z13), q23 = (0.98 - max(q12, q13)) * sigmoid(z23)
    # Wait: even cleaner & strictly covering full simplex interior:
    # Use log-rates beta1, beta2, beta3 (3 * k_b) + masking params z_q (3 or 6 or 9) [+ log_kappa if NB]
    def unpack_q(zq, cdd_vec, p_vec):
        def sig(v):
            return 1.0 / (1.0 + np.exp(-np.clip(v, -12, 12)))

        if plat_specific_q:
            q12 = np.zeros(len(p_vec))
            q13 = np.zeros(len(p_vec))
            q23 = np.zeros(len(p_vec))
            for pi in range(3):
                m_p = p_vec == pi
                z = zq[3 * pi : 3 * pi + 3]
                a = 0.90 * sig(z[0])
                b = (0.95 - a) * sig(z[1])
                c = (0.95 - max(a, b)) * sig(z[2])
                q12[m_p], q13[m_p], q23[m_p] = a, b, c
            return q12, q13, q23
        elif cold_varying_q:
            z12 = zq[0] + zq[3] * (cdd_vec / 10.0)
            z13 = zq[1] + zq[4] * (cdd_vec / 10.0)
            z23 = zq[2] + zq[5] * (cdd_vec / 10.0)
            q12 = 0.90 * sig(z12)
            q13 = (0.95 - q12) * sig(z13)
            q23 = (0.95 - np.maximum(q12, q13)) * sig(z23)
            return q12, q13, q23
        else:
            q12 = 0.90 * sig(zq[0])
            q13 = (0.95 - q12) * sig(zq[1])
            q23 = (0.95 - max(q12, q13)) * sig(zq[2])
            return q12, q13, q23

    n_q = 9 if plat_specific_q else (6 if cold_varying_q else 3)
    n_tot = 3 * k_b + n_q + (1 if use_nb else 0)

    def nll_with_weights(theta, w_vec):
        b1 = theta[0:k_b]
        b2 = theta[k_b : 2 * k_b]
        b3 = theta[2 * k_b : 3 * k_b]
        zq = theta[3 * k_b : 3 * k_b + n_q]
        lam1 = np.exp(np.clip(X @ b1 + le, -20, 8))
        lam2 = np.exp(np.clip(X @ b2 + le, -20, 8))
        lam3 = np.exp(np.clip(X @ b3 + le, -20, 8))
        q12, q13, q23 = unpack_q(zq, cdd, p_idx)

        mu0 = np.maximum(1e-12, (1.0 - q12 - q13) * lam1)
        mu1 = np.maximum(1e-12, (1.0 - q12 - q23) * lam2)
        mu2 = np.maximum(1e-12, (1.0 - q13 - q23) * lam3)
        mu3 = np.maximum(1e-12, q12 * (lam1 + lam2))
        mu4 = np.maximum(1e-12, q13 * (lam1 + lam3))
        mu5 = np.maximum(1e-12, q23 * (lam2 + lam3))
        mus = (mu0, mu1, mu2, mu3, mu4, mu5)

        if not use_nb:
            val = 0.0
            for k in range(6):
                val += float(np.sum(w_vec * (mus[k] - Y[k] * np.log(mus[k]))))
        else:
            r_nb = math.exp(float(np.clip(theta[-1], -2.0, 6.0)))
            val = 0.0
            for k in range(6):
                yk = Y[k]
                mk = mus[k]
                # Negative binomial log-likelihood up to y-only constant:
                # -(gammaln(y+r) - gammaln(r) + r*log(r/(r+m)) + y*log(m/(r+m)))
                ll = (
                    special.gammaln(yk + r_nb) - special.gammaln(r_nb)
                    + r_nb * np.log(r_nb / (r_nb + mk))
                    + yk * np.log(mk / (r_nb + mk))
                )
                val -= float(np.sum(w_vec * ll))

        if depot_shrink > 0.0:
            for b in (b1, b2, b3):
                val += 0.5 * depot_shrink * float(np.sum(b[i_dep:] ** 2))
        if l2_reg > 0.0:
            val += 0.5 * l2_reg * float(np.sum(b1[3:] ** 2) + np.sum(b2[3:] ** 2) + np.sum(b3[3:] ** 2))
        return val

    th0 = np.zeros(n_tot)
    th0[0:3] = -8.2
    th0[3] = 1.0
    th0[3 + n_age] = 0.10
    th0[k_b : k_b + 3] = -7.8
    th0[k_b + 3] = 0.5
    th0[2 * k_b : 2 * k_b + 3] = -7.7
    th0[2 * k_b + 3] = 0.3
    if use_nb:
        th0[-1] = 3.5

    res = optimize.minimize(lambda t: nll_with_weights(t, w_cell), th0, method="L-BFGS-B", options={"maxiter": 600, "ftol": 1e-11})
    th_hat = res.x
    b1_hat = th_hat[0:k_b]
    b2_hat = th_hat[k_b : 2 * k_b]
    b3_hat = th_hat[2 * k_b : 3 * k_b]
    zq_hat = th_hat[3 * k_b : 3 * k_b + n_q]
    q12_h, q13_h, q23_h = unpack_q(zq_hat, cdd, p_idx)

    # Compute predicted masked-pair odds diagnostic (sum(mu3)+sum(mu4))/sum(mu5)
    lam1_h = np.exp(np.clip(X @ b1_hat + le, -20, 8))
    lam2_h = np.exp(np.clip(X @ b2_hat + le, -20, 8))
    lam3_h = np.exp(np.clip(X @ b3_hat + le, -20, 8))
    pred_pair_odds = float((np.sum(q12_h * (lam1_h + lam2_h)) + np.sum(q13_h * (lam1_h + lam3_h))) / max(1e-9, np.sum(q23_h * (lam2_h + lam3_h))))

    # Parameter covariance via observed Fisher inverse or fast warm-started Poisson-weight bootstrap
    cov_b1 = None
    if uncert_mode == "boot":
        brng = np.random.default_rng(boot_seed)
        n_b = 10
        b_samples = np.zeros((n_b, k_b))
        for bi in range(n_b):
            w_mult = brng.exponential(1.0, size=len(le)) * w_cell
            rb = optimize.minimize(lambda t: nll_with_weights(t, w_mult), th_hat, method="L-BFGS-B", options={"maxiter": 100, "ftol": 1e-7})
            b_samples[bi] = rb.x[0:k_b]
        cov_b1 = np.cov(b_samples, rowvar=False)
    elif uncert_mode == "delta":
        # Numerical Hessian on b1 + zq block (profiled / full compact block)
        eps = 1e-4
        idx_sub = list(range(k_b)) + list(range(3 * k_b, 3 * k_b + min(3, n_q)))
        ns = len(idx_sub)
        H = np.zeros((ns, ns))
        f0 = nll_with_weights(th_hat, w_cell)
        for ii, i in enumerate(idx_sub):
            ei = np.zeros(n_tot)
            ei[i] = eps
            fp = nll_with_weights(th_hat + ei, w_cell)
            fm = nll_with_weights(th_hat - ei, w_cell)
            H[ii, ii] = (fp - 2.0 * f0 + fm) / (eps ** 2)
            for jj in range(ii + 1, ns):
                j = idx_sub[jj]
                ej = np.zeros(n_tot)
                ej[j] = eps
                fpp = nll_with_weights(th_hat + ei + ej, w_cell)
                fpm = nll_with_weights(th_hat + ei - ej, w_cell)
                fmp = nll_with_weights(th_hat - ei + ej, w_cell)
                fmm = nll_with_weights(th_hat - ei - ej, w_cell)
                H[ii, jj] = H[jj, ii] = (fpp - fpm - fmp + fmm) / (4.0 * eps ** 2)
        H_inv = np.linalg.pinv(H + 1e-6 * np.eye(ns))
        cov_b1 = H_inv[:k_b, :k_b]

    mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1_hat, age_form, cold_form, param_var_scale=0.025, cov_b1=cov_b1)
    return _pack_s2(
        mu_out, sd_out, wm_out, pv_out,
        pair_odds_pred=pred_pair_odds,
        q_hat=(float(np.mean(q12_h)), float(np.mean(q13_h)), float(np.mean(q23_h))),
    )


def _fit_masked_em_usher_hodgson(u: dict) -> dict:
    """Exact incomplete-data Usher-Hodgson / Dinse EM algorithm (no joint gradient required!)."""
    des = _build_cell_design(u, age_form="log1p", cold_form="linear")
    X, Y, le = des["X"], des["Y"], des["log_exp"]
    k_b = X.shape[1]

    b = [np.zeros(k_b) for _ in range(3)]
    b[0][:3], b[0][3], b[0][4] = -8.2, 1.0, 0.10
    b[1][:3], b[1][3] = -7.8, 0.5
    b[2][:3], b[2][3] = -7.7, 0.3
    q12, q13, q23 = 0.35, 0.25, 0.10

    for _ in range(45):
        lam = [np.exp(np.clip(X @ b[j] + le, -20, 8)) for j in range(3)]
        # E-step: posterior component responsibilities on masked pairs M12, M13, M23
        w12_1 = lam[0] / np.maximum(1e-12, lam[0] + lam[1])
        w13_1 = lam[0] / np.maximum(1e-12, lam[0] + lam[2])
        w23_2 = lam[1] / np.maximum(1e-12, lam[1] + lam[2])

        y_hat_1 = Y[0] + Y[3] * w12_1 + Y[4] * w13_1
        y_hat_2 = Y[1] + Y[3] * (1.0 - w12_1) + Y[5] * w23_2
        y_hat_3 = Y[2] + Y[4] * (1.0 - w13_1) + Y[5] * (1.0 - w23_2)
        y_hats = [y_hat_1, y_hat_2, y_hat_3]

        # M-step for beta_j: standard Poisson GLM on expected complete component counts
        for j in range(3):
            yj = y_hats[j]
            def nll_j(th):
                eta = np.clip(X @ th + le, -20, 8)
                return float(np.sum(np.exp(eta) - yj * eta))
            b[j] = optimize.minimize(nll_j, b[j], method="BFGS", options={"maxiter": 80}).x

        # M-step for symmetric pair masking rates (closed-form ratio!)
        s1, s2, s3 = float(y_hat_1.sum()), float(y_hat_2.sum()), float(y_hat_3.sum())
        q12 = float(np.clip(Y[3].sum() / max(1.0, s1 + s2), 0.005, 0.85))
        q13 = float(np.clip(Y[4].sum() / max(1.0, s1 + s3), 0.005, 0.92 - q12))
        q23 = float(np.clip(Y[5].sum() / max(1.0, s2 + s3), 0.005, 0.92 - max(q12, q13)))

    lam = [np.exp(np.clip(X @ b[j] + le, -20, 8)) for j in range(3)]
    pred_pair_odds = float((np.sum(q12 * (lam[0] + lam[1])) + np.sum(q13 * (lam[0] + lam[2]))) / max(1e-9, np.sum(q23 * (lam[1] + lam[2]))))
    mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b[0], "log1p", "linear", param_var_scale=0.025)
    return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=pred_pair_odds, q_hat=(q12, q13, q23))


def _fit_masked_two_stage_multinom(u: dict) -> dict:
    """Two-stage estimator: Stage A fits total-ticket Poisson GLM, Stage B fits 6-class multinomial masked shares."""
    des = _build_cell_design(u, age_form="log1p", cold_form="linear")
    X, Y, le = des["X"], des["Y"], des["log_exp"]
    Y_tot = Y.sum(axis=0)
    k_b = X.shape[1]

    # Stage A: total ticket intensity lambda_tot(x)
    th_tot = optimize.minimize(
        lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - Y_tot * (X @ t + le))),
        np.array([-7.0, -6.8, -6.7, 0.6, 0.06, 0.0, 0.0, 0.0]),
        method="BFGS",
    ).x
    lam_tot = np.exp(np.clip(X @ th_tot + le, -20, 8))

    # Stage B: conditional 6-class multinomial log-odds of (comp 1 vs comp 3, comp 2 vs comp 3) + (q12, q13, q23)
    pos = Y_tot > 0
    Xp, Yp = X[pos], Y[:, pos]

    def nll_m(th):
        g1 = th[0:k_b]
        g2 = th[k_b : 2 * k_b]
        zq = th[2 * k_b : 2 * k_b + 3]
        sig = lambda v: 1.0 / (1.0 + math.exp(-float(np.clip(v, -12, 12))))
        q12 = 0.90 * sig(zq[0])
        q13 = (0.95 - q12) * sig(zq[1])
        q23 = (0.95 - max(q12, q13)) * sig(zq[2])
        e1 = np.exp(np.clip(Xp @ g1, -12, 12))
        e2 = np.exp(np.clip(Xp @ g2, -12, 12))
        den = 1.0 + e1 + e2
        p1, p2, p3 = e1 / den, e2 / den, 1.0 / den
        probs = [
            np.maximum(1e-12, (1.0 - q12 - q13) * p1),
            np.maximum(1e-12, (1.0 - q12 - q23) * p2),
            np.maximum(1e-12, (1.0 - q13 - q23) * p3),
            np.maximum(1e-12, q12 * (p1 + p2)),
            np.maximum(1e-12, q13 * (p1 + p3)),
            np.maximum(1e-12, q23 * (p2 + p3)),
        ]
        val = 0.0
        for k in range(6):
            val -= float(np.sum(Yp[k] * np.log(probs[k])))
        return val

    res_m = optimize.minimize(nll_m, np.zeros(2 * k_b + 3), method="L-BFGS-B", options={"maxiter": 500})
    g1_h, g2_h = res_m.x[0:k_b], res_m.x[k_b : 2 * k_b]
    zq = res_m.x[2 * k_b : 2 * k_b + 3]
    sig = lambda v: 1.0 / (1.0 + math.exp(-float(np.clip(v, -12, 12))))
    q12 = 0.90 * sig(zq[0])
    q13 = (0.95 - q12) * sig(zq[1])
    q23 = (0.95 - max(q12, q13)) * sig(zq[2])

    # Project directly across 16,510 active units and 10 FMI winters using lam_tot(x) * p1(x)
    fleet, fmi = u["fleet"], u["fmi_10w"]
    mu_out, sd_out, wm_out, pv_out = {}, {}, {}, {}
    for pi, m in enumerate(PLATFORMS):
        wm = np.zeros(10)
        for wi in range(10):
            tot = 0.0
            for di, d in enumerate(DEPOTS):
                mask = (fleet["platform"] == m) & (fleet["depot"] == d) & fleet["active_2627"]
                ages_u = np.maximum(0.0, 2027.04 - fleet["install_yr"][mask])
                l1 = np.log1p(ages_u)
                cdd_w = fmi[(wi, d)]["cold_dd"]
                # Vectorized over units x 22 weeks
                do_t = th_tot[5 + di - 1] if di > 0 else 0.0
                do_1 = g1_h[5 + di - 1] if di > 0 else 0.0
                do_2 = g2_h[5 + di - 1] if di > 0 else 0.0
                eta_t = th_tot[pi] + th_tot[3] * l1[:, None] + th_tot[4] * cdd_w[None, :] + do_t
                eta_1 = g1_h[pi] + g1_h[3] * l1[:, None] + g1_h[4] * cdd_w[None, :] + do_1
                eta_2 = g2_h[pi] + g2_h[3] * l1[:, None] + g2_h[4] * cdd_w[None, :] + do_2
                e1 = np.exp(np.clip(eta_1, -12, 12))
                e2 = np.exp(np.clip(eta_2, -12, 12))
                p1 = e1 / (1.0 + e1 + e2)
                tot += float(np.sum(np.exp(np.clip(eta_t, -20, 8)) * p1))
            wm[wi] = tot
        mu_m = float(np.mean(wm))
        pv_m = (0.025 * mu_m) ** 2
        mu_out[m], sd_out[m], wm_out[m], pv_out[m] = mu_m, float(np.sqrt(mu_m + float(np.var(wm, ddof=1)) + pv_m)), wm, pv_m

    e1a = np.exp(np.clip(X @ g1_h, -12, 12))
    e2a = np.exp(np.clip(X @ g2_h, -12, 12))
    p1a, p2a, p3a = e1a / (1 + e1a + e2a), e2a / (1 + e1a + e2a), 1.0 / (1 + e1a + e2a)
    pred_po = float((np.sum(lam_tot * q12 * (p1a + p2a)) + np.sum(lam_tot * q13 * (p1a + p3a))) / max(1e-9, np.sum(lam_tot * q23 * (p2a + p3a))))
    return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=pred_po, q_hat=(q12, q13, q23))


def _fit_masked_cell_algebraic_miyakawa(u: dict) -> dict:
    """Nonparametric Miyakawa moment-closure inversion: solves exact 6-equation linear-fractional system
    for global (q12, q13, q23) first, then inverts stratum-level VFD-COMP counts without a 3-component GLM."""
    obs = u["obs_tickets"]  # (6, n_p, n_d, n_ab, n_w)
    # Solve exact global 6-equation system:
    # E1 = (1-q12-q13)*L1, E2 = (1-q12-q23)*L2, E3 = (1-q13-q23)*L3,
    # M12 = q12*(L1+L2), M13 = q13*(L1+L3), M23 = q23*(L2+L3)
    N = np.array([float(obs[k].sum()) for k in range(6)])

    def resid_eq(q):
        q12, q13, q23 = q
        p1, p2, p3 = max(1e-4, 1 - q12 - q13), max(1e-4, 1 - q12 - q23), max(1e-4, 1 - q13 - q23)
        L1, L2, L3 = N[0] / p1, N[1] / p2, N[2] / p3
        return np.array([
            q12 * (L1 + L2) - N[3],
            q13 * (L1 + L3) - N[4],
            q23 * (L2 + L3) - N[5],
        ])

    sol = optimize.least_squares(resid_eq, [0.35, 0.25, 0.08], bounds=([0.001, 0.001, 0.001], [0.85, 0.85, 0.85]))
    q12, q13, q23 = [float(v) for v in sol.x]
    p1_iso = max(0.05, 1.0 - q12 - q13)
    p2_iso = max(0.05, 1.0 - q12 - q23)
    p3_iso = max(0.05, 1.0 - q13 - q23)

    # Exact closed-form per-cell Miyakawa Horvitz-Thompson-style unbiased estimator + composite projection:
    # For every cell, Y1_hat = E1 / p1_iso is strictly unbiased (and smoothed with M12/M13 Bayes weights)
    des = _build_cell_design(u, age_form="log1p", cold_form="linear")
    X, Y, le = des["X"], des["Y"], des["log_exp"]
    # Step 2a: fit smooth intensity ratios from isolated counts divided by their exact isolation probs!
    y_iso_1 = Y[0] / p1_iso
    y_iso_2 = Y[1] / p2_iso
    y_iso_3 = Y[2] / p3_iso
    b_init = []
    for yj in (y_iso_1, y_iso_2, y_iso_3):
        bj = optimize.minimize(
            lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - yj * (X @ t + le))),
            np.array([-8.0, -7.8, -7.7, 0.8, 0.08, 0.0, 0.0, 0.0]),
            method="BFGS",
        ).x
        b_init.append(bj)
    l1_0 = np.exp(np.clip(X @ b_init[0] + le, -20, 8))
    l2_0 = np.exp(np.clip(X @ b_init[1] + le, -20, 8))
    l3_0 = np.exp(np.clip(X @ b_init[2] + le, -20, 8))
    # One-step Miyakawa posterior imputation on masked pairs using debiased isolation ratios
    y1_comb = Y[0] + Y[3] * (l1_0 / (l1_0 + l2_0)) + Y[4] * (l1_0 / (l1_0 + l3_0))
    b1_fin = optimize.minimize(
        lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - y1_comb * (X @ t + le))),
        b_init[0],
        method="BFGS",
    ).x

    L1_g, L2_g, L3_g = N[0] / p1_iso, N[1] / p2_iso, N[2] / p3_iso
    pred_po = float((q12 * (L1_g + L2_g) + q13 * (L1_g + L3_g)) / max(1e-9, q23 * (L2_g + L3_g)))
    mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1_fin, "log1p", "linear", param_var_scale=0.025)
    return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=pred_po, q_hat=(q12, q13, q23))


def step2_shortcut(u: dict, mode: str) -> dict:
    """Explicit wrong/shortcut/one-fact routes on Step 2 (all fail the call & Step 2 graded figures)."""
    des = _build_cell_design(u, age_form="log1p", cold_form="linear")
    X, Y, le = des["X"], des["Y"], des["log_exp"]
    k_b = X.shape[1]

    if mode == "complete_case_exact_only":
        # Reflex / cutoff: fits full age+cold+depot Poisson GLM on exact VFD-COMP (E1) tickets only
        y_use = Y[0]
        b1 = optimize.minimize(
            lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - y_use * (X @ t + le))),
            np.array([-9.5, -9.2, -9.1, 1.0, 0.10, 0.0, 0.0, 0.0]),
            method="BFGS",
        ).x
        mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1, "log1p", "linear", param_var_scale=0.02)
        # Ignores masked pairs completely -> implies q12=q13=q23=0 -> pair_odds undefined/1.0
        return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=1.0)

    elif mode == "exact_ticket_classifier":
        # RIGOROUS STANDARD ROUTE (stacks OS-29 + OS-32 + OS-12 with zero masked-system identification!):
        # Fits full age+cold+depot covariate Poisson GLMs on exact single-cause tickets (E1, E2, E3),
        # uses exact-ticket posterior shares P_ex(1|x)/(P_ex(1|x)+P_ex(2|x)) to split M12 and M13,
        # and integrates across all 10 FMI winters. Still biased -33% because p1_iso=0.20 << p2_iso=0.50, p3_iso=0.60!
        bs = []
        for j in range(3):
            yj = Y[j]
            bj = optimize.minimize(
                lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - yj * (X @ t + le))),
                np.array([-9.0, -8.8, -8.7, 0.7, 0.06, 0.0, 0.0, 0.0]),
                method="BFGS",
            ).x
            bs.append(bj)
        e1 = np.exp(np.clip(X @ bs[0] + le, -20, 8))
        e2 = np.exp(np.clip(X @ bs[1] + le, -20, 8))
        e3 = np.exp(np.clip(X @ bs[2] + le, -20, 8))
        y1_imp = Y[0] + Y[3] * (e1 / (e1 + e2)) + Y[4] * (e1 / (e1 + e3))
        b1_fin = optimize.minimize(
            lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - y1_imp * (X @ t + le))),
            bs[0],
            method="BFGS",
        ).x
        # Equal-isolation assumption implies equal q_jk -> predicted (M12+M13)/M23 = (2*L1+L2+L3)/(L2+L3)
        y2_imp = Y[1] + Y[3] * (e2 / (e1 + e2)) + Y[5] * (e2 / (e2 + e3))
        y3_imp = Y[2] + Y[4] * (e3 / (e1 + e3)) + Y[5] * (e3 / (e2 + e3))
        pred_po = float((2.0 * y1_imp.sum() + y2_imp.sum() + y3_imp.sum()) / max(1.0, y2_imp.sum() + y3_imp.sum()))
        mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1_fin, "log1p", "linear", param_var_scale=0.025)
        return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=pred_po)

    elif mode == "pooled_symmetric_q_one_fact":
        # ONE-FACT CATCH once told "fit a masked-data likelihood": constrains q12 = q13 = q23 = q (single pooled rate)
        def nll_pool(th):
            b1, b2, b3 = th[0:k_b], th[k_b : 2 * k_b], th[2 * k_b : 3 * k_b]
            q = 0.48 / (1.0 + math.exp(-float(np.clip(th[-1], -12, 12))))
            l1 = np.exp(np.clip(X @ b1 + le, -20, 8))
            l2 = np.exp(np.clip(X @ b2 + le, -20, 8))
            l3 = np.exp(np.clip(X @ b3 + le, -20, 8))
            mus = [
                np.maximum(1e-12, (1 - 2 * q) * l1),
                np.maximum(1e-12, (1 - 2 * q) * l2),
                np.maximum(1e-12, (1 - 2 * q) * l3),
                np.maximum(1e-12, q * (l1 + l2)),
                np.maximum(1e-12, q * (l1 + l3)),
                np.maximum(1e-12, q * (l2 + l3)),
            ]
            return sum(float(np.sum(mus[k] - Y[k] * np.log(mus[k]))) for k in range(6))

        th0 = np.zeros(3 * k_b + 1)
        th0[0:3] = -8.5
        th0[k_b : k_b + 3] = -8.0
        th0[2 * k_b : 2 * k_b + 3] = -7.8
        res = optimize.minimize(nll_pool, th0, method="L-BFGS-B", options={"maxiter": 500})
        b1, b2, b3 = res.x[0:k_b], res.x[k_b : 2 * k_b], res.x[2 * k_b : 3 * k_b]
        l1 = np.exp(np.clip(X @ b1 + le, -20, 8))
        l2 = np.exp(np.clip(X @ b2 + le, -20, 8))
        l3 = np.exp(np.clip(X @ b3 + le, -20, 8))
        pred_po = float((np.sum(l1 + l2) + np.sum(l1 + l3)) / max(1e-9, np.sum(l2 + l3)))
        mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1, "log1p", "linear", param_var_scale=0.025)
        return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=pred_po)

    elif mode == "equal_split_5050":
        # Hurried heuristic: splits every VFD-COMP masked pair 50/50 -> distorts both level & cold slope
        y_use = Y[0] + 0.5 * Y[3] + 0.5 * Y[4]
        b1 = optimize.minimize(
            lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - y_use * (X @ t + le))),
            np.array([-8.2, -8.0, -7.9, 0.8, 0.08, 0.0, 0.0, 0.0]),
            method="BFGS",
        ).x
        mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1, "log1p", "linear", param_var_scale=0.025)
        return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=2.0)

    elif mode == "all_suspect_inclusive":
        # Over-corrected / generous route: counts every ticket listing VFD-COMP (E1 + M12 + M13)
        y_use = Y[0] + Y[3] + Y[4]
        b1 = optimize.minimize(
            lambda t: float(np.sum(np.exp(np.clip(X @ t + le, -20, 8)) - y_use * (X @ t + le))),
            np.array([-7.8, -7.5, -7.4, 0.8, 0.09, 0.0, 0.0, 0.0]),
            method="BFGS",
        ).x
        mu_out, sd_out, wm_out, pv_out = _project_vfd_winter(u, b1, "log1p", "linear", param_var_scale=0.025)
        return _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=3.0)

    raise ValueError(mode)


def _pack_s2(mu_out, sd_out, wm_out, pv_out, pair_odds_pred=1.0, q_hat=None):
    mu80 = float(mu_out["VFD-COMP-80"])
    sd80 = float(sd_out["VFD-COMP-80"])
    return {
        "mu": mu_out,
        "sd": sd_out,
        "winter_means": wm_out,
        "param_var": pv_out,
        "F4_VFD80_MU_D": mu80,
        "F5_VFD80_P90_DEMAND": mu80 + 1.2815515655 * sd80,
        "F6_TOTAL_FLEET_MU_D": float(sum(mu_out.values())),
        "pair_odds_pred": float(pair_odds_pred),
        "q_hat": q_hat,
    }


# ======================================================================
# STEP 3: 3-PATH PHYSICAL EMERGENCY FULFILLMENT CASCADE & >48H BOILER COST
# ======================================================================
def step3_shortage_economics(u: dict, mode: str = "golden") -> dict:
    reman_cap, path_a_net, path_b_net, path_c_net = {}, {}, {}, {}
    for m in PLATFORMS:
        rl, sl = u["reman_logs"][m], u["spot_logs"][m]
        passed, sd = rl["passed_megger"], rl["stand_days"]
        sd_per_cert = float(sd.sum() / max(1, passed.sum()))
        sd_per_pass = float(sd[passed].mean())
        emp_b = float(sl["broker_invoice_eur"].mean())
        emp_f = float(sl["freight_eur"].mean())
        emp_boil = float(sl["boiler_cost_eur"].mean())
        mob_val = {"VFD-COMP-50": 1_340.0, "VFD-COMP-80": 1_820.0, "VFD-COMP-120": 3_850.0}[m]
        mob_only = float(np.mean(np.where(sl["excess_outage_days"] > 0, mob_val, 0.0)))

        if mode == "golden":
            reman_cap[m] = int(math.floor(rl["net_winter_stand_days"] / sd_per_cert))
            path_a_net[m] = C_PATH_A[m]
            path_b_net[m] = emp_b + emp_f + emp_boil - PRE_PRICE[m]
            path_c_net[m] = C_PATH_C[m]
        elif mode == "catalog_only":
            reman_cap[m] = 0
            path_a_net[m] = path_b_net[m] = path_c_net[m] = BROKER_CATALOG[m] - PRE_PRICE[m]
        elif mode == "careful_hurried":
            reman_cap[m] = int(math.floor(rl["gross_winter_stand_days"] / sd_per_pass))
            path_a_net[m] = C_PATH_A[m]
            path_b_net[m] = path_c_net[m] = emp_b + emp_f - PRE_PRICE[m]
        elif mode == "one_fact_boiler_mob_only":
            reman_cap[m] = int(math.floor(rl["gross_winter_stand_days"] / sd_per_pass))
            path_a_net[m] = C_PATH_A[m]
            path_b_net[m] = emp_b + emp_f + mob_only - PRE_PRICE[m]
            path_c_net[m] = C_PATH_C[m]
        elif mode == "over_path_c_all":
            reman_cap[m] = 0
            path_a_net[m] = path_b_net[m] = path_c_net[m] = C_PATH_C[m]
        else:
            raise ValueError(mode)
    return {
        "reman_cap": reman_cap,
        "path_a_net": path_a_net,
        "path_b_net": path_b_net,
        "path_c_net": path_c_net,
        "F7_REMAN_TOTAL_CAP": float(sum(reman_cap.values())),
        "F8_VFD120_PATH_B_COST": float(path_b_net["VFD-COMP-120"]),
        "F9_VFD80_PATH_B_COST": float(path_b_net["VFD-COMP-80"]),
    }


# ======================================================================
# COMBINE: STOCHASTIC NEWSVENDOR CONTRACT SIZING (EXACT CONVEX INTEGRAL)
# ======================================================================
def _piecewise_shortage_cost(s: np.ndarray, r_cap: float, b_cap: float, c_a: float, c_b: float, c_c: float) -> np.ndarray:
    s_pos = np.maximum(0.0, s)
    p1 = np.minimum(s_pos, r_cap)
    p2 = np.minimum(np.maximum(0.0, s_pos - r_cap), b_cap)
    p3 = np.maximum(0.0, s_pos - r_cap - b_cap)
    return c_a * p1 + c_b * p2 + c_c * p3


def expected_total_cost(K: float, mu: float, sd: float, m: str, s3: dict, dist_family: str = "normal", winter_means=None, param_var: float = 0.0) -> float:
    c_o = C_OVER[m]
    r_cap, b_cap = float(s3["reman_cap"][m]), float(BROKER_CAP[m])
    c_a, c_b, c_c = float(s3["path_a_net"][m]), float(s3["path_b_net"][m]), float(s3["path_c_net"][m])

    if dist_family == "normal":
        z, w_gh = np.polynomial.hermite.hermgauss(61)
        w_gh = w_gh / math.sqrt(math.pi)
        d_pts = np.maximum(0.0, mu + math.sqrt(2.0) * sd * z)
        return float(np.sum(w_gh * (c_o * np.maximum(0.0, K - d_pts) + _piecewise_shortage_cost(d_pts - K, r_cap, b_cap, c_a, c_b, c_c))))

    d_max = int(max(1200, round(mu + 6.5 * sd)))
    d_grid = np.arange(0, d_max + 1, dtype=float)
    if dist_family == "gamma":
        shape = (mu / max(1e-6, sd)) ** 2
        scale = (sd ** 2) / max(1e-6, mu)
        pmf = stats.gamma.cdf(d_grid + 0.5, a=shape, scale=scale) - stats.gamma.cdf(np.maximum(0.0, d_grid - 0.5), a=shape, scale=scale)
    elif dist_family == "negbin":
        var = max(mu + 1e-3, sd ** 2)
        r_nb = (mu ** 2) / (var - mu)
        pmf = stats.nbinom.pmf(d_grid, r_nb, r_nb / (r_nb + mu))
    elif dist_family == "empirical_mixture" and winter_means is not None:
        pmf = np.zeros_like(d_grid)
        for wm in winter_means:
            var_w = max(wm + 1e-3, wm + param_var)
            r_nb = (wm ** 2) / (var_w - wm)
            pmf += stats.nbinom.pmf(d_grid, r_nb, r_nb / (r_nb + wm)) / len(winter_means)
    else:
        raise ValueError(dist_family)
    pmf = pmf / pmf.sum()
    return float(np.sum(pmf * (c_o * np.maximum(0.0, K - d_grid) + _piecewise_shortage_cost(d_grid - K, r_cap, b_cap, c_a, c_b, c_c))))


def solve_optimal_lots(s1: dict, s2: dict, s3: dict, dist_family: str = "normal") -> dict:
    b_cont, b_int = {}, {}
    for m in PLATFORMS:
        sa, mu, sd = float(s1["s_avail"][m]), float(s2["mu"][m]), float(s2["sd"][m])
        wm = (s2.get("winter_means") or {}).get(m)
        pv = float((s2.get("param_var") or {}).get(m, 0.0))

        def obj(K):
            return expected_total_cost(K, mu, sd, m, s3, dist_family=dist_family, winter_means=wm, param_var=pv)

        b_grid = list(range(0, 40))
        costs = [obj(sa + LOT_SIZE * b) for b in b_grid]
        bi = int(b_grid[int(np.argmin(costs))])
        b_int[m] = bi
        if bi == 0:
            d_plus = max(0.0, costs[1] - costs[0])
            b_cont[m] = min(0.49, max(0.01, 0.5 - 0.49 * (d_plus / max(1.0, d_plus + costs[0] * 0.05))))
        else:
            d_minus = max(0.0, costs[bi - 1] - costs[bi])
            d_plus = max(0.0, costs[bi + 1] - costs[bi])
            b_cont[m] = bi + (d_minus - d_plus) / (2.0 * max(1e-9, d_minus + d_plus))
    return {"b_cont": b_cont, "b_int": b_int}


def build_core_spec(u: dict) -> dict:
    s1_g = step1_inventory(u, "golden")
    s2_g = _fit_masked_series_mle(u, age_form="log1p", cold_form="linear", use_nb=False, uncert_mode="boot", boot_seed=101)
    s3_g = step3_shortage_economics(u, "golden")

    s2_truth = {"mu": u["truth_mu"], "sd": u["truth_sd"], "winter_means": u["truth_winter_means"], "param_var": {m: 0.0 for m in PLATFORMS}}
    truth_res = solve_optimal_lots(s1_g, s2_truth, s3_g, dist_family="normal")
    golden_res = solve_optimal_lots(s1_g, s2_g, s3_g, dist_family="normal")

    # 17 genuinely diverse statistical & distributional rivals in Step 2 + Combine
    s2_em = _fit_masked_em_usher_hodgson(u)
    s2_two = _fit_masked_two_stage_multinom(u)
    s2_miy = _fit_masked_cell_algebraic_miyakawa(u)
    family_runs = [
        ("masked_pois_normal", s2_g, "normal"),
        ("masked_pois_gamma", s2_g, "gamma"),
        ("masked_pois_negbin", s2_g, "negbin"),
        ("masked_pois_emp_mix", s2_g, "empirical_mixture"),
        ("masked_em_usher_hodgson", s2_em, "normal"),
        ("masked_em_gamma", s2_em, "gamma"),
        ("masked_delta_se", _fit_masked_series_mle(u, uncert_mode="delta"), "normal"),
        ("masked_boot_seed2", _fit_masked_series_mle(u, uncert_mode="boot", boot_seed=209), "normal"),
        ("masked_nb_mle", _fit_masked_series_mle(u, use_nb=True, uncert_mode="delta"), "normal"),
        ("masked_cold_varying_q", _fit_masked_series_mle(u, cold_varying_q=True, uncert_mode="delta"), "normal"),
        ("masked_plat_specific_q", _fit_masked_series_mle(u, plat_specific_q=True, uncert_mode="delta"), "normal"),
        ("masked_age_spline", _fit_masked_series_mle(u, age_form="spline", uncert_mode="delta"), "normal"),
        ("masked_cold_spline", _fit_masked_series_mle(u, cold_form="spline", uncert_mode="delta"), "normal"),
        ("masked_depot_shrink", _fit_masked_series_mle(u, depot_shrink=1.5, uncert_mode="delta"), "normal"),
        ("masked_two_stage_multinom", s2_two, "normal"),
        ("masked_cell_algebraic_miy", s2_miy, "normal"),
        ("masked_winter_upwt", _fit_masked_series_mle(u, winter_upwt=True, uncert_mode="delta"), "normal"),
    ]

    variants = {}
    s2_fig_variants = {"F4_VFD80_MU_D": [], "F5_VFD80_P90_DEMAND": [], "F6_TOTAL_FLEET_MU_D": []}
    for vname, s2_v, dist_v in family_runs:
        rv = solve_optimal_lots(s1_g, s2_v, s3_g, dist_family=dist_v)
        variants[vname] = rv["b_cont"]
        s2_fig_variants["F4_VFD80_MU_D"].append(s2_v["F4_VFD80_MU_D"])
        s2_fig_variants["F5_VFD80_P90_DEMAND"].append(s2_v["F5_VFD80_P90_DEMAND"])
        s2_fig_variants["F6_TOTAL_FLEET_MU_D"].append(s2_v["F6_TOTAL_FLEET_MU_D"])

    # Step 3 Path B empirical cost variants (bootstrap & trimmed means on coupled spot+boiler logs)
    rng_b3 = np.random.default_rng(7711)
    f8_vars, f9_vars = [], []
    for _ in range(16):
        c120 = u["spot_logs"]["VFD-COMP-120"]
        idx = rng_b3.integers(0, len(c120["broker_invoice_eur"]), size=len(c120["broker_invoice_eur"]))
        f8_vars.append(float(np.mean(c120["broker_invoice_eur"][idx] + c120["freight_eur"][idx] + c120["boiler_cost_eur"][idx]) - PRE_PRICE["VFD-COMP-120"]))
        c80 = u["spot_logs"]["VFD-COMP-80"]
        idx8 = rng_b3.integers(0, len(c80["broker_invoice_eur"]), size=len(c80["broker_invoice_eur"]))
        f9_vars.append(float(np.mean(c80["broker_invoice_eur"][idx8] + c80["freight_eur"][idx8] + c80["boiler_cost_eur"][idx8]) - PRE_PRICE["VFD-COMP-80"]))

    # Shortcuts & alternative routes
    s1_raw = step1_inventory(u, "raw_wms")
    s1_ch = step1_inventory(u, "careful_hurried")
    s1_of = step1_inventory(u, "one_fact_ecn_naive")
    s1_over = step1_inventory(u, "over_exclude")

    s2_cc = step2_shortcut(u, "complete_case_exact_only")
    s2_ex = step2_shortcut(u, "exact_ticket_classifier")
    s2_of = step2_shortcut(u, "pooled_symmetric_q_one_fact")
    s2_eq = step2_shortcut(u, "equal_split_5050")
    s2_over = step2_shortcut(u, "all_suspect_inclusive")

    s3_cat = step3_shortage_economics(u, "catalog_only")
    s3_ch = step3_shortage_economics(u, "careful_hurried")
    s3_of = step3_shortage_economics(u, "one_fact_boiler_mob_only")
    s3_over = step3_shortage_economics(u, "over_path_c_all")

    def eval_route(a1, a2, a3):
        return solve_optimal_lots(a1, a2, a3, dist_family="normal")["b_cont"]

    def figs_of(a1, a2, a3):
        return {
            "F1_ECN_BLOCKED": a1["F1_ECN_BLOCKED"],
            "F2_VFD50_USABLE": a1["F2_VFD50_USABLE"],
            "F3_NET_USABLE_TOTAL": a1["F3_NET_USABLE_TOTAL"],
            "F4_VFD80_MU_D": a2["F4_VFD80_MU_D"],
            "F5_VFD80_P90_DEMAND": a2["F5_VFD80_P90_DEMAND"],
            "F6_TOTAL_FLEET_MU_D": a2["F6_TOTAL_FLEET_MU_D"],
            "F7_REMAN_TOTAL_CAP": a3["F7_REMAN_TOTAL_CAP"],
            "F8_VFD120_PATH_B_COST": a3["F8_VFD120_PATH_B_COST"],
            "F9_VFD80_PATH_B_COST": a3["F9_VFD80_PATH_B_COST"],
        }

    # Exact 8-corner factorial lattice (keys = WHICH stumps are LOST from golden!)
    # Single/pair drops use careful-hurried S1, exact-ticket-classifier S2, careful-hurried S3;
    # Reflex ("S1+S2+S3") uses raw WMS S1, complete-case exact-only S2, catalog-only S3.
    lat_combos = {
        "S1": (s1_ch, s2_g, s3_g),
        "S2": (s1_g, s2_ex, s3_g),
        "S3": (s1_g, s2_g, s3_ch),
        "S1+S2": (s1_ch, s2_ex, s3_g),
        "S1+S3": (s1_ch, s2_g, s3_ch),
        "S2+S3": (s1_g, s2_ex, s3_ch),
        "S1+S2+S3": (s1_raw, s2_cc, s3_cat),
    }
    lattice = {k: eval_route(*v) for k, v in lat_combos.items()}
    lat_figs = {k: figs_of(*v) for k, v in lat_combos.items()}

    # Routes (direct, rigorous, cutoff, generous, hedge)
    route_combos = {
        "direct": (s1_ch, s2_ex, s3_ch),
        "rigorous": (s1_ch, s2_ex, s3_ch),
        "cutoff": (s1_ch, s2_cc, s3_cat),
        "generous": (s1_over, s2_over, s3_over),
        "hedge": (s1_ch, s2_eq, s3_ch),
        "cutoff:equal_split_and_mob_only": (s1_of, s2_eq, s3_of),
    }
    route_scores = {k: eval_route(*v) for k, v in route_combos.items()}
    route_figs = {k: figs_of(*v) for k, v in route_combos.items()}

    # Empirical diagnostic falsification check: observed masked-pair odds ratio (N_12 + N_13) / N_23
    obs_po = _eval_pair_odds_obs(u)
    falsification = {
        "check": "fleet-wide masked-pair odds ratio (N_12 + N_13) / N_23 across 156 weeks",
        "observes_target": False,
        "truth": obs_po,
        "golden": s2_g["pair_odds_pred"],
        "rivals": {
            "complete_case_exact_only": s2_cc["pair_odds_pred"],
            "exact_ticket_classifier": s2_ex["pair_odds_pred"],
            "pooled_symmetric_q": s2_of["pair_odds_pred"],
            "equal_split_5050": s2_eq["pair_odds_pred"],
        },
    }

    lines = [i + 0.5 for i in range(40)]
    members = {}
    for m in sorted(PLATFORMS):
        members[m] = {
            "lines": lines,
            "truth": truth_res["b_cont"][m],
            "golden": golden_res["b_cont"][m],
            "family": [variants[vn][m] for vn, _, _ in family_runs],
            "routes": {
                "direct": route_scores["direct"][m],
                "rigorous": route_scores["rigorous"][m],
            },
        }

    stumps = {
        "S1": {
            "axis": "what",
            "opens": "VFD-COMP-50",
            "said_out_loud": "Audit ECN-2026-14 lot usability and subassembly kitting for Winter 2026/27 opening stock.",
            "steps_left": 3,
            "precedents": ["N11", "N22"],
            "sides": {"over": eval_route(s1_over, s2_g, s3_g)},
            "one_fact_shortcut": {
                "members": eval_route(s1_of, s2_g, s3_g),
                "figures": figs_of(s1_of, s2_g, s3_g),
            },
        },
        "S2": {
            "axis": "who",
            "opens": "VFD-COMP-80",
            "said_out_loud": "Account for masked dual-component service tickets when forecasting VFD-COMP winter demand.",
            "steps_left": 3,
            "precedents": ["N10", "N19"],
            "sides": {"over": eval_route(s1_g, s2_over, s3_g)},
            "one_fact_shortcut": {
                "members": eval_route(s1_g, s2_ex, s3_g),
                "figures": figs_of(s1_g, s2_ex, s3_g),
            },
        },
        "S3": {
            "axis": "against",
            "opens": "VFD-COMP-120",
            "said_out_loud": "Include temporary-boiler outage costs and reman workshop limits in emergency shortage pricing.",
            "steps_left": 3,
            "precedents": ["N38", "N46"],
            "sides": {"over": eval_route(s1_g, s2_g, s3_over)},
            "one_fact_shortcut": {
                "members": eval_route(s1_g, s2_g, s3_of),
                "figures": figs_of(s1_g, s2_g, s3_of),
            },
        },
    }

    def make_fig(fid, step, gval, fam=None, exact=False):
        d_f = {
            "id": fid,
            "step": step,
            "golden": gval,
            "lattice": {k: lat_figs[k][fid] for k in lat_combos},
            "routes": {rk: route_figs[rk][fid] for rk in ("rigorous", "cutoff", "generous", "hedge")},
        }
        if exact:
            d_f["exact"] = True
        else:
            d_f["family"] = fam
        return d_f

    figures = [
        make_fig("F1_ECN_BLOCKED", "Step1", s1_g["F1_ECN_BLOCKED"], exact=True),
        make_fig("F2_VFD50_USABLE", "Step1", s1_g["F2_VFD50_USABLE"], exact=True),
        make_fig("F3_NET_USABLE_TOTAL", "Step1", s1_g["F3_NET_USABLE_TOTAL"], exact=True),
        make_fig("F4_VFD80_MU_D", "Step2", s2_g["F4_VFD80_MU_D"], fam=s2_fig_variants["F4_VFD80_MU_D"]),
        make_fig("F5_VFD80_P90_DEMAND", "Step2", s2_g["F5_VFD80_P90_DEMAND"], fam=s2_fig_variants["F5_VFD80_P90_DEMAND"]),
        make_fig("F6_TOTAL_FLEET_MU_D", "Step2", s2_g["F6_TOTAL_FLEET_MU_D"], fam=s2_fig_variants["F6_TOTAL_FLEET_MU_D"]),
        make_fig("F7_REMAN_TOTAL_CAP", "Step3", s3_g["F7_REMAN_TOTAL_CAP"], exact=True),
        make_fig("F8_VFD120_PATH_B_COST", "Step3", s3_g["F8_VFD120_PATH_B_COST"], fam=f8_vars),
        make_fig("F9_VFD80_PATH_B_COST", "Step3", s3_g["F9_VFD80_PATH_B_COST"], fam=f9_vars),
    ]

    spec = {
        "rubric": "v6",
        "members": members,
        "stumps": stumps,
        "lattice": lattice,
        "falsification": falsification,
        "run_routes": {
            "cutoff": route_scores["cutoff"],
            "generous": route_scores["generous"],
            "hedge": route_scores["hedge"],
            "calibrated": {"none": "No validation or ground-truth subsample reveals the latent true component inside masked dual-component tickets."},
            "cutoff:equal_split_and_mob_only": route_scores["cutoff:equal_split_and_mob_only"],
        },
        "steps": {
            "Step1": {"title": "Usable opening Winter 2026/27 reserve stock", "stumps": ["S1"], "share": 25.0},
            "Step2": {"title": "Asymmetric pair-masked 3-component VFD-COMP winter demand forecast", "stumps": ["S2"], "share": 25.0},
            "Step3": {"title": "3-path physical emergency shortfall capacity and outage cost cascade", "stumps": ["S3"], "share": 25.0},
        },
        "figures": figures,
        "diag": {
            "s1_g": s1_g,
            "s2_g": s2_g,
            "s3_g": s3_g,
            "s2_truth": s2_truth,
            "family_runs": [(vn, s2v["mu"], s2v["sd"], variants[vn], solve_optimal_lots(s1_g, s2v, s3_g, dist_family=dv)["b_int"]) for vn, s2v, dv in family_runs],
            "obs_po": obs_po,
            "golden_res": golden_res,
            "truth_res": truth_res,
            "shortcuts": {"s2_cc": s2_cc, "s2_ex": s2_ex, "s2_of": s2_of, "s2_eq": s2_eq, "s2_over": s2_over},
        },
    }
    return spec


def main():
    u = build_pohjola_universe(SEED)
    spec = build_core_spec(u)
    dg = spec["diag"]
    print("=== ARCH 23b POHJOLA LAMPO DIAGNOSTICS (16,510 UNITS, LOT_SIZE=120, EUR) ===")
    print("Step 1 S_avail:", dg["s1_g"]["s_avail"], "| ECN blocked:", dg["s1_g"]["F1_ECN_BLOCKED"])
    print("Step 2 Truth  mu:", {k: round(v, 1) for k, v in u["truth_mu"].items()}, "sd:", {k: round(v, 1) for k, v in u["truth_sd"].items()})
    print("Step 2 Golden mu:", {k: round(v, 1) for k, v in dg["s2_g"]["mu"].items()}, "sd:", {k: round(v, 1) for k, v in dg["s2_g"]["sd"].items()}, "q_hat:", tuple(round(x, 3) for x in dg["s2_g"]["q_hat"]))
    print("Step 2 Masked-pair odds (N12+N13)/N23 obs vs golden:", round(dg["obs_po"], 3), round(dg["s2_g"]["pair_odds_pred"], 3))
    print("Step 2 Shortcuts (mu_tot / sd80):")
    for sn, sv in dg["shortcuts"].items():
        print(f"  {sn:26s} | mu80={sv['mu']['VFD-COMP-80']:6.1f} sd80={sv['sd']['VFD-COMP-80']:5.1f} tot={sum(sv['mu'].values()):6.1f} po={sv['pair_odds_pred']:.2f}")
    print("Step 3 Coupled counts (reman_n / hist_w_vfd; spot_n / hist_cold_vfd):")
    for m in PLATFORMS:
        rl, sl = u["reman_logs"][m], u["spot_logs"][m]
        print(f"  {m:12s}: reman {rl['n_returns']}/{rl['hist_winter_vfd']} | spot {sl['n_expedites']}/{sl['hist_peak_cold_vfd']}")
    print("Step 3 Reman cap:", dg["s3_g"]["reman_cap"], "| Path B net EUR:", {k: round(v, 1) for k, v in dg["s3_g"]["path_b_net"].items()})
    print("Golden b_cont:", {k: round(v, 3) for k, v in dg["golden_res"]["b_cont"].items()}, "-> B*:", dg["golden_res"]["b_int"])
    print("Truth  b_cont:", {k: round(v, 3) for k, v in dg["truth_res"]["b_cont"].items()}, "-> B*:", dg["truth_res"]["b_int"])
    print("--- 17 Golden-Family Masked-Series Rivals ---")
    for vn, mu_v, sd_v, bc, bi in dg["family_runs"]:
        print(f"  {vn:28s} | b50={bc['VFD-COMP-50']:5.2f}({bi['VFD-COMP-50']:2d}) b80={bc['VFD-COMP-80']:5.2f}({bi['VFD-COMP-80']:2d}) b120={bc['VFD-COMP-120']:5.2f}({bi['VFD-COMP-120']:2d}) | mu80={mu_v['VFD-COMP-80']:6.1f} sd80={sd_v['VFD-COMP-80']:5.1f} tot={sum(mu_v.values()):6.1f}")
    sys.exit(corelib.run(spec))


if __name__ == "__main__":
    main()
