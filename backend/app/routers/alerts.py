"""
Alerts API router.

Exposes `/api/alerts` — all alerts, newest first, with zone names attached.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database.connection import get_session
from app.services.data_service import get_all_alerts

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("/")
async def list_alerts(session: Session = Depends(get_session)) -> list[dict]:
    """Return all alerts, newest first."""
    return get_all_alerts(session)
