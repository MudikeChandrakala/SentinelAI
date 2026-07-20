"""
Sensor Agent — first node in SentinelGraph.

Reads the latest sensor reading per zone (already loaded into state by
`app.ai.graph.build_initial_state`) and flags abnormal gas, temperature,
smoke, and pressure values.

Thresholds for gas/temperature/smoke are imported directly from
`app.simulation.scenario_engine` so this agent's notion of "abnormal"
never drifts from what the scenario engine already treats as
alert-worthy. Pressure has no equivalent trigger constant there yet, so
the bottom of the normal operating range from
`app.simulation.sensor_generator` is used as the anomaly floor.
"""

from typing import Any

from app.ai.state import SentinelState
from app.core.logger import get_logger
from app.simulation.scenario_engine import (
    GAS_LEAK_THRESHOLD,
    HIGH_TEMPERATURE_THRESHOLD,
    SMOKE_THRESHOLD,
)
from app.simulation.sensor_generator import PRESSURE_RANGE

logger = get_logger(__name__)

PRESSURE_LOW_THRESHOLD = PRESSURE_RANGE[0]

_SEVERITY_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}


def _classify_reading(reading: dict[str, Any]) -> list[dict[str, Any]]:
    """Return abnormality records for a single zone's latest reading."""
    abnormalities: list[dict[str, Any]] = []

    if reading["gas"] >= GAS_LEAK_THRESHOLD:
        abnormalities.append(
            {
                "zone_id": reading.get("zone_id"),
                "zone_name": reading.get("zone_name"),
                "sensor": "gas",
                "value": reading["gas"],
                "threshold": GAS_LEAK_THRESHOLD,
                "severity": "CRITICAL",
                "message": (
                    f"Gas at {reading['gas']:.1f} ppm in {reading.get('zone_name')}, "
                    "at or above the leak threshold."
                ),
            }
        )

    if reading["temperature"] >= HIGH_TEMPERATURE_THRESHOLD:
        abnormalities.append(
            {
                "zone_id": reading.get("zone_id"),
                "zone_name": reading.get("zone_name"),
                "sensor": "temperature",
                "value": reading["temperature"],
                "threshold": HIGH_TEMPERATURE_THRESHOLD,
                "severity": "HIGH",
                "message": (
                    f"Temperature at {reading['temperature']:.1f}\u00b0C in "
                    f"{reading.get('zone_name')}, above the normal operating range."
                ),
            }
        )

    if reading["smoke"] >= SMOKE_THRESHOLD:
        abnormalities.append(
            {
                "zone_id": reading.get("zone_id"),
                "zone_name": reading.get("zone_name"),
                "sensor": "smoke",
                "value": reading["smoke"],
                "threshold": SMOKE_THRESHOLD,
                "severity": "CRITICAL",
                "message": (
                    f"Smoke at {reading['smoke']:.1f} in {reading.get('zone_name')}, "
                    "indicating a possible fire risk."
                ),
            }
        )

    if reading["pressure"] <= PRESSURE_LOW_THRESHOLD:
        abnormalities.append(
            {
                "zone_id": reading.get("zone_id"),
                "zone_name": reading.get("zone_name"),
                "sensor": "pressure",
                "value": reading["pressure"],
                "threshold": PRESSURE_LOW_THRESHOLD,
                "severity": "HIGH",
                "message": (
                    f"Pressure at {reading['pressure']:.1f} hPa in "
                    f"{reading.get('zone_name')}, below the normal operating range."
                ),
            }
        )

    return abnormalities


def run_sensor_agent(state: SentinelState) -> dict[str, Any]:
    """LangGraph node: analyze `state['sensor_data']` for abnormal readings.

    Returns the `sensor_summary` state update:
        {"sensor_summary": str, "abnormalities": list[dict], "severity": str}
    """
    readings = state.get("sensor_data") or []
    logger.info("SensorAgent analyzing %d zone reading(s).", len(readings))

    abnormalities: list[dict[str, Any]] = []
    for reading in readings:
        abnormalities.extend(_classify_reading(reading))

    severity = "LOW"
    for item in abnormalities:
        if _SEVERITY_ORDER[item["severity"]] > _SEVERITY_ORDER[severity]:
            severity = item["severity"]

    if abnormalities:
        plural = "y" if len(abnormalities) == 1 else "ies"
        summary_text = (
            f"{len(abnormalities)} sensor abnormalit{plural} detected across "
            f"{len(readings)} monitored zone(s)."
        )
    else:
        summary_text = f"All {len(readings)} monitored zone(s) reporting within normal sensor ranges."

    sensor_summary = {
        "sensor_summary": summary_text,
        "abnormalities": abnormalities,
        "severity": severity,
        "zones_monitored": len(readings),
    }

    logger.info(
        "SensorAgent complete. severity=%s abnormalities=%d", severity, len(abnormalities)
    )
    return {"sensor_summary": sensor_summary}
