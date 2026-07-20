import { formatDateTime } from "../../lib/format.js";
import LifecyclePill from "../ui/LifecyclePill.jsx";
import SeverityPill from "../ui/SeverityPill.jsx";

function IncidentItem({ incident }) {
  const isCritical = incident.severity === "Critical";

  return (
    <div
      className={[
        "flex items-start justify-between gap-4 rounded-lg border border-sentinel-border bg-sentinel-elevated/40 p-3 border-l-2",
        isCritical ? "border-l-sentinel-danger" : "border-l-sentinel-warning",
      ].join(" ")}
    >
      <div className="min-w-0">
        <div className="flex flex-wrap items-center gap-2">
          <SeverityPill severity={incident.severity} />
          <span className="truncate text-xs font-medium text-sentinel-muted">{incident.zone_name}</span>
        </div>
        <p className="mt-1 text-sm font-medium text-sentinel-text">{incident.title}</p>
        <p className="mt-0.5 text-xs text-sentinel-muted">{incident.description}</p>
      </div>

      <div className="flex shrink-0 flex-col items-end gap-1.5">
        <span className="font-mono text-xs text-sentinel-muted">{formatDateTime(incident.created_at)}</span>
        <LifecyclePill status={incident.status} />
      </div>
    </div>
  );
}

export default IncidentItem;
