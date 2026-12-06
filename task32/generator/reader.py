"""Read target/ back into core.py's arrays, the way an analyst conforms the hub's files: desk codes through the
lookup (both Tax codes to one desk), a recall booked twice counted once by its payment reference, kind codes in
either case, times past midnight kept on their own date, every time in whole seconds from the person's own clock-on
(the batch's opening and submit from its maker's, its release from its approver's), and the watch length from
clock-on to clock-off. core.on_clock turns the seconds into hours and stints, as it does on the world.

    read_all(target) -> W, with the arrays core.main() reads, in the batch ledger's row order
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import core  # noqa: E402
import pack  # noqa: E402

FN = pack.FILES
FMT = "%Y-%m-%d %H:%M:%S"


def seconds(s):
    t = pd.to_datetime(s, format=FMT)
    return ((t - pd.Timestamp(pack.EPOCH)) // pd.Timedelta(seconds=1)).to_numpy().astype(np.int64)


def frames(target):
    rd = lambda k: pd.read_csv(os.path.join(target, FN[k]), dtype=str, keep_default_na=False)
    return rd("batches"), rd("rejections"), rd("reversals"), rd("watches"), rd("codes")


def read_all(target, keep=None):
    B, R, V, WR, CD = frames(target)
    desk_of_code = {r.desk_code: core.DESKS.index(r.desk) for r in CD.itertuples()}
    N = len(B)
    desk = B["desk_code"].map(desk_of_code).to_numpy().astype(int)
    opened, submitted, released = (seconds(B[c]) for c in ("opened_at", "submitted_at", "released_at"))
    # each person's watch on the date: the maker's own clock-on, and the approver's
    WR = WR.assign(on=seconds(WR["clocked_on"]), off=seconds(WR["clocked_off"]))
    key = lambda sid, d: sid + "|" + d
    on_of = dict(zip(key(WR["staff_id"], WR["watch_date"]), WR["on"]))
    len_of = dict(zip(key(WR["staff_id"], WR["watch_date"]), WR["off"] - WR["on"]))
    mk = key(B["maker_id"], B["watch_date"])
    ap = key(B["released_by"], B["watch_date"])
    m_on = mk.map(on_of).to_numpy().astype(np.int64)
    a_on = ap.map(on_of).to_numpy().astype(np.int64)
    H = np.where(mk.map(len_of).to_numpy() < 9 * 3600, 8.0, 10.0)
    n = B["payments"].to_numpy().astype(int)
    nc = B["sent_to_second_check"].to_numpy().astype(int)
    row = pd.Series(np.arange(N), index=B["batch_id"])
    kind = {c: k for k, c in enumerate(pack.KIND_CODE)}

    def counts(df):
        out = np.zeros((N, core.NK), int)
        if len(df):
            b = df["batch_id"].map(row).to_numpy()
            k = df["kind"].str.upper().map(kind).to_numpy()
            np.add.at(out, (b, k), 1)
        return out
    F = counts(R)
    V = V.sort_values(["booked_on", "case_id"], kind="stable").drop_duplicates("payment_ref", keep="first")
    P = counts(V[V["second_check"] == "Y"])
    U = counts(V[V["second_check"] == "N"])
    wd = pd.to_datetime(B["watch_date"], format="%Y-%m-%d")
    yr = (wd.dt.year - 2024).to_numpy().astype(int)
    half = (wd < pd.Timestamp("2025-07-01")).to_numpy()
    day = pd.factorize(mk)[0]
    run = np.full(N, 2)
    hold = np.array([core.REG[d] == "B" for d in desk])
    later = pd.Series(opened).groupby(day).transform("max").to_numpy()
    run[hold] = (opened[hold] == later[hold]).astype(int)
    W = dict(desk=desk, H=H, ho_s=opened - m_on, L_s=submitted - opened, ha_s=released - a_on, off_s=a_on - m_on,
             n=n, nc=nc, nu=n - nc, F=F, P=P, U=U, half=half, yr=yr, day=day, run=run)
    core.on_clock(W)
    if keep is not None:
        keep.update(B=B, R=R, V=V, WR=WR, CD=CD, opened=opened, submitted=submitted, released=released,
                    m_on=m_on, a_on=a_on)
    return W
