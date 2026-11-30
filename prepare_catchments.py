"""Turns the big EA catchments download into data/catchments.geojson for the map.
Usage  python prepare_catchments.py path\\to\\WFD_River_Water_Body_Catchments_Cycle_2_Classification_2019.geojson.zip
Needs geopandas (conda install geopandas, or pip install geopandas).
"""
import sys, os, zipfile, tempfile, glob
import geopandas as gpd
from shapely.geometry import box

src = sys.argv[1] if len(sys.argv) > 1 else None
if not src:
    raise SystemExit("Give the path to the downloaded zip or geojson file.")
here = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
if src.lower().endswith(".zip"):
    with zipfile.ZipFile(src) as z: z.extractall(tmp)
    cands = glob.glob(os.path.join(tmp, "**", "*.geojson"), recursive=True) + glob.glob(os.path.join(tmp, "**", "*.json"), recursive=True)
    if not cands: raise SystemExit("No geojson found inside the zip.")
    src = cands[0]
print("Reading", src)
gdf = gpd.read_file(src)
if gdf.crs is None:
    gdf = gdf.set_crs(27700)  # British National Grid, the EA default
gdf = gdf.to_crs(4326)
gdf = gdf[gdf.intersects(box(-0.75, 51.35, 0.10, 51.70))].copy()
gdf["geometry"] = gdf.geometry.simplify(0.0002)
keep = [c for c in gdf.columns if c.lower() in ("name", "wb_name", "opcat_name", "mancat_name", "wb_id", "geometry")]
gdf = gdf[keep] if len(keep) > 1 else gdf
if "name" not in gdf.columns:
    for c in ("wb_name", "opcat_name", "mancat_name"):
        if c in gdf.columns: gdf["name"] = gdf[c]; break
out = os.path.join(here, "data", "catchments.geojson")
gdf.to_file(out, driver="GeoJSON")
print("Saved", len(gdf), "catchments to", out)
