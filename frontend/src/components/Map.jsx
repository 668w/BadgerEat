import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";

export default function Map({ restaurants = [] }) {
  return (
    <MapContainer
      center={[43.0711, -89.3972]}
      zoom={14}
      style={{ height: "100%", width: "100%" }}
      preferCanvas={true}
    >
      <TileLayer
        url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
        attribution="© OpenStreetMap contributors @ CARTO (son i'm CRINE) (ts frying me)"
      />
      {restaurants.map((r) => (
        <Marker key={r.name} position={[r.latitude, r.longitude]}>
          <Popup>{r.name}</Popup>
        </Marker>
      ))}
    </MapContainer>
  );
}
