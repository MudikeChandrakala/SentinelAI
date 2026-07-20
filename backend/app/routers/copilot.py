"""
Copilot API router.

Exposes `/api/copilot/chat` — natural-language Q&A over live plant state.
Every request runs the full SentinelGraph pipeline first; Gemini is only
ever given that pipeline's structured output (never raw sensor rows) and
is asked to explain it in response to the operator's question.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session

from app.ai.gemini_service import build_prompt, generate_copilot_response
from app.ai.graph import run_sentinel_pipeline
from app.core.logger import get_logger
from app.database.connection import get_session

logger = get_logger(__name__)

router = APIRouter(prefix="/api/copilot", tags=["Copilot"])


class CopilotChatRequest(BaseModel):
    """Request body for `POST /api/copilot/chat`."""

    message: str


class CopilotChatResponse(BaseModel):
    """Response body for `POST /api/copilot/chat`."""

    response: str


@router.get("/")
async def get_copilot_placeholder() -> dict:
    """Confirms the copilot router is mounted and points at the real endpoint."""
    return {"message": "Copilot router is active. Use POST /api/copilot/chat to ask a question."}


@router.post("/chat", response_model=CopilotChatResponse)
async def chat(
    payload: CopilotChatRequest,
    session: Session = Depends(get_session),
) -> CopilotChatResponse:
    """Answer a natural-language question about current plant safety state.

    Always runs SentinelGraph first and gives Gemini only that pipeline's
    structured output plus the question — Gemini never sees raw sensor
    rows and never reasons about risk independently. No conversation
    history is kept server-side; each call is stateless.
    """
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="message must not be empty.")

    logger.info("Copilot chat request received (%d chars).", len(message))

    state = run_sentinel_pipeline(session)
    prompt = build_prompt(state, message)

    try:
        answer = generate_copilot_response(prompt)
    except RuntimeError as exc:
        logger.error("Copilot chat failed: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return CopilotChatResponse(response=answer)
