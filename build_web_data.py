"""Cleans ./data into slim GeoJSON for the web map in web/public/data.  Run: python build_web_data.py
Data centres: OSM has one polygon per building; this groups buildings into one site per name, adds
footprint_m2 and an optional sourced MW from data/dc_power.csv (columns: name,mw,basis[facility|it],confidence,source,url)."""
import csv, json, os, re
import geopandas as gpd
from shapely.geometry import box

CORRIDOR = box(-0.75, 51.35, 0.10, 51.70)  # same box as BBOX in fetch_data_lib.py (west, south, east, north)
here = os.path.dirname(os.path.abspath(__file__))
D, OUT = os.path.join(here, "data"), os.path.join(here, "web", "public", "data")
os.makedirs(OUT, exist_ok=True)

def load(n):
    p = os.path.join(D, n + ".geojson")
    if not os.path.exists(p): return None
    g = gpd.read_file(p).set_crs(4326, allow_override=True)
    if "osm_id" not in g.columns and "id" in g.columns: g["osm_id"] = g["id"]  # Overpass Turbo exports use "id"
    return g

def save(gdf, n, keep, simplify=0.0, min_area_m2=0):
    gdf = gdf[[c for c in keep if c in gdf.columns] + ["geometry"]].copy().clip(CORRIDOR)  # contract: clipped to the corridor
    if min_area_m2:
        gdf = gdf[gdf.to_crs(27700).area >= min_area_m2]
    if simplify:
        gdf["geometry"] = gdf.geometry.simplify(simplify)
    gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notna()]
    path = os.path.join(OUT, n + ".geojson")
    gdf.to_file(path, driver="GeoJSON", COORDINATE_PRECISION=5)
    print(f"{n:14s} {len(gdf):6d} features {os.path.getsize(path)/1e3:8.0f} kB")

# --- data centres: one site per name -------------------------------------------------
dc = load("data_centres")
dc["site"] = dc["name"].fillna("").str.replace("Cryrus", "Cyrus")  # OSM typo
dc["operator"] = dc["operator"].fillna("")
dc = dc[(dc.site != "") | (dc.operator != "")].copy()
dc.loc[dc.site == "", "site"] = dc.operator + " (unnamed site)"
dc["key"] = dc.site.str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
dc["fp"] = dc.to_crs(27700).area
mw = {}
p = os.path.join(D, "dc_power.csv")
if os.path.exists(p):
    mw = {re.sub(r"[^a-z0-9]", "", r["name"].lower()): r for r in csv.DictReader(open(p, encoding="utf-8")) if r["mw"]}
rows = []
for key, g in dc.groupby("key"):
    pt = g.to_crs(27700).geometry.union_all().centroid
    pt = gpd.GeoSeries([pt], crs=27700).to_crs(4326).iloc[0]
    r = dict(name=g.site.iloc[0], operator=g.operator.iloc[0], postcode=next((x for x in g.get("addr:postcode", []) if isinstance(x, str)), ""),
             osm_ids=";".join(g.osm_id), buildings=len(g), footprint_m2=round(g.fp.sum()), geometry=pt)
    if key in mw:
        m = mw[key]; mw_val = float(m["mw"]); r.update(mw_sourced=mw_val, mw_basis=m["basis"], mw_conf=m["confidence"], mw_source=m["source"], mw_url=m.get("url", ""), water_lpd=round(mw_val * 1000 * 1.4 * 24))
    rows.append(r)
sites = gpd.GeoDataFrame(rows, crs=4326)
sites = sites[sites.footprint_m2 > 0]
save(sites, "data_centres", ["name", "operator", "postcode", "osm_ids", "buildings", "footprint_m2", "mw_sourced", "mw_basis", "mw_conf", "mw_source", "mw_url", "water_lpd"])

# --- other layers ---------------------------------------------------------------------
save(load("reservoirs").drop_duplicates("osm_id"), "reservoirs", ["name", "osm_id"], simplify=0.00005)
save(load("rivers"), "rivers", ["name"], simplify=0.00005)
save(load("water_works"), "water_works", ["name", "man_made", "operator", "osm_id"])
save(load("catchments"), "catchments", ["name"])
wrz = load("water_resource_zones")
if wrz is not None:
    wrz["name"] = wrz.company + " (" + wrz.wrz_name + ")"
    wrz["geometry"] = wrz.geometry.force_2d()
    save(wrz, "water_resource_zones", ["name", "company", "wrz_name", "rzcode", "company_ty"], simplify=0.0002)
for n, kw in (("boundaries", {}), ("water_supply", {}), ("residential", dict(simplify=0.0001, min_area_m2=20000))):
    g = load(n)
    if g is not None: save(g, n, ["name", "code", "man_made", "operator", "osm_id"], **kw)

# --- single inventory CSV: every site, with sourced MW where one exists -------------------
inv = sites.sort_values("name").copy()
inv["lat"], inv["lon"] = inv.geometry.y.round(5), inv.geometry.x.round(5)
for c in ("mw_sourced", "mw_basis", "mw_conf", "mw_source", "mw_url"):
    if c not in inv: inv[c] = None
inv["power_status"] = inv.mw_sourced.notna().map({True: "sourced", False: "no public MW found"})
cols = ["name", "operator", "postcode", "lat", "lon", "buildings", "footprint_m2", "mw_sourced", "mw_basis", "mw_conf", "mw_source", "mw_url", "power_status", "osm_ids"]
inv[cols].rename(columns={"mw_sourced": "mw", "mw_conf": "mw_confidence"}).to_csv(
    os.path.join(here, "docs", "data_centre_inventory.csv"), index=False, encoding="utf-8")
print("inventory", len(inv), "sites,", int(inv.mw_sourced.notna().sum()), "with MW")
