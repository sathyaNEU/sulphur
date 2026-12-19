"""The register system of the two cohesion regions, written record by record around the latent state core.py draws.

core.py draws the world's state first and in its own order from the one generator (municipalities, then the
inspection campaign's findings, the dwellings late-posted arrivals reach and the stock events, region by region, then
the dwellings two items touch and the new dwellings whose first household was posted late). This module draws the
rest of the offices' records from the same generator after those draws: the dwelling stock and its owners, the
households the Office placed at the reading, every posting, case file, visit, stock event record and register row.
Each record realises a row of core's state and contradicts none.
"""
import datetime as dt
import hashlib

import numpy as np

import core
import munis

BASE = dt.date(2023, 1, 1)
REF = dt.date(2026, 1, 1)
READ = dt.date(2026, 1, 12)
CUT = dt.date(2026, 11, 30)
ASOF = dt.date(2026, 12, 11)
Z, V = 0, 1


def dday(n):
    return BASE + dt.timedelta(days=int(n))


def dnum(d):
    return (d - BASE).days


B32 = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


class Ids:
    """Pseudonymised keys, household numbers, address ids and the like, unique and with no visible step."""

    def __init__(self, rng):
        self.rng = rng
        self.used = set()
        self.n = 0

    def key(self):
        while True:
            self.n += 1
            h = hashlib.blake2b(("k%d|%d" % (self.n, int(self.rng.integers(1 << 30)))).encode(), digest_size=8).digest()
            k = "".join(B32[b % 32] for b in h[:10])
            if k not in self.used:
                self.used.add(k)
                return k

    def num(self, lo, hi):
        while True:
            v = int(self.rng.integers(lo, hi))
            if ("n", lo, hi, v) not in self.used:
                self.used.add(("n", lo, hi, v))
                return v

    def taxno(self):
        while True:
            d = [int(x) for x in self.rng.integers(0, 10, 7)]
            d[0] = int(self.rng.integers(1, 10))
            s = sum(a * w for a, w in zip(d, (8, 7, 6, 5, 4, 3, 2)))
            c = 11 - s % 11
            if c == 10:
                continue
            c = 0 if c == 11 else c
            t = "".join(map(str, d)) + str(c)
            if ("t", t) not in self.used:
                self.used.add(("t", t))
                return t


def easter_monday(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mo = (h + l_ - 7 * m + 114) // 31
    da = (h + l_ - 7 * m + 114) % 31 + 1
    return dt.date(y, mo, da) + dt.timedelta(days=1)


def is_workday(d):
    """Monday to Friday less the Slovenian public holidays that are days off."""
    if d.weekday() >= 5:
        return False
    if (d.month, d.day) in ((1, 1), (1, 2), (2, 8), (4, 27), (5, 1), (5, 2), (6, 25), (8, 15), (10, 31), (11, 1),
                            (12, 25), (12, 26)):
        return False
    return d != easter_monday(d.year)


# The days an office's clock is read at: the last day of every month, the provisional readings and the cut-offs. An
# office date never crosses one of them when it is placed on the office's working days.
_ANCH = set()
for _y in range(1995, 2028):
    for _m in range(1, 13):
        _ANCH.add(dt.date(_y + (_m == 12), _m % 12 + 1, 1) - dt.timedelta(days=1))
for _n in (core.D_READ_PREV, core.D_READ, core.D_CUT - 365, core.D_CUT):
    _ANCH.add(BASE + dt.timedelta(days=_n))
ANCHORS = sorted(_ANCH)
OCL = np.random.default_rng([core.SEED, 7])      # which of its week's working days an office date is drawn on


def _interval(d):
    """The clock interval (lo, hi] holding the day d."""
    import bisect
    k = bisect.bisect_left(ANCHORS, d)
    return ANCHORS[k - 1], ANCHORS[k]


def office(d, not_before=None):
    """A date drawn on the calendar (an event and the days an office takes over it) as the date the office makes:
    on a working day it stands; on a day off it is drawn evenly (core.wd_between) among the working days of its week
    that lie in the same clock interval and not before not_before, so no Monday, Friday or day next to a holiday
    takes the load of the day off beside it. Where the week has no such day, it is drawn among the next five working
    days of the interval. Dates before core's calendar (old registrations) follow the same rule on the calendar."""
    if d is None:
        return None
    lo, hi = _interval(d)
    nb = not_before if not_before is not None else lo + dt.timedelta(days=1)
    if is_workday(d) and d >= nb:
        return d
    mon = d - dt.timedelta(days=d.weekday())
    a, b = max(mon, lo + dt.timedelta(days=1), nb), min(mon + dt.timedelta(days=6), hi)
    if dnum(a) >= 1 and dnum(hi) < core.WORK.size:
        if a <= b and core.WD_UPTO[dnum(b)] > core.WD_UPTO[dnum(a) - 1]:
            return dday(int(core.wd_between(OCL.random(), dnum(a), dnum(b))))
        a = max(d, nb)
        nxt = core.WD[(core.WD >= dnum(a)) & (core.WD <= dnum(hi))][:5]
        if nxt.size:
            return dday(int(core.wd_between(OCL.random(), dnum(a), int(nxt[-1]))))
        return dday(int(core.WD[core.WD >= dnum(a)][0]))
    cand = [mon + dt.timedelta(days=k) for k in range(7)]
    cand = [x for x in cand if a <= x <= b and is_workday(x)]
    if not cand:
        x = max(d, nb)
        while len(cand) < 5 and x <= hi:
            if is_workday(x):
                cand.append(x)
            x += dt.timedelta(days=1)
    if not cand:
        x = max(d, nb)
        while not is_workday(x):
            x += dt.timedelta(days=1)
        return x
    return cand[int(OCL.integers(len(cand)))]


def wd_after(d, days):
    """The working day an office reaches the given span of calendar days after its own working day d."""
    n = int(core.wd_index(dnum(d)) + core.wd_span(days))
    return dday(int(core.WD[min(n, core.WD.size - 1)]))


def wd_before(d, days):
    n = int(core.wd_index(dnum(d)) - core.wd_span(days))
    return dday(int(core.WD[max(n, 0)]))


def batch_day(y, m):
    """The working day in the first week of a month on which the foreigners' office transfers the month's batch."""
    u = np.random.default_rng([core.SEED, 8, y, m]).random()
    return dday(int(core.wd_between(u, dnum(dt.date(y, m, 1)), dnum(dt.date(y, m, 7)))))


def wd_draw(lo, hi):
    """A working day drawn evenly from lo to hi, both included."""
    return dday(int(core.wd_between(OCL.random(), dnum(lo), dnum(hi))))


def draw_core():
    """The latent state, drawn exactly as core.main draws it, then the generator handed on for the records."""
    rng = np.random.default_rng(core.SEED)
    prov = core.municipalities(rng)
    s1 = [core.step1_world(rng, r) for r in (Z, V)]
    w2 = [core.step2_world(rng, r) for r in (Z, V)]
    w3 = [core.step3_world(rng, r) for r in (Z, V)]
    gold3 = [core.step3_counts(w) for w in w3]
    both13 = [int(rng.binomial(gold3[r][2], 0.08)) for r in (Z, V)]
    late3 = [int(rng.poisson((18, 12)[r])) for r in (Z, V)]
    return rng, prov, s1, w2, w3, gold3, both13, late3


KIND_NAMES = list(core.EVENT_KINDS)
K = {n: i for i, n in enumerate(KIND_NAMES)}


class World:
    def __init__(self):
        (self.rng, self.prov, self.s1, self.w2, self.w3, self.gold3, self.both13, self.late3) = draw_core()
        rng = self.rng
        self.ids = Ids(rng)
        self.mt = munis.table()
        # records, one list of dicts per file
        self.parts = []          # cadastre building parts in the frame at the reading
        self.households = []     # the Office's placement
        self.postings = []       # counters and e-filing
        self.civil = []          # civil status batches
        self.foreign = []        # foreigners' office records
        self.referrals = []
        self.procedures = []
        self.visits = []
        self.areas = []
        self.changelog = []
        self.returns = []
        self.decisions = []
        self.accom = []
        self.annex_items = []
        self.nopart = []         # addresses with registered persons and no dwelling part
        self.golden_rows = []    # the dwellings added and removed, item by item
        self.facts = {}          # per region, what the generator knows the golden is
        self.ko_of = {}
        self.build()

    # ------------------------------------------------------------------ helpers
    def mun_list(self, r):
        return [m for m in self.mt if m["region"] == r]

    def new_building(self, m, r, n_parts, year, kind):
        """A building with its address and parcel; parts added by the caller."""
        rng = self.rng
        kos = self.ko_of[m["code"]]
        ko = int(kos[int(rng.integers(len(kos)))])
        bno = self.ids.num(ko * 100000 + 1, ko * 100000 + 99999) - ko * 100000
        addr = self.ids.num(10_000_000, 30_000_000)
        parcel = "%d/%d" % (int(rng.integers(1, 3800)), int(rng.integers(1, 30))) if rng.random() < 0.6 else \
            "%d" % int(rng.integers(1, 3800))
        return {"mun": m["code"], "region": r, "ko": ko, "bno": bno, "addr": addr, "parcel": parcel,
                "year": year, "kind": kind, "n": n_parts}

    def part_id(self, b, pno):
        return "%04d-%d-%d" % (b["ko"], b["bno"], pno)

    # ------------------------------------------------------------------ the build
    def build(self):
        rng = self.rng
        # cadastral municipalities: each municipality holds a block of four-digit codes; the numbering runs over the
        # country area by area (statistical region, then administrative unit, the unit's seat first), as the
        # cadastre's own numbering clusters by place
        nxt = 1
        for m in sorted(self.mt, key=lambda x: (x["stat"], x["ue"], x["name"] != x["ue"], x["name"])):
            k = max(2, int(round(3 + m["pop"] ** 0.75 * 1.6)))
            self.ko_of[m["code"]] = np.arange(nxt, nxt + k)
            nxt += k + int(rng.integers(0, 4))
        for r in (Z, V):
            self.build_region(r)

    def build_region(self, r):
        rng = self.rng
        ml = self.mun_list(r)
        counts = np.sort(self.prov[r])[::-1]
        order = sorted(ml, key=lambda m: -m["pop"])
        prov_m = {m["code"]: int(c) for m, c in zip(order, counts)}
        codes = [m["code"] for m in ml]
        mby = {m["code"]: m for m in ml}
        pw = np.array([prov_m[c] for c in codes], float)
        pw /= pw.sum()

        def pick_mun():
            return mby[codes[int(rng.choice(len(codes), p=pw))]]

        s1, w2, w3 = self.s1[r], self.w2[r], self.w3[r]
        c1 = s1["findings"]
        F = {"prov": int(sum(prov_m.values())), "prov_m": prov_m}
        # the administrative units ranked by provisional count (core's unit 0 is the region's largest)
        ue_tot = {}
        for m in ml:
            ue_tot[m["ue"]] = ue_tot.get(m["ue"], 0) + prov_m[m["code"]]
        units = sorted(ue_tot, key=lambda u: -ue_tot[u])
        assert len(units) == core.CAMPAIGN["units"][r]
        self.unit_muns = getattr(self, "unit_muns", {})
        for k, u in enumerate(units):
            cs = [m["code"] for m in ml if m["ue"] == u]
            w = np.array([prov_m[c] for c in cs], float)
            self.unit_muns[(r, k)] = (cs, w / w.sum())

        # ========== step 3: the stock events and where they happen ==========
        e = w3
        ne = e["kind"].size
        y25 = e["year"] == 2025
        p_read = e["posted"] <= core.D_READ
        p_prev = e["posted"] <= core.D_READ_PREV
        p_cut = e["posted"] <= core.D_CUT
        known = p_cut | e["ret"] | e["mun"] | e["acc"]
        standing = ~y25 & ~p_prev
        sel = y25 & known
        lack = (sel | (standing & known)) & ~p_read
        plus, minus = e["sign"] > 0, e["sign"] < 0
        nrec = p_cut.astype(int) + e["ret"] + e["mun"] + e["acc"]
        twice = sel & (nrec >= 2)
        miss_bin = np.zeros(ne, int)             # 0 within 90 days, 1 91 to 180, 2 181 to 365, 3 over 365
        miss_bin[twice & (e["u_pair"] < 0.035)] = 1
        miss_bin[twice & (e["u_pair"] < 0.012)] = 2
        miss_bin[twice & (e["u_pair"] < 0.003)] = 3
        merge_bin = np.zeros(ne, int)            # 1 another event within 90 days at the place, 2 91-180, 3 181-365
        merge_bin[sel & (e["u_merge"] < 0.006)] = 3
        merge_bin[sel & (e["u_merge"] < 0.003)] = 2
        merge_bin[sel & (e["u_merge"] < 0.001)] = 1
        # late3: new dwellings missing from the frame whose first household was posted late, among the lacking
        # new dwellings with nobody registered at the reading; as many posted by the cut-off as core's change-log
        # route finds
        g_raw = int((lack & plus & e["occ"]).sum())
        c_raw = int((y25 & p_cut & plus & e["occ"] & ~p_read).sum())
        k_cut = int(round(self.late3[r] * c_raw / max(1, g_raw)))
        cand = lack & plus & ~e["occ"] & np.isin(e["kind"], (K["new house"], K["new flat"])) & y25 & \
            (miss_bin == 0) & (merge_bin == 0) & (e["event"] <= core.D_REF - 12)
        ca = np.flatnonzero(cand & p_cut)
        cb = np.flatnonzero(cand & ~p_cut)
        late_idx = np.r_[rng.choice(ca, k_cut, replace=False), rng.choice(cb, self.late3[r] - k_cut, replace=False)]
        is_late = np.zeros(ne, bool)
        is_late[late_idx] = True
        # both13: occupied dwellings out of the stock (whole dwellings let to tourists) that verification also takes off
        cand13 = np.flatnonzero(lack & minus & e["occ"] & (e["kind"] == K["to accommodation"]) & (miss_bin == 0)
                                & (merge_bin == 0))
        idx13 = rng.choice(cand13, self.both13[r], replace=False)
        off_rows = np.flatnonzero(c1["off"])
        single = off_rows[c1["npers"][off_rows] == 1]
        rows13 = rng.choice(single, self.both13[r], replace=False)
        # merge partners: for each event that a pairing at the place takes for another, an event of the same
        # direction in 2025 whose registers are disjoint from it, with the same lack status where it can be had
        regs = np.stack([p_cut, e["ret"], e["mun"], e["acc"]], 1)
        partner = -np.ones(ne, int)
        used = set(late_idx.tolist()) | set(idx13.tolist())
        for i in np.flatnonzero((merge_bin > 0) & plus):
            lo, hi = {1: (5, 85), 2: (95, 175), 3: (190, 355)}[merge_bin[i]]
            dd = np.abs(e["event"] - e["event"][i])
            ok = sel & (e["sign"] == e["sign"][i]) & ~(regs & regs[i]).any(1) & (dd >= lo) & (dd <= hi) & \
                (miss_bin == 0) & (merge_bin == 0) & (lack == lack[i]) & ~(plus & p_read) & \
                (e["kind"] == K["new house"])
            ok[list(used)] = False
            c = np.flatnonzero(ok)
            if c.size == 0:
                ok = sel & (e["sign"] == e["sign"][i]) & ~(regs & regs[i]).any(1) & (dd >= lo) & (dd <= hi) & \
                    (miss_bin == 0) & (merge_bin == 0) & ~(plus & p_read) & (e["kind"] == K["new house"])
                ok[list(used)] = False
                c = np.flatnonzero(ok)
            if c.size:
                j = int(rng.choice(c))
                partner[i] = j
                used.add(j)
        F["merge_unrealised"] = int(((merge_bin > 0) & (partner < 0)).sum())
        F["merge_realised"] = int(((merge_bin > 0) & (partner >= 0)).sum())
        self.facts.setdefault("step3", {})[r] = {"late_idx": late_idx, "idx13": idx13}
        # ========== the generic stock ==========
        # occupied parts that are not generic: the dedicated buildings of step 2 and the new parts of step 3 in the frame
        ev_mun = [pick_mun() for _ in range(ne)]
        s2n = w2["multi"].size
        s2_mun = [pick_mun() for _ in range(s2n)]
        newocc = {c: 0 for c in codes}
        for i in range(ne):
            if plus[i] and p_read[i] and e["occ"][i]:
                newocc[ev_mun[i]["code"]] += 1
        # step 2 dedicated buildings are composed below; count their occupied parts first
        s2_layout = self.layout_step2(w2, s2_mun)
        s2occ = {c: 0 for c in codes}
        for lay in s2_layout:
            s2occ[lay["mun"]["code"]] += lay["n_occ"]
        gen = self.generic_stock(r, ml, prov_m, newocc, s2occ)
        self.region_records(r, ml, mby, prov_m, gen, s1, c1, w2, s2_layout, w3, ev_mun, F, is_late, idx13, rows13,
                            miss_bin, merge_bin, partner, lack, known, sel, standing)
        self.facts[r] = F

    # ------------------------------------------------------------------ step 2 layouts
    def layout_step2(self, w, s2_mun):
        """For each dwelling a late-posted arrival reaches: the building it stands in, who owns its parts and who is
        registered in them at the reading, so that every column of the row holds."""
        rng = self.rng
        out = []
        n = w["multi"].size
        addr_only = w["multi"] & ~w["has_dn"]
        conflicts = 0
        for i in range(n):
            st, nhh, extra = int(w["status"][i]), int(w["nhh"][i]), int(w["extra"][i])
            lay = {"i": i, "mun": s2_mun[i], "multi": bool(w["multi"][i])}
            if not w["multi"][i]:
                lay.update(others_empty=0, others_occ=0, owner_others_empty=0, owner_others_occ=0, n_occ=int(st > 0))
                out.append(lay)
                continue
            if st == 0:
                need = 1 + extra if 1 + extra < nhh else nhh + int(rng.integers(0, 3))
                oe = need - 1
            elif st == 1:
                if w["empties_avail"][i]:
                    oe = 1 + extra if 1 + extra < nhh else nhh + int(rng.integers(0, 3))
                else:
                    oe = 0
            else:
                oe = extra if 1 + extra < nhh else nhh - 1 + int(rng.integers(0, 3))
            own_e = own_o = 0
            if w["consent"][i] == 2:
                own_e = int(w["e_other"][i])
                own_o = int(w["k"][i]) - 1 - own_e
                if own_e > oe:
                    if addr_only[i]:
                        conflicts += 1
                    oe = own_e
            whole = bool(w["whole_empty"][i]) and st == 0
            if whole:
                oo = 0
                if own_o > 0:
                    conflicts += 1
                    own_o = 0
                if oe < 1:
                    oe = 1
            else:
                oo = int(rng.integers(1, 13)) + own_o
                if w["false_vac"][i] < 0.072 or not w["uniq_vac"][i]:
                    oo = max(oo, own_o + 2)
            lay.update(others_empty=oe, others_occ=oo, owner_others_empty=own_e, owner_others_occ=own_o,
                       whole=whole, n_occ=int(st > 0) + oo)
            out.append(lay)
        self.layout_conflicts = getattr(self, "layout_conflicts", 0) + conflicts
        return out

    # ------------------------------------------------------------------ the generic stock
    def generic_stock(self, r, ml, prov_m, newocc, s2occ):
        rng = self.rng
        P = {k: [] for k in ("mun", "b", "pno", "dn", "occ", "house", "year")}
        blds = []
        for m in ml:
            occ_n = prov_m[m["code"]] - newocc[m["code"]] - s2occ[m["code"]]
            emp_n = int(round(occ_n * rng.uniform(0.21, 0.30)))
            total = occ_n + emp_n
            share_multi = min(0.78, 0.22 + 0.11 * np.log1p(m["pop"]))
            houses = int(round(total * (1 - share_multi)))
            flats = total - houses
            sizes = []
            left = flats
            while left > 0:
                u = rng.random()
                s = int(rng.integers(2, 5)) if u < 0.42 else int(rng.integers(5, 17)) if u < 0.80 else \
                    int(rng.integers(17, 61))
                s = min(s, left) if left - s != 1 else s + 1
                s = min(s, left)
                sizes.append(s)
                left -= s
            bstart = len(blds)
            for _ in range(houses):
                y = int(min(2022, max(1850, rng.normal(1972, 26))))
                blds.append(self.new_building(m, r, 1, y, "house"))
            for s in sizes:
                y = int(min(2022, max(1900, rng.normal(1976, 18))))
                blds.append(self.new_building(m, r, s, y, "multi"))
            nb = len(blds) - bstart
            # occupancy: houses a little more often occupied
            wt = []
            for b in blds[bstart:]:
                wt += [1.15 if b["kind"] == "house" else 1.0] * b["n"]
            wt = np.array(wt)
            occ_idx = rng.choice(total, occ_n, replace=False, p=wt / wt.sum())
            occ = np.zeros(total, bool)
            occ[occ_idx] = True
            k = 0
            for bi in range(bstart, bstart + nb):
                b = blds[bi]
                blank = b["kind"] == "multi" and b["year"] < 1975 and rng.random() < 0.35
                for p in range(1, b["n"] + 1):
                    P["mun"].append(m["code"])
                    P["b"].append(bi)
                    P["pno"].append(p)
                    P["dn"].append(-1 if (b["kind"] == "house" or blank) else p)
                    P["occ"].append(bool(occ[k]))
                    P["house"].append(b["kind"] == "house")
                    P["year"].append(b["year"])
                    k += 1
        gen = {k: np.array(v) for k, v in P.items()}
        gen["blds"] = blds
        gen["taken"] = np.zeros(gen["mun"].size, bool)
        return gen

    def take(self, gen, mun, occ=None, house=None, multi_dn=False, avoid_b=None, nb_free=False):
        """A generic part of the municipality in the state asked for, marked taken."""
        rng = self.rng
        key = (mun, occ, house, multi_dn, nb_free)
        cache = gen.setdefault("_pool", {})
        if key not in cache:
            ok = (gen["mun"] == mun) & ~gen["taken"]
            if occ is not None:
                ok &= gen["occ"] == occ
            if house is not None:
                ok &= gen["house"] == house
            if multi_dn:
                ok &= gen["dn"] > 0
            c = np.flatnonzero(ok)
            rng.shuffle(c)
            cache[key] = list(c)
        pool = cache[key]
        busy = gen.setdefault("_busy_b", set())
        while pool:
            j = int(pool.pop())
            if gen["taken"][j]:
                continue
            if nb_free and gen["b"][j] in busy:
                continue
            gen["taken"][j] = True
            if nb_free:
                busy.add(int(gen["b"][j]))
            return j
        raise RuntimeError("no generic part left in %s %r" % (mun, key))

    # ------------------------------------------------------------------ every record of the region
    def region_records(self, r, ml, mby, prov_m, gen, s1, c1, w2, s2_layout, w3, ev_mun, F, is_late, idx13, rows13,
                       miss_bin, merge_bin, partner, lack, known, sel, standing):
        rng = self.rng
        ids = self.ids
        blds = gen["blds"]
        # per generic part: households placed (list of [hid, members, basis]) and owner
        hh_of = {}
        owner_of = {}
        extra_parts = []       # parts added to the frame outside the generic stock: dicts

        def pid_gen(j):
            return self.part_id(blds[gen["b"][j]], int(gen["pno"][j]))

        def new_hh(members, basis):
            return [ids.num(5_000_000_000, 5_999_999_999), int(members), basis]

        def members_draw():
            return int(rng.choice([1, 2, 3, 4, 5, 6], p=[0.36, 0.30, 0.15, 0.13, 0.04, 0.02]))

        def basis_for(j):
            b = blds[gen["b"][j]]
            if b["kind"] == "house":
                return "OFF"
            if gen["dn"][j] < 0:
                return "OWN" if rng.random() < 0.55 else "OFF"
            u = rng.random()
            return "DN" if u < 0.78 else "OWN" if u < 0.94 else "OFF"

        def persons(n):
            return [ids.key() for _ in range(n)]

        def loc_gen(j):
            b = blds[gen["b"][j]]
            return {"mun": b["mun"], "ko": b["ko"], "bno": b["bno"], "pno": int(gen["pno"][j]), "addr": b["addr"],
                    "dn": int(gen["dn"][j]), "parcel": b["parcel"], "pid": pid_gen(j)}

        ue_of = {m["code"]: m["ue"] for m in ml}
        regname = core.REGIONS[r]

        # ======== step 1: the campaign's findings, their case files and the visits ========
        n1 = s1["found"]
        flag = c1["flag"]
        f_unit = s1["orders"]["unit"][c1["order"]]
        loc1 = [None] * n1
        hh1 = {}
        s3_both = {}
        # dwellings two items touch: the part is chosen with step 3's events below; reserve the rows
        both_rows = set(int(x) for x in rows13)
        for i in range(n1):
            if flag[i] == 2 or i in both_rows:
                continue
            j = self.take_in_unit(gen, r, int(f_unit[i]), occ=(flag[i] != 1))
            loc1[i] = loc_gen(j)
            if flag[i] != 1:
                hid = new_hh(c1["npers"][i], basis_for(j))
                hh_of[j] = [hid]
                hh1[i] = hid
            loc1[i]["j"] = j
        # ======== step 3 events: places and the parts in or out of the frame ========
        e = w3
        ne = e["kind"].size
        plus = e["sign"] > 0
        p_read = e["posted"] <= core.D_READ
        p_prev = e["posted"] <= core.D_READ_PREV
        p_cut = e["posted"] <= core.D_CUT
        ev_loc = [None] * ne
        # new flats grouped into new buildings by municipality, year and whether the permit has a return; an event
        # paired with records far apart, or one another event is taken for, stands in a building of its own
        flat_groups = {}
        for i in np.flatnonzero(e["kind"] == K["new flat"]):
            if miss_bin[i] or merge_bin[i] or partner[i] >= 0 or i in set(partner.tolist()):
                key = ("solo", int(i))
            else:
                key = (ev_mun[i]["code"], int(e["year"][i]), bool(e["ret"][i]))
            flat_groups.setdefault(key, []).append(int(i))
        flat_bld = {}
        for key, members in flat_groups.items():
            members = sorted(members, key=lambda q: e["event"][q])
            k = 0
            while k < len(members):
                s = min(len(members) - k, int(rng.choice([2, 3, 4, 6, 8, 10, 12, 16, 20, 24],
                                                          p=[.12, .12, .14, .14, .12, .1, .1, .07, .05, .04])))
                if len(members) - k - s == 1:
                    s += 1
                grp = members[k:k + s]
                k += s
                m = ev_mun[grp[0]]
                b = self.new_building(m, r, len(grp), int(e["year"][grp[0]]), "multi")
                for q, i in enumerate(grp):
                    flat_bld[i] = (b, q + 1)
        partners = set(int(x) for x in partner if x >= 0)
        for i in range(ne):
            kind = KIND_NAMES[e["kind"][i]]
            m = ev_mun[i]
            if kind == "new house":
                b = self.new_building(m, r, 1, int(e["year"][i]), "house")
                ev_loc[i] = {"mun": m["code"], "ko": b["ko"], "bno": b["bno"], "pno": 1, "addr": b["addr"], "dn": -1,
                             "parcel": b["parcel"], "pid": self.part_id(b, 1), "year": int(e["year"][i]), "b": b}
            elif kind == "new flat":
                b, q = flat_bld[i]
                ev_loc[i] = {"mun": m["code"], "ko": b["ko"], "bno": b["bno"], "pno": q, "addr": b["addr"], "dn": q,
                             "parcel": b["parcel"], "pid": self.part_id(b, q), "year": int(e["year"][i]), "b": b}
            elif kind in ("extension", "change into housing", "division", "back from accommodation"):
                j = self.take(gen, m["code"], occ=None, nb_free=True)
                bb = blds[gen["b"][j]]
                newp = bb["n"] + 1 + int(rng.integers(0, 2))
                bb["n"] = newp
                dn = -1 if bb["kind"] == "house" and kind != "division" else newp
                if bb["kind"] == "house":
                    dn = 2 if kind != "back from accommodation" else -1
                    if dn == -1:
                        dn = 2
                ev_loc[i] = {"mun": m["code"], "ko": bb["ko"], "bno": bb["bno"], "pno": newp, "addr": bb["addr"],
                             "dn": dn, "parcel": bb["parcel"], "pid": self.part_id(bb, newp),
                             "year": bb["year"], "pred": pid_gen(j) if kind == "division" else "", "host": j}
            elif kind == "merger":
                j = self.take(gen, m["code"], occ=bool(e["occ"][i]) if not p_read[i] else False, house=False,
                              nb_free=True)
                loc = loc_gen(j)
                # the surviving part is another part of the same building
                loc["succ"] = self.part_id(blds[gen["b"][j]], 1 if loc["pno"] != 1 else 2)
                loc["j"] = j
                ev_loc[i] = loc
            else:   # demolition, to accommodation, to business: an existing part
                house = True if kind == "demolition" else (False if kind == "to business" else None)
                if kind == "to accommodation":
                    house = bool(rng.random() < 0.45)
                occ_need = bool(e["occ"][i]) if not p_read[i] else False
                if i in set(int(x) for x in idx13):
                    ev_loc[i] = None    # set from step 1's dwelling below
                    continue
                j = self.take(gen, m["code"], occ=occ_need, house=house, nb_free=True,
                              multi_dn=(kind == "to accommodation" and not house))
                loc = loc_gen(j)
                loc["j"] = j
                ev_loc[i] = loc
        # the dwellings two items touch: step 1's dwelling is the step 3 part
        for q, i in enumerate(idx13):
            row = int(rows13[q])
            mun = self.unit_mun(r, int(f_unit[row]))
            hs = bool(rng.random() < 0.45)
            j = self.take(gen, mun, occ=True, nb_free=True, house=hs, multi_dn=not hs)
            loc = loc_gen(j)
            loc["j"] = j
            ev_loc[int(i)] = loc
            loc1[row] = dict(loc)
            hid = new_hh(1, basis_for(j))
            hh_of[j] = [hid]
            hh1[row] = hid
            s3_both[row] = int(i)
            ev_mun[int(i)] = mby[loc["mun"]]
        # merge partners take the place of the event they are taken for
        for i in np.flatnonzero(partner >= 0):
            j = int(partner[i])
            src = ev_loc[i]
            pl = ev_loc[j]
            nb = self.ids.num(src["ko"] * 100000 + 1, src["ko"] * 100000 + 99999) - src["ko"] * 100000
            pl.update({"addr": src["addr"], "parcel": src["parcel"], "mun": src["mun"], "ko": src["ko"], "bno": nb})
            pl["dn"] = src["dn"] + 1 if src["dn"] > 0 else 2
            pl["pid"] = "%04d-%d-%d" % (pl["ko"], pl["bno"], pl["pno"])
            pl["partner_of"] = int(i)
            ev_mun[j] = mby[src["mun"]]
        # parts of step 3 in the frame and their households
        for i in range(ne):
            loc = ev_loc[i]
            if plus[i]:
                if p_read[i] or (e["year"][i] < 2025 and p_prev[i]):
                    hhs = [new_hh(members_draw(), "DN" if loc["dn"] > 0 else "OFF")] if e["occ"][i] else []
                    extra_parts.append({**loc, "use": "1122000" if loc["dn"] > 0 else "1110000",
                                        "area": round(float(rng.lognormal(4.25, 0.35)), 1), "hh": hhs,
                                        "owner": ids.key(), "pred": loc.get("pred", "")})
            else:
                j = loc["j"]
                if p_read[i] or (e["year"][i] < 2025 and p_prev[i]):
                    gen["occ"][j] = False       # out of the frame: the part is not exported
                    gen["drop"] = gen.get("drop", set()) | {j}
                    hh_of.pop(j, None)
                elif e["occ"][i] and j not in hh_of:
                    hh_of[j] = [new_hh(members_draw(), basis_for(j))]
                elif not e["occ"][i]:
                    hh_of.pop(j, None)
        # ======== step 2: the dedicated buildings, the arrivals, their later records, the departures ========
        s2rec = self.step2_records(r, w2, s2_layout, ue_of, extra_parts, new_hh, members_draw, persons)
        # base departures: sole households of their dwelling and households that leave others behind
        n_s2 = int((w2["status"] == 2).sum())
        sole_base = w2["sole_dep"] - n_s2
        nonsole_base = (w2["n_dep"] - n_s2) - sole_base
        sole_rest = sole_base - s2rec["n_companions"]
        assert sole_rest >= 0, "more companion departures than sole departures"
        dep_targets = []
        for _ in range(sole_rest):
            mun = self.pick_mun_r(r, prov_m)
            j = self.take(gen, mun, occ=True)
            hh_of[j] = [new_hh(members_draw(), basis_for(j))]
            dep_targets.append((j, True))
        for _ in range(nonsole_base):
            mun = self.pick_mun_r(r, prov_m)
            j = self.take(gen, mun, occ=True)
            hh_of[j] = [new_hh(members_draw(), basis_for(j)), new_hh(members_draw(), basis_for(j))]
            dep_targets.append((j, False))
        for j, sole in dep_targets:
            hid = hh_of[j][0]
            when = dt.date(2025, 7, 20) + dt.timedelta(days=int(rng.integers(0, 164)))
            self.departure(r, hid, loc_gen(j), when, ue_of)
            if sole:
                self.golden_rows.append({"region": r, "item": "vacated", "loc": loc_gen(j), "hid": hid[0]})
        # ======== households of the rest of the generic stock ========
        for j in np.flatnonzero(gen["occ"] & ~gen["taken"]):
            k = int(rng.choice([1, 2, 3, 4], p=[0.82, 0.135, 0.037, 0.008]))
            hh_of[int(j)] = [new_hh(members_draw(), basis_for(int(j))) for _ in range(k)]
        for j in np.flatnonzero(gen["occ"] & gen["taken"]):
            if int(j) not in hh_of:
                hh_of[int(j)] = [new_hh(members_draw(), basis_for(int(j)))]
        landlords = [ids.taxno() for _ in range(18)]
        # ======== write the generic parts and households ========
        drop = gen.get("drop", set())
        blank_area = rng.random(gen["mun"].size) < 0.012
        legacy = rng.random(gen["mun"].size) < 0.04
        areas = np.where(gen["house"], rng.lognormal(4.75, 0.35, gen["mun"].size), rng.lognormal(4.05, 0.33, gen["mun"].size))
        bown = {}
        for j in range(gen["mun"].size):
            if j in drop:
                continue
            b = blds[gen["b"][j]]
            if b["kind"] == "house":
                ow = bown.setdefault(gen["b"][j], ids.key())
            else:
                u = rng.random()
                ow = landlords[int(rng.integers(len(landlords)))] if u < 0.035 else ids.key()
            use = ("1110000" if b["kind"] == "house" else ("1121000" if b["n"] == 2 else "1122000"))
            if legacy[j]:
                use = "1100000" if rng.random() < 0.8 else "1000000"
            self.parts.append({"region": r, "mun": b["mun"], "ko": b["ko"], "bno": b["bno"], "pno": int(gen["pno"][j]),
                               "addr": b["addr"], "dn": int(gen["dn"][j]), "use": use,
                               "area": None if blank_area[j] else round(float(areas[j]), 1), "year": b["year"],
                               "owner": ow, "pred": ""})
            for h in hh_of.get(j, []):
                self.households.append({"region": r, "hid": h[0], "mun": b["mun"], "ko": b["ko"], "bno": b["bno"],
                                        "pno": int(gen["pno"][j]), "addr": b["addr"], "members": h[1], "basis": h[2]})
        for p in extra_parts:
            self.parts.append({"region": r, "mun": p["mun"], "ko": p["ko"], "bno": p["bno"], "pno": p["pno"],
                               "addr": p["addr"], "dn": p["dn"], "use": p["use"], "area": p["area"],
                               "year": p.get("year", 2025), "owner": p["owner"], "pred": p.get("pred", "")})
            for h in p["hh"]:
                self.households.append({"region": r, "hid": h[0], "mun": p["mun"], "ko": p["ko"], "bno": p["bno"],
                                        "pno": p["pno"], "addr": p["addr"], "members": h[1], "basis": h[2]})
        # ======== the case files of step 1 ========
        self.step1_records(r, s1, loc1, hh1, ue_of, gen)
        # ======== step 3's records ========
        self.step3_records(r, w3, ev_loc, ev_mun, miss_bin, merge_bin, partner, is_late, lack, known, sel, standing,
                           ue_of, persons, new_hh, members_draw, gen, prov_m)
        F["s2"] = s2rec
        F["loc1"], F["c1"], F["rows13"], F["idx13"], F["ev_loc"] = loc1, c1, rows13, idx13, ev_loc
        F["lack"], F["is_late"], F["ev_mun"] = lack, is_late, [m["code"] for m in ev_mun]
        self.texture(r, gen, hh_of, ue_of, prov_m, loc_gen, members_draw)

    def unit_mun(self, r, unit):
        cs, w = self.unit_muns[(r, unit)]
        return cs[int(self.rng.choice(len(cs), p=w))]

    def take_in_unit(self, gen, r, unit, occ=None):
        """A generic part in a municipality of the administrative unit, the municipality drawn by its count."""
        mun = self.unit_mun(r, unit)
        try:
            return self.take(gen, mun, occ=occ)
        except RuntimeError:
            for c in self.unit_muns[(r, unit)][0]:
                try:
                    return self.take(gen, c, occ=occ)
                except RuntimeError:
                    continue
            raise

    def pick_mun_r(self, r, prov_m):
        codes = list(prov_m)
        w = np.array([prov_m[c] for c in codes], float)
        return codes[int(self.rng.choice(len(codes), p=w / w.sum()))]

    # ------------------------------------------------------------------ departures
    def departure(self, r, hh, loc, when, ue_of, death_ok=True):
        """A household's late-posted departure before the reference date: deregistration abroad at a counter, or the
        death of a household's only member through the civil status register."""
        rng = self.rng
        hid, members = hh[0], hh[1]
        keys = [self.ids.key() for _ in range(members)]
        hh.append(keys)
        if death_ok and members == 1 and rng.random() < 0.3:
            abroad = rng.random() < 0.45
            posted = max(READ + dt.timedelta(days=int(rng.integers(2, 9))),
                         when + dt.timedelta(days=int(rng.integers(40, 220) if abroad else rng.integers(18, 40))))
            posted = min(posted, CUT)
            self.civil.append({"region": r, "event": "DEATH", "date": when, "place": "ABROAD" if abroad else "SI",
                               "person": keys[0], "hid": hid, "addr": loc["addr"], "received": posted})
            return
        posted = READ + dt.timedelta(days=int(rng.integers(1, 170)))
        t = self.post_time(posted)
        for q, k in enumerate(keys):
            self.postings.append({"region": r, "time": t + dt.timedelta(seconds=37 * q), "channel": "UE",
                                  "ue": ue_of[loc["mun"]], "person": k, "hid": hid, "role": "L",
                                  "etype": "DEREG_ABROAD", "edate": when, "old": loc["addr"], "new": None, "dn": None,
                                  "consent": None, "rev": None})

    def post_time(self, d, channel="UE"):
        """A posting's time. A counter posts on its working days in office hours. An e-filed registration is posted
        on the day it is filed where that is a working day; one filed on a day off is posted then by the system at a
        small share and otherwise by a clerk on the next working day or the one after (the Monday catch-up)."""
        rng = self.rng
        d = min(d, CUT)
        if channel == "EUPRAVA":
            if not is_workday(d):
                if OCL.random() < 0.22:
                    h = int(OCL.integers(7, 23))
                    return dt.datetime(d.year, d.month, d.day, h, int(OCL.integers(0, 60)), int(OCL.integers(0, 60)))
                x = dnum(d)
                nxt = core.WD[core.WD > x][:2]
                x = int(nxt[0] if (OCL.random() < 0.8 or nxt.size < 2) else nxt[1])
                if x <= core.D_CUT:
                    d = dday(x)
            h = int(rng.choice([7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
                               p=[.03, .08, .1, .1, .09, .08, .08, .08, .07, .07, .06, .05, .05, .04, .02]))
            return dt.datetime(d.year, d.month, d.day, h, int(rng.integers(0, 60)), int(rng.integers(0, 60)))
        d = office(d, not_before=READ + dt.timedelta(days=1) if d > READ else None)
        if d > CUT:
            d = CUT
        h = int(rng.choice([8, 9, 10, 11, 12, 13, 14, 15], p=[.14, .17, .17, .15, .13, .1, .08, .06]))
        return dt.datetime(d.year, d.month, d.day, h, int(rng.integers(0, 60)), int(rng.integers(0, 60)))

    # ------------------------------------------------------------------ step 2's records
    def step2_records(self, r, w, layouts, ue_of, extra_parts, new_hh, members_draw, persons):
        rng = self.rng
        ids = self.ids
        n = w["multi"].size
        addr_only = w["multi"] & ~w["has_dn"]
        n_comp = 0
        rec = {"rows": []}
        for i in range(n):
            lay = layouts[i]
            m = lay["mun"]
            st = int(w["status"][i])
            nb = 1 if not lay["multi"] else 1 + lay["others_empty"] + lay["others_occ"]
            year = int(min(2023, max(1900, rng.normal(1980, 20))))
            b = self.new_building(m, r, nb, year, "house" if not lay["multi"] else "multi")
            consent_key = None
            # owners: the consenting person against the first-listed owners
            cons = int(w["consent"][i])
            if rng.random() < 0.12 and cons != 2:
                ck = ids.taxno()
            else:
                ck = ids.key()
            x_owner = ck if cons in (0, 2) else ids.key()
            pnos = list(range(1, nb + 1))
            rng.shuffle(pnos)
            xp = pnos[0]
            others = pnos[1:]
            o_empty = others[:lay.get("others_empty", 0)]
            o_occ = others[lay.get("others_empty", 0):]
            own_e = o_empty[:lay.get("owner_others_empty", 0)]
            own_o = o_occ[:lay.get("owner_others_occ", 0)]
            parts = {}
            for p in pnos:
                if p == xp:
                    ow = x_owner
                elif p in own_e or p in own_o:
                    ow = ck
                else:
                    ow = ids.key()
                dn = -1 if not lay["multi"] else p
                parts[p] = {"mun": m["code"], "ko": b["ko"], "bno": b["bno"], "pno": p, "addr": b["addr"], "dn": dn,
                            "parcel": b["parcel"], "pid": self.part_id(b, p), "owner": ow, "hh": [],
                            "use": "1110000" if not lay["multi"] else ("1121000" if nb == 2 else "1122000"),
                            "area": round(float(rng.lognormal(4.1 if lay["multi"] else 4.7, 0.3)), 1), "year": year}
            for p in o_occ:
                parts[p]["hh"] = [new_hh(members_draw(), "DN")]
            X = parts[xp]
            if st >= 1:
                X["hh"] = [new_hh(members_draw(), "DN" if lay["multi"] else "OFF")]
            # the arrivals
            nhh = int(w["nhh"][i])
            src = int(w["src"][i])
            arr = dt.date(2025, 8, 1 if src == 0 else 15) + dt.timedelta(days=int(rng.integers(0, 138 if src == 0 else 123)))
            if st == 2:
                gap = float(w["gap"][i])
                arr = max(arr, dt.date(2025, 4, 1) + dt.timedelta(days=int(np.ceil(gap)) + 1))
            arr = min(arr, dt.date(2025, 12, 31))
            groups = []
            for h in range(nhh):
                mem = int(rng.choice([1, 2, 3, 4], p=[0.5, 0.25, 0.15, 0.10]))
                groups.append({"hid": ids.num(5_000_000_000, 5_999_999_999), "keys": persons(mem)})
            if src == 0:
                batch = self.foreign_batch(arr)
                for g in groups:
                    for q, k in enumerate(g["keys"]):
                        self.foreign.append({"region": r, "batch": batch, "person": k, "hid": g["hid"],
                                             "role": "F" if q == 0 else "J", "addr": b["addr"], "consent": ck,
                                             "from": arr, "permit": "EU" if rng.random() < 0.18 else "DOV"})
            else:
                posted = arr + dt.timedelta(days=int(rng.integers(14, 150)))
                if posted <= READ:          # posted late: the backlog the counters worked off after the reading
                    posted = READ + dt.timedelta(days=int(rng.integers(1, 61)))
                ch = "EUPRAVA" if rng.random() < 0.22 else "UE"
                t = self.post_time(posted, ch)
                for gi, g in enumerate(groups):
                    for q, k in enumerate(g["keys"]):
                        self.postings.append({"region": r, "time": t + dt.timedelta(seconds=41 * (gi * 5 + q)),
                                              "channel": ch, "ue": ue_of[m["code"]], "person": k, "hid": g["hid"],
                                              "role": "F" if q == 0 else "J", "etype": "REG_PERM", "edate": arr,
                                              "old": None, "new": b["addr"],
                                              "dn": (X["dn"] if X["dn"] > 0 else 1) if w["has_dn"][i] else None,
                                              "consent": ck, "rev": None})
                if w["has_dn"][i] and X["dn"] < 0:
                    pass
            # later counter records with the dwelling number
            if addr_only[i]:
                for g in groups[:int(w["n_e1"][i])]:
                    d = dt.date(2026, 2, 1) + dt.timedelta(days=int(rng.integers(0, 290)))
                    t = self.post_time(d)
                    for q, k in enumerate(g["keys"]):
                        self.postings.append({"region": r, "time": t + dt.timedelta(seconds=29 * q), "channel": "UE",
                                              "ue": ue_of[m["code"]], "person": k, "hid": g["hid"],
                                              "role": "F" if q == 0 else "J", "etype": "DN_SUPPL", "edate": arr,
                                              "old": b["addr"], "new": b["addr"], "dn": X["dn"], "consent": None,
                                              "rev": None})
            # the departure of the household that left the dwelling
            if st == 2:
                dep = arr - dt.timedelta(days=int(np.ceil(float(w["gap"][i]))))
                self.departure(r, X["hh"][0], X, dep, ue_of)
                self.golden_rows.append({"region": r, "item": "vacated_s2", "loc": X, "placed": None, "i": i,
                                         "hid": X["hh"][0][0]})
                if addr_only[i] and not w["uniq_vac"][i]:
                    p = o_occ[-1]
                    hh = parts[p]["hh"][0]
                    self.departure(r, hh, parts[p], dep, ue_of)
                    self.golden_rows.append({"region": r, "item": "vacated", "loc": parts[p], "hid": hh[0]})
                    n_comp += 1
            if addr_only[i] and st != 2 and w["false_vac"][i] < 0.072 and o_occ:
                d = int(np.ceil(float(w["false_vac"][i]) / 0.0004))
                p = o_occ[-1]
                hh = parts[p]["hh"][0]
                self.departure(r, hh, parts[p], arr - dt.timedelta(days=d), ue_of)
                self.golden_rows.append({"region": r, "item": "vacated", "loc": parts[p], "hid": hh[0]})
                n_comp += 1
            for p in pnos:
                extra_parts.append(parts[p])
            rec["rows"].append({"i": i, "X": X, "groups": groups, "src": src, "arr": arr})
        rec["n_companions"] = n_comp
        return rec

    def foreign_batch(self, arr):
        """The monthly batch a foreigners' office registration is posted in: permits take weeks to months."""
        rng = self.rng
        d = arr + dt.timedelta(days=int(rng.integers(35, 160)))
        d = max(d, dt.date(2026, 2, 1))
        d = min(d, dt.date(2026, 11, 1))
        return batch_day(d.year, d.month)

    # ------------------------------------------------------------------ step 1's records
    def step1_records(self, r, s, loc1, hh1, ue_of, gen):
        """Every order of the campaign as its records: the referral's item, the calls, and for the dwellings found
        without a registered resident the administrative unit's procedures and the dated facts of the case. Each
        record is written from core's rows (the person's own day of leaving, the statements and the month each
        names, a second order's item and the person and day it names, mail not collected or refused) and none is
        redrawn here."""
        rng = self.rng
        ids = self.ids
        O, Fd, P = s["orders"], s["findings"], s["persons"]
        n = s["found"]
        flag, npers, row = Fd["flag"], Fd["npers"], Fd["order"]
        pstart = np.r_[0, np.cumsum(npers)[:-1]]
        p_left, p_ev = P["p_left"], P["p_ev"]
        stmt_month, stmt_other = P["stmt_month"], P["stmt_other"]
        keys = {}
        self.order_reason = getattr(self, "order_reason", {})

        def month_of(m):
            return dt.date(2023 + int(m) // 12, int(m) % 12 + 1, 1)

        def item_row(k, person, loc, reason=None, left=None, kind=None, lodged=None, idate=None):
            basis = int(O["basis"][k]) if k is not None else 1
            lodged = dday(int(O["lodged"][k])) if lodged is None else lodged
            idate = dday(int(O["item"][k])) if idate is None else idate
            refno = "NPP-%05d/%d" % (ids.num(1, 99999), lodged.year)
            item = kind or ("RETURNED_MAIL" if basis == 1 else "OWNER_NOTICE")
            by = "POST" if item == "RETURNED_MAIL" else "OWNER"
            self.referrals.append({"region": r, "refno": refno, "lodged": lodged, "by": by, "person": person,
                                   "addr": loc["addr"], "dn": loc["dn"], "item": item, "idate": idate,
                                   "reason": reason if item == "RETURNED_MAIL" else None,
                                   "left": left if item == "OWNER_NOTICE" else None, "ue": ue_of[loc["mun"]]})

        def calls(k, loc, outcome, moved_in=None, stmts=(), other_occ=False):
            basis = int(O["basis"][k])
            order = self.order_ref(r, "REFERRAL" if basis > 0 else "AREA")
            self.order_reason[order] = basis
            self.visit_calls(r, order, "REFERRAL" if basis > 0 else "AREA", loc, int(O["day"][k]),
                             int(O["lodged"][k]) if basis > 0 else -1, outcome, ue_of, moved_in=moved_in, stmts=stmts,
                             other_occ=other_occ)

        def mail_reason():
            return str(rng.choice(["MOVED", "UNKNOWN"], p=[0.55, 0.45]))

        # ---- the dwellings found without a registered resident, each on its first order ----
        for i in range(n):
            if flag[i] == 2:
                continue
            k = int(row[i])
            basis, day, item = int(O["basis"][k]), int(O["day"][k]), int(O["item"][k])
            loc = loc1[i]
            pk = [ids.key() for _ in range(int(npers[i]))]
            keys[i] = pk
            stmts = []
            names = bool(Fd["names_day"][i])
            if flag[i] == 1:
                # struck before the provisional reading on an earlier procedure
                lo = (item if basis > 0 else int(O["left"][k])) + 20
                dec = dday(int(core.wd_between(OCL.random(), lo, core.D_READ - 2)))
                hidv = ids.num(5_000_000_000, 5_999_999_999)
                for q, key in enumerate(pk):
                    g = pstart[i] + q
                    opened = wd_before(dec, int(rng.integers(15, 60)))
                    nlf = None
                    if rng.random() < 0.5 and int(p_left[g]) < dnum(dec) - 5:
                        nlf = dday(int(p_left[g]))
                    self.procedures.append(self.proc(r, loc, key, hidv, ue_of, opened, dec, "STRUCK", nlf))
            else:
                hid = hh1[i]
                ap_person = int(rng.integers(len(pk))) if flag[i] == 3 else -1
                ap_kind = "APPEARED" if rng.random() < 0.6 else "APPEAL"
                cday = dday(day)
                for q, key in enumerate(pk):
                    g = pstart[i] + q
                    nlf = dday(int(p_left[g])) if int(p_ev[g]) == 0 else None
                    if stmt_month[g] >= 0:
                        stmts.append((key, month_of(stmt_month[g])))
                    if stmt_other[g] >= 0:
                        stmts.append((key, month_of(stmt_other[g])))
                    opened = wd_after(cday, int(rng.integers(3, 20)))
                    decided = dday(int(core.wd_between(OCL.random(), day + 25, min(core.D_CUT, day + 110))))
                    if opened >= decided:
                        opened = wd_before(decided, int(rng.integers(5, 12)))
                    if q == ap_person and ap_kind == "APPEARED":
                        self.procedures.append(self.proc(r, loc, key, hid[0], ue_of, opened, decided, "DISCONTINUED",
                                                         None, appeared=True))
                    elif q == ap_person:
                        first_dec = wd_before(decided, 30)
                        if first_dec <= opened:
                            first_dec = wd_after(opened, 3)
                        ap_day = wd_after(decided, int(rng.integers(20, 60)))
                        if ap_day > CUT:
                            ap_day = wd_draw(decided + dt.timedelta(days=1), CUT)
                        self.procedures.append(self.proc(r, loc, key, hid[0], ue_of, opened, first_dec, "STRUCK", nlf,
                                                         appeal=("UPHELD", ap_day)))
                    else:
                        self.procedures.append(self.proc(r, loc, key, hid[0], ue_of, opened, decided, "STRUCK", nlf))
                # mail to a person of the household that came back not collected or refused, on a referral no
                # order was issued on
                if Fd["has_mail"][i]:
                    g = int(Fd["mail_person"][i])
                    item_row(None, pk[g - pstart[i]], loc, kind="RETURNED_MAIL",
                             reason="REFUSED" if Fd["mail_refused"][i] else "NOT_COLLECTED",
                             lodged=dday(int(Fd["mail_lodged"][i])), idate=dday(int(Fd["mail_item"][i])))
            if basis > 0:
                item_row(k, pk[0], loc, reason=mail_reason(), left=dday(int(p_left[pstart[i]])) if names else None)
            mi = int(Fd["moved_in"][i])
            moved_in = dday(mi) if mi >= 0 else None
            calls(k, loc, "FOUND", moved_in=moved_in, stmts=stmts,
                  other_occ=(moved_in is not None) or rng.random() < 0.18)
        # ---- a second order on a dwelling already among the findings: the dwelling and household are the first's;
        # its item is written as what it is (returned mail, or an owner's notice), about the person core names ----
        for i in np.flatnonzero(flag == 2):
            k = int(row[i])
            j = int(Fd["first_of"][i])
            loc = loc1[j]
            basis = int(O["basis"][k])
            if basis > 0:
                g = int(Fd["second_person"][i])
                sd = int(Fd["second_day"][i])
                item_row(k, keys[j][g - pstart[j]], loc, reason=mail_reason(),
                         left=dday(sd) if (basis == 2 and sd >= 0) else None)
            calls(k, loc, "FOUND")
        # ---- dwellings visited where a registered person was found living there ----
        for k in np.flatnonzero(~O["found"]):
            k = int(k)
            j = self.take_in_unit(gen, r, int(O["unit"][k]), occ=True)
            b = gen["blds"][gen["b"][j]]
            loc = {"mun": b["mun"], "ko": b["ko"], "bno": b["bno"], "pno": int(gen["pno"][j]), "addr": b["addr"],
                   "dn": int(gen["dn"][j])}
            if int(O["basis"][k]) == 1:
                item_row(k, ids.key(), loc, reason=str(rng.choice(["REFUSED", "NOT_COLLECTED"], p=[0.3, 0.7])))
            elif int(O["basis"][k]) == 2:
                named = rng.random() < 0.6
                lft = dday(int(O["item"][k]) - int(rng.integers(5, 60))) if named else None
                item_row(k, ids.key(), loc, left=lft)
            calls(k, loc, "RESIDENT")

    def order_ref(self, r, basis):
        return "%s-%d-%05d" % ("IN" if basis == "REFERRAL" else "PO", 2026, self.ids.num(1, 99999))

    def proc(self, r, loc, person, hid, ue_of, opened, decided, outcome, nlf, appeared=False, appeal=None):
        return {"region": r, "procno": "210-%d/%d" % (self.ids.num(100, 99999), opened.year),
                "ue": ue_of[loc["mun"]], "person": person, "hid": hid, "addr": loc["addr"], "dn": loc["dn"],
                "opened": opened, "decided": decided, "outcome": outcome, "nlf": nlf,
                "appeared": "Y" if appeared else "N", "appeal": "Y" if appeal else "N",
                "appeal_result": appeal[0] if appeal else None, "appeal_date": appeal[1] if appeal else None}

    def visit_calls(self, r, order, basis, loc, day, lodged, outcome, ue_of, moved_in=None, stmts=(), other_occ=False):
        """One to three calls on a dwelling under one order, on working days; the last, on the day core gives,
        records what was found."""
        rng = self.rng
        ncalls = int(rng.choice([1, 2, 3], p=[0.38, 0.40, 0.22]))
        insp = "INS%03d" % int(rng.integers(11, 240))
        days = [day]
        floor = max(core.D_CAMPAIGN[0] - 7, lodged + 1)
        for _ in range(ncalls - 1):
            d = int(core.WD[core.wd_index(days[0]) - core.wd_span(int(rng.integers(4, 26)))])
            if d < floor:
                break
            days.insert(0, d)
        ncalls = len(days)
        for c, dn_ in enumerate(days, start=1):
            last = c == ncalls
            h = int(rng.choice(range(8, 20), p=np.array([5, 8, 9, 9, 8, 6, 6, 7, 9, 10, 9, 14]) / 100))
            row = {"region": r, "order": order, "basis": basis,
                   "mun": loc["mun"], "ko": loc["ko"], "bno": loc["bno"], "pno": loc["pno"], "addr": loc["addr"],
                   "dn": loc["dn"], "call": c, "date": dday(dn_), "time": "%02d:%02d" % (h, int(rng.integers(0, 60))),
                   "result": None, "found": None, "moved_in": None, "stmt_by": None, "stmt_month": None,
                   "stmt_person": None, "inspector": insp, "ue": ue_of[loc["mun"]]}
            if not last:
                row["result"] = "NO_ANSWER" if rng.random() < 0.85 else "NO_ACCESS"
            elif outcome == "RESIDENT":
                row["result"] = "REGISTERED_FOUND"
                row["found"] = "REGISTERED PERSON"
            else:
                row["result"] = "NONE_REGISTERED"
                if other_occ or moved_in is not None:
                    row["found"] = "OTHER OCCUPANTS"
                    row["moved_in"] = moved_in
                else:
                    row["found"] = "NOBODY"
            self.visits.append(row)
        by_used = set()
        for k, month in stmts:
            by = "NEIGHBOUR" if "NEIGHBOUR" not in by_used and rng.random() < 0.7 else "MANAGER"
            if by in by_used:
                by = "NEIGHBOUR" if by == "MANAGER" else "MANAGER"
            by_used.add(by)
            sd = day if rng.random() < 0.6 else \
                min(core.D_CUT, int(core.WD[core.wd_index(day) + core.wd_span(int(rng.integers(1, 12)))]))
            self.visits.append({**self.visits[-1], "call": ncalls + 1, "date": dday(sd),
                                "time": "%02d:%02d" % (int(rng.integers(9, 18)), int(rng.integers(0, 60))),
                                "result": "STATEMENT", "found": None, "moved_in": None,
                                "stmt_by": by, "stmt_month": month, "stmt_person": k})
            ncalls += 1

    # ------------------------------------------------------------------ step 3's records
    def step3_records(self, r, w, ev_loc, ev_mun, miss_bin, merge_bin, partner, is_late, lack, known, sel, standing,
                      ue_of, persons, new_hh, members_draw, gen, prov_m):
        rng = self.rng
        ids = self.ids
        ne = w["kind"].size
        p_read = w["posted"] <= core.D_READ
        p_prev = w["posted"] <= core.D_READ_PREV
        p_cut = w["posted"] <= core.D_CUT
        y25 = w["year"] == 2025
        partner_of = {int(partner[i]): int(i) for i in range(ne) if partner[i] >= 0}
        permits = {}
        for i in range(ne):
            kind = KIND_NAMES[w["kind"][i]]
            loc = ev_loc[i]
            ev = dday(w["event"][i])
            if i in partner_of:          # the record dates of a partner sit at the distance its event's bin names
                pass
            # which record is the far one, and how far
            far = None
            if miss_bin[i]:
                lo, hi = {1: (91, 180), 2: (181, 365), 3: (181, 364)}[miss_bin[i]]
                regs = [x for x, f in (("C", p_cut[i]), ("R", w["ret"][i]), ("M", w["mun"][i]), ("A", w["acc"][i])) if f]
                nonc = [x for x in regs if x != "C"]
                far = str(rng.choice(nonc)) if nonc else "C"
                room_back = (ev - dt.date(2025, 1, 1)).days
                room_fwd = (dt.date(2025, 12, 31) - ev).days
                if far == "C":
                    room_fwd = min(room_fwd, (dday(w["posted"][i]) - ev).days - 1)
                opts = []
                if room_back >= lo:
                    opts.append(-int(rng.integers(lo, min(hi, room_back) + 1)))
                if room_fwd >= lo:
                    opts.append(int(rng.integers(lo, min(hi, room_fwd) + 1)))
                assert opts, "no room for the far record"
                far_shift = int(rng.choice(opts))
            rdate = {x: ev + dt.timedelta(days=int(rng.integers(-6, 7))) if x != "C" else ev for x in "CRMA"}
            for x in "RMA":
                if rdate[x].year != ev.year:
                    rdate[x] = ev
            if far:
                rdate[far] = ev + dt.timedelta(days=far_shift)
            # the cadastre's own posting
            if p_cut[i] and dday(w["posted_day"][i]) >= dt.date(2025, 1, 1):
                pdate = dday(w["posted_day"][i])           # the cadastre's own working day (core's posted_day)
                code = {"new house": "NEW_PART", "new flat": "NEW_PART", "extension": "NEW_PART",
                        "change into housing": "USE_CHANGE_IN", "division": "DIVISION",
                        "back from accommodation": "USE_CHANGE_IN", "merger": "MERGER", "demolition": "DELETION",
                        "to accommodation": "USE_CHANGE_OUT", "to business": "USE_CHANGE_OUT"}[kind]
                self.changelog.append({"region": r, "posted": pdate, "edate": rdate["C"], "type": code,
                                       "ko": loc["ko"], "bno": loc["bno"], "pno": loc["pno"], "addr": loc["addr"],
                                       "dn": loc["dn"], "parcel": loc["parcel"], "pred": loc.get("pred", ""),
                                       "succ": loc.get("succ", ""),
                                       "use_new": {"to accommodation": "1212000", "to business": "1220000"}.get(kind, ""),
                                       "ue": ue_of[loc["mun"]]})
            if w["ret"][i] and w["year"][i] == 2025 and kind in ("new house", "new flat", "extension", "change into housing"):
                key = (loc["addr"], kind == "new flat")
                if kind == "new flat" and key in permits:
                    permits[key]["n"] += 1
                    permits[key]["dates"].append(rdate["R"])
                else:
                    permits[key] = {"region": r, "mun": loc["mun"], "ko": loc["ko"], "parcel": loc["parcel"],
                                    "addr": loc["addr"] if (kind != "new house" or not p_cut[i] or rng.random() < 0.86)
                                    else None,
                                    "kind": {"new house": "NEW", "new flat": "NEW", "extension": "EXTENSION",
                                             "change into housing": "CONVERSION"}[kind],
                                    "bkind": "ONE_DWELLING" if kind == "new house" else "MULTI_DWELLING",
                                    "n": 1, "dates": [rdate["R"]], "area": None}
            if w["mun"][i] and w["year"][i] >= 2024 and kind in ("change into housing", "demolition", "to business",
                                                                 "to accommodation"):
                eff = rdate["M"]
                self.decisions.append({"region": r, "mun": loc["mun"],
                                       "type": {"change into housing": "USE_CHANGE_TO_DWELLING",
                                                "demolition": "DEMOLITION_NOTICE",
                                                "to business": "USE_CHANGE_FROM_DWELLING",
                                                "to accommodation": "USE_CHANGE_FROM_DWELLING"}[kind],
                                       "decided": eff - dt.timedelta(days=int(rng.integers(0, 45))) if kind != "demolition"
                                       else eff + dt.timedelta(days=int(rng.integers(0, 30))),
                                       "effective": eff, "ko": loc["ko"], "bno": loc["bno"],
                                       "pno": loc["pno"] if kind != "demolition" else None, "parcel": loc["parcel"],
                                       "addr": loc["addr"] if (not p_cut[i] or rng.random() < 0.92) else None})
            if w["acc"][i]:
                if kind == "to accommodation":
                    self.accom.append({"region": r, "type": str(rng.choice(["APARTMA", "APARTMA", "HOLIDAY_HOME"])),
                                       "unit": "WHOLE_DWELLING", "addr": loc["addr"], "dn": loc["dn"],
                                       "units": 1, "beds": int(rng.integers(2, 8)), "reg": rdate["A"], "dereg": None,
                                       "mun": loc["mun"]})
                elif kind == "back from accommodation":
                    self.accom.append({"region": r, "type": "APARTMA", "unit": "WHOLE_DWELLING", "addr": loc["addr"],
                                       "dn": loc["dn"], "units": 1, "beds": int(rng.integers(2, 6)),
                                       "reg": dt.date(2016, 1, 1) + dt.timedelta(days=int(rng.integers(0, 2400))),
                                       "dereg": rdate["A"], "mun": loc["mun"]})
            # the households of dwellings standing but missing from the frame
            if w["sign"][i] > 0 and not p_read[i] and not (w["year"][i] < 2025 and p_prev[i]):
                if w["occ"][i]:
                    nh = int(rng.choice([1, 2], p=[0.93, 0.07]))
                    self.nopart.append({"region": r, "mun": loc["mun"], "addr": loc["addr"], "dn": loc["dn"],
                                        "persons": sum(members_draw() for _ in range(nh)), "households": nh,
                                        "first": min(ev + dt.timedelta(days=int(rng.integers(3, 60))),
                                                     dt.date(2025, 12, 31))})
                elif is_late[i]:
                    arr = min(dt.date(2025, 12, 31), max(ev + dt.timedelta(days=int(rng.integers(5, 40))),
                                                          dt.date(2025, 9, 1) + dt.timedelta(days=int(rng.integers(0, 100)))))
                    if arr <= ev:
                        arr = ev + dt.timedelta(days=1)
                    posted = arr + dt.timedelta(days=int(rng.integers(20, 120)))
                    if posted <= READ:
                        posted = READ + dt.timedelta(days=int(rng.integers(1, 61)))
                    t = self.post_time(posted)
                    hid = ids.num(5_000_000_000, 5_999_999_999)
                    for q, k in enumerate(persons(members_draw())):
                        self.postings.append({"region": r, "time": t + dt.timedelta(seconds=33 * q), "channel": "UE",
                                              "ue": ue_of[loc["mun"]], "person": k, "hid": hid,
                                              "role": "F" if q == 0 else "J", "etype": "REG_PERM", "edate": arr,
                                              "old": None, "new": loc["addr"], "dn": loc["dn"] if loc["dn"] > 0 else None,
                                              "consent": ids.key(), "rev": None})
            # last year's outstanding items
            if standing[i] and known[i]:
                held = [x for x, f in (("CADASTRE", p_cut[i] and w["posted"][i] <= core.D_CUT - 365), ("RETURN", w["ret"][i]),
                                       ("DECISION", w["mun"][i]), ("ACCOMMODATION", w["acc"][i])) if f]
                self.annex_items.append({"region": r, "mun": loc["mun"], "kind": kind, "sign": int(w["sign"][i]),
                                         "edate": ev, "addr": loc["addr"], "dn": loc["dn"],
                                         "pid": loc["pid"] if w["sign"][i] < 0 or p_cut[i] else "",
                                         "ko": loc["ko"], "bno": loc["bno"], "pno": loc["pno"],
                                         "held": ", ".join(held) if held else "FIELD CHECK"})
        for key, p in permits.items():
            p["completed"] = sorted(p["dates"])[len(p["dates"]) // 2]
            p["permit"] = "351-%d/%d" % (ids.num(100, 9999), int(rng.choice([2021, 2022, 2023, 2023, 2024])))
            p["area"] = round(float(sum(rng.lognormal(4.2 if p["bkind"] != "ONE_DWELLING" else 4.85, 0.3)
                                        for _ in range(p["n"]))), 1)
            self.returns.append(p)
        # rooms let in a household's own dwelling: accommodation units at occupied parts
        n_rooms = int(w["rooms_units_occupied"])
        occ_free = np.flatnonzero(gen["occ"] & ~gen["taken"] & (gen["mun"] != ""))
        pick = rng.choice(occ_free, n_rooms, replace=False)
        for j in pick:
            gen["taken"][j] = True
            b = gen["blds"][gen["b"][j]]
            reg = dt.date(2012, 1, 1) + dt.timedelta(days=int(rng.integers(0, 5050)))
            dereg = None
            if rng.random() < 0.2:
                dereg = reg + dt.timedelta(days=int(rng.integers(200, 2500)))
                if dereg > ASOF:
                    dereg = None
            self.accom.append({"region": r, "type": str(rng.choice(["ROOMS", "ROOMS", "TOURIST_FARM"])),
                               "unit": "ROOMS", "addr": b["addr"], "dn": int(gen["dn"][j]),
                               "units": int(rng.integers(1, 5)), "beds": int(rng.integers(2, 10)), "reg": reg,
                               "dereg": dereg, "mun": b["mun"]})
        # addresses with registered persons and no dwelling: collective and statutory addresses, buildings not yet
        # complete, holiday buildings
        n_nd = int(w["no_dwelling_addresses"])
        for q in range(n_nd):
            mun = self.pick_mun_r(r, prov_m)
            u = rng.random()
            addr = ids.num(10_000_000, 30_000_000)
            if u < 0.22:
                persons_n, hh_n = int(rng.integers(3, 90)), int(rng.integers(2, 60))
            elif u < 0.55:
                persons_n, hh_n = int(rng.integers(1, 6)), int(rng.integers(1, 3))
                if rng.random() < 0.35:     # a building completed after the reference date
                    nb = self.new_building({"code": mun}, r, 1, 2026, "house")
                    d = dt.date(2026, 1, 8) + dt.timedelta(days=int(rng.integers(0, 260)))
                    self.changelog.append({"region": r, "posted": d + dt.timedelta(days=int(rng.integers(15, 80))),
                                           "edate": d, "type": "NEW_PART", "ko": nb["ko"], "bno": nb["bno"], "pno": 1,
                                           "addr": addr, "dn": -1, "parcel": nb["parcel"],
                                           "pred": "", "succ": "", "use_new": "", "ue": ue_of[mun]})
            else:
                persons_n, hh_n = int(rng.integers(1, 4)), 1
            hh_n = min(hh_n, persons_n)
            self.nopart.append({"region": r, "mun": mun, "addr": addr, "dn": -1, "persons": persons_n,
                                "households": hh_n, "first": dt.date(1995, 1, 1) + dt.timedelta(days=int(rng.integers(0, 11300)))})

    # ------------------------------------------------------------------ texture that decides nothing
    def texture(self, r, gen, hh_of, ue_of, prov_m, loc_gen, members_draw):
        rng = self.rng
        ids = self.ids
        blds = gen["blds"]
        free_occ = np.flatnonzero(gen["occ"] & ~gen["taken"])
        free_emp = np.flatnonzero(~gen["occ"] & ~gen["taken"] & (gen["dn"] > 0))
        drop = gen.get("drop", set())
        # moves within the country, arrivals and departures with an event date in 2026
        n_moves = int(rng.poisson((41500, 40800)[r]))
        src = rng.choice(free_occ, n_moves)
        dst = rng.choice(np.r_[free_occ, free_emp], n_moves)
        for q in range(n_moves):
            a, b = int(src[q]), int(dst[q])
            if a in drop or b in drop:
                continue
            ed = REF + dt.timedelta(days=int(rng.integers(0, 330)))
            posted = ed + dt.timedelta(days=int(min(200, rng.gamma(1.1, 6.0))))
            if posted > CUT:
                continue
            if posted <= READ:              # posted before the reading: not in the postings file
                continue
            ch = "EUPRAVA" if rng.random() < 0.27 else "UE"
            t = self.post_time(posted, ch)
            la, lb = loc_gen(a), loc_gen(b)
            mem = int(rng.choice([1, 1, 1, 2, 2, 3, 4]))
            hh = hh_of.get(a)
            hid = hh[0][0] if hh and rng.random() < 0.8 else ids.num(5_000_000_000, 5_999_999_999)
            et = str(rng.choice(["MOVE", "MOVE", "MOVE", "MOVE", "REG_PERM", "DEREG_ABROAD"]))
            for k in range(mem):
                self.postings.append({"region": r, "time": t + dt.timedelta(seconds=23 * k), "channel": ch,
                                      "ue": ue_of[lb["mun"]], "person": ids.key(), "hid": hid,
                                      "role": "F" if k == 0 else "J", "etype": et, "edate": ed,
                                      "old": la["addr"] if et != "REG_PERM" else None,
                                      "new": lb["addr"] if et != "DEREG_ABROAD" else None,
                                      "dn": (lb["dn"] if lb["dn"] > 0 else None) if et != "DEREG_ABROAD" and rng.random() < 0.83 else None,
                                      "consent": (ids.key() if rng.random() < 0.6 else None) if et != "DEREG_ABROAD" else None,
                                      "rev": None})
        # postings made in error and reversed, some of them on events before the reference date
        n_rev = int(rng.poisson((168, 131)[r]))
        for q in range(n_rev):
            b = int(rng.choice(free_emp))
            lb = loc_gen(b)
            ed = dt.date(2025, 11, 1) + dt.timedelta(days=int(rng.integers(0, 120)))
            posted = ed + dt.timedelta(days=int(rng.integers(10, 60)))
            if posted <= READ:
                posted = READ + dt.timedelta(days=int(rng.integers(1, 41)))
            t = self.post_time(posted)
            hid = ids.num(5_000_000_000, 5_999_999_999)
            k = ids.key()
            self.postings.append({"region": r, "time": t, "channel": "UE", "ue": ue_of[lb["mun"]], "person": k,
                                  "hid": hid, "role": "F", "etype": "REG_PERM", "edate": ed, "old": None,
                                  "new": lb["addr"], "dn": lb["dn"], "consent": ids.key(), "rev": None,
                                  "_tok": ("rev", r, q), "_is": "orig"})
            t2 = self.post_time(posted + dt.timedelta(days=int(rng.integers(1, 40))))
            self.postings.append({"region": r, "time": t2, "channel": "UE", "ue": ue_of[lb["mun"]], "person": k,
                                  "hid": hid, "role": "F", "etype": "REVERSAL", "edate": ed, "old": None,
                                  "new": lb["addr"], "dn": lb["dn"], "consent": None, "rev": None,
                                  "_tok": ("rev", r, q), "_is": "rev"})
        # births and deaths of 2026 and births of late December, through the civil status register
        n_b = int(rng.poisson((8941, 9262)[r]))
        n_d = int(rng.poisson((9100, 11200)[r]))
        occ_list = free_occ
        for q in range(n_b + n_d):
            j = int(rng.choice(occ_list))
            if j in drop:
                continue
            b = blds[gen["b"][j]]
            birth = q < n_b
            d = dt.date(2025, 12, 1) + dt.timedelta(days=int(rng.integers(0, 365)))
            abroad = (not birth) and rng.random() < 0.03
            rec = d + dt.timedelta(days=int(rng.integers(2, 12) if not abroad else rng.integers(30, 200)))
            if rec > CUT:
                continue
            hh = hh_of.get(j)
            hid = hh[0][0] if hh else ids.num(5_000_000_000, 5_999_999_999)
            addr = b["addr"]
            if rec <= READ and not birth and d < REF:
                # a death posted before the reading: the household had already gone from the register
                hid = ids.num(5_000_000_000, 5_999_999_999)
                eb = blds[gen["b"][int(rng.choice(free_emp))]]
                addr = eb["addr"]
            if not birth and d < REF and hh and hh[0][1] == 1 and rec > READ:
                d = REF + dt.timedelta(days=int(rng.integers(0, 300)))     # a lone member's death falls in 2026
                rec = d + dt.timedelta(days=int(rng.integers(2, 12)))
                if rec > CUT:
                    continue
            self.civil.append({"region": r, "event": "BIRTH" if birth else "DEATH", "date": d,
                               "place": "ABROAD" if abroad else "SI", "person": ids.key(), "hid": hid,
                               "addr": addr, "received": rec})
        self.texture_offices(r, gen, ue_of, prov_m, loc_gen)
        # the foreigners' office's registrations with a residence date in 2026
        n_f = int(rng.poisson((10900, 9400)[r]))
        for q in range(n_f):
            j = int(rng.choice(np.r_[free_occ, free_emp]))
            if j in drop:
                continue
            b = blds[gen["b"][j]]
            d = REF + dt.timedelta(days=int(rng.integers(0, 300)))
            batch = self.foreign_batch(d)
            if batch < dt.date(d.year, d.month, 1):
                batch = batch_day(d.year, d.month)
            if batch > dt.date(2026, 11, 30):
                continue
            hid = ids.num(5_000_000_000, 5_999_999_999)
            for k in range(int(rng.choice([1, 1, 1, 2, 3]))):
                self.foreign.append({"region": r, "batch": batch, "person": ids.key(), "hid": hid,
                                     "role": "F" if k == 0 else "J", "addr": b["addr"],
                                     "consent": ids.key() if rng.random() < 0.9 else ids.taxno(), "from": d,
                                     "permit": "EU" if rng.random() < 0.18 else "DOV"})


def _texture_offices(self, r, gen, ue_of, prov_m, loc_gen):
    """Records of the same offices about other addresses: referrals no visit confirmed, procedures still open or
    decided on a later date, the cadastre's corrections and its 2026 postings, accommodation units outside the
    residential stock, municipal decisions on other buildings."""
    rng = self.rng
    ids = self.ids
    blds = gen["blds"]
    drop = gen.get("drop", set())
    free_occ = np.flatnonzero(gen["occ"] & ~gen["taken"])
    free_emp = np.flatnonzero(~gen["occ"] & ~gen["taken"] & (gen["dn"] > 0))
    allp = np.flatnonzero(~gen["taken"])
    # referrals with no finding behind them, some taken into a procedure
    n_ref = int(rng.poisson((15800, 14100)[r]))
    for q in range(n_ref):
        j = int(rng.choice(free_occ))
        if j in drop:
            continue
        loc = loc_gen(j)
        k = ids.key()
        lodged = dday(int(core.wd_between(rng.random(), dnum(dt.date(2025, 7, 1)), dnum(dt.date(2026, 6, 30)))))
        u = rng.random()
        if u < 0.55:
            item, reason, idate, left = "RETURNED_MAIL", str(rng.choice(["MOVED", "UNKNOWN", "REFUSED", "NOT_COLLECTED"],
                                                                       p=[.25, .25, .15, .35])), \
                wd_before(lodged, int(rng.integers(3, 40))), None
        elif u < 0.85:
            item, reason, idate = "OWNER_NOTICE", None, wd_before(lodged, int(rng.integers(2, 20)))
            left = lodged - dt.timedelta(days=int(rng.integers(20, 160)))
            if left < REF:      # a notice the administrative unit has not acted on names no date before 2026
                left = None
        else:
            item, reason, idate, left = "OFFICIAL_REQUEST", None, wd_before(lodged, int(rng.integers(2, 9))), None
        refno = "%s-%05d/%d" % ("NPP", ids.num(1, 99999), lodged.year)
        self.referrals.append({"region": r, "refno": refno, "lodged": lodged,
                               "by": {"RETURNED_MAIL": "POST", "OWNER_NOTICE": "OWNER",
                                      "OFFICIAL_REQUEST": "AUTHORITY"}[item], "person": k,
                               "addr": loc["addr"], "dn": loc["dn"], "item": item, "idate": idate, "reason": reason,
                               "left": left, "ue": ue_of[loc["mun"]]})
        if rng.random() < 0.52:
            opened = wd_after(lodged, int(rng.integers(5, 60)))
            v = rng.random()
            if v < 0.45 or opened > dt.date(2026, 10, 1):
                outcome, decided, nlf = "PENDING", None, None
            elif v < 0.8:
                outcome, decided, nlf = "DISCONTINUED", wd_after(opened, int(rng.integers(20, 120))), None
            else:
                decided = wd_after(opened, int(rng.integers(30, 150)))
                nlf = max(dt.date(2026, 2, 1), decided - dt.timedelta(days=int(rng.integers(10, 90))))
                outcome = "STRUCK"
            if decided is not None and decided > CUT:
                outcome, decided, nlf = "PENDING", None, None
            self.procedures.append({"region": r, "procno": "210-%d/%d" % (ids.num(100, 99999), opened.year),
                                    "ue": ue_of[loc["mun"]], "person": k, "hid": None, "addr": loc["addr"],
                                    "dn": loc["dn"], "opened": opened, "decided": decided, "outcome": outcome,
                                    "nlf": nlf, "appeared": "Y" if outcome == "DISCONTINUED" and rng.random() < 0.7 else "N",
                                    "appeal": "N", "appeal_result": None, "appeal_date": None})
    # the cadastre's corrections to parts in the frame
    n_cor = int(rng.poisson((24300, 21100)[r]))
    pick = rng.choice(allp, n_cor)
    for j in pick:
        j = int(j)
        if j in drop:
            continue
        loc = loc_gen(j)
        posted = dday(int(core.wd_between(rng.random(), dnum(dt.date(2025, 1, 2)), core.D_CUT)))
        typ = str(rng.choice(["CORR_AREA", "CORR_YEAR", "CORR_OWNER", "CORR_GEOMETRY", "CORR_ADDRESS_LINK"],
                             p=[.34, .12, .31, .17, .06]))
        self.changelog.append({"region": r, "posted": posted, "edate": None, "type": typ, "ko": loc["ko"],
                               "bno": loc["bno"], "pno": loc["pno"], "addr": loc["addr"], "dn": loc["dn"],
                               "parcel": loc["parcel"], "pred": "", "succ": "", "use_new": "", "ue": ue_of[loc["mun"]]})
    # 2026 events: new buildings completed and parts that left housing use during the year
    for q in range(int(rng.poisson((1430, 1180)[r]))):
        mun = self.pick_mun_r(r, prov_m)
        nb = self.new_building({"code": mun}, r, 1, 2026, "house")
        d = dt.date(2026, 1, 3) + dt.timedelta(days=int(rng.integers(0, 280)))
        posted = d + dt.timedelta(days=int(rng.integers(12, 120)))
        if posted > CUT:
            continue
        npart = int(rng.choice([1, 1, 1, 2, 4, 6, 9, 12]))
        for p in range(1, npart + 1):
            self.changelog.append({"region": r, "posted": posted, "edate": d, "type": "NEW_PART", "ko": nb["ko"],
                                   "bno": nb["bno"], "pno": p, "addr": nb["addr"], "dn": p if npart > 1 else -1,
                                   "parcel": nb["parcel"], "pred": "", "succ": "", "use_new": "",
                                   "ue": ue_of[mun]})
    for q in range(int(rng.poisson((540, 470)[r]))):
        j = int(rng.choice(free_emp))
        if j in drop or gen["taken"][j]:
            continue
        gen["taken"][j] = True
        loc = loc_gen(j)
        d = dt.date(2026, 1, 5) + dt.timedelta(days=int(rng.integers(0, 260)))
        posted = d + dt.timedelta(days=int(rng.integers(10, 90)))
        if posted > CUT:
            continue
        typ = str(rng.choice(["USE_CHANGE_OUT", "DELETION", "MERGER"], p=[.6, .25, .15]))
        self.changelog.append({"region": r, "posted": posted, "edate": d, "type": typ, "ko": loc["ko"], "bno": loc["bno"],
                               "pno": loc["pno"], "addr": loc["addr"], "dn": loc["dn"], "parcel": loc["parcel"],
                               "pred": "", "succ": "", "use_new": "1220000" if typ == "USE_CHANGE_OUT" else "",
                               "ue": ue_of[loc["mun"]]})
        if typ == "USE_CHANGE_OUT" and rng.random() < 0.4:
            self.accom.append({"region": r, "type": "APARTMA", "unit": "WHOLE_DWELLING", "addr": loc["addr"],
                               "dn": loc["dn"], "units": 1, "beds": int(rng.integers(2, 7)),
                               "reg": d + dt.timedelta(days=int(rng.integers(0, 20))), "dereg": None, "mun": loc["mun"]})
    # accommodation outside the residential stock: holiday buildings, guest houses, units in business buildings
    for q in range(int(rng.poisson((6100, 3900)[r]))):
        mun = self.pick_mun_r(r, prov_m)
        reg = dt.date(2004, 1, 1) + dt.timedelta(days=int(rng.integers(0, 8000)))
        if reg > dt.date(2026, 11, 20):
            continue
        dereg = None
        if rng.random() < 0.16:
            dereg = reg + dt.timedelta(days=int(rng.integers(100, 3000)))
            if dereg > dt.date(2026, 11, 28):
                dereg = None
        u = rng.random()
        typ, unit = ("HOLIDAY_HOME", "WHOLE_BUILDING") if u < 0.33 else ("GUEST_HOUSE", "ROOMS") if u < 0.55 else \
            ("APARTMA", "WHOLE_DWELLING") if u < 0.85 else ("CAMP", "PITCHES")
        self.accom.append({"region": r, "type": typ, "unit": unit, "addr": ids.num(10_000_000, 30_000_000),
                           "dn": int(rng.integers(1, 9)) if unit == "WHOLE_DWELLING" else -1,
                           "units": int(rng.integers(1, 4)) if unit != "PITCHES" else int(rng.integers(10, 120)),
                           "beds": int(rng.integers(2, 12)) if unit != "PITCHES" else int(rng.integers(30, 400)),
                           "reg": reg, "dereg": dereg, "mun": mun})
    # municipal decisions on buildings that hold no dwelling
    for q in range(int(rng.poisson((760, 690)[r]))):
        mun = self.pick_mun_r(r, prov_m)
        nb = self.new_building({"code": mun}, r, 1, 1980, "multi")
        eff = dt.date(2024, 1, 8) + dt.timedelta(days=int(rng.integers(0, 1040)))
        if eff > dt.date(2026, 11, 27):
            continue
        typ = str(rng.choice(["USE_CHANGE_NONRESIDENTIAL", "DEMOLITION_NOTICE"], p=[.62, .38]))
        self.decisions.append({"region": r, "mun": mun, "type": typ,
                               "decided": eff - dt.timedelta(days=int(rng.integers(0, 40))), "effective": eff,
                               "ko": nb["ko"], "bno": nb["bno"], "pno": None if typ == "DEMOLITION_NOTICE" else 1,
                               "parcel": nb["parcel"], "addr": nb["addr"] if rng.random() < 0.5 else None})


World.texture_offices = _texture_offices
