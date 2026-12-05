"""Build complete ag_task5/target/ folder: data files + PDFs + OOXML normalization + distinct Melbourne mtimes."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
sys.path.insert(0, WRITERS)
import docs as DC  # noqa: E402
import pack as PK  # noqa: E402
import postprocess  # noqa: E402


def build(target_dir):
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    PK.write_all_data(target_dir)
    DC.build_all_pdfs(target_dir)

    # Normalize every target XLSX via postprocess (distinct realistic authors & pre-setting UTC timestamps)
    postprocess.normalize_ooxml(
        os.path.join(target_dir, "console_topology_amalgamations_2026.xlsx"),
        PK.PEOPLE["scada_lead"], PK.PEOPLE["hf_lead"],
        "2027-01-10T23:12:00Z", "2027-01-11T02:47:12Z",
        excel=True, company=PK.ORG,
    )
    postprocess.normalize_ooxml(
        os.path.join(target_dir, "timetable_2027_roster_plan.xlsx"),
        PK.PEOPLE["roster_mgr"], PK.PEOPLE["director"],
        "2027-01-13T22:15:00Z", "2027-01-14T04:26:08Z",
        excel=True, company=PK.ORG,
    )
    postprocess.normalize_ooxml(
        os.path.join(target_dir, "regional_diesel_depot_stock_2026.xlsx"),
        PK.PEOPLE["superintendent"], PK.PEOPLE["superintendent"],
        "2027-01-12T01:10:00Z", "2027-01-12T05:03:29Z",
        excel=True, company=PK.ORG,
    )
    postprocess.own_mtimes(target_dir, PK.FILE_MTIMES)
