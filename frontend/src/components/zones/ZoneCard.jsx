import { getStatusStyle } from "../../lib/constants.js";
import RiskMeter from "../ui/RiskMeter.jsx";
import StatusPill from "../ui/StatusPill.jsx";

function ZoneCard({ zone }) {
  const style = getStatusStyle(zone.status);
  const isCritical = zone.status === "Critical";

  return (
    <div
      className={[
        "relative rounded-xl border bg-sentinel-panel p-4 transition-colors",
        style.border,
        isCritical ? "animate-pulse-glow" : "",
      ].join(" ")}
    >
      <div className="flex items-center justify-between gap-3">
        <div className="min-w-0">
          <p className="truncate text-sm font-semibold text-sentinel-text">{zone.name}</p>
          <div className="mt-1.5">
            <StatusPill status={zone.status} />
          </div>
        </div>

        <div className="relative shrink-0">
          <RiskMeter value={zone.risk_score} color={style.ring} />
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="font-mono text-lg font-bold text-sentinel-text">{zone.risk_score}</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ZoneCard;
