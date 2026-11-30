"""Writes docs/SOURCES.csv (source, licence, attribution per dataset). Run: python make_sources_csv.py
Licence wording marked NOT VERIFIED could not be read on the publisher's page; confirm before publishing."""
import csv, os

OSM = ("OpenStreetMap via Overpass", "ODbL 1.0", "© OpenStreetMap contributors. Data available under the Open Database Licence")
ROWS = [
    ("Data centre sites", "data/data_centres.geojson", *OSM),
    ("Data centre power (MW)", "data/dc_power.csv", "Operator pages and third parties, one source URL per row",
     "Published facts cited per row; check each page before reuse", "See the url column"),
    ("Reservoirs", "data/reservoirs.geojson", *OSM),
    ("Rivers", "data/rivers.geojson", *OSM),
    ("Water and wastewater works", "data/water_works.geojson", *OSM),
    ("Pumping stations and towers", "data/water_supply.geojson", *OSM),
    ("Residential areas", "data/residential.geojson",
     "OpenStreetMap landuse=residential via Overpass (maps.mail.ru mirror, fetched 30 Nov 2026); kept areas over 2 ha, simplified",
     "ODbL 1.0", "© OpenStreetMap contributors. Data available under the Open Database Licence"),
    ("River catchments", "data/catchments.geojson", "Environment Agency WFD River Water Body Catchments Cycle 2 (2019)",
     "Open Government Licence (EA dataset page, licence information; version not stated there). Licence text: https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
     "© Environment Agency copyright and/or database right 2015. All rights reserved."),
    ("Local authority boundaries", "data/boundaries.geojson", "ONS Open Geography Portal, LAD December 2024 BUC",
     "Open Government Licence v3.0, https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/ (ONS attribution wording read on the ONS licences page)",
     "Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains OS data © Crown copyright and database right 2024"),
    ("Water resource zones (regulatory boundaries)", "data/water_resource_zones.geojson",
     "Environment Agency Water Resource Zones, OGC API Features, fetched 1 Dec 2026. Dataset page: https://ckan.publishing.service.gov.uk/dataset/water-resource-zones168. Resource-planning zones (supply operating boundaries), not necessarily legal supply areas",
     "No Licence Provided (as stated on the dataset page). Shown in the map as flagged; confirm reuse with the Environment Agency before publishing",
     "Contains Environment Agency information © Environment Agency and/or database rights. Some information used in this dataset is © water companies."),
    ("Basemap", "in web app", "OpenStreetMap standard tiles (greyscaled in the app)",
     "OSM tile usage policy: best effort, no SLA, access may be blocked for heavy use, attribution must stay visible",
     "© OpenStreetMap contributors"),
    ("Processing", "all layers",
     "Clipped to the corridor box south 51.35, west -0.75, north 51.70, east 0.10 (WGS84); catchments and boundaries are cut at the box edge",
     "n/a", "n/a"),
]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "SOURCES.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["dataset", "file", "source", "licence", "attribution"])
    w.writerows(ROWS)
