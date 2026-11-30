# How data centre water use is estimated

Operators almost never publish water use for a single site. Every figure on the map is an **estimate** and is labelled so. The code is `web/src/estimate.js`.

## Formula

```
litres per day = facility MW x 1000 x 24 x utilisation / PUE x WUE
```

- **facility MW**: a sourced figure if one is in `data/dc_power.csv`, otherwise building footprint (m², from OpenStreetMap) x power density (kW/m²).
- **utilisation**: share of design power really drawn.
- **PUE**: facility energy divided by IT energy. WUE is defined per IT kWh, so we divide by PUE.
- **WUE**: litres of water consumed on site per IT kWh.

## Scenarios

| | Density kW/m² | Utilisation | PUE | WUE L/kWh | Meaning |
|---|---|---|---|---|---|
| Low | 1.0 | 0.5 | 1.5 | 0.1 | Mostly waterless / closed loop |
| Central | 2.5 | 0.6 | 1.4 | 0.36 | US average site WUE |
| High | 5.0 | 0.8 | 1.3 | 1.8 | Evaporative cooling, busy site |

## Evidence

| Figure | Value | Source | Status |
|---|---|---|---|
| US average site WUE | 0.36 L/kWh to 2023, rising to 0.45-0.48 | LBNL, *2024 United States Data Center Energy Usage Report* (LBNL-2001637), pp. 44-48 | Read in the report text |
| Indirect water (power generation), US 2023 | 4.52 L/kWh | Same report, p. 57 | Read in the report text. US grid. UK grid is different, so not used |
| Hyperscale WUE reported | 0.1-0.3 L/kWh | Same report, p. 47 | Read in the report text |
| Equinix WUE 2023 | 1.07 portfolio, 1.63 evaporative sites | Equinix blog (Nov 2024), via search snippet | NOT VERIFIED: page returned 403 and was not read. Not used in any calculation. Do not cite until read |
| About 1.8 L/kWh "industry average" | 1.8 | Orange Business infographic, others | NOT VERIFIED, origin unclear. Used only as the High case, so the High scenario is an assumption, not a sourced value |
| English sites by cooling | 51% waterless, 64% under 10,000 m³/yr, 4% over 100,000 m³/yr (73 sites, built with the Environment Agency) | techUK, *Understanding data centre water use in England* (Aug 2025) | Read in ITPro and wired-gov press coverage. Full report needs a login and was not read |
| Thames Water Slough case | One proposed site applied for 25 L/s (about 2,160 m³/day) | Thames Water to Financial Times, 2022, via DCD | NOT VERIFIED, secondhand through search text. Not used in any calculation |
| Regional demand | Evaporative cooling for all planned sites in London and the South East could need about 10% of London's supply | Imperial College evidence, 2026 | NOT VERIFIED, search text only. Not used in any calculation |
| Per-person home water use | 136.5 L/person/day, England 2024-25 (140.3 dry-year adjusted) | Environment Agency, [Water resources 2024 to 2025](https://www.gov.uk/government/publications/water-resources-2024-2025-analysis-of-the-water-industrys-annual-water-resources-performance/water-resources-2024-to-2025-analysis-of-the-water-industrys-annual-water-resources-performance) | Seen in search result text, page not opened. Used for the "people" equivalent. No per-household figure is used because occupancy was not verified |

## What is weak

1. **Power is the biggest gap.** Footprint x density is a crude proxy, especially for multi-storey buildings. The low-to-high range is wide on purpose. Replace it per site with MW from operator pages, planning documents or the Thames Water data request. Add rows to `data/dc_power.csv` (`name,mw,basis,confidence,source,url`; basis is `it` or `facility`) and run `python build_web_data.py`.
2. **Cooling type is unknown per site.** WUE of 0 to 1.8 is a factor of many. Operator sustainability reports and planning applications often state it.
3. **Consumption vs withdrawal.** Figures above are consumption (water lost on site). Withdrawal is larger.
4. **Indirect water** (power station water) is not included. Say so on the poster.
5. **LBNL is US data.** UK climate is cooler, so UK WUE is probably lower than the US average.

## Best next sources to check by hand

- Environment Agency / Water Resources South East data on large abstraction licences near Slough.
- Thames Water annual report and the data-centre demand exercise (108 large sites).
- Operator reports: Equinix, Digital Realty, CyrusOne, Virtus, Global Switch, Telehouse. Look for MW and WUE per campus.
- Planning applications on Slough, Hillingdon, Ealing, Tower Hamlets council portals (MW and cooling are often stated).

## Sourced power figures (data/dc_power.csv)

Checked 27 Nov 2026 by fetching each page and finding the number in its text. 25 of 104 sites have a figure. All others use the footprint estimate and are marked as such.

| Group | Sites | What the page says | Label on page |
|---|---|---|---|
| CyrusOne (operator) | London 1 (9 MW), LON2 (14), LON3 (9), LON4 (18), LON5 (18) | "delivers N MW of IT capacity" | IT load |
| NTT (operator) | Slough 2 (1.8), Slough 3 (2.7) | "critical IT load" | IT load |
| Serverfarm (operator) | LON1 (11.4) | Spec block: "Utility 18MVA", "IT 11.4MW at N+1". Body text also says "acquired the 10.5MW London data center" | IT load for 11.4 |
| Pulsant (operator) | Maidenhead (1) | "Total IT power 1MW". Page is for the SE-2 site | IT power |
| Virtus (operator) | London 3, 4, 9, 10, 11, 12 (Slough); 5, 6, 7 (Stockley Park) | Per-building figures with the building name (LONDON3 and so on) in the heading above each one. Campus totals stated as "145.5MW of IT load" and "112.5MW of IT load" | Treated as IT load. Build status not stated. Per-building figures do not add up to the campus totals (Slough 132.2 vs 145.5, Stockley Park 72.5 vs 112.5). Slough also lists LONDON19 at 33.5 MW, which is in the CSV but has no matching OSM site yet |
| Iron Mountain (operator) | LON-1 (8.7), LON-2 (27) | "LON-1 offers 17,000 square meters and 8.7 MW"; "27 MW built for hyperscale requirements" | Unlabelled, treated as facility power |
| Telehouse (operator) | South (18) | "Total power capacity 18MW (2.7MW per floor)" | Unlabelled, treated as facility power |
| Baxtel table (third-party) | Telehouse North Two (18.5), West (8) | Table column "Power (MW)" | Unlabelled, third-party |
| Inflect (third-party) | Verizon UK5 (2.4) | "power capacity of 2.4 MW" | Unlabelled, third-party |
| Epoch AI (third-party estimate) | Google Waltham Cross (88) | "88 MW of IT power", based on satellite imagery and a cooling equipment power model | IT power, an estimate by Epoch, not by Google |

Treatment in the formula: IT-load figures skip the PUE step. Unlabelled and facility figures are divided by PUE.

### Removed because not verified
Equinix LD4, LD8, LD9, LD10; Digital Realty LHR19, LHR20, LHR26, LHR27; Ark Meridian Park; Virtus London 8; IP House; Elasticity Slough; Tata Stratford. Reason: source pages blocked the fetcher (HTTP 403/404/429) or did not contain the number. IP House's site shows only component ratings (2x 980kVA generators, 4x 500kVA UPS), no site total.

Digital Realty's filing (Exhibit 99.1 to the Q3 2024 8-K) says it closed on "two data centers with a combined IT load of 15 megawatts in the Slough Trading Estate". The filing text read did not name LHR26 or LHR27, so no per-site figure is used.

### Excluded as campus totals, planned, or conflicting
Vantage, Colt London 4, Pure DC, Yondr, Global Technical Realty, Csquare, Ark Longcross (campus or planned figures); Kao KLON-06 (sources disagree); Global Switch (sources disagree); Verne (sources disagree); Rackspace (MVA, not MW); Equinix LD5 and LD6 (aggregator showed 2,200 MW, clearly wrong); Iron Mountain LON-3 (under construction).

### Retry of blocked pages (27 Nov 2026)
Pages fetched one at a time. No new MW figure was verified, so `data/dc_power.csv` is unchanged.
- datacenters.com (Equinix LD4/8/9/10, Digital Realty LHR19/20): HTTP 429 or failed. Not read.
- Ocolo (LHR27): HTTP 403. datacentermap.com (Ark Meridian, Virtus London 8): failed with no status. Not read.
- Equinix operator site: HTTP 403. Not read.
- Digital Realty operator pages for LHR13, 17, 18, 19, 20: read, but they give no MW. They show building size only (for example LHR13 12,250 m², LHR20 6,050 m²).
- Global Switch London page: read, no MW figure. Ark: the URL tried (arkdc.com) is a different company. Ark's own site was not found.
- Virtus Stockley Park spec sheet (PDF, read locally): "112.5 MW of IT load", "Five individual data centres", "Design PUE of 1.3", "closed loop chilled water cooling system configured as N+1". No per-building MW, so London 8 and 14 stay unsourced. The closed-loop cooling line is relevant to water use for those sites but does not give a WUE.

### Planning documents and cooling evidence (27 Nov 2026)
Two search passes (Slough area, London boroughs). No planning application, Design & Access, Energy or Environmental Statement was opened. The council portals were not searched directly. No change to `data/dc_power.csv` and no change to any WUE.

Read on the page:
- Ark Meridian Park, Enfield. [Data Centre Review, 14 Sep 2021](https://datacentrereview.com/2021/09/concert-ark-data-centres-to-complete-meridian-park-data-centre/): "16MW of white space over seven data halls", cooled by "indirect evaporative cooling units housed on external plant gantries". White space is not IT load or grid supply, so the 16 MW is not used. No water figure on the page. This is the only verified cooling type for a site on the map.
- Equinix, new Slough site (former paint factory, no LD number given). [ITPro](https://www.itpro.com/infrastructure/data-centres/equinixs-new-slough-data-center-will-be-an-eco-friendly-haven): "water efficient cooling towers". No MW. Cannot be tied to a site on the map.
- Colt, Hayes Digital Park. [ITPro](https://www.itpro.com/infrastructure/data-centres/colt-dcs-to-expand-west-london-data-center-campus-in-gbp2-5bn-investment): "an additional 97MW in power to the broader site, bringing total capacity to 160MW". Campus figure, proposed. Not used.
- Kao Data KLON-06. [Environment Agency permit decision](https://assets.publishing.service.gov.uk/media/67938f8c7b75412c254f4b0e/Application_Bespoke_A001_-_Decision_Document_-_22012025.pdf): generator thermal input of about 99 MWth. That is generator fuel input, not IT load. No cooling wording. Not used.
- Hounslow and Southall approvals. [TechRadar](https://techradar.com/pro/new-london-data-centers-approved-and-some-are-requesting-3-million-liters-of-water-per-day-and-enough-electricity-to-power-thousands-of-homes): an "80MVA" grid connection for one site, and "no details have been released about how much water the site will consume". No operator named, so cannot be tied to the map.

Unverified leads (search-result text only, or the page was blocked or returned 404). Do not cite:
- Equinix LD6: Arup page cited as "12MW of UPS-backed IT power" returned 404. Computer Weekly claim of rainwater and aquifer cooling: page blocked.
- Equinix LD7 "adiabatic pre-cooling" (Baxtel), Equinix LD14 "30MW+", Yondr Slough 40MW building, Vantage LHR2 "closed-loop chilled water, WUE near zero" (Vantage marketing page blocked), Pure DC Brent Cross "closed-loop, liquid-cooled", Iron Mountain LON-3 "25 MW critical IT", Global Switch London South "hybrid cooling", Telehouse West Two "33 MW", Park Royal LON02 "56MW", Colt London 4 "air cooled chillers with free cooling".
