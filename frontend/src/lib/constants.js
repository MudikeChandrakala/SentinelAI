/**
 * Shared constants for status/severity styling and sensor thresholds.
 *
 * The risk thresholds and sensor ranges here intentionally mirror the
 * backend's `app/services/zone_service.py` (WARNING_THRESHOLD=34,
 * CRITICAL_THRESHOLD=70) and `app/simulation/sensor_generator.py` normal /
 * spike ranges, so the UI's color-coding always agrees with what the
 * server has already decided.
 */

export const RISK_THRESHOLDS = {
  WARNING: 34,
  CRITICAL: 70,
};

export const STATUS_STYLES = {
  Safe: {
    text: "text-sentinel-safe",
    bg: "bg-sentinel-safe/10",
    border: "border-sentinel-safe/30",
    dot: "bg-sentinel-safe",
    ring: "#22C55E",
  },
  Warning: {
    text: "text-sentinel-warning",
    bg: "bg-sentinel-warning/10",
    border: "border-sentinel-warning/30",
    dot: "bg-sentinel-warning",
    ring: "#F59E0B",
  },
  Critical: {
    text: "text-sentinel-danger",
    bg: "bg-sentinel-danger/10",
    border: "border-sentinel-danger/30",
    dot: "bg-sentinel-danger",
    ring: "#EF4444",
  },
};

export function getStatusStyle(status) {
  return STATUS_STYLES[status] || STATUS_STYLES.Safe;
}

export function getSeverityStyle(severity) {
  return severity === "Critical" ? STATUS_STYLES.Critical : STATUS_STYLES.Warning;
}

/** Lifecycle styling for alert/incident status labels (distinct from zone status). */
export const LIFECYCLE_STYLES = {
  Active: { text: "text-sentinel-warning", bg: "bg-sentinel-warning/10" },
  Open: { text: "text-sentinel-danger", bg: "bg-sentinel-danger/10" },
  Resolved: { text: "text-sentinel-safe", bg: "bg-sentinel-safe/10" },
};

export function getLifecycleStyle(status) {
  return LIFECYCLE_STYLES[status] || LIFECYCLE_STYLES.Active;
}

/** Display metadata for each sensor channel. */
export const SENSOR_CONFIG = {
  temperature: { label: "Temperature", unit: "°C" },
  gas: { label: "Gas", unit: "ppm" },
  smoke: { label: "Smoke", unit: "%" },
  pressure: { label: "Pressure", unit: "hPa" },
};

/** Display domains used to scale the gauge bars for each sensor channel. */
export const SENSOR_DOMAINS = {
  temperature: [15, 60],
  gas: [0, 65],
  smoke: [0, 22],
  pressure: [890, 1030],
};

/**
 * Classify a raw sensor value as "normal" | "warning" | "critical".
 * Thresholds sit just above the backend's normal operating ranges and at
 * the scenario-engine trigger points, so a gauge going amber/red lines up
 * with when the backend would actually raise an alert.
 */
export function evaluateSensor(key, value) {
  switch (key) {
    case "temperature":
      if (value >= 45) return "critical";
      if (value >= 35) return "warning";
      return "normal";
    case "gas":
      if (value >= 40) return "critical";
      if (value >= 25) return "warning";
      return "normal";
    case "smoke":
      if (value >= 14) return "critical";
      if (value >= 8) return "warning";
      return "normal";
    case "pressure":
      if (value <= 920) return "critical";
      if (value <= 950) return "warning";
      return "normal";
    default:
      return "normal";
  }
}

/** Resolve the live WebSocket URL, honoring an explicit override. */
export function buildWsUrl() {
  if (import.meta.env.VITE_WS_URL) return import.meta.env.VITE_WS_URL;
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  return `${protocol}://${window.location.hostname}:8000/ws/live`;
}
