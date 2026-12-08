"""Build target/: the cooperative's system exports written around core.py's world (pack.py), the two governing
documents exported by a word processor (docs.py), every workbook through postprocess, and each file stamped with its
own export or save time.

    python3 task22/generator/build.py                 -> writes task22/target/
    python3 task22/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
    python3 task22/generator/build.py --zip           -> writes task22/target/ and cuts task22/target.zip from it
"""
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import world as W  # noqa: E402

UTC = dt.timezone.utc
F = W.FILES
# the exports' own times (a CSV carries no stamp of its own): pulled in the first days after the year closed
EXPORTED = {
    F["ledger"]: dt.datetime(2026, 10, 1, 15, 8, 41, tzinfo=UTC),
    F["calls"]: dt.datetime(2026, 10, 1, 15, 21, 6, tzinfo=UTC),
    F["scada"]: dt.datetime(2026, 10, 2, 16, 44, 52, tzinfo=UTC),
    F["connectivity"]: dt.datetime(2026, 10, 1, 7, 2, 15, tzinfo=UTC),
    F["customers"]: dt.datetime(2026, 10, 1, 7, 31, 48, tzinfo=UTC),
    F["med"]: dt.datetime(2026, 10, 1, 16, 12, 40, tzinfo=UTC),
    F["codes"]: dt.datetime(2026, 10, 1, 15, 2, 9, tzinfo=UTC),
    F["trim"]: dt.datetime(2026, 9, 30, 21, 47, 33, tzinfo=UTC),
    F["weather"]: dt.datetime(2026, 10, 2, 14, 15, 2, tzinfo=UTC),
    F["poles"]: dt.datetime(2026, 9, 28, 23, 36, 11, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=W.ORG)
    postprocess.own_mtimes(target, EXPORTED)


def cut_zip(target, path):
    """target.zip as the exports were collected: entries under target/, each at its file's own export or save time
    on the cooperative's clock (Mountain Standard Time the year round)."""
    if os.path.exists(path):
        os.remove(path)
    postprocess.zip_folder(target, path, prefix="target/", zone="America/Phoenix")


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
    if "--zip" in sys.argv:
        zp = os.path.join(os.path.dirname(HERE), "target.zip")
        cut_zip(out, zp)
        print("%11d  %s" % (os.path.getsize(zp), "target.zip"))
