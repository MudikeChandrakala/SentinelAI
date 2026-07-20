"""
Gemini service — thin wrapper around Google's Generative AI SDK.

Explains SentinelGraph's already-computed structured output in natural
language. Gemini never sees raw sensor rows and never reasons about plant
risk independently: `build_prompt` only ever hands it the finished
`SentinelState` (sensor/operations/risk/emergency summaries) plus the
operator's question.
"""

import json
from typing import Any

from google import genai

from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

_SYSTEM_INSTRUCTION = (
    "You are the SentinelAI Copilot, an assistant embedded in an industrial "
    "safety monitoring platform. You are given the current plant state as "
    "already analyzed by SentinelAI's own multi-agent pipeline (a sensor "
    "summary, an operations summary, a risk assessment, and a list of "
    "emergency actions), plus the operator's question. Rules:\n"
    "- Never invent facts. Use only the provided context.\n"
    "- If the context does not contain enough information to answer, say so "
    "plainly instead of guessing.\n"
    "- Keep responses concise and actionable.\n"
    "- When referencing recommended actions, briefly explain why each one "
    "matters, using the reasoning already provided in the context.\n"
    "- Do not perform your own risk analysis from raw numbers — the risk "
    "assessment has already been computed for you; your job is to explain "
    "it and answer questions about it, not to recompute it."
)


_client = None



def _get_client() -> genai.Client:
    """Lazily initialize and cache the Gemini client."""
    global _client

    if _client is not None:
        return _client

    if not settings.GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to your .env file to enable the Copilot."
        )

    _client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    logger.info("Gemini client initialized.")

    return _client

def build_prompt(state: dict[str, Any], question: str) -> str:
    """Build the structured context prompt sent to Gemini.

    Turns the finished `SentinelState` (sensor/operations/risk/emergency
    summaries only — never raw sensor rows) plus the operator's question
    into a single structured prompt.
    """
    sensor_summary = state.get("sensor_summary") or {}
    operations_summary = state.get("operations_summary") or {}
    risk_assessment = state.get("risk_assessment") or {}
    emergency_actions = state.get("emergency_actions") or {}
    

    return (
        "=== CURRENT PLANT STATE (from SentinelAI's multi-agent pipeline) ===\n\n"
        "--- Sensor Summary ---\n"
        f"{json.dumps(sensor_summary, indent=2, default=str)}\n\n"
        "--- Operations Summary ---\n"
        f"{json.dumps(operations_summary, indent=2, default=str)}\n\n"
        "--- Risk Assessment ---\n"
        f"{json.dumps(risk_assessment, indent=2, default=str)}\n\n"
        "--- Emergency Actions ---\n"
        f"{json.dumps(emergency_actions, indent=2, default=str)}\n\n"
        "=== OPERATOR QUESTION ===\n"
        f"{question}\n\n"
        "Answer the operator's question using only the plant state above."
    )


def generate_copilot_response(prompt: str) -> str:
    """Send a structured prompt to Gemini and return the response."""

    client = _get_client()

    logger.info(
        "Sending Copilot prompt to Gemini model '%s' (%d chars).",
        settings.GEMINI_MODEL,
        len(prompt),
    )

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=f"{_SYSTEM_INSTRUCTION}\n\n{prompt}",
    )

    text = response.text

    if not text:
        logger.warning("Gemini returned no text content.")
        raise RuntimeError("Gemini returned an empty response.")

    return text.strip()
