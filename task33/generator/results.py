"""Every figure the answer blocks and the golden files state, computed from the cut pack: reader.py parses target/
into the arrays core.py's estimators take, core.py's own world-builders and level functions are pointed at those
arrays (the 2027 truth columns stay the world's, for corelib's truth check only), and core.main() runs on the pack:
the golden, the lattice, the battery, the run routes, the referee and corelib's verdict. Writes figures.json and
effort.json from the same objects.

    python3 task33/generator/results.py            -> generator/figures.json, generator/effort.json, core_on_pack.txt
"""
import contextlib
import io
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import corelib  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

N = C.NAMES
TOWNS = C.TOWNS


@contextlib.contextmanager
def on_pack(R=None):
    """core.py's module state pointed at the pack; restored on exit."""
    R = R or reader.read_all()
    CW0, RW0, PW0 = WD.WORLD()
    LV = WD.LEVELS()
    saved = {n: getattr(C, n) for n in ("T_REC", "C_REC", "CAMPAIGNS", "PLAN_2027", "SILT", "D_BASE", "DESIGN_DEPTH",
                                        "coastal_world", "river_world", "pluvial_world", "alert_level", "warn_level",
                                        "pluv_level", "river_truth")}
    inst0 = {k: C.PLUV[k]["inst"] for k in C.PLUV}
    tide, ch, lv = R["tides"], R["channel"], R["levels"]
    CW = {}
    for k in C.COAST:
        m, v = tide["msl"][k]
        off = WD.TIDE[k][2]
        CW[k] = dict(hw=tide["hw"][k], months=m, mm=v, Hf=CW0[k]["Hf"], mf=CW0[k]["mf"] + off,
                     sbw=CW0[k]["sbw"], sbs=CW0[k]["sbs"])
    RW = {k: {a: R["rivers"][k][a] for a in ("year", "fr", "x", "y")} for k in C.RIVER}
    PW = {}
    for k in C.PLUV:
        w = R["rain"][k]
        PW[k] = dict(t=w["t"], rec=w["rec"], true60=w["true60"], chk_t=w["chk_t"], chk_i=w["chk_i"],
                     chk_v=w["chk_v"], big60=PW0[k]["big60"])
    orig_truth = C.river_truth
    try:
        C.T_REC, C.C_REC = tide["T"], tide["C"]
        C.CAMPAIGNS, C.PLAN_2027, C.SILT = ch["campaigns"], ch["plan"], ch["silt"]
        C.D_BASE, C.DESIGN_DEPTH = ch["base"], ch["design"]
        C.coastal_world = lambda: CW
        C.river_world = lambda: RW
        C.pluvial_world = lambda: PW
        C.alert_level = lambda k, W: lv["AL"][k]
        C.warn_level = lambda k: R["rivers"][k]["wl"]
        C.pluv_level = lambda k, W: lv["TL"][k]
        C.river_truth = lambda k, wl: orig_truth(k, LV["WL"][k])     # the 2027 truth on the world's own scale
        for k in C.PLUV:
            C.PLUV[k]["inst"] = R["rain"][k]["inst"]
        yield R, CW, RW, PW
    finally:
        for n, v in saved.items():
            setattr(C, n, v)
        for k in C.PLUV:
            C.PLUV[k]["inst"] = inst0[k]


def run_core(R=None):
    """core.main() on the pack: (spec, printout, exit)."""
    got = {}
    real = corelib.run

    def grab(spec):
        got["spec"] = spec
        return real(spec)

    buf = io.StringIO()
    with on_pack(R):
        corelib.run = grab
        try:
            with contextlib.redirect_stdout(buf):
                code = C.main()
        finally:
            corelib.run = real
    return got["spec"], buf.getvalue(), code


def run_core_world():
    got = {}
    real = corelib.run
    corelib.run = lambda spec: (got.__setitem__("spec", spec), 0)[1]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            C.main()
    finally:
        corelib.run = real
    return got["spec"]


if __name__ == "__main__":
    spec, out, code = run_core()
    print(out[-2500:])
    for f in spec["figures"]:
        print(f["id"], f["golden"], f["band"])
