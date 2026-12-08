"""The two golden deliverables the prompt asks for: the conformed outage events for the reporting year (a CSV for the
reliability database) and the circuit reliability workbook (the list first, with every circuit's three asked figures,
then the schedule by device class, the outage system's own basis beside the conformed one, the rebuilds, the checks
and the method). The events are conformed from the cut pack with core.py's estimators (reader.py); every workbook
figure comes from figures.json, and the events' totals are held to it.

    python3 task22/generator/deliver.py            -> writes task22/golden/
    python3 task22/generator/deliver.py --zip      -> and cuts task22/golden.zip from it
"""
import csv
import datetime as dt
import json
import os
import re
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
FILES = {"events": "outage_events_conformed_ry2026.csv", "wb": "circuit_reliability_ry2026.xlsx"}
ORG = "Dos Cabezas Electric Cooperative"
AUTHOR = "James Reeves"
T0 = dt.datetime(2019, 10, 1)
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="31556E")
PICK = PatternFill("solid", fgColor="F8DDB4")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
EVENT_HEADER = ["ticket_no", "device_type", "device_id", "device_circuit", "home_circuit", "restoration_step",
                "ledger_opened_mst", "ledger_customers_affected", "interruption_start_mst", "restored_mst",
                "duration_min", "customers_interrupted", "customer_minutes", "start_basis", "count_basis"]
CLASS = {"BKR": "Substation breaker", "REC": "Line recloser bank", "FUSE": "Tap fuse", "XFMR": "Transformer"}


def stamp(m):
    """minutes from the archive's start to the dispatcher's clock, to the second"""
    return (T0 + dt.timedelta(seconds=round(m * 60.0))).strftime("%Y-%m-%d %H:%M:%S")


def conform(G):
    """The year's interruptions conformed: rows of the events file, and the customer-minutes by home circuit."""
    EV, NAMES, CODES, NC = G["EV"], G["NAMES"], G["CODES"], G["NC"]
    H_C, last = G["H_C"], G["TICKETS_LAST"]
    rl = G["r_lag"]("golden", "golden")
    fl = G["F_LAG"]["golden"]
    ci = G["P_ALL"]["golden"]
    out = []
    cm = {k: np.zeros(NC) for k in ("BKR", "REC", "FUSE", "XFMR")}
    ci_tot = {k: np.zeros(NC) for k in ("BKR", "REC", "FUSE", "XFMR")}
    n_int = {k: np.zeros(NC, int) for k in ("BKR", "REC", "FUSE", "XFMR")}
    for i in sorted([i for i in G["S_IDX"] if G["IN_RY"][i]] + list(G["R_RY"]) + list(G["F_RY"]),
                    key=lambda i: EV[i]["ticket"]):
        e = EV[i]
        r = last[e["ticket"]]
        typ = r["device_type"]
        base = [e["ticket"], typ, r["device_id"], r["circuit"]]
        led = [r["opened_mst"], int(r["customers_affected"])]
        if typ == "BKR":
            steps = sorted(set(e["rest"].tolist()))
            for k, t in enumerate(steps, 1):
                at = e["rest"] == t
                for c in sorted(set(H_C[e["hh"][at]].tolist())):
                    n = int((H_C[e["hh"][at]] == c).sum())
                    d = t - e["onset"]
                    out.append(base + [CODES[c], k] + led + [stamp(e["onset"]), stamp(t), d, float(n), n * d,
                                                             "SCADA trip", "switching log"])
                    cm["BKR"][c] += n * d
                    ci_tot["BKR"][c] += n
            for c in sorted(set(H_C[e["hh"]].tolist())):
                n_int["BKR"][c] += 1
        else:
            lag = rl[i] if typ == "REC" else fl[i]
            n = ci[i] if typ == "REC" else G["N_F"][i]
            d = e["dur"] + lag
            out.append(base + [r["circuit"], 1] + led + [stamp(e["created"] - lag), stamp(e["restored"]), d, n, n * d,
                                                         "estimated before first call",
                                                         "estimated from calls by lateral" if typ == "REC"
                                                         else "connectivity model"])
            cm[typ][e["c"]] += n * d
            ci_tot[typ][e["c"]] += n
            n_int[typ][e["c"]] += 1
    return out, cm, ci_tot, n_int


def write_events(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(EVENT_HEADER)
        for r in rows:
            w.writerow(r[:10] + ["%.3f" % r[10], "%.3f" % r[11], "%.3f" % r[12]] + r[13:])


# the readings by name, as the Rebuilds and Checks sheets show them
READING = {
    "golden": "as conformed",
    "face": "the ledger's count: every service behind the bank",
    "third": "a third of the bank's count",
    "callers": "the services on the laterals a call came from",
    "grossup": "the calling laterals, each over its chance of a call",
    "calls over share": "first calls over one calling share",
    "calls over share by block": "first calls over the calling share of their hours",
    "calls floored": "first calls over the calling share of their hours, no fewer than the calling laterals",
    "calls to thirds": "the third of the bank's count nearest the calls",
    "recorded": "the ledger's opened time, the first call",
    "scada": "the first call less the minutes a call takes after a SCADA trip",
    "gaps": "one mean gap between the device's own calls before the first",
    "const": "one calling rate at every hour",
    "nodefl": "the calling rate unchanged once the outage is confirmed",
    "scal": "the calling rate fitted where SCADA timed the trip",
}


def reading(nm):
    if nm in READING:
        return READING[nm]
    m = re.fullmatch(r"cut (\d+)-(\d+) from (\d+)", nm)
    if m:
        a, b, h = (int(x) for x in m.groups())
        return "first calls from %02d:00 to %02d:00 dated back to %02d:00" % (a, b, h)
    m = re.fullmatch(r"rate at the call's hour, cap (\d+)h", nm)
    if m:
        return "the wait at the first call's hour's calling rate, capped at %s hours" % m.group(1)
    return nm


def _hdr(ws, row, values, widths=None, height=40):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[_col(j + 1)].width = w


def _col(j):
    s = ""
    while j:
        j, r = divmod(j - 1, 26)
        s = chr(65 + r) + s
    return s


def _row(ws, row, values, fmts=None, font=BODY, fill=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fill is not None:
            c.fill = fill
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = NOTE


def _note(ws, row, text):
    ws.cell(row=row, column=1, value=text).font = NOTE


def workbook(F, cm, ci_tot, n_int, path):
    names = F["circuits"]
    S, SA = F["steps"], F["saidi"]
    code = F["codes"]
    idx = {n: k for k, n in enumerate(names)}
    order = sorted(names, key=lambda n: -SA[n]["raw"])
    raw = lambda st, n: S[st][n]["raw"] if n in S[st] else 0.0
    wb = Workbook()

    # ------------------------------------------------------------------ the list
    ws = wb.active
    ws.title = "List"
    _title(ws, "%s go on the 2027 worst-performing-circuit list. The outage system's figures would list %s instead "
               "of %s." % (F["call"], F["rejected"], F["missed by the ledger"]),
           "SAIDI for the reporting year 1 October 2025 to 30 September 2026, outside declared major event days, "
           "against Board Policy 412's 300 minutes. Customers are the active services normally fed from each circuit "
           "on 30 September 2026. Engineering, %s." % ORG)
    hdr = ["Circuit", "Code", "Customers", "Substation breaker lockouts, customer-minutes",
           "Line recloser lockouts, customers interrupted", "Line recloser lockouts, customer-minutes",
           "Fuse and transformer outages, customer-minutes", "Customer-minutes, all", "SAIDI (minutes)",
           "Policy 412 line (minutes)", "List"]
    _hdr(ws, 4, hdr, [16, 7, 10, 15, 14, 14, 15, 14, 10, 10, 8], 54)
    ws.freeze_panes = "B5"
    for r, n in enumerate(order, 5):
        on = n in F["call list"]
        _row(ws, r, [n, code[n], F["customers"][n], raw("1", n), raw("2", n), SA[n]["bank customer-minutes raw"],
                     raw("3", n), SA[n]["customer-minutes raw"], SA[n]["raw"], F["line"], "Yes" if on else "No"],
             [None, None, "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "0.0", "0", None],
             BOLD if on else BODY, PICK if on else None)
    tr = 5 + len(order)
    tot = lambda f: sum(f(n) for n in names)
    _row(ws, tr, ["System", None, F["customers in all"], tot(lambda n: raw("1", n)), tot(lambda n: raw("2", n)),
                  tot(lambda n: SA[n]["bank customer-minutes raw"]), tot(lambda n: raw("3", n)),
                  tot(lambda n: SA[n]["customer-minutes raw"]),
                  tot(lambda n: SA[n]["customer-minutes raw"]) / F["customers in all"], F["line"], None],
         [None, None, "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "#,##0", "0.0", "0", None], BOLD)
    _note(ws, tr + 2, "SAIDI is each circuit's customer-minutes over its customers. A breaker lockout's minutes run "
                      "from the SCADA trip to each section's restoration in the switching log and are charged to the "
                      "circuit the service is normally fed from (Policy 412, section 3).")
    _note(ws, tr + 3, "A recloser bank opens phase by phase: its customers interrupted are the services on the phases "
                      "whose units opened, from who called together across the archive, and its minutes and every fuse "
                      "and transformer outage's run from the loss of supply, before the first call.")
    _note(ws, tr + 4, "Across this build and %d rebuilds of the two estimates the list does not change: the listed "
                      "circuits stay at %.1f minutes or more and the others at %.1f or less." % (
                          F["variants"] - 1, F["nearest approach"]["listed"], F["nearest approach"]["unlisted"]))
    ch = BarChart()
    ch.title = "SAIDI by circuit, reporting year 2025-26 (minutes)"
    ch.height, ch.width = 9.5, 18.0
    ch.add_data(Reference(ws, min_col=9, min_row=4, max_row=4 + len(order)), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=4 + len(order)))
    ch.y_axis.title = "Minutes"
    ch.y_axis.majorGridlines = None
    ln = LineChart()
    ln.add_data(Reference(ws, min_col=10, min_row=4, max_row=4 + len(order)), titles_from_data=True)
    ln.series[0].graphicalProperties.line.solidFill = "C00000"
    ln.series[0].graphicalProperties.line.width = 22000
    ln.series[0].smooth = False
    ch += ln
    ch.legend.position = "b"
    ws.add_chart(ch, "M4")

    # ------------------------------------------------------------------ by device class
    ws = wb.create_sheet("By device class")
    _title(ws, "Fuse and transformer outages carry most of every circuit's customer-minutes; recloser lockouts most "
               "of its customers interrupted", "Interruptions in the reporting year outside declared major event days, "
                                               "by the device that opened. Customer-minutes from the loss of supply.")
    hdr = ["Circuit"]
    for k in ("BKR", "REC", "FUSE", "XFMR"):
        hdr += ["%s: interruptions" % CLASS[k], "%s: customers interrupted" % CLASS[k],
                "%s: customer-minutes" % CLASS[k]]
    _hdr(ws, 4, hdr, [16] + [12] * 12, 66)
    ws.freeze_panes = "B5"
    for r, n in enumerate(names, 5):
        c = idx[n]
        vals = [n]
        for k in ("BKR", "REC", "FUSE", "XFMR"):
            vals += [int(n_int[k][c]), float(ci_tot[k][c]), float(cm[k][c])]
        _row(ws, r, vals, [None] + ["#,##0", "#,##0", "#,##0"] * 4)
    tr = 5 + len(names)
    vals = ["System"]
    for k in ("BKR", "REC", "FUSE", "XFMR"):
        vals += [int(n_int[k].sum()), float(ci_tot[k].sum()), float(cm[k].sum())]
    _row(ws, tr, vals, [None] + ["#,##0", "#,##0", "#,##0"] * 4, BOLD)
    _note(ws, tr + 2, "A breaker lockout counts once on each circuit whose services it took off, including a sister "
                      "circuit carried on the breaker for station work. Recloser lockouts' customers interrupted are "
                      "expected values; the bank's own figure in the outage ledger counts every service behind it.")
    _note(ws, tr + 3, "Row by row in %s." % FILES["events"])

    # ------------------------------------------------------------------ the outage system's basis
    ws = wb.create_sheet("Ledger basis")
    led = F["routes"]["reflex"]
    _title(ws, "Read as the outage ledger records them, the year would list %s" % (", ".join(F["ledger list"])),
           "The ledger's customers affected and opened times against the conformed figures. The switching log is "
           "replayed for the breaker lockouts on both bases; the ledger alone, with one count and one end a lockout, "
           "is the last column pair.")
    hdr = ["Circuit", "Recloser lockouts, customers interrupted (ledger)", "Recloser lockouts, customers interrupted",
           "Fuse and transformer, customer-minutes (ledger opened times)", "Fuse and transformer, customer-minutes",
           "SAIDI (ledger)", "SAIDI", "Breaker lockouts, customer-minutes (ledger alone)",
           "SAIDI (ledger alone)"]
    _hdr(ws, 4, hdr, [16, 14, 14, 16, 14, 10, 10, 16, 11], 66)
    ws.freeze_panes = "B5"
    for r, n in enumerate(names, 5):
        on_l, on_g = n in F["ledger list"], n in F["call list"]
        _row(ws, r, [n, S["2"][n]["ledger"], raw("2", n), S["3"][n]["ledger"], raw("3", n), led["saidi"][n], SA[n]["raw"],
                     F["breaker ledger, all circuits"].get(n, 0), SA[n]["direct"]],
             [None, "#,##0", "#,##0", "#,##0", "#,##0", "0.0", "0.0", "#,##0", "0.0"], BOLD if on_l != on_g else BODY)
    tr = 5 + len(names)
    lo2, hi2 = F["ledger over conformed, bank customers interrupted"]
    lo3, hi3 = F["ledger over conformed, fuse and transformer customer-minutes"]
    _note(ws, tr + 1, "The ledger's customers affected on a recloser lockout is every service behind the bank: %.2f to "
                      "%.2f times the services on the phases that opened, by circuit." % (lo2, hi2))
    _note(ws, tr + 2, "Its opened time on a fuse or transformer outage is the first member call: its customer-minutes "
                      "are %.2f to %.2f of the conformed figure, by circuit." % (lo3, hi3))
    _note(ws, tr + 3, "Bold: a circuit whose listing the ledger's basis changes.")

    # ------------------------------------------------------------------ the rebuilds
    ws = wb.create_sheet("Rebuilds")
    _title(ws, "Every rebuild of the two estimates the records admit lists the same four circuits",
           "SAIDI (minutes) by circuit under each convention of the recloser fit and the calling model. The first row "
           "is the conformed figure.")
    hdr = ["Recloser lockouts", "Fuse and transformer starts"] + names + ["List"]
    _hdr(ws, 4, hdr, [26, 30] + [9] * len(names) + [44], 54)
    ws.freeze_panes = "C5"
    r = 5
    for row in F["battery"]["rows"]:
        _row(ws, r, [reading(row["step 2"]), reading(row["step 3"])] + [row["saidi"][n] for n in names]
             + [", ".join(row["list"])],
             [None, None] + ["0.0"] * len(names) + [None])
        r += 1
    r += 1
    ws.cell(row=r, column=1, value="Each step left on the outage ledger's own figure, alone and in pairs").font = BOLD
    r += 1
    _hdr(ws, r, ["Left on the ledger", ""] + names + ["List"], None, 30)
    r += 1
    for k, v in F["steps left out"].items():
        _row(ws, r, [k, ""] + [v["saidi"][n] for n in names] + [", ".join(v["list"])],
             [None, None] + ["0.0"] * len(names) + [None])
        r += 1
    _note(ws, r + 1, "Refused by their own records and left out of the rebuilds: %s (recloser lockouts); %s (fuse and "
                     "transformer starts)." % (", ".join(F["refused"]["2"]) or "none", ", ".join(F["refused"]["3"]) or "none"))

    # ------------------------------------------------------------------ the checks
    ws = wb.create_sheet("Checks")
    _title(ws, "Each estimate holds against its own record; the ledger's readings and the one-step corrections do not",
           "Statistics computed on the files, none of them the year's SAIDI. A reading is refused when the record "
           "misses it by four standard errors and by three points of a share or a fifth of a rate, or when its "
           "figure breaks a limit below.")
    hdr = ["Step", "Reading", "Statistic", "Record or limit", "Reading's value", "z", "Refused"]
    _hdr(ws, 4, hdr, [9, 30, 70, 12, 12, 8, 9], 30)
    ws.freeze_panes = "A5"
    r = 5
    for key, v in F["rivals"].items():
        st, nm = key.split(": ", 1)
        for t in v["tests"]:
            _row(ws, r, [st.replace("step", "Step"), reading(nm), t["statistic"], t["record"], t["rival"], t["z"],
                         "Yes" if t["rejects"] else "No"], [None, None, None, "0.000", "0.000", "0.0", None],
                 BOLD if nm == "golden" else BODY)
            r += 1
    _note(ws, r + 1, "'As conformed' is the estimate the list rests on. Laterals of three to ten services dark 90 "
                     "minutes or more behind a SCADA-timed lockout: {:,}.".format(
                         F["tests"]["small laterals inside 90 minutes"]["laterals"]))

    # ------------------------------------------------------------------ the method
    ws = wb.create_sheet("Method")
    cv = F["conventions"]
    _title(ws, "How the year's interruptions were conformed", "As of 30 September 2026. Files from the outage "
                                                               "system, SCADA, dispatch and engineering, pulled 1 and 2 October 2026.")
    lines = [
        ("Index", "Board Policy 412: unplanned interruptions over five minutes, each ticket one interruption, tickets "
                  "opened on a declared major event day out, membership in the year by the ticket's opened time; SAIDI "
                  "over 300 minutes lists the circuit."),
        ("Customers", "Active services on 30 September 2026 by the circuit that normally feeds them (%s in all); "
                      "retired and pending locations are not customers." % format(F["customers in all"], ",")),
        ("Tickets", "Each ticket at its last revision; planned and member-side tickets out; %s tickets in the index "
                    "across the archive, %s of them in the reporting year." % (
                        format(F["assembly"]["tickets in the index and the fits"], ","),
                        format(F["assembly"]["breaker tickets in the reporting year"]
                               + F["assembly"]["bank tickets in the reporting year"]
                               + F["assembly"]["fuse and transformer tickets in the reporting year"], ","))),
        ("Calls", "A service's first outage report on a ticket (call type OUT), the service location without its "
                  "substation prefix; callbacks, status inquiries and repeat reports out."),
        ("Breaker lockouts", "Every service from the SCADA trip to the performed time of the switching step that "
                             "restored its line section, charged to its normal circuit."),
        ("Recloser lockouts", "Each circuit's laterals behind its banks put in three classes and each lockout given the "
                              "units that opened, by likelihood on the calls of every lockout in the archive (a lateral "
                              "that was out calls at the lockout's own rate, one that was not at %s a service; prior on "
                              "one, two and three units %s, each split evenly over its sets of units). %d starts from "
                              "seed %d, stream 700 plus the circuit's place in alphabetical order, the one kept with the "
                              "highest likelihood; the prior then re-estimated once from the most likely number of units "
                              "on lockouts with %d calls or more, the starting shares counted as three lockouts. "
                              "Customers interrupted: the expected services on the units that opened, each lateral at "
                              "its class probabilities." % (
                                  cv["stray rate"], ", ".join("%g" % x for x in cv["prior on units"]), cv["restarts"],
                                  cv["seed"], cv["prior updated on lockouts with calls"])),
        ("Calling", "Calls an hour from one household that has lost supply, by clock hour, weekday and weekend apart "
                    "from 05:00 and one rate for 00:00 to 05:00, with the share of it left once the outage is "
                    "confirmed, fitted together on the later calls of the archive's fuse and transformer outages."),
        ("Starts", "For each recloser, fuse and transformer interruption, the expected minutes from the loss of supply "
                   "to the first call given the households behind the device: faults by hour of day from the breaker "
                   "operations SCADA recorded (each hour averaged with its two neighbours), candidate starts every %d "
                   "minutes for %d hours back from %.2f minutes before the first call (the minutes from a SCADA trip "
                   "to its first call), that point included." % (
                       cv["grid minutes"], cv["look back hours"], F["minutes to the phone where SCADA timed the trip"])),
        ("Rounding", "Figures are carried unrounded; customer-minutes are shown to the minute and SAIDI to a tenth."),
    ]
    _hdr(ws, 4, ["Item", "Convention"], [18, 120], 20)
    for r, (a, b) in enumerate(lines, 5):
        _row(ws, r, [a, b])
        ws.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=r, column=1).alignment = Alignment(vertical="top")
        ws.row_dimensions[r].height = 15 * (1 + len(b) // 150)
    wb.save(path)


def build(out=None, target=TARGET, G=None):
    out = out or os.path.join(TASK, "golden")
    F = json.load(open(os.path.join(HERE, "figures.json")))
    if G is None:
        G = reader.load(target, dict(results.FILES))
    rows, cm, ci_tot, n_int = conform(G)
    # the events tie to figures.json: each step's figures, every circuit's customer-minutes and SAIDI
    names = F["circuits"]
    for k, n in enumerate(names):
        tot = sum(v[k] for v in cm.values())
        assert abs(tot - F["saidi"][n]["customer-minutes raw"]) < 1e-2, (n, tot)
        assert abs(tot / F["customers"][n] - F["saidi"][n]["raw"]) < 1e-5, n
        b = F["steps"]["1"].get(n, {}).get("raw", 0.0)
        assert abs(cm["BKR"][k] - b) < 1e-2, (n, cm["BKR"][k], b)
        assert abs(ci_tot["REC"][k] - F["steps"]["2"][n]["raw"]) < 1e-2, n
        assert abs(cm["FUSE"][k] + cm["XFMR"][k] - F["steps"]["3"][n]["raw"]) < 1e-2, n
        assert abs(cm["REC"][k] - F["saidi"][n]["bank customer-minutes raw"]) < 1e-2, n
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    write_events(rows, os.path.join(out, FILES["events"]))
    wp = os.path.join(out, FILES["wb"])
    workbook(F, cm, ci_tot, n_int, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2026-10-12T16:20:00Z", "2026-10-16T22:48:37Z", excel=True,
                                company=ORG)
    postprocess.own_mtimes(out, {FILES["events"]: dt.datetime(2026, 10, 16, 22, 41, 5, tzinfo=dt.timezone.utc)})
    return out, len(rows)


def cut_zip(golden, path):
    """golden.zip: exactly the two files the prompt asks for, each entry at its file's own save time on the
    cooperative's clock (Mountain Standard Time the year round)."""
    if os.path.exists(path):
        os.remove(path)
    postprocess.zip_folder(golden, path, zone="America/Phoenix")


if __name__ == "__main__":
    o, n = build()
    print("%d event rows" % n)
    for f in sorted(os.listdir(o)):
        print(f, os.path.getsize(os.path.join(o, f)))
    if "--zip" in sys.argv:
        cut_zip(o, os.path.join(TASK, "golden.zip"))
        print("golden.zip", os.path.getsize(os.path.join(TASK, "golden.zip")))
