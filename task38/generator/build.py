#!/usr/bin/env python3
"""build.py: Builds task38/target/ (or --out <folder> for byte-identical rebuild checks),
normalizes Office containers via postprocess.normalize_ooxml, stamps per-file mtimes via
postprocess.own_mtimes, writes task38/metadata.json, and cuts task38/target.zip.

    python3 task38/generator/build.py                 -> writes task38/target/, metadata.json, target.zip
    python3 task38/generator/build.py --out <folder>  -> writes into <folder> only (gates.py rebuild check)
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK),
    ".claude",
    "skills",
    "reduce-house-fixes",
    "scripts",
    "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True

import core as C  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import postprocess  # noqa: E402
import world as WD  # noqa: E402


def build(target_dir, write_meta_and_zip=False):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir)

    w = WD.build_world(C.PRIMARY_SEED)
    counts = pack.write_all(target_dir, w=w)
    docs.write_all(target_dir, w=w)

    for fname, creator, last_by, created, modified in WD.OFFICE_STAMPS:
        postprocess.normalize_ooxml(
            os.path.join(target_dir, fname),
            creator,
            last_by,
            created,
            modified,
            title="Limmat Merchant Clearing AG 2028 Commercial Outlook",
            excel=True,
            company=WD.ORG,
        )

    postprocess.own_mtimes(target_dir, WD.EXPORT_STAMPS)

    if write_meta_and_zip:
        meta_path = os.path.join(TASK, "metadata.json")
        with open(meta_path, "w", encoding="utf-8") as fh:
            json.dump(WD.build_metadata(), fh, indent=2)
            fh.write("\n")
        zip_path = os.path.join(TASK, "target.zip")
        postprocess.zip_folder(target_dir, zip_path, prefix="", zone=WD.ZURICH_TZ)

    return counts


if __name__ == "__main__":
    if "--out" in sys.argv:
        out_dir = sys.argv[sys.argv.index("--out") + 1]
        c = build(out_dir, write_meta_and_zip=False)
    else:
        out_dir = os.path.join(TASK, "target")
        c = build(out_dir, write_meta_and_zip=True)
    for nm in sorted(os.listdir(out_dir)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out_dir, nm)), nm))
    print("Row counts:", c)
