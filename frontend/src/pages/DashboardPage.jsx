import { Link } from "react-router-dom";

import AlertItem from "../components/alerts/AlertItem.jsx";
import IncidentItem from "../components/incidents/IncidentItem.jsx";
import EmptyState from "../components/ui/EmptyState.jsx";
import ErrorState from "../components/ui/ErrorState.jsx";
import LoadingState from "../components/ui/LoadingState.jsx";
import StatCard from "../components/ui/StatCard.jsx";
import ZoneCard from "../components/zones/ZoneCard.jsx";
import { RISK_THRESHOLDS } from "../lib/constants.js";
import useAppStore from "../store/appStore.js";

function DashboardPage() {
  const overallRisk = useAppStore((s) => s.overallRisk);
  const totalZones = useAppStore((s) => s.totalZones);
  const activeAlerts = useAppStore((s) => s.activeAlerts);
  const activeIncidents = useAppStore((s) => s.activeIncidents);
  const zones = useAppStore((s) => s.zones);
  const alerts = useAppStore((s) => s.alerts);
  const incidents = useAppStore((s) => s.incidents);
  const loading = useAppStore((s) => s.loading);
  const errors = useAppStore((s) => s.errors);
  const fetchDashboardData = useAppStore((s) => s.fetchDashboardData);

  const riskTone =
    overallRisk >= RISK_THRESHOLDS.CRITICAL
      ? "text-sentinel-danger"
      : overallRisk >= RISK_THRESHOLDS.WARNING
      ? "text-sentinel-warning"
      : "text-sentinel-safe";

  const showZonesLoading = loading.dashboard && zones.length === 0;
  const showZonesError = Boolean(errors.dashboard) && zones.length === 0;
  const showZonesEmpty = !loading.dashboard && !errors.dashboard && zones.length === 0;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Overall Risk" value={overallRisk} icon="🛡️" tone={riskTone} />
        <StatCard label="Total Zones" value={totalZones} icon="🏭" tone="text-sentinel-accent" />
        <StatCard label="Active Alerts" value={activeAlerts} icon="🔔" tone="text-sentinel-warning" />
        <StatCard label="Active Incidents" value={activeIncidents} icon="🚨" tone="text-sentinel-danger" />
      </div>

      <section>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-sentinel-text">Zone Status</h2>
          <Link to="/heatmap" className="text-xs font-medium text-sentinel-accent hover:underline">
            View heatmap →
          </Link>
        </div>

        {showZonesLoading && <LoadingState label="Loading zones..." />}
        {showZonesError && <ErrorState message={errors.dashboard} onRetry={fetchDashboardData} />}
        {showZonesEmpty && (
          <EmptyState
            icon="🏭"
            title="No zones configured"
            description="Zones will appear here once the plant layout is seeded."
          />
        )}
        {zones.length > 0 && (
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {zones.map((zone) => (
              <ZoneCard key={zone.id} zone={zone} />
            ))}
          </div>
        )}
      </section>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-sentinel-text">Latest Alerts</h2>
            <Link to="/alerts" className="text-xs font-medium text-sentinel-accent hover:underline">
              View all →
            </Link>
          </div>

          {loading.alerts && alerts.length === 0 && <LoadingState label="Loading alerts..." />}
          {errors.alerts && alerts.length === 0 && <ErrorState message={errors.alerts} />}
          {!loading.alerts && !errors.alerts && alerts.length === 0 && (
            <EmptyState icon="✅" title="No alerts" description="Alerts raised by the scenario engine will appear here." />
          )}
          {alerts.length > 0 && (
            <div className="space-y-2">
              {alerts.slice(0, 5).map((alert) => (
                <AlertItem key={alert.id} alert={alert} />
              ))}
            </div>
          )}
        </section>

        <section>
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-sentinel-text">Latest Incidents</h2>
            <Link to="/incidents" className="text-xs font-medium text-sentinel-accent hover:underline">
              View all →
            </Link>
          </div>

          {loading.incidents && incidents.length === 0 && <LoadingState label="Loading incidents..." />}
          {errors.incidents && incidents.length === 0 && <ErrorState message={errors.incidents} />}
          {!loading.incidents && !errors.incidents && incidents.length === 0 && (
            <EmptyState icon="🟢" title="No incidents" description="Escalated safety incidents will appear here." />
          )}
          {incidents.length > 0 && (
            <div className="space-y-2">
              {incidents.slice(0, 5).map((incident) => (
                <IncidentItem key={incident.id} incident={incident} />
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}

export default DashboardPage;
