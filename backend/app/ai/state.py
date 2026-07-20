"""
Shared typed state threaded through every node of SentinelGraph.
"""

from typing import Any, TypedDict


class SentinelState(TypedDict, total=False):
    """LangGraph state for the SentinelAI multi-agent pipeline.

    `total=False` because the state is built up incrementally: the raw
    reads below are populated once, before the graph runs (see
    `app.ai.graph.build_initial_state`), and each agent's own summary key
    only exists once that agent has actually executed.
    """

    # --- Raw inputs, read from the database before the graph runs ---
    sensor_data: list[dict[str, Any]]
    alerts: list[dict[str, Any]]
    incidents: list[dict[str, Any]]
    permits: list[dict[str, Any]]

    # --- Populated by SensorAgent ---
    sensor_summary: dict[str, Any]

    # --- Populated by OperationsAgent ---
    operations_summary: dict[str, Any]

    # --- Populated by RiskAgent ---
    risk_assessment: dict[str, Any]

    # --- Populated by EmergencyAgent ---
    emergency_actions: dict[str, Any]
