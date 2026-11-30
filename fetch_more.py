"""Adds the layers fetch_data.py does not cover: ONS local authority boundaries, OSM residential
areas and OSM water supply sites. Run: python fetch_more.py   (needs internet; skips existing files)"""
import json, os, time, urllib.parse, urllib.request
import fetch_data_lib as lib

OUT = lib.OUT
BBOX = lib.BBOX
ONS = ("https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/"
       "Local_Authority_Districts_December_2024_Boundaries_UK_BUC/FeatureServer/0/query")

def lads():
    s, w, n, e = BBOX.split(",")
    q = dict(where="1=1", geometry=f"{w},{s},{e},{n}", geometryType="esriGeometryEnvelope", inSR=4326,
             spatialRel="esriSpatialRelIntersects", outFields="LAD24CD,LAD24NM", outSR=4326, f="geojson")
    with urllib.request.urlopen(ONS + "?" + urllib.parse.urlencode(q), timeout=120) as r:
        gj = json.load(r)
    for f in gj["features"]:
        f["properties"] = {"code": f["properties"]["LAD24CD"], "name": f["properties"]["LAD24NM"]}
    return gj

OSM = {
  "water_supply": f'(nwr["man_made"="water_tower"]({BBOX});nwr["man_made"="pumping_station"]({BBOX});'
                  f'nwr["man_made"="storage_tank"]["content"="water"]({BBOX});nwr["man_made"="reservoir_covered"]({BBOX}););',
}

def save(name, gj):
    json.dump(gj, open(os.path.join(OUT, name + ".geojson"), "w", encoding="utf-8"))
    print("saved", name, len(gj["features"]))

WRZ = ("https://environment.data.gov.uk/spatialdata/water-resource-zones/ogc/features/v1/"
       "collections/Water_Resource_Zones/items")

def water_resource_zones():
    """Environment Agency Water Resource Zones (publisher states 'No Licence Provided'), GeoJSON in WGS84."""
    s, w, n, e = BBOX.split(",")
    q = urllib.parse.urlencode({"f": "json", "bbox": f"{w},{s},{e},{n}", "limit": 100})
    with urllib.request.urlopen(WRZ + "?" + q, timeout=180) as r:
        return json.load(r)

def residential(n=4):
    """Whole-corridor query times out, so fetch an n x n grid of tiles. Finished tiles are cached in
    data/_tiles, so a re-run after an Overpass outage only fetches the missing ones."""
    s, w, nn, e = map(float, BBOX.split(","))
    os.makedirs(os.path.join(OUT, "_tiles"), exist_ok=True)
    seen, feats, missing = set(), [], 0
    for i in range(n):
        for j in range(n):
            cache = os.path.join(OUT, "_tiles", f"res_{i}_{j}.geojson")
            if not os.path.exists(cache):
                tile = f"{s+(nn-s)*i/n},{w+(e-w)*j/n},{s+(nn-s)*(i+1)/n},{w+(e-w)*(j+1)/n}"
                try:
                    json.dump(lib.to_geojson(lib.overpass(f'(way["landuse"="residential"]({tile}););')), open(cache, "w", encoding="utf-8"))
                except Exception as ex:
                    print("tile", i, j, "FAILED", ex, flush=True); missing += 1; continue
                time.sleep(5)
            for f in json.load(open(cache, encoding="utf-8"))["features"]:
                if f["properties"]["osm_id"] not in seen:
                    seen.add(f["properties"]["osm_id"]); feats.append(f)
            print("tile", i, j, "ok", len(feats), flush=True)
    if missing: raise RuntimeError(f"{missing} tiles missing, re-run later")
    return {"type": "FeatureCollection", "features": feats}

if not os.path.exists(os.path.join(OUT, "water_resource_zones.geojson")):
    try: save("water_resource_zones", water_resource_zones())
    except Exception as ex: print("FAILED water_resource_zones", ex)
if not os.path.exists(os.path.join(OUT, "residential.geojson")):
    try: save("residential", residential())
    except Exception as ex: print("FAILED residential", ex)
if not os.path.exists(os.path.join(OUT, "boundaries.geojson")):
    save("boundaries", lads())
for name, body in OSM.items():
    if os.path.exists(os.path.join(OUT, name + ".geojson")): continue
    try: save(name, lib.to_geojson(lib.overpass(body)))
    except Exception as ex: print("FAILED", name, ex)
    time.sleep(10)
