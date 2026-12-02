"""Fetches layers that need a different approach than plain Overpass:
  - Water resource zones: Environment Agency OGC API (not OSM)
  - Residential areas: OSM via Overpass, split into a 4×4 tile grid to avoid timeout
  - Local authority boundaries: ONS ArcGIS FeatureServer (not OSM)
  - Water supply points: OSM via Overpass (towers, pumping stations, tanks)
Run:  python fetch_more.py   (skips existing files; safe to re-run)
"""
import json, os, time, urllib.parse, urllib.request
import fetch_data_lib as lib

OUT = lib.OUT
BBOX = lib.BBOX  # "south,west,north,east"

# --- Environment Agency: Water Resource Zones --------------------------
# OGC Features API — returns GeoJSON directly, no Overpass needed.
# To use a different EA dataset, find its collection URL at:
# https://environment.data.gov.uk/spatialdata/
WRZ = ("https://environment.data.gov.uk/spatialdata/water-resource-zones/ogc/features/v1/"
       "collections/Water_Resource_Zones/items")


def water_resource_zones():
    s, w, n, e = BBOX.split(",")
    # bbox order for OGC API: west,south,east,north (opposite of Overpass)
    q = urllib.parse.urlencode({"f": "json", "bbox": f"{w},{s},{e},{n}", "limit": 100})
    with urllib.request.urlopen(WRZ + "?" + q, timeout=180) as r:
        return json.load(r)


# --- ONS: Local Authority District Boundaries --------------------------
# ArcGIS FeatureServer. To use a different ONS boundary layer, find its
# service URL at https://geoportal.statistics.gov.uk and replace ONS below.
ONS = ("https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/"
       "Local_Authority_Districts_December_2024_Boundaries_UK_BUC/FeatureServer/0/query")


def lads():
    s, w, n, e = BBOX.split(",")
    q = dict(where="1=1", geometry=f"{w},{s},{e},{n}", geometryType="esriGeometryEnvelope",
             inSR=4326, spatialRel="esriSpatialRelIntersects",
             outFields="LAD24CD,LAD24NM", outSR=4326, f="geojson")
    with urllib.request.urlopen(ONS + "?" + urllib.parse.urlencode(q), timeout=120) as r:
        gj = json.load(r)
    # normalise field names so build_web_data.py can use "name" and "code"
    for f in gj["features"]:
        f["properties"] = {"code": f["properties"]["LAD24CD"], "name": f["properties"]["LAD24NM"]}
    return gj


# --- OSM via Overpass: Water supply points -----------------------------
# To add more point types, extend the query body below with extra nwr lines.
OSM = {
    "water_supply": (
        f'(nwr["man_made"="water_tower"]({BBOX});'
        f'nwr["man_made"="pumping_station"]({BBOX});'
        f'nwr["man_made"="storage_tank"]["content"="water"]({BBOX});'  # above-ground tanks
        f'nwr["man_made"="reservoir_covered"]({BBOX}););'              # covered (underground) reservoirs
    ),
}


# --- OSM via Overpass: Residential areas (tiled) -----------------------
# The whole-corridor query times out on Overpass, so we split it into an
# n×n grid of smaller bounding boxes and cache each tile separately.
# Increase n if you still get timeouts; each tile takes ~5 s.
def residential(n=4):
    s, w, nn, e = map(float, BBOX.split(","))
    os.makedirs(os.path.join(OUT, "_tiles"), exist_ok=True)
    seen, feats, missing = set(), [], 0
    for i in range(n):
        for j in range(n):
            cache = os.path.join(OUT, "_tiles", f"res_{i}_{j}.geojson")
            if not os.path.exists(cache):
                # each tile is 1/n of the full corridor in both directions
                tile = f"{s+(nn-s)*i/n},{w+(e-w)*j/n},{s+(nn-s)*(i+1)/n},{w+(e-w)*(j+1)/n}"
                try:
                    json.dump(lib.to_geojson(lib.overpass(f'(way["landuse"="residential"]({tile}););')),
                              open(cache, "w", encoding="utf-8"))
                except Exception as ex:
                    print("tile", i, j, "FAILED", ex, flush=True)
                    missing += 1
                    continue
                time.sleep(5)
            for f in json.load(open(cache, encoding="utf-8"))["features"]:
                if f["properties"]["osm_id"] not in seen:
                    seen.add(f["properties"]["osm_id"])
                    feats.append(f)
            print("tile", i, j, "ok", len(feats), flush=True)
    if missing:
        raise RuntimeError(f"{missing} tiles missing, re-run later")
    return {"type": "FeatureCollection", "features": feats}


def save(name, gj):
    json.dump(gj, open(os.path.join(OUT, name + ".geojson"), "w", encoding="utf-8"))
    print("saved", name, len(gj["features"]), "features")


# --- run ---------------------------------------------------------------
if not os.path.exists(os.path.join(OUT, "water_resource_zones.geojson")):
    try:
        save("water_resource_zones", water_resource_zones())
    except Exception as ex:
        print("FAILED water_resource_zones", ex)

if not os.path.exists(os.path.join(OUT, "residential.geojson")):
    try:
        save("residential", residential())
    except Exception as ex:
        print("FAILED residential", ex)

if not os.path.exists(os.path.join(OUT, "boundaries.geojson")):
    save("boundaries", lads())

for name, body in OSM.items():
    if os.path.exists(os.path.join(OUT, name + ".geojson")):
        continue
    try:
        save(name, lib.to_geojson(lib.overpass(body)))
    except Exception as ex:
        print("FAILED", name, ex)
    time.sleep(10)
