"""The independent verifier (dataset-generation section 11): every graded figure, the call, and the readings the
Step-by-Step states, re-derived from target/ alone with its own parsing and its own fits (pandas and numpy; nothing
imported from core.py, reader.py or the generator), then compared with figures.json, the golden CSV and workbook and
submission.md. Exits 1 on any disagreement.

    python3 task3/generator/verify.py
"""
import csv
import json
import os
import re
import subprocess
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
GD = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
KNOTS = np.array([2.0, 4.0, 7.0, 11.0, 16.0, 24.0])
BAND_APC = ["AM", "MID", "PM", "EVE"]
BAND_LOG = ["AM peak", "Midday", "PM peak", "Evening"]
BAD = []


def say(cond, what):
    print("%s  %s" % ("PASS" if cond else "FAIL", what))
    if not cond:
        BAD.append(what)


# ------------------------------------------------------------------------------------------------ the registers
rr = pd.read_csv(os.path.join(T, "route_register.csv"), dtype=str, keep_default_na=False)
rr = rr[rr["corridor"] != ""]
CORR = sorted(rr["corridor"].unique())
num = {}
for _, x in rr.iterrows():
    num[int(x["route"])] = int(x["route"])
    if x["previous_route"]:
        num[int(x["previous_route"])] = int(x["route"])
corr_of = {int(x["route"]): CORR.index(x["corridor"]) for _, x in rr.iterrows()}
NC, NB = len(CORR), 4
fleet = pd.read_csv(os.path.join(T, "fleet_sensor_register.csv"))
doors = fleet.groupby("apc_sensor_type")["doors"].first().to_dict()


def policy_share():
    t = subprocess.run(["pdftotext", os.path.join(T, "revenue_protection_policy.pdf"), "-"], capture_output=True,
                       text=True).stdout
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"when (\d+) per cent of the fare revenue", t)
    return int(m.group(1)) / 100.0


def workbook_table(name, sheet, cols):
    ws = openpyxl.load_workbook(os.path.join(T, name), data_only=True)[sheet]
    out = {}
    for row in ws.iter_rows(values_only=True):
        if row and row[0] in CORR:
            out[row[0]] = [row[c] for c in cols]
    return out


def plan_factors():
    """The 2027 factor by corridor from the 2026 weekday timetable and the plan's timetable changes, on the rule its
    Planning basis sheet states: weekday service hours are the running time of every weekday trip; a trip added or
    withdrawn carries its band's running time on its route and direction; minutes on every trip apply to every trip;
    a change holds from the first of its month to the end of 2027; the average over the twelve months."""
    wb = openpyxl.load_workbook(os.path.join(T, "service_plan_2027.xlsx"), data_only=True)
    basis_ = " ".join(str(v) for r_ in wb["Planning basis"].iter_rows(values_only=True) for v in r_ if v is not None)
    trend = float(re.search(r"\(1 \+ ([\d.]+) per cent underlying growth\)", basis_).group(1)) / 100
    elast = float(re.search(r"\(1 \+ ([\d.]+) x the corridor's change", basis_).group(1))
    tt = pd.read_csv(os.path.join(T, "weekday_timetable_2026.csv"), dtype=str)
    hm = lambda x: int(x[:-3]) * 60 + int(x[-2:])
    tt["run"] = tt["arrives"].map(hm) - tt["departs"].map(hm)
    tt["route"] = tt["route"].astype(int)
    hours = tt.groupby("route")["run"].sum() / 60.0
    trips = tt.groupby("route").size()
    assert (tt.groupby(["route", "direction", "time_band"])["run"].nunique() == 1).all()
    band_run = tt.groupby(["route", "time_band", "direction"])["run"].first().groupby(level=[0, 1]).sum()
    months_ = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]
    chg = {r_: 0.0 for r_ in hours.index}
    rows_, on_ = [], False
    for r_ in wb["Timetable changes"].iter_rows(values_only=True):
        if r_ and r_[0] == "Route":
            on_ = True
            continue
        if on_ and r_ and r_[0] is not None:
            day, mon, yr = str(r_[3]).split()
            share_ = (12 - months_.index(mon)) / 12.0
            rt_ = int(r_[0])
            if r_[5] is not None:
                chg[rt_] += int(r_[5]) * band_run[(rt_, r_[4])] / 60.0 * share_
            else:
                chg[rt_] += int(r_[6]) * trips[rt_] / 60.0 * share_
            rows_.append((rt_, r_[1], day, yr, share_))
    num_, den_ = np.zeros(len(CORR)), np.zeros(len(CORR))
    for rt_ in hours.index:
        num_[corr_of[rt_]] += chg[rt_]
        den_[corr_of[rt_]] += hours[rt_]
    return np.round((1 + trend) * (1 + elast * num_ / den_), 3), rows_


growth, plan_rows = plan_factors()
costs = workbook_table("cost_schedule_2027.xlsx", "Program cost 2027", [5])
fares = workbook_table("cost_schedule_2027.xlsx", "Average fare 2026", [1])
fare = np.array([fares[c][0] for c in CORR])
cost = np.array([costs[c][0] for c in CORR])
line = cost / policy_share()

# ------------------------------------------------------------------------------------------------ the counters
a = pd.read_csv(os.path.join(T, "apc_stop_counts_2026.csv"), dtype={"load_id": str, "sensor_type": str})
a = a[a["in_service"] == "Y"].copy()
a["typ"] = a["sensor_type"].str.upper()
first = a.groupby(["service_month", "route", "direction_id", "time_band", "typ"])["load_id"].transform("min")
a = a[a["load_id"] == first]
a["rt"] = a["route"].map(num)
a["c"] = a["rt"].map(corr_of)
a["b"] = a["time_band"].map(BAND_APC.index)
a["doors"] = a["typ"].map(doors)
cell = ["rt", "direction_id", "b", "typ", "service_month"]
st = a.groupby(cell + ["stop_code"], as_index=False).agg(on=("pass_on", "sum"), off=("pass_off", "sum"),
                                                        trips=("trips", "sum"), c=("c", "first"), doors=("doors", "first"))
grp = ["rt", "direction_id", "b", "typ"]
# trips per group: each cell's trips counted once
ct = st.groupby(cell, as_index=False)["trips"].first()
gtrips = ct.groupby(grp)["trips"].sum().rename("gtrips")
gstop = st.groupby(grp + ["stop_code"], as_index=False).agg(s=("on", "sum"), s2=("off", "sum"))
gstop["pp"] = gstop["s"] + gstop["s2"]
st = st.merge(gstop[grp + ["stop_code", "pp"]], on=grp + ["stop_code"]).merge(gtrips.reset_index(), on=grp)
st["x"] = st["pp"] / st["gtrips"] / st["doors"]


def basis(x):
    return np.column_stack([np.clip((x - KNOTS[k]) / (KNOTS[k + 1] - KNOTS[k]), 0, 1) for k in range(len(KNOTS) - 1)])


Bm = basis(st["x"].to_numpy())
K = Bm.shape[1]
on, off = st["on"].to_numpy(float), st["off"].to_numpy(float)
gkey = st.groupby(grp).ngroup().to_numpy()
coef = {}
for typ in sorted(st["typ"].unique()):
    m = (st["typ"] == typ).to_numpy()
    gk = gkey[m]
    u, inv = np.unique(gk, return_inverse=True)
    A = np.zeros((len(u), K))
    Bf = np.zeros((len(u), K))
    np.add.at(A, inv, Bm[m] * on[m][:, None])
    np.add.at(Bf, inv, Bm[m] * off[m][:, None])
    so = np.bincount(inv, on[m])
    sf = np.bincount(inv, off[m])
    wv = 1 / np.sqrt(so + sf)
    Xm = np.hstack([A, -Bf]) * wv[:, None]
    yv = -(so - sf) * wv
    co = np.linalg.lstsq(Xm, yv, rcond=None)[0]
    coef[typ] = (co[:K], co[K:])
CON = np.array([coef[t][0] for t in st["typ"]])
COFF = np.array([coef[t][1] for t in st["typ"]])
o = on * (1 + (CON * Bm).sum(1))
f = off * (1 + (COFF * Bm).sum(1))
st["o"], st["f"] = o, f
cs = st.groupby(cell, as_index=False).agg(o=("o", "sum"), f=("f", "sum"), on=("on", "sum"), off=("off", "sum"),
                                          c=("c", "first"))
cs["board"] = (cs["o"] + cs["f"]) / 2
cs["mean"] = (cs["on"] + cs["off"]) / 2
cs["larger"] = np.maximum(cs["on"], cs["off"])


def by_cb(col):
    out = np.zeros((NC, NB))
    np.add.at(out, (cs["c"].to_numpy(), cs["b"].to_numpy()), cs[col].to_numpy())
    return out / 1e3


Bg, Braw, Bmean, Bmax = by_cb("board"), by_cb("on"), by_cb("mean"), by_cb("larger")

# ------------------------------------------------------------------------------------------------ the check log
c = pd.read_csv(os.path.join(T, "inspection_checks_2024_2026.csv"), dtype={"ride_stop_seq": str})
ci = c["route"].map(num).map(corr_of).to_numpy()
cb = c["time_band"].map(BAND_LOG.index).to_numpy()
u = (c["team_dress"].str.upper() == "U").to_numpy(float)
k = c["ride_stop_seq"].str.replace("B+", "", regex=False).replace("B", "0").astype(int).to_numpy(float)
h = c["min_since_sweep_start"].to_numpy(float) / 60
n = c["riders_checked"].to_numpy(float)
y = c["riders_no_valid_fare"].to_numpy(float)
lev = ci * NB + cb
L = np.zeros((len(c), NC * NB))
L[np.arange(len(c)), lev] = 1
cond = np.column_stack([u, k, u * k, h])


def poisson(Xm, it=80):
    b = np.zeros(Xm.shape[1])
    b[:NC * NB] = np.log(y.sum() / n.sum())
    for _ in range(it):
        eta = Xm @ b
        mu = n * np.exp(eta)
        z = eta + (y - mu) / mu
        nb = np.linalg.solve(Xm.T @ (Xm * mu[:, None]), Xm.T @ (mu * z))
        done = np.abs(nb - b).max() < 1e-11
        b = nb
        if done:
            break
    return b


beta = poisson(np.hstack([L, cond]))
rate = np.exp(beta[:NC * NB]).reshape(NC, NB)
# the regression read at each corridor's own conditions (the rigorous standard route)
mix = np.array([(cond[ci == i] * n[ci == i, None]).sum(0) / n[ci == i].sum() for i in range(NC)])
rate_obs = np.exp(beta[:NC * NB].reshape(NC, NB) + (mix @ beta[NC * NB:])[:, None])
nn = np.zeros((NC, NB))
yy = np.zeros((NC, NB))
np.add.at(nn, (ci, cb), n)
np.add.at(yy, (ci, cb), y)
strat = yy / nn


def lost(Bcb, r_):
    return (Bcb * r_).sum(1) * growth * fare


def share(Bcb, r_):
    return (Bcb * r_).sum(1) / Bcb.sum(1)


def fund(v):
    return [CORR[i] for i in range(NC) if v[i] >= line[i]]


golden = lost(Bg, rate)
m1, m2 = CORR.index("Ashby"), CORR.index("Garrow")
s2 = 100 * share(Braw, rate)          # step 2: the time bands weighted by the passages in the counters recorded
print("verify: %d counter stop rows kept, %d checks; Ashby %.1f thousand, Garrow %.3f per cent" % (
    len(st), len(c), Bg[m1].sum(), s2[m2]))
# ------------------------------------------------------------------------------------------------ against figures.json
say(len(plan_rows) == 16 and all(d_ == "1" and y_ == "2027" for _, _, d_, y_, _ in plan_rows),
    "the plan: 16 route changes, each taking effect on the first of a month of 2027")
for i, cn in enumerate(CORR):
    b1, b2 = F["boardings_2026_bands"][cn], F["no_fare_pct_bands"][cn]
    say(round(Bg[i].sum()) == F["boardings_2026"][cn] and b1[0] <= Bg[i].sum() <= b1[1],
        "step 1 %s: %.1f against %s, inside %s" % (cn, Bg[i].sum(), F["boardings_2026"][cn], b1))
    say(round(s2[i], 2) == F["no_fare_pct"][cn] and b2[0] <= s2[i] <= b2[1],
        "step 2 %s: %.3f against %s, inside %s" % (cn, s2[i], F["no_fare_pct"][cn], b2))
    say(growth[i] == F["factor_2027"][cn], "step 3 %s: %.3f against %s" % (cn, growth[i], F["factor_2027"][cn]))
    say(b1[0] <= 0.97 * Bg[i].sum() + 0.5 and b1[1] >= 1.03 * Bg[i].sum() - 0.5 and
        b2[0] <= 0.97 * s2[i] + 0.005 and b2[1] >= 1.03 * s2[i] - 0.005, "%s bands at least 3 per cent each side" % cn)
    say(round(golden[i], 1) == F["lost_2027"][cn] and round(line[i], 1) == F["line"][cn],
        "Combine %s: lost %.2f against %s, line %.1f" % (cn, golden[i], F["lost_2027"][cn], line[i]))
say(fund(golden) == F["call"], "the call: %s" % ", ".join(fund(golden)))
S = F["steps"]
pairs = [("Ashby recorded", Braw[m1].sum(), S["m1_recorded"], 0), ("Ashby to the mean", Bmean[m1].sum(), S["m1_to_mean"], 0),
         ("Ashby larger side", Bmax[m1].sum(), S["m1_larger_side"], 0),
         ("Garrow recorded share", 100 * share(Braw, strat)[m2], S["m2_recorded_pct"], 2),
         ("network recorded share", 100 * y.sum() / n.sum(), S["recorded_rate_network_pct"], 2)]
for nm, v, want, dp in pairs:
    say(round(v, dp) == want, "%s: %.3f against %s" % (nm, v, want))
say(all(round(Braw[i].sum()) == S["s1_recorded"][cn] for i, cn in enumerate(CORR)) and
    all(round(100 * share(Braw, strat)[i], 2) == S["s2_recorded"][cn] for i, cn in enumerate(CORR)),
    "each step's recorded figures by corridor agree")
for nm, v in (("reflex", lost(Braw, strat)), ("sb_lost", lost(Braw, rate)), ("se_lost", lost(Bg, strat)),
              ("rigorous", lost(Bmean, rate_obs))):
    say(all(round(v[i], 1) == S[nm][cn] for i, cn in enumerate(CORR)), "%s route by corridor agrees" % nm)
direct = lost(Braw, np.repeat((np.bincount(ci, y, NC) / np.bincount(ci, n, NC))[:, None], NB, 1))
say(all(round(direct[i], 1) == S["direct"][cn] for i, cn in enumerate(CORR)), "direct route by corridor agrees")
say(fund(lost(Braw, strat)) == F["recorded_call"] == ["Brook", "Calder"], "the records read as they stand fund Brook and "
    "Calder only")
# ------------------------------------------------------------------------------------------------ the records' own checks
# read at the conditions observed, the joint fit returns the recorded counts in every corridor and band
fitted = n * np.exp(np.hstack([L, cond]) @ beta)
fc = np.zeros((NC, NB))
np.add.at(fc, (ci, cb), fitted)
say(np.allclose(fc, yy, rtol=1e-6), "the joint fit's counts equal the recorded counts in every corridor and band")
say(int(nn.min()) == S["smallest_cell_riders"], "the smallest corridor and band holds %d riders checked" % nn.min())
below = 1 - share(Bg, strat) / share(Bg, rate)
above = share(Bg, rate) / share(Bg, strat) - 1
say([round(100 * below.min(), 1), round(100 * below.max(), 1)] == S["recorded_below_fitted_pct"] and
    [round(100 * above.min(), 1), round(100 * above.max(), 1)] == S["fitted_above_recorded_pct"],
    "recorded shares %.1f to %.1f per cent below the fitted (fitted %.1f to %.1f above)" % (
        100 * below.min(), 100 * below.max(), 100 * above.min(), 100 * above.max()))
nfac = (Bg * rate).sum() / (Bg * strat).sum()
nfl = lost(Bg, strat * nfac)
say(round(nfac, 3) == S["network_factor"] and round(100 * share(Braw, strat * nfac)[m2], 2) == S["m2_network_factor_pct"]
    and all(round(nfl[i], 1) == S["network_factor_lost"][cn] for i, cn in enumerate(CORR)) and
    fund(nfl) == S["network_factor_files"],
    "the network factor %.3f: Garrow %.2f, Ashby %.1f against %.1f, funds %s" % (
        nfac, 100 * share(Braw, strat * nfac)[m2], nfl[m1], line[m1], ", ".join(fund(nfl))))
# the same fit read at the two other recording conditions (a uniformed team at the first stop at hour zero; plain
# clothes at the first stop one hour in), and what the check rows show at the boarding stop one to two hours in
for key, bump in (("read_uniformed", beta[NC * NB]), ("read_hour_one", beta[NC * NB + 3])):
    rr_ = rate * np.exp(bump)
    lr = lost(Bg, rr_)
    want = S["readings"][key]
    say(round(100 * share(Braw, rr_)[m2], 2) == want["m2_pct"] and fund(lr) == want["files"] != F["call"] and
        all(round(lr[i], 1) == want["lost"][cn] for i, cn in enumerate(CORR)),
        "the fit read at %s: Garrow %.2f, funds %s" % (want["label"], 100 * share(Braw, rr_)[m2], ", ".join(fund(lr))))
win = (h >= 1.0) & (h < 2.0)
pa, pb = (u == 0) & (k == 0) & win, (u == 1) & (k == 0) & win
shr = lambda m: y[m].sum() / n[m].sum()
pn = S["pins"]
say(round(100 * shr(pa), 2) == pn["plain_pct"] and round(100 * shr(pb), 2) == pn["uniformed_pct"] and
    [int(pa.sum()), int(pb.sum())] == pn["checks"] and [round(n[pa].mean(), 1), round(n[pb].mean(), 1)] == pn["riders"],
    "at the boarding stop one to two hours in: plain clothes %.2f (%d checks), uniformed %.2f (%d)" % (
        100 * shr(pa), pa.sum(), 100 * shr(pb), pb.sum()))
say([round(shr(pa & (ci == i)) / shr(pb & (ci == i)), 2) for i in range(NC)] == pn["by_corridor"] and
    [round(shr((u == 0) & (k == j) & win) / shr((u == 1) & (k == j) & win), 2) for j in range(5)] == pn["by_stop"],
    "plain over uniformed by corridor and by stop order re-derived")
say(round(h[u == 0].min(), 2) == pn["first_plain_h"] and int(((u == 1) & (k == 0) & (h < 0.25)).sum()) == pn["early_uniformed"],
    "the earliest plain-clothes check at %.2f hours; %d uniformed first-stop checks in a sweep's first quarter hour" % (
        h[u == 0].min(), ((u == 1) & (k == 0) & (h < 0.25)).sum()))
# annex A's single-file tolerance laid flat on the recorded passages
vend = lost(Braw * 1.01, rate)
say(round(Braw[m1].sum() * 1.01) == S["m1_vendor"] and all(round(vend[i], 1) == S["vendor_lost"][cn] for i, cn in enumerate(CORR)),
    "annex A's 1 per cent laid flat: Ashby %.0f thousand" % (Braw[m1].sum() * 1.01))
# the condition profile: recorded against fitted no-fare riders over dress x stop order x hours, per 100 recorded
pkey = (u.astype(int) * 4 + np.minimum(k, 3).astype(int)) * 4 + np.digitize(h, [1.0, 2.0, 4.0])


def profile(fit_):
    o_, f_ = np.bincount(pkey, y, 32), np.bincount(pkey, fit_, 32)
    return 100 * np.abs(o_ - f_).sum() / o_.sum()


pc = S["condition_check"]
for nm, v in (("golden", profile(fitted)), ("recorded", profile(strat[ci, cb] * n)),
              ("corridor_rate", profile((np.bincount(ci, y, NC) / np.bincount(ci, n, NC))[ci] * n)),
              ("network_factor", profile(strat[ci, cb] * nfac * n))):
    say(round(v, 2) == pc[nm], "condition profile, %s: %.2f against %s" % (nm, v, pc[nm]))
# the counters' closing gap and type disagreement
trips = ct.set_index(cell)["trips"]
cs2 = cs.set_index(cell)
cs2["n"] = trips.reindex(cs2.index).to_numpy(float)


def counter_stat(o_, f_, board):
    gap = 100 * np.abs(o_ - f_).sum() / (o_ + f_).sum()
    d = pd.DataFrame({"s": board / cs2["n"].to_numpy()}, index=cs2.index).reset_index()
    wide = d.pivot_table(index=["rt", "direction_id", "service_month", "b"], columns="typ", values="s", aggfunc="sum")
    tab = np.zeros((3, NB))
    for j, t in enumerate("ABC"):
        for b in range(NB):
            m = wide.index.get_level_values("b") == b
            sub = wide[m][[t, "D"]].dropna()
            tab[j, b] = sub[t].sum() / sub["D"].sum()
    return gap, 100 * np.abs(tab - 1).max(), tab


cc = S["counter_check"]
for nm, o_, f_, board in (("golden", cs2["o"], cs2["f"], (cs2["o"] + cs2["f"]) / 2),
                          ("raw", cs2["on"], cs2["off"], cs2["on"]),
                          ("to_mean", cs2["on"], cs2["off"], (cs2["on"] + cs2["off"]) / 2),
                          ("to_max", cs2["on"], cs2["off"], np.maximum(cs2["on"], cs2["off"]))):
    g_, dv, tab = counter_stat(o_.to_numpy(), f_.to_numpy(), board.to_numpy())
    say(round(g_, 2) == cc[nm]["closing_gap"] and round(dv, 1) == cc[nm]["type_disagreement"] and
        [round(x, 3) for x in tab[0]] == cc[nm]["a_over_d"],
        "counter checks, %s: closing gap %.2f, type disagreement %.1f, A over D %s" % (
            nm, g_, dv, np.round(tab[0], 3).tolist()))
# the fitted miss, per cent of true passages, at the stated loads
cv = S["curve"]
for t in "ABCD":
    for side, key in ((0, "miss_in_pct"), (1, "miss_out_pct")):
        v = coef[t][side] @ basis(np.array(cv["loads"])).T
        say([round(100 * (1 - 1 / (1 + x)), 1) for x in v] == cv[key][t], "fitted miss, type %s, %s" % (t, key[5:-4]))
cr = S["counter_record"]
below_cells = (cs["off"] < cs["on"]).mean()
say(round(100 * below_cells, 1) == cr["out_below_in_pct"] and len(cs) == cr["trip_groups"] and
    st.groupby(grp).ngroups == cr["load_groups"], "passages out below in on %.1f per cent of %d trip groups; %d load groups" % (
        100 * below_cells, len(cs), st.groupby(grp).ngroups))
# ------------------------------------------------------------------------------------------------ the deliverables
rows = {r_["corridor"]: r_ for r_ in csv.DictReader(open(os.path.join(GD, "corridor_lost_fares_2027.csv"),
                                                         encoding="utf-8"))}
for i, cn in enumerate(CORR):
    r_ = rows[cn]
    say(int(r_["boardings_2026_thousand"]) == round(Bg[i].sum()) and r_["no_fare_share_no_inspector_pct"] == "%.2f" % s2[i]
        and r_["boardings_factor_2027"] == "%.3f" % growth[i] and
        r_["lost_fare_revenue_2027_cad_thousand"] == "%.1f" % golden[i] and r_["line_cad_thousand"] == "%.1f" % line[i]
        and r_["funded"] == ("yes" if golden[i] >= line[i] else "no"), "golden CSV %s re-derived" % cn)
ws = openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)["Call"]
got = {row[0]: row for row in ws.iter_rows(values_only=True) if row and row[0] in CORR}
for i, cn in enumerate(CORR):
    say(got[cn][2] == round(Bg[i].sum()) and got[cn][3] == round(s2[i], 2) and got[cn][4] == growth[i] and
        got[cn][5] == round(golden[i], 1) and abs(got[cn][7] - line[i]) < 0.05, "workbook first sheet %s re-derived" % cn)
for i, cn in enumerate(CORR):
    say("%s: %s (band" % (cn, "{:,}".format(int(round(Bg[i].sum())))) in SUB and "%s: %.2f (band" % (cn, s2[i]) in SUB and
        "%s: %.3f." % (cn, growth[i]) in SUB, "submission states %s's three step figures as re-derived" % cn)
fr = re.search(r"## Final Recommendation\n\n(.+?)\n", SUB).group(1)
fs_ = fund(golden)
say(fr.startswith("Fund next year's fare inspection program on %s and %s, and not on" % (", ".join(fs_[:-1]), fs_[-1])),
    "the recommendation names the set re-derived")
say(S["variants"] == 1187, "the battery is 1,187 pairs beside the golden")
eb_, cb_ = S["condition_rebuilds"], S["counter_rebuilds"]
say((eb_["admitted"], eb_["banded"], eb_["refused"]) == (6, 27, 49) and (cb_["admitted"], cb_["refused"]) == (36, 34),
    "share rebuilds 6 admitted, 27 banded, 49 refused; counter rebuilds 36 admitted, 34 refused")
shipped = SUB + " " + open(os.path.join(GD, "corridor_lost_fares_2027.csv"), encoding="utf-8").read() + " " + " ".join(
    str(v) for ws_ in openpyxl.load_workbook(os.path.join(GD, "inspection_program_2027.xlsx"), data_only=True)
    for row in ws_.iter_rows(values_only=True) for v in row if v is not None)
say(not re.search(r"(?<![\d.])2 ?(per ?cent|%)|two per cent", shipped, re.I), "no 2 per cent in submission.md or the goldens")
prm = open(os.path.join(TASK, "prompt.txt"), encoding="utf-8").read()
say("when they see no inspector about" in prm and SUB.count("when they see no inspector about") >= 2,
    "the prompt's phrase, mirrored where the blocks name the rate")
if BAD:
    print("verify: %d disagreement(s)" % len(BAD))
    sys.exit(1)
print("verify: every figure re-derived from target/ alone")
