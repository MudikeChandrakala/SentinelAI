"""
SentinelGraph — the LangGraph-orchestrated multi-agent pipeline.

Topology (strictly sequential for this sprint):

    START -> SensorAgent -> OperationsAgent -> RiskAgent -> EmergencyAgent -> END

Sprint 3A scope: rule-based agents only, reading the current database
state. No LLM/Gemini calls, chat endpoint, or frontend wiring — those are
Sprint 3B.
"""

from typing import Any

from langgraph.graph import END, START, StateGraph
from sqlmodel import Session, select

from app.ai.agents.emergency_agent import run_emergency_agent
from app.ai.agents.operations_agent import run_operations_agent
from app.ai.agents.risk_agent import run_risk_agent
from app.ai.agents.sensor_agent import run_sensor_agent
from app.ai.state import SentinelState
from app.core.logger import get_logger
from app.models.permit import Permit
from app.models.zone import Zone
from app.services.data_service import (
    get_all_alerts,
    get_all_incidents,
    get_latest_sensor_readings,
)

logger = get_logger(__name__)


def _get_active_permits(session: Session) -> list[dict[str, Any]]:
    """Return all currently active permits, with zone names attached.

    No equivalent read-side helper exists in `app.services.data_service`
    yet, so this stays local to the AI layer rather than growing the REST
    API's data service for a query it doesn't otherwise need.
    """
    zones = {zone.id: zone.name for zone in session.exec(select(Zone)).all()}
    permits = session.exec(select(Permit).where(Permit.active == True)).all()  # noqa: E712
    return [
        {
            "id": permit.id,
            "zone_id": permit.zone_id,
            "zone_name": zones.get(permit.zone_id),
            "permit_type": permit.permit_type,
            "active": permit.active,
            "worker_name": permit.worker_name,
            "start_time": permit.start_time.isoformat(),
        }
        for permit in permits
    ]


def build_initial_state(session: Session) -> SentinelState:
    """Read the current database into a fresh `SentinelState`.

    Sensor/alert/incident reads reuse the same read-side helpers as the
    REST API (`app.services.data_service`) so the graph always analyzes
    exactly what the dashboard shows.
    """
    logger.info("Building initial SentinelState from the current database.")
    return SentinelState(
        sensor_data=get_latest_sensor_readings(session),
        alerts=get_all_alerts(session),
        incidents=get_all_incidents(session),
        permits=_get_active_permits(session),
    )


def build_sentinel_graph() -> Any:
    """Construct and compile the SentinelGraph pipeline.

    Sequential topology only: each agent runs once, in a fixed order, with
    no branching or conditional edges in this sprint.
    """
    graph = StateGraph(SentinelState)

    graph.add_node("SensorAgent", run_sensor_agent)
    graph.add_node("OperationsAgent", run_operations_agent)
    graph.add_node("RiskAgent", run_risk_agent)
    graph.add_node("EmergencyAgent", run_emergency_agent)

    graph.add_edge(START, "SensorAgent")
    graph.add_edge("SensorAgent", "OperationsAgent")
    graph.add_edge("OperationsAgent", "RiskAgent")
    graph.add_edge("RiskAgent", "EmergencyAgent")
    graph.add_edge("EmergencyAgent", END)

    return graph.compile()


# Compiled once at import time — building the graph is cheap and stateless,
# so a single shared instance is safe to reuse across requests/calls.
sentinel_graph = build_sentinel_graph()


def run_sentinel_pipeline(session: Session) -> SentinelState:
    """Load the current database and run the full SentinelGraph pipeline.

    Convenience entrypoint for callers (tests, future routers) that just
    want a finished `SentinelState` without wiring `build_initial_state`
    and `sentinel_graph.invoke` themselves.
    """
    initial_state = build_initial_state(session)
    result = sentinel_graph.invoke(initial_state)
    logger.info(
        "SentinelGraph pipeline complete. overall_risk=%s",
        result.get("risk_assessment", {}).get("overall_risk"),
    )
    return result
