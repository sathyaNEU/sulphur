"""Build target/: the authority's system exports written around core.py's world (pack.py), the two documents exported
by a word processor and the four working files (docs.py), every workbook through postprocess, and each file stamped
with its own export or save time.

    python3 task33/generator/build.py                 -> writes task33/target/
    python3 task33/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import world as WD  # noqa: E402

UTC = dt.timezone.utc
F = WD.FILES
# the exports' own times (a CSV or a database carries no stamp of its own): pulled after the year closed
EXPORTED = {
    F["register"]: dt.datetime(2027, 10, 5, 22, 14, 37, tzinfo=UTC),
    F["faults"]: dt.datetime(2027, 10, 6, 21, 48, 12, tzinfo=UTC),
    F["rounds"]: dt.datetime(2027, 10, 6, 23, 3, 55, tzinfo=UTC),
    F["ais"]: dt.datetime(2027, 10, 5, 20, 31, 9, tzinfo=UTC),
    F["telemetry"]: dt.datetime(2027, 10, 7, 0, 26, 44, tzinfo=UTC),
    F["lfaults"]: dt.datetime(2027, 10, 7, 0, 41, 18, tzinfo=UTC),
    F["solar"]: dt.datetime(2027, 10, 4, 3, 52, 6, tzinfo=UTC),
    F["almanac"]: dt.datetime(2019, 8, 19, 4, 11, 30, tzinfo=UTC),
    F["moorings"]: dt.datetime(2027, 10, 2, 5, 7, 51, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
