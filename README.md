# Mapping AI's Thirst

Interactive map of AI data centres, water and governance, London to Slough. React + Leaflet (Vite).

**Live map:** https://rafimt.github.io/mapping-ais-thirst/
**3D map:** https://rafimt.github.io/mapping-ais-thirst/3d.html

## Run it
```
cd web
npm install
npm run dev        # http://localhost:5173
npm run build      # static site in web/dist, host on Vercel or GitHub Pages
npm test           # circle size unit tests
```

## Data pipeline (Python, needs geopandas)
1. `python fetch_data.py` data centres, reservoirs, rivers, water works (OpenStreetMap).
2. `python fetch_more.py` ONS local authority boundaries, OSM residential areas, OSM pumping stations and towers.
3. `python prepare_catchments.py <EA zip>` river catchments (Environment Agency).
4. `python build_web_data.py` cleans everything into `web/public/data`.

## Power and water
The map shows published power (MW), with a source for each figure. Estimated daily water use is shown for sites with published MW, using Equinix 2023 WUE (1.4 L/kWh); actual consumption not public for any site. Method and limits: `docs/water_estimation.md`.
Add sourced power sizes to `data/dc_power.csv` (`name,mw,basis,confidence,source,url`; basis is `it` or `facility`) and re-run step 4.

## Shared notes
Make a free Supabase project, run `docs/schema.sql`, copy `web/.env.example` to `web/.env` and fill in the URL and anon key.
Without them, notes are saved in one browser only. Export buttons give CSV and GeoJSON.

## Data sources
OpenStreetMap contributors (ODbL). Environment Agency and ONS open data (Open Government Licence).
