# How the data was downloaded, extracted and transformed (and how to repeat it in QGIS)

Mapping AI's Thirst, London to Slough corridor. For the client, Faith.

**Important to know.** The cleaning in this project was done with Python scripts (`fetch_data.py`, `fetch_more.py`, `prepare_catchments.py`, `build_web_data.py`). Section 4 gives the same steps as QGIS menu actions so you can repeat and check them. Those QGIS steps match what the scripts do, but they were written from the scripts, and the exact menu names can differ slightly between QGIS versions (the finished project file `qgis/mapping_ais_thirst.qgz` was built and reopened with QGIS 3.40; the menu steps in section 4 were not run in the QGIS window).

## 1. The study area
Every layer is cut to one box in WGS84 (EPSG:4326):

| South | West | North | East |
|---|---|---|---|
| 51.35 | -0.75 | 51.70 | 0.10 |

In QGIS this extent is written `-0.75,0.10,51.35,51.70 [EPSG:4326]` (west, east, south, north).

## 2. Where each layer comes from

| Layer | Source | How it was downloaded | Raw file (`data/`) |
|---|---|---|---|
| Data centres | OpenStreetMap | Overpass query: `telecom=data_center` or `building=data_center` inside the box | `data_centres.geojson` (119 building outlines) |
| Reservoirs | OpenStreetMap | `water=reservoir` or `landuse=reservoir` | `reservoirs.geojson` (178) |
| Rivers | OpenStreetMap | `waterway=river` (ways) | `rivers.geojson` (1,348) |
| Water and wastewater works | OpenStreetMap | `man_made=water_works` or `man_made=wastewater_plant` | `water_works.geojson` (77) |
| Pumping stations, towers | OpenStreetMap | `man_made=water_tower`, `pumping_station`, `reservoir_covered`, or `storage_tank` with `content=water` | `water_supply.geojson` (323) |
| Residential areas | OpenStreetMap | `landuse=residential` (ways), downloaded in 16 smaller tiles because one request was too big | `residential.geojson` (39,709) |
| River catchments | Environment Agency, "WFD River Waterbody Catchments Cycle 2" | Downloaded the `geojson.zip` from the dataset page on environment.data.gov.uk | `WFD_River_Water_Body_Catchments_Cycle_2_Classification_2019.geojson.zip`, then `catchments.geojson` |
| Local authority boundaries | ONS Open Geography portal, Local Authority Districts December 2024, generalised (BUC) | Queried the ONS ArcGIS REST service for features intersecting the box; fields `LAD24CD` and `LAD24NM` | `boundaries.geojson` (51) |
| Water resource zones | Environment Agency, "Water Resource Zones" | Queried the OGC API Features service (`bbox`, GeoJSON) | `water_resource_zones.geojson` (12 zones touch the box) |
| Data centre power (MW) | Operator pages and third-party listings | Read by hand, one source URL per row | `dc_power.csv` |

Notes
- Overpass is a public OpenStreetMap query server. The scripts are in `fetch_data.py` (first four layers) and `fetch_more.py` (supply sites, residential areas, boundaries). The residential download used the maps.mail.ru Overpass mirror on 30 Nov 2026 because the main servers were down.
- The reservoir, river, works and catchment raw files were saved on 25 Nov 2026. Their fields (`id`, `@id`) look like Overpass Turbo exports run with the same queries as `fetch_data.py`. I did not record exactly how each was downloaded, so rerunning `fetch_data.py` is the reliable way to reproduce them.
- Licences and attributions for every layer are in `docs/SOURCES.csv`.

## 3. What was done to each layer

| Layer | Transformations, in order | Result |
|---|---|---|
| Data centres | 1. Drop outlines with neither a name nor an operator. 2. Fix the typo "CryrusOne" to "CyrusOne". 3. Group the building outlines into one site per name. 4. Add each site's total building footprint in m² (measured in EPSG:27700, British National Grid). 5. Replace the outlines with one point per site (the centroid). 6. Join sourced power (MW) from `dc_power.csv` by a cleaned name. 7. Clip to the box. | 104 sites in `data_centres.geojson`, plus a list in `docs/data_centre_inventory.csv` |
| Reservoirs | Remove duplicates by OpenStreetMap id, keep `name`, simplify by 0.00005 degrees, clip | 178 |
| Rivers | Keep `name`, simplify by 0.00005 degrees, clip | 1,348 |
| Water works | Keep name, type and operator, clip | 77 |
| Pumping stations, towers | Keep name, type and operator, clip | 323 |
| Residential areas | Drop areas under 20,000 m² (2 ha, measured in EPSG:27700), simplify by 0.0001 degrees, clip | 6,499 |
| Catchments | Read the file (EPSG:27700), reproject to EPSG:4326, keep catchments touching the box, simplify by 0.0002 degrees, keep the name, clip | 76 |
| Boundaries | Keep code and name, clip | 49 |
| Water resource zones | Build a label "company (zone)", drop the third coordinate, simplify by 0.0002 degrees, clip | 11 (one zone only touched the box edge) |

Everything ends in WGS84 (EPSG:4326), clipped to the box. The cleaned files are in `web/public/data`, which the map reads.

## 4. The same steps in QGIS

QGIS menu names below are for QGIS 3.40. Use Project > Properties > CRS to set the project to EPSG:4326 first.

### 4.1 Load the data
- **GeoJSON or CSV files:** Layer > Add Layer > Add Vector Layer, and pick the file. For `dc_power.csv` use Add Delimited Text Layer, with no geometry.
- **OpenStreetMap (instead of the saved files):** the QuickOSM plugin (Vector > QuickOSM). Enter key and value, for example key `telecom`, value `data_center`, set the extent to the box, and run. Repeat for each tag in section 2.
- **ONS boundaries:** Layer > Add Layer > Add ArcGIS REST Server Layer. Make a new connection to `https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services` and add "Local Authority Districts December 2024 Boundaries UK BUC".
- **Water resource zones:** Layer > Add Layer > Add WFS / OGC API - Features Layer. New connection to `https://environment.data.gov.uk/spatialdata/water-resource-zones/ogc/features/v1`, version OGC API - Features, then add `Water_Resource_Zones`. (This menu step was not run in the QGIS window.) The publisher states "No Licence Provided".
- **EA catchments:** download the zip from the EA dataset page, unzip, and add the GeoJSON.

### 4.2 Reproject (catchments only)
Vector > Data Management Tools > Reproject Layer. Input: the EA catchments. Target CRS: EPSG:4326. Check Layer Properties > Information first: the original is EPSG:27700.

### 4.3 Clip to the corridor
1. Processing Toolbox > Create Layer from Extent. Extent `-0.75,0.10,51.35,51.70 [EPSG:4326]`.
2. Vector > Geoprocessing Tools > Clip. Input: each layer. Overlay: the extent layer.
Compare the feature counts and extent before and after.

### 4.4 Check and repair geometry
Vector > Geometry Tools > Check Validity on the catchments and residential layers. If invalid shapes appear, run Processing Toolbox > Fix Geometries.

### 4.5 Remove small areas (residential)
Vector > Research Tools > Extract by Expression, with:
`area(transform($geometry, 'EPSG:4326', 'EPSG:27700')) >= 20000`

### 4.6 Simplify
Vector > Geometry Tools > Simplify. Tolerance is in degrees for EPSG:4326: 0.0001 for residential, 0.0002 for catchments, 0.00005 for rivers and reservoirs. Compare the file size before and after.

### 4.7 Build the data centre sites
1. In the data centres layer, make a cleaned name in the Field Calculator (Ctrl+I), new text field `key`:
   `regexp_replace(lower("name"), '[^a-z0-9]', '')`
   Fill empty names with the operator first, for example `coalesce("name", "operator" || ' (unnamed site)')`. Drop rows with neither.
2. Reproject the layer to EPSG:27700 and add a field `footprint_m2` with `area($geometry)`.
3. Vector > Geoprocessing Tools > Dissolve, on the field `key`. Use "Aggregate" statistics to sum `footprint_m2`.
4. Vector > Geometry Tools > Centroids, then reproject back to EPSG:4326.
5. Vector > Data Management Tools > Join Attributes by Field Value. Join `dc_power.csv` to the points, matching the cleaned `key` (apply the same `regexp_replace(lower(...))` expression to the CSV `name` column).
6. Sites with no match keep an empty `mw`. These are the 79 sites that use the footprint estimate.

### 4.8 Save
Right-click the layer > Export > Save Features As > GeoJSON, CRS EPSG:4326.

## 5. How to check your result
Expected feature counts after cleaning: data centres 104, reservoirs 178, rivers 1,348, water works 77, pumping stations and towers 323, residential 6,499, catchments 76, boundaries 49. Of the 104 data centres, 25 have a sourced power figure. Small differences are normal if OpenStreetMap has been edited since the download.

The project file `qgis/mapping_ais_thirst.qgz` has the finished layers with the map colours, for comparison.

## 6. Re-running the scripts
```
python fetch_data.py                       # data centres, reservoirs, rivers, water works
python fetch_more.py                       # supply sites, residential areas, boundaries
python prepare_catchments.py <EA zip>      # catchments
python build_web_data.py                   # clean, clip, write web/public/data and the inventory CSV
```
These need Python with `geopandas`. Overpass servers are sometimes down, so a download may need a retry.
