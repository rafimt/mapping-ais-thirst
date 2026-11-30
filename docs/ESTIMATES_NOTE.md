# Which figures are estimates, and how they were estimated

Mapping AI's Thirst, London to Slough corridor. Draft for review, 1 Dec 2026.

**Short answer: no figure on the map is an estimate.** The map shows only data that has a public source. Water use is **not calculated**, because the numbers needed to calculate it are not public for these sites.

## 1. What the data centre circles show
- **Solid red circle:** the power (MW) published for that site. Circle area is proportional to the MW. Click a circle for the figure, whether it is IT load or facility power, how reliable the source is, and a link to the source. **25 of 104 sites.**
- **Dashed grey circle:** no public power figure was found for that site. **79 of 104 sites.** No size is implied.

## 2. What is not calculated, and why
Water use at a data centre depends on several things that operators do not publish for these sites: the cooling type, how much of the site's power is actually used, the ratio of total to IT energy (PUE), and the water used per kWh (WUE). Nothing in the project assumes values for them, so **no litres per day are shown**.

The power figures are capacity or design figures, not measured use over time. Most are published by the operator. A few come from third-party listings, and one (Google Waltham Cross, 88 MW) is a satellite-based estimate by Epoch AI, not a Google figure; it is labelled that way on its card.

## 3. How the MW figures were found
Each figure was read in the text of its source page (operator pages, a financial filing, listings). Figures that could not be read on the page, that were campus totals or planned capacity, or where sources disagreed, were left out. The sites, figures, source types and links are in the table below, and the rejected ones are in `water_estimation.md`.

## 4. Published figures that were reviewed but are not used
For context only, never applied to a site: the US average on-site WUE of 0.36 L/kWh in the Lawrence Berkeley National Laboratory 2024 report, and its note that some hyperscale operators report 0.1 to 0.3 L/kWh. Applying a US average to UK sites would be an assumption, so the map does not do it.

## 5. What would allow a water figure
Measured or reported water use per site, from the operators, from Thames Water or the Environment Agency, or from planning documents that state cooling type and water demand. None was found. Until then, power (MW) is the only quantity shown.

## 6. Sites with a cited power figure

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
