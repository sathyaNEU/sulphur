"""Ferralba Suministros' system exports for 2026, written around core.py's world (core.world()): the transport
system's booking log, the carriers' handheld feed, the goods-in desks' check-in log and roster, the handheld register,
the stock system's fortnightly counts and booked receipts, the claims register and the branch register. Every value an
estimator reads is core.py's own array; what this module adds is what the organisation's systems do around them:

  slots       booked ahead by the carriers' planners: each consignment its own drop, a driver's drops spaced through the
              day, the slot end on a quarter hour; nothing here reads a realised arrival, delay or loss
  stamps      the driver's arrival confirmation at the slot end plus core's oP, the desk's check-in at the slot end
              plus core's oR, both to the second; the proof of delivery after both; the collection at the centre
              before the run
  mess        re-sent handheld batches on three platforms, one platform on UTC, codes typed differently by two
              platforms, re-bookings kept beside the booking in force, cancelled and refused consignments, branch
              codes renumbered in March and kept old in the stock system until the next count

All of it is reversed exactly by reader.py.
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402

ORG = "Ferralba Suministros"
SEED = 310631                      # the pack's own draws (codes, slots, mess); core.SEED is the world's
C, J, NCAT, NWIN, DAYS, NDRV = core.C, core.J, core.NCAT, core.NWIN, core.DAYS, core.NDRV

CARRIERS = [  # contract code, name, the platform's code prefix for drivers
    ("TAN", "Transportes Arlanzón Norte", "TAN"),
    ("CLV", "Cargas Levantia", "CLV"),
    ("RCZ", "Rutas Cierzo", "RCZ"),
    ("MSC", "Meseta Carga", "MSC"),
    ("BTT", "Bética Trans", "BTT"),
    ("GDP", "Galaica de Portes", "GDP"),
]
CODE = [c[0] for c in CARRIERS]
NAME = [c[1] for c in CARRIERS]
REGIONS = ["Norte", "Levante", "Ebro", "Centro", "Sur", "Noroeste"]
RESEND = (1, 2, 4)                 # platforms that re-send a batch after a lost connection
UTC_PLATFORM = 5                   # the platform hosted abroad exports UTC
NOPAD = 1                          # this platform drops the leading zeros of a driver number
LOWER = 3                          # this platform writes device codes in lower case
CATS = [  # core's category order: code, name
    ("FIT", "Pipe and fittings"),
    ("CAL", "Heating and boilers"),
    ("SAN", "Sanitaryware"),
    ("CLI", "Air conditioning"),
    ("CAB", "Cable and wiring"),
    ("HER", "Power tools"),
    ("ILU", "Lighting"),
    ("GRI", "Taps and bathroom fittings"),
]
OLD_MODEL, NEW_MODEL = "MT-4", "MT-7"
TOWNS = {
    0: ["Burgos Villalonquéjar", "Valladolid Argales", "León Trobajo", "Salamanca El Montalvo", "Santander Candina",
        "Vitoria-Gasteiz Júndiz", "Bilbao Zorrotzaurre", "Logroño Cantabria", "Palencia", "Burgos Gamonal",
        "Valladolid La Victoria", "Ponferrada", "Zamora", "Torrelavega", "Barakaldo", "Miranda de Ebro",
        "Aranda de Duero", "Segovia", "Ávila", "Soria", "Medina del Campo", "Laguna de Duero", "Astorga",
        "La Bañeza", "Benavente", "Toro", "Salamanca Prosperidad", "Béjar", "Ciudad Rodrigo", "Cuéllar", "Arévalo",
        "Almazán", "Logroño Portalada", "Calahorra", "Haro", "Santo Domingo de la Calzada", "Arnedo",
        "Castro Urdiales", "Laredo", "Reinosa", "Vitoria-Gasteiz Ali-Gobeo", "Llodio", "Basauri", "Durango", "Getxo",
        "Amurrio", "Briviesca", "Medina de Pomar", "Aguilar de Campoo", "Sahagún", "Tordesillas"],
    1: ["Valencia Vara de Quart", "Paterna Fuente del Jarro", "Castellón Ciudad del Transporte",
        "Alicante Las Atalayas", "Elche Carrús", "Murcia El Palmar", "Cartagena", "Albacete Campollano",
        "Valencia Benimàmet", "Murcia Espinardo", "Gandia", "Torrent", "Sagunto", "Lorca", "Elche Parque Empresarial",
        "Vila-real", "Alzira", "Orihuela", "Benidorm", "Manises", "Xàtiva", "Ontinyent", "Requena", "Llíria", "Sueca",
        "Burjassot", "Quart de Poblet", "Vinaròs", "Burriana", "Onda", "Benicarló", "Alcoy", "Elda", "Villena",
        "Torrevieja", "Dénia", "Novelda", "Ibi", "Molina de Segura", "Alcantarilla", "Yecla", "Jumilla", "Cieza",
        "Caravaca de la Cruz", "Águilas", "Mazarrón", "Totana", "San Javier", "Almansa", "Hellín", "Petrer"],
    2: ["Zaragoza Plaza", "Zaragoza Malpica", "Pamplona Landaben", "Huesca", "Lleida El Segre", "Tarragona Francolí",
        "Zaragoza Cogullada", "Reus", "Pamplona Mutilva", "Teruel", "Tudela", "Utebo", "Calatayud", "Monzón",
        "Lleida Cappont", "Cuarte de Huerva", "La Muela", "Ejea de los Caballeros", "Tarazona", "Caspe", "Alcañiz",
        "Andorra", "Calamocha", "Barbastro", "Fraga", "Jaca", "Sabiñánigo", "Binéfar", "Graus", "Estella", "Tafalla",
        "Alsasua", "Peralta", "Sangüesa", "Balaguer", "Tàrrega", "Mollerussa", "Cervera", "La Seu d'Urgell",
        "Tortosa", "Amposta", "Valls", "Cambrils", "El Vendrell", "Mequinenza", "Borja", "Alagón", "Zuera", "Daroca",
        "Belchite"],
    3: ["Madrid Vallecas", "Madrid Villaverde", "Getafe", "Alcalá de Henares", "Toledo Santa María de Benquerencia",
        "Guadalajara", "Ciudad Real", "Badajoz", "Cáceres", "Madrid Fuencarral", "Leganés", "Móstoles", "Fuenlabrada",
        "Torrejón de Ardoz", "Coslada", "Talavera de la Reina", "Mérida", "Alcobendas", "Arganda del Rey",
        "Alcorcón", "San Fernando de Henares", "Las Rozas", "Collado Villalba", "Aranjuez", "Valdemoro", "Parla",
        "Navalcarnero", "Illescas", "Seseña", "Torrijos", "Ocaña", "Azuqueca de Henares", "Sigüenza", "Cuenca",
        "Tarancón", "Puertollano", "Valdepeñas", "Alcázar de San Juan", "Tomelloso", "Manzanares", "Daimiel",
        "Don Benito", "Plasencia", "Navalmoral de la Mata", "Zafra", "Almendralejo", "Trujillo", "Coria",
        "Villanueva de la Serena", "Quintanar de la Orden"],
    4: ["Sevilla Store", "Sevilla La Isla", "Málaga Guadalhorce", "Córdoba Las Quemadas", "Granada Juncaril",
        "Jerez de la Frontera", "Almería La Juaida", "Huelva", "Jaén", "Dos Hermanas", "Málaga Santa Teresa",
        "Algeciras", "Marbella", "Córdoba Chinales", "Granada Asegra", "El Ejido", "Alcalá de Guadaíra", "Motril",
        "Linares", "Écija", "Utrera", "Carmona", "Lebrija", "Lepe", "Almonte", "Cádiz", "El Puerto de Santa María",
        "La Línea de la Concepción", "Chiclana de la Frontera", "Sanlúcar de Barrameda", "Lucena", "Montilla",
        "Puente Genil", "Pozoblanco", "Fuengirola", "Vélez-Málaga", "Antequera", "Ronda", "Estepona", "Loja", "Baza",
        "Guadix", "Úbeda", "Andújar", "Martos", "Roquetas de Mar", "Vícar", "Huércal-Overa", "Níjar", "Osuna"],
    5: ["A Coruña Pocomaco", "Vigo Balaídos", "Santiago Tambre", "Oviedo Olloniego", "Gijón Tremañes",
        "Ourense San Cibrao", "Lugo O Ceao", "Pontevedra", "Avilés", "A Coruña Sabón", "Vigo Valadares", "Ferrol",
        "Gijón Roces", "Siero Bobes", "Arteixo", "Narón", "Porriño", "Vilagarcía de Arousa", "Langreo", "Mieres",
        "Betanzos", "Carballo", "Ribeira", "Noia", "Monforte de Lemos", "Viveiro", "Vilalba", "O Barco de Valdeorras",
        "Verín", "O Carballiño", "Cangas", "Lalín", "Tui", "A Estrada", "Sanxenxo", "Llanes", "Cangas del Narcea",
        "Navia", "Luarca", "Grado", "Villaviciosa", "Ribadeo", "Sarria", "Chantada", "Xinzo de Limia", "Ponteareas",
        "Marín", "Ordes", "As Pontes", "Pola de Siero"],
}
# 2026's working calendar at the distribution centres: Monday to Saturday, less these days
CLOSED = ["2026-01-01", "2026-01-06", "2026-04-02", "2026-04-03", "2026-04-06", "2026-05-01", "2026-08-15",
          "2026-10-12", "2026-11-02", "2026-12-07", "2026-12-08", "2026-12-24", "2026-12-25"]
RENUMBERED_ON = dt.date(2026, 3, 16)
EPOCH = dt.date(2026, 1, 1)


def workdays():
    out, d = [], EPOCH
    shut = set(CLOSED)
    while d.year == 2026:
        if d.weekday() < 6 and d.isoformat() not in shut:
            out.append(d)
        d += dt.timedelta(days=1)
    assert len(out) == DAYS, len(out)
    return out


WORKDAYS = workdays()
COUNT_DATES = [dt.date(2026, 1, 10) + dt.timedelta(days=14 * k) for k in range(NWIN)]   # every second Saturday
FIRST_NEW_CYCLE = next(k for k, d in enumerate(COUNT_DATES) if d > RENUMBERED_ON) + 1   # cycles from here on new codes

FILES = {
    "consignments": "consignments_2026.csv",
    "events": "handheld_events_2026.csv",
    "goodsin": "goods_in_log_2026.csv",
    "roster": "desk_roster_2026.csv",
    "register": "handheld_register.csv",
    "counts": "stock_counts_2026.csv",
    "receipts": "receipts_booked_2026.csv",
    "claims": "claims_2026.csv",
    "branches": "branches.csv",
    "fuel": "fuel_surcharge_index_2026.csv",
    "inspections": "vehicle_inspections_2026.csv",
}


def _distinct(rng, lo, hi, k):
    return rng.choice(np.arange(lo, hi), size=k, replace=False)


def _stamp(sec):
    """Seconds after 2026-01-01 00:00 (wall clock) as 'YYYY-MM-DD HH:MM:SS'."""
    t = np.datetime64("2026-01-01T00:00:00") + np.asarray(sec, dtype=np.int64).astype("timedelta64[s]")
    return np.char.replace(t.astype(str), "T", " ")


def utc_offset(sec):
    """Madrid's offset from UTC in seconds at a wall-clock time (summer time from 29 March 03:00 to 25 October
    03:00, 2026)."""
    a = (dt.datetime(2026, 3, 29, 3) - dt.datetime(2026, 1, 1)).total_seconds()
    b = (dt.datetime(2026, 10, 25, 3) - dt.datetime(2026, 1, 1)).total_seconds()
    sec = np.asarray(sec)
    return np.where((sec >= a) & (sec < b), 7200, 3600)


def layout(w):
    """Every draw the pack makes beside the world: codes, names, slots, stamps' clock positions, the mess. Reads the
    world's assignment of consignments to carrier, branch, driver and day, and the stamps' offsets from the slot end;
    never the arrival, either delay or the loss."""
    rng = np.random.default_rng(SEED)
    P = {}
    n = w["n"]
    car, brn, drv, day, st = w["car"], w["brn"], w["drv"], w["day"], w["st"]
    # ---- branches: codes, names, renumbering, slot lengths
    code = _distinct(rng, 1101, 4990, J)
    renum = np.zeros(J, bool)
    renum[rng.choice(J, 64, replace=False)] = True
    old = np.where(renum, _distinct(rng, 6101, 7990, J), code)
    names, town_i = [], np.zeros(J, int)
    used = {r: 0 for r in range(C)}
    for t in (0, 1):                                  # the large (direct) branches take the region's first names
        for j in np.where(w["bt"] == t)[0]:
            r = int(w["region"][j])
            names.append((j, TOWNS[r][used[r]]))
            used[r] += 1
    bname = [""] * J
    for j, nm in names:
        bname[j] = nm
    slot_len = np.where(w["bt"] == 0, rng.choice([60, 90], J, p=[0.7, 0.3]), 120)
    P.update(bcode=code, bold=old, renum=renum, bname=bname, slot_len=slot_len)
    # ---- drivers, devices, clerks
    dnum = np.concatenate([np.sort(_distinct(rng, 120, 9800, NDRV)) for _ in range(C)])
    dcode = ["%s-%04d" % (CODE[d // NDRV], dnum[d]) for d in range(C * NDRV)]
    sw = w["sw"]
    dev_old = np.full(C * NDRV, -1)
    dev_new = np.full(C * NDRV, -1)
    serial = _distinct(rng, 100000, 999999, 2 * C * NDRV)
    k = 0
    for d in range(C * NDRV):
        if sw[d] > 0:
            dev_old[d] = serial[k]; k += 1
        if sw[d] < 10 ** 6:
            dev_new[d] = serial[k]; k += 1
    k1_old = serial[k:k + NDRV]                       # the first carrier's old handhelds, returned in 2025
    P.update(dcode=dcode, dev_old=dev_old, dev_new=dev_new, k1_old=k1_old)
    nclerk = rng.integers(2, 5, J)
    clerk = [["E%05d" % x for x in _distinct(rng, 10000, 99999, int(nclerk[j]))] for j in range(J)]
    P["clerk"] = clerk
    # ---- the slots: every consignment is its own drop, a driver's drops of the day spaced through it in an order
    #      the planner sets, each slot end on a quarter hour; within a round a lorry held up on an early drop runs late on
    #      the later ones, so a round's drops take its slots in the order they run late
    e = np.zeros(n, np.int64)                         # slot end, minutes after midnight
    coll = np.zeros(n, np.int64)                      # the run's collection at the centre, seconds after midnight
    key = drv * DAYS + day
    order = np.argsort(key, kind="stable")
    ks = key[order]
    starts = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]
    ends = np.r_[starts[1:], n]
    for s, t in zip(starts, ends):
        idx = order[s:t]
        m = len(idx)
        S = rng.uniform(135.0, 215.0)
        if m > 1:                                    # a duty day of thirteen hours at most, collection to last drop
            S = min(S, 540.0 / (m - 1))
        latest = 1260.0 - S * (m - 1)
        first = 450.0 + max(latest - 450.0, 30.0) * rng.beta(1.4, 2.6)
        ends_ = np.round((first + np.arange(m) * S + np.abs(rng.normal(0, 6, m))) / 15.0) * 15.0
        rng.permutation(m)                           # the round's drops in the planner's order: a lorry held up
        ends_ = np.sort(ends_)[np.argsort(np.argsort(w["L"][idx], kind="stable"), kind="stable")]  # early runs late after
        e[idx] = ends_.astype(np.int64)
        j1 = idx[int(np.argmin(ends_))]
        c0 = (int(ends_.min()) - int(slot_len[brn[j1]])) * 60 - int(rng.integers(90 * 60, 150 * 60))
        coll[idx] = c0
    P.update(e=e, coll=coll)
    # ---- the stamps on the wall clock, seconds after 2026-01-01 00:00
    dsec = np.array([(d - EPOCH).days * 86400 for d in WORKDAYS], np.int64)[day]
    end_s = dsec + e * 60
    kP = np.rint(w["oP"] * 60.0).astype(np.int64)
    kR = np.rint(w["oR"] * 60.0).astype(np.int64)
    assert np.array_equal(kP / 60.0, w["oP"]) and np.array_equal(kR / 60.0, w["oR"])
    tP, tR = end_s + kP, end_s + kR
    tPOD = np.maximum(tP, tR) + rng.integers(90, 541, n)
    tCOL = dsec + coll + rng.integers(0, 18 * 60, n)
    assert (tCOL < np.minimum(tP, tR)).all()
    P.update(dsec=dsec, end_s=end_s, tP=tP, tR=tR, tPOD=tPOD, tCOL=tCOL)
    # ---- consignment ids in order of first booking, bookings and re-bookings, cancelled and refused consignments
    rebook = rng.random(n) < 0.042
    # a re-booking moves the slot to another working day near it, and is itself made before both days
    wd_sec = np.array([(d - EPOCH).days * 86400 for d in WORKDAYS], np.int64)
    sday = np.clip(day + rng.choice([-2, -1, 1, 2, 3], n), 0, DAYS - 1)
    sday = np.where(sday == day, np.where(day > 0, day - 1, day + 1), sday)
    smin = np.clip(e + rng.choice([-120, -60, 60, 120, 180], n), 450, 1260)
    first_slot_end = np.where(rebook, wd_sec[sday] + smin * 60, end_s)
    before = np.where(rebook, np.minimum(wd_sec[sday], dsec), dsec)
    booked = before - rng.integers(1, 6, n) * 86400 + rng.integers(7 * 3600, 19 * 3600, n)
    first_booked = np.where(rebook, booked - rng.integers(1, 4, n) * 86400 - rng.integers(0, 3 * 3600, n), booked)
    P.update(booked=booked, rebook=rebook, first_slot_end=first_slot_end, first_booked=first_booked)
    n_x = int(round(n * 0.0172))
    n_r = int(round(n * 0.0041))
    tmpl = rng.integers(0, n, n_x + n_r)
    P["extra"] = {"tmpl": tmpl, "status": np.r_[np.full(n_x, "cancelled"), np.full(n_r, "refused by carrier")],
                  "day": rng.integers(0, DAYS, n_x + n_r),
                  "end_min": (rng.integers(28, 84, n_x + n_r) * 15).astype(np.int64),
                  "lead": rng.integers(1, 6, n_x + n_r) * 86400 - rng.integers(7 * 3600, 19 * 3600, n_x + n_r),
                  "charge": np.round(np.exp(rng.normal(4.0, 0.5, n_x + n_r)), 2)}
    all_first = np.r_[first_booked, (np.array([(WORKDAYS[d] - EPOCH).days * 86400 for d in P["extra"]["day"]])
                                     - P["extra"]["lead"])]
    rank = np.argsort(np.argsort(all_first, kind="stable"), kind="stable")
    num = 26000000 + np.cumsum(rng.integers(1, 4, len(all_first)))[rank]
    P["cid"] = np.array(["FS%08d" % x for x in num])
    pallets = np.maximum(1, np.rint(w["charge"] / 31.0 * np.exp(rng.normal(0, 0.28, n)))).astype(int)
    P["pallets"] = np.minimum(pallets, 33)
    P["kg"] = np.rint(P["pallets"] * rng.uniform(140, 610, n)).astype(int)
    # ---- re-sent handheld batches: a device's whole day sent twice on three platforms
    P["resend_day"] = (np.isin(car, RESEND)) & (rng.random(C * NDRV * DAYS) < 0.022)[key]
    # ---- each consignment's clerk at the desk, from the day's roster
    two = w["two"]
    on = {}
    for j in range(J):
        on[j] = [rng.choice(len(clerk[j]), 2 if two[j, dd] else 1, replace=False) for dd in range(DAYS)]
    P["on_duty"] = on
    pick = rng.integers(0, 2, n)
    P["clerk_of"] = np.array([clerk[brn[i]][on[brn[i]][day[i]][pick[i] % len(on[brn[i]][day[i]])]] for i in range(n)])
    # ---- claims: a date inside the count cycle the claim is lodged for
    P["claim_day"] = rng.integers(6, 29, (C, J, NCAT, NWIN))
    return P


# ------------------------------------------------------------------------------------------------- writers
def _write(path, header, cols):
    """A CSV the way the exporting system writes it: comma separated, a header, no index, UTF-8, LF."""
    n = len(cols[0])
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(",".join(header) + "\n")
        rows = zip(*[np.asarray(c).astype(str) for c in cols])
        f.write("".join(",".join(r) + "\n" for r in rows))
    return n


def code_on(P, j, sec):
    """The branch code in force at a wall-clock second."""
    cut = (RENUMBERED_ON - EPOCH).days * 86400
    return np.where(np.asarray(sec) < cut, P["bold"][j], P["bcode"][j])


def write_consignments(path, w, P):
    n = w["n"]
    car, brn = w["car"], w["brn"]
    sl = P["slot_len"][brn] * 60
    rows = []
    # the booking in force for every delivered consignment
    cid = P["cid"][:n]
    br_now = code_on(P, brn, P["end_s"])
    for i_set, status, end_s, booked in (
            (np.where(P["rebook"])[0], "superseded", P["first_slot_end"], P["first_booked"]),
            (np.arange(n), "confirmed", P["end_s"], P["booked"])):
        rows.append(dict(cid=cid[i_set], car=car[i_set], br=br_now[i_set], start=end_s[i_set] - sl[i_set],
                         end=end_s[i_set], booked=booked[i_set], bstat=np.full(len(i_set), status),
                         cstat=np.full(len(i_set), "delivered"), charge=w["charge"][i_set],
                         pal=P["pallets"][i_set], kg=P["kg"][i_set]))
    X = P["extra"]
    t = X["tmpl"]
    xs = np.array([(WORKDAYS[d] - EPOCH).days * 86400 for d in X["day"]], np.int64) + X["end_min"] * 60
    rows.append(dict(cid=P["cid"][n:], car=car[t], br=code_on(P, brn[t], xs), start=xs - P["slot_len"][brn[t]] * 60,
                     end=xs, booked=xs - X["end_min"] * 60 - X["lead"],
                     bstat=np.full(len(t), "cancelled"), cstat=X["status"], charge=X["charge"],
                     pal=np.maximum(1, np.rint(X["charge"] / 31.0)).astype(int),
                     kg=np.rint(np.maximum(1, np.rint(X["charge"] / 31.0)) * 380).astype(int)))
    cat = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    o = np.lexsort((cat["booked"], cat["cid"]))
    cat = {k: v[o] for k, v in cat.items()}
    bref = np.array(["BK%07d" % x for x in 3000000 + np.cumsum(np.random.default_rng(SEED + 1).integers(1, 3, len(o)))])
    return _write(path, ["consignment_id", "booking_ref", "carrier_code", "branch_code", "slot_start", "slot_end",
                         "booked_at", "booking_status", "consignment_status", "carriage_eur", "pallets",
                         "gross_weight_kg"],
                  [cat["cid"], bref, np.array(CODE)[cat["car"]], cat["br"], _stamp(cat["start"]), _stamp(cat["end"]),
                   _stamp(cat["booked"]), cat["bstat"], cat["cstat"], np.char.mod("%.2f", cat["charge"]),
                   cat["pal"], cat["kg"]])


def device_code(P, d, new, platform):
    serial = np.where(new == 1, P["dev_new"][d], P["dev_old"][d])
    out = np.char.add("HH", np.char.zfill(serial.astype(str), 6))
    return np.where(platform == LOWER, np.char.lower(out), out)


def driver_code_as_sent(P, d):
    s = np.array(P["dcode"])[d]
    plat = d // NDRV
    stripped = np.char.add(np.char.add(np.array(CODE)[plat], "-"), np.char.lstrip(np.char.partition(s, "-")[:, 2], "0"))
    return np.where(plat == NOPAD, stripped, s)


def write_events(path, w, P):
    n = w["n"]
    car, drv = w["car"], w["drv"]
    t = np.r_[P["tCOL"], P["tP"], P["tPOD"]]
    i = np.r_[np.arange(n), np.arange(n), np.arange(n)]
    kind = np.r_[np.full(n, "COLL"), np.full(n, "ARR_CONF"), np.full(n, "POD")]
    plat = car[i]
    # an event's id: the platform's own counter, in order of the event
    eid = np.empty(len(t), object)
    rng = np.random.default_rng(SEED + 2)
    for c in range(C):
        m = np.where(plat == c)[0]
        m = m[np.lexsort((kind[m], t[m]))]
        eid[m] = ["%s%09d" % (CODE[c][0], x) for x in 4000000 + np.cumsum(rng.integers(1, 6, len(m)))]
    # re-sent batches: every event of a device's day, sent a second time
    dup = np.where(P["resend_day"][i])[0]
    idx = np.r_[np.arange(len(t)), dup]
    tt, ii, kk, ee = t[idx], i[idx], kind[idx], eid[idx]
    shown = np.where(car[ii] == UTC_PLATFORM, tt - utc_offset(tt), tt)
    o = np.lexsort((ee.astype(str), tt))
    ii, kk, ee, shown = ii[o], kk[o], ee[o], shown[o]
    return _write(path, ["event_id", "consignment_id", "device_code", "driver_code", "event_type", "event_time"],
                  [ee, P["cid"][ii], device_code(P, drv[ii], w["new"][ii], car[ii]), driver_code_as_sent(P, drv[ii]),
                   kk, _stamp(shown)])


def write_goodsin(path, w, P):
    o = np.argsort(P["tR"], kind="stable")
    return _write(path, ["consignment_id", "branch_code", "checked_in_at", "clerk_code"],
                  [P["cid"][o], code_on(P, w["brn"][o], P["tR"][o]), _stamp(P["tR"][o]), P["clerk_of"][o]])


def write_roster(path, w, P):
    rows_b, rows_d, rows_n, rows_c = [], [], [], []
    for dd in range(DAYS):
        sec = (WORKDAYS[dd] - EPOCH).days * 86400
        for j in np.argsort(P["bcode"]):
            on = P["on_duty"][j][dd]
            rows_b.append(code_on(P, j, sec)); rows_d.append(WORKDAYS[dd].isoformat())
            rows_n.append(len(on)); rows_c.append(";".join(P["clerk"][j][k] for k in sorted(on)))
    return _write(path, ["branch_code", "work_date", "clerks_on_goods_in", "clerk_codes"],
                  [np.array(rows_b), np.array(rows_d), np.array(rows_n), np.array(rows_c)])


def write_register(path, w, P):
    sw = w["sw"]
    rng = np.random.default_rng(SEED + 3)
    rows = []
    for d in range(C * NDRV):
        c = d // NDRV
        clock = "UTC" if c == UTC_PLATFORM else "Europe/Madrid"
        if sw[d] > 0:
            issued = dt.date(2019, 3, 1) + dt.timedelta(days=int(rng.integers(0, 1100)))
            ret = WORKDAYS[sw[d]].isoformat() if sw[d] < 10 ** 6 else ""
            rows.append(("HH%06d" % P["dev_old"][d], P["dcode"][d], CODE[c], OLD_MODEL, issued.isoformat(), ret, clock))
        if sw[d] < 10 ** 6:
            rows.append(("HH%06d" % P["dev_new"][d], P["dcode"][d], CODE[c], NEW_MODEL,
                         WORKDAYS[sw[d]].isoformat() if sw[d] > 0 else
                         (dt.date(2025, 9, 15) + dt.timedelta(days=int(rng.integers(0, 80)))).isoformat(), "", clock))
        if c == 0:
            issued = dt.date(2019, 2, 1) + dt.timedelta(days=int(rng.integers(0, 900)))
            rows.append(("HH%06d" % P["k1_old"][d], P["dcode"][d], CODE[c], OLD_MODEL, issued.isoformat(),
                         rows[-1][4], clock))
    rows.sort()
    return _write(path, ["device_code", "driver_code", "carrier_code", "model", "issued_on", "returned_on",
                         "platform_clock"], [np.array(x) for x in zip(*rows)])


def _cycle_code(j, k, P):
    return np.where(k + 1 < FIRST_NEW_CYCLE, P["bold"][j], P["bcode"][j])


def write_counts(path, w, P):
    S, K, Y = w["S"], w["K"], w["Y"]
    jj, cc, kk = np.meshgrid(np.arange(J), np.arange(NCAT), np.arange(NWIN), indexing="ij")
    jj, cc, kk = jj.ravel(), cc.ravel(), kk.ravel()
    br = _cycle_code(jj, kk, P)
    o = np.lexsort((cc, br, kk))
    jj, cc, kk, br = jj[o], cc[o], kk[o], br[o]
    s = S[jj, cc, kk].astype(np.int64); k_ = K[jj, cc, kk].astype(np.int64); y = Y[jj, cc, kk].astype(np.int64)
    return _write(path, ["branch_code", "category_code", "count_cycle", "count_date", "units_sold_in_cycle",
                         "book_stock_units", "counted_stock_units", "count_loss_units"],
                  [br, np.array([CATS[c][0] for c in cc]), kk + 1, np.array([COUNT_DATES[k].isoformat() for k in kk]),
                   s, k_ + y, k_, y])


def write_receipts(path, w, P):
    Uc, door = w["Uc"].astype(np.int64), w["door"].astype(np.int64)
    cc_, jj, ca, kk = np.nonzero(Uc > 0)
    br = _cycle_code(jj, kk, P)
    o = np.lexsort((cc_, ca, br, kk))
    cc_, jj, ca, kk, br = cc_[o], jj[o], ca[o], kk[o], br[o]
    adv = Uc[cc_, jj, ca, kk]
    booked = adv - door[cc_, jj, ca, kk]
    return _write(path, ["branch_code", "category_code", "count_cycle", "carrier_code", "units_advised",
                         "units_booked_in"],
                  [br, np.array([CATS[c][0] for c in ca]), kk + 1, np.array(CODE)[cc_], adv, booked])


def write_claims(path, w, P):
    cl = w["claims"]
    cc_, jj, ca, kk = np.nonzero(cl > 0)
    day0 = np.array([(COUNT_DATES[k] - dt.timedelta(days=13) - EPOCH).days for k in kk])
    raised = day0 + P["claim_day"][cc_, jj, ca, kk]
    dates = np.array([(EPOCH + dt.timedelta(days=int(x))).isoformat() for x in raised])
    br = _cycle_code(jj, kk, P)
    o = np.lexsort((ca, cc_, br, raised))
    # the register's numbers run on with the odd one voided after it was issued
    step = 1 + (np.random.default_rng(SEED + 23).random(len(o)) < 0.031)
    ref = np.array(["CL26-%05d" % x for x in np.cumsum(step)])
    return _write(path, ["claim_ref", "raised_on", "branch_code", "carrier_code", "category_code", "count_cycle",
                         "units_claimed"],
                  [ref, dates[o], br[o], np.array(CODE)[cc_[o]], np.array([CATS[c][0] for c in ca[o]]), kk[o] + 1,
                   cl[cc_, jj, ca, kk][o]])


def goods_in_hours(w, P):
    """Each branch's goods-in hours as the branch publishes them: from its earliest slot start or check-in to its
    latest check-in, to the half hour."""
    brn = w["brn"]
    start_min = (P["end_s"] - P["slot_len"][brn] * 60 - P["dsec"]) // 60
    ci_min = (P["tR"] - P["dsec"]) // 60
    lo = np.full(J, 10 ** 9); hi = np.zeros(J)
    np.minimum.at(lo, brn, np.minimum(start_min, ci_min)); np.maximum.at(hi, brn, ci_min)
    lo = (lo // 30) * 30; hi = np.minimum(((hi + 29) // 30) * 30, 23 * 60 + 30)
    return ["%02d:%02d-%02d:%02d" % (a // 60, a % 60, b // 60, b % 60) for a, b in zip(lo, hi.astype(int))]


def write_branches(path, w, P):
    hours = goods_in_hours(w, P)
    o = np.argsort(P["bcode"])
    return _write(path, ["branch_code", "previous_code", "code_changed_on", "branch_name", "region", "lane_type",
                         "receiving", "goods_in_hours"],
                  [P["bcode"][o], np.where(P["renum"][o], P["bold"][o], ""),
                   np.where(P["renum"][o], RENUMBERED_ON.isoformat(), ""),
                   np.array(['"%s"' % P["bname"][j] if "," in P["bname"][j] else P["bname"][j] for j in o]),
                   np.array([REGIONS[r] for r in w["region"][o]]),
                   np.where(w["bt"][o] == 0, "direct", "cross-dock"),
                   np.where(w["bt"][o] == 0, "door count", "advice note"), np.array([hours[j] for j in o])])


# ------------------------------------------------------------------------------------------------- distractors
def write_fuel(path):
    """The carriers' fuel surcharge index as Purchasing keeps it, month by month (the contract's clause 9)."""
    rng = np.random.default_rng(SEED + 4)
    months, idx, sur, diesel = [], [], [], []
    base = 1.412
    p = 1.468
    for m in range(1, 13):
        p = p * np.exp(rng.normal(0.002, 0.021))
        months.append("2026-%02d" % m)
        diesel.append("%.3f" % p)
        ix = 100.0 * p / base
        idx.append("%.1f" % ix)
        sur.append("%.2f" % max(0.0, 0.35 * (ix - 100.0)))
    return _write(path, ["month", "diesel_eur_per_litre_ex_vat", "index_jan2025_100", "fuel_surcharge_pct"],
                  [np.array(months), np.array(diesel), np.array(idx), np.array(sur)])


def write_inspections(path, w):
    """Roadworthiness inspections (ITV) of the vehicles the carriers declared under the contract, 2026."""
    rng = np.random.default_rng(SEED + 5)
    letters = "BCDFGHJKLMNPRSTVWXYZ"
    rows = []
    stations = {0: ["ITV Burgos Villalonquéjar", "ITV Valladolid", "ITV León"],
                1: ["ITV Valencia Silla", "ITV Murcia", "ITV Alicante"],
                2: ["ITV Zaragoza Malpica", "ITV Huesca", "ITV Pamplona"],
                3: ["ITV Getafe", "ITV Toledo", "ITV Alcalá"],
                4: ["ITV Sevilla", "ITV Córdoba", "ITV Málaga"],
                5: ["ITV Vigo", "ITV A Coruña", "ITV Oviedo"]}
    defects = ["", "", "", "", "brake imbalance, rear axle", "tyre tread below limit", "headlamp aim",
               "windscreen chip", "exhaust leak", "suspension bush wear", "load securing points"]
    for c in range(C):
        nveh = int(rng.integers(38, 61))
        for v in range(nveh):
            plate = "%04d %s" % (rng.integers(0, 10000), "".join(rng.choice(list(letters), 3)))
            d = dt.date(2026, 1, 2) + dt.timedelta(days=int(rng.integers(0, 355)))
            dfc = defects[int(rng.integers(0, len(defects)))]
            res = "favourable" if not dfc else ("favourable with minor defects" if rng.random() < 0.7 else
                                                "unfavourable")
            rows.append((d.isoformat(), CODE[c], plate, ["rigid 12 t", "rigid 18 t", "articulated 40 t"][
                int(rng.integers(0, 3))], stations[c][int(rng.integers(0, 3))], res, dfc))
            if res == "unfavourable":
                d2 = d + dt.timedelta(days=int(rng.integers(3, 20)))
                if d2.year == 2026:
                    rows.append((d2.isoformat(), CODE[c], plate, rows[-1][3], rows[-1][4], "favourable", ""))
    rows.sort()
    return _write(path, ["inspection_date", "carrier_code", "vehicle_registration", "vehicle_type", "station",
                         "result", "defects_noted"],
                  [np.array(['"%s"' % x if "," in x else x for x in col]) for col in zip(*rows)])


def write_all(target, w):
    P = layout(w)
    T = lambda k: os.path.join(target, FILES[k])
    P["rows"] = {
        "consignments": write_consignments(T("consignments"), w, P),
        "events": write_events(T("events"), w, P),
        "goodsin": write_goodsin(T("goodsin"), w, P),
        "roster": write_roster(T("roster"), w, P),
        "register": write_register(T("register"), w, P),
        "counts": write_counts(T("counts"), w, P),
        "receipts": write_receipts(T("receipts"), w, P),
        "claims": write_claims(T("claims"), w, P),
        "branches": write_branches(T("branches"), w, P),
        "fuel": write_fuel(T("fuel")),
        "inspections": write_inspections(T("inspections"), w),
    }
    return P
