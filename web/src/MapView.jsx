import { useEffect, useState } from "react";
import { MapContainer, TileLayer, GeoJSON, CircleMarker, Marker, Popup, Tooltip, Pane, ScaleControl, useMapEvents } from "react-leaflet";
import L from "leaflet";
import { LAYERS, DATA_BASE } from "./layers.js";
import { radiusForMw, NO_MW_RADIUS } from "./power.js";

const noteIcon = L.divIcon({ className: "note-pin", html: "✎", iconSize: [26, 26], iconAnchor: [13, 26] });

function ClickToAdd({ active, onPick }) {
  useMapEvents({ click: (e) => active && onPick(e.latlng) });
  return null;
}

// Fetches a layer's GeoJSON the first time it is switched on.
function useLayerData(layer, visible) {
  const [data, setData] = useState(null);
  useEffect(() => {
    if (!visible || data) return;
    fetch(DATA_BASE + layer.file + ".geojson").then((r) => (r.ok ? r.json() : null)).then(setData).catch(() => setData(null));
  }, [visible, data, layer.file]);
  return data;
}

function Simple({ layer, visible, z }) {
  const data = useLayerData(layer, visible);
  if (!visible || !data) return null;
  const isFill = layer.kind === "fill";
  const styleFor = (f) => {
    const c = layer.colorBy?.colors[f.properties?.[layer.colorBy.prop]] ?? layer.color;
    return { color: c, weight: layer.weight, dashArray: layer.dash, fill: isFill, fillColor: c, fillOpacity: isFill ? layer.fill : 0, opacity: 0.9 };
  };
  const onEach = (f, l) => f.properties?.name && l.bindTooltip(f.properties.name, { sticky: true });
  const point = layer.kind === "point"
    ? (f, ll) => L.circleMarker(ll, { radius: layer.size, color: "#fff", weight: 1.5, fillColor: layer.color, fillOpacity: 0.95 })
    : undefined;
  return <Pane name={layer.id} style={{ zIndex: z }}><GeoJSON data={data} style={styleFor} onEachFeature={onEach} pointToLayer={point} /></Pane>;
}

function DataCentres({ layer, visible, z, onSelect, selected }) {
  const data = useLayerData(layer, visible);
  if (!visible || !data) return null;
  return (
    <Pane name="dc" style={{ zIndex: z }}>
      {data.features.map((f) => {
        const p = f.properties, [lon, lat] = f.geometry.coordinates;
        const hasMw = p.mw_sourced != null;
        const sel = selected === p.osm_ids;
        const style = hasMw
          ? { color: sel ? "#111827" : "#fff", weight: sel ? 3 : 1.5, fillColor: layer.color, fillOpacity: 0.62 }
          : { color: sel ? "#111827" : "#64748b", weight: sel ? 3 : 1.5, fillColor: "#ffffff", fillOpacity: 0.5, dashArray: "3 3" };
        return (
          <CircleMarker key={p.osm_ids} center={[lat, lon]} radius={hasMw ? radiusForMw(p.mw_sourced) : NO_MW_RADIUS} pathOptions={style}
            eventHandlers={{ click: () => onSelect({ ...p, lat, lon }) }}>
            <Tooltip sticky>{p.name}{hasMw ? `: ${p.mw_sourced} MW` : ": no public MW found"}</Tooltip>
          </CircleMarker>
        );
      })}
    </Pane>
  );
}

export default function MapView({ visible, onSelect, selected, notes, addMode, onPick, basemap }) {
  const z = (i) => 400 + i * 5;
  return (
    <MapContainer center={[51.5, -0.32]} zoom={10} zoomControl={false} className={addMode ? "map adding" : "map"}>
      <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors ' className={basemap === "dark" ? "basemap-dark" : "basemap"}
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" maxZoom={19} />
      <ScaleControl position="bottomright" />
      <ClickToAdd active={addMode} onPick={onPick} />
      {LAYERS.map((l, i) => l.kind === "dc"
        ? <DataCentres key={l.id} layer={l} visible={visible[l.id]} z={z(i)} onSelect={onSelect} selected={selected?.osm_ids} />
        : <Simple key={l.id} layer={l} visible={visible[l.id]} z={z(i)} />)}
      <Pane name="notes" style={{ zIndex: 700 }}>
        {notes.map((n) => (
          <Marker key={n.id} position={[n.lat, n.lon]} icon={noteIcon}>
            <Popup><b>{n.author || "Anonymous"}</b><br />{n.text}<br /><small>{new Date(n.created_at).toLocaleDateString()}</small></Popup>
          </Marker>))}
      </Pane>
    </MapContainer>
  );
}
