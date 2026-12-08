"""task22's independent verifier. Reads target/, the two goldens and the answer blocks only, on its own code path
(pandas), and never imports the generator: no core.py, reader.py or world.py state. figures.json is read only as what
the blocks and the goldens state, and every figure is recomputed from the pack before it is compared.

    python3 task22/generator/verify.py      exit 0 when every check holds

What it recomputes from the shipped files:
  the index        the ledger at each ticket's last revision, unplanned, over five minutes, not opened on a declared
                   day: the archive's and the reporting year's tickets by device class
  the customers    active services by the circuit that normally feeds them
  step 1           every breaker lockout of the year replayed from its SCADA trip on the switching log's performed
                   times, section by section, each service charged to its normal circuit
  the ledger basis the breaker's as-built count to the ticket's restored time; the bank tickets' customers affected; the
                   fuse and transformer tickets from their opened time
  the record       the faults' clock from SCADA's breaker operations that reclosed and held; the first-report clock of
                   outages of one to three services; the minutes from a SCADA trip to its first call; the large laterals
                   behind a locked-out bank that made no call, against what every service out predicts
  steps 2 and 3    the conformed events row by row against the ledger and the call log (starts before the first
                   call, counts inside what the bank can take out and over the laterals that called twice), then
                   summed by circuit against the workbook and the answer blocks
  the documents    both PDFs through pdftotext and every workbook through pandas, each with a positive control
"""
import json
import os
import re
import subprocess
import sys
import zipfile
from collections import defaultdict

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
F = {"ledger": "outage_tickets_2019-10_2026-09.csv", "calls": "member_outage_calls_2019-10_2026-09.csv",
     "scada": "scada_breaker_events.csv", "switching": "dispatch_switching_log_2019-2026.xlsx",
     "connectivity": "connectivity_model_2026-09-30.csv", "customers": "service_locations_2026-09-30.csv",
     "register": "device_register.xlsx", "med": "med_declarations_2019-2026.csv",
     "policy": "board_policy_412.pdf", "procedure": "outage_ticket_procedure.pdf"}
EVENTS, WORKBOOK = "outage_events_conformed_ry2026.csv", "circuit_reliability_ry2026.xlsx"
RY0, RY1 = pd.Timestamp("2025-10-01"), pd.Timestamp("2026-10-01")
FAILS, COUNT = [], [0]


def check(label, ok, detail=""):
    COUNT[0] += 1
    ok = bool(ok)
    print("%s  %s%s" % ("PASS" if ok else "FAIL", label, ("  [%s]" % detail) if detail else ""))
    if not ok:
        FAILS.append(label)


def t(name):
    return os.path.join(TGT, F[name])


def ts(s):
    return pd.to_datetime(s, format="%Y-%m-%d %H:%M:%S")


def minutes(td):
    return td.dt.total_seconds() / 60.0 if hasattr(td, "dt") else td.total_seconds() / 60.0


def table(raw, first):
    """A sheet read with no header: the table under the row whose first cell is `first`."""
    k = int(np.flatnonzero(raw.iloc[:, 0].astype(str).values == first)[0])
    df = raw.iloc[k + 1:].copy()
    df.columns = [str(c) for c in raw.iloc[k].values]
    df = df.loc[:, [c for c in df.columns if c != "nan"]]
    return df[df.iloc[:, 0].notna()].reset_index(drop=True)


def pdf(path):
    out = subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True).stdout
    out = re.sub(r"-[ \t]*\n[ \t]*", "-", out.replace("’", "'"))
    return re.sub(r"\s+", " ", out)


def num(s):
    return float(s.replace(",", ""))


# ------------------------------------------------------------------------------------------------ the documents
pol, pro = pdf(t("policy")), pdf(t("procedure"))
check("V1 the policy reads back through pdftotext (control: section 7.1's sentence)", len(pol) > 1500 and
      "whose SAIDI for the reporting year is over 300 minutes is placed on the worst-performing-circuit list" in pol,
      "%d characters" % len(pol))
check("V1 the procedure reads back through pdftotext (control: section 5.2's sentence)", len(pro) > 1500 and
      "The connectivity model holds no phasing below the substation." in pro, "%d characters" % len(pro))
pins = {"five minutes": "lasts more than five minutes", "the customer": "A customer is an active service location",
        "customers interrupted": "the number of services that lost supply, summed over interruptions",
        "duration": "from the loss of supply at the service to the restoration of that service",
        "home circuit": "charged to the circuit the service is normally fed from",
        "denominator": "normally fed from the circuit on the last day of the year",
        "year": "runs from October 1 to September 30", "membership": "in which its outage ticket was opened",
        "exclusion": "excluded when its outage ticket was opened on a declared major event day"}
miss = [k for k, s in pins.items() if s not in pol]
check("V2 the policy files every definition the index uses", not miss, ", ".join(miss))
pins = {"SCADA opening": "at the time SCADA logs the breaker's first trip of the sequence",
        "first call opening": "opened by the first outage report from a service behind it",
        "customers affected": "active services downstream of the ticket's device on the connectivity model",
        "bank": "A line recloser bank is three single-phase units", "clock": "Mountain Standard Time the year round",
        "revisions": "each closing is kept as a revision of the ticket"}
miss = [k for k, s in pins.items() if s not in pro]
check("V2 the procedure describes every field the steps read", not miss, ", ".join(miss))

# ------------------------------------------------------------------------------------------------ the ledger and the index
led = pd.read_csv(t("ledger"), dtype=str)
for c in ("opened_mst", "confirmed_mst", "restored_mst"):
    led[c] = ts(led[c])
led["rev"] = led["rev"].astype(int)
led["customers_affected"] = led["customers_affected"].astype(int)
last = led.sort_values(["ticket_no", "rev"]).groupby("ticket_no").tail(1).set_index("ticket_no")
medf = pd.read_csv(t("med"), dtype=str)
declared = set(pd.to_datetime(medf["med_date"]).dt.date)
last["dur"] = minutes(last["restored_mst"] - last["opened_mst"])
sus = last[(last["ticket_class"] == "UNPL") & (last["dur"] > 5.0)].copy()
sus["declared"] = sus["opened_mst"].dt.date.isin(declared)
idx = sus[~sus["declared"]]
ry = idx[(idx["opened_mst"] >= RY0) & (idx["opened_mst"] < RY1)]
kind = {"BKR": "breaker", "REC": "bank", "FUSE": "fuse and transformer", "XFMR": "fuse and transformer"}
arch = idx["device_type"].map(kind).value_counts()
year = ry["device_type"].map(kind).value_counts()
check("V3 the index across the archive: 40 breaker, 408 bank, 10,968 fuse and transformer tickets",
      (arch["breaker"], arch["bank"], arch["fuse and transformer"]) == (40, 408, 10968), str(dict(arch)))
check("V3 the reporting year: 8 breaker, 62 bank, 1,489 fuse and transformer tickets",
      (year["breaker"], year["bank"], year["fuse and transformer"]) == (8, 62, 1489), str(dict(year)))
reop = int((last["rev"] > 1).sum())
check("V3 the re-opened tickets the Step-by-Step counts", reop == FIG["assembly"]["re-opened tickets"]
      and ("(%s re-opened)" % format(reop, ",")) in SUB, "%d re-opened" % reop)
check("V3 sustained tickets opened on a declared day stay out of the index", int(sus["declared"].sum())
      == FIG["assembly"]["opened on a declared major event day"], "%d" % int(sus["declared"].sum()))

# ------------------------------------------------------------------------------------------------ the customers
cust = pd.read_csv(t("customers"), dtype=str)
conn = pd.read_csv(t("connectivity"), dtype=str)
act = conn[conn["service_location"].isin(cust.loc[cust["status"] == "ACTIVE", "service_location"])].copy()
reg = pd.read_excel(t("register"), sheet_name=None, header=None)
circ = table(reg["Circuits"], "Circuit")
name_of = dict(zip(circ["Circuit"], circ["Name"]))
ncust = act.groupby("circuit").size().rename(index=name_of)
check("V4 active services by the circuit that normally feeds them, 13,510 in all", int(ncust.sum()) == 13510 and all(
    int(ncust[n]) == FIG["customers"][n] for n in FIG["circuits"]), "%d" % int(ncust.sum()))
banks = table(reg["Recloser banks"], "Bank")
check("V4 the register reads back (control: every bank three single-phase units) and carries no phase column",
      len(banks) == 26 and (banks["Construction"] == "Three single-phase hydraulic units").all() and not any(
          "phase" in str(c).lower() for sh in reg.values() for c in sh.iloc[:6].values.ravel() if isinstance(c, str)
          and c in ("Phase", "Phases", "phase")), "%d banks" % len(banks))

# ------------------------------------------------------------------------------------------------ step 1, replayed
swr = pd.read_excel(t("switching"), sheet_name=None, header=None)
sw = pd.concat([table(v, "Order") for v in swr.values()], ignore_index=True)
for c in ("Performed (MST)", "Entered (MST)"):
    sw[c] = pd.to_datetime(sw[c]).dt.round("s")
check("V5 the switching log reads back (control: its lockout orders name their tickets)",
      sw.loc[sw["Ticket"].notna(), "Order"].nunique() == FIG["assembly"]["switching orders"],
      "%d orders with a ticket" % sw.loc[sw["Ticket"].notna(), "Order"].nunique())
sc = pd.read_csv(t("scada"), dtype=str)
sc["t"] = ts(sc["event_time_mst"])
prot = sc[sc["initiated_by"] == "PROT"].copy()
prot["o"] = prot["status"].map({"TRIP": 0, "RECLOSE": 1, "LOCKOUT": 2})
seqs = []
for point, g in prot.sort_values(["point", "t", "o"]).groupby("point"):
    cur = None
    for tt, st in zip(g["t"], g["status"]):
        if st == "TRIP" and (cur is None or minutes(tt - cur[-1][0]) > 1.0):
            cur = [(tt, st)]
            seqs.append((point, cur))
        else:
            cur.append((tt, st))
lock = {(p, s[0][0]) for p, s in seqs if s[-1][1] == "LOCKOUT"}
bkr_all = last[(last["device_type"] == "BKR") & (last["ticket_class"] == "UNPL")]
check("V5 every breaker ticket opens on the first trip of a SCADA lockout sequence on its breaker, to the second",
      lock == set(zip(bkr_all["device_id"], bkr_all["opened_mst"])), "%d lockouts" % len(lock))
svc_of = act.groupby("line_section")
s1 = defaultdict(float)
for tk, r in ry[ry["device_type"] == "BKR"].iterrows():
    for _, step in sw[(sw["Ticket"] == tk) & sw["Sections restored"].notna()].iterrows():
        mins = minutes(step["Performed (MST)"] - r["opened_mst"])
        for sec in str(step["Sections restored"]).split(", "):
            for code, n in svc_of.get_group(sec).groupby("circuit").size().items():
                s1[name_of[code]] += n * mins
bad = [n for n in FIG["circuits"] if abs(s1.get(n, 0.0) - FIG["steps"]["1"].get(n, {"raw": 0.0})["raw"]) > 0.5]
check("V5 step 1 replayed: every circuit's breaker customer-minutes equal the golden's", not bad,
      ", ".join("%s %.0f" % (n, s1[n]) for n in sorted(s1)))

# ------------------------------------------------------------------------------------------------ the ledger's basis
ry_c = ry.assign(name=ry["circuit"].map(name_of))
face1 = defaultdict(float)
for _, r in ry_c[ry_c["device_type"] == "BKR"].iterrows():
    face1[r["name"]] += int(ncust[r["name"]]) * r["dur"]
face2 = ry_c[ry_c["device_type"] == "REC"].groupby("name")["customers_affected"].sum()
ft = ry_c[ry_c["device_type"].isin(["FUSE", "XFMR"])]
face3 = (ft["customers_affected"] * ft["dur"]).groupby(ft["name"]).sum()
ok = all(abs(face1[n] - v) <= 0.5 for n, v in FIG["breaker ledger, all circuits"].items())
ok &= all(abs(face2[n] - FIG["steps"]["2"][n]["ledger"]) <= 0.5 for n in FIG["circuits"])
ok &= all(abs(face3[n] - FIG["steps"]["3"][n]["ledger"]) <= 0.5 for n in FIG["circuits"])
check("V6 the ledger's own basis recomputed: the breaker's count to its restored time, the banks' customers affected, "
      "fuses and transformers from the first call", ok)
r2 = np.array([face2[n] / FIG["steps"]["2"][n]["raw"] for n in FIG["circuits"]])
r3 = np.array([face3[n] / FIG["steps"]["3"][n]["raw"] for n in FIG["circuits"]])
check("V6 the ledger over the conformed figures, as the blocks state them",
      [round(r2.min(), 3), round(r2.max(), 3)] == FIG["ledger over conformed, bank customers interrupted"]
      and [round(r3.min(), 3), round(r3.max(), 3)] == FIG["ledger over conformed, fuse and transformer customer-minutes"]
      and "run %.2f to %.2f of the conformed figure" % (r3.min(), r3.max()) in SUB,
      "%.3f to %.3f; %.3f to %.3f" % (r2.min(), r2.max(), r3.min(), r3.max()))

# ------------------------------------------------------------------------------------------------ the record
BLOCKS = ((0, 5), (5, 8), (8, 17), (17, 24))


def shares(times):
    h = times.dt.hour + times.dt.minute / 60.0 + times.dt.second / 3600.0
    return [round(float(((h >= a) & (h < b)).mean()), 3) for a, b in BLOCKS]


held = pd.Series([s[0][0] for p, s in seqs if s[-1][1] == "RECLOSE" and s[0][0].date() not in declared])
fc = shares(held)
check("V7 the faults' clock: SCADA's breaker operations that reclosed and held outside declared days",
      len(held) == 755 and fc == FIG["tests"]["first reports of one to three services"]["faults"], "%d, %s" % (
          len(held), fc))
small = idx[idx["device_type"].isin(["FUSE", "XFMR"]) & (idx["customers_affected"] <= 3)]
sr = shares(small["opened_mst"])
check("V7 the first-report clock of outages of one to three services", len(small) == 6385
      and sr == FIG["tests"]["first reports of one to three services"]["record"]
      and "first reports of one to three services fall %.3f from 00:00 to 05:00 where the faults SCADA timed fall %.3f"
      % (sr[0], fc[0]) in SUB, "%d outages, %s" % (len(small), sr))
calls = pd.read_csv(t("calls"), dtype=str)
calls["t"] = ts(calls["received_mst"])
calls["loc"] = calls["service_location"].str.split("-").str[-1]
out = calls[(calls["call_type"] == "OUT") & calls["loc"].isin(act["service_location"])]
first = out.groupby(["ticket_no", "loc"])["t"].min().reset_index()
fr = first.groupby("ticket_no")["t"].min()
bk = idx[idx["device_type"] == "BKR"]
lag = minutes(fr.reindex(bk.index) - bk["opened_mst"]).dropna()
check("V7 the minutes from a SCADA trip to its first call, the median on the archive's breaker lockouts",
      round(float(lag.median()), 2) == FIG["minutes to the phone where SCADA timed the trip"] == 1.99
      and "median 1.99 minutes" in SUB, "%.3f on %d lockouts" % (lag.median(), len(lag)))
secs = table(reg["Line sections"], "Section")
up = dict(zip(secs["Section"], secs["Upstream section"]))


def zone(s):
    z = 0
    while isinstance(up.get(s), str):
        z, s = z + 1, up[s]
    return z


lat = act.groupby("tap_fuse").agg(n=("service_location", "size"), sec=("line_section", "first"),
                                  circuit=("circuit", "first"))
lat["zone"] = lat["sec"].map(zone)
bank_zone = {b: zone(s) for b, s in zip(banks["Bank"], banks["Heads section"])}
lat_of = dict(zip(act["service_location"], act["tap_fuse"]))
fr_rec = first[first["ticket_no"].isin(idx.index[idx["device_type"] == "REC"])].copy()
fr_rec["lat"] = fr_rec["loc"].map(lat_of)
ycount = fr_rec.groupby(["ticket_no", "lat"]).size()
obs = exp = 0.0
low = 0
for tk, r in idx[idx["device_type"] == "REC"].iterrows():
    lats = lat[(lat["circuit"] == r["circuit"]) & (lat["zone"] >= 1)]
    y = ycount.get(tk, pd.Series(dtype=float)).reindex(lats.index).fillna(0).values
    n = lats["n"].values.astype(float)
    c = y > 0
    q = y[c].sum() / max(n[c].sum(), 1.0)
    big = (lats["zone"].values >= bank_zone[r["device_id"]]) & (n >= 12)
    obs += float((y[big] == 0).sum())
    exp += float(np.exp(-n[big] * q).sum())
m = re.search(r"made no call ([\d,]+) times where all-out predicts (\d[\d,]*(?:\.\d+)?)", SUB)
check("V7 every service out behind a locked-out bank fails the record: large laterals with no call against what "
      "all-out predicts", m and int(num(m.group(1))) == int(obs) and abs(num(m.group(2)) - exp) < 0.05,
      "%d against %.1f" % (obs, exp))

# ------------------------------------------------------------------------------------------------ the conformed events
ev = pd.read_csv(os.path.join(GOLD, EVENTS), dtype=str)
for c in ("ledger_opened_mst", "interruption_start_mst", "restored_mst"):
    ev[c] = ts(ev[c])
for c in ("duration_min", "customers_interrupted", "customer_minutes"):
    ev[c] = ev[c].astype(float)
ev["ledger_customers_affected"] = ev["ledger_customers_affected"].astype(int)
check("V8 the events file holds the reporting year's index, every ticket once or by restoration step",
      set(ev["ticket_no"]) == set(ry.index) and len(ev) == 1568, "%d rows, %d tickets" % (len(ev), ev["ticket_no"].nunique()))
j = ev.join(last[["opened_mst", "customers_affected", "device_type", "device_id", "restored_mst"]], on="ticket_no",
            rsuffix="_led")
check("V8 each row's ledger fields are the ledger's last revision", (j["ledger_opened_mst"] == j["opened_mst"]).all()
      and (j["ledger_customers_affected"] == j["customers_affected"]).all()
      and (j["device_type"] == j["device_type_led"]).all() and (j["device_id"] == j["device_id_led"]).all())
dur = minutes(ev["restored_mst"] - ev["interruption_start_mst"])
check("V8 each row's duration runs from its start to its restoration, and its customer-minutes are its customers "
      "times its minutes", (abs(dur - ev["duration_min"]) < 0.02).all()
      and (abs(ev["customers_interrupted"] * ev["duration_min"] - ev["customer_minutes"]) < 0.02 * np.maximum(
          ev["customers_interrupted"], 1)).all())
b = ev[ev["device_type"] == "BKR"]
check("V8 breaker rows start at the SCADA trip and end on a switching step", (b["interruption_start_mst"]
                                                                              == b["ledger_opened_mst"]).all()
      and set(b["restored_mst"]) <= set(sw["Performed (MST)"]))
nb = ev[ev["device_type"] != "BKR"]
lead = minutes(nb["ledger_opened_mst"] - nb["interruption_start_mst"])
check("V8 recloser, fuse and transformer rows start before the first call, within 36 hours, and end at the ledger's "
      "restored time", (lead >= 0).all() and (lead <= 36 * 60 + 5).all() and (nb["restored_mst"] == j.loc[nb.index,
                                                                                                          "restored_mst_led"]).all(),
      "%.1f to %.1f minutes before the first call" % (lead.min(), lead.max()))
ftr = ev[ev["device_type"].isin(["FUSE", "XFMR"])]
rec = ev[ev["device_type"] == "REC"].set_index("ticket_no")
low = 0
for tk, r in rec.iterrows():
    lats = lat[(lat["circuit"] == last.loc[tk, "circuit"]) & (lat["zone"] >= 1)]
    y = ycount.get(tk, pd.Series(dtype=float)).reindex(lats.index).fillna(0)
    low += r["customers_interrupted"] < float(lats.loc[y[y >= 2].index, "n"].sum()) - 0.5
check("V8 fuse and transformer rows count the ledger's customers; a bank lockout's count sits inside what the bank "
      "can take out and over the laterals that called twice", (ftr["customers_interrupted"]
                                                              == ftr["ledger_customers_affected"]).all()
      and (rec["customers_interrupted"] <= rec["ledger_customers_affected"] + 1e-9).all() and low == 0,
      "%d bank lockouts under their twice-calling laterals" % low)

# ------------------------------------------------------------------------------------------------ totals against the goldens
ev["name"] = ev["home_circuit"].map(name_of)
cm = ev.groupby("name")["customer_minutes"].sum()
st1 = ev[ev["device_type"] == "BKR"].groupby("name")["customer_minutes"].sum()
st2 = ev[ev["device_type"] == "REC"].groupby("name")["customers_interrupted"].sum()
st3 = ev[ev["device_type"].isin(["FUSE", "XFMR"])].groupby("name")["customer_minutes"].sum()
saidi = cm / ncust
wbr = pd.read_excel(os.path.join(GOLD, WORKBOOK), sheet_name=None, header=None)
lst = table(wbr["List"], "Circuit")
lst = lst[lst["Circuit"].isin(FIG["circuits"])].set_index("Circuit")
check("V9 the workbook reads back (control: its first sheet is the list, its title the call)",
      list(wbr)[0] == "List" and str(wbr["List"].iloc[0, 0]).startswith(FIG["call"]), str(wbr["List"].iloc[0, 0])[:70])
ok = all(abs(float(lst.loc[n, "SAIDI (minutes)"]) - saidi[n]) < 0.005 and abs(
    float(lst.loc[n, "Customer-minutes, all"]) - cm[n]) < 1.0 for n in FIG["circuits"])
check("V9 the events sum to the workbook's customer-minutes and SAIDI, circuit by circuit", ok)
ok = all(abs(float(lst.loc[n, "Line recloser lockouts, customers interrupted"]) - st2.get(n, 0.0)) < 0.05
         and abs(float(lst.loc[n, "Fuse and transformer outages, customer-minutes"]) - st3.get(n, 0.0)) < 1.0
         and abs(float(lst.loc[n, "Substation breaker lockouts, customer-minutes"] or 0.0) - st1.get(n, 0.0)) < 0.5
         for n in FIG["circuits"])
check("V9 the events sum to the workbook's three asked figures, circuit by circuit", ok)
on = sorted(n for n in FIG["circuits"] if saidi[n] > 300.0)
check("V9 the list is every circuit over 300 minutes, marked Yes in the workbook and named in the recommendation",
      on == FIG["call list"] and sorted(lst.index[lst["List"] == "Yes"]) == on
      and SUB.split("## Final Recommendation")[1].split("##")[0].strip().startswith(
          "Put " + ", ".join(on[:-1]) + " and " + on[-1] + " on the 2027 worst-performing-circuit list"),
      ", ".join(on))
check("V9 the nearest circuit is clear of the line on the conformed figures", min(abs(saidi - 300.0)) > 20.0,
      "%.1f minutes" % min(abs(saidi - 300.0)))

# ------------------------------------------------------------------------------------------------ the answer blocks
stated = {}
for step, sums in (("1", s1), ("2", st2), ("3", st3)):
    part = SUB.split("**Independent step %s" % step)[1].split("**Independent step")[0].split("**Combine")[0]
    res = part[part.index("Result:"):]
    for n in FIG["circuits"]:
        mm = re.search(re.escape(n) + r" ([\d,]+) \(band ([\d,]+) to ([\d,]+)\)", res)
        if mm:
            stated[(step, n)] = (num(mm.group(1)), num(mm.group(2)), num(mm.group(3)), float(sums.get(n, 0.0)))
bad = [k for k, (v, lo, hi, x) in stated.items() if not (abs(v - round(x)) < 0.5 and lo <= v <= hi)]
check("V10 every figure the Step-by-Step results state is the events' sum, rounded, inside its band", not bad
      and len(stated) == 29, "%d figures stated; off: %s" % (len(stated), bad[:3]))
none1 = SUB.split("**Independent step 1")[1].split("**Independent step 2")[0]
check("V10 step 1's circuits without a breaker lockout in the year are stated as none",
      all(n in none1 for n in FIG["circuits"] if s1.get(n, 0.0) == 0.0)
      and sorted(n for n in FIG["circuits"] if s1.get(n, 0.0) == 0.0) == sorted(FIG["step 1 none"]))
comb = SUB.split("**Combine")[1].split("##")[0]
ok = all(("%s %.1f" % (n, saidi[n])) in comb for n in FIG["circuits"])
check("V10 the Combine states every circuit's SAIDI as the events give it", ok)
check("V10 the system SAIDI", ("the system %.1f" % (cm.sum() / ncust.sum())) in comb, "%.1f" % (cm.sum() / ncust.sum()))

with zipfile.ZipFile(os.path.join(GOLD, WORKBOOK)) as z:
    core_xml = z.read("docProps/core.xml").decode()
check("V11 the golden workbook is saved by a person, after the data's pull", "James Reeves" in core_xml
      and re.search(r"<dcterms:modified[^>]*>2026-10-1\d", core_xml))

print("%s  task22 verify: %d checks, %d FAIL" % ("PASS" if not FAILS else "FAIL", COUNT[0], len(FAILS)))
for f in FAILS:
    print("FAIL  " + f)
sys.exit(1 if FAILS else 0)
