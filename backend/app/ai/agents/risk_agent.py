"""
Risk Assessment Agent — third node in SentinelGraph.

Combines the Sensor Agent's and Operations Agent's outputs into a single
overall risk band (LOW / MEDIUM / HIGH / CRITICAL), a 0-100 score, and
human-readable reasoning. Purely rule-based for this sprint — no LLM call.
"""

from typing import Any

from app.ai.state import SentinelState
from app.core.logger import get_logger

logger = get_logger(__name__)

# Base score contributed by the Sensor Agent's own severity classification.
_SENSOR_SEVERITY_BASE_SCORE = {"LOW": 10, "MEDIUM": 40, "HIGH": 65, "CRITICAL": 90}

# Incremental points for additional signal beyond the first, so a single
# abnormality/event doesn't get double-counted against the base score.
_POINTS_PER_EXTRA_ABNORMALITY = 4
_POINTS_PER_CRITICAL_EVENT = 6

_MAX_SCORE = 100

_BAND_THRESHOLDS = (
    (85, "CRITICAL"),
    (60, "HIGH"),
    (30, "MEDIUM"),
)


def _score_to_band(score: int) -> str:
    for threshold, band in _BAND_THRESHOLDS:
        if score >= threshold:
            return band
    return "LOW"


def run_risk_agent(state: SentinelState) -> dict[str, Any]:
    """LangGraph node: combine sensor + operations summaries into an overall risk assessment.

    Returns the `risk_assessment` state update:
        {"overall_risk": str, "score": int, "reasoning": str}
    """
    sensor_summary = state.get("sensor_summary") or {}
    operations_summary = state.get("operations_summary") or {}

    sensor_severity = sensor_summary.get("severity", "LOW")
    abnormalities = sensor_summary.get("abnormalities", [])
    critical_events = operations_summary.get("critical_events", [])

    score = _SENSOR_SEVERITY_BASE_SCORE.get(sensor_severity, 10)
    score += max(0, len(abnormalities) - 1) * _POINTS_PER_EXTRA_ABNORMALITY
    score += len(critical_events) * _POINTS_PER_CRITICAL_EVENT
    score = min(_MAX_SCORE, score)

    overall_risk = _score_to_band(score)

    reasoning_parts = [sensor_summary.get("sensor_summary", "No sensor summary available.")]
    if operations_summary.get("operations_summary"):
        reasoning_parts.append(operations_summary["operations_summary"])

    plural = "y" if len(abnormalities) == 1 else "ies"
    reasoning_parts.append(
        f"Combined into a risk score of {score}/100 ({overall_risk}), driven by "
        f"{len(abnormalities)} sensor abnormalit{plural} and "
        f"{len(critical_events)} operational event(s)."
    )
    reasoning = " ".join(reasoning_parts)

    risk_assessment = {
        "overall_risk": overall_risk,
        "score": score,
        "reasoning": reasoning,
    }

    logger.info("RiskAgent complete. overall_risk=%s score=%d", overall_risk, score)
    return {"risk_assessment": risk_assessment}
