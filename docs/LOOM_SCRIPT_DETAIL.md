# Detailed Loom script — Mapping AI's Thirst

**Live map:** https://rafimt.github.io/mapping-ais-thirst/

Loom settings: unlisted. Title format: `Mapping AI's Thirst — [topic]`. Browser zoom 125%. Close private tabs. Post the link in Upwork immediately after recording.

---

## Recording: Full feature walkthrough (aim for 30–40 min)

### 1. Opening (2 min)

Say: "This is the interactive map I built for Mapping AI's Thirst. The map covers a corridor from London to Slough — the highest concentration of AI data centres in the UK. I'll walk through every feature, explain what you can download, and show you how the data was bounded."

Open: https://rafimt.github.io/mapping-ais-thirst/

The map opens in 3D view over Slough. The left sidebar lists layers grouped by theme.

---

### 2. The bounding box — what the map covers (3 min)

Say: "The study area is defined by a bounding box. The coordinates are:

- West: –0.75 (longitude)
- South: 51.35 (latitude)
- East: 0.10 (longitude)
- North: 51.70 (latitude)

In plain English: this is roughly Heathrow in the west to inner east London, and from the M25 south to Watford north. Every data layer — data centres, rivers, reservoirs, water works, catchments, boundaries — is clipped to this box. Nothing outside it is loaded.

If you want to extract the same area yourself from OpenStreetMap, open https://overpass-turbo.eu and use this bounding box: `51.35,-0.75,51.70,0.10` (in south, west, north, east order, which is what Overpass expects). The scripts `fetch_data.py` and `fetch_more.py` in the repository use exactly this box."

Show the map extent by zooming all the way out until you see the full corridor.

---

### 3. Basemap switcher (1 min)

Point to the **Basemap** section at the top of the left sidebar.

Say: "You can switch between Dark and Light. Dark is the default — it uses OpenFreeMap's vector tiles, which are open-source and free. Light switches to a lighter vector style from the same provider. No third-party API key is needed."

Click Dark → Light → Dark to demonstrate.

---

### 4. Data centres layer — circles and power (5 min)

Point to **Data centres** in the left sidebar under DATA CENTRES.

Say: "Every data centre found in OpenStreetMap within the corridor is shown as a circle. There are 104 sites total.

- A solid red circle means we found a published power figure in megawatts for that site, with a source.
- A small grey circle means no public power figure was found.
- Circle size is proportional to published power. Larger circle = more MW.

Click VIRTUS London 4 (one of the large red circles over Slough)."

Show the right panel opening with:
- Postcode, buildings count, footprint
- Power: 26.6 MW (IT load), confidence, source link — click "Open the source page" to show it opens the original document
- Water use estimate: 894 m³/day — say "This is estimated using Equinix's 2023 published Water Usage Effectiveness of 1.4 litres per kilowatt-hour. We multiply published MW × 1,000 × 1.4 × 24 hours. It is labelled as an estimate because actual consumption is not public."
- Local authority, river catchment, nearest water works

Say: "Only 25 of the 104 sites have a published power figure. Those 25 also have a water use estimate. The other 79 show 'No public power figure — cannot estimate.'"

---

### 5. 3D buildings (2 min)

Say: "The map shows 3D buildings using OpenFreeMap's vector tile data. Buildings with a height tagged in OpenStreetMap use that height. Buildings without a height tag default to 18 metres — a typical low-rise industrial or warehouse building."

Tilt the map (right-click and drag, or use the pitch control top-right). Pan around Slough trading estate to show the 3D effect.

Tick and untick the **3D buildings** checkbox to show before/after.

---

### 6. Water layers (4 min)

Under **WATER** in the sidebar, turn on each layer one at a time:

**Pumping stations, towers** — point and polygon layer from OpenStreetMap. Coloured by type: pumping station, covered reservoir, storage tank, water tower.

**Water and wastewater works** — treatment sites from OpenStreetMap.

**Rivers** — river network with a blue glow effect.

**Reservoirs** — polygon outlines of surface reservoirs.

**River catchments** — coloured polygons showing drainage catchments from the Environment Agency. Each catchment is a different colour so overlapping areas are visible.

Say: "These layers can be turned on and off independently. The draw order can also be changed — drag a layer up or down in the list to put it on top of or behind another."

---

### 7. Governance layers (3 min)

Under **GOVERNANCE**:

**Local authority boundaries** — ONS Local Authority Districts, December 2024.

**Water resource zones** — Environment Agency Water Resource Zones. Turn this on. Five zones are shown: Thames Water, Affinity Water, SES Water, South East Water, Essex and Suffolk Water, each in a distinct colour.

Say: "These are planning zones used by the regulator — they are not necessarily the legal supply boundaries. The publisher has not stated a licence, so reuse is flagged as unconfirmed in our source list."

---

### 8. People layer (1 min)

Under **PEOPLE**, turn on **Residential areas**.

Say: "This shows residential land use from OpenStreetMap, filtered to areas larger than 2 hectares and simplified. It is off by default because it is a large file — 3.4 MB. It loads the first time you turn it on."

---

### 9. Dashboard KPIs (2 min)

Scroll down past the map to the four KPI tiles.

Say: "The dashboard updates as you pan the map. It counts only what is in the current view.

- Data centres in view — total from OpenStreetMap
- With a sourced MW — how many have a published power figure
- Est. water use — total estimated daily water use in m³/day for sites in view with published MW
- Water works and reservoirs — combined count of water infrastructure in view"

Pan the map to London and watch the numbers update.

---

### 10. Bar charts (2 min)

Below the KPIs, three charts:

**Largest sourced power (MW)** — top 8 sites by published MW in view.
**How many sites have a sourced MW** — donut chart, red = sourced, grey = no public MW.
**Sourced MW by operator** — MW summed by operator for sites in view.

Say: "These only count sites currently visible on the map."

---

### 11. Notes (3 min)

Scroll to **Notes** in the left sidebar.

Say: "Anyone with the link can add a note by clicking the + Add a note button, then clicking a location on the map. Notes are saved in this browser only unless a Supabase shared backend is configured — which is a Milestone 2 feature."

Click + Add a note, click a point on the map, type a short note, save it. Show the pin appearing.

Say: "Notes can be exported. Click Export CSV or Export GeoJSON to download all notes as a file."

---

### 12. Downloading the data (3 min)

Say: "There are three ways to get data out of this map.

**1. Export notes** — in the Notes section, Export CSV and Export GeoJSON buttons download your placed notes.

**2. Download the GeoJSON layers directly** — all data files are served from the GitHub Pages site. You can download any layer by going to:
`https://rafimt.github.io/mapping-ais-thirst/data/[filename].geojson`

For example:
- Data centres: `data/data_centres.geojson`
- Reservoirs: `data/reservoirs.geojson`
- Rivers: `data/rivers.geojson`
- Water works: `data/water_works.geojson`
- River catchments: `data/catchments.geojson`
- Local authority boundaries: `data/boundaries.geojson`
- Residential areas: `data/residential.geojson`
- Water resource zones: `data/water_resource_zones.geojson`

Open any of those URLs in a browser and the file will download. You can open it in QGIS, ArcGIS, or any GIS tool.

**3. The source repository** — the full code and pipeline scripts are on GitHub at https://github.com/rafimt/mapping-ais-thirst. The README explains how to re-run the data pipeline."

Open `https://rafimt.github.io/mapping-ais-thirst/data/data_centres.geojson` in a new tab to show it loading.

---

### 13. Layer reordering (1 min)

Say: "In the left sidebar, every layer group has a drag handle. Drag a group up to draw it on top of others, or down to draw it behind. For example, drag Reservoirs above Rivers to see reservoir outlines on top of the river lines."

Demonstrate one drag.

---

### 14. Closing (2 min)

Say: "To summarise what this map gives you:
- 104 data centres mapped from OpenStreetMap, 25 with verified published power figures
- Estimated water use for those 25 sites using Equinix's published WUE
- Full water infrastructure: rivers, reservoirs, works, catchments, water resource zones
- Governance: local authority and regulatory boundaries
- 3D view, basemap switch, notes, and download links for all GeoJSON files
- All data is clipped to the London–Slough corridor bounding box: west –0.75, south 51.35, east 0.10, north 51.70

The live map is at https://rafimt.github.io/mapping-ais-thirst/

Milestone 2 will add shared collaborative notes with admin controls."

---

## Say plainly if asked

- 25 of 104 sites have a sourced power figure; 79 have none published.
- Water use estimates use Equinix 2023 WUE (1.4 L/kWh), applied only to published MW. Not specific to London cooling conditions.
- Water resource zone licence: not stated by the publisher. Flag this if Faith asks about reuse.
- Bounding box for Overpass: `51.35,-0.75,51.70,0.10` (south, west, north, east).
