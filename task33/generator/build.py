"""Build target/: the council's and the port's exports written around core.py's world (pack.py), the three documents
exported by a word processor and the four workbooks (docs.py), every workbook through postprocess, and each file
stamped with its own export or save time.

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
# the exports' own times (a CSV carries no stamp of its own): pulled after the 2026 records closed
EXPORTED = {
    F["tides"]: dt.datetime(2027, 1, 5, 9, 14, 37, tzinfo=UTC),
    F["tgreg"]: dt.datetime(2027, 1, 5, 9, 16, 2, tzinfo=UTC),
    F["msl"]: dt.datetime(2027, 1, 5, 9, 21, 48, tzinfo=UTC),
    F["tables"]: dt.datetime(2026, 9, 30, 14, 2, 11, tzinfo=UTC),
    F["surveys"]: dt.datetime(2026, 10, 2, 11, 47, 30, tzinfo=UTC),
    F["peaks"]: dt.datetime(2027, 1, 6, 10, 3, 55, tzinfo=UTC),
    F["tips"]: dt.datetime(2027, 1, 6, 10, 52, 19, tzinfo=UTC),
    F["checks"]: dt.datetime(2027, 1, 4, 16, 28, 41, tzinfo=UTC),
    F["weigh"]: dt.datetime(2027, 1, 6, 11, 6, 3, tzinfo=UTC),
    F["calls"]: dt.datetime(2027, 1, 7, 8, 40, 26, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG if "LFPA" not in creator and name != F["dredge"] else WD.PORT)
    postprocess.own_mtimes(target, EXPORTED)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
