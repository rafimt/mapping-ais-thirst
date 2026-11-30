"""Builds qgis/mapping_ais_thirst.qgz from web/public/data, with the same colours as the web map.
Run with QGIS's own Python:  "C:\\Program Files\\QGIS 3.40.0\\bin\\python-qgis.bat" make_qgis_project.py
"""
import os, sys
from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsCoordinateReferenceSystem,
                       QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol)

here = os.path.dirname(os.path.abspath(__file__))
# Optional arguments: data folder, output .qgz (used by make_milestone_1.py)
data = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "web", "public", "data")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "qgis", "mapping_ais_thirst.qgz")
os.makedirs(os.path.dirname(out), exist_ok=True)

app = QgsApplication([], False)
app.initQgis()

# Bottom to top, same order and colours as web/src/layers.js
LAYERS = [
    ("boundaries",   "Local authority boundaries", "line",  {"line_color": "#6d28d9", "line_width": "0.4", "line_style": "dash"}),
    ("water_resource_zones", "Water resource zones (licence not stated)", "fill", {"color": "71,85,105,30", "outline_color": "#475569", "outline_width": "0.4"}),
    ("catchments",   "River catchments",           "fill",  {"color": "14,165,164,25", "outline_color": "#0ea5a4", "outline_width": "0.25"}),
    ("residential",  "Residential areas",          "fill",  {"color": "245,158,11,90", "outline_style": "no"}),
    ("reservoirs",   "Reservoirs",                 "fill",  {"color": "37,99,235,140", "outline_color": "#2563eb", "outline_width": "0.25"}),
    ("rivers",       "Rivers",                     "line",  {"line_color": "#38bdf8", "line_width": "0.5"}),
    ("water_works",  "Water and wastewater works", "point", {"color": "#0369a1", "size": "2.4", "outline_color": "#ffffff"}),
    ("water_supply", "Pumping stations, towers",   "point", {"color": "#7c3aed", "size": "1.8", "outline_color": "#ffffff"}),
    ("data_centres", "Data centres (published power, MW)",               "point", {"color": "225,29,72,160", "size": "3.5", "outline_color": "#ffffff"}),
]
SYMBOL = {"fill": QgsFillSymbol, "line": QgsLineSymbol, "point": QgsMarkerSymbol}

project = QgsProject.instance()
project.clear()
project.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
skipped = []
for fid, title, kind, props in LAYERS:
    path = os.path.join(data, fid + ".geojson")
    if not os.path.exists(path):
        skipped.append(fid); continue
    lyr = QgsVectorLayer(path, title, "ogr")
    assert lyr.isValid(), f"{fid} failed to load"
    lyr.renderer().setSymbol(SYMBOL[kind].createSimple(props))
    project.addMapLayer(lyr)
# addMapLayer puts new layers on top, so the order above already matches the web map
project.write(out)
print("saved", out, "layers:", len(project.mapLayers()), "skipped:", skipped)
app.exitQgis()
