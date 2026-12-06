"""The South hub's systems around core.py's world. Every row is written from simulate()'s arrays (desk, day, run, H,
ho, L, n, nc, rb, yr, half, F, P, U) and none of them moves: the build only adds what the hub's systems add around
them, the calendar of business days, the crews and their clock-on times, the staff numbers, the batch ids, the
payment references and the dates investigations booked each reversal on.

  keying system       batch_ledger_2024_2026.csv     one row per work batch, stamped at open and at submit
  release bench       rejections_2024_2026.csv       one row per payment the bench stopped at release
  investigations      reversals_2024_2026.csv        one row per reversal booked (a recall booked twice is two rows)
  time and attendance watch_register_2024_2026.csv   one row per watch worked, makers and approvers
  reference data      desk_codes.csv                 the desk codes in use and the desk each one belongs to

How the rows come to exist. A maker clocks on a few minutes before the crew's rostered start; at five desks the
maker keys a morning run and an afternoon run, each one batch; Same-day keys single items and small files, each
batch opened and submitted within the hour. Every batch is released when it is submitted by the crew's approver, a
senior who clocks on a few minutes after the crew's start. Investigations books a reversal when a client or a
beneficiary asks for one, within 60 days of release. The Tax and statutory desk's code changed from TAX to TXS in
2025, person by person as profiles were moved, so both codes are in use that year.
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


def _pack_sameday(idx, ho, L, rng):
    """Same-day's batches of one watch length and one period laid into maker-days, no two of a maker-day overlapping:
    as many maker-days as the most batches open at one hour of the watch, each batch in turn to one of the maker-days
    free when it opens."""
    key = np.lexsort((rng.random(len(idx)), L[idx], ho[idx]))
    order = idx[key]
    ev = sorted([(float(ho[i]), 1) for i in order] + [(float(ho[i] + L[i]), -1) for i in order])
    cur = K = 0
    for _, d in ev:
        cur += d
        K = max(K, cur)
    free_at = np.zeros(K)
    assign = {}
    for i in order:
        ok = np.where(free_at <= ho[i] + 1e-9)[0]
        m = int(ok[rng.integers(len(ok))])
        assign[int(i)] = m
        free_at[m] = ho[i] + L[i]
    return assign, K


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
    """The hub's records around the world, as columns; no file is written here."""
    rng = np.random.default_rng(SEED)
    r_pack, r_date, r_slot, r_staff, r_time, r_tax, r_ref, r_book, r_dup, r_kind = (
        np.random.default_rng(s) for s in rng.integers(0, 2 ** 32, 10))
    N = len(W["n"])
    desk, H, ho, L = W["desk"], W["H"], W["ho"], W["L"]
    per = periods_of(W)
    # ---- maker-days: a held desk's two runs share core's day; Same-day's batches are laid into maker-days
    md_of = np.full(N, -1, int)
    held = np.array([core.REG[d] == "B" for d in desk])
    uq, inv = np.unique(W["day"][held], return_inverse=True)
    md_of[np.where(held)[0]] = inv
    n_md = len(uq)
    sd = np.where(~held)[0]
    for h in (8.0, 10.0):
        for p in range(4):
            idx = sd[(H[sd] == h) & (per[sd] == p)]
            if not len(idx):
                continue
            assign, k = _pack_sameday(idx, ho, L, r_pack)
            for i, m in assign.items():
                md_of[i] = n_md + m
            n_md += k
    assert (md_of >= 0).all()
    first = np.zeros(n_md, int)
    first[md_of[::-1]] = np.arange(N)[::-1]
    md_desk, md_H, md_per = desk[first], H[first], per[first]
    for a in (desk, H, per):
        assert (a == a[first][md_of]).all(), "a maker-day mixes desks, watch lengths or periods"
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
    # ---- crews: a rostered start per maker-day; one approver per desk, date and start, on the crew's longest watch
    md_slot = np.zeros(n_md, int)
    for d_ in range(core.ND):
        ms = np.where(md_desk == d_)[0]
        starts, pr = SLOTS[d_]
        md_slot[ms] = np.array(starts)[r_slot.choice(len(starts), size=len(ms), p=pr)]
    md_early = r_time.integers(0, 10, n_md)          # a maker clocks on up to nine minutes before the start
    md_over = r_time.integers(0, 21, n_md)           # and clocks off up to twenty minutes after the watch
    crew_key = {}
    md_crew = np.zeros(n_md, int)
    order = sorted(range(n_md), key=lambda m: (md_date[m], md_desk[m], md_slot[m], m))
    for m in order:
        k = (md_date[m], int(md_desk[m]), int(md_slot[m]))
        if k not in crew_key:
            crew_key[k] = len(crew_key)
        md_crew[m] = crew_key[k]
    n_cr = len(crew_key)
    cr_date = np.empty(n_cr, object)
    cr_desk, cr_slot, cr_H = np.zeros(n_cr, int), np.zeros(n_cr, int), np.zeros(n_cr)
    for (d, dk, s), c in crew_key.items():
        cr_date[c], cr_desk[c], cr_slot[c] = d, dk, s
    np.maximum.at(cr_H, md_crew, md_H)
    cr_late = r_time.integers(1, 6, n_cr)            # an approver clocks on one to five minutes after the start
    cr_over = r_time.integers(0, 21, n_cr)
    # ---- staff: a pool of makers and of approvers per desk, each person on one watch a day at most
    taken = set()
    mk_pool, ap_pool = {}, {}
    md_staff = np.zeros(n_md, int)
    cr_staff = np.zeros(n_cr, int)
    for d_ in range(core.ND):
        for pool, owner, ids_of, dates_of in ((mk_pool, md_staff, np.where(md_desk == d_)[0], md_date),
                                              (ap_pool, cr_staff, np.where(cr_desk == d_)[0], cr_date)):
            by_day = {}
            for x in ids_of:
                by_day.setdefault(dates_of[x], []).append(x)
            size = int(np.ceil(max(len(v) for v in by_day.values()) / 0.93)) + 1
            people = _ids(r_staff, size, 10000, 69999, taken)
            pool[d_] = people
            load = np.zeros(size)
            for day in sorted(by_day):
                xs = by_day[day]
                pick = np.argsort(load + r_staff.random(size) * 3.0)[:len(xs)]
                for x, j in zip(xs, pick):
                    owner[x] = people[j]
                    load[j] += 1
    # ---- the Tax desk's code: each person's profile moved to TXS on a date in 2025
    tax_move = {}
    span = (TAX_SWITCH[1] - TAX_SWITCH[0]).days
    for sid in sorted(set(mk_pool[3]) | set(ap_pool[3])):
        tax_move[sid] = TAX_SWITCH[0] + dt.timedelta(days=int(r_tax.integers(0, span + 1)))

    def code_of(dk, sid, d):
        if dk != 3:
            return CODES[dk]
        return "TAX" if d < tax_move[sid] else NEW_TAX
    # ---- times, in minutes from 1 January 2024 00:00 on the hub's clock
    day0 = lambda d: (d - EPOCH.date()).days * 1440
    md_on = np.array([day0(md_date[m]) for m in range(n_md)]) + md_slot - md_early
    cr_on = np.array([day0(cr_date[c]) for c in range(n_cr)]) + cr_slot + cr_late
    opened = md_on[md_of] + np.round(ho * 60).astype(int)
    submitted = opened + np.round(L * 60).astype(int)
    ap_on = cr_on[md_crew[md_of]]
    # the stint of the approver's watch at release, from these clocks, is core's release stint on every batch
    rb_back = np.minimum(core.NB - 1, (submitted - ap_on) // 120)
    assert (rb_back == W["rb"]).all(), "the approver's clock does not return core's release stint"
    assert ((submitted - ap_on) % 120 != 0).all(), "a release on a stint edge of the approver's watch"
    # ---- the ledger: batch ids in order of opening, within each year
    led = np.lexsort((md_staff[md_of], opened))
    year_of = np.array([(EPOCH + dt.timedelta(minutes=int(t))).year for t in opened[led]])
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
    rel_date = [(EPOCH + dt.timedelta(minutes=int(t))).date() for t in submitted]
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
                md_on=md_on, md_over=md_over, md_crew=md_crew, cr_date=cr_date, cr_desk=cr_desk, cr_slot=cr_slot,
                cr_H=cr_H, cr_on=cr_on, cr_over=cr_over, cr_staff=cr_staff, mk_pool=mk_pool, ap_pool=ap_pool,
                tax_move=tax_move, code_of=code_of, opened=opened, submitted=submitted, ledger=led, bid=bid,
                rej_b=rej_b, rej_k=rej_k, rej_ref=rej_ref, rv_b=rv_b, rv_k=rv_k, rv_c=rv_c, rv_ref=rv_ref,
                booked=booked, dup=dup, dup_date=dup_date, lower=lower, rel_date=rel_date)


def stamp(t):
    return (EPOCH + dt.timedelta(minutes=int(t))).strftime("%Y-%m-%d %H:%M")


def _write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(header)
        w.writerows(rows)


def write_all(target, W=None):
    W = core.simulate() if W is None else W
    P = plan(W)
    md_of, md_staff, md_crew, cr_staff = P["md_of"], P["md_staff"], P["md_crew"], P["cr_staff"]
    code_of, md_date, md_desk = P["code_of"], P["md_date"], P["md_desk"]
    # the batch ledger
    rows = []
    for i in P["ledger"]:
        m = md_of[i]
        rows.append([P["bid"][i], code_of(int(md_desk[m]), int(md_staff[m]), md_date[m]), "S%05d" % md_staff[m],
                     md_date[m].isoformat(), stamp(P["opened"][i]), stamp(P["submitted"][i]), int(W["n"][i]),
                     int(W["nc"][i]), "S%05d" % cr_staff[md_crew[m]]])
    _write(os.path.join(target, FILES["batches"]), ["batch_id", "desk_code", "maker_id", "watch_date", "opened_at",
                                                    "submitted_at", "payments", "sent_to_second_check",
                                                    "released_by"], rows)
    # the release bench's rejections, in order of release
    rb_, rk = P["rej_b"], P["rej_k"]
    o = np.lexsort((np.array(P["rej_ref"]), P["submitted"][rb_]))
    rows = [[P["rej_ref"][j], P["bid"][rb_[j]], KIND_CODE[rk[j]], "S%05d" % cr_staff[md_crew[md_of[rb_[j]]]],
             stamp(P["submitted"][rb_[j]])] for j in o]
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
        on = int(P["md_on"][m])
        recs.append((on, "S%05d" % md_staff[m], "maker", code_of(int(md_desk[m]), int(md_staff[m]), md_date[m]),
                     md_date[m], on + int(P["md_H"][m] * 60) + int(P["md_over"][m])))
    for c in range(len(P["cr_date"])):
        on = int(P["cr_on"][c])
        dk = int(P["cr_desk"][c])
        recs.append((on, "S%05d" % cr_staff[c], "approver", code_of(dk, int(cr_staff[c]), P["cr_date"][c]),
                     P["cr_date"][c], on + int(P["cr_H"][c] * 60) + int(P["cr_over"][c])))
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
