"""The South hub's systems around core.py's world. Every row is written from simulate()'s arrays (desk, day, run, H,
ho_s, L_s, ha_s, off_s, n, nc, yr, half, F, P, U) and none of them moves: the build only adds what the hub's systems
add around them, the calendar of business days, the crews, each approver's clock-on, the staff numbers, the batch
ids, the payment references and the dates investigations booked each reversal on.

  keying system       batch_ledger_2024_2026.csv     one row per work batch, stamped at open, submit and release
  release bench       rejections_2024_2026.csv       one row per payment the bench stopped at release
  investigations      reversals_2024_2026.csv        one row per reversal booked (a recall booked twice is two rows)
  time and attendance watch_register_2024_2026.csv   one row per watch worked, makers and approvers
  reference data      desk_codes.csv                 the desk codes in use and the desk each one belongs to

How the rows come to exist. A crew is a desk's makers on one date with one rostered start. Its approvers are seniors
of the desk, each clocking on around the start (most a few minutes after it); the release system routes every batch of a
maker's watch to one of them, and an approver takes a maker's batches only while no other maker's batch is waiting
with them between submit and release, so a busy crew has more approvers. A maker clocks on core.py's off_s before
the approver (which keeps every release after its submit); every time is held to the second from those clock-ons.
Investigations books a reversal when a client or a beneficiary asks for one, within 60 days of release. The Tax and
statutory desk's code changed from TAX to TXS in 2025, person by person as profiles were moved, so both codes are in
use that year.
"""
import csv
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402

ORG = "Tullyvane Payment Services"
FILES = {"batches": "batch_ledger_2024_2026.csv", "rejections": "rejections_2024_2026.csv",
         "reversals": "reversals_2024_2026.csv", "watches": "watch_register_2024_2026.csv",
         "codes": "desk_codes.csv"}
SEED = 3207_0032
CODES = ["SUP", "PAY", "XBR", "TAX", "SDY", "TRS"]
NEW_TAX, TAX_SWITCH = "TXS", (dt.date(2025, 4, 1), dt.date(2025, 11, 28))
KIND_CODE = "SWJ"
EPOCH = dt.datetime(2024, 1, 1)
PERIODS = [(dt.date(2024, 1, 1), dt.date(2024, 12, 31)), (dt.date(2025, 1, 1), dt.date(2025, 6, 30)),
           (dt.date(2025, 7, 1), dt.date(2025, 12, 31)), (dt.date(2026, 1, 1), dt.date(2026, 12, 31))]
# Irish public holidays and the TARGET closing days the bureau observes (Good Friday, Easter Monday)
HOLIDAYS = {dt.date.fromisoformat(s) for s in (
    "2024-01-01 2024-02-05 2024-03-18 2024-03-29 2024-04-01 2024-05-06 2024-06-03 2024-08-05 2024-10-28 2024-12-25 "
    "2024-12-26 2025-01-01 2025-02-03 2025-03-17 2025-04-18 2025-04-21 2025-05-05 2025-06-02 2025-08-04 2025-10-27 "
    "2025-12-25 2025-12-26 2026-01-01 2026-02-02 2026-03-17 2026-04-03 2026-04-06 2026-05-04 2026-06-01 2026-08-03 "
    "2026-10-26 2026-12-25 2026-12-28 2027-01-01 2027-02-01 2027-03-17 2027-03-26 2027-03-29").split()}
# each desk's rostered crew starts (minutes after midnight) and how its maker-days spread over them; Cross-border and
# Treasury run a late crew for the American cut-offs, whose long watches end after midnight
SLOTS = {0: ([420, 450, 480, 510, 540], [0.15, 0.25, 0.30, 0.20, 0.10]),
         1: ([420, 450, 480, 510], [0.20, 0.30, 0.30, 0.20]),
         2: ([420, 480, 540, 900], [0.25, 0.30, 0.25, 0.20]),
         3: ([450, 480, 510, 540], [0.20, 0.35, 0.30, 0.15]),
         4: ([420, 480, 540, 600], [0.30, 0.30, 0.25, 0.15]),
         5: ([420, 480, 960], [0.40, 0.45, 0.15])}


def business_days(a, b):
    out, d = [], a
    while d <= b:
        if d.weekday() < 5 and d not in HOLIDAYS:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def next_business(d):
    while d.weekday() >= 5 or d in HOLIDAYS:
        d += dt.timedelta(days=1)
    return d


def prev_business(d):
    while d.weekday() >= 5 or d in HOLIDAYS:
        d -= dt.timedelta(days=1)
    return d


def day_weight(desk, d, last_rank):
    """How busy a business day is at a desk: payroll runs before month end, the Revenue deadlines mid-month, supplier
    runs at month end, the quarter ends at Treasury, the Christmas week and August quieter everywhere."""
    w = 1.0
    if desk == 0:
        w = 1.35 if last_rank < 3 else (1.08 if d.weekday() == 0 else 1.0)
    elif desk == 1:
        w = 1.45 if last_rank < 6 else (1.15 if 13 <= d.day <= 16 else 0.92)
    elif desk == 2:
        w = 1.06 if d.weekday() == 0 else 1.0
    elif desk == 3:
        w = 1.40 if 14 <= d.day <= 23 else 0.85
    elif desk == 4:
        w = 1.15 if last_rank < 2 else 1.0
    elif desk == 5:
        w = 1.30 if (d.month in (3, 6, 9, 12) and last_rank < 5) else 1.0
    if d.month == 12 and d.day >= 22:
        w *= 0.6
    if d.month == 8:
        w *= 0.9
    return w


def periods_of(W):
    yr, half = W["yr"], W["half"]
    return np.where(yr == 0, 0, np.where(yr == 2, 3, np.where(half, 1, 2)))


def _fits(held, ivs):
    """True when none of a maker-day's intervals [submit, release) meets an interval another maker's batch holds."""
    for s0, r0 in ivs:
        for s1, r1 in held:
            if s0 < r1 and s1 < r0:
                return False
    return True


def _ids(rng, n, lo, hi, taken):
    out = []
    while len(out) < n:
        v = int(rng.integers(lo, hi))
        if v not in taken:
            taken.add(v)
            out.append(v)
    return out


def _refs(rng, n):
    alpha = np.array(list("ABCDEFGHJKLMNPQRSTUVWXYZ23456789"))
    seen, out = set(), []
    while len(out) < n:
        draw = alpha[rng.integers(0, len(alpha), (n - len(out) + 64, 10))]
        for row in draw:
            s = "TP" + "".join(row)
            if s not in seen:
                seen.add(s)
                out.append(s)
                if len(out) == n:
                    break
    return out


def plan(W):
    """The hub's records around the world, as columns; no file is written here. Times are whole seconds from
    1 January 2024 00:00 on the hub's clock."""
    rng = np.random.default_rng(SEED)
    r_ap, r_date, r_slot, r_staff, r_time, r_tax, r_ref, r_book, r_dup, r_kind = (
        np.random.default_rng(s) for s in rng.integers(0, 2 ** 32, 10))
    N = len(W["n"])
    desk, H = W["desk"], W["H"]
    per = periods_of(W)
    # ---- maker-days: core's own day, at every desk
    uq, md_of = np.unique(W["day"], return_inverse=True)
    n_md = len(uq)
    first = np.zeros(n_md, int)
    first[md_of[::-1]] = np.arange(N)[::-1]
    md_desk, md_H, md_per = desk[first], H[first], per[first]
    md_off = np.asarray(W["off_s"])[first].astype(np.int64)
    for a in (desk, H, per, W["off_s"]):
        assert (np.asarray(a) == np.asarray(a)[first][md_of]).all(), "a maker-day mixes desks, watches or periods"
    # ---- the calendar: each maker-day on a business day of its period, busier days carrying more and the long watches
    bdays = [business_days(a, b) for a, b in PERIODS]
    rank = {}
    for days in bdays:
        for d in days:
            same = [x for x in days if (x.year, x.month) == (d.year, d.month)]
            rank[d] = len(same) - 1 - same.index(d)
    md_date = np.empty(n_md, object)
    for d_ in range(core.ND):
        for p in range(4):
            ms = np.where((md_desk == d_) & (md_per == p))[0]
            days = bdays[p]
            w = np.array([day_weight(d_, x, rank[x]) for x in days])
            q = w / w.sum() * len(ms)                     # each day's share of the period's watches
            cnt = np.floor(q).astype(int)
            rest = len(ms) - int(cnt.sum())
            cnt[np.argsort(-(q - cnt) - 1e-6 * r_date.random(len(days)), kind="stable")[:rest]] += 1
            slots = np.repeat(np.arange(len(days)), cnt)
            # the long watches lean to the busy days
            mkey = r_date.random(len(ms)) + 0.35 * (md_H[ms] == 10.0)
            skey = r_date.random(len(slots)) + 0.35 * (w[slots] - w.min()) / max(np.ptp(w), 1e-9)
            for m, j in zip(ms[np.argsort(mkey, kind="stable")], slots[np.argsort(skey, kind="stable")]):
                md_date[m] = days[j]
    # ---- crews: a rostered start per maker-day; a crew is a desk's makers on one date with one start
    md_slot = np.zeros(n_md, int)
    for d_ in range(core.ND):
        ms = np.where(md_desk == d_)[0]
        starts, pr = SLOTS[d_]
        md_slot[ms] = np.array(starts)[r_slot.choice(len(starts), size=len(ms), p=pr)]
    day0 = lambda d: (d - EPOCH.date()).days * 86400
    crews = {}
    for m in sorted(range(n_md), key=lambda m: (md_date[m], md_desk[m], md_slot[m], m)):
        crews.setdefault((md_date[m], int(md_desk[m]), int(md_slot[m])), []).append(m)
    # ---- approvers: the release system routes all of a maker-day's batches to one approver of the crew, who holds no
    # other maker's batch between its submit and its release; first fit over the crew's maker-days in order of their
    # first submit, a new approver when none is free. Each approver clocks on around the start: some a few
    # minutes early, most a few minutes after, a thinning tail later.
    sub_a = np.asarray(W["ho_s"] + W["L_s"] - W["off_s"]).astype(np.int64)      # submit, on the approver's clock
    rel_a = np.asarray(W["ha_s"]).astype(np.int64)                               # release, on the approver's clock
    assert (rel_a > sub_a).all(), "a release at or before its submit"
    b_of = [[] for _ in range(n_md)]
    for i in np.argsort(md_of, kind="stable"):
        b_of[md_of[i]].append(int(i))
    md_aw = np.full(n_md, -1, int)
    aw_date, aw_desk, aw_slot, aw_on = [], [], [], []
    for (date, dk, slot), ms in crews.items():
        start = day0(date) + slot * 60
        mine = []                                                   # (approver-watch, its held intervals)
        for m in sorted(ms, key=lambda m: (min(sub_a[i] for i in b_of[m]), m)):
            ivs = [(int(sub_a[i]), int(rel_a[i])) for i in b_of[m]]
            for aw, held in mine:
                on = aw_on[aw]
                if _fits(held, [(on + s0, on + r0) for s0, r0 in ivs]):
                    break
            else:
                aw = len(aw_on)
                aw_date.append(date)
                aw_desk.append(dk)
                aw_slot.append(slot)
                aw_on.append(start + int(round(-360 + r_ap.gamma(5.0, 110.0))))
                held = []
                mine.append((aw, held))
            on = aw_on[aw]
            held.extend((on + s0, on + r0) for s0, r0 in ivs)
            md_aw[m] = aw
    assert (md_aw >= 0).all()
    n_aw = len(aw_on)
    aw_date = np.array(aw_date, object)
    aw_desk, aw_slot, aw_on = np.array(aw_desk), np.array(aw_slot), np.array(aw_on, np.int64)
    aw_H = np.zeros(n_aw)
    np.maximum.at(aw_H, md_aw, md_H)
    # ---- every stamp, to the second
    md_on = aw_on[md_aw] - md_off                                  # a maker clocks on off_s before the approver
    opened = md_on[md_of] + np.asarray(W["ho_s"]).astype(np.int64)
    submitted = opened + np.asarray(W["L_s"]).astype(np.int64)
    ap_on = aw_on[md_aw[md_of]]
    released = ap_on + rel_a
    assert (released > submitted).all(), "a release at or before its submit"
    rb_back = np.minimum(core.NB - 1, (released - ap_on) // core.STINT)
    assert (rb_back == W["rb"]).all(), "the approver's clock at release does not return core's release stint"
    # clock-off: around the rostered end (a few leave a minute or two early, most a few minutes late, some much
    # later), and never before the person has finished: a while after the last submit or release
    end_draw = lambda size: np.round(-150 + r_time.gamma(2.0, 250.0, size)).astype(np.int64)
    done_draw = lambda size: np.round(25 + r_time.gamma(1.5, 90.0, size)).astype(np.int64)
    md_last = np.zeros(n_md, np.int64)
    np.maximum.at(md_last, md_of, submitted)
    md_off_at = np.maximum(md_on + (md_H * 3600).astype(np.int64) + end_draw(n_md), md_last + done_draw(n_md))
    aw_last = np.zeros(n_aw, np.int64)
    np.maximum.at(aw_last, md_aw[md_of], released)
    aw_off_at = np.maximum(aw_on + (aw_H * 3600).astype(np.int64) + end_draw(n_aw), aw_last + done_draw(n_aw))
    # ---- staff: a pool of makers and of approvers per desk (the late crews their own team), one watch a day each
    taken = set()
    mk_pool, ap_pool = {}, {}
    md_staff = np.zeros(n_md, int)
    aw_staff = np.zeros(n_aw, int)
    late_md, late_aw = md_slot >= 900, aw_slot >= 900
    for d_ in range(core.ND):
        for pool, owner, sel, dates_of in ((mk_pool, md_staff, md_desk == d_, md_date),
                                           (ap_pool, aw_staff, aw_desk == d_, aw_date)):
            late = late_md if owner is md_staff else late_aw
            people_d = []
            for team in (False, True):
                ids_of = np.where(sel & (late == team))[0]
                if not len(ids_of):
                    continue
                by_day = {}
                for x in ids_of:
                    by_day.setdefault(dates_of[x], []).append(x)
                size = int(np.ceil(max(len(v) for v in by_day.values()) / 0.93)) + 1
                people = _ids(r_staff, size, 10000, 69999, taken)
                people_d += people
                load = np.zeros(size)
                for day in sorted(by_day):
                    xs = by_day[day]
                    pick = np.argsort(load + r_staff.random(size) * 3.0)[:len(xs)]
                    for x, j in zip(xs, pick):
                        owner[x] = people[j]
                        load[j] += 1
            pool[d_] = people_d
    # ---- the Tax desk's code: each person's profile moved to TXS on a date in 2025
    tax_move = {}
    span = (TAX_SWITCH[1] - TAX_SWITCH[0]).days
    for sid in sorted(set(mk_pool[3]) | set(ap_pool[3])):
        tax_move[sid] = TAX_SWITCH[0] + dt.timedelta(days=int(r_tax.integers(0, span + 1)))

    def code_of(dk, sid, d):
        if dk != 3:
            return CODES[dk]
        return "TAX" if d < tax_move[sid] else NEW_TAX
    # ---- the ledger: batch ids in order of opening, within each year
    led = np.lexsort((md_staff[md_of], opened))
    year_of = np.array([(EPOCH + dt.timedelta(seconds=int(t))).year for t in opened[led]])
    bid = np.empty(N, object)
    seq = {}
    for i, y in zip(led, year_of):
        seq[y] = seq.get(y, 0) + 1
        bid[i] = "B%02d-%06d" % (y % 100, seq[y])
    # ---- payments stopped and reversed: one reference each, opaque
    nF, nP, nU = int(W["F"].sum()), int(W["P"].sum()), int(W["U"].sum())
    refs = _refs(r_ref, nF + nP + nU)
    rej_b = np.repeat(np.repeat(np.arange(N), core.NK), W["F"].reshape(-1))
    rej_k = np.repeat(np.tile(np.arange(core.NK), N), W["F"].reshape(-1))
    rv_b = np.concatenate([np.repeat(np.repeat(np.arange(N), core.NK), A.reshape(-1)) for A in (W["P"], W["U"])])
    rv_k = np.concatenate([np.repeat(np.tile(np.arange(core.NK), N), A.reshape(-1)) for A in (W["P"], W["U"])])
    rv_c = np.concatenate([np.ones(nP, bool), np.zeros(nU, bool)])
    rej_ref, rv_ref = refs[:nF], refs[nF:]
    # booked within 60 days of release, on a business day
    rel_date = [(EPOCH + dt.timedelta(seconds=int(t))).date() for t in released]
    # a recall asked for after the 60 days gets no reversal, so the recalls on file were asked inside them: the lag
    # is drawn inside the window (a draw past it is drawn again), never held at its last day
    lag = 1 + np.floor(r_book.gamma(1.4, 9.0, len(rv_b)))
    over = lag > 60
    while over.any():
        lag[over] = 1 + np.floor(r_book.gamma(1.4, 9.0, int(over.sum())))
        over = lag > 60
    lag = lag.astype(int)
    booked = []
    for b, g in zip(rv_b, lag):
        r0 = rel_date[b]
        d = next_business(r0 + dt.timedelta(days=int(g)))
        if (d - r0).days > 60:
            d = prev_business(r0 + dt.timedelta(days=60))
        booked.append(d)
    # a recall booked twice: the same reference on a second row, a few working days later and still inside 60 days
    dup = np.where(r_dup.random(len(rv_b)) < 0.006)[0]
    dup_date = []
    for j in dup:
        r0, d = rel_date[rv_b[j]], booked[j]
        for _ in range(int(r_dup.integers(0, 5))):
            d2 = next_business(d + dt.timedelta(days=1))
            if (d2 - r0).days > 60:
                break
            d = d2
        dup_date.append(d)
    lower = r_kind.random(len(rv_b) + len(dup)) < 0.23      # booked through the client portal's form
    return dict(N=N, md_of=md_of, md_desk=md_desk, md_H=md_H, md_date=md_date, md_slot=md_slot, md_staff=md_staff,
                md_on=md_on, md_off_at=md_off_at, md_aw=md_aw, aw_date=aw_date, aw_desk=aw_desk, aw_slot=aw_slot,
                aw_H=aw_H, aw_on=aw_on, aw_off_at=aw_off_at, aw_staff=aw_staff, mk_pool=mk_pool, ap_pool=ap_pool,
                tax_move=tax_move, code_of=code_of, opened=opened, submitted=submitted, released=released,
                ledger=led, bid=bid, rej_b=rej_b, rej_k=rej_k, rej_ref=rej_ref, rv_b=rv_b, rv_k=rv_k, rv_c=rv_c,
                rv_ref=rv_ref, booked=booked, dup=dup, dup_date=dup_date, lower=lower, rel_date=rel_date,
                crews=crews)


def stamp(t):
    return (EPOCH + dt.timedelta(seconds=int(t))).strftime("%Y-%m-%d %H:%M:%S")


def _write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def write_all(target, W=None):
    W = core.simulate() if W is None else W
    P = plan(W)
    md_of, md_staff, md_aw, aw_staff = P["md_of"], P["md_staff"], P["md_aw"], P["aw_staff"]
    code_of, md_date, md_desk = P["code_of"], P["md_date"], P["md_desk"]
    ap_of = lambda i: "S%05d" % aw_staff[md_aw[md_of[i]]]
    # the batch ledger: written by the keying system at submit, completed by the release system at release
    rows = []
    for i in P["ledger"]:
        m = md_of[i]
        rows.append([P["bid"][i], code_of(int(md_desk[m]), int(md_staff[m]), md_date[m]), "S%05d" % md_staff[m],
                     md_date[m].isoformat(), stamp(P["opened"][i]), stamp(P["submitted"][i]), int(W["n"][i]),
                     int(W["nc"][i]), ap_of(i), stamp(P["released"][i])])
    _write(os.path.join(target, FILES["batches"]), ["batch_id", "desk_code", "maker_id", "watch_date", "opened_at",
                                                    "submitted_at", "payments", "sent_to_second_check",
                                                    "released_by", "released_at"], rows)
    # the release bench's rejections, in order of release
    rb_, rk = P["rej_b"], P["rej_k"]
    o = np.lexsort((np.array(P["rej_ref"]), P["released"][rb_]))
    rows = [[P["rej_ref"][j], P["bid"][rb_[j]], KIND_CODE[rk[j]], ap_of(rb_[j]), stamp(P["released"][rb_[j]])]
            for j in o]
    _write(os.path.join(target, FILES["rejections"]), ["payment_ref", "batch_id", "kind", "approver_id",
                                                       "released_at"], rows)
    # investigations' reversals, in order of booking, a recall booked twice on two rows
    vb, vk, vc, lower = P["rv_b"], P["rv_k"], P["rv_c"], P["lower"]
    recs = [(P["booked"][j], P["rv_ref"][j], j, bool(lower[j])) for j in range(len(vb))]
    recs += [(P["dup_date"][t], P["rv_ref"][j], j, bool(lower[len(vb) + t])) for t, j in enumerate(P["dup"])]
    recs.sort(key=lambda r: (r[0], r[1], r[3]))
    rows = []
    for n_, (d, ref, j, lw) in enumerate(recs):
        k = KIND_CODE[vk[j]]
        rows.append(["RV%07d" % (n_ + 1001), ref, P["bid"][vb[j]], k.lower() if lw else k, "Y" if vc[j] else "N",
                     d.isoformat()])
    _write(os.path.join(target, FILES["reversals"]), ["case_id", "payment_ref", "batch_id", "kind", "second_check",
                                                      "booked_on"], rows)
    # time and attendance: makers' and approvers' watches
    recs = []
    for m in range(len(md_date)):
        recs.append((int(P["md_on"][m]), "S%05d" % md_staff[m], "maker",
                     code_of(int(md_desk[m]), int(md_staff[m]), md_date[m]), md_date[m], int(P["md_off_at"][m])))
    for c in range(len(P["aw_date"])):
        dk = int(P["aw_desk"][c])
        recs.append((int(P["aw_on"][c]), "S%05d" % aw_staff[c], "approver", code_of(dk, int(aw_staff[c]),
                                                                                    P["aw_date"][c]),
                     P["aw_date"][c], int(P["aw_off_at"][c])))
    recs.sort(key=lambda r: (r[4], r[0], r[1]))
    rows = [[sid, role, code, d.isoformat(), stamp(on), stamp(off)] for on, sid, role, code, d, off in recs]
    _write(os.path.join(target, FILES["watches"]), ["staff_id", "role", "desk_code", "watch_date", "clocked_on",
                                                    "clocked_off"], rows)
    # the desk codes in use
    rows = [["SUP", "Suppliers", "South", "2016-04-04", ""], ["PAY", "Payroll", "South", "2016-04-04", ""],
            ["XBR", "Cross-border", "South", "2018-09-03", ""],
            ["TAX", "Tax and statutory", "South", "2016-04-04", "2025-12-31"],
            ["TXS", "Tax and statutory", "South", "2025-04-01", ""], ["SDY", "Same-day", "South", "2019-01-07", ""],
            ["TRS", "Treasury", "South", "2016-04-04", ""]]
    _write(os.path.join(target, FILES["codes"]), ["desk_code", "desk", "hub", "in_use_from", "in_use_to"], rows)
    return P
