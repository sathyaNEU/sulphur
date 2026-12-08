"""task22's generator checks, run on the cut pack in target/ (dataset-generation sections 7.1 and 11). Exit 0 when every
assertion holds, 1 on any FAIL.

    python3 task22/generator/checks.py

  I            the input gates: Sulfur's floor and the client's Input files check
  C            the core: core.py's own verdict, the pack's figures against core.py on the world, the index, the
               declared-day tickets the brief freezes, figures.json and effort.json against the pack
  SF1 to SF24  the semantic fork table, one assertion an id at least
  P            the pinning list: every constant the golden shares with the world filed or measured from the pack
  N            never filed: every search with a positive control on the same extractor and the same search
  R1 to R7     the bar: the raw material, every Layer 1 item neutral, each result's hurried figure, no plant, no one
               thing, the one-fact test computed, the rivals
  D            the distractors' deletion test
  G            the goldens against figures.json and the pack
  Z            the realism sweep
"""
import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types
import zipfile

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
REPO = os.path.dirname(TASK)
TGT = os.path.join(TASK, "target")
GOLD_DIR = os.path.join(TASK, "golden")
CORE = os.path.join(HERE, "core.py")
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True

# core.py's own verdict runs beside the checks
_CORE_RUN = subprocess.Popen([sys.executable, CORE], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             cwd=REPO)

import core as C  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402
import world as W  # noqa: E402

WF = dict(W.FILES)
DF = dict(results.FILES)
FIG = json.load(open(os.path.join(HERE, "figures.json")))
EFF = json.load(open(os.path.join(HERE, "effort.json")))
META = json.load(open(os.path.join(TASK, "metadata.json")))
PROMPT = open(os.path.join(TASK, "prompt.txt"), encoding="utf-8").read()
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
NAMES = list(C.NAMES)
NC = C.NC
L = docs.LITERAL
AS_OF = META["as_of"]
CALL = ["Ash Creek 1", "Mesquite Flat 2", "Pinnacle 1", "Turkey Creek 2"]

FAILS, COUNT = [], [0]


def check(label, ok, detail=""):
    COUNT[0] += 1
    ok = bool(ok)
    print("%s  %s%s" % ("PASS" if ok else "FAIL", label, ("  [%s]" % detail) if detail else ""))
    if not ok:
        FAILS.append(label)
    return ok


# ------------------------------------------------------------------------------------------------ one reader a format
def flat(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = re.sub(r"-[ \t]*\n[ \t]*", "-", s)
    return re.sub(r"\s+", " ", s).strip()


def pdf_text(path):
    return flat(subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True).stdout)


def xlsx_text(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    parts = []
    for ws in wb.worksheets:
        parts.append(ws.title)
        for row in ws.iter_rows(values_only=True):
            parts.extend(str(v) for v in row if v is not None)
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.startswith("docProps/"):
                parts.append(re.sub(r"<[^>]+>", " ", z.read(n).decode("utf-8", "replace")))
    return flat("\n".join(parts))


def text_of(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return pdf_text(path)
    if ext == ".xlsx":
        return xlsx_text(path)
    return open(path, encoding="utf-8").read()


def finds(pattern, text):
    """The one search every absence assertion and its control share."""
    return re.search(pattern, text, re.I | re.M) is not None


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def header(path):
    with open(path, newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


def sheets(path):
    """Each sheet's header row (the first row whose first two cells are filled and stand above data) and data rows."""
    wb = load_workbook(path, read_only=True, data_only=True)
    out = {}
    for ws in wb.worksheets:
        it = list(ws.iter_rows(values_only=True))
        h, k = None, 0
        for k, r in enumerate(it):
            if r and len(r) > 1 and r[0] is not None and r[1] is not None and all(
                    isinstance(x, str) or x is None for x in r):
                h = [str(x) if x is not None else "" for x in r]
                break
        data = [dict(zip(h, r)) for r in it[k + 1:] if r and r[0] is not None] if h else []
        out[ws.title] = (h, data)
    return out


P = lambda k: os.path.join(TGT, WF[k])
PACK = {n: text_of(os.path.join(TGT, n)) for n in sorted(os.listdir(TGT))}
POL, PRO = PACK[WF["policy"]], PACK[WF["procedure"]]
CONTROL = {WF["ledger"]: r"\bUNPL\b", WF["calls"]: r"\bOUT\b", WF["scada"]: r"\bLOCKOUT\b",
           WF["switching"]: r"Sections restored", WF["connectivity"]: r"\btap_fuse\b", WF["customers"]: r"\bACTIVE\b",
           WF["register"]: r"Three single-phase hydraulic units", WF["med"]: r"MED-20\d\d-\d\d",
           WF["codes"]: r"ticket_class", WF["policy"]: re.escape(flat(L["line"])),
           WF["procedure"]: re.escape(flat(L["phasing"])), WF["trim"]: r"miles_cleared",
           WF["weather"]: r"obs_time_mst", WF["poles"]: r"remaining_strength_pct"}


def has(doc, key):
    return finds(re.escape(flat(L[key])), doc)


# ------------------------------------------------------------------------------------------------ the shipped records
LED = rows(P("ledger"))
CALLS = rows(P("calls"))
SCADA = rows(P("scada"))
CONN = rows(P("connectivity"))
CUST = rows(P("customers"))
MED = rows(P("med"))
CODES = rows(P("codes"))
REG = sheets(P("register"))
SW = sheets(P("switching"))
MINS = reader.minutes

print("reading the pack and running the golden on it")
G = reader.load(TGT, DF)
GTUPLE = tuple(G["call_of"](G["GOLD"]))
EV = G["EV"]
STEP_ARR = {"1": np.asarray(G["S_GOLD"]), "2": np.asarray(G["CI_G"]), "3": np.asarray(G["FCM_G"])}


def inside(st, vals):
    """How many of a step's figures land inside the stated bands, of how many."""
    d = FIG["steps"][st]
    n = sum(d[nm]["band"][0] <= vals[c] <= d[nm]["band"][1] for c, nm in enumerate(NAMES) if nm in d)
    return n, len(d)


def golden_steps(A):
    """The golden method, as coded, on arrays read with one Layer 1 item mishandled: core.py's functions rebound to
    the mishandled arrays, then step 2's phase fit and step 3's calling fit and starts. Returns the three steps'
    figures by circuit."""
    H = dict(G)
    H.update(A)
    for k, v in list(H.items()):
        if isinstance(v, types.FunctionType) and v.__code__.co_filename == CORE:
            H[k] = types.FunctionType(v.__code__, H, v.__name__, v.__defaults__, v.__closure__)
    H["N_F"] = {i: float(H["EV"][i]["n_out"]) for i in H["F_IDX"]}
    ci_ev, _ = H["phases"]()
    ci = H["by_circuit"](H["R_RY"], lambda i: ci_ev[i])
    m = H["b_model"]()
    lag = H["b_lag"](m, H["F_RY"], H["N_F"])
    fcm = H["by_circuit"](H["F_RY"], lambda i: H["N_F"][i] * (H["EV"][i]["dur"] + lag[i]))
    return np.asarray(A["S_GOLD"]), np.asarray(ci), np.asarray(fcm)


def step2_only(A):
    H = dict(G)
    H.update(A)
    for k, v in list(H.items()):
        if isinstance(v, types.FunctionType) and v.__code__.co_filename == CORE:
            H[k] = types.FunctionType(v.__code__, H, v.__name__, v.__defaults__, v.__closure__)
    ci_ev, _ = H["phases"]()
    return np.asarray(H["by_circuit"](H["R_RY"], lambda i: ci_ev[i]))


def moved(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1.0)))


# =================================================================================================== I, the input gates
files = sorted(os.listdir(TGT))
check("I1 ten or more usable files, none empty, none hidden", len(files) >= 10 and all(
    os.path.getsize(os.path.join(TGT, f)) > 0 for f in files) and not any(f.startswith((".", "__")) for f in files),
      "%d files" % len(files))
cats = {"spreadsheet" if f.endswith((".csv", ".xlsx")) else "document" if f.endswith(".pdf") else "other"
        for f in files}
check("I2 two or more file categories", len(cats - {"other"}) >= 2 and "other" not in cats, ", ".join(sorted(cats)))
check("I3 a CSV of 20,000 rows or more (the call log)", len(CALLS) >= 20000, "%d rows" % len(CALLS))
check("I4 a CSV of ten printed pages or more at 60 rows a page (the ledger)", len(LED) / 60.0 >= 10,
      "%d rows, %d pages" % (len(LED), len(LED) // 60))
reopened = sum(r["rev"] == "2" for r in LED)
oldnames = sum(r["device_type"] in ("FUSE", "XFMR") and r["device_id"].startswith(("G", "XF")) and "-" in r["device_id"]
               for r in LED)
prefixed = sum("-" in r["service_location"] for r in CALLS)
nonout = sum(r["call_type"] != "OUT" for r in CALLS)
check("I5 the ledger carries its process's mess: re-opened tickets and old device names",
      reopened >= 50 and oldnames >= 1000, "%d re-opened, %d old names" % (reopened, oldnames))
check("I5 the call log carries its process's mess: prefixed locations, callbacks and status inquiries",
      prefixed >= 1000 and nonout >= 1000, "%d prefixed, %d not outage reports" % (prefixed, nonout))
dis = [WF[k] for k in W.DISTRACTORS]
check("I6 the distractors are named only in metadata.json, never labelled in the pack",
      sorted(META["distractor_files"]) == sorted(dis) and all(d in files for d in dis)
      and not any(finds(r"distractor|\bunused\b|not used|for reference only", t) for t in PACK.values()),
      ", ".join(dis))
BUILD_WORDS = (r"synthetic|fictional|simulat|generated by|for this task|answer key|golden|ground truth|rubric|"
               r"\bsolver|planted|decoy|red herring|\btrap\b|\bhint\b|seed\s*=|random_state|example\.(?:com|org)|"
               r"lorem ipsum|placeholder|\bTODO\b|\bTBD\b")
hits = [f for f, t in PACK.items() if finds(BUILD_WORDS, t)]
check("I7 no build, grading, seed or placeholder words in any file of the pack", not hits, ", ".join(hits))
names_ok = not any(finds(r"readme|dictionary|manifest|field[_ ]?notes|schema|codebook|data[_ ]notes|extract[_ ]notes",
                         f) for f in files)
sheet_names = [s for f in files if f.endswith(".xlsx") for s in sheets(os.path.join(TGT, f))]
check("I8 no readme, dictionary, notes or manifest file or sheet", names_ok and not any(
    finds(r"readme|dictionary|notes|manifest|about|how to", s) for s in sheet_names), "%d sheets" % len(sheet_names))
dash_in = [n for n, t in PACK.items() if "\u2014" in t or "\u2013" in t]
gold_text = {f: text_of(os.path.join(GOLD_DIR, f)) for f in sorted(os.listdir(GOLD_DIR))}
dash_in += [n for n, t in dict(gold_text, prompt=PROMPT, submission=SUB).items() if "\u2014" in t or "\u2013" in t]
check("I9 no em or en dash in the pack, the prompt, the answer blocks or the goldens", not dash_in, ", ".join(dash_in))
meta_ok = all(f in META["files"] and all(META["files"][f].get(k) for k in ("covers", "pulled", "license", "source"))
              for f in files) and set(META["files"]) == set(files) and AS_OF == "2026-10-02"
check("I10 metadata.json records every file's coverage, pull date, license and source, and the as-of date", meta_ok)
ctl = [f for f in files if not (len(PACK[f]) > 0 and finds(CONTROL[f], PACK[f]))]
check("I11 every file reads back through its format's extractor (a positive control a file)", not ctl,
      ", ".join(ctl) if ctl else "%d of %d" % (len(files), len(files)))

# =================================================================================================== C, the core
check("C2 step 1 on the pack within half a per cent of core.py on the world", moved(G["S_GOLD"], C.S_GOLD) <= 0.005,
      "largest %.4f per cent" % (100 * moved(G["S_GOLD"], C.S_GOLD)))
check("C2 step 2 on the pack within half a per cent of core.py on the world", moved(G["CI_G"], C.CI_G) <= 0.005,
      "largest %.4f per cent" % (100 * moved(G["CI_G"], C.CI_G)))
check("C2 step 3 on the pack within half a per cent of core.py on the world", moved(G["FCM_G"], C.FCM_G) <= 0.005,
      "largest %.4f per cent" % (100 * moved(G["FCM_G"], C.FCM_G)))
check("C2 every circuit's SAIDI on the pack within half a per cent of core.py's", moved(G["GOLD"], C.GOLD) <= 0.005,
      "largest %.4f per cent" % (100 * moved(G["GOLD"], C.GOLD)))
check("C3 the list on the pack is core.py's list and figures.json's",
      list(GTUPLE) == list(C.call_of(C.GOLD)) == FIG["call list"] == CALL, ", ".join(GTUPLE))
fam_names = [tuple(x) for x in G["FAMILY"]]
fam_calls = [tuple(G["call_of"](x)) for x in G["FAM"]]
check("C4 the golden and its 26 rebuilds are core.py's, each filing the same four on the pack",
      fam_names == [tuple(x) for x in C.FAMILY] and len(fam_names) == 27 and all(c == GTUPLE for c in fam_calls),
      "%d rebuilds, %d file the call" % (len(fam_names) - 1, sum(c == GTUPLE for c in fam_calls[1:])))
nS = sum(EV[i]["cls"] == "S" for i in G["S_IDX"])
ry_s = sum(1 for i in G["S_IDX"] if G["IN_RY"][i] and not G["MED_OPEN"][i])
check("C5 the index across the archive: 40 breaker, 408 bank, 10,968 fuse and transformer tickets",
      (nS, len(G["R_IDX"]), len(G["F_IDX"])) == (40, 408, 10968), "%d, %d, %d" % (nS, len(G["R_IDX"]), len(G["F_IDX"])))
check("C5 the reporting year: 8 breaker, 62 bank, 1,489 fuse and transformer tickets",
      (ry_s, len(G["R_RY"]), len(G["F_RY"])) == (8, 62, 1489), "%d, %d, %d" % (ry_s, len(G["R_RY"]), len(G["F_RY"])))
idx_nos = {EV[i]["ticket"] for i in G["S_IDX"] + G["R_IDX"] + G["F_IDX"]}
core_idx = {W.TICKETS[k]["ticket_no"] for k in range(W.N_CORE) if not C.MED_OPEN[W.TICKETS[k]["ev"]]}
check("C5 the index is exactly core.py's 11,416 tickets, no added ticket in it", idx_nos == core_idx
      and len(idx_nos) == 11416, "%d tickets" % len(idx_nos))
core_med = [k for k in range(W.N_CORE) if C.MED_OPEN[W.TICKETS[k]["ev"]]]
med_nos = {W.TICKETS[k]["ticket_no"] for k in core_med}
last = G["TICKETS_LAST"]
check("C6 the 23 core tickets opened on a declared day ship as opened on declared days",
      len(core_med) == 23 and all(dt.date.fromisoformat(last[n]["opened_mst"][:10]) in G["DECLARED"] for n in med_nos),
      "%d tickets" % len(core_med))
check("C6 and stay out of the index and the fits", not (med_nos & idx_nos))
raw_ok = all(abs(FIG["steps"][st][nm]["raw"] - STEP_ARR[st][c]) < 1e-3 for st in "123" for c, nm in enumerate(NAMES)
             if nm in FIG["steps"][st])
check("C7 figures.json holds each step's figures as the pack gives them", raw_ok)
check("C7 figures.json holds every circuit's SAIDI as the pack gives it",
      all(abs(FIG["saidi"][nm]["raw"] - G["GOLD"][c]) < 1e-5 for c, nm in enumerate(NAMES)))
eff = {r["id"]: r for r in EFF["results"]}
check("C8 effort.json's goldens are figures.json's", eff["R1"]["golden"] == {k: v["golden"] for k, v in
                                                                              FIG["steps"]["1"].items()}
      and eff["R3"]["golden"] == {k: v["golden"] for k, v in FIG["steps"]["2"].items()}
      and eff["R5"]["golden"] == {k: v["golden"] for k, v in FIG["steps"]["3"].items()}
      and eff["R7"]["golden"] == CALL)

# =================================================================================================== SF, the fork table
FL = G["F_LAG"]["golden"]
lag_ry = np.array([FL[i] for i in G["F_RY"]])
check("SF1 duration runs from the loss of supply (Policy 412 3.1), and every fuse and transformer outage of the year "
      "starts before its ticket", has(POL, "duration") and lag_ry.min() > 0,
      "%d outages, the start %.1f to %.1f minutes before the first call" % (len(lag_ry), lag_ry.min(), lag_ry.max()))
active = [r for r in CUST if r["status"] == "ACTIVE"]
accts = {r["account_no"] for r in active}
check("SF2 the customer is an active service (Policy 412 2.1 and the prompt), and accounts would count otherwise",
      has(POL, "customer") and "active services" in PROMPT and len(active) == int(G["NCUST"].sum()) == 13510
      and len(accts) < len(active), "%d services, %d accounts" % (len(active), len(accts)))
late = [r for r in CUST if r["status"] in ("ACTIVE", "RETIRED") and r["status_date"] >= "2019-10-01"]
pend = [r for r in CUST if r["status"] == "PENDING"]
check("SF3 the denominator's date: no service changes status inside the archive, so every date gives 13,510",
      finds(r"on the last day of the year", POL) and not late and all(r["status_date"] >= "2026-05-01" for r in pend),
      "%d active and retired dated inside the archive; %d pending" % (len(late), len(pend)))
own = np.zeros(NC)
for i in G["S_IDX"]:
    if G["IN_RY"][i] and not G["MED_OPEN"][i]:
        own[EV[i]["c"]] += float((EV[i]["rest"] - EV[i]["onset"]).sum())
riders = [NAMES[c] for c in range(NC) if G["S_FACE"][c] == 0 and G["S_GOLD"][c] > 0]
check("SF4 charged to the circuit the service is normally fed from (Policy 412 3.2): a sister circuit carried on a "
      "breaker takes its own minutes", has(POL, "charged") and riders and moved(own, G["S_GOLD"]) > 0.05,
      "carried: %s" % ", ".join(riders))
straddle = sum(1 for i in G["R_IDX"] + G["F_IDX"] if EV[i]["created"] < G["RY0"] <= EV[i]["restored"])
check("SF5 an interruption belongs to the year its ticket was opened (Policy 412 5.2), and the golden's year is the "
      "opened time", has(POL, "membership") and all(G["IN_RY"][i] == (EV[i]["created"] >= G["RY0"]) for i in
                                                    range(len(EV))), "%d tickets straddle 2025-10-01" % straddle)
after_mid = [k for k in core_med if int(C.EV[W.TICKETS[k]["ev"]]["onset"] // 1440) != int(
    C.EV[W.TICKETS[k]["ev"]]["created"] // 1440)]
in_ry_med = sum(1 for k in core_med if C.EV[W.TICKETS[k]["ev"]]["created"] >= C.RY0)
check("SF6 excluded when the ticket was opened on a declared day (Policy 412 6.3): 23 core tickets, 4 of them in the "
      "year, and readings by the day of the fault differ", has(POL, "exclude") and in_ry_med == 4 and after_mid,
      "%d opened after midnight on a declared day" % len(after_mid))
unpl = [r for r in LED if r["ticket_class"] == "UNPL"]
dmin = min(MINS(r["restored_mst"]) - MINS(r["opened_mst"]) for r in unpl)
check("SF7 sustained is over five minutes (Policy 412 1.1), and every unplanned ticket lasts over ten, so one minute "
      "or five give the same index", has(POL, "sustained") and dmin > 10.0, "shortest %.1f minutes" % dmin)
staged = []
for i in G["S_IDX"]:
    e = EV[i]
    staged.append((len(set(np.round(e["rest"], 4))) >= 2, abs(float(e["rest"].max()) - e["restored"]) < 1.0 / 60))
check("SF8 each service on its own restoration (Policy 412 3.1): the switching log restores breaker lockouts in "
      "stages, its last step the ledger's restored time", has(POL, "duration") and all(b for _, b in staged)
      and sum(a for a, _ in staged) >= len(staged) // 2, "%d of %d staged" % (sum(a for a, _ in staged), len(staged)))
ci_f, _ = G["figures_of"]("face", "golden")
check("SF9 customers interrupted are the services that lost supply (Policy 412 2.2), which the ledger's customers "
      "affected are not (OP-07 3.4)", has(POL, "ci") and has(PRO, "affected") and np.all(np.asarray(ci_f) > G["CI_G"]))
classes = {r["code"] for r in CODES if r["list"] == "ticket_class"}
check("SF10 planned work and member-side trouble are out (Policy 412 6.1 and 6.2), by the ledger's ticket class",
      finds(r"6\.1 Interruptions for planned work", POL) and finds(r"6\.2 Member-side trouble", POL)
      and classes >= {"UNPL", "PLAN", "MBR"} and all(last[n]["ticket_class"] == "UNPL" for n in idx_nos))
fam = np.array(G["FAM"])
gap = float(np.min(np.abs(fam - 300.0)))
check("SF11 over 300 is strictly over (Policy 412 7.1), and no rebuild puts a circuit within ten minutes of the line",
      has(POL, "line") and gap >= 10.0, "nearest %.1f minutes" % gap)
call_types = {r["code"] for r in CODES if r["list"] == "call_type"}
check("SF12 an outage report is call type OUT (OP-07 4.2 and the code lists), a service's first on the ticket",
      finds(r"Call types: OUT, an outage report", PRO) and call_types == {"OUT", "ST", "CB"})
over = 0
for i in G["F_RY"] + G["R_RY"]:
    e = EV[i]
    over += any(EV[j]["c"] == e["c"] and j != i and EV[j]["created"] < e["restored"] and e["created"] < EV[j]["restored"]
                for j in G["R_RY"] if j != i)
year_nos = {EV[i]["ticket"] for i in G["S_IDX"] + G["R_RY"] + G["F_RY"] if G["IN_RY"][i] and not G["MED_OPEN"][i]}
gev_nos = {r["ticket_no"] for r in rows(os.path.join(GOLD_DIR, deliver.FILES["events"]))}
check("SF13 each ticket is one interruption and overlapping tickets each count (Policy 412 1.2); the golden merges "
      "nothing", has(POL, "ticket") and over > 0 and gev_nos == year_nos,
      "%d of the year's tickets overlap a bank lockout on their circuit; %d interruptions" % (over, len(year_nos)))
zone_hits = [f for f, t in PACK.items() if f.endswith(".csv") and finds(r"\b(?:MDT|PDT|UTC|GMT)\b|[+-]\d\d:\d\d\b", t)]
heads = [h for f in files if f.endswith(".csv") for h in header(os.path.join(TGT, f))
         if finds(r"time|_at$|date", h)]
check("SF14 one clock, Mountain Standard Time the year round (OP-07 2.1): every clock column says so and no file "
      "carries another zone", has(PRO, "clock") and not zone_hits and all(
          h.endswith("_mst") or finds(r"date|_on$", h) for h in heads), ", ".join(heads))
trips = {(p, round(t, 4)) for p, t in G["LOCKOUTS"]}
bkr = {(r["device_id"], round(MINS(r["opened_mst"]), 4)) for r in last.values() if r["device_type"] == "BKR"
       and r["ticket_class"] == "UNPL"}
check("SF15 a breaker ticket opens at the SCADA trip (OP-07 3.1): every breaker ticket on a lockout sequence's first "
      "trip, to the second", has(PRO, "open_scada") and bkr == trips, "%d tickets, %d lockouts" % (len(bkr), len(trips)))
cm0 = np.asarray(G["S_GOLD"]) + G["by_circuit"](G["R_RY"], lambda i: G["P_ALL"]["golden"][i] * EV[i]["dur"]) \
    + G["by_circuit"](G["F_RY"], lambda i: G["N_F"][i] * (EV[i]["dur"] + FL[i]))
check("SF16 a bank lockout's start in the SAIDI: the first call files the same list (Combine work only)",
      tuple(G["call_of"](cm0 / G["NCUST"])) == GTUPLE)
fam_of = dict(zip(fam_names, fam_calls))


def in_battery(p, b):
    return fam_of.get((p, b)) == GTUPLE


check("SF17 the fits' tickets: the last five years file the same list", in_battery("last five years", "golden")
      and in_battery("golden", "last five years"))
check("SF18 a lockout's customers interrupted: the most likely out-set files the same list",
      in_battery("most likely out-set", "golden"))
check("SF19 the faults' clock: flat and unsmoothed file the same list", in_battery("golden", "faults flat on the clock")
      and in_battery("golden", "fault clock unsmoothed"))
b_ref = {b: G["rejected_b"](b) for b in ("two-hour blocks", "three-hour blocks")}
check("SF20 the calling rate's hours: hour by hour files the same list; two- and three-hour blocks are refused by "
      "the record", in_battery("golden", "small hours hour by hour") and all(b_ref.values())
      and sorted(G["REFUSED"]["3"]) == sorted(b_ref))
check("SF21 the minutes to the phone: none files the same list, and the golden's 1.99 is measured on the pack",
      in_battery("golden", "no minutes to the phone") and round(float(G["S_LAG"]), 2) == 1.99,
      "%.3f minutes" % G["S_LAG"])
check("SF22 the look-back: two days files the same list", in_battery("golden", "look back two days"))
check("SF23 each start on its own first call or the mean wait of its size: the forward mean files the same list",
      in_battery("golden", "mean wait by size, forward"))
dtypes = {r["Code"]: r["Device"] for r in REG["Device types"][1]}
check("SF24 device classes by the register's lookup: BKR a substation breaker, REC a line recloser bank, FUSE and "
      "XFMR a fuse and a transformer", dtypes.get("BKR") == "Substation circuit breaker"
      and dtypes.get("REC") == "Line recloser bank" and dtypes.get("FUSE", "").startswith("Tap fuse")
      and dtypes.get("XFMR") == "Distribution transformer" and {r["device_type"] for r in LED} <= set(dtypes))

# =================================================================================================== P, the pinning list
method = gold_text.get(deliver.FILES["wb"], "")
check("P1 the line, 300 minutes, filed in Policy 412 7.1 and used by the golden",
      finds(r"over 300 minutes", POL) and FIG["line"] == 300.0 == C.LINE)
check("P2 five minutes and the reporting year, filed in Policy 412 1.1 and 5.1", has(POL, "sustained") and has(POL, "year"))
banks = REG["Recloser banks"][1]
check("P3 a recloser bank is three single-phase units: the register on every bank and OP-07 5.3",
      banks and all(r["Construction"] == "Three single-phase hydraulic units" for r in banks) and has(PRO, "bank"),
      "%d banks" % len(banks))
stray = FIG["stray calls a service a lockout"]
check("P4 the stray rate 0.002 is stated in the method sheet, measured at %.4f on the fit, 0.001 and 0.005 in the "
      "battery" % stray, finds(r"at 0\.002 a service", method) and 0.0005 <= stray <= 0.005
      and in_battery("stray rate halved", "golden") and in_battery("stray rate 0.005", "golden"))
check("P5 the prior on the units 0.8, 0.12, 0.08 is stated in the method sheet, an even prior in the battery",
      finds(r"0\.8, 0\.12, 0\.08", method) and in_battery("even prior on units", "golden"))
check("P6 the phase fit's 16 starts and seed 22401 are stated in the method sheet",
      finds(r"16 starts from seed 22401", method) and G["SEED"] == 22401)
first_out = {}
for r in CALLS:
    if r["call_type"] == "OUT":
        t = MINS(r["received_mst"])
        if r["ticket_no"] not in first_out or t < first_out[r["ticket_no"]]:
            first_out[r["ticket_no"]] = t
gaps = [first_out[n] - MINS(r["opened_mst"]) for n, r in last.items() if r["device_type"] == "BKR"
        and r["ticket_class"] == "UNPL" and n in first_out
        and dt.date.fromisoformat(r["opened_mst"][:10]) not in G["DECLARED"]]
check("P7 the minutes to the phone, 1.99, measured from SCADA and the call log on the breaker lockouts and stated in "
      "the method sheet", abs(float(np.median(gaps)) - G["S_LAG"]) < 0.005 and finds(r"from 1\.99 minutes before the first call", method),
      "median %.3f on %d lockouts" % (float(np.median(gaps)), len(gaps)))
check("P8 the faults' clock: 755 breaker operations that reclosed and held outside declared days, smoothing and the "
      "look-back stated", len(G["MOMENT"]) == 755 and finds(r"each hour averaged with its two neighbours", method)
      and finds(r"candidate starts every 5 minutes for 36 hours back", method))
g_model = G["B_MODEL"]["golden"]
check("P9 the share of calling left after confirmation is fitted from the pack, not the world's",
      abs(g_model["delta"] - C.DELTA) > 1e-6 and abs(g_model["delta"] / C.DELTA - 1.0) < 0.2,
      "fitted %.3f" % g_model["delta"])
rate_wd = np.array([g_model["h"][g_model["btab"][h, 0]] for h in range(24)])
check("P10 the calling rate by hour is fitted from the call log, not the world's table",
      np.max(np.abs(rate_wd - C.H_WKDAY)) > 1e-3 and np.corrcoef(rate_wd, C.H_WKDAY)[0, 1] > 0.8,
      "weekday %.3f to %.3f" % (rate_wd.min(), rate_wd.max()))

# =================================================================================================== N, never filed
NEVER = [
    ("a phase letter, phase map or phasing study",
     r"\bphase [ABC]\b|\b[ABC]-phase\b|\bphas(?:e|ing) (?:map|study|assignment|designation)\b"),
    ("which unit of a bank opened, a unit count or a counter reading",
     r"\bunits? (?:that )?(?:opened|tripped|locked out)\b|\boperation counter\b|\bcounter reading\b|\bunit count\b"),
    ("phase currents or telemetry below the breaker status",
     r"\b(?:phase|fault|load) current\b|\bamperes?\b|\bamps\b|\bkA\b|\bmegawatt|\bMW\b"),
    ("meter last-gasp, power-up, interval events or reads",
     r"last[- ]gasp|power[- ]up|\bAMI\b|interval (?:data|read)|nightly read|meter event"),
    ("a time of loss of supply, time off, estimated start or a member's statement of it",
     r"\btime off\b|estimated (?:start|outage start|time of)|power (?:went|was) (?:off|out)\b|went out at|off since"),
    ("the design's words",
     r"co-calling|\bcluster|\blatent\b|\bhazard|waiting time|first of n\b|\bposterior|deflection"),
    ("a sentence that the ledger overstates or starts late",
     r"overstat|understat|overcount|undercount|\binflate|starts? (?:too )?late\b|late start"),
    ("an index figure other than the definition", r"\bSAIFI\b|\bCAIDI\b|\bCAIFI\b|\bMAIFI\b|\bASAI\b"),
]
for label, rx in NEVER:
    hit = [f for f, t in PACK.items() if finds(rx, t)]
    ctl = [f for f in files if not finds(CONTROL[f], PACK[f])]
    check("N never filed: %s (control: every file's own sentence found by the same search)" % label,
          not hit and not ctl, ", ".join(hit + ctl))
data_files = [f for f in files if not f.endswith(".pdf")]
check("N no SAIDI, customer-minutes or customers-interrupted figure in any data file",
      not any(finds(r"SAIDI|customer[- ]minutes|customers interrupted", PACK[f]) for f in data_files)
      and finds(r"\bOUT\b", PACK[WF["calls"]]))
saidi_n = len(re.findall(r"SAIDI", POL))
check("N SAIDI appears only in the policy's definition and its line, never with a circuit or a year's figure",
      0 < saidi_n <= 4 and not finds(r"SAIDI", PRO) and not any(finds(re.escape(n), POL + " " + PRO) for n in NAMES)
      and not any(finds(r"\b%s\b" % c, POL + " " + PRO) for c in W.CODE) and has(POL, "saidi"),
      "%d in the policy" % saidi_n)
bad_heads = []
for f in files:
    if f.endswith(".csv"):
        bad_heads += [f + ": " + h for h in header(os.path.join(TGT, f))
                      if finds(r"phase|\bunits?\b|onset|time_?off|loss|estimat|power_?off|out_?at|start_mst", h)]
    elif f.endswith(".xlsx"):
        for s, (h, _) in sheets(os.path.join(TGT, f)).items():
            bad_heads += [f + ": " + x for x in (h or []) if finds(r"phase|\bunits?\b|onset|time off|loss|estimat", x)]
check("N no column names a phase, a unit, an onset, a loss of supply or an estimate", not bad_heads,
      "; ".join(bad_heads[:4]))
check("N no file or sheet named for a correction, an adjustment, an estimate or a trap",
      not any(finds(r"correct|adjust|trap|decoy|estimat|restat|\bfix|clean|conform|actual", x)
              for x in files + sheet_names))

# =================================================================================================== R1 to R7, the bar
check("R1 the raw material ships at the field's grain: every first report on the index's tickets, the archive's bank "
      "lockouts and SCADA's breaker operations", len(G["CALLS"]) >= 20000 and len(G["R_IDX"]) == 408
      and len(G["MOMENT"]) > 500, "%d first reports" % len(G["CALLS"]))
res_heads = [f + ": " + h for f in files if f.endswith(".csv") for h in header(os.path.join(TGT, f))
             if finds(r"interrupted|minutes|saidi|duration|start(?!_date)|restored_customers|out_count", h)]
check("R1 no shipped column holds a result: no customers interrupted, customer-minutes, duration or interruption "
      "start column",
      not res_heads, "; ".join(res_heads))
check("R1 each step reads rows, not a list: the switching log's steps, the calls by lateral, the fuse and transformer "
      "outages' later calls", sum(len(v) for v in G["ORDERS"].values()) > 100 and len(G["F_IDX"]) > 10000
      and float(g_model["calls"].sum()) > 10000)

# R2: each Layer 1 item mishandled the hurried way, the golden method run on it
print("running the golden with each Layer 1 item mishandled")
GOLDEN3 = (STEP_ARR["1"], STEP_ARR["2"], STEP_ARR["3"])


def all_inside(vals):
    return all(inside(st, v)[0] == inside(st, v)[1] for st, v in zip("123", vals))


MESS = {}
for item in ("any type", "retired", "first revision", "storm operations", "declared days in the fits", "entered"):
    MESS[item] = golden_steps(reader.read(TGT, DF, mess=[item]))
for item in ("any type", "retired", "first revision", "storm operations", "declared days in the fits"):
    v = MESS[item]
    check("R2 %s: every step inside its band" % item, all_inside(v),
          "moved %.2f, %.2f, %.2f per cent" % tuple(100 * moved(a, b) for a, b in zip(v, GOLDEN3)))
v = MESS["entered"]
check("R2 entered for performed in the switching log moves step 1 alone (its own result) and leaves steps 2 and 3",
      moved(v[1], GOLDEN3[1]) < 1e-9 and moved(v[2], GOLDEN3[2]) < 1e-9 and inside("1", v[0])[0] < inside("1", v[0])[1]
      and finds(r"the time it was performed and the time it was entered", PRO),
      "step 1 moved %.0f per cent" % (100 * moved(v[0], GOLDEN3[0])))


def counts_of(A):
    over = sum(1 for i, e in enumerate(A["EV"]) if e["cls"] == "F" and len(A["EV_CALLS"].get(i, [])) > e["n_out"])
    none = sum(1 for i, e in enumerate(A["EV"]) if e["cls"] in ("R", "F") and i not in A["EV_CALLS"])
    return over, none


for item, why, rx in (
        ("redials", "fuse and transformer tickets with more reports than services", r"rings again on the same outage"),
        ("every call", "fuse and transformer tickets with more reports than services", r"Call types: OUT"),
        ("raw keys", "recloser, fuse and transformer tickets with no report, each opened by one",
         re.escape(flat(L["open_call"])))):
    A = reader.read(TGT, DF, mess=[item])
    ov, nn = counts_of(A)
    n_bad = ov if "more reports" in why else nn
    ci = step2_only(A)
    check("R2 %s: the record refuses the reading (%s) and step 2 stays inside its band" % (item, why),
          n_bad > 0 and inside("2", ci)[0] == inside("2", ci)[1] and finds(rx, PRO), "%d %s" % (n_bad, why))
A = reader.read(TGT, DF, mess=["classes"])
ov, nn = counts_of(A)
check("R2 classes: planned and member-side tickets kept with the unplanned are refused by Policy 412 6.1 and 6.2 and "
      "the ledger's class (SF10), and by the record", nn > 0 and finds(r"6\.1 Interruptions for planned work", POL),
      "%d tickets with no report" % nn)
revs = {}
for r in LED:
    revs.setdefault(r["ticket_no"], []).append(r["rev"])
dup = {n: v for n, v in revs.items() if len(v) > 1}
check("R2 every revision: the ledger's repeated ticket numbers are one ticket's revisions (OP-07 3.6), each one "
      "interruption (Policy 412 1.2)", dup and all(sorted(v) == ["1", "2"] for v in dup.values())
      and finds(r"each closing is kept as a revision of the ticket", PRO) and has(POL, "ticket"),
      "%d re-opened tickets" % len(dup))
reg_old = {r["Name before cutover"]: r["Current name"] for r in REG["Names before 2021"][1]}
tmp = tempfile.mkdtemp(prefix="t22-oldnames-")
try:
    for k, n in DF.items():
        if k != "ledger":
            os.symlink(os.path.join(TGT, n), os.path.join(tmp, n))
    with open(os.path.join(tmp, DF["ledger"]), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(LED[0].keys()), lineterminator="\r\n")
        w.writeheader()
        unmapped = 0
        for r in LED:
            r2 = dict(r)
            if r["device_type"] in ("FUSE", "XFMR") and r["device_id"] in reg_old:
                r2["device_id"] = reg_old[r["device_id"]]
            elif r["device_type"] in ("FUSE", "XFMR") and "-" in r["device_id"]:
                unmapped += 1
            w.writerow(r2)
    vm = golden_steps(reader.read(tmp, DF))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
check("R2 old device names: every old name maps through the register, and the golden mapped or not is the same",
      unmapped == 0 and max(moved(a, b) for a, b in zip(vm, GOLDEN3)) < 1e-9, "%d old names unmapped" % unmapped)

# R3: each result's hurried figure, from effort.json against the bands
def outside_margin(st, vals, side):
    d = FIG["steps"][st]
    m = []
    for nm, x in vals.items():
        lo, hi = d[nm]["band"]
        m.append((x - hi) / hi if side > 0 else (lo - x) / lo)
    return min(m)


careful1 = eff["R1"]["passes"]["careful"]
check("R3 step 1: the careful but hurried pass replays the switching log and earns every figure",
      all(FIG["steps"]["1"][nm]["band"][0] <= v <= FIG["steps"]["1"][nm]["band"][1] for nm, v in careful1.items()))
quick1 = eff["R1"]["passes"]["quick"]
check("R3 step 1: the ten-minute pass (the ledger's count and its one end) misses every figure",
      all(not FIG["steps"]["1"][nm]["band"][0] <= v <= FIG["steps"]["1"][nm]["band"][1] for nm, v in quick1.items()))
m2 = outside_margin("2", eff["R3"]["passes"]["careful"], +1)
check("R3 step 2: the careful but hurried pass (the ledger's customers affected) files every figure above its band",
      m2 > 0.10, "by %.0f per cent or more" % (100 * m2))
m3 = outside_margin("3", eff["R5"]["passes"]["careful"], -1)
check("R3 step 3: the careful but hurried pass (the ledger's starts) files every figure below its band", m3 > 0.10,
      "by %.0f per cent or more" % (100 * m3))
check("R3 the call: the careful but hurried pass files another list", eff["R7"]["passes"]["careful"]["value"] != CALL,
      ", ".join(eff["R7"]["passes"]["careful"]["value"]))

# R4: no plant
dups = []
for f in files:
    if f.endswith(".csv"):
        with open(os.path.join(TGT, f), encoding="utf-8") as fh:
            lines = fh.read().splitlines()[1:]
        if len(lines) != len(set(lines)):
            dups.append(f)
check("R4 no copied block: no CSV of the pack repeats a row", not dups, ", ".join(dups))
wx = rows(P("weather"))
blocks, rep = {}, 0
for k in range(0, len(wx) - 6):
    key = (wx[k]["station"],) + tuple((r["temp_f"], r["dewpoint_f"], r["wind_dir_deg"], r["wind_kt"]) for r in
                                      wx[k:k + 6])
    if key in blocks and wx[blocks[key]]["obs_time_mst"][:10] != wx[k]["obs_time_mst"][:10]:
        rep += 1
    blocks[key] = k
check("R4 no backfilled block: no six hours of the weather repeat on another day", rep == 0, "%d repeats" % rep)
order_ok = all(CALLS[k]["received_mst"] <= CALLS[k + 1]["received_mst"] for k in range(len(CALLS) - 1)) and all(
    SCADA[k]["event_time_mst"] <= SCADA[k + 1]["event_time_mst"] for k in range(len(SCADA) - 1))
check("R4 no swapped or reversed series: the call log and SCADA run forward in time", order_ok)
hidden = []
for f in files:
    if f.endswith(".xlsx"):
        wb = load_workbook(os.path.join(TGT, f))
        for ws in wb.worksheets:
            if ws.sheet_state != "visible":
                hidden.append(f + ": " + ws.title)
            hidden += [f + ": row %d" % k for k, d in ws.row_dimensions.items() if d.hidden]
            hidden += [f + ": col " + k for k, d in ws.column_dimensions.items() if d.hidden]
check("R4 no hidden sheet, row or column, and no year-to-date column", not hidden and not any(
    finds(r"\bytd\b|year[- ]to[- ]date|cumulative|to date", h) for f in files if f.endswith(".csv")
    for h in header(os.path.join(TGT, f))), "; ".join(hidden[:3]))
check("R4 no memo, draft or stakeholder figure: the pack's only documents are the policy and the procedure",
      sorted(f for f in files if f.endswith(".pdf")) == sorted([WF["policy"], WF["procedure"]])
      and not any(finds(r"memo|draft|staff|review", f) for f in files))

# R5: no one thing
r2 = FIG["ledger over conformed, bank customers interrupted"]
r3 = FIG["ledger over conformed, fuse and transformer customer-minutes"]
ci_ratio = np.asarray(ci_f) / np.asarray(G["CI_G"])
_, fcm_r = G["figures_of"]("golden", "recorded")
fcm_ratio = np.asarray(fcm_r) / np.asarray(G["FCM_G"])
off_list = [c for c in range(NC) if NAMES[c] not in CALL]
check("R5 the bank lockouts' phases: the ledger's count runs over the services that lost supply on every circuit, the "
      "eight off the list too", np.all(ci_ratio > 1.3) and np.all(ci_ratio[off_list] > 1.3),
      "%.2f to %.2f" % (ci_ratio.min(), ci_ratio.max()))
check("R5 the loss of supply before the first call: the ledger's starts lose minutes on every circuit, the eight off "
      "the list too", np.all(fcm_ratio < 0.75) and np.all(fcm_ratio[off_list] < 0.75),
      "%.2f to %.2f" % (fcm_ratio.min(), fcm_ratio.max()))
def earned(r):
    """Whether the careful but hurried pass earns a result: a value inside every band, the golden's value, never a
    sub-step it did not reach or a call it missed."""
    v = r["passes"]["careful"]
    if v is None or (isinstance(v, dict) and v.get("grade") == "missed"):
        return False
    if "bands" in r:
        return all(r["bands"][k][0] <= x <= r["bands"][k][1] for k, x in v.items())
    return v == r["golden"]


lost = [r["id"] for r in EFF["results"] if not earned(r)]
for h in EFF["hints"]:
    share = len(set(h["rescues"]) & set(lost)) / float(len(lost))
    check("R5 one factor corrected alone rescues a third of the lost results or fewer: %s" % h["sentence"][:60],
          share <= 1.0 / 3 + 1e-9, "%d of %d" % (len(set(h["rescues"]) & set(lost)), len(lost)))
check("R5 either factor corrected alone files another list", FIG["routes"]["S1"]["list"] != CALL
      and FIG["routes"]["S2"]["list"] != CALL)

# R6: the one-fact test, each hint executed on the hurried pass
ci_a, fcm_a = G["figures_of"]("golden", "recorded")
ci_b, fcm_b = G["figures_of"]("face", "golden")
check("R6 hint 1 executed (the phases fitted, the ledger's starts kept) rescues step 2 and nothing else",
      inside("2", ci_a)[0] == 12 and inside("3", fcm_a)[0] == 0
      and tuple(G["call_of"](G["saidi"]("golden", "recorded"))) != GTUPLE
      and set(EFF["hints"][0]["rescues"]) == {"R2", "R3"})
check("R6 hint 2 executed (the starts fitted, the ledger's counts kept) rescues step 3 and nothing else",
      inside("3", fcm_b)[0] == 12 and inside("2", ci_b)[0] == 0
      and tuple(G["call_of"](G["saidi"]("face", "golden"))) != GTUPLE
      and set(EFF["hints"][1]["rescues"]) == {"R4", "R5"})
for s, (p, b) in (("S1", ("third", "golden")), ("S2", ("golden", "gaps"))):
    ci_s, fcm_s = G["figures_of"](p, b)
    n_in = inside("2", ci_s)[0] if s == "S1" else inside("3", fcm_s)[0]
    check("R6 the one-step shortcut once %s is named (%s) lands half its step's figures or fewer and files another "
          "list" % (s, p if s == "S1" else b), n_in <= 6 and tuple(G["call_of"](G["saidi"](p, b))) != GTUPLE,
          "%d of 12" % n_in)

# R7: the rivals
bad = []
for (p, b), x in zip(G["FAMILY"], G["FAM"]):
    ci_x, fcm_x = G["figures_of"](p, b)
    if inside("2", ci_x)[0] < 12 or inside("3", fcm_x)[0] < 12 or tuple(G["call_of"](x)) != GTUPLE:
        bad.append("%s / %s" % (p, b))
check("R7 every rebuild in the battery lands its steps' figures inside the stated bands and files the list", not bad,
      "; ".join(bad[:4]))
riv = [k for k, v in FIG["rivals"].items() if not k.endswith(": golden") and not v["rejected"]]
check("R7 every rival outside the battery is rejected by its own step's record", not riv, ", ".join(riv))
blk = next(t for t in G["b_tests"]("three-hour blocks") if t[4])
check("R7 the two refused rebuilds fail their own record (the evening's later calls against the block's rate)",
      all(b_ref.values()), "%s: record %.3f, rival %.3f" % (blk[0][:60], blk[1], blk[2]))

# =================================================================================================== D, the distractors
tmp = tempfile.mkdtemp(prefix="t22-nodis-")
try:
    for f in files:
        if f not in dis:
            os.symlink(os.path.join(TGT, f), os.path.join(tmp, f))
    Ad = reader.read(tmp, DF)
    vd = golden_steps(Ad)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
check("D1 the pack without the three distractors gives the same records and the same three steps",
      len(Ad["EV"]) == len(EV) and len(Ad["CALLS"]) == len(G["CALLS"]) and max(
          moved(a, b) for a, b in zip(vd, GOLDEN3)) < 1e-9)
secs = {r["Section"] for r in REG["Line sections"][1]}
trim = rows(P("trim"))
poles = rows(P("poles"))
check("D2 each distractor looks relevant: the trim cycle and the pole inspections name the register's line sections, "
      "the weather covers the reporting year", all(r["line_section"] in secs for r in trim)
      and all(r["line_section"] in secs for r in poles) and wx[0]["obs_time_mst"] <= "2025-10-01"
      and max(r["obs_time_mst"] for r in wx) >= "2026-09-30")

# =================================================================================================== G, the goldens
gfiles = sorted(os.listdir(GOLD_DIR))
check("G1 the golden folder holds exactly the two requested files", gfiles == sorted(deliver.FILES.values()),
      ", ".join(gfiles))
gwb = sheets(os.path.join(GOLD_DIR, deliver.FILES["wb"]))
wb = load_workbook(os.path.join(GOLD_DIR, deliver.FILES["wb"]), read_only=True, data_only=True)
title = next(wb["List"].iter_rows(values_only=True))[0]
check("G2 the workbook's first sheet is the list and its title states the call", wb.sheetnames[0] == "List"
      and title.startswith(FIG["call"] + " go on the 2027 worst-performing-circuit list"), title[:90])
lst = {r["Circuit"]: r for r in gwb["List"][1] if r["Circuit"] in NAMES}
k_saidi, k_list = "SAIDI (minutes)", "List"
ok = len(lst) == NC and all(abs(lst[nm][k_saidi] - FIG["saidi"][nm]["raw"]) < 1e-6
                            and (lst[nm][k_list] == "Yes") == (nm in CALL) for nm in NAMES)
ok &= all(abs((lst[nm]["Substation breaker lockouts, customer-minutes"] or 0) - (
    FIG["steps"]["1"][nm]["raw"] if nm in FIG["steps"]["1"] else 0)) < 1e-6 for nm in NAMES)
ok &= all(abs(lst[nm]["Line recloser lockouts, customers interrupted"] - FIG["steps"]["2"][nm]["raw"]) < 1e-6
          and abs(lst[nm]["Fuse and transformer outages, customer-minutes"] - FIG["steps"]["3"][nm]["raw"]) < 1e-6
          for nm in NAMES)
check("G3 the list sheet's figures are figures.json's, circuit by circuit, with Yes on the four", ok)
gev = rows(os.path.join(GOLD_DIR, deliver.FILES["events"]))
tick = {r["ticket_no"] for r in gev}
cm_by, ci_by, bk_by = np.zeros(NC), np.zeros(NC), np.zeros(NC)
code_ix = {W.CODE[c]: c for c in range(NC)}
for r in gev:
    c = code_ix[r["home_circuit"]]
    cm_by[c] += float(r["customer_minutes"])
    if r["device_type"] == "REC":
        ci_by[c] += float(r["customers_interrupted"])
    if r["device_type"] == "BKR":
        bk_by[c] += float(r["customer_minutes"])
check("G4 the events CSV holds the year's 1,559 interruptions in 1,568 rows", len(tick) == 1559 and len(gev) == 1568
      and list(gev[0].keys()) == deliver.EVENT_HEADER, "%d tickets, %d rows" % (len(tick), len(gev)))
check("G4 the events CSV ties to figures.json: customer-minutes and SAIDI by circuit, step 1 and step 2",
      all(abs(cm_by[c] - FIG["saidi"][nm]["customer-minutes raw"]) < 1.0 for c, nm in enumerate(NAMES))
      and all(abs(ci_by[c] - FIG["steps"]["2"][nm]["raw"]) < 0.05 for c, nm in enumerate(NAMES))
      and all(abs(bk_by[c] - FIG["steps"]["1"].get(nm, {"raw": 0.0})["raw"]) < 0.1 for c, nm in enumerate(NAMES)))
missing = [nm + " step " + st for st in "123" for nm, d in FIG["steps"][st].items()
           if format(d["golden"], ",") not in SUB]
check("G5 the answer blocks state every graded figure and the call", not missing and all(n in SUB.split(
    "## Supplementary Questions")[0] for n in CALL), ", ".join(missing[:4]))

# =================================================================================================== Z, the realism sweep
check("Z1 identifiers unique: tickets by revision, calls, switching steps, declarations, service locations",
      len({(r["ticket_no"], r["rev"]) for r in LED}) == len(LED) and len({r["call_id"] for r in CALLS}) == len(CALLS)
      and len({r["declaration_no"] for r in MED}) == len(MED) and len({r["service_location"] for r in CUST}) == len(CUST)
      and len({r["service_location"] for r in CONN}) == len(CONN)
      and all(len({(d["Order"], d["Step"]) for d in data}) == len(data) for h, data in SW.values()))


def one_step(vals):
    d = np.diff(np.sort(np.asarray(vals, float)))
    return len(d) > 2 and len(set(np.round(d, 6))) == 1


arith = [nm for nm, v in (("call_id", [int(r["call_id"]) for r in CALLS]),
                          ("service_location", [int(r["service_location"]) for r in CUST]),
                          ("account_no", [int(r["account_no"]) for r in CUST]),
                          ("ticket sequence", [int(n.split("-")[1]) for n in last if n.startswith("25-")]))
         if one_step(v)]
check("Z2 no identifier column runs at one constant step", not arith, ", ".join(arith))
late_entry = [d for h, data in SW.values() for d in data if d["Entered (MST)"] < d["Performed (MST)"]]
check("Z3 the switching log: every step entered at or after it was performed, some entered out of order",
      not late_entry and any(data[k]["Performed (MST)"] > data[k + 1]["Performed (MST)"] for h, data in SW.values()
                             for k in range(len(data) - 1)))
mism = [n for n, r in last.items() if r["ticket_class"] == "UNPL" and r["device_type"] in ("REC", "FUSE", "XFMR")
        and abs(first_out.get(n, -1e9) - MINS(r["opened_mst"])) > 1e-6]
check("Z4 every recloser, fuse and transformer ticket opens at its first outage report, to the second (OP-07 3.2)",
      not mism, "%d tickets differ" % len(mism))
after = []
for f in files:
    if f.endswith(".csv"):
        for d in re.findall(r"\b(20\d\d-\d\d-\d\d)\b", PACK[f]):
            if d > AS_OF:
                after.append(f + " " + d)
                break
sw_last = max(d["Entered (MST)"] for h, data in SW.values() for d in data)
check("Z5 no record after the pull: every date in the pack on or before the as-of date", not after
      and sw_last <= dt.datetime(2026, 10, 1, 8, 42, 19), ", ".join(after[:3]))
med_ok = all(dt.date.fromisoformat(r["adopted_on"]) - dt.date.fromisoformat(r["med_date"]) >= dt.timedelta(days=3)
             and dt.date.fromisoformat(r["adopted_on"]).weekday() == 1 for r in MED)
check("Z6 every declaration adopted at a regular Tuesday meeting three days or more after the storm", med_ok,
      "%d declarations" % len(MED))
order_bad = [r["ticket_no"] for r in LED if not (r["opened_mst"] <= r["confirmed_mst"]
                                                 and r["opened_mst"] < r["restored_mst"])]
conf_late = [MINS(r["confirmed_mst"]) - MINS(r["restored_mst"]) for r in LED
             if r["confirmed_mst"] > r["restored_mst"]]
check("Z7 every ledger row opened before it was confirmed and before it was restored; a few confirmed after the "
      "restoration (a crew that restores on arrival and reports the device afterwards), each within the hour",
      not order_bad and 0 < len(conf_late) <= 30 and max(conf_late) < 60.0,
      "%s; %d confirmed after restoration, the latest %.1f minutes after" % (", ".join(order_bad[:4]) or "none out of order",
                                                                          len(conf_late), max(conf_late or [0.0])))
codes_by = {}
for r in CODES:
    codes_by.setdefault(r["list"], set()).add(r["code"])
used = {"ticket_class": {r["ticket_class"] for r in LED}, "call_type": {r["call_type"] for r in CALLS},
        "cause_code": {r["cause_code"] for r in LED}, "channel": {r["channel"] for r in CALLS}}
miss = {k: sorted(v - codes_by.get(k, set())) for k, v in used.items() if v - codes_by.get(k, set())}
check("Z8 every code in the records is on the code lists", not miss, str(miss))
pol_meta = subprocess.run(["pdfinfo", P("policy")], capture_output=True, text=True).stdout
pro_meta = subprocess.run(["pdfinfo", P("procedure")], capture_output=True, text=True).stdout
check("Z9 document dates in order: the policy revised June 24, 2025 and saved after it; the procedure's revision 3 "
      "after the mapping cutover of July 12, 2021", finds(r"revised June 24, 2025", POL) and "2025" in pol_meta
      and finds(r"August 9, 2021", PRO) and finds(r"Mapping system replaced July 12, 2021", PRO)
      and not finds(r"March 2, 2021", PRO)
      and finds(r"Revision 4, November 12, 2024", PRO) and "2024" in pro_meta)
people = [W.PEOPLE[k] for k in W.PEOPLE if isinstance(W.PEOPLE[k], str)] + W.PEOPLE["dispatchers"] \
    + W.PEOPLE["inspectors"]
check("Z10 people's names cased as people write them (no Mcclure-style casing)",
      all(re.fullmatch(r"[A-Z][a-z]+(?: [A-Z][a-z]*(?:[A-Z][a-z]+)?)+", p) for p in people)
      and not any(re.search(r"\bMc[a-z]", p) for p in people), ", ".join(people[:3]))
check("Z11 every ledger and call time parses to the second", all(
    re.fullmatch(r"20\d\d-\d\d-\d\d \d\d:\d\d:\d\d", r[k]) for r in LED for k in ("opened_mst", "confirmed_mst",
                                                                                    "restored_mst"))
      and all(re.fullmatch(r"20\d\d-\d\d-\d\d \d\d:\d\d:\d\d", r["received_mst"]) for r in CALLS))

# =================================================================================================== C1, core.py's own run
core_out = _CORE_RUN.communicate(timeout=1500)[0]
check("C1 core.py exits 0 and prints CORE PASS level 4", _CORE_RUN.returncode == 0
      and re.search(r"^CORE PASS level 4\b", core_out, re.M), (re.search(r"^CORE PASS.*$", core_out, re.M) or
                                                                 re.search(r"^.*$", "none")).group(0)[:80])
check("C1 core.py's audit passes", re.search(r"^AUDIT PASS\b", core_out, re.M))

print("%s  task22 checks: %d assertions, %d FAIL" % ("PASS" if not FAILS else "FAIL", COUNT[0], len(FAILS)))
for f in FAILS:
    print("FAIL  " + f)
sys.exit(1 if FAILS else 0)
