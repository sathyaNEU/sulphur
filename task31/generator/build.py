"""Build target/: the Trust's records rendered from core.py's world (render.py), the three documents exported by
LibreOffice Writer (docs.py), the two workbooks and the map (sheets.py), every workbook through postprocess, and each
file stamped with its own export or save time.

    python3 task31/generator/build.py                 -> writes task31/target/
    python3 task31/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
"""
import datetime as dt
import os
import shutil
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402
import core  # noqa: E402
import docs  # noqa: E402
import render  # noqa: E402
import sheets  # noqa: E402

UTC = dt.timezone.utc
F = render.FILES
EXPORTED = {
    F["bays"]: dt.datetime(2026, 10, 6, 6, 14, 52, tzinfo=UTC),
    F["register"]: dt.datetime(2026, 10, 20, 13, 37, 9, tzinfo=UTC),
    F["calendar"]: dt.datetime(2026, 10, 8, 9, 2, 41, tzinfo=UTC),
    F["tickets"]: dt.datetime(2026, 8, 5, 14, 48, 17, tzinfo=UTC),
    F["paths"]: dt.datetime(2026, 6, 2, 16, 21, 33, tzinfo=UTC),
    sheets.FILES["map"]: dt.datetime(2026, 11, 3, 11, 55, 26, tzinfo=UTC),
}
for k, s in enumerate(sorted(render.site_file(x) for v in render.SITES.values() for x in v)):
    EXPORTED[s] = dt.datetime(2026, 9, 9, 8, 3 + 2 * k, (11 + 17 * k) % 60, tzinfo=UTC)

OFFICE = [
    (sheets.FILES["gateways"], "Susan Collins", "Susan Collins", "2026-07-01T09:12:00Z", "2026-11-12T15:44:27Z"),
    (sheets.FILES["members"], "Lisa Kaur", "Lisa Kaur", "2024-02-05T10:31:00Z", "2026-10-09T08:57:03Z"),
]


def build(target, W=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    W = W or core.build_world()
    info = render.write_all(target, W)
    docs.write_all(target)
    sheets.write_all(target)
    for name, creator, last, created, modified in OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=render.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return info


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
