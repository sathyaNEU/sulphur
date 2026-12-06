#!/usr/bin/env python3
"""Core mathematical engine for ag_task12: Savo-Karjala Osuusluotto (Finland, EUR / % EAD).

Exact 2027 24-Month Net Discounted Cash Recovery Rate identity (% of Pool EAD):
  Net_Recovery_Pct_p = Gross_Book_Potential_p - C1_CoObligor_Lien_Haircut_p - C2_Employer_Insolvency_Loss_p - C3_Court_Velocity_Discount_p

Three independent open-ground stumps across 6 interlinked Finnish credit-recovery datasets:
  - S1 (inherited_attribute_from_other_unit, axis='what', opens KUOP-SAVO): cross-collateralized co-obligor
    master-facility senior lien waterfall inheritance on shared pledged assets (D1 + D2 + D6).
  - S2 (exposure_seen_only_in_linked_record, axis='who', opens JOEN-KARJ): linked employer-business-ID (Y-tunnus)
    bankruptcy (KONKURSSI) & restructuring (SANEERAUS) payroll-garnishment priority loss (D1 + D3 + D4).
  - S3 (recency_weighted_training_turnover, axis='when', opens TAMP-PIRK): recency-weighted post-reform
    district-court enforcement docket backlog velocity drift discounting 24-month PV recovery (D5 + D4 + D6).
"""
import os
import sys
import numpy as np
from scipy.optimize import minimize

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 1237
TIER_LINES = [35.0, 58.0]  # External Sale < 35.0% | Hybrid Agency 35.0..<58.0% | Internal Legal >= 58.0%
MONTHLY_DISCOUNT_R = 0.005

POOLS = [
    "KUOP-SAVO",  # External Sale (< 35%) opened by S1 (heavy cross-collateralized co-obligor senior liens!)
    "JOEN-KARJ",  # External Sale (< 35%) opened by S2 (heavy linked employer bankruptcy + restructuring!)
    "TAMP-PIRK",  # External Sale (< 35%) opened by S3 (severe urban Pirkanmaa court backlog slowdown!)
    "JYVA-KESK",  # Hybrid Agency (35 to < 58%)
    "PORI-SATA",  # Hybrid Agency (35 to < 58%)
    "VAAS-POHJ",  # Internal Legal (>= 58%)
    "KOUV-KYMI",  # Internal Legal (>= 58%)
]

POOL_PARAMS = {
    "KUOP-SAVO": dict(
        pool_name="Kuopio North Savo Pool",
        legacy_code="SK-P4",
        court_code="CAR-KUO",
        legacy_court="KO-04",
        region="North Savo",
        pool_ead_eur_m=42.5,
        gross_book_pct=81.5,
        n_active=368, n_liq=184, n_garn=176,
        sh_same_lien=0.22, sh_coob_lien=0.58, sev_same=0.42, sev_coob=0.46,
        sh_konk=0.18, sh_sane=0.18, garn_base_pct=36.0, loss_konk=0.92, loss_sane=0.68,
        vel_2021=0.044, vel_2026=0.028, court_share_pct=38.0,
    ),
    "JOEN-KARJ": dict(
        pool_name="Joensuu North Karelia Pool",
        legacy_code="SK-P1",
        court_code="CAR-JOE",
        legacy_court="KO-01",
        region="North Karelia",
        pool_ead_eur_m=36.8,
        gross_book_pct=86.2,
        n_active=344, n_liq=172, n_garn=192,
        sh_same_lien=0.18, sh_coob_lien=0.18, sev_same=0.40, sev_coob=0.42,
        sh_konk=0.38, sh_sane=0.44, garn_base_pct=46.0, loss_konk=0.92, loss_sane=0.72,
        vel_2021=0.044, vel_2026=0.029, court_share_pct=34.0,
    ),
    "TAMP-PIRK": dict(
        pool_name="Tampere Pirkanmaa Pool",
        legacy_code="SK-P6",
        court_code="CAR-TMP",
        legacy_court="KO-06",
        region="Pirkanmaa",
        pool_ead_eur_m=51.2,
        gross_book_pct=98.0,
        n_active=392, n_liq=196, n_garn=184,
        sh_same_lien=0.12, sh_coob_lien=0.15, sev_same=0.38, sev_coob=0.40,
        sh_konk=0.14, sh_sane=0.16, garn_base_pct=34.0, loss_konk=0.90, loss_sane=0.68,
        vel_2021=0.056, vel_2026=0.009, court_share_pct=59.0,
    ),
    "JYVA-KESK": dict(
        pool_name="Jyvaskyla Central Finland Pool",
        legacy_code="SK-P2",
        court_code="CAR-JYV",
        legacy_court="KO-02",
        region="Central Finland",
        pool_ead_eur_m=38.4,
        gross_book_pct=97.0,
        n_active=356, n_liq=178, n_garn=168,
        sh_same_lien=0.17, sh_coob_lien=0.28, sev_same=0.39, sev_coob=0.43,
        sh_konk=0.19, sh_sane=0.19, garn_base_pct=36.0, loss_konk=0.90, loss_sane=0.70,
        vel_2021=0.048, vel_2026=0.022, court_share_pct=44.0,
    ),
    "PORI-SATA": dict(
        pool_name="Pori Satakunta Pool",
        legacy_code="SK-P5",
        court_code="CAR-POR",
        legacy_court="KO-05",
        region="Satakunta",
        pool_ead_eur_m=33.6,
        gross_book_pct=98.0,
        n_active=334, n_liq=168, n_garn=174,
        sh_same_lien=0.13, sh_coob_lien=0.17, sev_same=0.38, sev_coob=0.40,
        sh_konk=0.15, sh_sane=0.15, garn_base_pct=35.0, loss_konk=0.90, loss_sane=0.68,
        vel_2021=0.048, vel_2026=0.025, court_share_pct=40.0,
    ),
    "VAAS-POHJ": dict(
        pool_name="Vaasa Ostrobothnia Pool",
        legacy_code="SK-P7",
        court_code="CAR-VAA",
        legacy_court="KO-07",
        region="Ostrobothnia",
        pool_ead_eur_m=29.4,
        gross_book_pct=91.5,
        n_active=348, n_liq=180, n_garn=186,
        sh_same_lien=0.08, sh_coob_lien=0.05, sev_same=0.38, sev_coob=0.40,
        sh_konk=0.07, sh_sane=0.09, garn_base_pct=32.0, loss_konk=0.88, loss_sane=0.65,
        vel_2021=0.046, vel_2026=0.041, court_share_pct=32.0,
    ),
    "KOUV-KYMI": dict(
        pool_name="Kouvola Kymenlaakso Pool",
        legacy_code="SK-P3",
        court_code="CAR-KOU",
        legacy_court="KO-03",
        region="Kymenlaakso",
        pool_ead_eur_m=31.8,
        gross_book_pct=98.0,
        n_active=362, n_liq=188, n_garn=172,
        sh_same_lien=0.07, sh_coob_lien=0.05, sev_same=0.36, sev_coob=0.38,
        sh_konk=0.08, sh_sane=0.09, garn_base_pct=32.0, loss_konk=0.88, loss_sane=0.64,
        vel_2021=0.047, vel_2026=0.043, court_share_pct=30.0,
    ),
}


def pv_discount_from_vel(vel_m, court_share_pct):
    """Exact 24-month discounted recovery shortfall (% EAD) under monthly enforcement hazard vel_m with r=0.005/month."""
    r = MONTHLY_DISCOUNT_R
    v = max(0.002, float(vel_m))
    pv_factor = (v / (v + r)) * (1.0 - np.exp(-24.0 * (v + r)))
    return float(court_share_pct * (1.0 - pv_factor))


def simulate_world(seed=SEED):
    rng = np.random.default_rng(seed)

    # Shared active distressed account roster per pool (linked to both S1 co-obligor liens & S2 employer insolvencies!)
    s1_liq, s1_pool, s1_f1 = {}, {}, {}
    s2_hist, s2_pool, s2_f2 = {}, {}, {}
    s3_court, s3_f3 = {}, {}

    for p in POOLS:
        pp = POOL_PARAMS[p]
        n_a = pp["n_active"]
        raw_ead = rng.lognormal(0.0, 0.35, size=n_a)
        ead_eur_k = np.round(raw_ead / np.sum(raw_ead) * (pp["pool_ead_eur_m"] * 1000.0), 2)
        ead_w = ead_eur_k / np.sum(ead_eur_k)

        # S1: Liquidated 2024-2025 calibration loans + active pool collateral lien categories + F1 holdout
        n_l = pp["n_liq"]
        cat = rng.choice([0, 1, 2], size=n_l, p=[0.40, 0.30, 0.30])
        hc = np.where(cat == 0, rng.normal(0.03, 0.015, n_l),
             np.where(cat == 1, rng.normal(pp["sev_same"], 0.035, n_l),
                      rng.normal(pp["sev_coob"], 0.038, n_l)))
        s1_liq[p] = dict(cat=cat, hc=np.clip(hc, 0.0, 0.95))

        p_clean = max(0.05, 1.0 - pp["sh_same_lien"] - pp["sh_coob_lien"])
        acat = rng.choice([0, 1, 2], size=n_a, p=[p_clean, pp["sh_same_lien"], pp["sh_coob_lien"]])
        s1_pool[p] = dict(cat=acat, ead=ead_w, ead_eur_k=ead_eur_k)

        true_hc = 100.0 * (p_clean * 0.03 + pp["sh_same_lien"] * pp["sev_same"] + pp["sh_coob_lien"] * pp["sev_coob"])
        s1_f1[p] = float(true_hc + rng.normal(0.0, 0.45))

        # S2: Historical 2025-2026 payroll garnishment remittances + shared active pool employer statuses + F2 holdout
        n_h = pp["n_garn"]
        emp_st = rng.choice([0, 1, 2], size=n_h, p=[0.44, 0.28, 0.28])  # 0=SOLVENT, 1=KONKURSSI, 2=SANEERAUS
        loss_r = np.where(emp_st == 0, rng.normal(0.06, 0.02, n_h),
                 np.where(emp_st == 1, rng.normal(pp["loss_konk"], 0.035, n_h),
                          rng.normal(pp["loss_sane"], 0.04, n_h)))
        s2_hist[p] = dict(emp_st=emp_st, loss_r=np.clip(loss_r, 0.0, 0.99))

        p_solv = max(0.05, 1.0 - pp["sh_konk"] - pp["sh_sane"])
        ast = rng.choice([0, 1, 2], size=n_a, p=[p_solv, pp["sh_konk"], pp["sh_sane"]])
        s2_pool[p] = dict(emp_st=ast, ead=ead_w, ead_eur_k=ead_eur_k)

        true_g_loss = pp["garn_base_pct"] * (p_solv * 0.06 + pp["sh_konk"] * pp["loss_konk"] + pp["sh_sane"] * pp["loss_sane"])
        s2_f2[p] = float(true_g_loss + rng.normal(0.0, 0.40))

        # S3: 70 monthly court-enforcement velocity observations (2021-01..2026-10) + F3 Q2-Q3 2026 holdout
        m = np.arange(70, dtype=float)
        w_ref = 1.0 / (1.0 + np.exp(-(m - 42.0) / 4.5))
        vel_true = pp["vel_2021"] * (1.0 - w_ref) + pp["vel_2026"] * w_ref
        vel_obs = np.clip(vel_true + rng.normal(0.0, 0.0014, size=70), 0.004, 0.08)
        s3_court[p] = dict(m=m, vel_obs=vel_obs, vel_true=vel_true)
        s3_f3[p] = float(pp["vel_2026"] * 1000.0 + rng.normal(0.0, 0.40))

    return dict(s1_liq=s1_liq, s1_pool=s1_pool, s1_f1=s1_f1, s2_hist=s2_hist, s2_pool=s2_pool, s2_f2=s2_f2, s3_court=s3_court, s3_f3=s3_f3)


def estimate_s1(world, mode="golden"):
    all_hc = np.concatenate([world["s1_liq"][p]["hc"] for p in POOLS])
    port_hc = float(np.mean(all_hc))
    c1, sq = {}, []
    for p in POOLS:
        lq = world["s1_liq"][p]
        pl = world["s1_pool"][p]
        if mode in ("golden", "cell_mean"):
            r = [float(np.mean(lq["hc"][lq["cat"] == k])) for k in (0, 1, 2)]
        elif mode == "cell_median":
            r = [float(np.median(lq["hc"][lq["cat"] == k])) for k in (0, 1, 2)]
        elif mode == "cell_trim":
            r = [float(np.mean(np.sort(lq["hc"][lq["cat"] == k])[4:-4])) for k in (0, 1, 2)]
        elif mode == "pooled_cat_mean":
            r = [float(np.mean(np.concatenate([world["s1_liq"][q]["hc"][world["s1_liq"][q]["cat"] == k] for q in POOLS]))) for k in (0, 1, 2)]
        elif mode == "huber_cell":
            r = []
            for k in (0, 1, 2):
                arr = lq["hc"][lq["cat"] == k]
                m0 = float(np.median(arr))
                r.append(float(minimize(lambda x: float(np.sum(np.where(np.abs(arr - x[0]) <= 0.04, 0.5 * (arr - x[0]) ** 2, 0.04 * (np.abs(arr - x[0]) - 0.02)))), [m0], method="BFGS").x[0]))
        elif mode == "ead_unweighted":
            r = [float(np.mean(lq["hc"][lq["cat"] == k])) for k in (0, 1, 2)]
            val = 100.0 * float(np.mean([r[k] for k in pl["cat"]]))
            c1[p] = val; sq.append((val - world["s1_f1"][p]) ** 2); continue
        elif mode == "direct":
            r = [0.0, 0.0, 0.0]
        elif mode == "reflex_flat":
            val = 100.0 * 0.48 * port_hc
            c1[p] = val; sq.append((val - world["s1_f1"][p]) ** 2); continue
        elif mode == "ofs_same_borrower_only":
            r0 = float(np.mean(lq["hc"][lq["cat"] == 0]))
            r1 = float(np.mean(lq["hc"][lq["cat"] == 1]))
            r = [r0, r1, r0]
        elif mode == "over_s1":
            r2 = float(np.mean(lq["hc"][lq["cat"] == 2])) * 1.25
            r = [r2, r2, r2]
        else:
            raise ValueError(mode)
        val = 100.0 * float(np.sum(pl["ead"] * np.array([r[k] for k in pl["cat"]])))
        c1[p] = val
        sq.append((val - world["s1_f1"][p]) ** 2)
    return c1, float(np.sqrt(np.mean(sq)))


def estimate_s2(world, mode="golden"):
    all_l = np.concatenate([world["s2_hist"][p]["loss_r"] for p in POOLS])
    port_l = float(np.mean(all_l))
    c2, sq = {}, []
    for p in POOLS:
        pp = POOL_PARAMS[p]
        hs = world["s2_hist"][p]
        pl = world["s2_pool"][p]
        if mode in ("golden", "cell_mean"):
            r = [float(np.mean(hs["loss_r"][hs["emp_st"] == k])) for k in (0, 1, 2)]
        elif mode == "cell_median":
            r = [float(np.median(hs["loss_r"][hs["emp_st"] == k])) for k in (0, 1, 2)]
        elif mode == "cell_trim":
            r = [float(np.mean(np.sort(hs["loss_r"][hs["emp_st"] == k])[4:-4])) for k in (0, 1, 2)]
        elif mode == "pooled_emp_mean":
            r = [float(np.mean(np.concatenate([world["s2_hist"][q]["loss_r"][world["s2_hist"][q]["emp_st"] == k] for q in POOLS]))) for k in (0, 1, 2)]
        elif mode == "huber_cell":
            r = []
            for k in (0, 1, 2):
                arr = hs["loss_r"][hs["emp_st"] == k]
                m0 = float(np.median(arr))
                r.append(float(minimize(lambda x: float(np.sum(np.where(np.abs(arr - x[0]) <= 0.04, 0.5 * (arr - x[0]) ** 2, 0.04 * (np.abs(arr - x[0]) - 0.02)))), [m0], method="BFGS").x[0]))
        elif mode == "unweighted_pool":
            r = [float(np.mean(hs["loss_r"][hs["emp_st"] == k])) for k in (0, 1, 2)]
            val = pp["garn_base_pct"] * float(np.mean([r[k] for k in pl["emp_st"]]))
            c2[p] = val; sq.append((val - world["s2_f2"][p]) ** 2); continue
        elif mode == "direct":
            r = [0.0, 0.0, 0.0]
        elif mode == "reflex_flat":
            val = pp["garn_base_pct"] * 0.25 * port_l
            c2[p] = val; sq.append((val - world["s2_f2"][p]) ** 2); continue
        elif mode == "ofs_konkurssi_only":
            r0 = float(np.mean(hs["loss_r"][hs["emp_st"] == 0]))
            r1 = float(np.mean(hs["loss_r"][hs["emp_st"] == 1]))
            r = [r0, r1, r0]
        elif mode == "over_s2":
            r = [0.95, 0.95, 0.95]
        else:
            raise ValueError(mode)
        val = pp["garn_base_pct"] * float(np.sum(pl["ead"] * np.array([r[k] for k in pl["emp_st"]])))
        c2[p] = val
        sq.append((val - world["s2_f2"][p]) ** 2)
    return c2, float(np.sqrt(np.mean(sq)))


def estimate_s3(world, mode="golden"):
    c3, sq = {}, []
    for p in POOLS:
        pp = POOL_PARAMS[p]
        m = world["s3_court"][p]["m"]
        v = world["s3_court"][p]["vel_obs"]
        if mode in ("golden", "ewma_hl6"):
            w = 0.5 ** ((69.0 - m) / 6.0)
            v_hat = float(np.average(v, weights=w))
        elif mode == "ewma_hl4":
            w = 0.5 ** ((69.0 - m) / 4.0)
            v_hat = float(np.average(v, weights=w))
        elif mode == "ewma_hl8":
            w = 0.5 ** ((69.0 - m) / 8.0)
            v_hat = float(np.average(v, weights=w))
        elif mode == "recent_12m":
            v_hat = float(np.mean(v[-12:]))
        elif mode == "recent_18m":
            v_hat = float(np.mean(v[-18:]))
        elif mode == "local_linear_24m":
            mr, vr = m[-24:], v[-24:]
            w = 0.5 ** ((69.0 - mr) / 8.0)
            X = np.column_stack([np.ones_like(mr), mr - 69.0])
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], vr * np.sqrt(w), rcond=None)[0]
            v_hat = float(np.clip(b[0], 0.005, 0.07))
        elif mode == "direct":
            v_hat = 1.0
        elif mode == "reflex_pooled_6yr":
            v_hat = float(np.mean(v))
        elif mode == "ofs_drop_2021_22":
            v_hat = float(np.mean(v[24:]))
        elif mode == "over_s3":
            v_hat = float(np.min(v) * 0.45)
        else:
            raise ValueError(mode)
        c3[p] = 0.0 if mode == "direct" else pv_discount_from_vel(v_hat, pp["court_share_pct"])
        sq.append((min(80.0, v_hat * 1000.0) - world["s3_f3"][p]) ** 2)
    return c3, float(np.sqrt(np.mean(sq)))


def assemble(c1, c2, c3):
    vals = {p: float(POOL_PARAMS[p]["gross_book_pct"] - c1[p] - c2[p] - c3[p]) for p in POOLS}
    figs = {
        "C1_kuop_lien_haircut_pct": float(c1["KUOP-SAVO"]),
        "C2_joen_insolvency_loss_pct": float(c2["JOEN-KARJ"]),
        "C3_tamp_velocity_discount_pct": float(c3["TAMP-PIRK"]),
    }
    for p in POOLS:
        figs[f"A_{p.replace('-', '_')}"] = vals[p]
    figs["A_sale_group_mean_pct"] = float(np.mean([vals[p] for p in ("KUOP-SAVO", "JOEN-KARJ", "TAMP-PIRK")]))
    figs["A_legal_group_mean_pct"] = float(np.mean([vals[p] for p in ("VAAS-POHJ", "KOUV-KYMI")]))
    figs["A_portfolio_mean_recovery_pct"] = float(np.mean([vals[p] for p in POOLS]))
    figs["A_total_recovery_shortfall_pp"] = float(sum(max(0.0, 58.0 - vals[p]) for p in POOLS))
    return vals, figs


def tier_of(v):
    if v < TIER_LINES[0]:
        return "External Sale"
    elif v < TIER_LINES[1]:
        return "Hybrid Agency"
    return "Internal Legal"


def call_fn(mv):
    return tuple((p, tier_of(mv[p])) for p in POOLS)


def build_spec():
    world = simulate_world(SEED)
    c1_g, f1_g = estimate_s1(world, "golden")
    c2_g, f2_g = estimate_s2(world, "golden")
    c3_g, f3_g = estimate_s3(world, "golden")
    gold_vals, gold_figs = assemble(c1_g, c2_g, c3_g)

    tc1 = {p: 100.0 * ((1 - POOL_PARAMS[p]["sh_same_lien"] - POOL_PARAMS[p]["sh_coob_lien"]) * 0.03 + POOL_PARAMS[p]["sh_same_lien"] * POOL_PARAMS[p]["sev_same"] + POOL_PARAMS[p]["sh_coob_lien"] * POOL_PARAMS[p]["sev_coob"]) for p in POOLS}
    tc2 = {p: POOL_PARAMS[p]["garn_base_pct"] * ((1 - POOL_PARAMS[p]["sh_konk"] - POOL_PARAMS[p]["sh_sane"]) * 0.06 + POOL_PARAMS[p]["sh_konk"] * POOL_PARAMS[p]["loss_konk"] + POOL_PARAMS[p]["sh_sane"] * POOL_PARAMS[p]["loss_sane"]) for p in POOLS}
    tc3 = {p: pv_discount_from_vel(POOL_PARAMS[p]["vel_2026"], POOL_PARAMS[p]["court_share_pct"]) for p in POOLS}
    truth_vals, _ = assemble(tc1, tc2, tc3)

    c1_dir, f1_dir = estimate_s1(world, "direct")
    c1_rig, f1_rig = estimate_s1(world, "reflex_flat")
    c1_ofs, f1_ofs = estimate_s1(world, "ofs_same_borrower_only")
    c1_ovr, f1_ovr = estimate_s1(world, "over_s1")

    c2_dir, f2_dir = estimate_s2(world, "direct")
    c2_rig, f2_rig = estimate_s2(world, "reflex_flat")
    c2_ofs, f2_ofs = estimate_s2(world, "ofs_konkurssi_only")
    c2_ovr, f2_ovr = estimate_s2(world, "over_s2")

    c3_dir, f3_dir = estimate_s3(world, "direct")
    c3_rig, f3_rig = estimate_s3(world, "reflex_pooled_6yr")
    c3_ofs, f3_ofs = estimate_s3(world, "ofs_drop_2021_22")
    c3_ovr, f3_ovr = estimate_s3(world, "over_s3")

    s1_vars = ["cell_mean", "cell_median", "cell_trim", "pooled_cat_mean", "huber_cell", "ead_unweighted"]
    s2_vars = ["cell_mean", "cell_median", "cell_trim", "pooled_emp_mean", "huber_cell", "unweighted_pool"]
    s3_vars = ["ewma_hl6", "ewma_hl4", "ewma_hl8", "recent_12m", "recent_18m", "local_linear_24m"]

    s1_c = {m: estimate_s1(world, m)[0] for m in s1_vars}
    s2_c = {m: estimate_s2(world, m)[0] for m in s2_vars}
    s3_c = {m: estimate_s3(world, m)[0] for m in s3_vars}

    v_list = []
    for m in s1_vars: v, f = assemble(s1_c[m], c2_g, c3_g); v_list.append({"vals": v, "figs": f})
    for m in s2_vars: v, f = assemble(c1_g, s2_c[m], c3_g); v_list.append({"vals": v, "figs": f})
    for m in s3_vars: v, f = assemble(c1_g, c2_g, s3_c[m]); v_list.append({"vals": v, "figs": f})

    cart = [assemble(s1_c[m1], s2_c[m2], s3_c[m3])[0] for m1 in s1_vars for m2 in s2_vars for m3 in s3_vars]
    gold_call = call_fn(gold_vals)
    gold_rank = sorted(POOLS, key=lambda p: gold_vals[p], reverse=True)
    cart_flips = sum(1 for v in cart if call_fn(v) != gold_call)
    cart_rank_swaps = sum(1 for v in cart if sorted(POOLS, key=lambda p: v[p], reverse=True) != gold_rank)

    pert_flips = 0
    for sn, mult in [("C1-", 0.95), ("C1+", 1.05), ("C2-", 0.95), ("C2+", 1.05), ("C3-", 0.90), ("C3+", 1.10)]:
        p1 = {p: c1_g[p] * (mult if sn.startswith("C1") else 1.0) for p in POOLS}
        p2 = {p: c2_g[p] * (mult if sn.startswith("C2") else 1.0) for p in POOLS}
        p3 = {p: c3_g[p] * (mult if sn.startswith("C3") else 1.0) for p in POOLS}
        if call_fn(assemble(p1, p2, p3)[0]) != gold_call:
            pert_flips += 1

    lattice_keys = [("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
                    ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1)]
    lattice_vals, lattice_figs = {}, {}
    for lk, l1, l2, l3 in lattice_keys:
        v, f = assemble(c1_rig if l1 else c1_g, c2_rig if l2 else c2_g, c3_rig if l3 else c3_g)
        lattice_vals[lk] = v; lattice_figs[lk] = f

    direct_vals, direct_figs = assemble(c1_dir, c2_dir, c3_dir)
    rig_vals, rig_figs = lattice_vals["S1+S2+S3"], lattice_figs["S1+S2+S3"]
    ofs1_vals, ofs1_figs = assemble(c1_ofs, c2_g, c3_g)
    ofs2_vals, ofs2_figs = assemble(c1_g, c2_ofs, c3_g)
    ofs3_vals, ofs3_figs = assemble(c1_g, c2_g, c3_ofs)
    cut_vals, cut_figs = assemble(c1_ovr, c2_ovr, c3_ovr)
    s1_ovr_vals, _ = assemble(c1_ovr, c2_g, c3_g)
    s2_ovr_vals, _ = assemble(c1_g, c2_ovr, c3_g)
    s3_ovr_vals, _ = assemble(c1_g, c2_g, c3_ovr)

    def _blend(a):
        return assemble(
            {p: a * c1_g[p] + (1 - a) * c1_rig[p] for p in POOLS},
            {p: a * c2_g[p] + (1 - a) * c2_rig[p] for p in POOLS},
            {p: a * c3_g[p] + (1 - a) * c3_rig[p] for p in POOLS},
        )
    hdg35_v, hdg35_f = _blend(0.35)
    hdg20_v, hdg20_f = _blend(0.20)
    hdg50_v, hdg50_f = _blend(0.50)

    def f_idx(f1, f2, f3):
        return float(np.mean([f1 / max(0.3, f1_g), f2 / max(0.3, f2_g), f3 / max(0.3, f3_g)]))

    print("=== ag_task12 Core Diagnostic ===")
    print("Pool        Truth   Gold    -C1    -C2    -C3  |   Dir   Rig   -S1   -S2   -S3 | OFS1  OFS2  OFS3")
    for p in POOLS:
        print(
            f"{p:10s} {truth_vals[p]:6.2f} {gold_vals[p]:6.2f} {c1_g[p]:6.2f} {c2_g[p]:6.2f} {c3_g[p]:6.2f} | "
            f"{direct_vals[p]:6.2f} {rig_vals[p]:6.2f} {lattice_vals['S1'][p]:6.2f} "
            f"{lattice_vals['S2'][p]:6.2f} {lattice_vals['S3'][p]:6.2f} | "
            f"{ofs1_vals[p]:5.1f} {ofs2_vals[p]:5.1f} {ofs3_vals[p]:5.1f}"
        )
    print(f"Cartesian tier flips: {cart_flips}/{len(cart)} | rank swaps: {cart_rank_swaps}/{len(cart)} | pert flips: {pert_flips}/6 | F1={f1_g:.2f}, F2={f2_g:.2f}, F3={f3_g:.2f}")

    members_spec = {
        p: {"lines": list(TIER_LINES), "truth": truth_vals[p], "golden": gold_vals[p],
            "family": [v["vals"][p] for v in v_list], "routes": {"direct": direct_vals[p], "rigorous": rig_vals[p]}}
        for p in POOLS
    }
    stumps_spec = {
        "S1": {"axis": "what", "opens": "KUOP-SAVO", "said_out_loud": "Shared co-obligor master-facility senior liens absorb first liquidation proceeds across linked accounts.",
               "steps_left": 4, "precedents": ["L02", "L09", "L10"], "sides": {"over": s1_ovr_vals},
               "one_fact_shortcut": {"members": ofs1_vals, "component": ofs1_figs["C1_kuop_lien_haircut_pct"]}},
        "S2": {"axis": "who", "opens": "JOEN-KARJ", "said_out_loud": "Linked employer bankruptcies and court restructurings wipe out projected payroll-garnishment flows.",
               "steps_left": 4, "precedents": ["N03", "L21", "N12"], "sides": {"over": s2_ovr_vals},
               "one_fact_shortcut": {"members": ofs2_vals, "component": ofs2_figs["C2_joen_insolvency_loss_pct"]}},
        "S3": {"axis": "when", "opens": "TAMP-PIRK", "said_out_loud": "Post-reform urban district-court docket backlogs slow remittance velocity well below 6-year averages.",
               "steps_left": 4, "precedents": ["L34", "L39", "N31"], "sides": {"over": s3_ovr_vals},
               "one_fact_shortcut": {"members": ofs3_vals, "component": ofs3_figs["C3_tamp_velocity_discount_pct"]}},
    }

    def _nm(fid, block, sentence=None, ecf=None):
        d = {"id": fid, "block": block, "sentence": sentence or fid, "golden": gold_figs[fid],
             "family": [v["figs"][fid] for v in v_list], "lattice": {lk: lattice_figs[lk][fid] for lk in lattice_figs},
             "routes": {"rigorous": rig_figs[fid], "generous": direct_figs[fid], "hedge": hdg35_f[fid],
                        "hedge:50_50": hdg50_f[fid], "hedge:20_80": hdg20_f[fid], "cutoff": cut_figs[fid]}}
        if ecf is not None:
            d["ecf"] = ecf
        return d

    figures_spec = [
        _nm("C1_kuop_lien_haircut_pct", "component"),
        _nm("C2_joen_insolvency_loss_pct", "component"),
        _nm("C3_tamp_velocity_discount_pct", "component"),
    ] + [{"id": f"A_{p.replace('-', '_')}", "block": "ask", "member": p, "ecf": False} for p in POOLS] + [
        _nm("A_sale_group_mean_pct", "ask", "Ask2_sale_mean", ecf=False),
        _nm("A_legal_group_mean_pct", "ask", "Ask2_legal_mean", ecf=False),
        _nm("A_portfolio_mean_recovery_pct", "ask", "Ask2_port_mean", ecf=True),
        _nm("A_total_recovery_shortfall_pp", "ask", "Ask2_tot_shortfall", ecf=True),
    ]
    spec = {
        "task": "ag_task12", "v4_hardened": True, "call": "lines",
        "members": members_spec, "stumps": stumps_spec, "lattice": lattice_vals,
        "falsification": {"check": "F1 2025-2026 liquidated collateral haircut RMSE, F2 2025-2026 payroll garnishment loss RMSE, F3 Q2-Q3 2026 recent closed court velocity RMSE.",
                          "observes_target": False, "truth": 0.0, "golden": 1.0,
                          "rivals": {"rigorous": f_idx(f1_rig, f2_rig, f3_rig), "direct": f_idx(f1_dir, f2_dir, f3_dir),
                                     "cutoff": f_idx(f1_ovr, f2_ovr, f3_ovr), "ofs_all": f_idx(f1_ofs, f2_ofs, f3_ofs)}},
        "run_routes": {"generous": direct_vals, "calibrated": {"none": "No shipped file observes projected 2027 24-month net discounted recovery rates."},
                       "hedge": hdg35_v, "hedge:50_50": hdg50_v, "hedge:20_80": hdg20_v, "cutoff": cut_vals},
        "figures": figures_spec,
    }
    return spec, world


if __name__ == "__main__":
    spec, _ = build_spec()
    sys.exit(corelib.run(spec))
