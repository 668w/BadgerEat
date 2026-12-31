import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import "leaflet/dist/leaflet.css";

// Match the reference point used in backend/run_philly_model.py.
const PHILADELPHIA_CENTER = [39.9523, -75.1937];

function RecenterButton() {
  const map = useMap();
  return (
    <button
      onClick={() => map.flyTo(PHILADELPHIA_CENTER, 14)}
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
      center={PHILADELPHIA_CENTER}
      zoom={14}
      style={{ height: "400px", width: "100%" }}
    >
      <TileLayer
        url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
        attribution="© OpenStreetMap contributors © CARTO"
      />
      <RecenterButton />
      {restaurants
        .filter((r) => Number.isFinite(r.latitude) && Number.isFinite(r.longitude))
        .map((r) => (
          <Marker key={r.id} position={[r.latitude, r.longitude]}>
            <Popup>{r.name}</Popup>
          </Marker>
        ))}
    </MapContainer>
  );
}
