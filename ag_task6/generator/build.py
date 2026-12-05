"""Build complete ag_task6/target/ folder: data files + PDFs + OOXML normalization + distinct Singapore mtimes."""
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
        os.path.join(target_dir, "sipa_2027_tariff_and_dr_schedule.xlsx"),
        PK.PEOPLE["grid_mgr"], PK.PEOPLE["director"],
        "2027-01-13T02:15:00Z", "2027-01-14T03:48:15Z",
        excel=True, company=PK.ORG,
    )
    postprocess.normalize_ooxml(
        os.path.join(target_dir, "industrial_shuttle_bus_logs_2026.xlsx"),
        PK.PEOPLE["facilities"], PK.PEOPLE["facilities"],
        "2027-01-11T04:10:00Z", "2027-01-12T08:22:39Z",
        excel=True, company=PK.ORG,
    )
    postprocess.own_mtimes(target_dir, PK.FILE_MTIMES)
