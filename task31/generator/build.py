"""Build target/: Ferralba Suministros' system exports written around core.py's world (pack.py), the contract and the
receiving procedure exported by LibreOffice Writer and the working workbooks (docs.py), every workbook through
postprocess, and each file stamped with its own export or save time.

    python3 task31/generator/build.py                 -> writes task31/target/
    python3 task31/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
"""
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import postprocess  # noqa: E402
import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402

UTC = dt.timezone.utc
F = pack.FILES

# the exports' own times (a CSV carries no stamp of its own): the year's extracts pulled in January 2027, after the
# last count of 2026 was closed and the claims window for it had run
EXPORTED = {
    F["consignments"]: dt.datetime(2027, 1, 12, 7, 41, 18, tzinfo=UTC),
    F["events"]:       dt.datetime(2027, 1, 12, 8, 3, 52, tzinfo=UTC),
    F["goodsin"]:      dt.datetime(2027, 1, 12, 8, 19, 7, tzinfo=UTC),
    F["roster"]:       dt.datetime(2027, 1, 11, 15, 26, 40, tzinfo=UTC),
    F["register"]:     dt.datetime(2027, 1, 13, 10, 2, 11, tzinfo=UTC),
    F["counts"]:       dt.datetime(2027, 1, 14, 6, 55, 33, tzinfo=UTC),
    F["receipts"]:     dt.datetime(2027, 1, 14, 7, 9, 58, tzinfo=UTC),
    F["claims"]:       dt.datetime(2027, 1, 14, 11, 48, 21, tzinfo=UTC),
    F["branches"]:     dt.datetime(2027, 1, 8, 13, 30, 5, tzinfo=UTC),
    F["fuel"]:         dt.datetime(2027, 1, 7, 9, 14, 46, tzinfo=UTC),
    F["inspections"]:  dt.datetime(2027, 1, 9, 12, 37, 29, tzinfo=UTC),
}


def build(target, world=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    w = core.world() if world is None else world
    P = pack.write_all(target, w)
    docs.write_all(target, w)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=pack.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return w, P


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
