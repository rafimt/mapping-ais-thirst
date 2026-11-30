"""Assembles the milestone 1 deliverable: milestone_1/ and milestone_1.zip. Run: python make_milestone_1.py
Copies cleaned data, raw downloads, docs and a QGIS project whose paths point inside the folder."""
import glob, os, shutil, subprocess

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "milestone_1")
QGIS_PY = r"C:\Program Files\QGIS 3.40.0\bin\python-qgis.bat"

shutil.rmtree(out, ignore_errors=True)
for d in ("data", "raw", "docs", "qgis"):
    os.makedirs(os.path.join(out, d))

def put(src, dst):
    shutil.copy(os.path.join(here, src), os.path.join(out, dst))

for f in glob.glob(os.path.join(here, "web", "public", "data", "*.geojson")):
    shutil.copy(f, os.path.join(out, "data"))
put("data/dc_power.csv", "data/dc_power.csv")
put("docs/data_centre_inventory.csv", "data/data_centre_inventory.csv")
for f in glob.glob(os.path.join(here, "data", "*")):
    if os.path.basename(f) != "dc_power.csv" and os.path.isfile(f):
        shutil.copy(f, os.path.join(out, "raw"))
for f in ("SOURCES.csv", "ESTIMATES_NOTE.md", "water_estimation.md", "DATA_WORKFLOW.md"):
    put("docs/" + f, "docs/" + f)
note = ("> **About this folder.** It is the milestone 1 deliverable pack: `data/` (cleaned layers), `raw/` (original downloads; "
        "called `data/` in the GitHub repository and in `docs/DATA_WORKFLOW.md`), `docs/`, and `qgis/` (QGIS project). "
        "The map code (`web/`), the data scripts and the Loom guide are in the GitHub repository.\n\n")
with open(os.path.join(here, "docs", "MILESTONE_1.md"), encoding="utf-8") as f:
    body = f.read()
with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
    f.write(note + body)

env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
if os.path.exists(QGIS_PY):
    subprocess.run([QGIS_PY, os.path.join(here, "make_qgis_project.py"), os.path.join(out, "data"),
                    os.path.join(out, "qgis", "mapping_ais_thirst.qgz")], check=True, env=env)
else:
    print("QGIS not found at", QGIS_PY, "- qgis/ left empty")

shutil.make_archive(out, "zip", here, "milestone_1")
print("built", out, "and", out + ".zip")
