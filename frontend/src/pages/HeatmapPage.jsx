import L from "leaflet";
import { useMemo } from "react";
import { MapContainer, Marker, Popup, TileLayer } from "react-leaflet";

import ZoneListRow from "../components/zones/ZoneListRow.jsx";
import EmptyState from "../components/ui/EmptyState.jsx";
import LoadingState from "../components/ui/LoadingState.jsx";
import { getStatusStyle } from "../lib/constants.js";
import useAppStore from "../store/appStore.js";

const DEFAULT_CENTER = [17.385, 78.4867]; // Hyderabad, India — used only if no zones are loaded yet
const DEFAULT_ZOOM = 16;

function buildZoneIcon(status) {
  const style = getStatusStyle(status);
  return L.divIcon({
    className: "",
    html: `<span style="display:block;width:16px;height:16px;border-radius:9999px;background:${style.ring};box-shadow:0 0 0 5px ${style.ring}33;border:2px solid #0A0F1A;"></span>`,
    iconSize: [16, 16],
    iconAnchor: [8, 8],
  });
}

function HeatmapPage() {
  const zones = useAppStore((s) => s.zones);
  const loading = useAppStore((s) => s.loading.dashboard);

  const center = useMemo(() => {
    if (zones.length === 0) return DEFAULT_CENTER;
    const lat = zones.reduce((sum, z) => sum + z.latitude, 0) / zones.length;
    const lng = zones.reduce((sum, z) => sum + z.longitude, 0) / zones.length;
    return [lat, lng];
  }, [zones]);

  return (
    <div className="flex h-full flex-col gap-4 lg:flex-row">
      <div className="min-h-[420px] flex-1 overflow-hidden rounded-xl border border-sentinel-border">
        {loading && zones.length === 0 ? (
          <LoadingState label="Loading zone map..." />
        ) : zones.length === 0 ? (
          <EmptyState
            icon="🗺️"
            title="No zones to display"
            description="Zone coordinates will appear on the map once available."
          />
        ) : (
          <MapContainer
            center={center}
            zoom={DEFAULT_ZOOM}
            scrollWheelZoom
            style={{ height: "100%", width: "100%" }}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {zones.map((zone) => (
              <Marker key={zone.id} position={[zone.latitude, zone.longitude]} icon={buildZoneIcon(zone.status)}>
                <Popup>
                  <div className="text-xs">
                    <p className="font-semibold">{zone.name}</p>
                    <p>Status: {zone.status}</p>
                    <p>Risk: {zone.risk_score}</p>
                  </div>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        )}
      </div>

      <aside className="w-full shrink-0 space-y-2 overflow-y-auto lg:w-80">
        <h2 className="text-sm font-semibold text-sentinel-text">Zones</h2>
        {zones.map((zone) => (
          <ZoneListRow key={zone.id} zone={zone} />
        ))}
      </aside>
    </div>
  );
}

export default HeatmapPage;
