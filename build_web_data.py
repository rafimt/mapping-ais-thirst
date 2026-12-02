"""Cleans ./data into slim GeoJSON for the web map in web/public/data.
Run:  python build_web_data.py
Needs: pip install geopandas

Data centres: OSM has one polygon per building; this groups buildings into one
site per name, adds footprint_m2, and joins sourced MW from data/dc_power.csv
(columns: name, mw, basis[facility|it], confidence, source, url).
Water estimate: mw × 1000 kW × WUE × 24 h = litres/day. Default WUE 1.4 L/kWh (operator range, IEA Energy and AI 2025 fn. 5). Map recalculates dynamically; water_lpd stored here at 1.4 as a reference value only.
"""
import csv, json, os, re
import geopandas as gpd
from shapely.geometry import box

# --- bounding box -------------------------------------------------------
# Must match BBOX in fetch_data_lib.py (west, south, east, north for shapely).
CORRIDOR = box(-0.75, 51.35, 0.10, 51.70)

here = os.path.dirname(os.path.abspath(__file__))
D   = os.path.join(here, "data")           # raw input GeoJSON files
OUT = os.path.join(here, "web", "public", "data")  # output for the web map
os.makedirs(OUT, exist_ok=True)


def load(n):
    """Load data/<n>.geojson, return GeoDataFrame in WGS84, or None if file missing."""
    p = os.path.join(D, n + ".geojson")
    if not os.path.exists(p):
        return None
    g = gpd.read_file(p).set_crs(4326, allow_override=True)
    # Overpass Turbo manual exports use "id" instead of "osm_id" — normalise
    if "osm_id" not in g.columns and "id" in g.columns:
        g["osm_id"] = g["id"]
    return g


def save(gdf, n, keep, simplify=0.0, min_area_m2=0):
    """Clip to corridor, drop unwanted columns, optionally simplify, write GeoJSON.

    keep        — list of property columns to include (geometry is always kept)
    simplify    — geometry simplification tolerance in degrees (0 = off)
    min_area_m2 — drop polygons smaller than this (useful for residential noise)
    """
    gdf = gdf[[c for c in keep if c in gdf.columns] + ["geometry"]].copy().clip(CORRIDOR)
    if min_area_m2:
        gdf = gdf[gdf.to_crs(27700).area >= min_area_m2]
    if simplify:
        gdf["geometry"] = gdf.geometry.simplify(simplify)
    gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notna()]
    path = os.path.join(OUT, n + ".geojson")
    gdf.to_file(path, driver="GeoJSON", COORDINATE_PRECISION=5)
    print(f"{n:14s} {len(gdf):6d} features {os.path.getsize(path)/1e3:8.0f} kB")


# --- data centres: group OSM buildings into one site per name ----------
dc = load("data_centres")
dc["site"] = dc["name"].fillna("").str.replace("Cryrus", "Cyrus")  # OSM typo
dc["operator"] = dc["operator"].fillna("")
dc = dc[(dc.site != "") | (dc.operator != "")].copy()
dc.loc[dc.site == "", "site"] = dc.operator + " (unnamed site)"

# normalised key: lowercase alphanumeric only, used to match against dc_power.csv
dc["key"] = dc.site.str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
dc["fp"] = dc.to_crs(27700).area  # footprint in m² (BNG, metric)

# --- join MW figures from dc_power.csv ---------------------------------
# To add a new site: append a row to data/dc_power.csv with its name exactly
# as it appears in OSM, plus mw, basis, confidence, source, url.
mw = {}
p = os.path.join(D, "dc_power.csv")
if os.path.exists(p):
    mw = {re.sub(r"[^a-z0-9]", "", r["name"].lower()): r
          for r in csv.DictReader(open(p, encoding="utf-8")) if r["mw"]}

rows = []
for key, g in dc.groupby("key"):
    # centroid of the merged site in WGS84
    pt = g.to_crs(27700).geometry.union_all().centroid
    pt = gpd.GeoSeries([pt], crs=27700).to_crs(4326).iloc[0]
    r = dict(
        name=g.site.iloc[0],
        operator=g.operator.iloc[0],
        postcode=next((x for x in g.get("addr:postcode", []) if isinstance(x, str)), ""),
        osm_ids=";".join(g.osm_id),
        buildings=len(g),
        footprint_m2=round(g.fp.sum()),
        geometry=pt,
    )
    if key in mw:
        m = mw[key]
        mw_val = float(m["mw"])
        r.update(
            mw_sourced=mw_val,
            mw_basis=m["basis"],           # "it" = IT load only; "facility" = whole building
            mw_conf=m["confidence"],
            mw_source=m["source"],
            mw_url=m.get("url", ""),
            water_lpd=round(mw_val * 1000 * 1.4 * 24),  # reference value at 1.4 L/kWh (IEA 2025 fn. 5); map uses dynamic WUE
        )
    rows.append(r)

sites = gpd.GeoDataFrame(rows, crs=4326)
sites = sites[sites.footprint_m2 > 0]  # drop zero-area mismatches
save(sites, "data_centres",
     ["name", "operator", "postcode", "osm_ids", "buildings", "footprint_m2",
      "mw_sourced", "mw_basis", "mw_conf", "mw_source", "mw_url", "water_lpd"])

# --- other layers -------------------------------------------------------
# To add a new layer from fetch_data.py / fetch_more.py:
#   save(load("<filename>"), "<output_name>", ["col1", "col2", ...])
# Only the listed columns are written to the web map; geometry is always included.
# Use simplify= for polygon layers to reduce file size (rivers, catchments).
# Use min_area_m2= to filter out tiny polygons (residential patch noise).

save(load("reservoirs").drop_duplicates("osm_id"), "reservoirs", ["name", "osm_id"], simplify=0.00005)
save(load("rivers"),      "rivers",      ["name"],                                   simplify=0.00005)
save(load("water_works"), "water_works", ["name", "man_made", "operator", "osm_id"])
save(load("catchments"),  "catchments",  ["name"])

wrz = load("water_resource_zones")
if wrz is not None:
    # EA WRZ has company + wrz_name as separate fields; merge for map tooltips
    wrz["name"] = wrz.company + " (" + wrz.wrz_name + ")"
    wrz["geometry"] = wrz.geometry.force_2d()  # strip Z coordinate if present
    save(wrz, "water_resource_zones",
         ["name", "company", "wrz_name", "rzcode", "company_ty"], simplify=0.0002)

for n, kw in (
    ("boundaries",   {}),
    ("water_supply", {}),
    ("residential",  dict(simplify=0.0001, min_area_m2=20000)),  # drop gardens/yards
):
    g = load(n)
    if g is not None:
        save(g, n, ["name", "code", "man_made", "operator", "osm_id"], **kw)

# --- inventory CSV: one row per data centre site -----------------------
# Written to docs/data_centre_inventory.csv for sharing / reporting.
inv = sites.sort_values("name").copy()
inv["lat"], inv["lon"] = inv.geometry.y.round(5), inv.geometry.x.round(5)
for c in ("mw_sourced", "mw_basis", "mw_conf", "mw_source", "mw_url"):
    if c not in inv:
        inv[c] = None
inv["power_status"] = inv.mw_sourced.notna().map({True: "sourced", False: "no public MW found"})
cols = ["name", "operator", "postcode", "lat", "lon", "buildings", "footprint_m2",
        "mw_sourced", "mw_basis", "mw_conf", "mw_source", "mw_url", "power_status", "osm_ids"]
inv[cols].rename(columns={"mw_sourced": "mw", "mw_conf": "mw_confidence"}).to_csv(
    os.path.join(here, "docs", "data_centre_inventory.csv"), index=False, encoding="utf-8")
print("inventory", len(inv), "sites,", int(inv.mw_sourced.notna().sum()), "with MW")
