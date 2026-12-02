"""Shared helpers used by fetch_data.py and fetch_more.py.
Not meant to be run directly.
"""
import json, os, urllib.parse, urllib.request

# --- bounding box -------------------------------------------------------
# Change these four values to target a different area.
# Order: south, west, north, east (decimal degrees, WGS84)
BBOX = "51.35,-0.75,51.70,0.10"  # London–Slough corridor

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)

# --- Overpass mirrors ---------------------------------------------------
# Tried in order; first to respond wins. Add/remove mirrors here if one
# goes down or you want to prefer a closer server.
MIRRORS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter",
           "https://overpass-api.de/api/interpreter",
           "https://overpass.private.coffee/api/interpreter",
           "https://overpass.kumi.systems/api/interpreter"]


def overpass(body):
    """Send one Overpass query body, return the parsed JSON response.

    `body` is the inner part of the query — the part between
    [out:json][timeout:90]; and out geom tags;
    Example:  '(nwr["telecom"="data_center"](51.35,-0.75,51.70,0.10););'
    """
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
    """Convert raw Overpass JSON to a GeoJSON FeatureCollection.

    Handles all three OSM element types:
      node     → Point
      way      → Polygon (if closed ring and not a waterway) or LineString
      relation → MultiPolygon (outer members only)

    All OSM tags become feature properties. osm_id is added as "type/id".
    """
    feats = []
    for e in osm["elements"]:
        props = dict(e.get("tags", {}))
        props["osm_id"] = f'{e["type"]}/{e["id"]}'

        if e["type"] == "node":
            geom = {"type": "Point", "coordinates": [e["lon"], e["lat"]]}

        elif e["type"] == "way" and "geometry" in e:
            c = [[p["lon"], p["lat"]] for p in e["geometry"]]
            # treat closed ring as polygon unless it is a waterway (river/stream = line)
            closed = len(c) > 3 and c[0] == c[-1] and props.get("waterway") is None
            geom = {"type": "Polygon", "coordinates": [c]} if closed else {"type": "LineString", "coordinates": c}

        elif e["type"] == "relation":
            # only outer rings; inner rings (holes) are dropped for simplicity
            rings = []
            for m in e.get("members", []):
                if m.get("role") == "outer" and "geometry" in m:
                    rings.append([[[p["lon"], p["lat"]] for p in m["geometry"]]])
            if not rings:
                continue
            geom = {"type": "MultiPolygon", "coordinates": rings}

        else:
            continue  # node with no coords, way with no geometry — skip

        feats.append({"type": "Feature", "properties": props, "geometry": geom})
    return {"type": "FeatureCollection", "features": feats}
