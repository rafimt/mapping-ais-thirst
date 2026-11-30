"""Downloads real open data for the London-Slough corridor into ./data.
Run on your own computer with internet:  python fetch_data.py
"""
import json, os, urllib.parse, urllib.request

BBOX = "51.35,-0.75,51.70,0.10"  # south, west, north, east
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)
MIRRORS = ["https://overpass-api.de/api/interpreter",
           "https://overpass.private.coffee/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter"]

QUERIES = {
  "data_centres": f'(nwr["telecom"="data_center"]({BBOX});nwr["building"="data_center"]({BBOX}););',
  "reservoirs":   f'(nwr["water"="reservoir"]({BBOX});nwr["landuse"="reservoir"]({BBOX}););',
  "rivers":       f'(way["waterway"="river"]({BBOX}););',
  "water_works":  f'(nwr["man_made"="water_works"]({BBOX});nwr["man_made"="wastewater_plant"]({BBOX}););',
}

def overpass(body):
    q = f"[out:json][timeout:90];{body}out geom tags;"
    data = urllib.parse.urlencode({"data": q}).encode()
    for url in MIRRORS:
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "rmt-water-map/0.1"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:
            print("  mirror failed", url, e)
    raise RuntimeError("All Overpass mirrors failed")

def to_geojson(osm):
    feats = []
    for e in osm["elements"]:
        props = dict(e.get("tags", {})); props["osm_id"] = f'{e["type"]}/{e["id"]}'
        if e["type"] == "node":
            geom = {"type": "Point", "coordinates": [e["lon"], e["lat"]]}
        elif e["type"] == "way" and "geometry" in e:
            c = [[p["lon"], p["lat"]] for p in e["geometry"]]
            closed = len(c) > 3 and c[0] == c[-1] and props.get("waterway") is None
            geom = {"type": "Polygon", "coordinates": [c]} if closed else {"type": "LineString", "coordinates": c}
        elif e["type"] == "relation":
            rings = []
            for m in e.get("members", []):
                if m.get("role") == "outer" and "geometry" in m:
                    rings.append([[[p["lon"], p["lat"]] for p in m["geometry"]]])
            if not rings: continue
            geom = {"type": "MultiPolygon", "coordinates": rings}
        else:
            continue
        feats.append({"type": "Feature", "properties": props, "geometry": geom})
    return {"type": "FeatureCollection", "features": feats}

import time
for name, body in QUERIES.items():
    path = os.path.join(OUT, name + ".geojson")
    if os.path.exists(path):
        print("Skipping", name, "(already downloaded)"); continue
    print("Downloading", name)
    try:
        gj = to_geojson(overpass(body))
        with open(path, "w", encoding="utf-8") as f:
            json.dump(gj, f)
        print("  saved", len(gj["features"]), "features")
    except Exception as e:
        print("  FAILED", name, e, "(run the script again later)")
    time.sleep(10)  # be polite, Overpass limits fast repeat requests
print("\nDone. Run again to retry any failed layer. Catchments are a manual step, see README.md")
