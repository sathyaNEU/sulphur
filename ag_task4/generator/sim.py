#!/usr/bin/env python3
"""Deterministic world simulator for ag_task4 (architecture v4).

Reproduces the exact frozen RNG arrays of generator/core.py (seeds 4041, 4042, 4043)
without altering a single DGP parameter, and attaches realistic Zuid-Holland / Randstad South
identifiers, municipal geography, CBS release vintages, and Dutch cadastral unit formatting
using separate auxiliary RNG streams.
"""
import datetime as dt
import numpy as np
from scipy.special import logsumexp

SEED_S1 = 4041
SEED_S2 = 4042
SEED_S3 = 4043

SEED_S1_AUX = 14041
SEED_S1_HIST = 24041
SEED_S2_AUX = 14042
SEED_S3_AUX = 14043
SEED_DIST_AUX = 14049

AS_OF_DATE = "2025-12-31"
ORG_NAME = "Rijn-Schie Metropolitan Spatial Planning Authority"
ORG_SHORT = "RSMSA"

# Personas strictly from guard.py names --geo Netherlands
PERSONAS = {
    "director": "Renske Rutten",
    "mobility_lead": "Helena Rijcken",
    "land_lead": "Nynke Ketting",
    "io_lead": "Senna Kallen",
    "council_clerk": "Ben Knuf",
    "engineer": "Lorenzo Waardeloo",
}

# Decision thresholds (frozen from core.py)
THRESHOLDS = {
    "M1_outer_commute_gain": (35.0, 58.0),
    "M2_office_tod_uplift": (190.0, 260.0),
    "M3_regional_gva_mult": (1.26, 1.59),
}

# Step 2 evaluation coordinates (frozen from core.py)
STEP2_EVAL = {
    "A_pre": -0.60,
    "A_post": 0.90,
    "A_hub": 1.15,
    "X_ref": 0.10,
    "Z2_ref": 0.15,
}

# Step 3 Eurostat NACE 8-sector taxonomy
NACE_SECTORS = [
    ("F42_CIVIL_RAIL", "Civil Engineering and Rail Infrastructure Construction", "Tradable_Capital"),
    ("C28_RAIL_EQUIP", "Rail Systems, Rolling Stock and Precision Machinery", "Tradable_Capital"),
    ("H49_FREIGHT_LOG", "Freight Transport, Port and Corridor Logistics", "Tradable_Corridor"),
    ("D35_ENERGY_GRID", "Traction Power and Regional Grid Utilities", "Tradable_Corridor"),
    ("F41_GEN_BUILD", "General Building and Urban Precinct Construction", "Local_Urban"),
    ("M70_PROF_SVC", "Architectural, Planning and Business Services", "Local_Urban"),
    ("L68_REAL_EST", "Commercial and Residential Real Estate Operations", "Local_Urban"),
    ("G47_LOCAL_TRADE", "Local Retail, Hospitality and Urban Services", "Local_Urban"),
]

# 48 realistic Randstad-South / Zuid-Holland employment hub names (varied naming shapes)
HUB_NAMES = [
    # 0..21: 22 Rotterdam-Delft-Haaglanden core hubs
    "Rotterdam Centraal Business District",
    "Kop van Zuid Maritime Plaza",
    "Delft Technopolis Campus",
    "Den Haag Beatrixkwartier",
    "Binckhorst Innovation Quarter",
    "Schiedam-Spoorzone",
    "Rijswijk Plaspoelpolder",
    "Rotterdam Alexander Office Park",
    "Delft Schieoevers-Zuid",
    "Den Haag Central Station Core",
    "Rotterdam Brainpark",
    "Voorburg-Leidschendam Axis",
    "Rotterdam Dijkzigt Medical Hub",
    "Ypenburg-Leidschenveen Hub",
    "Rotterdam Waalhaven-Oost",
    "Delft Spoorzone-Noord",
    "Den Haag Kerketuinen",
    "Capelle Rivium Business Park",
    "Rotterdam Spaanse Polder",
    "Zoetermeer-Rokkeveen Plaza",
    "Vlaardingen Vergulde Hand",
    "Rotterdam Merwe-Vierhavens",
    # 22..35: 14 Westland / Leiden sub-hubs
    "Leiden Bio Science Park",
    "Naaldwijk Agro-Logistics Park",
    "Zoetermeer Stadshart",
    "Leiden Centraal-West",
    "Honselersdijk Flora Trade Hub",
    "Wassenaar-Voorschoten Node",
    "Katwijk-Noordwijk Coastal Tech",
    "De Lier-Maasland Logistics",
    "Alphen Rijnhaven Work Zone",
    "Leiderdorp Baanderij",
    "Monster-Poeldijk Agri Centre",
    "Sassenheim-Teylingen Hub",
    "Valkenburg Unmanned Valley",
    "Zoeterwoude-Rijndijk",
    # 36..47: 12 Drechtsteden / south-east sub-hubs
    "Dordrecht Leerpark-Spoor",
    "Papendrecht Maritime Yards",
    "Zwijndrecht Bakestein",
    "Sliedrecht Dredging Quay",
    "Barendrecht-Carnisselande",
    "Ridderkerk Donkersloot",
    "Hendrik-Ido-Ambacht Antoniapolder",
    "Gouda Spoorzone-Oost",
    "Gorinchem Avelingen-West",
    "Alblasserdam Nieuwland",
    "Spijkenisse Halfweg-Molenwatering",
    "Hellevoetsluis Kickersbloem",
]

# 30 realistic residential ward names (varied naming shapes)
WARD_NAMES = [
    # 0..10: 11 dense core/inner residential wards
    "Blijdorp-Bergpolder",
    "Kralingen-Oost",
    "Delft-Binnenstad",
    "Bezuidenhout-West",
    "Zeeheldenkwartier",
    "Schiedam-Groenoord",
    "Voorburg-Midden",
    "Hillegersberg-Zuid",
    "Rijswijk-Oud",
    "Delfshaven-Bospolder",
    "Statenkwartier-Noord",
    # 11..23: 13 varied suburban wards
    "Capelle-Schenkel",
    "Barendrecht-Vrijenburg",
    "Leidschendam-De Zijde",
    "Vlaardingen-Holy",
    "Zoetermeer-Oosterheem",
    "Oegstgeest-Poelgeest",
    "Leiden-Stevenshof",
    "Wateringen-Essellanden",
    "Maassluis-Sluispolder",
    "Ridderkerk-Slikkerveer",
    "Zwijndrecht-Walburg",
    "Gouda-Bloemendaal",
    "Voorschoten-Starrenburg",
    # 24..29: 6 clustered Outer Polder Branch wards
    "Pijnacker-Ackerswoude",
    "Berkel-Meerzicht",
    "Bleiswijk-Overbuurtse Polder",
    "Bergschenhoek-Boterdorp",
    "Zevenhuizen-Zuidplas",
    "Moerkapelle-Bentinckpolder",
]

# 18 Zuid-Holland cadastral districts for Step 2 parcel sales
PARCEL_DISTRICTS = [
    "Rotterdam-Centrum", "Rotterdam-Noord", "Delft-Schieoevers", "Den Haag-Binckhorst",
    "Den Haag-Laak", "Schiedam-Spoor", "Rijswijk-Bogaard", "Zoetermeer-Centrum",
    "Lansingerland-Berkel", "Pijnacker-Nootdorp", "Zuidplas-Nieuwerkerk",
    "Capelle aan den IJssel", "Barendrecht-Station", "Vlaardingen-Centrum",
    "Leidschendam-Voorburg", "Gouda-Goverwelle", "Dordrecht-Stadswerven", "Leiden-Station",
]

# 48 economic sub-regions for Step 3 quarterly sectoral output panel
SUBZONE_SPECS = [
    # COROP CR29: Groot-Rijnmond (16 subzones)
    ("CR29", "Rotterdam-Centrum-Haven"), ("CR29", "Rotterdam-Noord-Oost"),
    ("CR29", "Rotterdam-Zuid-Charlois"), ("CR29", "Rotterdam-Hoogvliet-Pernis"),
    ("CR29", "Schiedam-Kethel"), ("CR29", "Vlaardingen-Vettenoord"),
    ("CR29", "Maassluis-Maasland"), ("CR29", "Capelle-Krimpen"),
    ("CR29", "Lansingerland-Polder"), ("CR29", "Barendrecht-Albrandswaard"),
    ("CR29", "Ridderkerk-Bolnes"), ("CR29", "Nissewaard-Spijkenisse"),
    ("CR29", "Voorne-aan-Zee"), ("CR29", "Hoeksche Waard-Noord"),
    ("CR29", "Hoeksche Waard-Zuid"), ("CR29", "Goeree-Overflakkee"),
    # COROP CR27: Agglomeratie 's-Gravenhage (8 subzones)
    ("CR27", "Den Haag-Centrum-Spoor"), ("CR27", "Den Haag-Scheveningen"),
    ("CR27", "Den Haag-Laak-Binckhorst"), ("CR27", "Den Haag-Loosduinen"),
    ("CR27", "Den Haag-Leidschenveen"), ("CR27", "Rijswijk-Bogaard-Haven"),
    ("CR27", "Leidschendam-Voorburg"), ("CR27", "Zoetermeer-Stad-Oost"),
    # COROP CR28: Delft en Westland (6 subzones)
    ("CR28", "Delft-Campus-Zuid"), ("CR28", "Delft-Noord-Binnenstad"),
    ("CR28", "Pijnacker-Nootdorp"), ("CR28", "Midden-Delfland"),
    ("CR28", "Westland-Naaldwijk-Noord"), ("CR28", "Westland-Hoek-Zuid"),
    # COROP CR26: Leiden en Bollenstreek (6 subzones)
    ("CR26", "Leiden-Bio-Centrum"), ("CR26", "Leiderdorp-Zoeterwoude"),
    ("CR26", "Oegstgeest-Voorschoten"), ("CR26", "Katwijk-Rijnsburg"),
    ("CR26", "Noordwijk-Teylingen"), ("CR26", "Lisse-Hillegom"),
    # COROP CR31: Oost-Zuid-Holland (6 subzones)
    ("CR31", "Gouda-Spoor-Centrum"), ("CR31", "Zuidplas-Moordrecht"),
    ("CR31", "Waddinxveen-Bodegraven"), ("CR31", "Alphen-Rijn-Centrum"),
    ("CR31", "Alphen-Boskoop-Rijnwoude"), ("CR31", "Krimpenerwaard-Schoonhoven"),
    # COROP CR30: Zuidoost-Zuid-Holland (6 subzones)
    ("CR30", "Dordrecht-Stad-Spoor"), ("CR30", "Dordrecht-Drecht-Industrie"),
    ("CR30", "Zwijndrecht-Ambacht"), ("CR30", "Papendrecht-Sliedrecht"),
    ("CR30", "Alblasserdam-Molenlanden"), ("CR30", "Gorinchem-Hardinxveld"),
]


def _make_nonsequential_codes(prefix, count, start, rng):
    """Generate non-constant-step realistic municipal codes (avoids H37 fixed-step IDs)."""
    steps = rng.integers(3, 19, size=count)
    vals = start + np.cumsum(steps)
    return [f"{prefix}-{int(v)}" for v in vals]


def simulate_step1_world():
    """Exact bit-for-bit Step 1 DGP from core.py (SEED_S1 = 4041)."""
    rng = np.random.default_rng(SEED_S1)
    M, J = 48, 30

    hub_xy = np.zeros((M, 2))
    hub_xy[:22] = rng.normal([0.0, 0.0], [2.4, 2.2], (22, 2))
    hub_xy[22:36] = rng.normal([-9.5, 5.0], [3.5, 3.0], (14, 2))
    hub_xy[36:] = rng.normal([11.0, -6.0], [4.5, 4.0], (12, 2))

    res_xy = np.zeros((J, 2))
    res_xy[:11] = rng.normal([0.0, 0.0], [2.4, 2.2], (11, 2))
    res_xy[11:24] = rng.normal([-7.0, 5.5], [7.5, 6.0], (13, 2))
    res_xy[24:] = rng.normal([17.5, -1.5], [1.2, 1.2], (6, 2))

    dist = np.linalg.norm(hub_xy[:, None, :] - res_xy[None, :, :], axis=-1)
    tau = 6.5 + 1.95 * dist + rng.normal(0.0, 1.0, (M, J))
    tau[:22, 24:] += 14.0
    tau = np.clip(tau, 5.0, 88.0)

    tau_2030 = tau.copy()
    tau_2030[:22, 24:] = np.clip(tau[:22, 24:] - 38.0, 10.0, 16.0)
    tau_2030[22:36, 24:] = np.clip(tau[22:36, 24:] - 12.0, 22.0, 48.0)

    W_hub = rng.integers(3500, 11000, size=M).astype(float)
    W_hub[:22] = rng.integers(9000, 16000, size=22).astype(float)

    delta_true = rng.normal(0.0, 0.45, J)
    delta_true[24:] += 0.30
    delta_true -= delta_true.mean()

    mu_b_true, sig_b_true = np.log(0.075), 1.45
    gh40_x, gh40_w = np.polynomial.hermite.hermgauss(40)
    gh40_z, gh40_p = np.sqrt(2.0) * gh40_x, gh40_w / np.sqrt(np.pi)

    def ml_probs_betas(delta, betas, weights, tau_mat):
        u = delta[None, None, :] - betas[:, None, None] * tau_mat[None, :, :]
        lp = u - logsumexp(u, axis=-1, keepdims=True)
        return np.tensordot(weights, np.exp(lp), axes=([0], [0]))

    betas_true = np.exp(mu_b_true + sig_b_true * gh40_z)
    P_true = ml_probs_betas(delta_true, betas_true, gh40_p, tau)
    P_2030_true = ml_probs_betas(delta_true, betas_true, gh40_p, tau_2030)

    eps_od = rng.normal(0.0, 0.030, (M, J))
    P_obs_mean = P_true * np.exp(eps_od)
    P_obs_mean /= P_obs_mean.sum(axis=1, keepdims=True)
    T_obs = np.array([rng.multinomial(int(W_hub[m]), P_obs_mean[m]) for m in range(M)], dtype=float)

    # Separate auxiliary RNG for realistic IDs, projected RD coordinates, and non-deciding off-peak road time
    aux = np.random.default_rng(SEED_S1_AUX)
    hub_ids = _make_nonsequential_codes("EH", M, 3100, aux)
    ward_ids = _make_nonsequential_codes("RW", J, 410, aux)

    hub_clusters = (
        ["CORE_RDH"] * 22
        + ["WESTLAND_LEIDEN"] * 14
        + ["DRECHTSTEDEN_SE"] * 12
    )
    ward_zones = (
        ["INNER_CORE"] * 11
        + ["SUBURBAN_RING"] * 13
        + ["OUTER_POLDER_BRANCH"] * 6
    )

    # Realistic off-peak highway time (imperfectly correlated r ~ 0.89 with peak transit-equivalent time)
    tau_offpeak_road = np.clip(
        0.78 * tau + aux.normal(2.5, 5.2, (M, J)),
        6.0,
        92.0,
    )

    # Shift local coordinates into authentic Dutch RD New (Rijksdriehoek) km centered near Delft/Rotterdam
    hub_rd_x = np.round(86.4 + hub_xy[:, 0], 3)
    hub_rd_y = np.round(441.8 + hub_xy[:, 1], 3)
    res_rd_x = np.round(86.4 + res_xy[:, 0], 3)
    res_rd_y = np.round(441.8 + res_xy[:, 1], 3)

    # Hub and ward row display order shuffled (preventing any positional ordering leak)
    hub_order = aux.permutation(M)
    ward_order = aux.permutation(J)

    # Independent auxiliary RNG for observed 2022 pre-acceleration historical validation archive
    # (11 inner-core wards +14 min and 5 outer-suburban wards +22 min prior to 2023-2024 acceleration)
    hist_rng = np.random.default_rng(SEED_S1_HIST)
    hist_inner = list(range(11))
    hist_outer_sub = [12, 18, 20, 22, 23]
    hist_core_hubs = list(range(22))
    tau_2022 = tau.copy()
    tau_2022[np.ix_(hist_core_hubs, hist_inner)] = np.clip(tau[np.ix_(hist_core_hubs, hist_inner)] + 14.0, 5.0, 88.0)
    tau_2022[np.ix_(hist_core_hubs, hist_outer_sub)] = np.clip(tau[np.ix_(hist_core_hubs, hist_outer_sub)] + 22.0, 5.0, 88.0)
    upgraded_2022_2025 = np.zeros((M, J), dtype=int)
    upgraded_2022_2025[np.ix_(hist_core_hubs, hist_inner + hist_outer_sub)] = 1

    P_2022_true = ml_probs_betas(delta_true, betas_true, gh40_p, tau_2022)
    eps_hist = hist_rng.normal(0.0, 0.025, (M, J))
    P_2022_mean = P_2022_true * np.exp(eps_hist)
    P_2022_mean /= P_2022_mean.sum(axis=1, keepdims=True)
    T_obs_2022 = np.array([hist_rng.multinomial(int(W_hub[m]), P_2022_mean[m]) for m in range(M)], dtype=float)

    return {
        "M": M, "J": J,
        "hub_ids": hub_ids, "hub_names": HUB_NAMES, "hub_clusters": hub_clusters,
        "hub_rd_x": hub_rd_x, "hub_rd_y": hub_rd_y, "hub_order": hub_order,
        "ward_ids": ward_ids, "ward_names": WARD_NAMES, "ward_zones": ward_zones,
        "res_rd_x": res_rd_x, "res_rd_y": res_rd_y, "ward_order": ward_order,
        "W_hub": W_hub, "tau": tau, "tau_2030": tau_2030,
        "tau_offpeak_road": tau_offpeak_road, "T_obs": T_obs,
        "tau_2022": tau_2022, "T_obs_2022": T_obs_2022, "upgraded_2022_2025": upgraded_2022_2025,
        "P_true": P_true, "P_2030_true": P_2030_true,
        "delta_true": delta_true,
    }


def simulate_step2_world():
    """Exact bit-for-bit Step 2 v4 DGP from core.py (SEED_S2 = 4042): open ascending auction B_(2)."""
    rng = np.random.default_rng(SEED_S2)
    N = 20000
    A = rng.normal(0.0, 0.95, N)
    X = rng.normal(0.0, 1.0, N)
    Z0 = rng.normal(0.0, 1.0, N)
    Z1 = rng.normal(0.0, 1.0, N)
    Z2 = rng.normal(0.0, 1.0, N)

    a_true = np.array([6.14, 6.34, 6.56])
    b_true = np.array([0.78, 0.08, 0.24])
    g_true = np.array([0.16, 0.14, 0.16])
    z_true = np.array([0.48, 0.46, 0.46])
    sig_true = np.array([0.44, 0.38, 0.44])

    mu0 = a_true[0] + b_true[0] * A + g_true[0] * X + z_true[0] * Z0
    mu1 = a_true[1] + b_true[1] * A + g_true[1] * X + z_true[1] * Z1
    mu2 = a_true[2] + b_true[2] * A + g_true[2] * X + z_true[2] * Z2

    B0 = mu0 + rng.normal(0.0, sig_true[0], N)
    B1 = mu1 + rng.normal(0.0, sig_true[1], N)
    B2 = mu2 + rng.normal(0.0, sig_true[2], N)
    bids = np.column_stack([B0, B1, B2])
    # Open ascending auction (openbare veiling bij opbod): winner = argmax(B), hammer price = second_max(B)
    order = np.argsort(bids, axis=1)
    win = order[:, 2]
    y_obs = bids[np.arange(N), order[:, 1]]
    price_eur_sqm = np.exp(y_obs)

    # Separate auxiliary RNG for realistic Dutch Kadaster metadata, dates, and pre-2021 are units
    aux = np.random.default_rng(SEED_S2_AUX)
    quarters = [f"{yr}Q{q}" for yr in range(2020, 2026) for q in range(1, 5)]  # 24 quarters
    # Non-uniform realistic quarterly transaction counts summing to exactly 20,000
    raw_q_w = aux.uniform(0.84, 1.18, size=24)
    # Slight seasonal spring/autumn bump
    for qi in range(24):
        if qi % 4 in (1, 3):
            raw_q_w[qi] *= 1.08
    q_counts = np.floor(raw_q_w / raw_q_w.sum() * N).astype(int)
    # Adjust individual quarters non-uniformly to hit exact 20,000 without identical counts
    diff = N - int(q_counts.sum())
    for k in range(abs(diff)):
        q_counts[k % 24] += 1 if diff > 0 else -1
    assert int(q_counts.sum()) == N
    assert len(set(int(c) for c in q_counts)) >= 18

    # Dutch business-day calendar helper (Mon-Fri, skipping fixed public holidays)
    def _is_nl_bday(d):
        if d.weekday() >= 5:
            return False
        if (d.month, d.day) in ((1, 1), (4, 27), (5, 5), (12, 25), (12, 26), (12, 31)):
            return False
        return True

    def _nl_bdays_between(d0, d1):
        out = []
        cur = d0
        while cur <= d1:
            if _is_nl_bday(cur):
                out.append(cur)
            cur += dt.timedelta(days=1)
        return out

    # Quarter calendar start/end dates (cap 2025Q4 at 2025-12-23 before CSV export on 2025-12-29)
    q_bounds = []
    for yr in range(2020, 2026):
        q_bounds.extend([
            (dt.date(yr, 1, 1), dt.date(yr, 3, 31)),
            (dt.date(yr, 4, 1), dt.date(yr, 6, 30)),
            (dt.date(yr, 7, 1), dt.date(yr, 9, 30)),
            (dt.date(yr, 10, 1), dt.date(yr, 12, 23) if yr == 2025 else dt.date(yr, 12, 30)),
        ])

    sale_quarters = []
    sale_dates = []
    for qi, cnt in enumerate(q_counts):
        d0, d1 = q_bounds[qi]
        bdays = _nl_bdays_between(d0, d1)
        picks = aux.integers(0, len(bdays), size=cnt)
        sale_quarters.extend([quarters[qi]] * cnt)
        sale_dates.extend([bdays[int(p)].isoformat() for p in picks])

    # Non-sequential Kadaster parcel references
    steps = aux.integers(4, 29, size=N)
    raw_ids = 120400 + np.cumsum(steps)
    perm_ids = aux.permutation(raw_ids)
    parcel_ids = [f"KAD-ZH-{sq[2:4]}-{int(pid)}" for sq, pid in zip(sale_quarters, perm_ids)]

    # Realistic district assignments weakly linked to accessibility (authentic geography, zero leakage)
    # High-A more often in central Rotterdam/Den Haag/Delft; low-A more often in outer municipalities
    d_probs_base = np.ones(len(PARCEL_DISTRICTS))
    districts = []
    for i in range(N):
        w = d_probs_base.copy()
        if A[i] > 0.6:
            w[:7] *= 2.2
        elif A[i] < -0.6:
            w[8:] *= 2.1
        w /= w.sum()
        districts.append(PARCEL_DISTRICTS[int(aux.choice(len(PARCEL_DISTRICTS), p=w))])

    # Realistic pre-auction parcel areas in m^2 (strictly independent of winning_sector and price_eur_sqm)
    parcel_area_sqm = np.round(
        1450.0 * np.exp(aux.normal(0.0, 0.42, N)),
        1,
    )

    # Pre-2021 legacy cadastral unit hygiene (SF6): 642 transactions in 2020 recorded in Dutch ares (1 are = 100 m^2)
    is_2020 = np.array([sq.startswith("2020") for sq in sale_quarters])
    idx_2020 = np.where(is_2020)[0]
    are_mask = np.zeros(N, dtype=bool)
    chosen_are = aux.choice(idx_2020, size=min(642, len(idx_2020)), replace=False)
    are_mask[chosen_are] = True

    unit_codes = np.where(are_mask, "EUR_PER_ARE", "EUR_PER_SQM")
    price_reported = np.where(are_mask, price_eur_sqm * 100.0, price_eur_sqm)
    area_reported = np.where(are_mask, parcel_area_sqm / 100.0, parcel_area_sqm)

    # Optional notary filing notes (~21% populated, varied authentic Dutch cadastral tags)
    memo_pool = [
        "vol_eigendom", "kavel_splitsing", "erfpacht_afgekocht",
        "herbestemming_vrij", "veiling_notaris", "kad_meting_def",
        "bodemverklaring_ok", "gemeente_uitgifte",
    ]
    has_memo = aux.random(N) < 0.21
    memo_choices = aux.choice(memo_pool, size=N)
    notary_memos = [str(mc) if hm else "" for hm, mc in zip(has_memo, memo_choices)]

    sector_labels = np.array(["OFFICE", "LOGISTICS", "RESIDENTIAL"])
    winning_sector = sector_labels[win]

    # Shuffle row display order globally (all estimators are permutation-invariant)
    row_order = aux.permutation(N)

    return {
        "N": N,
        "A": A, "X": X, "Z0": Z0, "Z1": Z1, "Z2": Z2,
        "win": win, "winning_sector": winning_sector,
        "y_obs": y_obs, "price_eur_sqm": price_eur_sqm,
        "parcel_ids": parcel_ids, "sale_dates": sale_dates, "sale_quarters": sale_quarters,
        "districts": districts, "unit_codes": unit_codes, "are_mask": are_mask,
        "price_reported": price_reported, "area_reported": area_reported,
        "parcel_area_sqm": parcel_area_sqm, "notary_memos": notary_memos,
        "row_order": row_order, "a_true": a_true, "b_true": b_true,
        "g_true": g_true, "z_true": z_true, "sig_true": sig_true,
    }


def _snap_nl_bday(d):
    """Advance date forward onto a Dutch weekday business day."""
    while d.weekday() >= 5 or (d.month, d.day) in ((1, 1), (4, 27), (5, 5), (12, 24), (12, 25), (12, 26), (12, 31)):
        d += dt.timedelta(days=1)
    return d


def simulate_step3_world():
    """Exact bit-for-bit Step 3 v4 DGP from core.py (SEED_S3 = 4043)."""
    rng = np.random.default_rng(SEED_S3)
    K = 8
    A_nat = np.array([
        [0.18, 0.16, 0.16, 0.16, 0.12, 0.08, 0.08, 0.07],
        [0.18, 0.18, 0.16, 0.16, 0.12, 0.08, 0.07, 0.07],
        [0.16, 0.16, 0.16, 0.14, 0.12, 0.08, 0.08, 0.08],
        [0.14, 0.14, 0.14, 0.18, 0.10, 0.08, 0.08, 0.08],
        [0.02, 0.02, 0.02, 0.02, 0.12, 0.12, 0.12, 0.12],
        [0.02, 0.02, 0.02, 0.02, 0.06, 0.14, 0.12, 0.12],
        [0.02, 0.02, 0.02, 0.02, 0.05, 0.10, 0.12, 0.11],
        [0.02, 0.02, 0.02, 0.02, 0.04, 0.08, 0.08, 0.10],
    ], dtype=float)
    v_nat = 1.0 - A_nat.sum(axis=0)
    LQ = np.array([1.26, 0.96, 1.48, 1.14, 1.08, 1.38, 1.18, 1.12])
    r_true = np.array([0.27, 0.26, 0.31, 0.29, 0.90, 0.94, 0.92, 0.94])
    w_prog = np.array([0.38, 0.28, 0.14, 0.12, 0.04, 0.02, 0.01, 0.01])

    n_zones, n_q = 48, 50
    d_sd = np.array([5.4, 5.0, 4.6, 4.4, 1.5, 1.4, 1.4, 1.3])
    L_true = np.linalg.inv(np.eye(K) - np.diag(r_true) @ A_nat)
    F_shocks = rng.normal(0.0, d_sd, (n_zones, n_q, K))
    X_idiosync = np.einsum("ij,ztj->zti", L_true, F_shocks)

    macro_q = rng.normal(0.0, 2.8, n_q)
    gamma_macro = np.array([1.15, 1.10, 1.05, 0.95, 0.90, 0.85, 0.80, 0.85])
    z_common = rng.normal(0.0, 1.6, (n_zones, 1, 1))
    z_load = np.array([1.05, 1.00, 1.00, 0.95, 1.00, 0.95, 1.00, 0.95])[None, None, :]
    zone_fe = z_common * z_load + rng.normal(0.0, 0.6, (n_zones, 1, K))
    Y_panel = zone_fe + macro_q[None, :, None] * gamma_macro[None, None, :] + X_idiosync

    # Separate auxiliary RNG for subzone IDs, quarters, CBS provisional vintages, and exact FTE table
    aux = np.random.default_rng(SEED_S3_AUX)
    subzone_ids = _make_nonsequential_codes("SZ", n_zones, 2700, aux)
    subzone_corop = [s[0] for s in SUBZONE_SPECS]
    subzone_names = [s[1] for s in SUBZONE_SPECS]

    # Exact 50 closed CBS quarters: 2013Q2 through 2025Q3 (every release strictly post-quarter-end and <= 2025-12-19)
    quarters = (
        ["2013Q2", "2013Q3", "2013Q4"]
        + [f"{yr}Q{q}" for yr in range(2014, 2025) for q in range(1, 5)]
        + ["2025Q1", "2025Q2", "2025Q3"]
    )
    assert len(quarters) == n_q

    def quarter_end_date(q_str):
        yr, qn = int(q_str[:4]), int(q_str[5])
        ends = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}
        m, d = ends[qn]
        return dt.date(yr, m, d)

    q_end_dates = [quarter_end_date(q) for q in quarters]

    # Macro publication dates (strictly post-quarter-end business days, latest <= 2025-11-10)
    macro_pub_dates = []
    for qe in q_end_dates:
        pub = _snap_nl_bday(qe + dt.timedelta(days=int(aux.integers(24, 38))))
        macro_pub_dates.append(pub.isoformat())

    # CBS panel rows: 19,200 DEFINITIVE + ~3,840 PROVISIONAL superseded rows across all subzones/sectors
    panel_rows = []
    rec_counter = 510200
    prov_prob = 0.201  # ~3,860 provisional rows -> ~23,060 total rows
    for zi in range(n_zones):
        for qi in range(n_q):
            qe = q_end_dates[qi]
            for ki in range(K):
                has_prov = bool(aux.random() < prov_prob)
                if has_prov:
                    rec_counter += int(aux.integers(3, 17))
                    prov_date = _snap_nl_bday(qe + dt.timedelta(days=int(aux.integers(16, 29))))
                    prov_val = float(Y_panel[zi, qi, ki] + aux.normal(0.0, 0.42))
                    panel_rows.append((
                        f"CBS-ZH-{rec_counter}",
                        subzone_ids[zi],
                        quarters[qi],
                        NACE_SECTORS[ki][0],
                        "PROVISIONAL",
                        1,
                        prov_date.isoformat(),
                        prov_val,
                    ))
                    rec_counter += int(aux.integers(3, 17))
                    def_date = _snap_nl_bday(qe + dt.timedelta(days=int(aux.integers(52, 77))))
                    if def_date <= prov_date:
                        def_date = _snap_nl_bday(prov_date + dt.timedelta(days=14))
                    panel_rows.append((
                        f"CBS-ZH-{rec_counter}",
                        subzone_ids[zi],
                        quarters[qi],
                        NACE_SECTORS[ki][0],
                        "DEFINITIVE",
                        2,
                        def_date.isoformat(),
                        float(Y_panel[zi, qi, ki]),
                    ))
                else:
                    rec_counter += int(aux.integers(3, 17))
                    def_date = _snap_nl_bday(qe + dt.timedelta(days=int(aux.integers(48, 75))))
                    panel_rows.append((
                        f"CBS-ZH-{rec_counter}",
                        subzone_ids[zi],
                        quarters[qi],
                        NACE_SECTORS[ki][0],
                        "DEFINITIVE",
                        1,
                        def_date.isoformat(),
                        float(Y_panel[zi, qi, ki]),
                    ))

    # Shuffle CBS panel row order (no artificial chronological/ID sort)
    perm_p = aux.permutation(len(panel_rows))
    panel_rows = [panel_rows[int(i)] for i in perm_p]

    # Exact regional & national FTE employment table closing to E_reg/E_nat = 0.220000 and exact LQ
    total_nl_fte = 8250.0  # thousand FTE
    e_share = 0.22
    total_zh_fte = total_nl_fte * e_share  # 1815.0 thousand FTE
    # Realistic 8-sector national FTE counts (summing to 5,220k of 8,250k; residual 3,030k in public/agri/health)
    nl_fte_8 = np.array([165.0, 412.5, 495.0, 123.75, 453.75, 1320.0, 247.5, 2002.5])
    zh_fte_8 = e_share * LQ * nl_fte_8
    nl_fte_other = total_nl_fte - float(nl_fte_8.sum())
    zh_fte_other = total_zh_fte - float(zh_fte_8.sum())
    assert nl_fte_other > 2000.0 and zh_fte_other > 400.0

    # Programme direct demand in EUR M (EUR 1,450M total)
    capex_total_m = 1450.0
    capex_by_sector_m = capex_total_m * w_prog

    return {
        "K": K, "n_zones": n_zones, "n_q": n_q,
        "A_nat": A_nat, "v_nat": v_nat, "LQ": LQ, "r_true": r_true, "w_prog": w_prog,
        "macro_q": macro_q, "gamma_macro": gamma_macro, "zone_fe": zone_fe, "Y_panel": Y_panel,
        "subzone_ids": subzone_ids, "subzone_corop": subzone_corop, "subzone_names": subzone_names,
        "quarters": quarters, "macro_pub_dates": macro_pub_dates, "panel_rows": panel_rows,
        "total_nl_fte": total_nl_fte, "total_zh_fte": total_zh_fte, "e_share": e_share,
        "nl_fte_8": nl_fte_8, "zh_fte_8": zh_fte_8,
        "nl_fte_other": nl_fte_other, "zh_fte_other": zh_fte_other,
        "capex_total_m": capex_total_m, "capex_by_sector_m": capex_by_sector_m,
    }


def simulate_distractors():
    """Two unlabelled non-CSV urban-planning distractors (JSON cycling + TSV heritage monuments)."""
    rng = np.random.default_rng(SEED_DIST_AUX)

    # Distractor 1: provincial_cycling_counter_monthly.json (2023-01 through 2025-11 closed monthly counts)
    routes = [
        ("CYC-ZH-104", "Rottemeren-Noord Recreational Path", "Lansingerland"),
        ("CYC-ZH-119", "Kralingse Bos Ring Trail", "Rotterdam"),
        ("CYC-ZH-127", "Delftse Hout North Loop", "Delft"),
        ("CYC-ZH-141", "Meijendel Coastal Dune Route", "Wassenaar"),
        ("CYC-ZH-158", "Midden-Delfland Polder Path", "Midden-Delfland"),
        ("CYC-ZH-166", "Vlietlanden Canal Towpath", "Leidschendam"),
        ("CYC-ZH-182", "Reeuwijkse Plassen Greenway", "Gouda"),
        ("CYC-ZH-195", "Biesbosch North Dyke Trail", "Dordrecht"),
        ("CYC-ZH-211", "Krimpenerwaard Lekdijk Track", "Krimpenerwaard"),
        ("CYC-ZH-229", "Zoetermeerse Plas Perimeter", "Zoetermeer"),
        ("CYC-ZH-243", "Westland Coastal Dune Path", "Westland"),
        ("CYC-ZH-261", "Alblasserwaard Windmill Path", "Alblasserdam"),
    ]
    cycling_records = []
    for yr in (2023, 2024, 2025):
        max_mo = 11 if yr == 2025 else 12
        for mo in range(1, max_mo + 1):
            season = 1.0 + 0.58 * np.sin(2.0 * np.pi * (mo - 4) / 12.0)
            for rid, rname, muni in routes:
                base = rng.uniform(14500.0, 48200.0)
                cnt = int(round(base * season * rng.uniform(0.88, 1.14)))
                ebike_pct = round(float(rng.uniform(28.4, 47.9)), 1)
                cycling_records.append({
                    "counter_id": rid,
                    "route_name": rname,
                    "municipality": muni,
                    "year_month": f"{yr}-{mo:02d}",
                    "monthly_passages": cnt,
                    "ebike_share_pct": ebike_pct,
                    "sensor_uptime_pct": round(float(rng.uniform(96.1, 99.9)), 1),
                })

    # Distractor 2: zuid_holland_heritage_monuments.tsv (380 municipal listed-monument conservation rows)
    monument_epochs = [
        ("Canal Lock House", 1640, 1915),
        ("Brick Windmill", 1645, 1895),
        ("Historic Town Hall", 1585, 1890),
        ("Polder Pumping Station", 1845, 1938),
        ("17th-Century Warehouse", 1605, 1699),
        ("Parish Church Tower", 1585, 1795),
        ("Merchant Canal House", 1610, 1790),
        ("Railway Viaduct Arch", 1852, 1936),
    ]
    munis = [
        "Delft", "Rotterdam", "Den Haag", "Leiden", "Gouda", "Dordrecht",
        "Schiedam", "Vlaardingen", "Rijswijk", "Voorburg", "Alblasserdam", "Gorinchem",
    ]
    grades = ["Rijksmonument", "Gemeentelijk Monument", "Beschermd Stadsgezicht"]
    steps = rng.integers(5, 31, size=380)
    m_ids = 40200 + np.cumsum(steps)
    # Build valid Dutch business-day inspection dates strictly <= 2025-12-05 (before file mtime 2025-12-09)
    insp_bdays = []
    cur_d = dt.date(2023, 1, 2)
    while cur_d <= dt.date(2025, 12, 5):
        if cur_d.weekday() < 5 and (cur_d.month, cur_d.day) not in ((1, 1), (4, 27), (5, 5), (12, 24), (12, 25), (12, 26), (12, 31)):
            insp_bdays.append(cur_d)
        cur_d += dt.timedelta(days=1)

    heritage_rows = []
    for mid in rng.permutation(m_ids):
        cls_name, y_lo, y_hi = monument_epochs[int(rng.integers(0, len(monument_epochs)))]
        yr_built = int(rng.integers(y_lo, y_hi + 1))
        insp_date = insp_bdays[int(rng.integers(0, len(insp_bdays)))].isoformat()
        grant_eur = int(round(float(rng.lognormal(9.4, 0.72)) / 50.0) * 50)
        heritage_rows.append((
            f"MON-ZH-{int(mid)}",
            str(rng.choice(munis)),
            cls_name,
            str(rng.choice(grades, p=[0.42, 0.43, 0.15])),
            yr_built,
            insp_date,
            grant_eur,
        ))

    return {
        "cycling": {
            "source_register": "Provincie Zuid-Holland Recreatief Fietsnetwerk",
            "reporting_cutoff": "2025-11-30",
            "records": cycling_records,
        },
        "heritage_rows": heritage_rows,
    }


def simulate_all():
    return {
        "s1": simulate_step1_world(),
        "s2": simulate_step2_world(),
        "s3": simulate_step3_world(),
        "distractors": simulate_distractors(),
    }
