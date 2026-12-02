"""Downloads OSM data for the London-Slough corridor into ./data via Overpass API.
Run:  python fetch_data.py
Skips any file that already exists — safe to re-run after a failure.
"""
import json, os, time
import fetch_data_lib as lib

# --- layers to fetch ---------------------------------------------------
# To add a new OSM layer:
#   1. Pick a filename (no extension) — this becomes data/<name>.geojson
#   2. Write the Overpass query body using lib.BBOX for the bounding box.
#      Format:  (nwr["key"="value"](BBOX););
#      nwr = node + way + relation (all OSM element types at once)
#      Use `way` instead of `nwr` for linear features like roads/rivers.
#   3. Add the entry below.
#   4. Register the layer in build_web_data.py so it reaches the web map.
QUERIES = {
    # data centres: match by telecom tag OR building tag (OSM is inconsistent)
    "data_centres": f'(nwr["telecom"="data_center"]({lib.BBOX});nwr["building"="data_center"]({lib.BBOX}););',

    # surface reservoirs: match by water tag OR landuse tag
    "reservoirs":   f'(nwr["water"="reservoir"]({lib.BBOX});nwr["landuse"="reservoir"]({lib.BBOX}););',

    # rivers: ways only — relations time out on this bbox
    "rivers":       f'(way["waterway"="river"]({lib.BBOX}););',

    # water treatment and wastewater plants
    "water_works":  f'(nwr["man_made"="water_works"]({lib.BBOX});nwr["man_made"="wastewater_plant"]({lib.BBOX}););',
}

for name, body in QUERIES.items():
    path = os.path.join(lib.OUT, name + ".geojson")
    if os.path.exists(path):
        print("Skipping", name, "(already downloaded)")
        continue
    print("Downloading", name)
    try:
        gj = lib.to_geojson(lib.overpass(body))
        with open(path, "w", encoding="utf-8") as f:
            json.dump(gj, f)
        print("  saved", len(gj["features"]), "features")
    except Exception as e:
        print("  FAILED", name, e, "(run the script again later)")
    time.sleep(10)  # Overpass rate-limits fast repeat requests

print("\nDone. Run again to retry any failed layer.")
print("Next: python fetch_more.py  (boundaries, water supply, residential)")
print("Then: python prepare_catchments.py <EA zip>  (river catchments, manual download)")
