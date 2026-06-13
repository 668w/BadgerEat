import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";

function RecenterButton() {
  const map = useMap();
  return (
    <button
      onClick={() => map.flyTo([43.0731, -89.4012], 14)}
      style={{
        position: "absolute",
        bottom: "20px",
        color: "#000",
        right: "10px",
        zIndex: 1000,
        padding: "8px 12px",
        background: "white",
        border: "1px solid #ccc",
        borderRadius: "8px",
        cursor: "pointer",
      }}
    >
      Re-center
    </button>
  );
}

export default function Map({ restaurants = [] }) {
  return (
    <MapContainer
      center={[43.0731, -89.4012]}
      zoom={14}
      style={{ height: "400px", width: "100%" }}
    >
      <TileLayer
        url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
        attribution="© OpenStreetMap contributors © CARTO (son im CRINE)"
      />
      <RecenterButton />
      {restaurants
        .filter((r) => r.latitude && r.longitude)
        .map((r) => (
          <Marker key={r.name} position={[r.latitude, r.longitude]}>
            <Popup>{r.name}</Popup>
          </Marker>
        ))}
    </MapContainer>
  );
}
