# Which figures are estimates, and how they were estimated

Mapping AI's Thirst, London to Slough corridor. Draft for review, 30 Nov 2026. The full method and evidence are in `water_estimation.md`. Every claim below was checked against the project data and sources.

## 1. Which figures on the map are estimates?

| Figure | Estimate? | Where it comes from |
|---|---|---|
| Water use at every data centre | **Yes, all 104 sites** | Calculated, never measured. No operator publishes site-level water use for these sites, and none was found. The map labels each figure "ESTIMATE". |
| Power (MW) at 79 of 104 data centres | **Yes** | No published figure could be verified. Power is guessed from building footprint. These sites have a dashed circle outline. |
| Power (MW) at 25 data centres | No, it comes from a cited source (21 operator pages, 4 third-party listings) | Solid circle outline. See the table in section 6. Google Waltham Cross (88 MW) is an Epoch AI satellite-based estimate, not a Google figure. |
| Data centre locations and building footprints | No | OpenStreetMap contributors |
| Rivers, reservoirs, water and wastewater works, pumping stations and towers | No | OpenStreetMap contributors |
| Residential areas | No | OpenStreetMap contributors (areas over 2 ha, simplified) |
| River catchments | No | Environment Agency |
| Local authority boundaries | No | Office for National Statistics |

## 2. How was water use estimated?

```
litres per day = power in MW x 24 hours x utilisation / PUE x WUE
```

- **WUE** (water usage effectiveness) is litres of water consumed on site per kWh of IT power.
- **PUE** (power usage effectiveness) is total facility energy divided by IT energy. The PUE step is skipped where the cited power figure is already IT load.
- **Utilisation** is the share of design power actually drawn.
- **Power** is the cited MW figure where there is one. Otherwise it is guessed from building footprint: 1.0, 2.5 or 5.0 kW per m² for the Low, Central and High cases.

Three scenarios give a range, not one number:

| | Utilisation | PUE | WUE (L/kWh) |
|---|---|---|---|
| Low | 0.5 | 1.5 | 0.1 |
| Central | 0.6 | 1.4 | 0.36 |
| High | 0.8 | 1.3 | 1.8 |

## 3. Which inputs are sourced and which are assumptions?

- **WUE 0.36 (Central):** the US average site WUE in the Lawrence Berkeley National Laboratory *2024 United States Data Center Energy Usage Report* (LBNL-2001637), read in the report text.
- **WUE 0.1 (Low):** consistent with the same report, which says some hyperscale facilities report 0.1 to 0.3 L/kWh.
- **WUE 1.8 (High):** an **assumption**. It is widely quoted, but its source was not verified. The High case is therefore not a sourced value.
- **Utilisation, PUE and footprint power density:** **modelling assumptions**, not published site data.

## 4. How reliable are the numbers?

- Use them for relative size and order of magnitude, not as measurements.
- The Low to High range is wide on purpose, because the cooling type is unknown for most sites. Waterless or closed-loop sites use little water, evaporative sites use far more. A survey of 73 English sites found 51% use waterless cooling (techUK and Environment Agency, via press coverage; the full report was not read).
- The least certain parts: the Google Waltham Cross figure (a third-party estimate from satellite imagery and a cooling model) and the Virtus per-building figures (the Virtus pages give them without an IT-load label; only the campus totals say "IT load"; the page does not say what is built or planned).

## 5. What is not covered

- **Consumption only:** the figures cover water consumed on site, not water withdrawn, and exclude water used to generate the electricity.
- **US benchmark:** the 0.36 is a US average applied to UK sites. UK climate is cooler, so UK values may be lower.
- **Capacity, not measured use:** the MW figures are design or capacity figures. None of the sites has measured consumption over time.
- **Gaps:** 79 sites use the footprint guess. Operators, council planning documents or Thames Water's own data-centre figures would improve them.

## 6. Sites with a cited power figure (25)

| Site | MW | Basis | Source type | Source |
|---|---|---|---|---|
| CyrusOne LON2 | 14 | IT load | operator | https://www.cyrusone.com/data-centers/emea/london-uk-lon2 |
| CyrusOne LON3 | 9 | IT load | operator | https://www.cyrusone.com/data-centers/emea/london-uk-lon3 |
| CyrusOne LON4 | 18 | IT load | operator | https://www.cyrusone.com/data-centers/emea/london-uk-lon4 |
| CyrusOne LON5 | 18 | IT load | operator | https://www.cyrusone.com/data-centers/emea/london-uk-lon5 |
| CyrusOne London 1 | 9 | IT load | operator | https://www.cyrusone.com/data-centers/emea/london-uk-lon1 |
| Google Datacentre Waltham Cross | 88 | IT load | third-party estimate (Epoch AI) | https://epoch.ai/data/ai-data-centers/directory/google-waltham-cross |
| Iron Mountain LON-2 | 27 | facility power | operator (label not stated) | https://www.ironmountain.com/en-gb/data-centers/locations/london-data-center |
| Iron Mountain London LON-1 | 8.7 | facility power | operator (label not stated) | https://www.ironmountain.com/en-gb/data-centers/locations/london-data-center |
| NTT Slough 2 | 1.8 | IT load | operator | https://www.nttdata.com/en-ae/services/global-data-centers/global-locations/emea/london-data-centers/slough-2-data-center |
| NTT Slough 3 | 2.7 | IT load | operator | https://www.nttdata.com/en-us/services/global-data-centers/global-locations/emea/london-data-centers/slough-3-data-center |
| Pulsant Maidenhead | 1 | IT load | operator (page is the SE-2 site) | https://www.pulsant.com/services/colocation/maidenhead-datacentre/ |
| Serverfarm LON1 â€“ London Data Center | 11.4 | IT load | operator | https://www.serverfarmllc.com/london-data-center/ |
| Telehouse North Two | 18.5 | facility power | third-party (Baxtel table) | https://baxtel.com/data-center/telehouse-london-docklands-north-east-west |
| Telehouse South | 18 | facility power | operator (label not stated) | https://www.telehouse.net/data-centre-services/uk/london/ |
| Telehouse West | 8 | facility power | third-party (Baxtel table) | https://baxtel.com/data-center/telehouse-london-docklands-north-east-west |
| VIRTUS LONDON9 | 24 | IT load | operator | https://virtusdatacentres.com/locations/slough-campus |
| VIRTUS London 11 | 13.3 | IT load | operator | https://virtusdatacentres.com/locations/slough-campus |
| VIRTUS London 4 | 26.6 | IT load | operator | https://virtusdatacentres.com/locations/slough-campus |
| Verizon UK5 | 2.4 | facility power | third-party (Inflect) | https://inflect.com/building/8245c50c-e79f-488d-9f59-c8ee34be8342/verizon/datacenter/business-centre-uk5 |
| Virtus London 10 | 6.6 | IT load | operator | https://virtusdatacentres.com/locations/slough-campus |
| Virtus London 12 | 21 | IT load | operator | https://virtusdatacentres.com/locations/slough-campus |
| Virtus London 3 | 7.2 | IT load | operator | https://virtusdatacentres.com/locations/slough-campus |
| Virtus London5 | 24 | IT load | operator | https://virtusdatacentres.com/locations/stockley-park-campus |
| Virtus London6 | 16 | IT load | operator | https://virtusdatacentres.com/locations/stockley-park-campus |
| Virtus London7 | 32.5 | IT load | operator | https://virtusdatacentres.com/locations/stockley-park-campus |

Figures were found in each source's text on 27 to 30 Nov 2026. Third-party listings are the least reliable and should be checked against the operator before publication.
