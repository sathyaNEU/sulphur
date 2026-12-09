"""The system exports in target/, each written as its system writes it from core.py's world:

  tenancy_register.csv                 housing system: every tenancy running on or after 1 January 1972
  voids_2019_2024.csv                  housing system: every void from January 2019
  epc_certificates.csv                 asset system: every certificate lodged for a home, with corrected re-lodgements
  works_log.csv                        asset system: every completed improvement job since 2008
  properties.csv                       asset system: the homes
  estates.csv                          the estates' names and codes in the two systems
  responsive_repairs_2024.csv          housing system: responsive repair jobs raised in 2024
  rent_account_snapshot_2024_12.csv    housing system: rent accounts at 31 December 2024
"""
import csv
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
PASS_ON = ("succession", "mutual exchange")
CODED = {"moved out": "Moved out", "transfer": "Transfer", "died": "Died", "moved into care": "Moved into care",
         "eviction": "Eviction", "abandoned": "Abandoned", "succession": "Succession",
         "mutual exchange": "Mutual exchange"}
LEGACY = {"moved out": "TERM", "transfer": "TRF", "died": "DECD", "moved into care": "CARE", "eviction": "EVIC",
          "abandoned": "ABAN", "succession": "SUCC", "mutual exchange": "MX"}
TYPED = {"moved out": ["moved out - private rent", "Moved out (notice given)", "left to live with family",
                       "bought own home", "moved out of area"],
         "transfer": ["transferred - medical", "Transfer to larger property", "internal transfer"],
         "died": ["Tenant deceased", "deceased", "RIP - sole tenant", "tenant passed away"],
         "moved into care": ["into residential care", "moved to care home", "nursing home"],
         "eviction": ["Evicted - arrears", "eviction (ASB)", "possession order executed"],
         "abandoned": ["abandoned property", "Abandonment notice served", "abandoned - no contact"],
         "succession": ["succession to son", "succession (spouse)", "succession to daughter"],
         "mutual exchange": ["Mut Ex", "mutual exchange with HA tenant", "mutual exch"]}
BEGAN = {"first let": "First let", "re-let": "Re-let", "succession": "Succession", "mutual exchange": "Mutual exchange"}


def _w(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def tenancy_refs():
    """Old system refs for tenancies that ended before the July 2016 upgrade; the new system's for the rest."""
    W = WD.world()
    T = W["ten"]
    rs = np.random.default_rng([C.SEED, 81])
    order = sorted(range(len(T)), key=lambda k: (T[k][1], k))
    refs = [None] * len(T)
    old, new = 41000 + int(rs.integers(0, 900)), 1100000 + int(rs.integers(0, 9000))
    up = C.mon(2016, 7)
    for k in order:
        t = T[k]
        if t[2] is not None and t[2] < up:
            old += int(rs.choice([1, 1, 1, 2, 3, 5]))
            refs[k] = "T%06d" % old
        else:
            new += int(rs.choice([1, 1, 2, 2, 3, 4, 9]))
            refs[k] = "TEN%07d" % new
    return refs


def register(out):
    W = WD.world()
    T = W["ten"]
    D = WD.days()
    H = WD.homes()
    refs = tenancy_refs()
    rs = np.random.default_rng([C.SEED, 82])
    rows = []
    for k, t in enumerate(T):
        if not (t[2] is None or t[2] >= WD.REG_FROM):
            continue
        i = t[0]
        start = "" if t[1] < C.M0 else WD.date_of(t[1], D["t_start"][k]).isoformat()
        end = "" if t[2] is None else WD.date_of(t[2], D["t_end"][k]).isoformat()
        by = 1950 + int(np.floor(t[4] / 12.0))
        u = rs.random()
        reason = ""
        if t[2] is not None:
            r = str(t[3])
            if t[2] < C.mon(2000):
                reason = "" if (u < 0.2 and r not in PASS_ON) else LEGACY[r]
            elif t[2] < C.mon(2014) and u < 0.18:
                reason = str(rs.choice(TYPED[r]))
            else:
                reason = CODED[r]
        v = rs.random()
        if t[2] is not None and ((t[2] < C.mon(2000) and v < 0.30) or (t[2] < C.M_REG and v < 0.08)):
            by_s = ""
        else:
            by_s = str(by)
        ttype = "Assured - starter" if (t[1] >= C.mon(2013, 4) and t[5] in ("re-let", "first let")
                                        and W["arch"][i] not in C.OLDER) else "Assured"
        rows.append([refs[k], H[i]["ref"], WD.HOUSING_NAME[H[i]["estate"]], ttype, start, end, reason, by_s,
                     BEGAN[t[5]]])
    rows.sort(key=lambda r: (r[0][:3] == "TEN", r[0]))
    _w(os.path.join(out, F["register"]), ["tenancy_ref", "property_ref", "estate", "tenancy_type", "start_date",
                                          "end_date", "end_reason", "lead_tenant_birth_year", "how_began"], rows)
    return len(rows)


def void_rows():
    """Every void from January 2019: the key return (the tenancy's end) and the let date (the next tenancy's start)."""
    W = WD.world()
    T = W["ten"]
    D = WD.days()
    by_home = {}
    for k, t in enumerate(T):
        by_home.setdefault(t[0], []).append(k)
    out = []
    for i, ks in by_home.items():
        for j, k in enumerate(ks):
            t = T[k]
            if t[2] is None or t[3] in PASS_ON or t[2] < C.mon(2019):
                continue
            nxt = ks[j + 1] if j + 1 < len(ks) else None
            out.append((i, t[2], WD.date_of(t[2], D["t_end"][k]),
                        None if nxt is None else WD.date_of(T[nxt][1], D["t_start"][nxt]), str(t[3])))
    out.sort(key=lambda r: (r[2], r[0]))
    return out


def voids(out):
    H = WD.homes()
    rs = np.random.default_rng([C.SEED, 83])
    rows = []
    seq = {}
    for i, m, d0, d1, why in void_rows():
        y = d0.year
        seq[y] = seq.get(y, 100 + int(rs.integers(0, 60))) + int(rs.choice([1, 1, 1, 2, 3]))
        std = m >= C.M_VS
        cost = float(np.exp(rs.normal(8.05 if std else 7.6, 0.55)))
        if H[i]["flat"]:
            cost *= 0.8
        rows.append(["V%02d%04d" % (y % 100, seq[y]), H[i]["ref"], WD.HOUSING_NAME[H[i]["estate"]], d0.isoformat(),
                     "" if d1 is None else d1.isoformat(), "" if d1 is None else str((d1 - d0).days),
                     "Re-let to EPC C" if std else "Standard re-let", "%.2f" % cost])
    _w(os.path.join(out, F["voids"]), ["void_ref", "property_ref", "estate", "keys_returned", "let_date", "void_days",
                                       "void_standard", "works_cost_gbp"], rows)
    return len(rows)


def band(s):
    for lo, b in ((92, "A"), (81, "B"), (69, "C"), (55, "D"), (39, "E"), (21, "F")):
        if s >= lo:
            return b
    return "G"


def assessors(rs, n, pre):
    return ["%s/%06d" % (pre, int(x)) for x in rs.choice(np.arange(1000, 400000), size=n, replace=False)]


def certificates(out):
    W = WD.world()
    H = WD.homes()
    D = WD.days()
    rs = np.random.default_rng([C.SEED, 84])
    pools = {"stock survey 2011-12": assessors(rs, 14, "EES"), "stock survey 2019": assessors(rs, 19, "STR"),
             "re-let": assessors(rs, 23, "ECM") + assessors(rs, 9, "QDS")}
    used = set()

    def rrn():
        while True:
            v = "-".join("%04d" % int(rs.integers(0, 10000)) for _ in range(5))
            if v not in used:
                used.add(v)
                return v
    pull = dt.date(2025, 1, 13)
    rows = []
    for j, c in enumerate(W["certs"]):
        i, m, sap, why = c[0], c[1], c[2], c[3]
        insp = WD.date_of(m, D["c_day"][j])
        if why == "re-let":
            lodg = insp + dt.timedelta(int(rs.integers(0, 9)))
            tt = "rental (social)" if rs.random() > 0.04 else "not recorded"
        else:
            fri = insp + dt.timedelta((4 - insp.weekday()) % 7)
            lodg = fri + dt.timedelta(7 * int(rs.integers(0, 3)))
            tt = "stock condition survey" if rs.random() > 0.03 else "not recorded"
        ass = str(rs.choice(pools[why]))
        addr = H[i]["address"].upper()
        if rs.random() < 0.013 and lodg + dt.timedelta(40) < pull:
            # first lodged with a slip, then corrected and lodged again for the same inspection
            bad = int(min(100, max(1, sap + int(rs.choice([-1, 1])) * int(rs.integers(3, 10)))))
            l0 = lodg
            lodg = l0 + dt.timedelta(int(rs.integers(5, 40)))
            rows.append([rrn(), H[i]["ref"], addr, insp.isoformat(), l0.isoformat(), band(bad), str(bad), "RdSAP", tt,
                         ass, "superseded (re-lodged)"])
        rows.append([rrn(), H[i]["ref"], addr, insp.isoformat(), lodg.isoformat(), band(sap), str(sap), "RdSAP", tt,
                     ass, "lodged"])
    rows.sort(key=lambda r: (r[4], r[0]))
    _w(os.path.join(out, F["certs"]), ["certificate_number", "property_ref", "address", "inspection_date",
                                       "lodgement_date", "current_energy_rating", "current_energy_efficiency",
                                       "assessment_type", "transaction_type", "assessor_id", "lodgement_status"], rows)
    return len(rows)


MEASURE = {"boiler_nc": "Gas boiler replacement", "boiler_like": "Gas boiler replacement",
           "storage_hhr": "High heat retention storage heaters", "loft_270": "Loft insulation top-up to 270mm",
           "cavity": "Cavity wall insulation", "ewi": "External wall insulation",
           "glazing": "Double glazing (whole home)", "solar": "Solar PV"}


def programme(kind, m, arch):
    if kind.startswith("boiler"):
        return "Planned boiler replacement", ("Hartwell Heating" if m >= C.mon(2016, 4) else "Kelham Building Services")
    if kind == "loft_270":
        return "Loft top-up 2012-14", "Brindley Insulation"
    if kind == "cavity":
        return ("Cavity fill 2011-12", "Brindley Insulation") if m < C.mon(2015) else \
            ("Cavity fill 2022-24", "Copthorne Energy Services")
    if kind == "storage_hhr":
        return "Storage heater upgrade", "Kelham Building Services"
    if kind == "ewi":
        return "EWI pilot", "Copthorne Energy Services"
    if kind == "glazing":
        return "Planned window replacement", "Penrose Windows"
    return "Solar PV pilot", "Stourside Solar"


def works(out):
    W = WD.world()
    H = WD.homes()
    D = WD.days()
    rs = np.random.default_rng([C.SEED, 85])
    rows = []
    ref = 200000 + int(rs.integers(0, 5000))
    for j, w in enumerate(W["works"]):
        i, kind, m = w
        d = WD.date_of(m, D["w_day"][j])
        prog, con = programme(kind, m, W["arch"][i])
        ref += int(rs.choice([1, 1, 2, 3, 6]))
        ds = d.strftime("%d-%b-%Y") if con == "Hartwell Heating" else d.isoformat()
        repl = "" if not kind.startswith("boiler") else ("Non-condensing" if kind == "boiler_nc" else "Condensing")
        rows.append(["W%07d" % ref, H[i]["ref"], MEASURE[kind], prog, con, ds, repl])
    _w(os.path.join(out, F["works"]), ["job_ref", "property_ref", "measure", "programme", "contractor", "completed",
                                       "boiler_replaced"], rows)
    return len(rows)


def properties(out):
    H = WD.homes()
    rows = [[h["ref"], h["estate"], h["address"], h["type"], str(h["beds"]), h["built"], h["heating"]] for h in H]
    rows.sort(key=lambda r: r[0])
    _w(os.path.join(out, F["props"]), ["property_ref", "estate", "address", "dwelling_type", "bedrooms", "built",
                                       "heating"], rows)
    return len(rows)


def estates(out):
    W = WD.world()
    rows = []
    for e in C.MEMBERS:
        n = int((W["est"] == e).sum())
        g = C.ESTATES[e][0]
        rows.append([WD.CODE[e], e, WD.HOUSING_NAME[e], WD.WARD[e], str(n), "" if g[5] is None else str(g[5])])
    _w(os.path.join(out, F["estates"]), ["estate_code", "estate", "housing_system_name", "ward", "homes",
                                         "first_let"], rows)


def repairs(out):
    """Responsive repairs raised in 2024 (texture: the golden never reads it)."""
    W = WD.world()
    H = WD.homes()
    rs = np.random.default_rng([C.SEED, 86])
    cats = [("Heating - no heating or hot water", "Gas engineer", 0.13), ("Heating - partial loss", "Gas engineer", 0.09),
            ("Damp and mould", "Surveyor", 0.08), ("Plumbing - leak", "Plumber", 0.14),
            ("Electrical", "Electrician", 0.11), ("Doors and locks", "Carpenter", 0.12),
            ("Windows", "Carpenter", 0.06), ("Roofing and gutters", "Roofer", 0.07),
            ("Kitchen units", "Carpenter", 0.07), ("Plastering", "Plasterer", 0.06),
            ("Drainage", "Plumber", 0.04), ("Fencing and paths", "Grounds", 0.03)]
    p = np.array([c[2] for c in cats])
    p = p / p.sum()
    pri = ["Emergency (24h)", "Urgent (7 days)", "Routine (28 days)"]
    rows = []
    ref = 880000 + int(rs.integers(0, 3000))
    occ = np.where(W["occ"])[0]
    rate = {"Tanyard": 1.6, "Linnet Rise": 1.0, "Ferrier Fields": 0.9, "Calder Mount": 1.1, "Hobart Green": 0.7,
            "Mossgate": 1.5, "Ravel Court": 1.3}
    for i in occ:
        n = int(rs.poisson(rate[H[i]["estate"]]))
        for _ in range(n):
            k = int(rs.choice(len(cats), p=p))
            if H[i]["heating"].startswith("Electric") and cats[k][1] == "Gas engineer":
                k = 4
            d0 = dt.date(2024, 1, 1) + dt.timedelta(int(rs.integers(0, 366)))
            pr = int(rs.choice(3, p=[0.12, 0.33, 0.55]))
            lag = int(rs.gamma(1.5, [0.7, 3.5, 13.0][pr]))
            d1 = d0 + dt.timedelta(lag)
            ref += int(rs.choice([1, 1, 2, 4]))
            done = d1 <= dt.date(2024, 12, 31)
            rows.append(["RR%07d" % ref, H[i]["ref"], d0.isoformat(), d1.isoformat() if done else "", cats[k][0],
                         cats[k][1] if k != 4 else "Electrician", pri[pr],
                         "%.2f" % float(np.exp(rs.normal(4.9 + 0.35 * (pr == 0), 0.7))) if done else ""])
    rows.sort(key=lambda r: (r[2], r[0]))
    _w(os.path.join(out, F["repairs"]), ["job_ref", "property_ref", "reported", "completed", "category", "trade",
                                         "priority", "invoice_gbp"], rows)
    return len(rows)


def rent(out):
    """Rent accounts of the tenancies running at 31 December 2024 (texture: the golden never reads it)."""
    W = WD.world()
    H = WD.homes()
    T = W["ten"]
    refs = tenancy_refs()
    rs = np.random.default_rng([C.SEED, 87])
    base = {"Tanyard": 98.0, "Linnet Rise": 112.0, "Ferrier Fields": 118.0, "Calder Mount": 96.0,
            "Hobart Green": 124.0, "Mossgate": 92.0, "Ravel Court": 104.0}
    rows = []
    for k, t in enumerate(T):
        if t[2] is not None:
            continue
        i = t[0]
        h = H[i]
        r = base[h["estate"]] * (1 + 0.09 * (h["beds"] - 2)) * float(rs.normal(1.0, 0.03))
        sc = 0.0 if not h["flat"] else float(rs.normal(14.5, 1.2))
        uc = rs.random() < 0.41
        bal = float(rs.normal(-20, 60)) if rs.random() < 0.7 else float(rs.gamma(1.4, 380))
        rows.append([refs[k], h["ref"], "%.2f" % r, "%.2f" % sc, "%.2f" % bal,
                     str(rs.choice(["Direct debit", "Universal Credit direct", "Card", "Standing order", "Cash"],
                                   p=[0.38, 0.22, 0.2, 0.15, 0.05])), "Y" if uc else "N"])
    rows.sort(key=lambda r: r[0])
    _w(os.path.join(out, F["rent"]), ["tenancy_ref", "property_ref", "weekly_rent_gbp", "weekly_service_charge_gbp",
                                      "balance_gbp", "payment_method", "universal_credit"], rows)
    return len(rows)


def write_all(out):
    n = {}
    n["register"] = register(out)
    n["voids"] = voids(out)
    n["certs"] = certificates(out)
    n["works"] = works(out)
    n["props"] = properties(out)
    estates(out)
    n["repairs"] = repairs(out)
    n["rent"] = rent(out)
    return n
