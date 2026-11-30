// One entry per toggle. Order = draw order (bottom to top). `kind` picks the renderer in MapView.
export const LAYERS = [
  { id: "boundaries",   label: "Local authority boundaries", group: "Governance",     kind: "line",    file: "boundaries",   color: "#6d28d9", dash: "6 4", weight: 1.5, on: true,  note: "ONS, Dec 2024 (OGL)" },
  { id: "wrz",           label: "Water resource zones (licence not stated)", group: "Governance", kind: "fill", file: "water_resource_zones", color: "#475569", fill: 0.12, weight: 1.5, on: false,
    colorBy: { prop: "company", colors: { "Thames Water": "#1e3a8a", "Affinity Water": "#c026d3", "SES Water": "#65a30d", "South East Water": "#ea580c", "Essex and Suffolk Water": "#854d0e" } },
    note: "Environment Agency. Publisher states No Licence Provided. Resource-planning zones, not legal supply areas" },
  { id: "catchments",   label: "River catchments",           group: "Water",          kind: "fill",    file: "catchments",   color: "#0ea5a4", fill: 0.06,  weight: 1,   on: true,  note: "Environment Agency WFD (OGL)" },
  { id: "residential",  label: "Residential areas",          group: "People",         kind: "fill",    file: "residential",  color: "#f59e0b", fill: 0.35,  weight: 0,   on: false, note: "OpenStreetMap, over 2 ha (ODbL)" },
  { id: "reservoirs",   label: "Reservoirs",                 group: "Water",          kind: "fill",    file: "reservoirs",   color: "#2563eb", fill: 0.55,  weight: 1,   on: true,  note: "OpenStreetMap (ODbL)" },
  { id: "rivers",       label: "Rivers",                     group: "Water",          kind: "line",    file: "rivers",       color: "#38bdf8", weight: 2,    on: true,  note: "OpenStreetMap (ODbL)" },
  { id: "water_works",  label: "Water and wastewater works", group: "Water",          kind: "point",   file: "water_works",  color: "#0369a1", size: 7,    on: true,  note: "OpenStreetMap (ODbL)" },
  { id: "water_supply", label: "Pumping stations, towers",   group: "Water",          kind: "point",   file: "water_supply", color: "#7c3aed", size: 5,    on: false, note: "OpenStreetMap (ODbL)" },
  { id: "data_centres", label: "Data centres (published power, MW)",   group: "Data centres",   kind: "dc",      file: "data_centres", color: "#e11d48", on: true,  note: "OpenStreetMap sites; MW from cited sources where public" },
];
export const DATA_BASE = import.meta.env.BASE_URL + "data/";
