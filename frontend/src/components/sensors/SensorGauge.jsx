import { evaluateSensor, SENSOR_CONFIG, SENSOR_DOMAINS } from "../../lib/constants.js";

const LEVEL_FILL = {
  normal: "bg-sentinel-safe",
  warning: "bg-sentinel-warning",
  critical: "bg-sentinel-danger",
};

const LEVEL_TEXT = {
  normal: "text-sentinel-text",
  warning: "text-sentinel-warning",
  critical: "text-sentinel-danger",
};

function SensorGauge({ sensorKey, value }) {
  const config = SENSOR_CONFIG[sensorKey];
  const [min, max] = SENSOR_DOMAINS[sensorKey];
  const level = evaluateSensor(sensorKey, value);
  const fraction = Math.min(1, Math.max(0, (value - min) / (max - min)));

  return (
    <div>
      <div className="flex items-baseline justify-between">
        <span className="text-xs font-medium uppercase tracking-wide text-sentinel-muted">
          {config.label}
        </span>
        <span className={`font-mono text-sm font-semibold ${LEVEL_TEXT[level]}`}>
          {value.toFixed(1)} <span className="text-sentinel-muted">{config.unit}</span>
        </span>
      </div>
      <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-sentinel-bg">
        <div
          className={`h-full rounded-full transition-all duration-500 ${LEVEL_FILL[level]}`}
          style={{ width: `${fraction * 100}%` }}
        />
      </div>
    </div>
  );
}

export default SensorGauge;
