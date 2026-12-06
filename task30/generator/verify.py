"""An independent rebuild of the golden from the shipped files alone: it reads target/ with its own code (not
reader.py, not core.py), fits the two estimators the answer blocks name, carries them to the 2026 schedule and checks
every graded figure in figures.json and the call. Exit 0 when every figure reproduces.

    python3 task30/generator/verify.py
"""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
GROUPS = ["door gear", "controller", "drive and mechanical"]


def rd(name):
    return pd.read_csv(os.path.join(T, name), dtype=str, keep_default_na=False)


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    reg = rd("depot_register.csv")
    depots = list(reg["depot"])
    dcode = {**dict(zip(reg["depot_code"], range(6))), **dict(zip(reg["depot_code_before_2024"], range(6)))}
    kinds = list(rd("job_kinds.csv")["job_kind"])
    # engineer-days: one line per job, engineer and date; paid hours the sum of the lines, in hundredths
    ts = rd("timesheet_job_lines_2023_2025.csv")
    ts["lid"] = ts["line_id"].astype(int)
    ts = ts.sort_values("lid").drop_duplicates(["job_no", "engineer_id", "work_date"])
    ts["h"] = (ts["hours"].astype(float) * 100).round().astype(int)
    jr = rd("job_register_2023_2025.csv")
    ts = ts.merge(jr[["job_no", "site_id", "job_kind"]], on="job_no")
    ts["d"] = ts["depot_code"].map(dcode)
    day = ts.groupby(["engineer_id", "work_date"]).agg(d=("d", "first"), h=("h", "sum"), sites=("site_id", "nunique"))
    cnt = ts.pivot_table(index=["engineer_id", "work_date"], columns="job_kind", values="job_no", aggfunc="count",
                         fill_value=0)[kinds]
    vh = rd("vehicle_daily_summary_2023_2025.csv").set_index(["engineer_id", "drive_date"])["drive_minutes"]
    day = day.join(cnt)
    day["drive"] = vh.reindex(day.index).astype(int).values / 60.0
    day["y"] = day["h"] / 100.0
    # the hours fit: each depot alone, paid hours less drive on jobs by kind and site visits, no intercept
    beta, visit = np.zeros((6, 6)), np.zeros(6)
    for d in range(6):
        s = day[day["d"] == d]
        X = np.column_stack([s[kinds].values.astype(float), s["sites"].values.astype(float)])
        b = np.linalg.lstsq(X, s["y"].values - s["drive"].values, rcond=None)[0]
        beta[d], visit[d] = b[:6], b[6] + s["drive"].sum() / s["sites"].sum()
    # the call-outs' three records of cause on the gateway lifts
    LON = ZoneInfo("Europe/London")
    co = jr[jr["job_kind"] == kinds[0]].copy()
    eng_depot = day.reset_index().groupby("engineer_id")["d"].agg(lambda s: s.iloc[0])
    co["d"] = co["engineer_id"].map(eng_depot)
    cc = rd("close_codes.csv")
    co["t"] = co["close_code"].map({c: GROUPS.index(g) if g in GROUPS else 3 for c, g in zip(cc["close_code"],
                                                                                         cc["cause_group"])})
    st = rd("stores_transactions_2023_2025.csv")
    cat = rd("parts_catalogue.csv")
    pg = {c: GROUPS.index(g) if g in GROUPS else 3 for c, g in zip(cat["part_no"], cat["cause_group"])}
    onjob = st[st["to_location"].isin(set(co["job_no"]))]
    p = onjob.assign(g=onjob["part_no"].map(pg)).groupby("to_location")["g"].min()
    co["p"] = co["job_no"].map(p).fillna(3).astype(int).clip(upper=3)
    lr = rd("lift_register.csv")
    conn = dict(zip(lr["lift_id"], lr["gateway_connected_on"]))
    co = co[[bool(conn.get(l)) and conn[l] <= d for l, d in zip(co["lift_id"], co["job_date"])]].copy()
    ec = rd("gateway_event_codes.csv")
    ag = {c: GROUPS.index(g) for c, g in zip(ec["event_code"], ec["cause_group"]) if g in GROUPS}
    ev = rd("gateway_events_2023_2025.csv")
    ev = ev[ev["event_code"].isin(ag)]
    ev = ev.assign(ts=(pd.to_datetime(ev["event_time_utc"]) - pd.Timestamp("1970-01-01")).dt.total_seconds()
                   .astype(np.int64), a=ev["event_code"].map(ag)).sort_values(["lift_id", "ts"])
    byl = {l: (g["ts"].values, g["a"].values) for l, g in ev.groupby("lift_id")}
    a = []
    for l, r in zip(co["lift_id"], co["callout_reported_local"]):
        t = dt.datetime.strptime(r, "%Y-%m-%d %H:%M:%S").replace(tzinfo=LON).timestamp()
        x = byl.get(l)
        i = -1 if x is None else np.searchsorted(x[0], t, side="right") - 1
        a.append(int(x[1][i]) if i >= 0 and t - x[0][i] <= 8 * 3600 else 3)
    co["a"] = a
    N = np.zeros((6, 4, 4, 4))
    np.add.at(N, (co["d"].values.astype(int), co["t"].values.astype(int), co["p"].values, co["a"].values), 1.0)
    share = em(N)
    # the 2026 schedule, the roster and the desk
    ws = load_workbook(os.path.join(T, "visit_schedule_2026.xlsx"), data_only=True).active
    rows = {r[0]: r for r in ws.iter_rows(values_only=True) if r[0] in depots}
    sj = np.array([[float(x) for x in rows[m][1:6]] for m in depots])
    sv = np.array([float(rows[m][6]) for m in depots])
    sc = np.array([float(rows[m][7]) for m in depots])
    sg = np.array([float(rows[m][8]) for m in depots])
    wb = load_workbook(os.path.join(T, "roster_budget_2026.xlsx"), data_only=True).active
    rost = {r[0]: r[2] for r in wb.iter_rows(values_only=True) if r[0] in depots}
    line = np.array([float(rost[m]) * 1760 for m in depots])
    cleared = 0.85 * sg * share
    planned = sv * visit + (sj * beta[:, 1:]).sum(1)
    hours = planned + (sc - cleared) * (visit + beta[:, 0])
    freed = float((cleared * (visit + beta[:, 0])).sum())
    bad = []
    for d, m in enumerate(depots):
        if abs(hours[d] - F["hours"][m]) > 0.5:
            bad.append("%s hours %.2f against %s" % (m, hours[d], F["hours"][m]))
        if abs(cleared[d] - F["desk_clears"][m]) > 0.5:
            bad.append("%s desk clears %.2f against %s" % (m, cleared[d], F["desk_clears"][m]))
        if abs(planned[d] - F["planned"][m]) > 0.5:
            bad.append("%s planned %.2f against %s" % (m, planned[d], F["planned"][m]))
    if abs(freed - F["freed"]) > 0.5:
        bad.append("freed %.2f against %s" % (freed, F["freed"]))
    call = [m for d, m in enumerate(depots) if hours[d] > line[d]]
    if call != F["call"]:
        bad.append("call %s against %s" % (call, F["call"]))
    print("hours", np.round(hours, 1), "freed", round(freed, 1), "call", call)
    print("controller share", np.round(share, 3), "time per site visit", np.round(visit, 3))
    for b in bad:
        print("FAIL ", b)
    print("%s  task30 verify: %d of %d figures reproduce" % ("PASS" if not bad else "FAIL", 19 - len(bad), 19))
    return 1 if bad else 0


def em(N, alpha=0.01, iters=1500):
    """Four latent classes: shares and a close-code table by depot, parts and event tables shared; the controller
    class is the one whose parts issue is most often a controller board. Starting values: each record leaning to its
    own cause."""
    G = N.shape[0]
    nrm = lambda x: x / x.sum(-1, keepdims=True)
    lean = lambda s: nrm(np.full((4, 4), (1 - s) / 3) + np.eye(4) * (s - (1 - s) / 3))
    pi = np.full((G, 4), 0.25)
    th = np.tile(lean(0.6), (G, 1, 1))
    ph, al = lean(0.5), lean(0.5)
    ph[3], al[3] = [0.05, 0.05, 0.05, 0.85], [0.1, 0.1, 0.05, 0.75]
    for _ in range(iters):
        q = pi[:, :, None, None, None] * th[:, :, :, None, None] * ph[None, :, None, :, None] * al[None, :, None, None, :]
        q = q / q.sum(1, keepdims=True) * N[:, None]
        pi = nrm(q.sum((2, 3, 4)) + alpha)
        th = nrm(q.sum((3, 4)) + alpha)
        ph = nrm(q.sum((0, 2, 4)) + alpha)
        al = nrm(q.sum((0, 2, 3)) + alpha)
    c = int(np.argmax(ph[:, 1]))
    return pi[:, c]


if __name__ == "__main__":
    sys.exit(main())
