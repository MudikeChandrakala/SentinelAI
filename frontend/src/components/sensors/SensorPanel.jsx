import { formatRelativeTime } from "../../lib/format.js";
import SensorGauge from "./SensorGauge.jsx";

function SensorPanel({ reading }) {
  return (
    <div className="rounded-xl border border-sentinel-border bg-sentinel-panel p-4">
      <div className="mb-3 flex items-center justify-between">
        <p className="text-sm font-semibold text-sentinel-text">{reading.zone_name}</p>
        <span className="font-mono text-[11px] text-sentinel-muted">
          {formatRelativeTime(reading.timestamp)}
        </span>
      </div>
      <div className="space-y-3">
        <SensorGauge sensorKey="temperature" value={reading.temperature} />
        <SensorGauge sensorKey="gas" value={reading.gas} />
        <SensorGauge sensorKey="smoke" value={reading.smoke} />
        <SensorGauge sensorKey="pressure" value={reading.pressure} />
      </div>
    </div>
  );
}

export default SensorPanel;
