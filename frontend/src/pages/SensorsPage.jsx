import SensorPanel from "../components/sensors/SensorPanel.jsx";
import EmptyState from "../components/ui/EmptyState.jsx";
import ErrorState from "../components/ui/ErrorState.jsx";
import LoadingState from "../components/ui/LoadingState.jsx";
import useAppStore from "../store/appStore.js";

function SensorsPage() {
  const sensors = useAppStore((s) => s.sensors);
  const loading = useAppStore((s) => s.loading.sensors);
  const error = useAppStore((s) => s.errors.sensors);
  const fetchSensorsData = useAppStore((s) => s.fetchSensorsData);

  return (
    <div className="space-y-6">
      <p className="text-sm text-sentinel-muted">
        Latest reading per zone. Values refresh automatically over the live channel.
      </p>

      {loading && sensors.length === 0 && <LoadingState label="Loading sensor readings..." />}
      {error && sensors.length === 0 && <ErrorState message={error} onRetry={fetchSensorsData} />}
      {!loading && !error && sensors.length === 0 && (
        <EmptyState
          icon="📡"
          title="No sensor data yet"
          description="Readings will appear once the simulation starts reporting."
        />
      )}

      {sensors.length > 0 && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {sensors.map((reading) => (
            <SensorPanel key={reading.zone_id} reading={reading} />
          ))}
        </div>
      )}
    </div>
  );
}

export default SensorsPage;
