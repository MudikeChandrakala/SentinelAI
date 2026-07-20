import IncidentItem from "../components/incidents/IncidentItem.jsx";
import EmptyState from "../components/ui/EmptyState.jsx";
import ErrorState from "../components/ui/ErrorState.jsx";
import LoadingState from "../components/ui/LoadingState.jsx";
import useAppStore from "../store/appStore.js";

function IncidentsPage() {
  const incidents = useAppStore((s) => s.incidents);
  const loading = useAppStore((s) => s.loading.incidents);
  const error = useAppStore((s) => s.errors.incidents);
  const fetchIncidentsData = useAppStore((s) => s.fetchIncidentsData);

  return (
    <div className="space-y-4">
      <p className="text-sm text-sentinel-muted">
        {incidents.length} incident{incidents.length === 1 ? "" : "s"}, newest first.
      </p>

      {loading && incidents.length === 0 && <LoadingState label="Loading incidents..." />}
      {error && incidents.length === 0 && <ErrorState message={error} onRetry={fetchIncidentsData} />}
      {!loading && !error && incidents.length === 0 && (
        <EmptyState
          icon="🟢"
          title="No incidents recorded yet"
          description="Escalated safety incidents will appear here once a scenario triggers one."
        />
      )}

      {incidents.length > 0 && (
        <div className="space-y-2">
          {incidents.map((incident) => (
            <IncidentItem key={incident.id} incident={incident} />
          ))}
        </div>
      )}
    </div>
  );
}

export default IncidentsPage;
