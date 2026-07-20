"""
Operations Agent — second node in SentinelGraph.

Reads active alerts, open incidents, and active permits (already loaded
into state by `app.ai.graph.build_initial_state`) and flags operational
concerns: PPE violations, active hot-work permits, in-progress work
activity, and smoke/gas-related incidents.

Alert/incident titles come from `app.simulation.scenario_engine`'s fixed
set of scenario names, so simple keyword matching on `title` is enough to
classify them without needing a separate structured event type on the
Alert/Incident models.
"""

from typing import Any

from app.ai.state import SentinelState
from app.core.logger import get_logger

logger = get_logger(__name__)

_HOT_WORK_PERMIT_TYPES = {"hot work", "welding", "cutting"}
_ACTIVE_STATUSES = {"Active", "Open"}


def _is_active(record: dict[str, Any]) -> bool:
    return record.get("status") in _ACTIVE_STATUSES


def _event_from(event_type: str, label: str, source: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": event_type,
        "label": label,
        "zone_id": source.get("zone_id"),
        "zone_name": source.get("zone_name"),
        "detail": source.get("title") or source.get("description"),
        "severity": source.get("severity"),
    }


def run_operations_agent(state: SentinelState) -> dict[str, Any]:
    """LangGraph node: analyze `alerts`, `incidents`, and `permits` for operational risk.

    Returns the `operations_summary` state update:
        {"operations_summary": str, "critical_events": list[dict], ...counts}
    """
    alerts = state.get("alerts") or []
    incidents = state.get("incidents") or []
    permits = state.get("permits") or []

    active_alerts = [a for a in alerts if _is_active(a)]
    open_incidents = [i for i in incidents if _is_active(i)]

    logger.info(
        "OperationsAgent analyzing %d active alert(s), %d open incident(s), %d active permit(s).",
        len(active_alerts),
        len(open_incidents),
        len(permits),
    )

    critical_events: list[dict[str, Any]] = []

    for alert in active_alerts:
        title = (alert.get("title") or "").lower()
        if "ppe" in title:
            critical_events.append(_event_from("ppe_violation", "PPE Violation", alert))
        elif "smoke" in title:
            critical_events.append(_event_from("smoke_incident", "Smoke Incident", alert))
        elif "hot work" in title:
            critical_events.append(_event_from("hot_work_alert", "Hot Work Alert", alert))
        elif "gas" in title:
            critical_events.append(_event_from("gas_incident", "Gas Incident", alert))

    for incident in open_incidents:
        title = (incident.get("title") or "").lower()
        if "smoke" in title:
            critical_events.append(_event_from("smoke_incident", "Smoke Incident (Escalated)", incident))
        elif "gas" in title:
            critical_events.append(_event_from("gas_incident", "Gas Incident (Escalated)", incident))

    hot_work_permits = [
        p for p in permits if (p.get("permit_type") or "").lower() in _HOT_WORK_PERMIT_TYPES
    ]
    for permit in hot_work_permits:
        critical_events.append(
            {
                "type": "hot_work_permit",
                "label": "Hot Work Permit Active",
                "zone_id": permit.get("zone_id"),
                "zone_name": permit.get("zone_name"),
                "detail": (
                    f"{permit.get('permit_type')} permit open for "
                    f"{permit.get('worker_name')} in {permit.get('zone_name')}."
                ),
                "severity": "Warning",
            }
        )

    maintenance_activity = [
        p for p in permits if (p.get("permit_type") or "").lower() not in _HOT_WORK_PERMIT_TYPES
    ]

    summary_parts = []
    if active_alerts:
        summary_parts.append(f"{len(active_alerts)} active alert(s)")
    if open_incidents:
        summary_parts.append(f"{len(open_incidents)} open incident(s)")
    if permits:
        summary_parts.append(f"{len(permits)} active permit(s)")
    operations_summary_text = (
        (", ".join(summary_parts) + ".") if summary_parts else "No active alerts, incidents, or permits."
    )

    operations_summary = {
        "operations_summary": operations_summary_text,
        "critical_events": critical_events,
        "active_alert_count": len(active_alerts),
        "open_incident_count": len(open_incidents),
        "active_permit_count": len(permits),
        "hot_work_permit_count": len(hot_work_permits),
        "maintenance_activity_count": len(maintenance_activity),
    }

    logger.info("OperationsAgent complete. critical_events=%d", len(critical_events))
    return {"operations_summary": operations_summary}
