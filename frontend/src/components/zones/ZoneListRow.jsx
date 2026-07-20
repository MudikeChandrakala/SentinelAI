import StatusPill from "../ui/StatusPill.jsx";

function ZoneListRow({ zone }) {
  return (
    <div className="rounded-lg border border-sentinel-border bg-sentinel-panel p-3">
      <div className="flex items-center justify-between gap-2">
        <p className="truncate text-sm font-medium text-sentinel-text">{zone.name}</p>
        <span className="font-mono text-sm font-semibold text-sentinel-text">{zone.risk_score}</span>
      </div>
      <div className="mt-1.5 flex items-center justify-between gap-2">
        <StatusPill status={zone.status} />
        <span className="font-mono text-[11px] text-sentinel-muted">
          {zone.latitude.toFixed(4)}, {zone.longitude.toFixed(4)}
        </span>
      </div>
    </div>
  );
}

export default ZoneListRow;
