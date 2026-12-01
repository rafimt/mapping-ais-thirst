# Loom recording guide

The contract asks for unlisted Loom links shared on Upwork **as each stage is finished**, not saved up until the end. Faith is learning these tools herself, so show each step slowly and say why you do it.

**Milestone 1 (by Wed 2 Dec): recordings 1 to 3. Milestone 2 (by Thu 10 Dec): recordings 4 to 6.**

General rules for every recording
- Set Loom to unlisted. Name each one "Mapping AI's Thirst, N. title".
- Close private tabs (Upwork, email). Hide your meeting-prep PDF. Zoom the browser to 125%.
- Say what you will do, do it, then say what you checked. Keep mistakes in if you fix them; they teach more than a perfect run.
- Be honest about gaps (see "Say plainly" at the end).
- Cut each recording at 20 to 40 minutes. Post each link in Upwork straight after recording.

---

## 1. Sourcing the data (about 25 min) — milestone 1
Goal: show where every layer comes from and why you trust it.

1. **The brief (2 min).** Open the contract. Name the layers: data centres, water supply and treatment sites, reservoirs, rivers, catchments, residential areas, administrative and regulatory boundaries.
2. **Open data and licences (4 min).** Open `docs/SOURCES.csv`. For each source say licence and attribution. Explain ODbL (OpenStreetMap) and Open Government Licence (Environment Agency, ONS), and why the footer on the map carries those statements.
3. **OpenStreetMap through Overpass (8 min).** Open `fetch_data.py` and `fetch_more.py`. Show the study box `51.35,-0.75,51.70,0.10` (south, west, north, east). Show one query, for example `telecom=data_center`, and explain tags. Run it or show the saved `.geojson`. Mention that Overpass servers go down, and what you did (tiles, cache, another mirror).
4. **Environment Agency catchments (4 min).** Show the dataset page on environment.data.gov.uk, the licence line and attribution statement, and the downloaded zip (British National Grid, EPSG:27700).
5. **ONS boundaries (3 min).** Show the ONS Open Geography portal and the Local Authority Districts December 2024 layer.
6. **Data centre power (4 min).** Open `data/dc_power.csv`. Show one row, open its source URL and find the number on the page. Explain why only 25 of 104 sites have a figure and why the rest are shown as having no public MW figure.
7. **Wrap up (1 min).** Water-company boundaries: explain the added layer and its licence flag (see below).

## 2. Cleaning in QGIS (about 30 min) — milestone 1
Project file: `qgis/mapping_ais_thirst.qgz` (rebuild with `make_qgis_project.py`).
The cleaning in this repo was scripted in Python (`build_web_data.py`). Show it in QGIS too, so Faith sees the same steps with a visual tool. Say clearly which parts are script and which you are doing by hand.

1. **Open the project (3 min).** Open the `.qgz`. Point out the 9 layers and the project CRS (EPSG:4326).
2. **Check CRS (4 min).** Add the original EA zip. Open Layer Properties > Information. Show it is EPSG:27700. Reproject: Vector > Data Management Tools > Reproject Layer to EPSG:4326.
3. **Clip to the corridor (5 min).** Draw or enter the study box. Run Vector > Geoprocessing Tools > Clip. Compare feature counts and extents before and after. This is what `build_web_data.py` does with `clip(CORRIDOR)`.
4. **Check geometry validity (4 min).** Vector > Geometry Tools > Check Validity on catchments and residential. Explain what an invalid polygon is and what you would do (Fix Geometries).
5. **Clean the data centres (6 min).** Open the OpenStreetMap data centre layer: 119 building outlines. Show duplicates and unnamed buildings. Explain grouping by name into 104 sites, and the "CryrusOne" typo fix. Open the attribute table of the cleaned layer.
6. **Simplify and size (3 min).** Show Simplify on residential and how file size drops. Explain why the web map needs small files.
7. **Style (3 min).** Open one layer's Symbology. Show that the colours match the web map. Say that sizing data centre circles by published power (MW) is done in the web app, not in QGIS.
8. **Wrap up (2 min).** Show the cleaned files in `web/public/data`.

## 3. Building and styling the web layers (about 40 min) — milestone 1
Folder: `web/`. Run `npm install` then `npm run dev`.

1. **Tour of the map (4 min).** Layers on and off. Open a data centre card: the MW figure, whether it is IT load or facility power, and the source link. A solid red circle means a cited MW; a dashed grey circle means no public MW was found.
2. **Project structure (5 min).** `src/layers.js` (one entry per layer: colour, type, source note), `src/MapView.jsx` (Leaflet), `src/App.jsx` (sidebar), `src/power.js` (circle size from MW), `public/data` (the GeoJSON).
3. **Add or restyle a layer (10 min).** Edit one entry in `layers.js`: change a colour, save, show the browser update. Explain the draw order (the list order is the layer order).
4. **Circle size (8 min).** Open `power.js`. Show that circle area is proportional to the published MW and that nothing else is used. Explain why no litres are calculated (the inputs are not public). Run `npm test`.
5. **Colour logic and legend (5 min).** Why each layer has its own colour, and the greyscaled basemap so layers stand out.
6. **Attribution (3 min).** Show the footer and say why it is legally required.
7. **Build and deploy (5 min).** `npm run build`, and the GitHub Pages workflow in `.github/workflows/pages.yml`. Show the live link: https://rafimt.github.io/mapping-ais-thirst/

---

## 4. Power data and why water use is not calculated (about 25 min) — recommended, not in the contract list
Open `docs/water_estimation.md` and `docs/ESTIMATES_NOTE.md`. Show how a MW figure is verified (open the source page, find the number), the sources that were rejected and why, and which published figures were reviewed but not used. Show how to add a sourced MW row to `data/dc_power.csv` and re-run `python build_web_data.py`.

## 5. Shared annotations and admin (about 25 min) — milestone 2
1. Create a free Supabase project. Run `docs/schema.sql` after replacing `ADMIN_EMAIL_HERE`.
2. Authentication > Users: add the admin user. Turn off "Allow new users to sign up".
3. Copy `web/.env.example` to `web/.env` and fill in the project URL and anon key. (For the live site, put them in GitHub repository secrets.)
4. Show a visitor adding a note (no account). Show the admin signing in, seeing all notes, exporting CSV and GeoJSON, and deleting one. Explain that security is enforced by the database rules, not by hiding buttons.

## 6. Print poster export (about 25 min) — milestone 2
Open `qgis/mapping_ais_thirst.qgz`. Create a Print Layout at A1 or A0, add map, title, legend, scale bar and attributions, and export to PDF at high resolution. Follow the poster sections the contract names: introduction, methods, results, conclusion, and a short note on what should and should not be included on the platform.

---

## Say plainly in the recordings
- 25 of 104 data centres have a sourced power figure; the other 79 have none published.
- No litres of water use are shown: water use, cooling type, utilisation and PUE are not public for these sites.
- The residential layer comes from OpenStreetMap, over 2 ha, simplified.
- Water-company boundaries: added from Environment Agency Water Resource Zones, off by default in the web map. The publisher states "No Licence Provided", and reuse is not yet confirmed. They are planning zones, not necessarily legal supply areas.
