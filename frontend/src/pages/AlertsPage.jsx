import AlertItem from "../components/alerts/AlertItem.jsx";
import EmptyState from "../components/ui/EmptyState.jsx";
import ErrorState from "../components/ui/ErrorState.jsx";
import LoadingState from "../components/ui/LoadingState.jsx";
import useAppStore from "../store/appStore.js";

function AlertsPage() {
  const alerts = useAppStore((s) => s.alerts);
  const loading = useAppStore((s) => s.loading.alerts);
  const error = useAppStore((s) => s.errors.alerts);
  const fetchAlertsData = useAppStore((s) => s.fetchAlertsData);

  return (
    <div className="space-y-4">
      <p className="text-sm text-sentinel-muted">
        {alerts.length} alert{alerts.length === 1 ? "" : "s"}, newest first.
      </p>

      {loading && alerts.length === 0 && <LoadingState label="Loading alerts..." />}
      {error && alerts.length === 0 && <ErrorState message={error} onRetry={fetchAlertsData} />}
      {!loading && !error && alerts.length === 0 && (
        <EmptyState
          icon="✅"
          title="No alerts"
          description="Alerts raised by the scenario engine will appear here as soon as they fire."
        />
      )}

      {alerts.length > 0 && (
        <div className="space-y-2">
          {alerts.map((alert) => (
            <AlertItem key={alert.id} alert={alert} />
          ))}
        </div>
      )}
    </div>
  );
}

export default AlertsPage;
