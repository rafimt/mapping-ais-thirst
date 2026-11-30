# Milestone 1: status against the contract

Mapping AI's Thirst, London to Slough corridor. Prepared 30 Nov 2026 for the 2 Dec deadline. This is a draft for review.

Status key: **Done**, **Partly**, **Not yet**. Evidence points to files in this repository.

| # | Contract requirement | Status | Evidence and what is missing |
|---|---|---|---|
| 1 | Open spatial data sourced, clipped to the corridor and cleaned | **Done, with one flag** | See section 1. The regulatory boundary layer has no licence stated by its publisher. |
| 2 | List of sources with licence and attribution for each dataset | **Done** | `docs/SOURCES.csv`. One row per dataset, with licence and attribution. The same attributions are shown in the map footer. |
| 3 | Short note on which figures are estimates, and how | **Done** | `docs/ESTIMATES_NOTE.md` (short, for the client). Full method and evidence: `docs/water_estimation.md`. |
| 4 | Working Leaflet web map, live link, a toggle per layer, own colour per layer | **Partly** | The map works locally (`web/`, React and Leaflet). Every layer has its own toggle and colour (`web/src/layers.js`). **No live link yet**: it needs the GitHub repository and GitHub Pages (workflow ready in `.github/workflows/pages.yml`). |
| 5 | Water demand shown at each data centre, estimates clearly marked | **Done** | Circle area follows estimated litres per day for all 104 sites. Every figure is tagged "ESTIMATE". Solid outline: power from a cited source. Dashed outline: power guessed from building footprint. Low, Central and High scenarios. |
| 6 | GitHub repository, owned by or shared with the client | **Not yet** | A local git repository exists with nothing committed. It must be created on GitHub, shared with the client, and pushed. |
| 7 | Loom recordings by 2 Dec: sourcing data, cleaning in QGIS, building and styling the web layers | **Not yet** | None recorded. Topics and steps for each are in `docs/LOOM_GUIDE.md`. |

## 1. Data layers

| Layer | Source | Features | Clipped to corridor | Notes |
|---|---|---|---|---|
| Data centres | OpenStreetMap | 104 sites | Yes | 119 building outlines grouped into sites by name. OpenStreetMap typo "CryrusOne" corrected. |
| Water and wastewater works | OpenStreetMap | 77 | Yes | Water supply and treatment sites. |
| Pumping stations, towers | OpenStreetMap | 323 | Yes | Water supply sites. |
| Reservoirs | OpenStreetMap | 178 | Yes | |
| Rivers | OpenStreetMap | 1,348 | Yes | |
| River catchments | Environment Agency (WFD Cycle 2) | 76 | Yes, cut at the box edge | |
| Residential areas | OpenStreetMap | 6,499 | Yes | Areas over 2 ha, simplified. 39,709 downloaded. |
| Local authority boundaries | ONS (Dec 2024) | 49 | Yes, cut at the box edge | The administrative boundaries. |
| **Regulatory boundaries (water companies)** | Environment Agency Water Resource Zones | 11 | Yes | **Added, flagged: the publisher states "No Licence Provided".** Planning zones, not legal supply areas. Off by default in the map. |

Corridor box: south 51.35, west -0.75, north 51.70, east 0.10 (WGS84). All data is in WGS84, and every layer was checked to sit inside the box. A QGIS project with all layers is at `qgis/mapping_ais_thirst.qgz`.

### Regulatory boundaries: added with a flag
- Source: Environment Agency **Water Resource Zones**. Eleven zones lie in the corridor: Thames Water (London; Slough, Wycombe and Aylesbury), Affinity Water (six zones), SES Water, South East Water (Bracknell) and Essex and Suffolk Water. A twelfth, Severn Trent (strategic grid), only touches the edge of the box and is cut out.
- **Licence:** the dataset page states "No Licence Provided". The layer is flagged in the map (name, legend, footer) and in `docs/SOURCES.csv`. Confirm reuse with the Environment Agency before publishing or printing it.
- **What the zones are:** water-resource planning zones (supply operating boundaries), not necessarily the legal supply areas.
- Attribution on the page: "Contains Environment Agency information © Environment Agency and/or database rights." and "Some information used in this dataset is © water companies".
- Dataset page: https://ckan.publishing.service.gov.uk/dataset/water-resource-zones168

## 2. Estimates in one paragraph
Water use at every data centre is calculated, not measured. Power is a cited figure at 25 of 104 sites and a footprint-based guess at the other 79. The formula is litres per day = MW x 24 x utilisation / PUE x WUE. Only the Central WUE of 0.36 L/kWh (US average, Lawrence Berkeley National Laboratory 2024) is read from a source. The High WUE of 1.8 is an assumption. Details and limits are in `docs/ESTIMATES_NOTE.md`.

## 3. What was built early (milestone 2 items)
- Shared notes: visitors can add notes without an account. An admin signs in with a password, sees all notes, deletes them, and exports CSV and GeoJSON. Protection is enforced by database rules in `docs/schema.sql`. Tested against a mocked backend only, not a real Supabase project.

## 4. To finish before 2 Dec
1. Ask the Environment Agency to confirm reuse of the Water Resource Zones (no licence stated).
2. Create the GitHub repository, share it with the client, and push.
3. Enable GitHub Pages and send the live link.
4. Record the three Looms (`docs/LOOM_GUIDE.md`).
5. Tell the client plainly: 79 of 104 sites use a footprint-based power guess, and no site has measured water use.
