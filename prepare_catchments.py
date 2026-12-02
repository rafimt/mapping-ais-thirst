"""Clips the Environment Agency river catchments download to the corridor.
Usage:  python prepare_catchments.py path\\to\\WFD_River_Water_Body_Catchments.zip
        (accepts .zip or a bare .geojson/.json file)
Needs:  pip install geopandas  (or conda install geopandas)

Download the zip from:
  https://environment.data.gov.uk/catchment-planning/
  → Downloads → WFD River Water Body Catchments Cycle 2 Classification 2019
"""
import sys, os, zipfile, tempfile, glob
import geopandas as gpd
from shapely.geometry import box

# --- bounding box -------------------------------------------------------
# Must match BBOX in fetch_data_lib.py.
# Order for shapely box(): west, south, east, north
CORRIDOR = box(-0.75, 51.35, 0.10, 51.70)

src = sys.argv[1] if len(sys.argv) > 1 else None
if not src:
    raise SystemExit("Give the path to the downloaded zip or geojson file.")

here = os.path.dirname(os.path.abspath(__file__))

# --- unzip if needed ---------------------------------------------------
tmp = tempfile.mkdtemp()
if src.lower().endswith(".zip"):
    with zipfile.ZipFile(src) as z:
        z.extractall(tmp)
    # find the first geojson or json inside (EA zip usually has one file)
    cands = (glob.glob(os.path.join(tmp, "**", "*.geojson"), recursive=True) +
             glob.glob(os.path.join(tmp, "**", "*.json"), recursive=True))
    if not cands:
        raise SystemExit("No geojson found inside the zip.")
    src = cands[0]

print("Reading", src)
gdf = gpd.read_file(src)

# EA publishes in British National Grid (EPSG:27700); reproject to WGS84 for the web map
if gdf.crs is None:
    gdf = gdf.set_crs(27700)
gdf = gdf.to_crs(4326)

# clip to corridor and simplify geometry to reduce file size
gdf = gdf[gdf.intersects(CORRIDOR)].copy()
gdf["geometry"] = gdf.geometry.simplify(0.0002)  # ~15 m tolerance at this latitude

# --- keep only useful columns ------------------------------------------
# EA column names vary between releases; try common ones in priority order.
# To keep extra columns for a new dataset, add their lowercase names to this set.
useful = {"name", "wb_name", "opcat_name", "mancat_name", "wb_id", "geometry"}
keep = [c for c in gdf.columns if c.lower() in useful]
gdf = gdf[keep] if len(keep) > 1 else gdf

# normalise: build_web_data.py and the map expect a "name" column
if "name" not in gdf.columns:
    for c in ("wb_name", "opcat_name", "mancat_name"):
        if c in gdf.columns:
            gdf["name"] = gdf[c]
            break

out = os.path.join(here, "data", "catchments.geojson")
gdf.to_file(out, driver="GeoJSON")
print("Saved", len(gdf), "catchments to", out)
