"""
Emergency Response Agent — final node in SentinelGraph.

Turns the Risk Agent's overall assessment, plus the specific abnormalities
and operational events that drove it, into a prioritized list of
recommended actions. Purely rule-based for this sprint — no LLM call.
"""

from typing import Any

from app.ai.state import SentinelState
from app.core.logger import get_logger

logger = get_logger(__name__)


def _action(priority: int, action: str, reason: str) -> dict[str, Any]:
    return {"priority": priority, "action": action, "reason": reason}


def _zones_for_sensors(abnormalities: list[dict[str, Any]], sensors: tuple[str, ...]) -> list[str]:
    names = {a["zone_name"] for a in abnormalities if a.get("sensor") in sensors and a.get("zone_name")}
    return sorted(names)


def _zones_for_event_types(events: list[dict[str, Any]], event_types: tuple[str, ...]) -> list[str]:
    names = {e["zone_name"] for e in events if e.get("type") in event_types and e.get("zone_name")}
    return sorted(names)


def run_emergency_agent(state: SentinelState) -> dict[str, Any]:
    """LangGraph node: produce prioritized recommended actions from the risk assessment.

    Returns the `emergency_actions` state update:
        {"overall_risk": str, "recommended_actions": list[dict]}
    """
    risk_assessment = state.get("risk_assessment") or {}
    sensor_summary = state.get("sensor_summary") or {}
    operations_summary = state.get("operations_summary") or {}

    overall_risk = risk_assessment.get("overall_risk", "LOW")
    abnormalities = sensor_summary.get("abnormalities", [])
    critical_events = operations_summary.get("critical_events", [])

    gas_zones = _zones_for_sensors(abnormalities, ("gas",))
    smoke_zones = _zones_for_sensors(abnormalities, ("smoke",))
    fire_risk_zones = sorted(set(gas_zones) | set(smoke_zones))
    hot_work_zones = _zones_for_event_types(critical_events, ("hot_work_alert", "hot_work_permit"))
    ppe_zones = _zones_for_event_types(critical_events, ("ppe_violation",))

    recommendations: list[dict[str, Any]] = []
    priority = 1

    if overall_risk == "CRITICAL":
        for zone in fire_risk_zones:
            recommendations.append(
                _action(priority, f"Evacuate {zone}", "Fire/gas risk exceeds safe occupancy threshold.")
            )
            priority += 1
        if gas_zones:
            recommendations.append(
                _action(priority, "Isolate gas supply", f"Elevated gas readings in {', '.join(gas_zones)}.")
            )
            priority += 1
        for zone in hot_work_zones:
            recommendations.append(
                _action(priority, f"Stop hot work in {zone}", "Active ignition source alongside critical risk conditions.")
            )
            priority += 1
        recommendations.append(
            _action(priority, "Dispatch emergency response team", "Overall risk assessed as CRITICAL.")
        )
        priority += 1
        recommendations.append(
            _action(priority, "Notify safety officer", "Immediate escalation required for CRITICAL risk.")
        )
        priority += 1

    elif overall_risk == "HIGH":
        for zone in hot_work_zones:
            recommendations.append(
                _action(priority, f"Stop hot work in {zone}", "Hot work active during elevated risk conditions.")
            )
            priority += 1
        if fire_risk_zones:
            recommendations.append(
                _action(
                    priority,
                    "Increase monitoring frequency",
                    f"Sustained abnormal readings in {', '.join(fire_risk_zones)}.",
                )
            )
            priority += 1
        recommendations.append(_action(priority, "Notify safety officer", "Overall risk assessed as HIGH."))
        priority += 1

    elif overall_risk == "MEDIUM":
        recommendations.append(
            _action(priority, "Notify shift supervisor", "Overall risk assessed as MEDIUM; monitor for escalation.")
        )
        priority += 1

    for zone in ppe_zones:
        recommendations.append(
            _action(priority, f"Address PPE violation in {zone}", "Worker observed without required protective equipment.")
        )
        priority += 1

    if not recommendations:
        recommendations.append(
            _action(priority, "Continue routine monitoring", "No elevated risk conditions detected.")
        )

    emergency_actions = {
        "overall_risk": overall_risk,
        "recommended_actions": recommendations,
    }

    logger.info(
        "EmergencyAgent complete. %d recommendation(s) for overall_risk=%s",
        len(recommendations),
        overall_risk,
    )
    return {"emergency_actions": emergency_actions}
