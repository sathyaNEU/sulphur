"""Build target/: the commission's system exports written around core.py's world (pack.py), the two documents
exported by LibreOffice Writer and the two working files (docs.py), every workbook through postprocess, and each file
stamped with its own export or save time.

    python3 task3/generator/build.py                 -> writes task3/target/
    python3 task3/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
import docs  # noqa: E402
import pack  # noqa: E402
import world as WD  # noqa: E402

UTC = dt.timezone.utc
F, D = pack.FILES, docs.FILES
# the exports' own times (a CSV carries no stamp of its own): pulled for the 2027 program review in January 2027
EXPORTED = {
    F["apc"]: dt.datetime(2027, 1, 12, 15, 26, 41, tzinfo=UTC),
    F["checks"]: dt.datetime(2027, 1, 13, 14, 8, 19, tzinfo=UTC),
    F["fleet"]: dt.datetime(2027, 1, 11, 19, 52, 3, tzinfo=UTC),
    F["stops"]: dt.datetime(2027, 1, 11, 16, 33, 58, tzinfo=UTC),
    F["routes"]: dt.datetime(2027, 1, 11, 16, 35, 12, tzinfo=UTC),
    F["ledger"]: dt.datetime(2027, 1, 14, 21, 4, 47, tzinfo=UTC),
    F["otp"]: dt.datetime(2027, 1, 8, 13, 41, 9, tzinfo=UTC),
    F["faults"]: dt.datetime(2027, 1, 7, 18, 17, 30, tzinfo=UTC),
    F["feedback"]: dt.datetime(2027, 1, 6, 20, 55, 14, tzinfo=UTC),
    F["map"]: dt.datetime(2026, 5, 6, 17, 12, 26, tzinfo=UTC),
    F["timetable"]: dt.datetime(2027, 1, 11, 14, 2, 37, tzinfo=UTC),
}


def build(target, w=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    w = w or WD.world()
    P = pack.write_all(target, w)
    docs.write_all(target, w)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return P


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
