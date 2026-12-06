"""Read target/ back into the arrays core.py's estimators run on, the way an analyst conforms the files:

  consignments   the booking in force for each delivered consignment (cancelled and refused out), its carrier,
                 branch (old codes through the branch register), slot end and carriage
  stamps         the arrival confirmation from the handheld feed, one copy per event id, a UTC platform's times
                 brought to Madrid time by the register's platform clock, as minutes after the slot end; the desk's
                 check-in from the goods-in log, the same way
  drivers        the platform's driver code with its padding restored, the handheld generation from the device on the
                 confirmation (device codes in upper case); clerks on duty from the roster for the branch and day
  stock panel    counts, booked receipts and claims by branch, category and count cycle; each branch on its current
                 code, the counting branches' door shortage as units advised less units booked in

read(target) returns the arrays in the files' own identities: branches direct first, then cross-dock, each by code;
consignments by consignment id; drivers by carrier and code; categories and carriers in the contract's order.
to_core(R, maps) permutes them into core.world()'s order with the generator's maps (results.py and checks.py only).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

FN = {"consignments": "consignments_2026.csv", "events": "handheld_events_2026.csv", "goodsin": "goods_in_log_2026.csv",
      "roster": "desk_roster_2026.csv", "register": "handheld_register.csv", "counts": "stock_counts_2026.csv",
      "receipts": "receipts_booked_2026.csv", "claims": "claims_2026.csv", "branches": "branches.csv"}
CARRIERS = ["TAN", "CLV", "RCZ", "MSC", "BTT", "GDP"]            # the contract's parties, in its order
REGION_OF = {"Norte": 0, "Levante": 1, "Ebro": 2, "Centro": 3, "Sur": 4, "Noroeste": 5}   # the contract's main regions
CATS = ["FIT", "CAL", "SAN", "CLI", "CAB", "HER", "ILU", "GRI"]
NDRV, NWIN = 50, 26
T0 = np.datetime64("2026-01-01T00:00:00")


def _sec(col):
    """'YYYY-MM-DD HH:MM:SS' to whole seconds after 2026-01-01 00:00."""
    t = pd.to_datetime(col, format="%Y-%m-%d %H:%M:%S").to_numpy().astype("datetime64[s]")
    return (t - T0).astype(np.int64)


def utc_to_madrid(u):
    """Seconds after 2026-01-01 00:00 UTC to Madrid wall-clock seconds (summer time from 01:00 UTC on 29 March to
    01:00 UTC on 25 October 2026)."""
    a = (np.datetime64("2026-03-29T01:00:00") - T0).astype(np.int64)
    b = (np.datetime64("2026-10-25T01:00:00") - T0).astype(np.int64)
    return u + np.where((u >= a) & (u < b), 7200, 3600)


def _drv_norm(s):
    parts = s.str.split("-", n=1, expand=True)
    return parts[0] + "-" + parts[1].str.zfill(4)


def read(target):
    p = lambda k: os.path.join(target, FN[k])
    R = {}
    # ---- the branch register: current codes, old codes, lane type, region
    b = pd.read_csv(p("branches"), dtype=str, keep_default_na=False)
    lane = (b["lane_type"] == "cross-dock").astype(np.int64).to_numpy()
    code = b["branch_code"].astype(np.int64).to_numpy()
    order = np.lexsort((code, lane))
    code, lane = code[order], lane[order]
    region = b["region"].map(REGION_OF).to_numpy()[order].astype(np.int64)
    J = len(code)
    idx = {int(c): j for j, c in enumerate(code)}
    for prev, cur in zip(b["previous_code"], b["branch_code"]):
        if prev:
            assert int(prev) not in idx
            idx[int(prev)] = idx[int(cur)]
    bmap = lambda s: np.array([idx[int(x)] for x in s], np.int64)
    R.update(J=J, bcode=code, bt=lane, region=region, ex=(lane == 1))
    # ---- the transport system: the booking in force of each delivered consignment
    c = pd.read_csv(p("consignments"), dtype=str)
    d = c[(c["consignment_status"] == "delivered") & (c["booking_status"] == "confirmed")]
    assert d["consignment_id"].is_unique
    d = d.sort_values("consignment_id", kind="stable")
    cid = d["consignment_id"].to_numpy()
    n = len(cid)
    car = d["carrier_code"].map({k: i for i, k in enumerate(CARRIERS)}).to_numpy().astype(np.int64)
    brn = bmap(d["branch_code"])
    end = _sec(d["slot_end"])
    charge = d["carriage_eur"].astype(float).to_numpy()
    # the working days: the roster's dates
    ro = pd.read_csv(p("roster"), dtype=str)
    days = np.array(sorted(ro["work_date"].unique()))
    dsec = ((days.astype("datetime64[D]").astype("datetime64[s]") - T0).astype(np.int64))
    day = np.searchsorted(dsec, (end // 86400) * 86400)
    assert (dsec[day] == (end // 86400) * 86400).all()
    pos = pd.Series(np.arange(n), index=cid)
    # ---- the handheld feed: one copy per event id, Madrid time, the arrival confirmation per consignment
    reg = pd.read_csv(p("register"), dtype=str, keep_default_na=False)
    reg["device_code"] = reg["device_code"].str.upper()
    clock = dict(zip(reg["device_code"], reg["platform_clock"]))
    model = dict(zip(reg["device_code"], reg["model"]))
    ev = pd.read_csv(p("events"), dtype=str)
    nraw = len(ev)
    ev = ev.drop_duplicates("event_id")
    ev = ev[ev["event_type"] == "ARR_CONF"]
    assert ev["consignment_id"].is_unique and len(ev) == n
    dev = ev["device_code"].str.upper()
    t = _sec(ev["event_time"])
    utc = (dev.map(clock) == "UTC").to_numpy()
    t = np.where(utc, utc_to_madrid(t), t)
    i = pos[ev["consignment_id"]].to_numpy()
    tP = np.empty(n, np.int64); tP[i] = t
    new = np.empty(n, np.int64); new[i] = (dev.map(model) == "MT-7").to_numpy().astype(np.int64)
    dcode = np.empty(n, object); dcode[i] = _drv_norm(ev["driver_code"]).to_numpy()
    # drivers: the register's, by carrier, then by code
    names = sorted(set(_drv_norm(reg["driver_code"])), key=lambda s: (CARRIERS.index(s[:3]), s))
    assert len(names) == len(CARRIERS) * NDRV
    dix = {s: k for k, s in enumerate(names)}
    drv = np.array([dix[s] for s in dcode], np.int64)
    assert (drv // NDRV == car).all()
    # ---- the goods-in log
    g = pd.read_csv(p("goodsin"), dtype=str)
    assert g["consignment_id"].is_unique and len(g) == n
    tR = np.empty(n, np.int64); tR[pos[g["consignment_id"]].to_numpy()] = _sec(g["checked_in_at"])
    gb = np.empty(n, np.int64); gb[pos[g["consignment_id"]].to_numpy()] = bmap(g["branch_code"])
    assert (gb == brn).all()
    # ---- clerks on duty, by branch and day
    rj = bmap(ro["branch_code"])
    rd = np.searchsorted(days, ro["work_date"].to_numpy())
    clerks_bd = np.zeros((J, len(days)), np.int64)
    clerks_bd[rj, rd] = ro["clerks_on_goods_in"].astype(np.int64).to_numpy()
    clerks = clerks_bd[brn, day]
    st = lane[brn]
    R.update(n=n, cid=cid, car=car, brn=brn, drv=drv, day=day, clerks=clerks, new=new, st=st, charge=charge,
             oP=(tP - end) / 60.0, oR=(tR - end) / 60.0, drivers=names, days=days, events_raw=nraw,
             slot_end=end)
    # ---- the stock system and the claims register
    cix = {k: i for i, k in enumerate(CATS)}
    s = pd.read_csv(p("counts"), dtype=str)
    sj, sc, sk = bmap(s["branch_code"]), s["category_code"].map(cix).to_numpy(), s["count_cycle"].astype(int).to_numpy() - 1
    S = np.full((J, len(CATS), NWIN), np.nan); K = S.copy(); Y = S.copy(); Bk = S.copy()
    S[sj, sc, sk] = s["units_sold_in_cycle"].astype(float).to_numpy()
    K[sj, sc, sk] = s["counted_stock_units"].astype(float).to_numpy()
    Y[sj, sc, sk] = s["count_loss_units"].astype(float).to_numpy()
    Bk[sj, sc, sk] = s["book_stock_units"].astype(float).to_numpy()
    assert not np.isnan(S).any()
    r = pd.read_csv(p("receipts"), dtype=str)
    rc = r["carrier_code"].map({k: i for i, k in enumerate(CARRIERS)}).to_numpy()
    rj, rcat, rk = bmap(r["branch_code"]), r["category_code"].map(cix).to_numpy(), r["count_cycle"].astype(int).to_numpy() - 1
    Uc = np.zeros((len(CARRIERS), J, len(CATS), NWIN))
    door = np.zeros((len(CARRIERS), J, len(CATS), NWIN), np.int64)
    adv = r["units_advised"].astype(np.int64).to_numpy()
    Uc[rc, rj, rcat, rk] = adv
    door[rc, rj, rcat, rk] = adv - r["units_booked_in"].astype(np.int64).to_numpy()
    cl = pd.read_csv(p("claims"), dtype=str)
    claims = np.zeros_like(door)
    np.add.at(claims, (cl["carrier_code"].map({k: i for i, k in enumerate(CARRIERS)}).to_numpy(),
                       bmap(cl["branch_code"]), cl["category_code"].map(cix).to_numpy(),
                       cl["count_cycle"].astype(int).to_numpy() - 1), cl["units_claimed"].astype(np.int64).to_numpy())
    # the second carrier: the one other than the region's own carrier with receipts at the branch
    has = Uc.sum((2, 3)) > 0
    second = np.full(J, -1, np.int64)
    for j in range(J):
        oth = [k for k in np.where(has[:, j])[0] if k != region[j]]
        assert len(oth) <= 1
        if oth:
            second[j] = oth[0]
    R.update(S=S, K=K, Y=Y, book=Bk, Uc=Uc, door=door, claims=claims, second=second)
    return R


FIELDS = ["n", "car", "brn", "drv", "day", "clerks", "new", "st", "oP", "oR", "charge", "bt", "region", "second",
          "S", "K", "Uc", "Y", "door", "claims", "ex"]
TRUTH = ["L", "A", "B", "prompt", "short", "two", "sw"]


def to_core(R, bcode, cid, w=None):
    """R permuted into core.world()'s order: branch j is the branch with code bcode[j], consignment i the one with id
    cid[i]. Drivers and categories are already in core's order. With w, the world's truth fields are added (for the
    printed truth only; no estimator reads them)."""
    jx = {int(c): j for j, c in enumerate(R["bcode"])}
    bp = np.array([jx[int(c)] for c in bcode])                   # core j -> R's branch index
    inv = np.empty_like(bp); inv[bp] = np.arange(len(bp))        # R's branch index -> core j
    ix = pd.Series(np.arange(R["n"]), index=R["cid"])
    cp = ix[cid].to_numpy()                                      # core i -> R's row
    out = {"n": R["n"]}
    for k in ("car", "drv", "day", "clerks", "new", "st", "oP", "oR", "charge"):
        out[k] = R[k][cp]
    out["brn"] = inv[R["brn"][cp]]
    for k in ("bt", "region", "ex"):
        out[k] = R[k][bp]
    sec = R["second"][bp]
    out["second"] = sec
    for k in ("S", "K", "Y"):
        out[k] = R[k][bp]
    for k in ("Uc", "door", "claims"):
        out[k] = R[k][:, bp]
    if w is not None:
        for k in TRUTH:
            out[k] = w[k]
    return out
